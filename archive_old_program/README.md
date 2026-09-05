# Tiger-Eye-AI

**Automatic detection, localization and quantification of the *Eye-of-the-Tiger* sign in brain MRI for Pantothenate Kinase-Associated Neurodegeneration (PKAN / NBIA-1).**

A reproducible research program — dataset, benchmark, models, statistical protocol and clinical deployment path — designed for publication in IEEE Access / Springer (Neuroinformatics, JDI, IJCARS) / Nature Scientific Reports / MICCAI workshops (MedAGI, DGM4MICCAI, UNSURE, iMIMIC, FAIMI).

---

## The one-paragraph thesis

PKAN affects 1–3 per 1,000,000 people. No public imaging dataset exists. The literature therefore contains **zero** externally-validated automatic detectors of the Eye-of-the-Tiger (EoT) sign. Almost all available positive images live inside *publication figures* (Radiopaedia, PMC Open Access, AJNR, rare-disease journals) — 8-bit, JPEG-compressed, screenshot-cropped, and **frequently annotated with arrows, letters and text burned into the pixels**. A naive "collect figures → fine-tune a ViT → report 98% AUC" study is not merely weak, it is *actively wrong*: the model learns the arrow, not the annulus. This program is built around that single hard truth. It contributes (1) a curated, provenance-tracked, licence-audited multi-source dataset, (2) an anatomy-informed low-data detector that exploits the **radial/annular geometry** of the sign instead of generic texture, (3) a rigorous shortcut/leakage audit protocol, (4) a quantitative severity biomarker ("Tiger Index") to replace the qualitative radiological gestalt, and (5) an open benchmark with a held-out clinical (non-figure) external test set, conformal risk control, and XAI faithfulness evaluation.

---

## What makes this a research program and not a classifier

| Naive project | This program |
|---|---|
| One dataset | 3 data *regimes*: publication-figure, public volumetric cohorts, clinical DICOM |
| One label | 3 label axes: **sign present**, **disease = PKAN**, **severity/stage** |
| Accuracy | 20+ metrics incl. calibration, conformal coverage, XAI faithfulness, cross-site delta |
| Train/test split | Nested CV + site-held-out + prospective external + reader study |
| "It works" | Pre-registered hypotheses, McNemar/DeLong/bootstrap, ablations, negative results reported |
| GradCAM screenshot | Quantus-style faithfulness + radiologist-ROI pointing game + counterfactuals |

---

## Repository map

```
docs/            research methodology (read 00 first)
configs/         Hydra/OmegaConf experiment configs — every result is config-addressable
src/tigereye/    the library (importable, tested, no notebook logic)
notebooks/       01..20 narrative notebooks that only *call* src/
scripts/         CLI entrypoints (acquire, preprocess, train, eval, report)
data/            00_raw → 01_interim → 02_processed → 03_splits (never edited in place)
metadata/        the single source of truth: case-level CSV/Parquet + JSON provenance
masks/           expert ROI masks (GP-left, GP-right, annulus, core)
annotations/     bounding boxes, arrow masks (for shortcut audit), reader-study responses
results/         figures, tables, logs, checkpoints — all regenerable from configs
```

## Documents

| Doc | Contents |
|---|---|
| [00_program_overview.md](docs/00_program_overview.md) | **Master spec: all 20 modules × 9 required fields** |
| [01_literature_review.md](docs/01_literature_review.md) | 10-category taxonomy, 60-paper seed list, screening protocol |
| [02_dataset_strategy.md](docs/02_dataset_strategy.md) | Acquisition per source, licence gating, dedup, size targets |
| [03_metadata_schema.md](docs/03_metadata_schema.md) | Field-by-field schema, controlled vocabularies, validation rules |
| [04_annotation_protocol.md](docs/04_annotation_protocol.md) | Reader instructions, EoT definition, mimics, IRR statistics |
| [05_preprocessing_spec.md](docs/05_preprocessing_spec.md) | 2D figure pipeline + 3D volumetric pipeline, harmonization |
| [06_modeling_spec.md](docs/06_modeling_spec.md) | Model zoo, SSL, few-shot, segmentation, detection, the RAP-Net idea |
| [07_evaluation_protocol.md](docs/07_evaluation_protocol.md) | Metrics, splits, leakage rules, benchmark submission format |
| [08_statistics_plan.md](docs/08_statistics_plan.md) | Pre-registered hypotheses, tests, power, multiplicity |
| [09_research_gaps_and_ideas.md](docs/09_research_gaps_and_ideas.md) | **13 unsolved gaps → 13 publishable papers with target venues** |
| [10_deployment_and_dashboard.md](docs/10_deployment_and_dashboard.md) | Serving, dashboard, regulatory posture |
| [11_ethics_licensing_governance.md](docs/11_ethics_licensing_governance.md) | Licences, IRB, redistribution, dual-use, data card |
| [12_roadmap_and_priorities.md](docs/12_roadmap_and_priorities.md) | 24-month plan, P0/P1/P2, risks, go/no-go gates |
| [13_paper_plan.md](docs/13_paper_plan.md) | 5-paper portfolio, figure plans, venue calendar |

## Quickstart

```bash
python -m venv .venv && source .venv/Scripts/activate     # Windows Git Bash
pip install -e ".[dev]"                                    # base + dev
pip install -e ".[dl]"                                     # torch/timm/monai when ready

# 1. build the metadata skeleton and validate it
python scripts/init_metadata.py
python scripts/validate_metadata.py metadata/cases.csv

# 2. harvest PMC Open-Access candidate figures (licence-filtered, provenance-logged)
python scripts/acquire_pmc.py --query-file configs/data/pmc_queries.yaml --max-articles 400

# 3. dedup + QC
python scripts/dedup_images.py data/00_raw --out metadata/duplicates.csv

# 4. preprocess figure panels → normalized 2D slices
python scripts/preprocess_2d.py --in data/00_raw --out data/02_processed/figures

# 5. splits (grouped by case AND source, stratified by label+sequence)
python scripts/make_splits.py --scheme site_holdout

# 6. train / evaluate
python scripts/train.py experiment=baseline_resnet18
python scripts/evaluate.py --run results/checkpoints/baseline_resnet18
```

## Non-negotiable rules (enforced in code and CI)

1. **No image enters `data/` without a provenance record** (`source_url`, `licence`, `accessed_utc`, `sha256`).
2. **Licence gate**: only CC BY / CC BY-SA / CC BY-NC / CC BY-NC-SA / CC0 / public-domain figures are retained for a redistributable dataset. `ND` variants are usable for *reading* only, never for a derived release (see [11](docs/11_ethics_licensing_governance.md)).
3. **Splits are grouped by `patient_uid` and by `article_id`** — the same patient appears in many papers; the same figure is reused across journals. Ungrouped splitting is the #1 way this project could produce a fraudulent AUC.
4. **Every figure-derived image carries an `annotation_burn` flag** (arrow/letter/text present). Models are trained and evaluated with and without arrow inpainting; a model whose AUC collapses after inpainting is reported as a shortcut learner, not hidden.
5. **The primary endpoint is measured on the clinical (non-figure) external set.** Figure-set numbers are secondary and always labelled as such.
6. **Restricted cohorts (ADNI, OASIS-3/4, PPMI, 4RTNI, fastMRI, UK Biobank) are never redistributed.** Only manifests (subject IDs + preprocessing hashes) ship in this repo.
7. Synthetic/generated images never appear in any validation or test set.

## Status

Design complete. Priority-1 code (schema, PMC acquisition, dedup, 2D/3D preprocessing, ROI, splits, training loop, metrics, calibration, bootstrap, statistical tests, conformal prediction, XAI, dashboard, API) is implemented as a working scaffold; heavier third-party-dependent paths (HD-BET, ANTs, nnU-Net, MedSAM) are wired as documented adapters and marked `NotImplementedError` where an external binary or credentialed dataset is required. See [12_roadmap_and_priorities.md](docs/12_roadmap_and_priorities.md).

## Citation

See [CITATION.cff](CITATION.cff).
