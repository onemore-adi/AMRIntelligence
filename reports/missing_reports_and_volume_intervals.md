# Missing-report sensitivity and test-volume intervals

Snapshot `who-glass-xmart-sdg-3d2-2026-12-12`. This analysis uses 2022 and 2023 assessment outcomes. The earlier 2024 volume diagnostic motivated this comparison. The [original 2024 benchmark](forecast_intervals.md) remains the reference.

## Fold design and observed reporting gaps

Select the point model by mean annual MAE in the development fold or folds. Use the year immediately before assessment for residual calibration. The reported cohort counts refer to numeric target percentages. Matching requires four consecutive usable inputs before the target. Each country–year has equal weight.

| Indicator | Assessment | Development | Calibration | Point model | Reported targets | Prior year available | Matched |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | 2020 | 2021 | Historical mean | 90 | 82 | 54 |
| Third-generation cephalosporin-resistant E. coli | 2023 | 2020, 2021 | 2022 | Exponential smoothing | 97 | 87 | 58 |
| MRSA | 2022 | 2020 | 2021 | Linear trend | 89 | 81 | 51 |
| MRSA | 2023 | 2020, 2021 | 2022 | Persistence | 98 | 87 | 55 |

## Volume-aware intervals with observed history

The pooled method uses one 90% residual radius. The volume-aware method splits calibration residuals at the median tested count from the last usable input year and fits a radius in each group. The cutoff and radii are fixed before scoring. A group with fewer than nine calibration cases uses the pooled radius. Both methods use the same point forecasts and clip endpoints to 0–100%.

| Indicator | Assessment | Test cutoff | Lower-group calibration N | Upper-group calibration N | Pooled radius (pp) | Lower-group radius (pp) | Upper-group radius (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | 428 | 23 | 22 | 17.79 | 24.70 | 3.95 |
| Third-generation cephalosporin-resistant E. coli | 2023 | 391.5 | 27 | 27 | 15.40 | 27.89 | 4.30 |
| MRSA | 2022 | 658 | 21 | 20 | 16.31 | 18.47 | 3.54 |
| MRSA | 2023 | 405 | 26 | 25 | 24.58 | 26.92 | 2.86 |

The interval score combines the width with a penalty of 20 times the distance outside the interval. Lower scores are better. The combined rows pool scored country–years across both folds.

| Indicator | Assessment | Method | Coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | Pooled | 52/54 (96.3%) | 33.42 | 49.12 |
| Third-generation cephalosporin-resistant E. coli | 2022 | Volume-aware | 48/54 (88.9%) | 27.96 | 40.48 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Pooled | 57/58 (98.3%) | 29.54 | 29.96 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Volume-aware | 55/58 (94.8%) | 28.57 | 34.41 |
| MRSA | 2022 | Pooled | 43/51 (84.3%) | 28.81 | 54.84 |
| MRSA | 2022 | Volume-aware | 43/51 (84.3%) | 23.65 | 45.44 |
| MRSA | 2023 | Pooled | 53/55 (96.4%) | 42.11 | 43.02 |
| MRSA | 2023 | Volume-aware | 49/55 (89.1%) | 25.46 | 34.10 |

| Indicator | Method | Combined coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Pooled | 109/112 (97.3%) | 31.41 | 39.20 |
| Third-generation cephalosporin-resistant E. coli | Volume-aware | 103/112 (92.0%) | 28.27 | 37.34 |
| MRSA | Pooled | 96/106 (90.6%) | 35.71 | 48.71 |
| MRSA | Volume-aware | 92/106 (86.8%) | 24.59 | 39.56 |

| Indicator | Method | Prior volume relative to fold cutoff | Coverage | Mean width (pp) |
| --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Pooled | At or below cutoff | 54/56 (96.4%) | 32.24 |
| Third-generation cephalosporin-resistant E. coli | Pooled | Above cutoff | 55/56 (98.2%) | 30.59 |
| Third-generation cephalosporin-resistant E. coli | Volume-aware | At or below cutoff | 54/56 (96.4%) | 48.27 |
| Third-generation cephalosporin-resistant E. coli | Volume-aware | Above cutoff | 49/56 (87.5%) | 8.28 |
| MRSA | Pooled | At or below cutoff | 48/58 (82.8%) | 36.36 |
| MRSA | Pooled | Above cutoff | 48/48 (100.0%) | 34.93 |
| MRSA | Volume-aware | At or below cutoff | 52/58 (89.7%) | 39.90 |
| MRSA | Volume-aware | Above cutoff | 40/48 (83.3%) | 6.09 |

## Sensitivity to missing inputs

Withhold the specified input years from every otherwise eligible series and use the latest remaining reported percentage as the fallback when the four-year history is broken. The observed and masked runs score the same country–years. MAE changes include the switch to the fallback model. Apply each mask to calibration as well, so the interval comparison uses residuals from the same forecasting rule. The volume group uses the latest remaining tested count.

| Indicator | Scenario | N | Age of latest input (years) | MAE (pp) | MAE change (pp) | Pooled coverage | Pooled width (pp) | Volume coverage | Volume width (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Observed history | 112 | 1 | 4.68 | +0.00 | 109/112 (97.3%) | 31.41 | 103/112 (92.0%) | 28.27 |
| Third-generation cephalosporin-resistant E. coli | Withhold year t−2 | 112 | 1 | 4.87 | +0.19 | 104/112 (92.9%) | 27.82 | 105/112 (93.8%) | 32.61 |
| Third-generation cephalosporin-resistant E. coli | Withhold year t−1 | 112 | 2 | 5.87 | +1.19 | 104/112 (92.9%) | 35.25 | 104/112 (92.9%) | 30.91 |
| Third-generation cephalosporin-resistant E. coli | Withhold years t−1 and t−2 | 112 | 3 | 5.63 | +0.95 | 108/112 (96.4%) | 40.38 | 100/112 (89.3%) | 31.14 |
| MRSA | Observed history | 106 | 1 | 6.18 | +0.00 | 96/106 (90.6%) | 35.71 | 92/106 (86.8%) | 24.59 |
| MRSA | Withhold year t−2 | 106 | 1 | 5.81 | -0.37 | 92/106 (86.8%) | 32.74 | 93/106 (87.7%) | 23.95 |
| MRSA | Withhold year t−1 | 106 | 2 | 7.80 | +1.62 | 99/106 (93.4%) | 39.58 | 100/106 (94.3%) | 47.90 |
| MRSA | Withhold years t−1 and t−2 | 106 | 3 | 10.45 | +4.27 | 95/106 (89.6%) | 47.56 | 98/106 (92.5%) | 53.67 |

These masks show sensitivity among entities that originally had complete input histories. Actual missing reports may cluster by time and entity. The two earlier folds provide retrospective evidence and may share reporting entities. Future release data would be needed to validate interval choices prospectively.
