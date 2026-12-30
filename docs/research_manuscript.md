# Forecasting reported antimicrobial resistance with incomplete surveillance histories

*Research manuscript draft*

## Abstract

**Background.** National antimicrobial resistance surveillance provides annual percentages, but incomplete reporting and differences in test volume can affect the accuracy and coverage of forecasts.

**Methods.** We evaluated one-year-ahead forecasts of third-generation cephalosporin resistance in *Escherichia coli* and methicillin resistance in *Staphylococcus aureus* (MRSA), using country- or area-level World Health Organization (WHO) GLASS surveillance. The primary benchmark selected models on 2020–2022, calibrated nominal 90% prediction intervals on 2023, and scored reserved 2024 outcomes with four consecutive prior reports. Additional analyses used pre-2024 folds to examine actual reporting gaps and compare volume and recency adjustments. A retrospective cross-release evaluation used 2025 EARS-Net outcomes from matched European countries.

**Results.** In the original 2024 benchmark, the three-year moving average for *E. coli* had a mean absolute error (MAE) of 5.58 percentage points and covered 63 of 71 outcomes (88.7%). Persistence for MRSA had an MAE of 8.73 percentage points and covered 60 of 70 outcomes (85.7%). Across 2022–2023, smooth volume-only intervals covered 11 of 15 *E. coli* and 18 of 23 MRSA outcomes with observed gaps. The recency adjustment covered the same outcomes. On the 2025 EARS-Net evaluation, smooth intervals covered 22 of 22 *E. coli* and 21 of 22 MRSA outcomes. Mean widths were 13.47 and 19.38 percentage points, respectively.

**Conclusions.** Simple models provided useful references. Smooth test-volume adjustment narrowed intervals on the European transfer check, while coverage remained low for some reporting-gap cohorts. Findings apply to reported surveillance percentages and the evaluated cohorts. Incomplete release histories limit real-time validation.

## Introduction

The Global Antimicrobial Resistance and Use Surveillance System (GLASS) collates reports from national surveillance systems. Two indicators under Sustainable Development Goal 3.d.2 concern third-generation cephalosporin-resistant *E. coli* and MRSA in bloodstream infections. The percentage depends on which cases are sampled, which laboratories and sites report, and how tests are interpreted. WHO distinguishes crude surveillance observations from the adjusted estimates in its global report.[^who-indicator][^who-report]

Earlier work comparing time-series and spatial methods found that naïve forecasts were hard to beat for annual national European series, while finer-scale English data supported different models. This makes persistence a useful starting point. Prior AMR work also compared uncertainty from statistical models and expert judgement, supporting joint reporting of point accuracy and interval performance.[^jeffrey][^colson]

We asked three questions. How accurate were simple forecasts on reserved 2024 outcomes? How did accuracy and interval coverage vary with actual reporting gaps? Did volume-aware intervals retain coverage on a later external release? We kept the original 2024 benchmark separate from later interval experiments.

## Methods

### Data sources and endpoint

Our primary source was the archived WHO GLASS xMart release for 2016–2024. For each indicator, country or area, and year, we matched the reported resistance percentage to its resistant count and its interpretable antimicrobial susceptibility test count. We verified 1,329 percentages against their counts. One additional country–indicator–year record contained zero tests and a missing rate. Absent or unusable reports stayed missing. A reported zero resistance percentage remained numeric. The outcome was the crude reported percentage among corresponding tests captured by surveillance.[^xmart]

The earlier WHO Global Health Observatory (GHO) analysis used a separate, count-free 2016–2023 snapshot. Some matched percentages differed across GHO and xMart, so we analysed the sources separately. The GHO component provides an exploratory comparison of simple models with pooled Ridge models and tests generalization to held-out WHO regions.

### Original 2024 benchmark

We fit one-year forecasts using only preceding reporting years. We compared persistence, historical mean, a three-year moving average, a linear trend and exponential smoothing. Each indicator's point model was selected by mean annual MAE over 2020–2022. The selected models were the moving average for *E. coli* and persistence for MRSA. Persistence uses the preceding year's rate.

We calibrated each model's symmetric interval on absolute 2023 forecast errors. For n calibration cases, we used the residual ranked at the ceiling of 0.90 × (n + 1), then clipped interval endpoints to the feasible range of 0–100%. The 90% level is a nominal target. Temporal and geographic exchangeability was unverified, so we report empirical coverage and mean width. The 2024 outcomes were reserved from model selection and calibration. Scoring required four consecutive usable input years and a numeric outcome. We weighted each target country or area equally.[^conformal][^shift]

### Actual reporting gaps and interval experiments

The actual-gap analysis scored reported 2022 and 2023 outcomes that had at least one prior numeric observation. With four consecutive input years, the forecast used the point model selected on the earlier development years. Otherwise it used the last available rate. A stale history lacked the immediately preceding report. An intermittent history had a fresh report plus an internal gap in the four-year lookback. A short but uninterrupted history was recorded separately.

For 2022 assessment, we used 2020 for development and 2021 for calibration. For 2023 assessment, we used 2020–2021 and 2022, respectively. Each interval comparison used identical point forecasts and targets. The smooth volume method learned how absolute errors varied with the latest observed test count in the development data. It used a bounded, continuous inverse-power scale and calibrated the radius on scaled residuals. The recency candidate also scaled by a fitted report-age factor for stale histories or a separate multiplier for internal gaps. Both factors were shrunk toward one and capped at two before recalibration. We measured MAE, coverage and mean interval width, with error and width reported in percentage points (pp) and coverage as a fraction of outcomes. Interval scores additionally penalized misses according to their distance beyond the bounds.

### 2025 external evaluation

We used 2025 EARS-Net country percentages from the European Centre for Disease Prevention and Control (ECDC). We matched country codes and organism–antibiotic categories. We fixed model and volume-scale selection using GLASS 2020–2022 and calibrated using GLASS 2023. GLASS observations through 2024 supplied forecast inputs. EARS-Net percentages for 2025 were used as outcomes only. EARS-Net includes invasive isolates from blood and cerebrospinal fluid, while the GLASS extraction covers blood. The networks can share contributing national surveillance systems.[^ecdc]

## Results

### The original 2024 benchmark

There were 104 reported *E. coli* targets and 103 MRSA targets. The four-year requirement yielded 71 and 70 scored targets, respectively. Empirical coverage of the selected interval was below 90% for both indicators. On the matched *E. coli* cohort, the moving average had 0.22 pp lower MAE than persistence.

**Table 1. Original GLASS 2024 benchmark.**

| Indicator and point model | Targets | MAE (pp) | RMSE (pp) | Covered | Mean width (pp) |
| --- | --- | --- | --- | --- | --- |
| *E. coli*, moving average | 71 | 5.58 | 8.90 | 63/71 (88.7%) | 21.38 |
| *E. coli*, persistence | 71 | 5.80 | 10.69 | 60/71 (84.5%) | 20.13 |
| MRSA, persistence | 70 | 8.73 | 17.25 | 60/70 (85.7%) | 34.16 |

### Reporting gaps and recency

The actual-gap analysis scored 358 country–indicator–year outcomes, 179 per indicator. When the latest report was missing, last-available forecasts had an MAE of 9.17 pp for *E. coli* and 18.46 pp for MRSA. Smooth intervals covered 8 of 10 and 8 of 11 of these stale cases, respectively. They covered 3 of 5 and 10 of 12 cases with an internal gap and a fresh report. Each gap group was small.

Across both years, the recency candidate covered the same cases as smooth volume-only intervals for both indicators. On cases with any observed gap, mean widths rose from 26.26 to 27.28 pp for *E. coli* and from 43.26 to 44.40 pp for MRSA. Each recency development fit contained only one to seven cases per gap type and indicator.

**Table 2. Coverage on actual reporting histories in 2022–2023.**

| Indicator | Reporting history | Volume only | Volume with recency |
| --- | --- | --- | --- |
| *E. coli* | All scored | 162/179 (90.5%) | 162/179 (90.5%) |
| *E. coli* | Any observed gap | 11/15 (73.3%) | 11/15 (73.3%) |
| MRSA | All scored | 169/179 (94.4%) | 169/179 (94.4%) |
| MRSA | Any observed gap | 18/23 (78.3%) | 18/23 (78.3%) |

### 2025 European cross-release evaluation

EARS-Net published 29 numeric country percentages per indicator. Twenty-two could be scored for each indicator, of which 19 had four consecutive GLASS input years. Point MAE was 1.87 pp for *E. coli* and 3.33 pp for MRSA. The smooth intervals were narrower than pooled intervals and missed one additional MRSA outcome.

**Table 3. Interval comparison on 2025 EARS-Net outcomes.**

| Indicator | Method | Covered | Mean width (pp) |
| --- | --- | --- | --- |
| *E. coli* | Pooled | 22/22 (100.0%) | 32.40 |
| *E. coli* | Smooth volume | 22/22 (100.0%) | 13.47 |
| MRSA | Pooled | 22/22 (100.0%) | 37.74 |
| MRSA | Smooth volume | 21/22 (95.5%) | 19.38 |

### Exploratory geographic comparison

In the 2023 legacy GHO comparison, the best chronological Ridge MAE for *E. coli* was 2.90 pp against 3.19 pp for persistence and 2.52 pp for exponential smoothing. For MRSA, the best chronological Ridge MAE was 4.44 pp versus 4.37 pp for persistence. Outer WHO-region folds excluded the region's entities from pooled fitting and penalty selection, with local lag data available at scoring. Best pooled Ridge MAEs were 2.79 pp for *E. coli* and 4.87 pp for MRSA on 48 and 45 matched targets, respectively. The 2023 baseline outcomes had already been inspected, so these comparisons were exploratory.

## Discussion

The original benchmark shows that simple forecasting models can be useful, but neither selected 2024 interval reached nominal coverage. The stronger result for the moving average on *E. coli* was modest in point-error terms. MRSA persistence remained a credible reference alongside the more complicated models. The WHO-region holdouts address transfer across reporting regions when local history is available. They leave open whether a model could forecast entities without local observations.

The main practical limitation was incomplete history. Forecasts for stale or intermittent series had larger errors in several groups, and overall coverage concealed lower coverage among the gap cohorts. Differences between these groups may reflect who reports and how testing is carried out. The observed comparisons cannot identify the effect of a missing report on the same entity. The recency candidate widened some intervals without improving observed coverage. Given the small number of gap cases, this supports retaining the volume-only comparator while collecting more evidence on stale histories.

The 2025 evaluation shows that smooth scaling can substantially reduce interval width in a matched European cohort without losing many covered outcomes. It provides limited evidence about other regions or entities with missing histories. EARS-Net and GLASS differ in specimen scope and can draw on some of the same national systems. The archived GLASS extract also lacks observation-level first-release dates and historical versions. The temporal evaluations therefore reproduce what the model would do with earlier reporting-year inputs in the archive. They cannot reconstruct the exact information available at the time.

Published isolate-level genomic phenotyping benchmarks find that results vary across organism–antibiotic combinations and with the way related samples are split. This reinforces the value of evaluation splits that reflect the intended use. In this study the prediction unit is an annual aggregate rate, so temporal and geographic splits address a different question from isolate-level classifier performance.[^genome]

## Conclusion

Prediction intervals for surveillance rates need evaluation alongside point error, width and cohort coverage. In this study smooth volume scaling narrowed intervals on a later European release, while reporting gaps remained a source of poor coverage. The archived 2024 evaluation remains the primary benchmark. Future validation requires comparable later releases and more observed stale and intermittent histories.

## Reproducibility and research declarations

The project provides source provenance, reproducible commands, cohort diagnostics, target-level export code, and a dashboard with a checksum-verified 2024 benchmark. Public inputs are described in the [data provenance notes](../data/README.md). The [scientific validation notes](scientific_validation.md) and the [dashboard demo](dashboard_demo.md) document interpretation and display rules.

This study uses published aggregate surveillance data. Author names, affiliations, contributions, funding, competing interests, and any required institutional determination remain to be supplied before submission.

[^who-indicator]: World Health Organization, [“Bloodstream infections due to selected antimicrobial-resistant organisms (%), proportion (Indicator 3.d.2)”](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751), definition, method of measurement, and limitations.
[^who-report]: World Health Organization, [*Global Antibiotic Resistance Surveillance Report 2025*](https://www.who.int/publications/i/item/9789240116337), overview.
[^jeffrey]: Benjamin Jeffrey et al., [“Predicting the Future Distribution of Antibiotic Resistance Using Time Series Forecasting and Geospatial Modelling”](https://researchprofiles.ku.dk/en/publications/predicting-the-future-distribution-of-antibiotic-resistance-using/), *Wellcome Open Research* 5, article 194, results.
[^colson]: Abigail R. Colson et al., [“Quantifying Uncertainty about Future Antimicrobial Resistance”](https://doi.org/10.1371/journal.pone.0219190), *PLOS ONE* 14, no. 7 (2019), e0219190.
[^xmart]: World Health Organization, [GLASS dashboard xMart field mapping for country SDG indicators](https://github.com/WorldHealthOrganization/GLASS-Dashboard/blob/main/source/pages/CTA/AMR_module/data_fetching/sdg_indicators.R), resistant, denominator, and percentage fields.
[^conformal]: Anastasios N. Angelopoulos and Stephen Bates, [“A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification”](https://arxiv.org/abs/2107.07511), section 1.
[^shift]: Rina Foygel Barber et al., [“Conformal Prediction Beyond Exchangeability”](https://arxiv.org/abs/2202.13415), abstract and introduction.
[^ecdc]: European Centre for Disease Prevention and Control, [*Antimicrobial Resistance in the EU/EEA (EARS-Net), Annual Epidemiological Report for 2025*](https://www.ecdc.europa.eu/en/publications-data/antimicrobial-resistance-eueea-ears-net-annual-epidemiological-report-2025), surveillance methods and country annex.
[^genome]: [“Assessing Computational Predictions of Antimicrobial Resistance Phenotypes from Microbial Genomes”](https://pubmed.ncbi.nlm.nih.gov/38706320/), 2024, abstract and sample partitioning methods.
