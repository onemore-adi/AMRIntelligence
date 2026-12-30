# Forecast intervals for the 2024 WHO GLASS holdout

Source snapshot `who-glass-xmart-sdg-3d2-2026-12-12` with 1,330 country–indicator–year rows. SHA-256 `fc8b4177c7c68060de3fcee8af282cdf0da6eefc29066a8b21211ae68b2bde48`. The xMart and legacy GHO series describe the same candidate bloodstream-infection indicators. The xMart denominator is the interpretable susceptibility test count reported for the corresponding resistance measure. Cross-source differences remain unresolved, so the forecasts use only the xMart series. [Source and comparability audit](glass_release_audit.md).

## Evaluation design

Choose the point model separately for each indicator by mean annual MAE over 2020–2022, using the five statistical baselines. Compare the selected model and persistence on identical targets with at least 4 consecutive usable prior years. Every entity has equal weight.

Calibrate each symmetric 90% interval on 2023 absolute forecast errors using the ranked residual at ceil((n + 1) × 0.90). Clip endpoints to 0–100%. The interval covers a future reported surveillance percentage. Exchangeability across years and reporting entities is unverified, so the nominal coverage is a target and 2024 coverage is empirical. [Residual-based interval method](https://arxiv.org/abs/2107.07511).

| Indicator | Point model | 2020 | 2021 | 2022 | Mean MAE (pp) | Selected |
| --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Persistence | 5.56 | 5.81 | 5.76 | 5.71 |  |
| Third-generation cephalosporin-resistant E. coli | Historical mean | 4.53 | 5.13 | 5.94 | 5.20 |  |
| Third-generation cephalosporin-resistant E. coli | 3-year moving average | 5.14 | 4.84 | 4.72 | 4.90 | Yes |
| Third-generation cephalosporin-resistant E. coli | Linear trend | 7.35 | 5.43 | 5.51 | 6.09 |  |
| Third-generation cephalosporin-resistant E. coli | Exponential smoothing | 4.87 | 4.68 | 5.17 | 4.91 |  |
| MRSA | Persistence | 9.32 | 4.46 | 6.48 | 6.75 | Yes |
| MRSA | Historical mean | 9.86 | 6.88 | 9.15 | 8.63 |  |
| MRSA | 3-year moving average | 9.40 | 5.80 | 8.00 | 7.73 |  |
| MRSA | Linear trend | 8.13 | 5.69 | 7.26 | 7.02 |  |
| MRSA | Exponential smoothing | 9.06 | 5.06 | 7.42 | 7.18 |  |

## Reserved 2024 outcomes

| Indicator | Reported targets | Prior year available | Scored targets | 2023 calibration rows |
| --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 104 | 95 | 71 | 58 |
| MRSA | 103 | 96 | 70 | 55 |

| Indicator | Model | MAE (pp) | RMSE (pp) | Residual radius (pp) | Coverage | Mean width (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 3-year moving average | 5.58 | 8.90 | 10.84 | 63/71 (88.7%) | 21.38 |
| Third-generation cephalosporin-resistant E. coli | Persistence | 5.80 | 10.69 | 10.24 | 60/71 (84.5%) | 20.13 |
| MRSA | Persistence | 8.73 | 17.25 | 19.44 | 60/70 (85.7%) | 34.16 |

## Coverage by prior-year test volume

This diagnostic uses the selected point model. The cutoff is the median 2022 test count among each indicator’s 2023 calibration rows. Groups use 2023 counts for 2024 targets. Group membership does not change the point forecast or interval radius.

| Indicator | Test count cutoff | 2023 test count | Coverage |
| --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 504 | At or below cutoff | 31/38 (81.6%) |
| Third-generation cephalosporin-resistant E. coli | 504 | Above cutoff | 32/33 (97.0%) |
| MRSA | 432 | At or below cutoff | 26/36 (72.2%) |
| MRSA | 432 | Above cutoff | 34/34 (100.0%) |

## Interpretation limits

Four consecutive annual inputs restrict scoring to a subset of reporters. Test counts help describe the surveillance volume, while differences in sampling, reporting sites and testing practices can still affect the measured percentages. Release vintages remain unavailable for reconstructing real-time forecasts. The interval represents predictive error for reported rates. Its coverage is measured within each assessed cohort. [WHO indicator methods](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751).
