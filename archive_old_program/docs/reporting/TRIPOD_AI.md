# TRIPOD+AI Checklist (diagnostic prediction-model reporting)

Applies to the diagnostic-accuracy papers (P1, P2, P4). Complete alongside [CLAIM_2024.md](CLAIM_2024.md); the two overlap but reviewers at clinical venues expect TRIPOD+AI specifically.

| Section | Item | Our answer |
|---|---|---|
| Title | Identify as developing/validating a multivariable prediction model using AI | "development and external validation of a deep-learning model for detection of the Eye-of-the-Tiger sign" |
| Abstract | Structured summary incl. objective, data, model, results with CIs, limitations | see [13](../13_paper_plan.md) |
| Introduction | Rationale, objectives, whether development, validation, or both | Both; ultra-rare disease with no existing model |
| Methods — source of data | Study design, data sources, dates, setting | Retrospective multi-source; publication-derived development set + multi-centre clinical external set |
| Methods — participants | Eligibility, setting, treatments if relevant | [02](../02_dataset_strategy.md), [03](../03_metadata_schema.md) |
| Methods — outcome | Definition, how and when assessed, blinding | EoT sign by consensus expert read, blinded where source permits; PKAN by PANK2 |
| Methods — predictors | Definition, timing, blinding | Image only (+ sequence tag); readers blinded to model output |
| Methods — sample size | How determined | Precision-based justification, [08](../08_statistics_plan.md) §4 |
| Methods — missing data | How handled | No imputation of stratification variables; counts reported |
| Methods — analytical methods | Model type, predictor handling, hyperparameter selection, class imbalance, resampling | [06](../06_modeling_spec.md) §6 |
| Methods — model output | Nature of output (probability), thresholds and how chosen | Calibrated probability; threshold pre-specified for sensitivity ≥ 0.95 |
| Methods — performance measures | Discrimination, calibration, clinical utility | PR-AUC/ROC-AUC, ECE + calibration slope/intercept, decision-curve/NNR analysis |
| Methods — model updating | Any recalibration | Temperature scaling on a dedicated calibration split |
| Methods — fairness | Subgroup analyses planned | sex, age band (paediatric/adult), field strength, vendor, site, sequence |
| Methods — ethics | Approval, consent, data protection | [11](../11_ethics_licensing_governance.md) §4 |
| Results — participants | Flow diagram, characteristics, comparison of development vs validation sets | dataset flow figure + characteristics table |
| Results — model development | Final model specification, hyperparameters | released configs + weights |
| Results — model performance | With CIs, calibration plots, per-subgroup | [07](../07_evaluation_protocol.md) §3 |
| Results — model updating | Recalibration effects | pre/post ECE table |
| Discussion | Interpretation, comparison with prior work, limitations, generalizability | incl. figure-regime bias and small external n |
| Other | Supplementary information, funding, COI, data/code availability, registration | Zenodo/GitHub/OSF |
| **AI-specific** | Reproducibility: code, seeds, environment, compute | Apache-2.0 code, pinned envs, Docker, seeds recorded |
| **AI-specific** | Data provenance and licensing | `metadata/provenance.jsonl`, `metadata/licences.csv` |
| **AI-specific** | Risk of bias assessment (PROBAST-AI style) | self-assessment table in supplementary |
| **AI-specific** | Human-AI interaction, if applicable | reader study P5 |
| **AI-specific** | Potential for data contamination of pretrained models | **explicit PMC contamination audit** — [07](../07_evaluation_protocol.md) §4 |
