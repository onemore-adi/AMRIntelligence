"""Evaluate fixed residual prediction intervals on the 2024 xMart holdout."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from math import ceil
from pathlib import Path
from statistics import fmean, median

from src.evaluation.baselines import HISTORY_YEARS, Forecast, evaluate, scores, write_csv
from src.evaluation.eda import INDICATORS, PROJECT, table
from src.ingestion.glass_audit import GLASS_SNAPSHOT
from src.ingestion.xmart import forecast_series, normalize, write_observations
from src.models.statistical import MODELS


DEVELOPMENT = (2020, 2021, 2022)
CALIBRATION = 2023
HOLDOUT = 2024
NOMINAL_COVERAGE = 0.90
PERSISTENCE = "persistence"


@dataclass(frozen=True)
class IntervalForecast:
    forecast: Forecast
    model: str
    previous_tested: int
    lower: float
    upper: float

    @property
    def covered(self):
        return self.lower <= self.forecast.actual <= self.upper

    @property
    def width(self):
        return self.upper - self.lower


def error_radius(residuals):
    ordered = sorted(residuals)
    if not ordered:
        raise ValueError("The calibration fold contains no usable residuals")
    rank = ceil((len(ordered) + 1) * NOMINAL_COVERAGE)
    # A radius of 100 covers the full response range if the rank exceeds the sample.
    return ordered[rank - 1] if rank <= len(ordered) else 100.0


def evaluate_intervals(records):
    raw = forecast_series(records)
    counts = {(r.category, r.country, r.year): r.tested for r in records}
    matched = {}
    for row in evaluate(raw, (*DEVELOPMENT, CALIBRATION)):
        if row.history_years >= HISTORY_YEARS:
            matched.setdefault((row.category, row.year), []).append(row)

    tuning, policies = [], {}
    for category in raw:
        folds = [matched.get((category, year), []) for year in DEVELOPMENT]
        calibration = matched.get((category, CALIBRATION), [])
        if not calibration or not all(folds):
            raise ValueError(f"Incomplete pre-holdout matched cohorts for {category}")

        annual_mae = {model: [scores(fold, model)[0] for fold in folds] for model in MODELS}
        chosen = min(MODELS, key=lambda model: fmean(annual_mae[model]))
        for model, annual in annual_mae.items():
            tuning.append((category, MODELS[model], *annual, fmean(annual), model == chosen))

        models = (PERSISTENCE,) if chosen == PERSISTENCE else (chosen, PERSISTENCE)
        radii = {
            model: error_radius(abs(row.actual - row.predictions[model]) for row in calibration)
            for model in models
        }
        # Freeze the diagnostic group boundary using only calibration inputs.
        count_cutoff = median(counts[category, row.country, CALIBRATION - 1] for row in calibration)
        policies[category] = chosen, radii, len(calibration), count_cutoff

    predictions = []
    eligible_persistence = Counter()
    # Scoring starts after the point models, radii, and count cutoffs are fixed.
    for row in evaluate(raw, (HOLDOUT,)):
        eligible_persistence[row.category] += 1
        if row.history_years >= HISTORY_YEARS:
            _, radii, _, _ = policies[row.category]
            previous_tested = counts[row.category, row.country, HOLDOUT - 1]
            for model, radius in radii.items():
                point = row.predictions[model]
                predictions.append(IntervalForecast(
                    row, model, previous_tested, max(0, point - radius), min(100, point + radius)
                ))
    return tuning, policies, predictions, eligible_persistence


def validation_report(snapshot, source_digest, records, tuning, policies, predictions, eligible):
    fold_rows = [
        (INDICATORS[category], model, *(f"{score:.2f}" for score in fold_scores),
         "Yes" if selected else "")
        for category, model, *fold_scores, selected in tuning
    ]
    cohort_rows, metrics, count_groups = [], [], []
    for category, label in INDICATORS.items():
        chosen, radii, calibration_n, count_cutoff = policies[category]
        target_n = sum(r.category == category and r.year == HOLDOUT and r.percentage is not None for r in records)
        targets = [p for p in predictions if p.forecast.category == category and p.model == chosen]
        cohort_rows.append((label, target_n, eligible[category], len(targets), calibration_n))
        for model, radius in radii.items():
            group = [p for p in predictions if p.forecast.category == category and p.model == model]
            if not group:
                continue
            mae, rmse = scores([p.forecast for p in group], model)
            covered = sum(p.covered for p in group)
            metrics.append((
                label, MODELS[model], f"{mae:.2f}", f"{rmse:.2f}", f"{radius:.2f}",
                f"{covered}/{len(group)} ({covered / len(group):.1%})",
                f"{fmean(p.width for p in group):.2f}",
            ))

        for name, group in (
            ("At or below cutoff", [p for p in targets if p.previous_tested <= count_cutoff]),
            ("Above cutoff", [p for p in targets if p.previous_tested > count_cutoff]),
        ):
            if group:
                covered = sum(p.covered for p in group)
                count_groups.append((label, f"{count_cutoff:g}", name,
                                     f"{covered}/{len(group)} ({covered / len(group):.1%})"))

    return "\n\n".join([
        "# Forecast intervals for the 2024 WHO GLASS holdout",
        f"Source snapshot `{snapshot}` with {len(records):,} country–indicator–year rows. "
        f"SHA-256 `{source_digest}`. The xMart and legacy GHO series describe the same candidate "
        "bloodstream-infection indicators. The xMart denominator is the interpretable susceptibility "
        "test count reported for the corresponding resistance measure. Cross-source differences remain "
        "unresolved, so the forecasts use only the xMart series. [Source and comparability audit](glass_release_audit.md).",
        "## Evaluation design",
        "Choose the point model separately for each indicator by mean annual MAE over 2020–2022, "
        "using the five statistical baselines. Compare the selected model and persistence on identical "
        f"targets with at least {HISTORY_YEARS} consecutive usable prior years. Every entity has equal weight.",
        f"Calibrate each symmetric {NOMINAL_COVERAGE:.0%} interval on {CALIBRATION} absolute forecast errors "
        "using the ranked residual at ceil((n + 1) × 0.90). Clip endpoints to 0–100%. "
        "The interval covers a future reported surveillance percentage. Exchangeability across years "
        "and reporting entities is unverified, so the nominal coverage is a target and 2024 coverage is empirical. "
        "[Residual-based interval method](https://arxiv.org/abs/2107.07511).",
        table(["Indicator", "Point model", *DEVELOPMENT, "Mean MAE (pp)", "Selected"], fold_rows),
        "## Reserved 2024 outcomes",
        table(["Indicator", "Reported targets", "Prior year available", "Scored targets", "2023 calibration rows"], cohort_rows),
        table(["Indicator", "Model", "MAE (pp)", "RMSE (pp)", "Residual radius (pp)", "Coverage", "Mean width (pp)"], metrics),
        "## Coverage by prior-year test volume",
        "This diagnostic uses the selected point model. The cutoff is the median 2022 test count "
        "among each indicator’s 2023 calibration rows. Groups use 2023 counts for 2024 targets. "
        "Group membership does not change the point forecast or interval radius.",
        table(["Indicator", "Test count cutoff", "2023 test count", "Coverage"], count_groups),
        "## Interpretation limits",
        "Four consecutive annual inputs restrict scoring to a subset of reporters. Test counts help describe the "
        "surveillance volume, while differences in sampling, reporting sites and testing practices can still affect the "
        "measured percentages. Release vintages remain unavailable for reconstructing real-time forecasts. "
        "The interval represents predictive error for reported rates. Its coverage is measured within each assessed cohort. "
        "[WHO indicator methods](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751).",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glass", type=Path, default=GLASS_SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/forecast_intervals.md")
    args = parser.parse_args()

    payload = args.glass.read_bytes()
    records = normalize(payload)
    tuning, policies, predictions, eligible = evaluate_intervals(records)
    if {p.forecast.category for p in predictions} != set(INDICATORS):
        parser.error("Both indicators need eligible targets in the reserved year")

    snapshot = args.glass.parent.name
    destination = args.output_dir / snapshot
    write_observations(destination / "observations.csv", records, snapshot)
    write_csv(
        destination / "forecast_intervals_2024.csv",
        ("category", "entity", "year", "model", "prior_tested", "predicted_pct", "lower_pct",
         "upper_pct", "observed_pct", "covered"),
        ((p.forecast.category, p.forecast.country, HOLDOUT, p.model, p.previous_tested,
          p.forecast.predictions[p.model], p.lower, p.upper, p.forecast.actual, p.covered)
         for p in predictions),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        validation_report(snapshot, sha256(payload).hexdigest(), records, tuning, policies, predictions, eligible),
        encoding="utf-8",
    )
    print(f"Wrote {len(records)} normalized rows, {len(predictions)} interval rows, and {args.report}")


if __name__ == "__main__":
    main()
