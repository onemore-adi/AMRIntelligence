"""Evaluate pooled Ridge forecasts in chronological and WHO-region holdouts."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean

from src.evaluation.baselines import HISTORY_YEARS, SNAPSHOT, evaluate, scores, write_csv
from src.evaluation.eda import INDICATORS, PROJECT, load_series, table
from src.models.ridge import Ridge
from src.models.statistical import MODELS

SELECTION_YEARS = (2020, 2021, 2022)
EVALUATION_YEAR = 2023
PENALTIES = (0.1, 1.0, 10.0, 100.0)
RIDGE_MODELS = {"ridge_level": "Ridge level", "ridge_change": "Ridge change"}
ALL_MODELS = MODELS | RIDGE_MODELS


@dataclass(frozen=True)
class Example:
    country: str
    year: int
    region: str | None
    lags: tuple[float, ...]
    actual: float


def entity_regions(raw):
    groups = defaultdict(set)
    for series in raw.values():
        for entity, records in series.items():
            groups[entity].update(obs.region for obs in records.values() if obs.region_code)
    return {entity: next(iter(regions)) for entity, regions in groups.items() if len(regions) == 1}


def examples(series, regions):
    output = []
    for entity, records in sorted(series.items()):
        for year, target in sorted(records.items()):
            input_years = range(year - 1, year - 4, -1)
            if target.percentage is None or any(
                lag_year not in records or records[lag_year].percentage is None for lag_year in input_years
            ):
                continue
            lags = tuple(records[lag_year].percentage for lag_year in input_years)
            output.append(Example(entity, year, regions.get(entity), lags, target.percentage))
    return output


def training_rows(data, year, excluded_region):
    return [
        row for row in data if row.year < year
        and (excluded_region is None or (row.region is not None and row.region != excluded_region))
    ]


def ridge_predictions(training, target_rows, model, penalty):
    change = model == "ridge_change"
    target_values = [row.actual - row.lags[0] if change else row.actual for row in training]
    fit = Ridge.fit([row.lags for row in training], target_values, penalty)
    return [
        min(100, max(0, fit.predict(row.lags) + (row.lags[0] if change else 0)))
        for row in target_rows
    ]


@dataclass
class Scored:
    category: str
    year: int
    entity: str
    region: str | None
    training_rows: int
    actual: float
    predictions: dict[str, float]


def select_penalties(data, targets, category, held_out_region):
    development = {}
    for year in SELECTION_YEARS:
        train = training_rows(data, year, held_out_region)
        validation = [row for row in targets if row.year == year]
        if not train or not validation:
            raise ValueError(f"{category}, {held_out_region}, {year}: empty development cohort")
        development[year] = train, validation

    selected = {}
    diagnostics = []
    for model in RIDGE_MODELS:
        candidates = {}
        for penalty in PENALTIES:
            annual = []
            for train, validation in development.values():
                predictions = ridge_predictions(train, validation, model, penalty)
                annual.append(fmean(abs(row.actual - prediction) for row, prediction in zip(validation, predictions)))
            candidates[penalty] = annual
        selected[model] = min(PENALTIES, key=lambda penalty: fmean(candidates[penalty]))
        for penalty, annual in candidates.items():
            diagnostics.append((category, held_out_region, model, penalty, *annual,
                                fmean(annual), penalty == selected[model]))
    return selected, diagnostics


def assess(raw, regional):
    region_map = entity_regions(raw)
    scored = []
    tuning = []
    for category, series in raw.items():
        data = examples(series, region_map)
        target_years = (*SELECTION_YEARS, EVALUATION_YEAR)
        baseline = {
            (row.country, row.year): row
            for row in evaluate({category: series}, target_years) if row.history_years >= HISTORY_YEARS
        }
        targets = [row for row in data if (row.country, row.year) in baseline]
        held_out_regions = sorted({
            row.region for row in targets if row.year == EVALUATION_YEAR and row.region
        }) if regional else [None]
        if not held_out_regions:
            raise ValueError(f"{category}: no geographic assessment targets")
        for region in held_out_regions:
            # An outer region contributes neither tuning targets nor fitting rows.
            development_targets = training_rows(targets, EVALUATION_YEAR, region)
            selected, diagnostics = select_penalties(data, development_targets, category, region)
            tuning.extend(diagnostics)
            for year in (EVALUATION_YEAR,) if regional else target_years:
                train = training_rows(data, year, region)
                test = [row for row in targets if row.year == year and (region is None or row.region == region)]
                predictions = {
                    model: ridge_predictions(train, test, model, penalty)
                    for model, penalty in selected.items()
                }
                for index, row in enumerate(test):
                    comparison = baseline[row.country, year].predictions.copy()
                    comparison.update({model: values[index] for model, values in predictions.items()})
                    scored.append(Scored(category, year, row.country, row.region, len(train), row.actual, comparison))
    return scored, tuning


def report(snapshot, results):
    sections = [
        "# Pooled Ridge benchmark and geographic transfer",
        f"Snapshot `{snapshot}`. These are retrospective forecasts against reported resistance percentages. "
        "The 2023 statistical baseline results were already inspected before this benchmark. "
        "2023 is a fixed comparison year and an exploratory holdout. "
        "Release vintages are required to establish which historical values were available in real time.",
        "## Evaluation design",
        "Each Ridge model pools reporting entities within one indicator. Ridge level predicts the target percentage. "
        "Ridge change predicts the change from the last observation and adds it back. "
        "Both use the three immediately preceding annual percentages. "
        "Every fit uses training target years strictly before the scored year, and scaling uses only the fit rows. "
        "Forecasts are clipped to 0–100%.",
        "Within each design and indicator, the penalty minimizes mean annual MAE over the 2020–2022 folds. "
        "The selected penalty is fixed for 2023. Scored rows have four consecutive training years, "
        "which gives all statistical comparators identical target rows. "
        "Errors are equally weighted by reporting entity within each year.",
        "Geographic folds hold out all entities in one WHO region from pooled training and penalty selection. "
        "For each outer region, the other regions supply the 2020–2022 chronological folds used to select its penalty. "
        "A local lag history remains available at prediction time to every model. "
        "Entities without an unambiguous region assignment are omitted from the geographic design. "
        "This tests transfer to regions with local reporting history.",
    ]
    for design, (rows, tuning) in results.items():
        selection = {(category, model): penalty for category, region, model, penalty, *rest in tuning
                     if region is None and rest[-1]}
        latest = [row for row in rows if row.year == EVALUATION_YEAR]
        development = []
        final = []
        for code, label in INDICATORS.items():
            for year in SELECTION_YEARS:
                fold = [row for row in rows if row.category == code and row.year == year]
                if fold:
                    development.append((label, year, len(fold), *(f"{scores(fold, model)[0]:.2f}" for model in ALL_MODELS)))
            subset = [row for row in latest if row.category == code]
            if subset:
                persistence, _ = scores(subset, "persistence")
                for model, title in ALL_MODELS.items():
                    mae, rmse = scores(subset, model)
                    final.append((label, title, len(subset), selection.get((code, model), "—"),
                                  f"{mae:.2f}", f"{rmse:.2f}", f"{mae - persistence:+.2f}"))

        sections.append(f"## {design}")
        if development:
            sections.extend([
                "Development-fold MAE in percentage points under the selected penalties. These folds informed selection.",
                table(["Indicator", "Year", "N", *ALL_MODELS.values()], development),
            ])
        sections.extend([
            "2023 matched results in percentage points. Geographic penalties vary by outer region and are recorded in the selection CSV.",
            table(["Indicator", "Model", "N", "Penalty", "MAE", "RMSE", "MAE vs persistence"], final),
        ])
        if design == "WHO-region holdout":
            regional = []
            for code, label in INDICATORS.items():
                subset = [row for row in latest if row.category == code]
                for region in sorted({row.region for row in subset}):
                    group = [row for row in subset if row.region == region]
                    regional.append((label, region, len(group), *(f"{scores(group, model)[0]:.2f}" for model in ALL_MODELS)))
            sections.extend([
                "### 2023 geographic MAE by held-out region",
                "The regional sample sizes are small. Each row compares all seven models on the same targets.",
                table(["Indicator", "Held-out WHO region", "N", *ALL_MODELS.values()], regional),
            ])
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/pooled_forecasts.md")
    args = parser.parse_args()
    raw = {code: load_series(args.snapshot / f"{code}.json", code) for code in INDICATORS}
    results = {
        "Chronological holdout": assess(raw, regional=False),
        "WHO-region holdout": assess(raw, regional=True),
    }
    output = args.output_dir / args.snapshot.name
    for tag, (rows, tuning) in zip(("time", "who_region"), results.values()):
        write_csv(output / f"pooled_{tag}_predictions.csv",
                  ("indicator", "target_year", "entity", "who_region", "ridge_training_n", "observed_pct", *ALL_MODELS),
                  ((row.category, row.year, row.entity, row.region, row.training_rows, row.actual,
                    *(row.predictions[model] for model in ALL_MODELS)) for row in rows))
        write_csv(output / f"pooled_{tag}_selection.csv",
                  ("indicator", "held_out_region", "model", "penalty", *SELECTION_YEARS, "mean_development_mae", "selected"), tuning)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report(args.snapshot.name, results), encoding="utf-8")
    print(f"Wrote {args.report} and predictions for {sum(len(rows) for rows, _ in results.values())} scored rows")


if __name__ == "__main__":
    main()
