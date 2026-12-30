# Recency adjustment for forecast intervals

Archived GLASS snapshot `who-glass-xmart-sdg-3d2-2026-12-12`. Evaluated 2022 and 2023 outcomes. The [saved 2024 benchmark](forecast_intervals.md) remains the reference. The [actual-gap study](actual_reporting_gaps.md) defines the smooth volume-only comparator and reporting-history groups.

## Evaluation design

Both methods use the same targets and identical point forecasts. Fit the point model and test-volume scaling on the development years, fit the recency adjustment on those same years, and calibrate the 90% residual radii on the year immediately before assessment. Each method has its own calibration radius.

The candidate multiplies the volume scale by a recency factor. Stale histories use the age in years of the latest available observation raised to a fitted nonnegative exponent. Intermittent histories have a fresh observation plus an earlier internal gap within the four-year lookback. Those histories use a separately fitted constant multiplier. Both fits use the log of one plus the absolute volume-scaled error relative to the mean for histories without an observed gap. Shrinkage uses the equivalent of 10 neutral records in each gap fit. The recency multiplier ranges from 1 to 2 before recalibration.

| Indicator | Assessment | Development | Calibration | Calibration N | Stale development N | Intermittent development N | Stale factor at age 2 | Stale factor at age 3 | Intermittent factor | Volume-only radius | Recency radius |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | 2020 | 2021 | 80 | 1 | 3 | 1.04 | 1.07 | 1.01 | 12.35 | 12.35 |
| Third-generation cephalosporin-resistant E. coli | 2023 | 2020, 2021 | 2022 | 84 | 1 | 7 | 1.04 | 1.07 | 1.00 | 9.83 | 9.83 |
| MRSA | 2022 | 2020 | 2021 | 79 | 4 | 2 | 1.20 | 1.33 | 1.00 | 22.74 | 22.74 |
| MRSA | 2023 | 2020, 2021 | 2022 | 84 | 7 | 7 | 1.00 | 1.00 | 1.00 | 14.04 | 14.04 |

## Results by reporting history

Coverage is the fraction of reported outcomes inside the interval. Lower interval score is better. It penalizes both width and misses. The combined rows count country–years across both folds.

| Indicator | Reporting history | Method | Coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | All scored | Smooth volume only | 162/179 (90.5%) | 24.10 | 42.98 |
| Third-generation cephalosporin-resistant E. coli | Any observed gap | Smooth volume only | 11/15 (73.3%) | 26.26 | 101.45 |
| Third-generation cephalosporin-resistant E. coli | Latest year missing | Smooth volume only | 8/10 (80.0%) | 25.30 | 61.16 |
| Third-generation cephalosporin-resistant E. coli | Internal gap | Smooth volume only | 3/5 (60.0%) | 28.19 | 182.03 |
| Third-generation cephalosporin-resistant E. coli | Fresh, no observed gap | Smooth volume only | 151/164 (92.1%) | 23.90 | 37.63 |
| Third-generation cephalosporin-resistant E. coli | All scored | Smooth volume + recency | 162/179 (90.5%) | 24.19 | 42.85 |
| Third-generation cephalosporin-resistant E. coli | Any observed gap | Smooth volume + recency | 11/15 (73.3%) | 27.28 | 99.88 |
| Third-generation cephalosporin-resistant E. coli | Latest year missing | Smooth volume + recency | 8/10 (80.0%) | 26.76 | 59.28 |
| Third-generation cephalosporin-resistant E. coli | Internal gap | Smooth volume + recency | 3/5 (60.0%) | 28.34 | 181.09 |
| Third-generation cephalosporin-resistant E. coli | Fresh, no observed gap | Smooth volume + recency | 151/164 (92.1%) | 23.90 | 37.63 |
| MRSA | All scored | Smooth volume only | 169/179 (94.4%) | 36.74 | 57.40 |
| MRSA | Any observed gap | Smooth volume only | 18/23 (78.3%) | 43.26 | 172.69 |
| MRSA | Latest year missing | Smooth volume only | 8/11 (72.7%) | 41.92 | 220.84 |
| MRSA | Internal gap | Smooth volume only | 10/12 (83.3%) | 44.50 | 128.55 |
| MRSA | Fresh, no observed gap | Smooth volume only | 151/156 (96.8%) | 35.78 | 40.40 |
| MRSA | All scored | Smooth volume + recency | 169/179 (94.4%) | 36.89 | 57.54 |
| MRSA | Any observed gap | Smooth volume + recency | 18/23 (78.3%) | 44.40 | 173.82 |
| MRSA | Latest year missing | Smooth volume + recency | 8/11 (72.7%) | 44.29 | 223.20 |
| MRSA | Internal gap | Smooth volume + recency | 10/12 (83.3%) | 44.50 | 128.55 |
| MRSA | Fresh, no observed gap | Smooth volume + recency | 151/156 (96.8%) | 35.78 | 40.40 |

## Results by assessment year

| Indicator | Assessment | Method | Coverage | Mean width (pp) | Mean interval score |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2022 | Smooth volume only | 77/84 (91.7%) | 27.44 | 53.78 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Smooth volume only | 85/95 (89.5%) | 21.15 | 33.43 |
| Third-generation cephalosporin-resistant E. coli | 2022 | Smooth volume + recency | 77/84 (91.7%) | 27.47 | 53.74 |
| Third-generation cephalosporin-resistant E. coli | 2023 | Smooth volume + recency | 85/95 (89.5%) | 21.28 | 33.21 |
| MRSA | 2022 | Smooth volume only | 84/84 (100.0%) | 45.48 | 45.48 |
| MRSA | 2023 | Smooth volume only | 85/95 (89.5%) | 29.02 | 67.93 |
| MRSA | 2022 | Smooth volume + recency | 84/84 (100.0%) | 45.79 | 45.79 |
| MRSA | 2023 | Smooth volume + recency | 85/95 (89.5%) | 29.02 | 67.93 |

Small development and assessment groups make gap-specific estimates uncertain. Counts and history come from observed reports in this archive. This is a retrospective comparison of interval rules for entities with an observed target and at least one prior observation.
