# 05 — Preprocessing Specification

Two pipelines, one contract: every step is a pure, config-toggled, hash-logged function so that any ablation is exactly reproducible and any output file can be traced back through `metadata/provenance.jsonl`.

```
raw → [P2D | P3D] → data/02_processed/... → ROI crop → polar canonicalization → model
```

---

## P2D — the figure pipeline (regime R1)

| # | Step | Implementation | Config key | Ablatable |
|---|---|---|---|---|
| 1 | Panel split | projection-profile / connected-component split of multi-panel figures; min side 128 px | `p2d.panel_split` | – |
| 2 | Border & letterbox crop | remove uniform borders, caption strips | `p2d.autocrop` | – |
| 3 | Grayscale enforcement | detect colour overlays (channel variance); if colour → flag `colour_overlay`, convert with luminance and keep the flag | `p2d.grayscale` | – |
| 4 | Burned-in annotation handling | arrow/text mask (Module 03) → inpaint (Telea / LaMa) | `p2d.inpaint` | **yes — the shortcut audit** |
| 5 | Denoise (optional) | non-local means / BM3D, mild | `p2d.denoise` | yes |
| 6 | Intensity clip | percentile 1–99 within the brain region | `p2d.clip` | yes |
| 7 | Contrast normalization | none / CLAHE(clip=2.0, grid=8) / histogram match to a reference T2 | `p2d.contrast` | **yes** |
| 8 | Resize | isotropic letterbox to 224 / 256 / 384, `INTER_AREA` down, `INTER_CUBIC` up | `p2d.size` | **yes** |
| 9 | Standardize | per-image z-score inside the brain mask; then optionally scale to ImageNet stats for pretrained backbones | `p2d.norm` | yes |
| 10 | Sequence tag | classifier + human confirmation → written to metadata, **not** baked into pixels | – | – |

Augmentation (train only, from `configs/data/aug_*.yaml`):
horizontal flip (legitimate — bilateral symmetry; but ablated because asymmetry can be informative), rotation ±15°, scale 0.9–1.1, translation ±5 %, elastic (mild), gamma 0.7–1.4, brightness/contrast, Gaussian noise, **JPEG compression q ∈ [40, 95]**, **downsample-upsample blur** — the last two are deliberate *regime augmentation* to close the figure→scanner gap in the direction we actually need (train on degraded, test on clean).

Never: colour jitter (meaningless), vertical flip (anatomically invalid), aggressive CutMix on positives (destroys the annulus — ablate before adopting).

---

## P3D — the volumetric pipeline (regimes R2/R3)

| # | Step | Tool | Notes |
|---|---|---|---|
| 1 | DICOM → NIfTI | `dcm2niix` | keeps JSON sidecar with TE/TR/vendor → `metadata/scanner.csv` |
| 2 | De-identification | `pydicom` tag scrub + **defacing** (`pydeface`/`mri_deface`/FreeSurfer `mideface`) | required before any transfer |
| 3 | Reorient | `nibabel`/`SimpleITK` → RAS | |
| 4 | Bias-field correction | ANTs **N4** | T1/T2/FLAIR; **not** QSM |
| 5 | Denoise (optional) | ANTs `DenoiseImage` (Rician) | ablate |
| 6 | Resample | 1 mm iso (+ a native-resolution variant kept for the GP experiments — pallidal detail is easily destroyed by resampling) | |
| 7 | Intra-subject registration | rigid, `antsRegistration`, T2/SWI/QSM → T1 | mutual information |
| 8 | Skull stripping | SynthStrip (default) / HD-BET / antsPyNet / BET | Module 05; mask propagated from T1 |
| 9 | Spatial normalization | affine + SyN to MNI152NLin2009cAsym | **only** to transfer atlas GP labels; model input stays native by default |
| 10 | Intensity harmonization | z-score in brain mask (default) → WhiteStripe → Nyúl piecewise-linear → ComBat on derived features | `p3d.harmonize`; **fit on source sites only** |
| 11 | Pallidal slice selection | from the transferred GP mask: take the axial slice with max GP area ± k slices | produces 2D data comparable to R1 |
| 12 | Export | `.nii.gz` volumes + 2D PNG/NPZ slices + `gp_crops` + `polar` | |

QSM specifics (if raw phase available): phase unwrapping → background-field removal (V-SHARP/PDF) → dipole inversion (MEDI/STAR-QSM) via `SEPIA`/`QSMxT`. Out of scope for v1 unless a collaborator provides multi-echo data — but the *forward* model matters for research idea #6 (sim2real).

---

## ROI crop & polar canonicalization (shared)

```
GP centroid (Module 06)  →  square crop of side S = 4 × r_GP (default 64 mm / adaptive px)
                          →  resize to 96×96 (patch) 
                          →  log-polar warp about the centroid: (r, θ) grid, 64 × 128
                          →  circular padding along θ  (annulus becomes a horizontal band)
```

Two derived tensors per side: `gp_crop` (Cartesian) and `gp_polar` (log-polar), plus the 1-D **radial profile** `I(r)` (angle-averaged, and its per-θ matrix). RAP-Net consumes all three. Centroid jitter augmentation (±3 mm) is applied at train time so the model tolerates localization error — and jitter robustness is a reported metric.

---

## Determinism, caching, provenance

* Every step is `f(input_path, params) -> output_path` and writes a `transform` provenance event containing the input uid, params dict, code SHA and output sha256.
* Outputs are content-addressed; re-running with identical params is a no-op (cache hit).
* `--deterministic` sets seeds, `cv2.setNumThreads(1)`, `torch.use_deterministic_algorithms(True)`.
* A preprocessing **manifest hash** (hash of the ordered list of all step param dicts) is recorded in every training run so results can never be silently compared across different preprocessing.

---

## Metrics for the preprocessing module itself

| Metric | Target |
|---|---|
| Panel-split precision/recall vs 100 hand-checked figures | > 0.95 |
| Registration GP Dice (atlas → native, vs manual) | > 0.75 healthy; **report separately for iron-loaded GP** |
| Skull-strip Dice vs hand-corrected (n=30) | > 0.97 |
| Site-effect reduction: KL/Wasserstein between site intensity histograms, pre vs post harmonization | ≥ 50 % reduction |
| Downstream ΔAUC per toggled step (full ablation) | reported, with CIs |
| Runtime per case (P2D / P3D) | < 2 s / < 8 min |

---

## Expected outputs

```
data/02_processed/figures/<sequence>/<image_uid>.png
data/02_processed/volumes/<patient_uid>/{t1,t2,swi}_proc.nii.gz, brainmask.nii.gz
data/02_processed/gp_crops/<image_uid>_{L,R}.npy
data/02_processed/polar/<image_uid>_{L,R}.npy
metadata/preprocess_manifest.csv        # per-image step hashes
results/figures/qc_montage_*.png
results/tables/preprocessing_ablation.csv
```

## Research novelty of this module

1. An explicit, measured treatment of the **publication-figure ↔ clinical-scanner domain gap**, including regime augmentation as a mitigation and a quantified gap size.
2. The **polar canonicalization** of a named radiological sign as a reusable preprocessing primitive.
3. The empirical result (expected) that **standard MNI-atlas GP localization degrades precisely under the pathology of interest**, with a proposed fix (Module 06 route b/c).

## Priority

**P0** — P2D steps 1–9. **P1** — P3D, ROI/polar. **P2** — QSM reconstruction, ComBat on features.
