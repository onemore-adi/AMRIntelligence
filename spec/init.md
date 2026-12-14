# AMR Intelligence — Project Initialization

## 1. Project overview

**Working title:** Uncertainty-Aware Machine Learning for Antimicrobial Resistance Surveillance and Forecasting

**Team:** Two undergraduate researchers (Computer Science and Biotechnology).

**Duration:** 12 weeks; approximately 8–12 hours per person per week.

**Objective:** Build a reproducible research platform that forecasts population-level antimicrobial resistance (AMR) prevalence from historical surveillance data, evaluates generalization across time and regions, and communicates uncertainty and scientific limitations.

The genomic component is a literature-based review of published genotype–phenotype prediction research. The implemented predictive component uses aggregate surveillance data, not genomic resistance prediction. The platform is intended for research, not clinical diagnosis or treatment selection.

## 2. Scientific background

AMR occurs when microorganisms become resistant to medicines previously effective against them. Antimicrobial susceptibility testing (AST) measures susceptibility experimentally. Genotype describes genetic information; phenotype describes observable characteristics. Their relationship is not necessarily deterministic.

| Term | Definition |
|---|---|
| AMR | Antimicrobial resistance |
| AST | Antimicrobial susceptibility testing |
| MIC | Minimum inhibitory concentration |
| Breakpoint | Interpretive threshold for susceptibility classification |
| Isolate | Individual microbial sample |
| Antibiogram | Summary of susceptibility test results |
| Prevalence | Proportion of tested observations classified as resistant |

Surveillance estimates can be affected by sampling, testing standards, reporting changes and population differences.

## 3. Research questions

1. Can historical surveillance data forecast future resistance prevalence better than simple persistence baselines?
2. How does incomplete or heterogeneous reporting affect model reliability?
3. How well do models generalize across time and geographical regions?
4. Can uncertainty estimates identify unreliable forecasts?
5. What limitations do published genomic prediction studies report?

## 4. Data sources

| Source | Data type | Intended use |
|---|---|---|
| [WHO GLASS](https://www.who.int/data/gho/data/themes/topics/global-antimicrobial-resistance-surveillance-system-glass) | Aggregate surveillance | Primary modelling dataset |
| [WHO 2025 surveillance report](https://www.who.int/publications/i/item/9789240116337/) | Surveillance methodology and findings | Scientific context and validation |
| [EMBL-EBI AMR Portal](https://www.ebi.ac.uk/amr/) | Genotype and phenotype research resources | Literature and evidence review |
| [BV-BRC](https://www.bv-brc.org/) | Curated biological records | Biological evidence review |
| [BV-BRC documentation](https://www.bv-brc.org/docs/system_documentation/data.html) | Database documentation | Understand provenance and annotation types |
| [Published AMR benchmarking study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11070729/) | Computational benchmarking research | Review existing methods and limitations |

Before implementation, verify access, licensing, download formats, coverage, denominators, reporting definitions and available historical years. These resources were carried forward from the planning discussion; downloads and links have not been independently reverified for this file.

### Proposed data contract

One row represents an aggregate surveillance observation for a defined region, reporting period and surveillance category.

| Field | Description |
|---|---|
| region | Reporting geographical unit |
| year | Reporting year |
| category | Source-defined surveillance category |
| tested | Number tested, when available |
| resistant | Number classified resistant, when available |
| prevalence | Reported or consistently derived resistance proportion |
| source | Dataset provenance |
| quality_flag | Reporting or comparability limitation |

Do not fabricate missing denominators or interpret missing reports as zero resistance. Preserve source definitions and distinguish observed data from estimates.

## 5. Architecture

```mermaid
flowchart TD
    A[Public surveillance datasets] --> B[Data ingestion and standardization]
    A --> C[Biological quality review]
    B --> D[Versioned research dataset]
    C --> D
    D --> E[Statistical baselines]
    D --> F[ML forecasting]
    E --> G[Temporal and geographical evaluation]
    F --> G
    G --> H[Uncertainty and explainability]
    H --> I[Scientific validation]
    I --> J[Research dashboard and report]
```

## 6. Ownership and work segregation

| Computer Science lead | Biotechnology lead |
|---|---|
| Data ingestion and engineering | Biological problem formulation |
| Exploratory analysis and modelling | AST methodology and reporting standards |
| Statistical and ML baselines | Scientific inclusion and exclusion criteria |
| Evaluation and leakage prevention | Surveillance data quality assessment |
| Explainability and uncertainty | Epidemiological and biological interpretation |
| API, dashboard and deployment | Published genomic research review |
| Computational benchmarking | Scientific validation and limitations |

Shared responsibilities: literature review, research question, data contract, evaluation design, integration, interpretation, manuscript and presentation. Each partner owns independently reviewable deliverables; biotechnology work is not limited to documentation.

## 7. Iterative implementation plan

### Iteration 0 — Research and scope (Week 1)

**CS:** Review forecasting approaches, computational limitations and available data formats. Establish compute and software requirements.

**Biotech:** Review AMR concepts, AST, reporting standards, surveillance methodology and published genomic prediction limitations.

**Joint:** Finalize research questions, scope, evaluation criteria and repository conventions.

**Exit criteria:** Written research proposal, initial bibliography and agreed scope.

### Iteration 1 — Data acquisition and exploration (Weeks 2–3)

**CS:** Build reproducible ingestion; preserve raw snapshots; normalize schemas; identify duplicates and missing values; store processed tables in Parquet or DuckDB; create exploratory visualizations.

**Biotech:** Define comparable observations, review testing and reporting definitions, assess representativeness, document inclusion/exclusion rules and quality flags.

**Joint:** Audit coverage and agree on the modelling dataset before training.

**Exit criteria:** Versioned dataset, data dictionary, provenance manifest and scientific quality report.

### Iteration 2 — Statistical baselines (Weeks 4–5)

**CS:** Implement historical mean, last-observed-value persistence, moving average, linear regression and exponential smoothing where history permits. Record reproducible evaluation results.

**Biotech:** Interpret trends, identify reporting artifacts and assess whether comparisons are scientifically justified.

**Exit criteria:** Baseline notebook, metrics table and interpretation report.

### Iteration 3 — Machine learning (Weeks 6–7)

**CS:** Compare Ridge regression, Random Forest, XGBoost and LightGBM. Consider temporal neural networks only if data volume and temporal coverage justify them. Track configurations and results.

**Biotech:** Review assumptions and aggregate variables, identify confounding factors and assess scientific plausibility of results.

**Exit criteria:** Reproducible training pipeline and model comparison against persistence.

### Iteration 4 — Generalization and leakage (Week 8)

**CS:** Compare random-split diagnostics with chronological holdouts and geographical holdouts. Fit preprocessing on training data only. Ensure forecast inputs would have been available at the forecast date.

**Biotech:** Investigate population differences, changes in reporting and reasons for poor transfer across regions.

**Exit criteria:** Generalization report with explicit split definitions and leakage checks.

### Iteration 5 — Explainability and uncertainty (Weeks 9–10)

**CS:** Evaluate permutation importance and SHAP for aggregate variables. Investigate bootstrap intervals, quantile regression or conformal prediction as appropriate. Measure interval coverage and width; flag missing data and distribution shift.

**Biotech:** Review explanations, distinguish statistical association from causation and document uncertainty arising from surveillance methodology.

**Exit criteria:** Uncertainty-aware forecasts, calibration results and scientific interpretation.

### Iteration 6 — Application and final report (Weeks 11–12)

**CS:** Build API and dashboard; integrate historical trends, regional comparisons, forecasts, uncertainty intervals, model benchmarks and downloadable reports. Add tests and deployment documentation.

**Biotech:** Validate displayed terminology, source attribution, scientific caveats and interpretation. Lead scientific review of the manuscript.

**Joint:** Finalize research paper, demo and reproducibility instructions.

**Exit criteria:** Working research application, documented repository and manuscript draft.

## 8. Evaluation framework

- MAE: mean absolute error in percentage points.
- RMSE: root mean squared error in percentage points.
- Forecast interval coverage and average interval width.
- Performance relative to persistence and other simple baselines.
- Performance across temporal and geographical holdouts.
- Sensitivity to missing observations and reporting inconsistencies.

Report both strengths and failures. Do not claim clinical validity or causality. A complex model that fails to outperform persistence is a valid negative research result.

## 9. Technical stack

| Layer | Proposed tools |
|---|---|
| Language | Python |
| Data processing | Pandas, Polars, NumPy |
| Storage | Parquet, DuckDB |
| Statistical modelling | SciPy, Statsmodels |
| Machine learning | Scikit-learn, XGBoost, LightGBM |
| Optional deep learning | PyTorch |
| Explainability | SHAP |
| Experiment tracking | MLflow |
| Backend | FastAPI |
| Frontend | React, TypeScript |
| Visualization | Plotly, Recharts, D3.js |
| Version control | Git, GitHub |
| Deployment | Docker |

CPU-based development is sufficient initially. No wet-lab work or dedicated GPU is required for the proposed scope.

## 10. Proposed repository structure

```text
amr-intelligence/
├── init.md
├── README.md
├── .gitignore
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
├── docs/
│   ├── literature/
│   ├── data_dictionary.md
│   └── scientific_validation.md
├── notebooks/
├── src/
│   ├── ingestion/
│   ├── preprocessing/
│   ├── models/
│   ├── evaluation/
│   └── uncertainty/
├── configs/
├── tests/
├── reports/
├── api/
└── frontend/
```

Keep large datasets, restricted data, credentials and generated model artifacts out of Git. Document dataset retrieval and versioning separately.

## 11. Research contribution

The proposed contribution is a systematic evaluation of uncertainty-aware AMR prevalence forecasting under heterogeneous, incomplete surveillance data. Potential research directions include geographical generalization, temporal distribution shift, missing-data robustness and hybrid statistical/ML forecasting. Novelty must be established through literature review; it is not yet verified.

## 12. Milestone checklist

- [ ] Review WHO surveillance report and published AMR benchmarking research.
- [ ] Review EMBL-EBI and BV-BRC resources.
- [ ] Finalize research question and scope.
- [ ] Verify data availability, licensing and coverage.
- [ ] Initialize shared GitHub repository.
- [ ] Prepare data dictionary and provenance manifest.
- [ ] Complete exploratory analysis and scientific quality assessment.
- [ ] Implement statistical baselines.
- [ ] Train and compare aggregate forecasting models.
- [ ] Evaluate temporal and geographical generalization.
- [ ] Implement uncertainty and explainability analysis.
- [ ] Complete scientific validation.
- [ ] Build and test dashboard.
- [ ] Write manuscript and reproducibility documentation.

## 13. Final deliverables

1. Reproducible data processing pipeline.
2. Curated, scientifically documented aggregate dataset.
3. Statistical and ML benchmarking report.
4. Generalization, uncertainty and scientific validation reports.
5. Interactive research dashboard.
6. Research manuscript and public code repository, subject to data licensing.

## 14. Assumptions and unresolved decisions

- The 12-week schedule and weekly commitment are planning estimates.
- Dataset access, licensing and historical coverage must be verified in Iteration 0–1.
- Model feasibility and research novelty are not established yet.
- The exact geographical scope and surveillance categories depend on data availability.
- Repository structure and technology choices are proposed defaults, not fixed requirements.
- The project is research-only and does not provide individual clinical predictions or treatment recommendations.
