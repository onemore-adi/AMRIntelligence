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
