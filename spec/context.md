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

## Progress against the original goal

The project now has reusable ingestion and evaluation scripts, two versioned raw sources, a documented cohort, statistical and pooled ML benchmarks, and chronological and geographical error estimates for two aggregate surveillance indicators. This covers the initial core forecasting and generalization questions on the legacy data. Real-time evaluation remains unverified. Forecast uncertainty, calibration, missing-report sensitivity, scientific validation, the published genomic literature review, the dashboard/API, and the manuscript are pending.

## Next steps

1. Validate the count-backed xMart definitions against the GHO series, then normalize xMart as a separate modelling snapshot. Keep 2024 outcomes out of model and interval-method selection.
2. Build and evaluate forecast intervals using earlier folds for calibration, then score coverage and interval width on the reserved 2024 targets.
3. Complete scientific interpretation and reporting limitations before integrating forecasts into the research dashboard and manuscript.
