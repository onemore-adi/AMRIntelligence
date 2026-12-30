"""Stress-test reporting gaps and test-volume intervals on pre-2024 folds."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean, median

from src.evaluation.baselines import HISTORY_YEARS, evaluate, scores, write_csv
from src.evaluation.eda import INDICATORS, PROJECT, table
from src.ingestion.glass_audit import GLASS_SNAPSHOT
from src.ingestion.xmart import forecast_series, normalize
from src.models.statistical import MODELS
from src.uncertainty.intervals import HOLDOUT, NOMINAL_COVERAGE, error_radius


TEST_YEARS = (2022, 2023)
FIRST_DEVELOPMENT_YEAR = 2020
SCENARIOS = {
    (): "Observed history",
    (2,): "Withhold year t−2",
    (1,): "Withhold year t−1",
    (1, 2): "Withhold years t−1 and t−2",
}


@dataclass(frozen=True)
class Point:
    country: str
    actual: float
    prediction: float
    input_year: int
    input_tested: int

    @property
    def error(self):
        return abs(self.actual - self.prediction)


def forecast_under_mask(row, model, prior, withheld_lags):
    if not withheld_lags:
        latest = prior[row.year - 1]
        return Point(row.country, row.actual, row.predictions[model], latest.year, latest.tested)

    # All test rows start with four consecutive inputs. Any studied mask breaks
    # that sequence, so the fallback is the most recent remaining annual value.
    lag = next(candidate for candidate in range(1, HISTORY_YEARS + 1)
               if candidate not in withheld_lags)
    latest = prior[row.year - lag]
    return Point(row.country, row.actual, latest.percentage, latest.year, latest.tested)


@dataclass(frozen=True)
class Calibration:
    cutoff: float
    n_low: int
    n_high: int
    pooled: float
    low: float
    high: float

    @classmethod
    def fit(cls, points):
        cutoff = median(point.input_tested for point in points)
        low = [point.error for point in points if point.input_tested <= cutoff]
        high = [point.error for point in points if point.input_tested > cutoff]
        pooled = error_radius(point.error for point in points)
        # Keep the pooled fit when the residual rank cannot be estimated in a bin.
        minimum = 9
        return cls(cutoff, len(low), len(high), pooled,
                   error_radius(low) if len(low) >= minimum else pooled,
                   error_radius(high) if len(high) >= minimum else pooled)


@dataclass(frozen=True)
class Bounds:
    lower: float
    upper: float

    @classmethod
    def around(cls, point, radius):
        return cls(max(0, point - radius), min(100, point + radius))

    @property
    def width(self):
        return self.upper - self.lower

    def covers(self, actual):
        return self.lower <= actual <= self.upper

    def score(self, actual):
        miss = max(0, self.lower - actual, actual - self.upper)
        return self.width + 2 * miss / (1 - NOMINAL_COVERAGE)


@dataclass(frozen=True)
class Assessment:
    category: str
    year: int
    model: str
    withheld: tuple[int, ...]
    point: Point
    calibration: Calibration
    pooled: Bounds
    volume: Bounds

    @property
    def low_volume(self):
        return self.point.input_tested <= self.calibration.cutoff

    def csv_row(self):
        point = self.point
        return (
            self.category, self.year, point.country, self.model, SCENARIOS[self.withheld],
            point.input_year, point.input_tested, point.actual, point.prediction,
            self.calibration.cutoff, self.low_volume,
            self.pooled.lower, self.pooled.upper, self.pooled.covers(point.actual),
            self.volume.lower, self.volume.upper, self.volume.covers(point.actual),
        )


def prepare(records):
    # Ignore the reserved year before selecting models or building any folds.
    records = [row for row in records if row.year < HOLDOUT]
    raw = forecast_series(records)
    observed = defaultdict(dict)
    for row in records:
        if row.percentage is not None:
            observed[row.category, row.country][row.year] = row

    reported = Counter((category, row.year) for (category, _), series in observed.items()
                       for row in series.values())
    prior_year = Counter()
    matched = defaultdict(list)
    for row in evaluate(raw, range(FIRST_DEVELOPMENT_YEAR, HOLDOUT)):
        key = row.category, row.year
        prior_year[key] += 1
        if row.history_years >= HISTORY_YEARS:
            matched[key].append(row)
    return observed, reported, prior_year, matched


def run(records):
    observed, reported, prior_year, matched = prepare(records)
    assessments, folds = [], []
    for category in INDICATORS:
        for year in TEST_YEARS:
            calibration_year = year - 1
            development = tuple(range(FIRST_DEVELOPMENT_YEAR, calibration_year))
            cohort = matched[category, year]
            calibration_rows = matched[category, calibration_year]
            if not cohort or not calibration_rows or not all(matched[category, y] for y in development):
                raise ValueError(f"Incomplete pre-2024 folds for {category} in {year}")

            model = min(MODELS, key=lambda name: fmean(
                scores(matched[category, y], name)[0] for y in development
            ))
            folds.append((INDICATORS[category], year, ", ".join(map(str, development)),
                          calibration_year, MODELS[model], reported[category, year],
                          prior_year[category, year], len(cohort)))
            for withheld in SCENARIOS:
                calibration_points = [
                    forecast_under_mask(row, model, observed[category, row.country], withheld)
                    for row in calibration_rows
                ]
                fit = Calibration.fit(calibration_points)
                for row in cohort:
                    point = forecast_under_mask(row, model, observed[category, row.country], withheld)
                    radius = fit.low if point.input_tested <= fit.cutoff else fit.high
                    assessments.append(Assessment(category, year, model, withheld, point, fit,
                                                  Bounds.around(point.prediction, fit.pooled),
                                                  Bounds.around(point.prediction, radius)))
    return assessments, folds


def summaries(rows, method):
    pairs = [(getattr(row, method), row.point.actual) for row in rows]
    covered = sum(bounds.covers(actual) for bounds, actual in pairs)
    return (
        f"{covered}/{len(rows)} ({covered / len(rows):.1%})",
        f"{fmean(bounds.width for bounds, _ in pairs):.2f}",
        f"{fmean(bounds.score(actual) for bounds, actual in pairs):.2f}",
    )


def report(snapshot, assessments, folds):
    unmasked = [row for row in assessments if not row.withheld]
    selection, by_fold, combined, subgroups, gaps = [], [], [], [], []
    for category, label in INDICATORS.items():
        cohort = [row for row in unmasked if row.category == category]
        for year in TEST_YEARS:
            rows = [row for row in cohort if row.year == year]
            fit = rows[0].calibration
            selection.append((label, year, f"{fit.cutoff:g}", fit.n_low, fit.n_high,
                              f"{fit.pooled:.2f}", f"{fit.low:.2f}", f"{fit.high:.2f}"))
            for method, name in (("pooled", "Pooled"), ("volume", "Volume-aware")):
                by_fold.append((label, year, name, *summaries(rows, method)))

        for method, name in (("pooled", "Pooled"), ("volume", "Volume-aware")):
            combined.append((label, name, *summaries(cohort, method)))
            for low, group_name in ((True, "At or below cutoff"), (False, "Above cutoff")):
                rows = [row for row in cohort if row.low_volume == low]
                if rows:
                    subgroups.append((label, name, group_name, *summaries(rows, method)[:2]))

        reference_mae = fmean(row.point.error for row in cohort)
        for withheld, name in SCENARIOS.items():
            rows = [row for row in assessments if row.category == category and row.withheld == withheld]
            mae = fmean(row.point.error for row in rows)
            gaps.append((label, name, len(rows), rows[0].year - rows[0].point.input_year,
                         f"{mae:.2f}", f"{mae - reference_mae:+.2f}",
                         *summaries(rows, "pooled")[:2], *summaries(rows, "volume")[:2]))

    return "\n\n".join([
        "# Missing-report sensitivity and test-volume intervals",
        f"Snapshot `{snapshot}`. This analysis uses 2022 and 2023 assessment outcomes. "
        "The earlier 2024 volume diagnostic motivated this comparison. The [original 2024 benchmark](forecast_intervals.md) remains the reference.",
        "## Fold design and observed reporting gaps",
        "Select the point model by mean annual MAE in the development fold or folds. "
        "Use the year immediately before assessment for residual calibration. "
        "The reported cohort counts refer to numeric target percentages. Matching requires four consecutive "
        "usable inputs before the target. Each country–year has equal weight.",
        table(["Indicator", "Assessment", "Development", "Calibration", "Point model",
               "Reported targets", "Prior year available", "Matched"], folds),
        "## Volume-aware intervals with observed history",
        "The pooled method uses one 90% residual radius. The volume-aware method splits calibration residuals "
        "at the median tested count from the last usable input year and fits a radius in each group. "
        "The cutoff and radii are fixed before scoring. A group with fewer than nine calibration cases "
        "uses the pooled radius. Both methods use the same point forecasts and clip endpoints to 0–100%.",
        table(["Indicator", "Assessment", "Test cutoff", "Lower-group calibration N", "Upper-group calibration N",
               "Pooled radius (pp)", "Lower-group radius (pp)", "Upper-group radius (pp)"], selection),
        "The interval score combines the width with a penalty of 20 times the distance outside the interval. "
        "Lower scores are better. The combined rows pool scored country–years across both folds.",
        table(["Indicator", "Assessment", "Method", "Coverage", "Mean width (pp)", "Mean interval score"], by_fold),
        table(["Indicator", "Method", "Combined coverage", "Mean width (pp)", "Mean interval score"], combined),
        table(["Indicator", "Method", "Prior volume relative to fold cutoff", "Coverage", "Mean width (pp)"], subgroups),
        "## Sensitivity to missing inputs",
        "Withhold the specified input years from every otherwise eligible series and use the latest remaining "
        "reported percentage as the fallback when the four-year history is broken. The observed and masked "
        "runs score the same country–years. MAE changes include the switch to the fallback model. Apply each mask to calibration as well, so the interval comparison "
        "uses residuals from the same forecasting rule. The volume group uses the latest remaining tested count.",
        table(["Indicator", "Scenario", "N", "Age of latest input (years)", "MAE (pp)", "MAE change (pp)",
               "Pooled coverage", "Pooled width (pp)", "Volume coverage", "Volume width (pp)"], gaps),
        "These masks show sensitivity among entities that originally had complete input histories. Actual missing "
        "reports may cluster by time and entity. The two earlier folds provide retrospective evidence and may share "
        "reporting entities. Future release data would be needed to validate interval choices prospectively.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glass", type=Path, default=GLASS_SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/missing_reports_and_volume_intervals.md")
    args = parser.parse_args()

    assessments, folds = run(normalize(args.glass.read_bytes()))
    snapshot = args.glass.parent.name
    destination = args.output_dir / snapshot / "pre_2024_sensitivity.csv"
    write_csv(
        destination,
        ("category", "target_year", "country", "observed_history_model", "scenario",
         "input_year", "input_tested", "observed_pct", "predicted_pct", "calibration_cutoff",
         "low_volume", "pooled_lower_pct", "pooled_upper_pct", "pooled_covered",
         "volume_lower_pct", "volume_upper_pct", "volume_covered"),
        (row.csv_row() for row in assessments),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report(snapshot, assessments, folds), encoding="utf-8")
    print(f"Wrote {len(assessments)} scenario rows and {args.report}")


if __name__ == "__main__":
    main()
