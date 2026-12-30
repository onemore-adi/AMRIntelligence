# Actual reporting gaps and smooth test-volume intervals

Archived snapshot `who-glass-xmart-sdg-3d2-2026-12-12`. The [2024 benchmark](forecast_intervals.md) remains the reference.

## Independent release check

The xMart request for years after 2024 returned 0 matching rows. The corresponding historical control returned 0 rows. The empty historical control makes the API probe inconclusive. The public global AMR relay lists years through 2024. The latest matching WHO dashboard release located covers 2016–2024. The analysis uses earlier folds of the archived snapshot, with a [separate 2025 EARS-Net evaluation](ears_net_2025_validation.md). [WHO release](https://www.who.int/news/item/30-11-2026-who-updates-the-global-dashboard-on-antimicrobial-resistance-and-use) · [Post-2024 API query](https://xmart-api-public.who.int/DATA_/RELAY_GLASS_AMR_CTA?%24filter=IND_GRP_CODE+eq+%27AMR_CTA_SDG_IND%27+and+DIM_GEO_CODE_TYPE+eq+%27COUNTRY%27+and+DIM_MEMBER_1_CODE+eq+%27BLOOD%27+and+DIM_MEMBER_4_CODE+eq+%27Total%27+and+%28%28DIM_MEMBER_2_CODE+eq+%27Escherichia+coli%27+and+DIM_MEMBER_3_CODE+eq+%27Third-generation+cephalosporins%27%29+or+%28DIM_MEMBER_2_CODE+eq+%27Staphylococcus+aureus%27+and+DIM_MEMBER_3_CODE+eq+%27Methicillin%27%29%29+and+IND_CODE+in+%28%27PERCENTAGERESISTANCE%27%2C%27PERCENTAGERESISTANT%27%2C%27PERCENTAGEINTERPRETABLEAST%27%29+and+DIM_TIME+gt+%272024%27&%24select=DIM_GEO_CODE_ISO3%2CDIM_GEO_CODE_M49%2CDIM_GEO_CODE_TYPE%2CDIM_TIME%2CDIM_MEMBER_1_CODE%2CDIM_MEMBER_2_CODE%2CDIM_MEMBER_3_CODE%2CDIM_MEMBER_4_CODE%2CIND_CODE%2CIND_GRP_CODE%2CVALUE_NUMERIC%2COBSERVATION_STATUS%2CSys_FirstCommitDateUtc%2CSys_CommitDateUtc%2CSys_Version&%24count=true).

## Actual reporting histories

Score every reported target with at least one earlier numeric report. Use the selected point model on four consecutive prior years and the latest available rate otherwise. A short history begins late and is continuous. An internal gap is a missing year after the entity began reporting, with the latest year present. The latest-year-missing group has a last observation at least two years old. Group comparisons describe different reporting entities and histories.

| Indicator | Target year | Model with full history | Reported | Scored | Development N | Calibration N | Smooth reference count | Volume exponent | Two-bin cutoff | Smooth residual radius |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | Historical mean | 90 | 84 | 70 | 80 | 291.5 | 0.271 | 179 | 12.35 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Exponential smoothing | 97 | 95 | 150 | 84 | 252 | 0.285 | 207.5 | 9.83 |
| MRSA | 2022 | Linear trend | 89 | 84 | 68 | 79 | 266.5 | 0.324 | 195 | 22.74 |
| MRSA | 2023 | Persistence | 98 | 95 | 147 | 84 | 236 | 0.311 | 220.5 | 14.04 |

| Indicator | History | N | Mean input age (years) | Last-available MAE (pp) | Selected rule MAE (pp) |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Four consecutive years | 112 | 1.00 | 4.87 | 4.68 |
| Third-generation cephalosporin-resistant E. coli | Short history | 52 | 1.00 | 8.04 | 8.04 |
| Third-generation cephalosporin-resistant E. coli | Internal gap | 5 | 1.00 | 20.21 | 20.21 |
| Third-generation cephalosporin-resistant E. coli | Latest year missing | 10 | 2.70 | 9.17 | 9.17 |
| MRSA | Four consecutive years | 106 | 1.00 | 5.81 | 6.18 |
| MRSA | Short history | 50 | 1.00 | 9.96 | 9.96 |
| MRSA | Internal gap | 12 | 1.00 | 16.55 | 16.55 |
| MRSA | Latest year missing | 11 | 2.36 | 18.46 | 18.46 |

## Interval comparison

The three methods use identical point forecasts and calibrate on the immediately preceding year. Point models and volume exponents use only earlier development folds. The smooth method estimates the nonnegative inverse log-volume slope of log(1 + absolute residual), capped at 0.5. It scales radii by (reference test count / last observed test count) raised to that exponent, with a continuous factor bounded to 0.5–2. The reference is the median development count. Calibrate ranked residuals after dividing them by that factor, then rescale for the target using its latest prior count. The nominal target is 90%. Lower interval scores represent narrower intervals or fewer and smaller misses.

| Indicator | Method | Coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Pooled | 165/179 (92.2%) | 33.91 | 55.00 |
| Third-generation cephalosporin-resistant E. coli | Two-bin | 158/179 (88.3%) | 30.40 | 42.32 |
| Third-generation cephalosporin-resistant E. coli | Smooth | 162/179 (90.5%) | 24.10 | 42.98 |
| MRSA | Pooled | 158/179 (88.3%) | 39.94 | 64.23 |
| MRSA | Two-bin | 162/179 (90.5%) | 36.32 | 58.57 |
| MRSA | Smooth | 169/179 (94.4%) | 36.74 | 57.40 |

| Indicator | Target year | Method | Coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | Pooled | 79/84 (94.0%) | 38.27 | 68.41 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Pooled | 86/95 (90.5%) | 30.06 | 43.14 |
| Third-generation cephalosporin-resistant E. coli | 2022 | Two-bin | 73/84 (86.9%) | 35.25 | 51.19 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Two-bin | 85/95 (89.5%) | 26.11 | 34.47 |
| Third-generation cephalosporin-resistant E. coli | 2022 | Smooth | 77/84 (91.7%) | 27.44 | 53.78 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Smooth | 85/95 (89.5%) | 21.15 | 33.43 |
| MRSA | 2022 | Pooled | 73/84 (86.9%) | 37.18 | 53.32 |
| MRSA | 2023 | Pooled | 85/95 (89.5%) | 42.38 | 73.88 |
| MRSA | 2022 | Two-bin | 81/84 (96.4%) | 44.36 | 46.90 |
| MRSA | 2023 | Two-bin | 81/95 (85.3%) | 29.21 | 68.89 |
| MRSA | 2022 | Smooth | 84/84 (100.0%) | 45.48 | 45.48 |
| MRSA | 2023 | Smooth | 85/95 (89.5%) | 29.02 | 67.93 |

## Coverage by reporting gap and prior volume

Volume groups use each fold’s two-bin calibration cutoff for comparable reporting. The smooth method does not use the cutoff. Small groups and potentially repeated reporting entities limit comparisons.

| Indicator | Group | Method | Coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Internal gap | Pooled | 3/5 (60.0%) | 29.50 | 213.34 |
| Third-generation cephalosporin-resistant E. coli | Internal gap | Smooth | 3/5 (60.0%) | 28.19 | 182.03 |
| Third-generation cephalosporin-resistant E. coli | Latest year missing | Pooled | 8/10 (80.0%) | 30.11 | 68.00 |
| Third-generation cephalosporin-resistant E. coli | Latest year missing | Smooth | 8/10 (80.0%) | 25.30 | 61.16 |
| Third-generation cephalosporin-resistant E. coli | Lower prior test volume | Pooled | 69/82 (84.1%) | 34.77 | 80.62 |
| Third-generation cephalosporin-resistant E. coli | Lower prior test volume | Two-bin | 77/82 (93.9%) | 55.91 | 71.77 |
| Third-generation cephalosporin-resistant E. coli | Lower prior test volume | Smooth | 68/82 (82.9%) | 34.52 | 72.40 |
| Third-generation cephalosporin-resistant E. coli | Higher prior test volume | Pooled | 96/97 (99.0%) | 33.19 | 33.33 |
| Third-generation cephalosporin-resistant E. coli | Higher prior test volume | Two-bin | 81/97 (83.5%) | 8.83 | 17.41 |
| Third-generation cephalosporin-resistant E. coli | Higher prior test volume | Smooth | 94/97 (96.9%) | 15.30 | 18.10 |
| MRSA | Internal gap | Pooled | 9/12 (75.0%) | 42.47 | 135.63 |
| MRSA | Internal gap | Smooth | 10/12 (83.3%) | 44.50 | 128.55 |
| MRSA | Latest year missing | Pooled | 7/11 (63.6%) | 41.01 | 181.81 |
| MRSA | Latest year missing | Smooth | 8/11 (72.7%) | 41.92 | 220.84 |
| MRSA | Lower prior test volume | Pooled | 67/87 (77.0%) | 41.93 | 83.34 |
| MRSA | Lower prior test volume | Two-bin | 80/87 (92.0%) | 54.93 | 77.24 |
| MRSA | Lower prior test volume | Smooth | 80/87 (92.0%) | 52.29 | 77.70 |
| MRSA | Higher prior test volume | Pooled | 91/92 (98.9%) | 38.06 | 46.17 |
| MRSA | Higher prior test volume | Two-bin | 82/92 (89.1%) | 18.73 | 40.92 |
| MRSA | Higher prior test volume | Smooth | 89/92 (96.7%) | 22.04 | 38.19 |

This analysis estimates error for reporting entities with a numeric target and at least one numeric input. The archive does not establish first-publication dates for these reports, so these are retrospective comparisons.
