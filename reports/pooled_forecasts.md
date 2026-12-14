# Pooled Ridge benchmark and geographic transfer

Snapshot `who-gho-sdg-3d2-2026-12-12`. These are retrospective forecasts against reported resistance percentages. The 2023 statistical baseline results were already inspected before this benchmark. 2023 is a fixed comparison year and an exploratory holdout. Release vintages are required to establish which historical values were available in real time.

## Evaluation design

Each Ridge model pools reporting entities within one indicator. Ridge level predicts the target percentage. Ridge change predicts the change from the last observation and adds it back. Both use the three immediately preceding annual percentages. Every fit uses training target years strictly before the scored year, and scaling uses only the fit rows. Forecasts are clipped to 0–100%.

Within each design and indicator, the penalty minimizes mean annual MAE over the 2020–2022 folds. The selected penalty is fixed for 2023. Scored rows have four consecutive training years, which gives all statistical comparators identical target rows. Errors are equally weighted by reporting entity within each year.

Geographic folds hold out all entities in one WHO region from pooled training and penalty selection. For each outer region, the other regions supply the 2020–2022 chronological folds used to select its penalty. A local lag history remains available at prediction time to every model. Entities without an unambiguous region assignment are omitted from the geographic design. This tests transfer to regions with local reporting history.

## Chronological holdout

Development-fold MAE in percentage points under the selected penalties. These folds informed selection.

| Indicator | Year | N | Persistence | Historical mean | 3-year moving average | Linear trend | Exponential smoothing | Ridge level | Ridge change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 2020 | 14 | 4.13 | 3.40 | 3.68 | 4.92 | 3.53 | 4.34 | 4.41 |
| Third-generation cephalosporin-resistant E. coli | 2021 | 38 | 4.50 | 3.33 | 3.45 | 4.73 | 3.22 | 4.66 | 4.81 |
| Third-generation cephalosporin-resistant E. coli | 2022 | 44 | 3.35 | 3.99 | 3.29 | 3.14 | 3.10 | 3.43 | 3.51 |
| MRSA | 2020 | 14 | 6.37 | 7.16 | 6.67 | 5.70 | 6.77 | 6.32 | 6.36 |
| MRSA | 2021 | 37 | 4.10 | 6.37 | 5.80 | 5.51 | 5.02 | 5.83 | 4.34 |
| MRSA | 2022 | 43 | 5.66 | 7.09 | 6.05 | 6.48 | 5.88 | 5.65 | 5.53 |

2023 matched results in percentage points. Geographic penalties vary by outer region and are recorded in the selection CSV.

| Indicator | Model | N | Penalty | MAE | RMSE | MAE vs persistence |
| --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Persistence | 48 | — | 3.19 | 4.97 | +0.00 |
| Third-generation cephalosporin-resistant E. coli | Historical mean | 48 | — | 2.66 | 3.41 | -0.52 |
| Third-generation cephalosporin-resistant E. coli | 3-year moving average | 48 | — | 2.80 | 4.03 | -0.39 |
| Third-generation cephalosporin-resistant E. coli | Linear trend | 48 | — | 4.43 | 6.52 | +1.24 |
| Third-generation cephalosporin-resistant E. coli | Exponential smoothing | 48 | — | 2.52 | 3.69 | -0.67 |
| Third-generation cephalosporin-resistant E. coli | Ridge level | 48 | 1.0 | 2.90 | 3.93 | -0.29 |
| Third-generation cephalosporin-resistant E. coli | Ridge change | 48 | 0.1 | 2.98 | 4.02 | -0.21 |
| MRSA | Persistence | 45 | — | 4.37 | 7.61 | +0.00 |
| MRSA | Historical mean | 45 | — | 6.69 | 11.26 | +2.32 |
| MRSA | 3-year moving average | 45 | — | 5.46 | 10.56 | +1.09 |
| MRSA | Linear trend | 45 | — | 6.19 | 10.77 | +1.82 |
| MRSA | Exponential smoothing | 45 | — | 4.85 | 9.09 | +0.48 |
| MRSA | Ridge level | 45 | 0.1 | 4.89 | 8.56 | +0.52 |
| MRSA | Ridge change | 45 | 100.0 | 4.44 | 7.75 | +0.07 |

## WHO-region holdout

2023 matched results in percentage points. Geographic penalties vary by outer region and are recorded in the selection CSV.

| Indicator | Model | N | Penalty | MAE | RMSE | MAE vs persistence |
| --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Persistence | 48 | — | 3.19 | 4.97 | +0.00 |
| Third-generation cephalosporin-resistant E. coli | Historical mean | 48 | — | 2.66 | 3.41 | -0.52 |
| Third-generation cephalosporin-resistant E. coli | 3-year moving average | 48 | — | 2.80 | 4.03 | -0.39 |
| Third-generation cephalosporin-resistant E. coli | Linear trend | 48 | — | 4.43 | 6.52 | +1.24 |
| Third-generation cephalosporin-resistant E. coli | Exponential smoothing | 48 | — | 2.52 | 3.69 | -0.67 |
| Third-generation cephalosporin-resistant E. coli | Ridge level | 48 | — | 2.88 | 3.96 | -0.30 |
| Third-generation cephalosporin-resistant E. coli | Ridge change | 48 | — | 2.79 | 3.96 | -0.40 |
| MRSA | Persistence | 45 | — | 4.37 | 7.61 | +0.00 |
| MRSA | Historical mean | 45 | — | 6.69 | 11.26 | +2.32 |
| MRSA | 3-year moving average | 45 | — | 5.46 | 10.56 | +1.09 |
| MRSA | Linear trend | 45 | — | 6.19 | 10.77 | +1.82 |
| MRSA | Exponential smoothing | 45 | — | 4.85 | 9.09 | +0.48 |
| MRSA | Ridge level | 45 | — | 5.02 | 8.30 | +0.65 |
| MRSA | Ridge change | 45 | — | 4.87 | 7.65 | +0.50 |

### 2023 geographic MAE by held-out region

The regional sample sizes are small. Each row compares all seven models on the same targets.

| Indicator | Held-out WHO region | N | Persistence | Historical mean | 3-year moving average | Linear trend | Exponential smoothing | Ridge level | Ridge change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | Africa | 3 | 7.00 | 3.96 | 6.36 | 13.05 | 5.41 | 4.86 | 4.86 |
| Third-generation cephalosporin-resistant E. coli | Americas | 2 | 1.50 | 4.00 | 1.57 | 2.88 | 1.60 | 2.16 | 2.23 |
| Third-generation cephalosporin-resistant E. coli | Eastern Mediterranean | 9 | 5.47 | 2.79 | 4.23 | 7.11 | 3.41 | 3.81 | 3.75 |
| Third-generation cephalosporin-resistant E. coli | Europe | 22 | 2.10 | 2.32 | 2.00 | 2.85 | 1.77 | 2.13 | 1.91 |
| Third-generation cephalosporin-resistant E. coli | South-East Asia | 4 | 2.39 | 1.32 | 1.06 | 4.04 | 1.43 | 2.02 | 2.06 |
| Third-generation cephalosporin-resistant E. coli | Western Pacific | 8 | 2.99 | 3.30 | 3.22 | 3.08 | 3.28 | 3.79 | 3.85 |
| MRSA | Africa | 3 | 5.65 | 2.09 | 1.05 | 3.92 | 0.98 | 3.05 | 5.27 |
| MRSA | Americas | 2 | 3.51 | 6.01 | 3.52 | 2.90 | 2.75 | 1.65 | 3.58 |
| MRSA | Eastern Mediterranean | 9 | 5.01 | 8.22 | 4.25 | 5.49 | 4.67 | 5.96 | 5.97 |
| MRSA | Europe | 21 | 3.93 | 5.38 | 6.11 | 7.27 | 4.93 | 4.72 | 4.67 |
| MRSA | South-East Asia | 3 | 1.55 | 3.84 | 2.40 | 2.69 | 2.05 | 1.97 | 0.60 |
| MRSA | Western Pacific | 7 | 5.79 | 12.03 | 8.84 | 7.29 | 8.35 | 7.85 | 6.09 |
