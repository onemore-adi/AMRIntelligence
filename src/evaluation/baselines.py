"""Normalize the WHO snapshot and evaluate one-year-ahead statistical baselines."""
import argparse
import csv
from dataclasses import dataclass
from math import sqrt
from pathlib import Path
from statistics import fmean

from src.evaluation.eda import INDICATORS, PROJECT, load_series, table
from src.models.statistical import ALPHA, MODELS, predict


SNAPSHOT = PROJECT / "data/raw/who-gho-sdg-3d2-2026-12-12"
HISTORY_YEARS = 4
OBSERVATION_FIELDS = (
    "region", "year", "category", "tested", "resistant", "prevalence", "source",
    "quality_flag", "who_region", "who_region_code", "source_updated_at",
)
FORECAST_FIELDS = (
    "country", "who_region", "category", "target_year", "observed_pct",
    "consecutive_training_years", *MODELS,
)


@dataclass(frozen=True)
class Forecast:
    country: str
    region: str
    category: str
    year: int
    actual: float
    history_years: int
    predictions: dict[str, float]

    def csv_row(self):
        return (
            self.country, self.region, self.category, self.year, self.actual,
            self.history_years, *(self.predictions.get(model) for model in MODELS),
        )


def normalized_rows(raw, snapshot_name):
    for category, series in raw.items():
        for country, records in sorted(series.items()):
            for year, observation in sorted(records.items()):
                rate = observation.percentage
                flag = "counts_unavailable" if rate is not None else "counts_and_rate_unavailable"
                yield (
                    country, year, category, None, None,
                    None if rate is None else rate / 100,
                    f"WHO GHO/{snapshot_name}/{category}", flag, observation.region,
                    observation.region_code, observation.source_updated_at,
                )


def evaluate(raw, target_years):
    for year in target_years:
        for category, series in raw.items():
            for country, records in sorted(series.items()):
                target = records.get(year)
                if target is None or target.percentage is None:
                    continue
                history = []
                input_year = year - 1
                while input_year in records and records[input_year].percentage is not None:
                    history.append(records[input_year].percentage)
                    input_year -= 1
                if not history:
                    continue
                forecasts = {"persistence": history[0]}
                if len(history) >= HISTORY_YEARS:
                    forecasts = predict(history[::-1])
                yield Forecast(country, target.region, category, year, target.percentage, len(history), forecasts)


def scores(rows, model):
    errors = [row.predictions[model] - row.actual for row in rows]
    return fmean(map(abs, errors)), sqrt(fmean(error ** 2 for error in errors))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(fields)
        writer.writerows(rows)


def make_report(raw, snapshot_name, target_years, forecasts):
    holdout = target_years[-1]
    persistence, comparisons, rolling, regional = [], [], [], []
    for category, label in INDICATORS.items():
        target_rows = [row for row in forecasts if row.category == category and row.year == holdout]
        target_count = sum(
            holdout in records and records[holdout].percentage is not None
            for records in raw[category].values()
        )
        results = tuple(f"{value:.2f}" for value in scores(target_rows, "persistence")) if target_rows else ("—", "—")
        persistence.append((label, len(target_rows), target_count, *results))

        for year in target_years:
            common = [row for row in forecasts if row.year == year and row.category == category
                      and row.history_years >= HISTORY_YEARS]
            if not common:
                continue
            results = {model: scores(common, model) for model in MODELS}
            rolling.append((year, label, len(common), *(f"{mae:.2f}" for mae, _ in results.values())))
            if year == holdout:
                reference = results["persistence"][0]
                for model, (mae, rmse) in results.items():
                    comparisons.append((label, MODELS[model], len(common), f"{mae:.2f}",
                                        f"{rmse:.2f}", f"{mae - reference:+.2f}"))

        for region in sorted({row.region for row in target_rows}):
            subset = [row for row in target_rows if row.region == region]
            mae, rmse = scores(subset, "persistence")
            regional.append((label, region, len(subset), f"{mae:.2f}", f"{rmse:.2f}"))

    rolling.sort(key=lambda row: row[0])
    return "\n\n".join([
        "# Statistical baseline evaluation",
        f"Snapshot `{snapshot_name}`. This is a retrospective, one-year-ahead evaluation. "
        "Each reporting entity contributes one equally weighted observation per indicator and target year. "
        "The snapshot omits tested and resistant counts. MAE and RMSE use percentage points (pp). "
        "See [data provenance](../data/README.md) and the [coverage audit](eda.md).",
        f"## {holdout} persistence on all eligible targets",
        f"Persistence predicts the reported {holdout - 1} percentage. Both years must have a numeric observation.",
        table(["Indicator", "Scored", "Target reporters", "MAE (pp)", "RMSE (pp)"], persistence),
        f"## {holdout} matched comparison",
        f"All models use identical target rows with at least {HISTORY_YEARS} consecutive years ending in {holdout - 1}. "
        "The historical mean and linear trend use the full consecutive history. "
        f"The moving average uses the last three observations. Exponential smoothing uses fixed alpha {ALPHA} "
        "and starts at the first observation. Linear predictions are clipped to 0–100%. "
        "A negative MAE difference indicates an improvement over persistence.",
        table(["Indicator", "Model", "Scored", "MAE (pp)", "RMSE (pp)", "MAE minus persistence (pp)"], comparisons)
        if comparisons else "No rows met the shared history requirement.",
        "## Rolling chronological holdouts",
        "Each fold uses only years preceding the target, with no interpolation across gaps. "
        "MAE is measured on the matched cohort for each indicator and year.",
        table(["Target", "Indicator", "Scored", *MODELS.values()], rolling)
        if rolling else "No folds met the shared history requirement.",
        f"## {holdout} persistence by WHO region",
        "The region comes from the target record. Small groups have limited precision.",
        table(["Indicator", "WHO region", "Scored", "MAE (pp)", "RMSE (pp)"], regional),
        "## Interpretation",
        "Use earlier folds for model selection and record any use of the latest holdout for design decisions. "
        "The current snapshot may contain revisions after a forecast date. Evaluating real-time availability requires "
        "release vintages. Geographic transfer requires a separate holdout of entire entities or regions.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/statistical_baselines.md")
    args = parser.parse_args()

    raw = {code: load_series(args.snapshot / f"{code}.json", code) for code in INDICATORS}
    years = {year for series in raw.values() for records in series.values() for year in records}
    if len(years) < 2:
        parser.error("The snapshot needs at least two reporting years")
    last_year = max(years)
    target_years = range(min(min(years) + HISTORY_YEARS, last_year), last_year + 1)
    forecasts = list(evaluate(raw, target_years))
    if not forecasts:
        parser.error("No eligible targets in the evaluation years")

    destination = args.output_dir / args.snapshot.name
    observations = list(normalized_rows(raw, args.snapshot.name))
    write_csv(destination / "observations.csv", OBSERVATION_FIELDS, observations)
    write_csv(destination / "baseline_predictions.csv", FORECAST_FIELDS,
              (row.csv_row() for row in forecasts))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(make_report(raw, args.snapshot.name, target_years, forecasts), encoding="utf-8")
    print(f"Wrote {len(observations)} observations, {len(forecasts)} forecast rows, and {args.report}")


if __name__ == "__main__":
    main()
