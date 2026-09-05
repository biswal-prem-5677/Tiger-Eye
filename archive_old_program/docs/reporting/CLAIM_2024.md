# CLAIM 2024 Checklist (Checklist for Artificial Intelligence in Medical Imaging)

Fill the "Where" column with section/page as each paper is written. Items marked **N/A** must state why.

| # | Item | Addressed by | Where |
|---|---|---|---|
| **Title & Abstract** | | | |
| 1 | Identify as AI/ML study, state modality and task | "automated detection of the Eye-of-the-Tiger sign on T2-weighted MRI" | |
| 2 | Structured abstract with data, model, external result | [13](../13_paper_plan.md) writing standards | |
| **Introduction** | | | |
| 3 | Scientific/clinical background | [01](../01_literature_review.md) C1–C2 | |
| 4 | Study objectives and hypotheses | [08](../08_statistics_plan.md) §1–2 | |
| **Methods — study design** | | | |
| 5 | Prospective/retrospective; registration | Retrospective; OSF pre-registration | |
| 6 | Study goal (model development / validation / both) | Both, with a sealed external set | |
| **Methods — data** | | | |
| 7 | Data sources, eligibility, dates | [02](../02_dataset_strategy.md) §4 | |
| 8 | Inclusion/exclusion at patient and image level | [02](../02_dataset_strategy.md), [03](../03_metadata_schema.md) rules | |
| 9 | Data pre-processing steps | [05](../05_preprocessing_spec.md) | |
| 10 | Selection of data subsets | [07](../07_evaluation_protocol.md) §1 | |
| 11 | Definitions of data elements | [03](../03_metadata_schema.md) | |
| 12 | De-identification methods | [11](../11_ethics_licensing_governance.md) §4 | |
| 13 | Handling of missing data | [08](../08_statistics_plan.md) §3 | |
| **Methods — reference standard** | | | |
| 14 | Definition of the reference standard and rationale | [04](../04_annotation_protocol.md) §1 | |
| 15 | Rationale for choosing it | Genotype + expert consensus; both recorded | |
| 16 | Source of ground-truth annotations; qualifications | [04](../04_annotation_protocol.md) §6 | |
| 17 | Annotation tools | ITK-SNAP / Label Studio, versions logged | |
| 18 | Inter- and intra-rater variability measured | [04](../04_annotation_protocol.md) §6 (κ, ICC, Dice) | |
| **Methods — model** | | | |
| 19 | Detailed model description | [06](../06_modeling_spec.md) | |
| 20 | Software/hardware/versions | `pyproject.toml`, Docker image, MLflow logs | |
| 21 | Training approach, initialization, hyperparameters | [06](../06_modeling_spec.md) §6 | |
| 22 | Method of selecting the final model | Inner-fold PR-AUC, ties by ECE | |
| 23 | Ensembling if used | 5-seed deep ensemble, documented | |
| **Methods — evaluation** | | | |
| 24 | Metrics of model performance and rationale | [07](../07_evaluation_protocol.md) §2 (+Metrics Reloaded) | |
| 25 | Statistical measures of significance and uncertainty | [08](../08_statistics_plan.md) §3 | |
| 26 | Robustness/sensitivity analyses | E6 stress tests, equivocal sensitivity analysis | |
| 27 | Interpretability/explainability methods | [16 in 00](../00_program_overview.md), faithfulness-evaluated | |
| 28 | Validation/testing subsets independence | [07](../07_evaluation_protocol.md) §1 anti-leakage checklist | |
| **Results** | | | |
| 29 | Flow of participants/cases | PRISMA-style + dataset flow diagram | |
| 30 | Demographic and clinical characteristics | `metadata/cases.csv` summary table | |
| 31 | Performance metrics with uncertainty | patient-level BCa CIs | |
| 32 | Failure analysis of incorrect cases | dedicated subsection with example panels | |
| **Discussion** | | | |
| 33 | Study limitations incl. bias | [13](../13_paper_plan.md) writing standards | |
| 34 | Implications for practice | research-use-only posture, [10](../10_deployment_and_dashboard.md) §7 | |
| **Other** | | | |
| 35 | Registration number and name | OSF ID | |
| 36 | Where the full protocol can be accessed | this repo + OSF | |
| 37 | Funding and role of funders | per paper | |
| 38 | Conflicts of interest | per paper | |
| 39 | Code and data availability | Zenodo DOI + HuggingFace + GitHub | |
