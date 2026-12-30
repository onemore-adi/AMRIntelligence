# AMR Intelligence

Research project on forecasting population-level antimicrobial resistance from historical aggregate surveillance data. The study compares forecasts with simple baselines and evaluates generalization and uncertainty across time and geography.

- [Project specification](spec/init.md)
- [Progress and next steps](spec/context.md)
- [Dataset sources and provenance](data/README.md)
- [Draft data dictionary](docs/data_dictionary.md)
- [Scientific validation notes](docs/scientific_validation.md)

## Reproduce the exploratory analysis

Run `python3 src/evaluation/eda.py` from the project root with Python 3.10 or later. The script uses the standard library and generates [the EDA report](reports/eda.md). Use `--snapshot` to select a different WHO GHO snapshot and `--holdout` to select another target year.

## Reproduce the statistical baselines

Run `python3 -m src.evaluation.baselines` from the project root with Python 3.10 or later. The script writes the [baseline report](reports/statistical_baselines.md), plus `observations.csv` and `baseline_predictions.csv` under the matching snapshot name in `data/processed/`. Options are listed in `python3 -m src.evaluation.baselines --help`.

## Reproduce the pooled models and source audit

- Run `python3 -m src.evaluation.pooled` for the [chronological and WHO-region benchmark](reports/pooled_forecasts.md). Target-level predictions and penalty-selection results are in the matching processed snapshot directory.
- Run `python3 -m src.ingestion.glass_audit` for the [WHO GLASS release and count audit](reports/glass_release_audit.md). It uses the preserved xMart and legacy GHO snapshots. Use `--download --glass <new-path>` to capture a fresh xMart snapshot.
- Run `python3 -m unittest discover -s tests` to verify the Ridge implementation and the temporal and geographic exclusion rules.

## Reproduce the 2024 interval evaluation

Run `python3 -m src.uncertainty.intervals` to normalize the count-backed xMart snapshot, generate target-level 2024 prediction intervals, and reproduce the [holdout evaluation](reports/forecast_intervals.md).

## Reproduce the pre-2024 sensitivity analysis

Run `python3 -m src.uncertainty.sensitivity` for the [missing-report and volume-aware interval analysis](reports/missing_reports_and_volume_intervals.md). The target-level comparisons are in `data/processed/who-glass-xmart-sdg-3d2-2026-12-12/pre_2024_sensitivity.csv`.

## Reproduce the actual-gap and external evaluations

- Run `python3 -m src.uncertainty.reporting_gaps` for [actual reporting gaps and smooth intervals](reports/actual_reporting_gaps.md).
- Run `python3 -m src.uncertainty.ears_net_validation` for the [2025 EARS-Net transfer evaluation](reports/ears_net_2025_validation.md). The EARS-Net extractor requires Poppler's `pdftotext`. The archived country annex and target-level predictions are under `data/raw/ecdc-ears-net-2025/` and `data/processed/ecdc-ears-net-2025/`, respectively.

## Reproduce the recency evaluation

Run `python3 -m src.uncertainty.recency` for the [recency versus smooth-volume comparison](reports/recency_intervals.md). The paired target rows are in `data/processed/who-glass-xmart-sdg-3d2-2026-12-12/recency_interval_predictions.csv`.

## Research dashboard

The dashboard serves local study artifacts with the Python standard library and renders in a modern browser. It shows the xMart country series, archived 2024 forecasts, legacy GHO model and region comparisons, actual reporting gaps, and the later EARS-Net evaluation.

```sh
python3 -m api.dashboard
```

Open [the local dashboard](http://127.0.0.1:8050/). To create a self-contained HTML copy that opens directly in a browser, run `python3 -m api.dashboard --export amr-research-dashboard.html`. Use a different port with `--port`. The normal launch and the export both verify the original 2024 benchmark checksums before displaying metrics.

The [scientific validation notes](docs/scientific_validation.md) and [literature review](docs/literature/forecasting_review.md) are also available from **Methods & downloads**.

## Manuscript and demo

- [Research manuscript draft](docs/research_manuscript.md) describes the saved 2024 benchmark, observed reporting-gap analysis, and 2025 EARS-Net cross-release evaluation.
- [Five-minute dashboard demo](docs/dashboard_demo.md) provides a presenter script and expected values for each screen.

The dashboard reads preserved local study artifacts. A fresh code checkout also needs the archived input and processed files listed in [data provenance](data/README.md). The dashboard export is built locally from those files.
