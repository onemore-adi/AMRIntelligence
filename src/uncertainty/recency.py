"""Compare recency-aware and volume-only intervals on pre-2024 GLASS folds."""
import argparse
from collections import Counter
from dataclasses import dataclass
from math import exp, log, log1p
from pathlib import Path
from statistics import fmean

from src.evaluation.baselines import write_csv
from src.evaluation.eda import INDICATORS, PROJECT, table
from src.ingestion.glass_audit import GLASS_SNAPSHOT
from src.ingestion.xmart import normalize
from src.uncertainty.intervals import error_radius
from src.uncertainty.reporting_gaps import fit_fold, natural_forecasts
from src.uncertainty.sensitivity import (
    FIRST_DEVELOPMENT_YEAR, TEST_YEARS, Bounds, Point, prepare, summaries,
)

STALE = "Latest year missing"
INTERMITTENT = "Internal gap"
GAPS = (STALE, INTERMITTENT)
SHRINKAGE = 10
METHODS = {"volume_only": "Smooth volume only", "recency": "Smooth volume + recency"}


@dataclass(frozen=True)
class RecencyScale:
    stale_exponent: float
    intermittent_log_multiplier: float

    @classmethod
    def fit(cls, development, volume):
        # Express responses in log percentage points after removing volume scaling.
        responses = [
            (year, row, log1p(row.point.error / volume.factor(row.point.input_tested)))
            for year, row in development
        ]
        reference = fmean(value for _, row, value in responses if row.history not in GAPS)
        stale = [
            (log(year - row.point.input_year), value - reference)
            for year, row, value in responses if row.history == STALE
        ]
        intermittent = [value - reference for _, row, value in responses if row.history == INTERMITTENT]
        # The penalty has the weight of ten neutral records at the minimum stale age
        # or ten neutral records with an internal gap, respectively.
        stale_exponent = sum(age * error for age, error in stale) / (
            sum(age ** 2 for age, _ in stale) + SHRINKAGE * log(2) ** 2
        )
        intermittent_log_multiplier = sum(intermittent) / (len(intermittent) + SHRINKAGE)
        return cls(max(0, stale_exponent), max(0, intermittent_log_multiplier))

    def factor(self, history, input_age):
        if history == STALE:
            log_factor = self.stale_exponent * log(input_age)
        elif history == INTERMITTENT:
            log_factor = self.intermittent_log_multiplier
        else:
            log_factor = 0
        return exp(min(log(2), log_factor))


@dataclass(frozen=True)
class Assessment:
    category: str
    year: int
    history: str
    point: Point
    recency_factor: float
    volume_only: Bounds
    recency: Bounds


def evaluate(records):
    observed, _, _, matched = prepare(records)
    assessments, fits = [], []
    for category, label in INDICATORS.items():
        for year in TEST_YEARS:
            calibration_year = year - 1
            development_years = range(FIRST_DEVELOPMENT_YEAR, calibration_year)
            model, _, calibration, volume, _, smooth_radius = fit_fold(
                observed, matched, category, development_years, calibration_year
            )
            development = [
                (dev_year, row) for dev_year in development_years
                for row in natural_forecasts(observed, matched, category, dev_year, model)
            ]
            recency = RecencyScale.fit(development, volume)
            recency_radius = error_radius(
                row.point.error / (
                    volume.factor(row.point.input_tested)
                    * recency.factor(row.history, calibration_year - row.point.input_year)
                )
                for row in calibration
            )
            counts = Counter(row.history for _, row in development)
            fits.append((
                label, year, ", ".join(map(str, development_years)), calibration_year, len(calibration),
                counts[STALE], counts[INTERMITTENT], f"{recency.factor(STALE, 2):.2f}",
                f"{recency.factor(STALE, 3):.2f}", f"{recency.factor(INTERMITTENT, 1):.2f}",
                f"{smooth_radius:.2f}", f"{recency_radius:.2f}",
            ))
            for row in natural_forecasts(observed, matched, category, year, model):
                point = row.point
                volume_factor = volume.factor(point.input_tested)
                recency_factor = recency.factor(row.history, year - point.input_year)
                assessments.append(Assessment(
                    category, year, row.history, point, recency_factor,
                    Bounds.around(point.prediction, smooth_radius * volume_factor),
                    Bounds.around(point.prediction, recency_radius * volume_factor * recency_factor),
                ))
    return assessments, fits


def make_report(snapshot, rows, fits):
    by_history, by_year = [], []
    for category, label in INDICATORS.items():
        cohort = [row for row in rows if row.category == category]
        groups = (
            ("All scored", cohort),
            ("Any observed gap", [row for row in cohort if row.history in GAPS]),
            *((history, [row for row in cohort if row.history == history]) for history in GAPS),
            ("Fresh, no observed gap", [row for row in cohort if row.history not in GAPS]),
        )
        for key, method in METHODS.items():
            for group_label, group in groups:
                if group:
                    by_history.append((label, group_label, method, *summaries(group, key)))
            for year in TEST_YEARS:
                by_year.append((label, year, method, *summaries(
                    [row for row in cohort if row.year == year], key
                )))

    metrics = ("Coverage", "Mean width (pp)", "Mean interval score")
    return "\n\n".join([
        "# Recency adjustment for forecast intervals",
        f"Archived GLASS snapshot `{snapshot}`. Evaluated 2022 and 2023 outcomes. The [saved 2024 benchmark]"
        "(forecast_intervals.md) remains the reference. The [actual-gap study](actual_reporting_gaps.md) "
        "defines the smooth volume-only comparator and reporting-history groups.",
        "## Evaluation design",
        "Both methods use the same targets and identical point forecasts. Fit the point model and test-volume scaling "
        "on the development years, fit the recency adjustment on those same years, and calibrate the 90% residual "
        "radii on the year immediately before assessment. Each method has its own calibration radius.",
        "The candidate multiplies the volume scale by a recency factor. Stale histories use the age in years of "
        "the latest available observation raised to a fitted nonnegative exponent. Intermittent histories have a "
        "fresh observation plus an earlier internal gap within the four-year lookback. Those histories use a "
        "separately fitted constant multiplier. Both fits use the log of one plus the absolute volume-scaled error "
        f"relative to the mean for histories without an observed gap. Shrinkage uses the equivalent of {SHRINKAGE} "
        "neutral records in each gap fit. The recency multiplier ranges from 1 to 2 before recalibration.",
        table(["Indicator", "Assessment", "Development", "Calibration", "Calibration N", "Stale development N",
               "Intermittent development N", "Stale factor at age 2", "Stale factor at age 3", "Intermittent factor",
               "Volume-only radius", "Recency radius"], fits),
        "## Results by reporting history",
        "Coverage is the fraction of reported outcomes inside the interval. Lower interval score is better. "
        "It penalizes both width and misses. The combined rows count country–years across both folds.",
        table(["Indicator", "Reporting history", "Method", *metrics], by_history),
        "## Results by assessment year",
        table(["Indicator", "Assessment", "Method", *metrics], by_year),
        "Small development and assessment groups make gap-specific estimates uncertain. Counts and history "
        "come from observed reports in this archive. This is a retrospective comparison of interval rules "
        "for entities with an observed target and at least one prior observation.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glass", type=Path, default=GLASS_SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/recency_intervals.md")
    args = parser.parse_args()
    rows, fits = evaluate(normalize(args.glass.read_bytes()))
    snapshot = args.glass.parent.name
    write_csv(
        args.output_dir / snapshot / "recency_interval_predictions.csv",
        ("category", "target_year", "country", "history", "input_year", "input_tested",
         "observed_pct", "predicted_pct", "recency_factor", "volume_lower_pct", "volume_upper_pct",
         "recency_lower_pct", "recency_upper_pct"),
        ((r.category, r.year, r.point.country, r.history, r.point.input_year, r.point.input_tested,
          r.point.actual, r.point.prediction, r.recency_factor, r.volume_only.lower, r.volume_only.upper,
          r.recency.lower, r.recency.upper) for r in rows),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(make_report(snapshot, rows, fits), encoding="utf-8")
    print(f"Wrote {len(rows)} paired assessments and {args.report}")


if __name__ == "__main__":
    main()
