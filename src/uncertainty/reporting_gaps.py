"""Evaluate naturally incomplete reporting histories and smoothly scaled intervals."""
import argparse
from dataclasses import dataclass
import json
from math import exp, log
from pathlib import Path
from statistics import fmean, linear_regression, median

from src.evaluation.baselines import HISTORY_YEARS, scores, write_csv
from src.evaluation.eda import INDICATORS, PROJECT, table
from src.ingestion.glass_audit import GLASS_SNAPSHOT
from src.ingestion.xmart import normalize
from src.models.statistical import MODELS
from src.uncertainty.intervals import error_radius
from src.uncertainty.sensitivity import (
    FIRST_DEVELOPMENT_YEAR, TEST_YEARS, Bounds, Calibration, Point, prepare, summaries,
)


RELEASE_CHECK = PROJECT / "data/raw/who-glass-xmart-release-check/availability.json"
BENCHMARK_RELEASE = "https://www.who.int/news/item/30-11-2026-who-updates-the-global-dashboard-on-antimicrobial-resistance-and-use"
HISTORY_TYPES = (
    "Four consecutive years", "Short history", "Internal gap", "Latest year missing",
)
METHODS = {"pooled": "Pooled", "volume": "Two-bin", "smooth": "Smooth"}


@dataclass(frozen=True)
class NaturalForecast:
    point: Point
    history: str
    latest_rate: float


def natural_forecasts(observed, matched, category, year, model):
    full = {row.country: row.predictions[model] for row in matched[category, year]}
    output = []
    for (code, country), series in observed.items():
        if code != category or year not in series:
            continue
        prior_years = [previous for previous in series if previous < year]
        if not prior_years:
            continue
        first, latest = min(prior_years), max(prior_years)
        if country in full:
            history = "Four consecutive years"
        elif latest < year - 1:
            history = "Latest year missing"
        elif any(previous not in series for previous in range(max(first, year - HISTORY_YEARS), year)):
            history = "Internal gap"
        else:
            history = "Short history"
        previous = series[latest]
        point = Point(country, series[year].percentage, full.get(country, previous.percentage),
                      latest, previous.tested)
        output.append(NaturalForecast(point, history, previous.percentage))
    return output


@dataclass(frozen=True)
class VolumeScale:
    reference: float
    exponent: float

    @classmethod
    def fit(cls, development):
        counts = [log(row.point.input_tested) for row in development]
        errors = [log(1 + row.point.error) for row in development]
        slope = linear_regression(counts, errors).slope if len(set(counts)) > 1 else 0
        return cls(median(row.point.input_tested for row in development), min(0.5, max(0, -slope)))

    def factor(self, tested):
        log_factor = self.exponent * (log(self.reference) - log(tested))
        return exp(min(log(2), max(log(0.5), log_factor)))


@dataclass(frozen=True)
class Assessment:
    category: str
    year: int
    history: str
    latest_rate: float
    point: Point
    cutoff: float
    relative_scale: float
    pooled: Bounds
    volume: Bounds
    smooth: Bounds


def fit_fold(observed, matched, category, development_years, calibration_year):
    model = min(MODELS, key=lambda name: fmean(
        scores(matched[category, dev_year], name)[0] for dev_year in development_years
    ))
    development = [
        forecast for dev_year in development_years
        for forecast in natural_forecasts(observed, matched, category, dev_year, model)
    ]
    calibration = natural_forecasts(observed, matched, category, calibration_year, model)
    scale = VolumeScale.fit(development)
    raw_radius = Calibration.fit([row.point for row in calibration])
    smooth_radius = error_radius(
        row.point.error / scale.factor(row.point.input_tested) for row in calibration
    )
    return model, development, calibration, scale, raw_radius, smooth_radius


def assess(records):
    observed, reported, _, matched = prepare(records)
    assessments, diagnostics = [], []
    for category, label in INDICATORS.items():
        for year in TEST_YEARS:
            calibration_year = year - 1
            development_years = range(FIRST_DEVELOPMENT_YEAR, calibration_year)
            model, development, calibration, scale, raw_radius, smooth_radius = fit_fold(
                observed, matched, category, development_years, calibration_year
            )
            assessment = natural_forecasts(observed, matched, category, year, model)
            diagnostics.append((
                label, year, MODELS[model], reported[category, year], len(assessment),
                len(development), len(calibration), f"{scale.reference:g}", f"{scale.exponent:.3f}",
                f"{raw_radius.cutoff:g}", f"{smooth_radius:.2f}",
            ))
            for row in assessment:
                point = row.point
                factor = scale.factor(point.input_tested)
                bin_radius = raw_radius.low if point.input_tested <= raw_radius.cutoff else raw_radius.high
                assessments.append(Assessment(
                    category, year, row.history, row.latest_rate, point, raw_radius.cutoff, factor,
                    Bounds.around(point.prediction, raw_radius.pooled),
                    Bounds.around(point.prediction, bin_radius),
                    Bounds.around(point.prediction, smooth_radius * factor),
                ))
    return assessments, diagnostics


def make_report(snapshot, assessment, diagnostics, release):
    gaps, results, folds, subgroups = [], [], [], []
    for category, label in INDICATORS.items():
        rows = [row for row in assessment if row.category == category]
        for history in HISTORY_TYPES:
            group = [row for row in rows if row.history == history]
            if not group:
                continue
            latest_mae = fmean(abs(row.latest_rate - row.point.actual) for row in group)
            gaps.append((label, history, len(group), f"{fmean(row.year - row.point.input_year for row in group):.2f}",
                         f"{latest_mae:.2f}", f"{fmean(row.point.error for row in group):.2f}"))
            if history in ("Internal gap", "Latest year missing"):
                for key in ("pooled", "smooth"):
                    subgroups.append((label, history, METHODS[key], *summaries(group, key)))

        for key, method in METHODS.items():
            results.append((label, method, *summaries(rows, key)))
            for year in TEST_YEARS:
                folds.append((label, year, method, *summaries([row for row in rows if row.year == year], key)))

        for label_suffix, group in (
            ("Lower prior test volume", [row for row in rows if row.point.input_tested <= row.cutoff]),
            ("Higher prior test volume", [row for row in rows if row.point.input_tested > row.cutoff]),
        ):
            for key, method in METHODS.items():
                subgroups.append((label, label_suffix, method, *summaries(group, key)))

    control, newer = release["exact_current_extract"], release["after_2024"]
    check = (
        f"The xMart request for years after 2024 returned {newer['returned_rows']} matching rows. "
        f"The corresponding historical control returned {control['returned_rows']:,} rows. "
    )
    if not control["returned_rows"]:
        check += "The empty historical control makes the API probe inconclusive. "
    active_years = release.get("public_data_amr_years", {}).get("years", [])
    if active_years:
        check += f"The public global AMR relay lists years through {max(active_years)}. "
    check += (
        "The latest matching WHO dashboard release located covers 2016–2024. "
        "The analysis uses earlier folds of the archived snapshot, with a "
        "[separate 2025 EARS-Net evaluation](ears_net_2025_validation.md). "
        f"[WHO release]({BENCHMARK_RELEASE}) · [Post-2024 API query]({newer['url']})."
    )
    metric_headers = ("Coverage", "Mean width (pp)", "Mean interval score")
    return "\n\n".join([
        "# Actual reporting gaps and smooth test-volume intervals",
        f"Archived snapshot `{snapshot}`. The [2024 benchmark](forecast_intervals.md) remains the reference.",
        "## Independent release check",
        check,
        "## Actual reporting histories",
        "Score every reported target with at least one earlier numeric report. Use the selected point model on "
        "four consecutive prior years and the latest available rate otherwise. A short history begins late and is "
        "continuous. An internal gap is a missing year after the entity began reporting, with the latest year present. "
        "The latest-year-missing group has a last observation at least two years old. Group comparisons describe "
        "different reporting entities and histories.",
        table(["Indicator", "Target year", "Model with full history", "Reported", "Scored", "Development N", "Calibration N",
               "Smooth reference count", "Volume exponent", "Two-bin cutoff", "Smooth residual radius"], diagnostics),
        table(["Indicator", "History", "N", "Mean input age (years)", "Last-available MAE (pp)",
               "Selected rule MAE (pp)"], gaps),
        "## Interval comparison",
        "The three methods use identical point forecasts and calibrate on the immediately preceding year. "
        "Point models and volume exponents use only earlier development folds. The smooth method estimates "
        "the nonnegative inverse log-volume slope of log(1 + absolute residual), capped at 0.5. It scales "
        "radii by (reference test count / last observed test count) raised to that exponent, with a continuous "
        "factor bounded to 0.5–2. The reference is the median development count. Calibrate ranked residuals "
        "after dividing them by that factor, then rescale for the target using its latest prior count. "
        "The nominal target is 90%. Lower interval scores represent narrower intervals or fewer and smaller misses.",
        table(["Indicator", "Method", *metric_headers], results),
        table(["Indicator", "Target year", "Method", *metric_headers], folds),
        "## Coverage by reporting gap and prior volume",
        "Volume groups use each fold’s two-bin calibration cutoff for comparable reporting. The smooth method "
        "does not use the cutoff. Small groups and potentially repeated reporting entities limit comparisons.",
        table(["Indicator", "Group", "Method", *metric_headers], subgroups),
        "This analysis estimates error for reporting entities with a numeric target and at least one numeric input. "
        "The archive does not establish first-publication dates for these reports, so these are retrospective comparisons.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glass", type=Path, default=GLASS_SNAPSHOT)
    parser.add_argument("--release-check", type=Path, default=RELEASE_CHECK)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/actual_reporting_gaps.md")
    args = parser.parse_args()

    release = json.loads(args.release_check.read_text(encoding="utf-8"))
    rows, diagnostics = assess(normalize(args.glass.read_bytes()))
    snapshot = args.glass.parent.name
    write_csv(
        args.output_dir / snapshot / "actual_gap_predictions.csv",
        ("category", "target_year", "country", "history", "input_year", "prior_tested", "observed_pct",
         "last_available_pct", "predicted_pct", "volume_cutoff", "smooth_multiplier",
         *(f"{method}_{bound}_pct" for method in METHODS for bound in ("lower", "upper"))),
        ((row.category, row.year, row.point.country, row.history, row.point.input_year,
          row.point.input_tested, row.point.actual, row.latest_rate, row.point.prediction, row.cutoff,
          row.relative_scale, *(value for method in METHODS
                                for value in (getattr(row, method).lower, getattr(row, method).upper)))
         for row in rows),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(make_report(snapshot, rows, diagnostics, release), encoding="utf-8")
    print(f"Wrote {len(rows)} assessment rows and {args.report}")


if __name__ == "__main__":
    main()
