# 03 — Metadata Schema

Metadata is the spine of the project. Every experiment, split, stratification, statistical test and licence decision reads from these tables. They are validated in CI (`tests/test_schema.py`, `pandera`/custom validators in `src/tigereye/schema/`).

Storage: CSV for human editing + Parquet for pipelines (`metadata/*.csv` is authoritative; `*.parquet` is generated). Provenance is append-only JSONL.

---

## Table 1 — `metadata/cases.csv` (one row per **patient/case**)

| Field | Type | Vocabulary / rule | Notes |
|---|---|---|---|
| `patient_uid` | str, PK | `^[a-z0-9]{12}$` (content-derived) | **The grouping key for every split.** Merge conservatively across papers. |
| `source` | enum | `pmc, radiopaedia, journal, ixi, oasis, openneuro, adni, ppmi, 4rtni, clinical, other` | |
| `source_id` | str | PMCID / case id / subject id | |
| `regime` | enum | `figure, volumetric_public, clinical` | R1/R2/R3 |
| `site_id` | str | pseudonymized (`SITE-A`…) | for site-held-out splits; `PUB-<journal>` for figures |
| `diagnosis` | enum | `pkan_classic, pkan_atypical, nbia_other, healthy, parkinson, msa, psp, huntington, wilson, cbd, neuroferritinopathy, co_poisoning, other_bg, unknown` | |
| `diagnosis_certainty` | enum | `genetic_confirmed, clinical_definite, clinical_probable, reported_only, unknown` | PANK2 status drives this |
| `pank2_status` | enum | `positive, negative, not_tested, unknown` | |
| `age_years` | float | 0–100, nullable | figures often report only a range → use `age_min`/`age_max` |
| `age_min`,`age_max` | float | nullable | |
| `sex` | enum | `M, F, other, unknown` | |
| `age_at_onset` | float | nullable | |
| `disease_duration_y` | float | nullable | |
| `clinical_score_type` | enum | `bfmdrs, updrs, ndi, none, other` | |
| `clinical_score_value` | float | nullable | for the Tiger-Index correlation analysis |
| `n_images` | int | ≥1 | derived |
| `notes` | str | free text | |

---

## Table 2 — `metadata/images.csv` (one row per **image / slice / volume**)

| Field | Type | Vocabulary / rule |
|---|---|---|
| `image_uid` | str, PK | sha256[:16] of the *original* file bytes |
| `patient_uid` | FK → cases | |
| `article_id` | str | PMCID / DOI slug / `NA`. **Second grouping key** (same figure reused across papers) |
| `file_path` | str | relative to repo root |
| `file_sha256` | str | full hash |
| `parent_image_uid` | str | set when this is a panel split from a multi-panel figure |
| `panel_label` | str | `A`, `B`, `1c`… |
| `modality` | enum | `MR, CT, other` |
| `sequence` | enum | `T1, T1CE, T2, FLAIR, T2STAR, SWI, QSM, PD, DWI, ADC, unknown` |
| `sequence_source` | enum | `header, caption, classifier, radiologist` | how the sequence was determined |
| `plane` | enum | `axial, coronal, sagittal, 3d, unknown` |
| `slice_level` | enum | `pallidal, above, below, unknown` | pallidal-plane flag matters for negatives |
| `width_px`,`height_px` | int | |
| `bit_depth` | int | 8 or 16 |
| `pixel_spacing_mm` | float | nullable (unknown for figures) |
| `slice_thickness_mm` | float | nullable |
| `is_volume` | bool | NIfTI/DICOM series vs 2D |
| **`sign_present`** | enum | `1, 0, equivocal, unknown` | **Label A** — the *sign*, not the disease |
| `sign_left`,`sign_right` | enum | `1, 0, equivocal, unknown` | bilaterality |
| `sign_confidence` | int | 1–5 reader confidence |
| **`disease_label`** | enum | mirrors `cases.diagnosis` | **Label B** |
| `label_source` | enum | `caption, radiologist_r1, radiologist_r2, consensus, genetic+radiologist` |
| `annotation_burn` | bool | arrow/letter/text burned into pixels |
| `annotation_burn_type` | set | `arrow, letter, text, ruler, crosshair, roi_outline, none` |
| `has_gp_mask` | bool | |
| `has_bbox` | bool | |
| `qc_pass` | bool | |
| `qc_flags` | set | `blurry, low_res, colour_overlay, duplicate, not_brain, wrong_plane, heavy_artifact, cropped_gp` |
| `regime` | enum | denormalized from cases for fast filtering |
| `split_role` | enum | `dev, external_locked, calibration, reader_study, excluded` |
| `redistributable` | bool | from licence gate |
| `licence` | str | SPDX-ish: `CC-BY-4.0`, `CC-BY-NC-SA-3.0`, `CC0-1.0`, `publisher-permission`, `restricted-dua`, `unknown` |
| `attribution` | str | required string for CC BY-family reuse |
| `source_url` | str | |
| `accessed_utc` | ISO8601 | |

---

## Table 3 — `metadata/scanner.csv` (one row per image with header info; R2/R3 only)

`image_uid, manufacturer, model, field_strength_t, tr_ms, te_ms, ti_ms, flip_angle, echo_train_length, acquisition_matrix, pixel_bandwidth, coil, software_version, scan_date_shifted, protocol_name`

Scan dates are **date-shifted per patient** (a fixed random offset per `patient_uid`) so intervals survive while the real date does not. Vendors/models are kept because field strength and vendor are the two strongest confounders in cross-site analysis.

---

## Table 4 — `metadata/sites.csv`

`site_id, country, institution_type(academic/community/registry/publication), n_patients, n_images, scanners, dua_reference, contact_role, ethics_approval_id, data_received_utc`

---

## Table 5 — `metadata/licences.csv`

`image_uid, licence, licence_url, attribution, copyright_holder, redistributable, evidence_url, checked_by, checked_utc`

One row per image; the **licence gate** in code reads only this table. Nothing without a row here is exported.

---

## Table 6 — `metadata/annotations.csv`

`annotation_uid, image_uid, rater_id, rater_experience_y, created_utc, tool, type(mask|bbox|point|label), structure(gp_left|gp_right|rim_left|rim_right|core_left|core_right|arrow), path_or_geometry, tiger_index, notes, time_spent_s`

Multi-rater by construction: 3 raters × 60 images for the IRR subset, single rater elsewhere. STAPLE consensus stored as `rater_id=STAPLE`.

---

## Table 7 — `metadata/provenance.jsonl` (append-only)

```json
{"ts":"2026-07-26T10:11:12Z","event":"download","image_uid":"…","source":"pmc",
 "source_url":"https://…/fig1.jpg","article_id":"PMC1234567","licence":"CC-BY-4.0",
 "http_status":200,"bytes":183422,"sha256":"…","tool_version":"tigereye 0.1.0",
 "query_id":"Q1","user":"pi"}
{"ts":"…","event":"transform","input_uid":"…","output_uid":"…",
 "step":"panel_split","params":{"method":"projection","min_side":128},"code_sha":"…"}
```

Every byte that enters `data/` has a `download` (or `import`) event; every derived file has a `transform` event chain. This makes the dataset reconstructible and auditable — a hard requirement for *Scientific Data* and a soft one everywhere else.

---

## Table 8 — `metadata/splits/*.json`

```json
{"scheme":"grouped_stratified_cv","seed":1337,"created_utc":"…",
 "group_keys":["patient_uid","article_id"],
 "stratify_keys":["sign_present","sequence","regime"],
 "folds":[{"fold":0,"train":["uid1",…],"val":[…]},…],
 "external_locked_sha256":"…"}
```

---

## Controlled vocabularies

Defined once in `src/tigereye/schema/enums.py` and imported everywhere. Adding a value requires a code change + test update — deliberately, so vocabularies do not silently drift.

## Validation rules (enforced)

1. Every `images.patient_uid` exists in `cases.csv`; every `image_uid` is unique and equals the file hash prefix.
2. `sign_present=1` ⟹ `sequence ∈ {T2, FLAIR, T2STAR, SWI, QSM, PD}` (an EoT call on T1 alone is invalid) **and** `plane=axial` **and** `slice_level=pallidal`.
3. `diagnosis=pkan_*` ⟹ `pank2_status ∈ {positive, not_tested, unknown}`; `pank2_status=positive` ⟹ `diagnosis_certainty=genetic_confirmed`.
4. `redistributable=true` ⟺ `licence ∈ {CC0-1.0, CC-BY-*, CC-BY-SA-*, CC-BY-NC-*, CC-BY-NC-SA-*, publisher-permission}` and **not** `*-ND-*`.
5. No `image_uid` appears in two folds; no `patient_uid` spans train and val; no `article_id` spans train and val.
6. `split_role=external_locked` images never appear in any dev fold; the external manifest hash is checked at every evaluation.
7. `annotation_burn=true` images must have an entry in `01_interim/arrow_masks/` before being used for training.
8. Every image in `images.csv` has exactly one row in `licences.csv`.
9. Age/sex/sequence missingness is reported, never imputed silently.

Violations fail CI. Rule 5 in particular has its own dedicated test (`tests/test_splits.py::test_no_group_leakage`) because it is the failure mode most likely to invalidate the paper.

## Priority

**P0.** Write the schema before downloading anything — retro-fitting provenance is impossible.
