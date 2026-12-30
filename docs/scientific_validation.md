# Scientific validation of the surveillance forecasts

## Validated use

This project evaluates one-year-ahead forecasts of reported resistance percentages in two national or territorial bloodstream surveillance series. The dashboard is a retrospective research interface. Its primary uncertainty benchmark is the original 2024 GLASS xMart evaluation with a 90% nominal interval target. [2024 holdout](../reports/forecast_intervals.md).

| Claim checked | Evidence | Limit on interpretation |
| --- | --- | --- |
| xMart rates correspond to the supplied counts | All 1,329 available percentages were reproduced by the corresponding resistant count divided by the positive interpretable AST count. The zero-test row retains a missing percentage. | These are percentages among tests captured by the surveillance system. Site coverage, case mix and laboratory practices can differ. |
| A 2024 retrospective point forecast can be evaluated | Point model selection uses 2020–2022 and interval calibration uses 2023. The matched 2024 cohort includes 71 of 104 E. coli and 70 of 103 MRSA reporters. | Four consecutive inputs restrict the cohort. Per-observation public release dates and prior values are unavailable. |
| Nominal and measured coverage can be compared | The original 2024 intervals covered 63/71 E. coli outcomes and 60/70 MRSA outcomes. | Coverage applies to the scored cohort and year. Nominal 90% coverage is a calibration target. |
| Natural reporting gaps are associated with degraded forecasts | With the latest year missing, mean absolute error was 9.17 pp for E. coli and 18.46 pp for MRSA. Smooth intervals covered 8/10 and 8/11 outcomes. | These groups are small and contain different entities. The gap comparison does not identify a causal effect. |
| The tested recency multiplier changed interval widths | Across 358 paired pre-2024 forecasts, the recency rule covered the same outcomes as the smooth volume-only rule. | Only 1–7 development examples were available per gap type and indicator in each fit. |
| A later European release offers an external check | Smooth intervals covered 22/22 E. coli and 21/22 MRSA outcomes in matched 2025 EARS-Net countries. | The sources can share national reporting systems. EARS-Net includes blood and cerebrospinal fluid. The external cohort has limited geographic scope. |

The count audit, reported results, and construct definitions support the checks above. [GLASS source audit](../reports/glass_release_audit.md) · [Actual gaps](../reports/actual_reporting_gaps.md) · [Recency assessment](../reports/recency_intervals.md) · [EARS-Net transfer](../reports/ears_net_2025_validation.md) · [WHO SDG metadata](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751) · [ECDC methods](https://www.ecdc.europa.eu/en/about-us/networks/disease-networks-and-laboratory-networks/ears-net-data).

## Display and interpretation rules

- Label historical values as crude surveillance percentages, with tested and resistant counts at the same entity-year and indicator.
- Break the trend line at an absent observation and display the missing year explicitly. Keep a reported zero separate from a missing report and a row with zero tests.
- Display forecast intervals as bounds for a later reported rate. Show coverage and its denominator. Keep the 2024 benchmark distinct from pre-2024 interval experiments and the 2025 EARS-Net assessment.
- Identify geographic comparisons as held-out WHO-region results on the legacy GHO snapshot. The pooled fit and its penalty selection excluded the region under evaluation. Local lagged observations were available at scoring.
- Interpret national strata and regional MAE as surveillance summaries. Validation of treatment decisions, individual patient outcomes, or real-time operational forecasts would require different evidence.

## Review scope

This review checks data definitions, evaluation logic, and the claims the current results support. Source-level case ascertainment, site changes, and earlier release vintages remain unverified. The published evidence and its implications for this project are documented in the [literature review](literature/forecasting_review.md).
