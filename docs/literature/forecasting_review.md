# Literature review on forecasting reported antimicrobial resistance

## Scope

This targeted narrative review brings together WHO and ECDC surveillance documentation, empirical resistance forecasting studies, prediction interval methods, and a published genomic phenotyping benchmark. Its aim is to interpret the two aggregate bloodstream surveillance series in this project and identify which results can be compared across studies.

## Surveillance measurement

WHO's SDG 3.d.2 metadata describes country-reported percentages for methicillin-resistant *S. aureus* and third-generation cephalosporin-resistant *E. coli* among tested bloodstream infections. It identifies surveillance site selection, sampling, laboratory capacity, and measurement as sources of uncertainty. WHO's 2025 report also publishes adjusted estimates. Our xMart analysis targets the crude reported rates with the corresponding interpretable susceptibility test denominator. [WHO indicator metadata](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751) · [WHO 2025 report](https://www.who.int/publications/i/item/9789240116337) · [WHO dashboard field mapping](https://github.com/WorldHealthOrganization/GLASS-Dashboard/blob/main/source/pages/CTA/AMR_module/data_fetching/sdg_indicators.R).

EARS-Net covers invasive isolates from blood and cerebrospinal fluid. ECDC notes that contributing laboratories and surveillance coverage can change over time. Its European country results provide a later-release check with overlapping surveillance systems and a broader specimen definition. [ECDC surveillance methods](https://www.ecdc.europa.eu/en/about-us/networks/disease-networks-and-laboratory-networks/ears-net-data) · [EARS-Net 2025 report](https://www.ecdc.europa.eu/en/publications-data/antimicrobial-resistance-eueea-ears-net-annual-epidemiological-report-2025).

## Forecasting and benchmarks

Jeffrey and colleagues compared time-series and geospatial models. A naïve forecast performed best for the coarse European national series, while finer English data supported a different model ranking. That result supports using persistence as a serious reference and evaluating model choice separately by indicator, geography, and reporting scale. The GLASS benchmark likewise favoured persistence for MRSA and found some improvement for E. coli from simple smoothing. [Jeffrey et al., Wellcome Open Research](https://researchprofiles.ku.dk/en/publications/predicting-the-future-distribution-of-antibiotic-resistance-using/) · [Project statistical benchmark](../../reports/statistical_baselines.md).

Colson and colleagues compared expert judgement and statistical AMR forecasts and evaluated uncertainty alongside point predictions. Their targets, countries, and horizon differ from this project's. The common implication is to publish interval evaluation alongside point accuracy. [Colson et al., PLOS ONE](https://pubmed.ncbi.nlm.nih.gov/31276536/).

## Prediction intervals

Angelopoulos and Bates formalize residual-based split conformal calibration. Barber and colleagues show how departures from exchangeability can affect coverage and study alternative weighting procedures. The project uses a ranked residual radius and reports empirical coverage, mean width, and the interval score on later years. The volume and recency scaling experiments do not establish exchangeability across years, countries, or reporting histories. [Angelopoulos and Bates](https://arxiv.org/abs/2107.07511) · [Barber et al.](https://arxiv.org/abs/2202.13415).

The pre-2024 GLASS results illustrate why subgroup checks matter. Smooth volume intervals reached 90.5% and 94.4% overall for E. coli and MRSA, while histories with observed gaps reached 73.3% and 78.3%. The tested recency multiplier did not cover additional cases in those folds. The gap cohorts had 15 and 23 outcomes. [Actual-gap results](../../reports/actual_reporting_gaps.md) · [Recency evaluation](../../reports/recency_intervals.md).

## Genomic phenotyping as a distinct research question

The study *Assessing computational predictions of antimicrobial resistance phenotypes from microbial genomes* compared genomic classifiers in 78 species–antibiotic datasets. Results depended on the species–antibiotic pair and on how the evaluation separated genetically related samples. The relevant lesson for study design is that a split should represent the intended generalization problem. An isolate-level classifier and a country-level annual forecast have different units, inputs, labels, and failure modes. The published genomic results provide methodological context for this dashboard's explicit temporal and geographic holdouts. [Published phenotyping benchmark](https://pubmed.ncbi.nlm.nih.gov/38706320/).

## Evidence gaps

Two indicators and a short panel support a narrow forecasting comparison. The data do not identify how much of an observed change comes from resistance, sampling, laboratory composition, or revisions. The literature and the project results support reporting denominator and cohort information, measuring coverage in the intended subgroup, and validating any model change on a later release.
