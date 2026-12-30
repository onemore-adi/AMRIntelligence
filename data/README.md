# Surveillance data

## WHO GHO SDG 3.d.2 snapshot

Retrieved on 12 December 2026 from the World Health Organization Global Health Observatory (GHO) OData API. The raw JSON payloads are in `raw/who-gho-sdg-3d2-2026-12-12/`. They contain national, annual surveillance proportions for the two GLASS-derived SDG 3.d.2 indicators.

| Indicator | API source | Rows | Reporting entities | Years | SHA-256 |
| --- | --- | ---: | ---: | --- | --- |
| Third-generation cephalosporin resistance in *E. coli* bloodstream infections | [AMR_INFECT_ECOLI.json](https://ghoapi.azureedge.net/api/AMR_INFECT_ECOLI) | 506 | 100 | 2016–2023 | `00134c74bbc8fde9ad9d2faae2e86c1dd86f7cbd99f3051f3a4cdafd633bd349` |
| Methicillin resistance in *S. aureus* bloodstream infections | [AMR_INFECT_MRSA.json](https://ghoapi.azureedge.net/api/AMR_INFECT_MRSA) | 499 | 101 | 2016–2023 | `505a847a4c1558f0a385840383bf35f910f0fc4e682b4696cd1032b07bcaa296` |

Both responses had a single page, unique country–year keys within each indicator, and numeric percentages within 0–100. Together they cover 103 distinct reporting entities. Neither payload includes tested or resistant counts.

To retrieve a fresh copy from the project root on macOS, run the commands below. The API serves its current data. Use a new directory for each retrieval and record new hashes and coverage in this file.

```sh
(
set -eu
snapshot=$(mktemp -d "data/raw/who-gho-sdg-3d2-$(date +%F)-XXXXXX")
for indicator in AMR_INFECT_ECOLI AMR_INFECT_MRSA; do
  curl --fail --silent --show-error --location --retry 2 \
    "https://ghoapi.azureedge.net/api/$indicator" \
    --output "$snapshot/$indicator.json.part"
  mv "$snapshot/$indicator.json.part" "$snapshot/$indicator.json"
done
shasum -a 256 "$snapshot"/*.json
)
```

Credit the World Health Organization, the indicator title, the access date, and the reporting countries or areas. The [GHO dataset terms](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions) describe public-health reuse and attribution. The separate data.who.int indicator pages have their own [dataset terms](https://data.who.int/about/data/terms-and-conditions). Review the terms for the selected export before distributing a modified dataset.

WHO's November 2026 dashboard release covers 2016–2024 and a broader set of surveillance categories. This GHO snapshot supports the initial feasibility audit for two bloodstream-infection indicators. [WHO GLASS release](https://www.who.int/singapore/news/detail-global/30-11-2026-who-updates-the-global-dashboard-on-antimicrobial-resistance-and-use), [SDG 3.d.2 methods](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751).

## Normalized snapshot and baseline predictions

Run `python3 -m src.evaluation.baselines` from the project root. The script preserves observed country–indicator–year rows in `processed/who-gho-sdg-3d2-2026-12-12/observations.csv`. Blank counts represent unavailable values. Prevalence uses a 0–1 scale. The file retains the source update timestamp and WHO region metadata.

The adjacent `baseline_predictions.csv` contains one row per scored country, indicator and target year. The target and model predictions use a 0–100 percentage scale. Alternative predictions are blank when fewer than four consecutive prior years are available. Both CSV files can be generated with the Python standard library. See the [statistical baseline report](../reports/statistical_baselines.md) for the cohorts and metrics.

## WHO GLASS xMart count snapshot

On 12 December 2026, the public WHO xMart endpoint returned the 2016–2024 all-age blood results for the two organism–antibiotic combinations under review. The raw payload is at `raw/who-glass-xmart-sdg-3d2-2026-12-12/glass_sdg_cta.json`. It preserves the reporting year, country, percentage, resistant count, interpretable AST denominator, and relay commit and version fields. The [source audit](../reports/glass_release_audit.md) records the exact query, checksum and differences from legacy GHO. The forecasting reports use the original GHO snapshot for consistent comparisons.

Run `python3 -m src.uncertainty.intervals` to write `observations.csv` and `forecast_intervals_2024.csv` under `processed/who-glass-xmart-sdg-3d2-2026-12-12/`. The normalized table preserves measured prevalence on a 0–1 scale and keeps the available integer counts, including the source's zero-test row with a blank prevalence. The prediction file uses percentages and includes the previous year's tested count for coverage diagnostics. [2024 interval evaluation](../reports/forecast_intervals.md).

## 2025 EARS-Net external outcomes

The ECDC country annex is saved at `raw/ecdc-ears-net-2025/countries.pdf`. The evaluator extracts the country percentages and tested counts for 2021–2025 from the invasive-isolate percentage tables. The extracted table includes the PDF page for each value. The 2025 percentages are external outcomes, and all forecast inputs and calibration data come from GLASS. The two sources have different specimen scopes and can share contributing surveillance systems. [ECDC release and annex](https://www.ecdc.europa.eu/en/publications-data/antimicrobial-resistance-eueea-ears-net-annual-epidemiological-report-2025).
