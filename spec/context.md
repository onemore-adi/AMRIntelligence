# AMR Intelligence project context

## 12 December 2026 · Initialization

- Read [the project specification](init.md) and used the existing BioTech directory as the project root. Created the proposed data, documentation, notebook, source, configuration, test, report, API and frontend directories.
- Downloaded and preserved two official WHO GHO JSON exports for the GLASS-derived SDG 3.d.2 indicators. Validated 1,005 national indicator-year records across 103 reporting entities for 2016–2023. Checked for pagination, duplicate keys and out-of-range rates. Both exports omit tested and resistant counts. [Sources, coverage and checksums](../data/README.md).
- Started the [data dictionary](../docs/data_dictionary.md) and [scientific review notes](../docs/scientific_validation.md). Added Git ignore rules for raw and processed data, environments and generated artifacts.
- The broader 2016–2024 WHO GLASS dashboard export is pending. The dashboard was unreachable in both the terminal and browser, so the two GHO indicators are the initial dataset for feasibility work. [WHO GLASS release](https://www.who.int/singapore/news/detail-global/30-11-2026-who-updates-the-global-dashboard-on-antimicrobial-resistance-and-use).
- Local Git initialization was blocked by write restrictions on `.git`.

## 12 December 2026 · Exploratory analysis

- Added a reproducible [EDA script](../src/evaluation/eda.py) and generated the [coverage and feasibility report](../reports/eda.md). Run `python3 src/evaluation/eda.py` from the project root.
- Only 12 E. coli series and 13 MRSA series have numeric reports for all eight years. Each indicator has 17 series with at least one internal reporting gap.
- For a provisional 2023 offline holdout, 81 E. coli and 83 MRSA series have both the 2022 input and the 2023 target. Requiring four consecutive training years reduces those counts to 48 and 45. The report includes the distribution across WHO regions.
- The raw snapshots omit tested and resistant counts. Reporting-entity summaries use equal weights, and the absence of release vintages limits what the holdout can establish about real-time forecasting.

## 12 December 2026 · Statistical baselines

- Normalized all 1,005 observations into a snapshot-specific CSV with source update timestamps, WHO regions, and explicit missing-count flags. Used CSV because the environment lacks Parquet and DuckDB support.
- Implemented one-year persistence and four statistical alternatives. Saved 555 prediction rows across 2020–2023. Comparisons within each indicator and year score identical target rows and use only years before the target. [Evaluation report](../reports/statistical_baselines.md).
- On the full eligible 2023 cohort, persistence MAE was 4.51 percentage points for E. coli (81 targets) and 7.24 for MRSA (83 targets).
- On the matched 2023 cohort, exponential smoothing had the lowest E. coli MAE (2.52 versus 3.19 for persistence, 48 targets). It beat persistence in all four E. coli folds. MRSA persistence had the lowest MAE in three of four folds, including 2023 (4.37, 45 targets).

## 12 December 2026 · Pooled modelling, transfer, and release audit

- Benchmarked two pooled Ridge models using three annual resistance lags per entity. Selected penalties on 2020–2022 rolling folds. The 2023 baseline results had already been inspected, so 2023 is a fixed exploratory comparison year.
- Held out all reporting entities in each of the six WHO regions from pooled fits and penalty selection. Used those entities' local lag history at prediction time. Both designs score Ridge and the five statistical comparators on identical rows. [Pooled forecasts](../reports/pooled_forecasts.md).
- The best 2023 Ridge MAEs for E. coli were 2.90 pp in the chronological split and 2.79 pp in the regional holdout, compared with 3.19 pp for persistence and 2.52 pp for exponential smoothing. For MRSA, the best Ridge MAEs were 4.44 and 4.87 pp, compared with 4.37 pp for persistence.
- Retrieved the two matching all-age bloodstream series from WHO's broader 2016–2024 xMart release. Checked resistant and interpretable-test counts against all 1,329 reported rates, including 207 from 2024. The refreshed legacy GHO exports matched their saved checksums.
- Confirmed dashboard publication dates and current relay commit timestamps. The public xMart extract contains no earlier versions of the selected rows. Rates differ between xMart and GHO for some matched country-years, so differences require a comparability review and cannot be assigned to specific revisions. [GLASS release audit](../reports/glass_release_audit.md).

## Count-backed forecasts and uncertainty calibration

- Normalized 1,330 country–indicator–year rows from the xMart snapshot, preserving 1,329 rates with verified counts plus one zero-test row with missing prevalence. The xMart forecasts use a single source throughout.
- Chose point models using the 2020–2022 folds, calibrated 90% residual intervals on 2023, and evaluated once on the reserved 2024 outcomes. Both models and persistence were scored on matched targets with four consecutive prior years. [2024 interval evaluation](../reports/forecast_intervals.md).
- For E. coli, the selected three-year moving average reached 5.58 pp MAE and 88.7% coverage on 71 targets, with a mean interval width of 21.38 pp. Persistence reached 5.80 pp MAE and 84.5% coverage on the same rows.
- For MRSA, persistence was selected and reached 8.73 pp MAE and 85.7% coverage on 70 targets, with a mean interval width of 34.16 pp. Lower test-volume groups had lower coverage for both indicators.

## Progress against the original goal

Data ingestion, count validation, statistical baselines, pooled Ridge comparisons, and temporal and geographic evaluation are reproducible for two aggregate surveillance indicators. The first count-backed uncertainty evaluation is complete. Empirical coverage fell below the nominal 90% target across both selected models. The xMart evaluation is retrospective because release vintages remain unavailable.

## Missing reports and volume-aware intervals

- Evaluated 2022 and 2023 with model selection before each calibration year and calibration in the year immediately preceding assessment. Kept the saved 2024 benchmark report and prediction CSV intact and verified their checksums.
- Withholding the latest report and switching to last-available persistence increased MAE by 1.19 pp for E. coli and 1.62 pp for MRSA. Withholding both latest reports increased MAE by 0.95 and 4.27 pp respectively on the same originally complete cohorts.
- On observed histories, volume-aware intervals reduced mean widths from 31.41 to 28.27 pp for E. coli and from 35.71 to 24.59 pp for MRSA. Coverage declined from 97.3% to 92.0% and from 90.6% to 86.8% respectively. High-volume groups fell below 90% coverage for both indicators.
- Volume-aware intervals improved the combined interval score for both indicators, with a coverage trade-off. The two-bin method is a development result, and pooled intervals are the reference. [Sensitivity and calibration report](../reports/missing_reports_and_volume_intervals.md).

## Actual reporting gaps and external volume validation

- Scored 358 reported xMart outcomes in 2022–2023 with at least one prior rate. When the latest year was missing, last-available MAE was 9.17 pp for E. coli (10 outcomes) and 18.46 pp for MRSA (11 outcomes). The internal-gap groups also had elevated errors and small samples.
- The smooth test-volume method reduced pooled interval widths from 33.91 to 24.10 pp for E. coli and from 39.94 to 36.74 pp for MRSA. Combined coverage was 90.5% and 94.4%. Coverage remained below nominal for several actual-gap groups and for lower-volume E. coli reporters. [Actual-gap results](../reports/actual_reporting_gaps.md).
- The public WHO release check did not identify a newer matching GLASS year. Used the independent 2025 EARS-Net publication for a European cross-release test, with GLASS 2020–2022 development, 2023 calibration and 2024 values available only as predictors.
- On 22 matched countries per indicator, smooth intervals achieved 100.0% coverage at 13.47 pp mean width for E. coli and 95.5% at 19.38 pp mean width for MRSA. Pooled widths were 32.40 and 37.74 pp, both at 100.0% coverage. The EARS-Net specimen scope is broader and the releases can share national reporting systems. [External evaluation](../reports/ears_net_2025_validation.md).
- Verified the original 2024 benchmark report and predictions by checksum.

## Recency adjustment

- Compared a fitted report-age multiplier for stale histories and a separate internal-gap multiplier with smooth volume-only intervals. All point forecasts and scored targets matched the previous actual-gap benchmark.
- Fitted the adjustment using 2020 for the 2022 fold and 2020–2021 for the 2023 fold, with separate 2021 and 2022 calibration years. The development folds contained only 1–7 cases per gap type and indicator.
- Coverage remained 162/179 for E. coli and 169/179 for MRSA. On observed-gap histories, coverage remained 11/15 and 18/23 respectively. The adjustment increased mean gap-group widths from 26.26 to 27.28 pp and from 43.26 to 44.40 pp.
- Retained smooth volume-only as the comparator given the absence of coverage gains. Verified the original 2024 report and prediction checksums. [Recency evaluation](../reports/recency_intervals.md).

## Scientific validation, literature, and dashboard

- Completed a scientific evidence and limitations review covering the resistance denominator, selection and release timing, scope of the observed-gap comparisons, and comparability of the European transfer check. [Scientific validation](../docs/scientific_validation.md).
- Completed a targeted literature review of official surveillance methods, model benchmarking, uncertainty under distribution shift, and published genomic phenotyping evaluation. [Literature review](../docs/literature/forecasting_review.md).
- Built AMR Observatory with a country and indicator explorer, counts and visible missing years, the original 2024 uncertainty benchmark, matched regional and model comparisons, actual-gap results, the external EARS-Net assessment, and downloadable reports. It runs locally or as one offline HTML file.
- Verified the two original 2024 benchmark checksums. The dashboard checks them before serving or exporting the benchmark. [Saved 2024 benchmark](../reports/forecast_intervals.md).

## Manuscript draft and demonstration

- Drafted an introduction, methods, results, discussion, and reproducibility statement covering the original GLASS benchmark, actual reporting gaps, recency experiments, and 2025 EARS-Net external evaluation. [Manuscript](../docs/research_manuscript.md).
- Prepared an offline dashboard and a five-minute walkthrough with verification cues, a reporting-gap example, the external comparison, and links to study reports. [Dashboard demo](../docs/dashboard_demo.md).
- Verified the archived 2024 benchmark report and prediction file by checksum.

## Next steps

1. Review the manuscript with collaborators and supply the authorship and institutional declarations required for submission.
2. Reassess reporting-gap coverage when a later comparable release provides a larger cohort.
