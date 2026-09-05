# 04 — Annotation Protocol & Reference-Standard Definition

The reference standard is the weakest link in every rare-disease imaging study. This document is written so that a reader who has never met the project can reproduce our labels, and so that a reviewer can see exactly how equivocal cases were handled.

---

## 1. Operational definition of the Eye-of-the-Tiger sign

**Required, all four:**

1. **Sequence** — axial T2-weighted (or T2-FLAIR / PD / T2*); the call is made on T2-type contrast. QSM/SWI are annotated on a **separate scale** (§1.3).
2. **Location** — globus pallidus, predominantly antero-medial, at the pallidal axial plane (level of the anterior commissure / mid-basal-ganglia).
3. **Pattern** — a **central region of hyperintensity** relative to adjacent pallidal tissue, **surrounded by a rim/zone of marked hypointensity** (hypointense relative to putamen and to white matter).
4. **Bilaterality and symmetry** — present in both hemispheres with broadly symmetric appearance. Unilateral findings are recorded as `sign_left`/`sign_right` and labelled `equivocal` at the image level, with a comment.

**Grading (recorded as `sign_confidence` 1–5 and `eot_grade`):**

| Grade | Description |
|---|---|
| 0 | Absent — no pallidal hypointensity beyond age-expected, no central hyperintensity |
| 1 | Pallidal hypointensity only (iron) **without** central hyperintensity → *not* EoT (this is the key distractor class) |
| 2 | Equivocal — faint or partial central hyperintensity, or unilateral |
| 3 | Definite EoT, small/faint core |
| 4 | Classic, conspicuous EoT with well-defined core and rim |

Grade ≥ 3 = `sign_present=1`; grade 2 = `equivocal`; grade ≤ 1 = `0`. **Primary analysis excludes `equivocal` from the binary task and reports them separately** (and a secondary analysis treats them as positive — pre-specified in [08](08_statistics_plan.md)).

### 1.1 Mimics to be actively recorded (`mimic_class`)

`msa_p`, `psp`, `cbd`, `neuroferritinopathy`, `wilson`, `co_poisoning`, `early_onset_levodopa_responsive_parkinsonism`, `mitochondrial`, `post_hypoxic`, `manganese/hepatic`, `calcification (Fahr)`, `normal_ageing_iron`.

Two of these deserve special care: **PSP/MSA** (reported EoT-like appearance) and **pallidal calcification** (bright on T1, dark on T2* — a common false positive). A model that cannot separate grade-1 iron-only pallidal hypointensity from true EoT is clinically useless; therefore the annotation protocol *forces* grade 1 to exist as a class.

### 1.2 Not-the-disease rule

`sign_present` and `disease_label` are annotated **independently and by different information**: the sign comes from the image, the disease from genotype/clinical report. Readers annotating the sign are **blinded to the diagnosis** wherever the source permits (impossible for figures whose caption states the diagnosis → record `blinded=false` for those, and run a sensitivity analysis restricted to blinded reads).

### 1.3 SWI/QSM addendum

On SWI/T2*/QSM the pallidum shows diffuse hypointensity / high susceptibility; the "eye" core is frequently **not** visible. Annotate: `pallidal_iron_burden` (0–3 ordinal), `core_visible_on_swi` (bool), and **do not** apply the T2 EoT definition. Cross-sequence agreement (T2 vs SWI in the same patient) is itself a reportable result.

---

## 2. Segmentation masks

Three structures **per side** (6 labels + background):

| Label | Definition |
|---|---|
| `gp_left/right` | whole globus pallidus (GPe+GPi), standard anatomical boundaries |
| `rim_left/right` | the hypointense zone within/around GP (iron rim) |
| `core_left/right` | the central hyperintense region ("the pupil") |

Rules: annotate on the single axial slice where the sign is most conspicuous (for 2D figures) or on all slices containing GP (for volumes, then 3D). Core must be topologically *inside* rim ∪ gp; enforced by a post-hoc topology check. Voxels ambiguous between rim and normal GP are assigned to `gp` only.

Tooling: **ITK-SNAP** or **3D Slicer** for volumes, **Label Studio** or **CVAT** for 2D figures. Masks stored as NIfTI (volumes) or PNG with a fixed palette (2D). Every mask carries `rater_id`, `time_spent_s`, and the tool version.

**Multi-rater subset**: 60 images × 3 raters (1 neuroradiologist ≥ 10 y, 1 radiologist 3–5 y, 1 trained researcher). Consensus by **STAPLE**; the neuroradiologist adjudicates disagreements > 0.3 Dice. Report **inter-rater Dice as the performance ceiling** in every segmentation table (per *Metrics Reloaded*).

---

## 3. Bounding boxes (detection)

Two classes: `gp_left`, `gp_right`. Box = tight around GP with 10 % margin. 500+ boxes, COCO JSON. `iscrowd=0`, plus a custom attribute `sign_present` per box so detection and classification share one annotation file.

---

## 4. Arrow / burned-in-annotation masks (the shortcut audit)

For every figure-regime image, annotate **all non-anatomical pixels**: arrows, arrowheads, letters, numbers, rulers, crosshairs, ROI outlines, institutional text. Fast protocol: automatic candidate detection (morphological + OCR) → human correction, ~15 s/image. 500+ images. These masks are used to (a) inpaint, (b) mask out attributions, (c) train the arrow segmenter, (d) compute the shortcut-leakage index.

**This is a novel annotation layer that no comparable dataset provides.**

---

## 5. The Tiger Index (quantitative reference)

Because "eye of the tiger" is currently a qualitative gestalt, define a reproducible scalar:

Let the GP-centred, log-polar-resampled patch have mean radial intensity profile `I(r)`, r ∈ [0, R], normalized by robust within-slice statistics (median and IQR of the ipsilateral putamen, which is the radiologist's implicit reference).

```
TI = ( mean(I(r) for r in core_band) − mean(I(r) for r in rim_band) ) / IQR_putamen
core_band = [0, 0.35R]     rim_band = [0.45R, 0.85R]
```

Report also: `core_area_mm2`, `rim_thickness_mm`, `rim_contrast`, `annulus_closure` (fraction of angular bins θ where the rim minimum is below a threshold — i.e. how *complete* the ring is), and `asymmetry = |TI_left − TI_right|`.

Validation required before TI can be called a biomarker:
* **Reliability** — intra-rater (same rater, 2 sessions, ≥ 2 weeks apart) and inter-rater ICC(2,1) on 60 cases; target ICC > 0.75.
* **Construct validity** — TI vs radiologist grade (Spearman ρ), TI vs `clinical_score_value`, TI vs age/disease duration.
* **Robustness** — TI computed from automatic vs manual masks (Bland-Altman); TI stability under JPEG compression, resampling, and centroid jitter (this matters because most inputs are figures).
* **Discrimination** — TI alone as a classifier (ROC-AUC) vs deep models: a strong TI is a *feature*, a weak TI is a *finding*.

Both `annotations.csv:tiger_index` (human-mask-derived) and a model-derived TI are stored.

---

## 6. Reader workflow and QA

1. **Calibration session** — all raters annotate the same 20 training cases (10 positive incl. 3 grade-2, 5 grade-1 iron-only, 5 normal); disagreements discussed; the definition above is refined *once* and then frozen with a version number (`protocol_v1.0`).
2. **Blinded independent reads** — randomized presentation order, diagnosis hidden where possible, no access to other raters' reads.
3. **Adjudication** — third reader for disagreements; consensus label stored with `label_source=consensus`.
4. **Agreement statistics** — Cohen's κ (2 raters) / Fleiss' κ (3+) for `sign_present`, quadratic-weighted κ for `eot_grade`, ICC for TI, Dice for masks. **Report these before reporting any model result** — a model cannot meaningfully exceed the reference standard's own reliability.
5. **Re-read reliability** — 10 % of cases re-presented after ≥ 2 weeks for intra-rater κ.
6. **Audit trail** — annotation events appended to `metadata/provenance.jsonl`.

---

## 7. Reader study protocol (for Module 20)

Design: **multi-reader multi-case (MRMC)**, fully crossed, 200 cases (60 positive incl. 15 grade-2, 60 difficult negatives, 80 normal), 6 readers (2 neuroradiologists, 2 general radiologists, 2 residents), two arms with a ≥ 4-week washout: **unassisted** then **AI-assisted** (probability + prediction set + XAI overlay + Tiger Index).

Endpoints: change in sensitivity/specificity, AUC (MRMC ROC via the Obuchowski-Rockette/Dorfman-Berbaum-Metz method, `RJafroc`/`iMRMC`), reading time, confidence, and **rate of appropriate reliance** (does the reader follow correct AI advice and reject incorrect advice?). Pre-register; obtain ethics approval early — this is the P1 long-lead item alongside collaborator recruitment.

## Priority

**P0** for §1 (definition) and §4 (arrow masks); **P1** for §2, §3, §5; **P1 (protocol)/P2 (execution)** for §7.
