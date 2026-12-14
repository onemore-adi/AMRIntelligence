# WHO GLASS-derived surveillance data audit

Snapshot `who-gho-sdg-3d2-2026-12-12`. Scope covers country, territory or area reports for 2016–2023 in WHO GHO's two SDG 3.d.2 bloodstream-infection indicators. The input contains 103 distinct reporting entities across both indicators. See [data provenance and input checksums](../data/README.md).

## Coverage and missingness

| Indicator | Rows | Entities | Missing rates in reported rows | Full annual history | Internal gap ≥1 year |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 506 | 100 | 0 | 12 | 17 |
| MRSA | 499 | 101 | 0 | 13 | 17 |

An internal gap is a missing usable year between an entity's first and last usable reports. The annual counts below include only reported numeric percentages.

| Year | Third-generation cephalosporin-resistant E. coli | MRSA |
| --- | --- | --- |
| 2016 | 16 | 15 |
| 2017 | 42 | 42 |
| 2018 | 55 | 53 |
| 2019 | 62 | 56 |
| 2020 | 77 | 77 |
| 2021 | 77 | 78 |
| 2022 | 85 | 86 |
| 2023 | 92 | 92 |

## 2023 holdout feasibility

One-year persistence needs usable observations in 2022 and 2023. The longer-history diagnostic requires four consecutive training years (2019–2022) and a usable 2023 target. Eligibility here reflects data coverage.

| Indicator | 2023 reporting entities | Eligible for persistence | Eligible with four training years |
| --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 92 | 81 | 48 |
| MRSA | 92 | 83 | 45 |

Regional coverage in 2023 uses the WHO parent region on each target row. Each cell gives the number of eligible persistence series over the number of target reporters.

| WHO region | Third-generation cephalosporin-resistant E. coli | MRSA |
| --- | --- | --- |
| Africa | 15/20 | 16/20 |
| Americas | 5/5 | 5/5 |
| Eastern Mediterranean | 14/15 | 15/16 |
| Europe | 29/30 | 28/29 |
| South-East Asia | 7/9 | 7/9 |
| Unspecified | 2/2 | 2/2 |
| Western Pacific | 9/11 | 10/11 |

## Reported resistance in 2023

| Indicator | Target-year median (%) | Median matched change (pp) | Median absolute matched change (pp) |
| --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 45.1 | +0.5 | 2.1 |
| MRSA | 35.0 | -0.3 | 2.7 |

Matched changes compare the same reporting entities in 2022 and 2023. Each entity has equal weight because the snapshot omits tested and resistant counts. These are surveillance summaries. They do not estimate global prevalence or establish a trend.

## Interpretation for the first baseline

Use 2023 as a provisional offline holdout and disclose which reporting entities meet each history requirement. Compare methods on identical target rows and show performance by region alongside sample counts. Use separate folds or sensitivity analyses for short and intermittent histories. Verify when inputs became available and whether values were revised before claiming a real-time forecasting evaluation.
