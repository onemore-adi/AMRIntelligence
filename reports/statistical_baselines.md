# Statistical baseline evaluation

Snapshot `who-gho-sdg-3d2-2026-12-12`. This is a retrospective, one-year-ahead evaluation. Each reporting entity contributes one equally weighted observation per indicator and target year. The snapshot omits tested and resistant counts. MAE and RMSE use percentage points (pp). See [data provenance](../data/README.md) and the [coverage audit](eda.md).

## 2023 persistence on all eligible targets

Persistence predicts the reported 2022 percentage. Both years must have a numeric observation.

| Indicator | Scored | Target reporters | MAE (pp) | RMSE (pp) |
| --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 81 | 92 | 4.51 | 7.17 |
| MRSA | 83 | 92 | 7.24 | 12.75 |

## 2023 matched comparison

All models use identical target rows with at least 4 consecutive years ending in 2022. The historical mean and linear trend use the full consecutive history. The moving average uses the last three observations. Exponential smoothing uses fixed alpha 0.5 and starts at the first observation. Linear predictions are clipped to 0–100%. A negative MAE difference indicates an improvement over persistence.

| Indicator | Model | Scored | MAE (pp) | RMSE (pp) | MAE minus persistence (pp) |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Persistence | 48 | 3.19 | 4.97 | +0.00 |
| Third-generation cephalosporin-resistant E. coli | Historical mean | 48 | 2.66 | 3.41 | -0.52 |
| Third-generation cephalosporin-resistant E. coli | 3-year moving average | 48 | 2.80 | 4.03 | -0.39 |
| Third-generation cephalosporin-resistant E. coli | Linear trend | 48 | 4.43 | 6.52 | +1.24 |
| Third-generation cephalosporin-resistant E. coli | Exponential smoothing | 48 | 2.52 | 3.69 | -0.67 |
| MRSA | Persistence | 45 | 4.37 | 7.61 | +0.00 |
| MRSA | Historical mean | 45 | 6.69 | 11.26 | +2.32 |
| MRSA | 3-year moving average | 45 | 5.46 | 10.56 | +1.09 |
| MRSA | Linear trend | 45 | 6.19 | 10.77 | +1.82 |
| MRSA | Exponential smoothing | 45 | 4.85 | 9.09 | +0.48 |

## Rolling chronological holdouts

Each fold uses only years preceding the target, with no interpolation across gaps. MAE is measured on the matched cohort for each indicator and year.

| Target | Indicator | Scored | Persistence | Historical mean | 3-year moving average | Linear trend | Exponential smoothing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2020 | Third-generation cephalosporin-resistant E. coli | 14 | 4.13 | 3.40 | 3.68 | 4.92 | 3.53 |
| 2020 | MRSA | 14 | 6.37 | 7.16 | 6.67 | 5.70 | 6.77 |
| 2021 | Third-generation cephalosporin-resistant E. coli | 38 | 4.50 | 3.33 | 3.45 | 4.73 | 3.22 |
| 2021 | MRSA | 37 | 4.10 | 6.37 | 5.80 | 5.51 | 5.02 |
| 2022 | Third-generation cephalosporin-resistant E. coli | 44 | 3.35 | 3.99 | 3.29 | 3.14 | 3.10 |
| 2022 | MRSA | 43 | 5.66 | 7.09 | 6.05 | 6.48 | 5.88 |
| 2023 | Third-generation cephalosporin-resistant E. coli | 48 | 3.19 | 2.66 | 2.80 | 4.43 | 2.52 |
| 2023 | MRSA | 45 | 4.37 | 6.69 | 5.46 | 6.19 | 4.85 |

## 2023 persistence by WHO region

The region comes from the target record. Small groups have limited precision.

| Indicator | WHO region | Scored | MAE (pp) | RMSE (pp) |
| --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Africa | 15 | 8.78 | 12.21 |
| Third-generation cephalosporin-resistant E. coli | Americas | 5 | 5.03 | 6.69 |
| Third-generation cephalosporin-resistant E. coli | Eastern Mediterranean | 14 | 4.71 | 6.68 |
| Third-generation cephalosporin-resistant E. coli | Europe | 29 | 2.25 | 3.15 |
| Third-generation cephalosporin-resistant E. coli | South-East Asia | 7 | 7.09 | 9.47 |
| Third-generation cephalosporin-resistant E. coli | Unspecified | 2 | 0.71 | 0.75 |
| Third-generation cephalosporin-resistant E. coli | Western Pacific | 9 | 2.92 | 4.20 |
| MRSA | Africa | 16 | 11.28 | 14.40 |
| MRSA | Americas | 5 | 4.55 | 5.45 |
| MRSA | Eastern Mediterranean | 15 | 10.69 | 20.30 |
| MRSA | Europe | 28 | 3.33 | 6.96 |
| MRSA | South-East Asia | 7 | 8.98 | 12.62 |
| MRSA | Unspecified | 2 | 1.76 | 2.39 |
| MRSA | Western Pacific | 10 | 7.77 | 11.69 |

## Interpretation

Use earlier folds for model selection and record any use of the latest holdout for design decisions. The current snapshot may contain revisions after a forecast date. Evaluating real-time availability requires release vintages. Geographic transfer requires a separate holdout of entire entities or regions.
