# 06 — Modeling Specification

## 0. Task definitions (all share one metadata source, one split file)

| Task | Input | Output | Primary metric |
|---|---|---|---|
| **T1 — Sign classification** | axial T2-type slice (or GP crop) | P(sign_present), per-side | PR-AUC |
| **T2 — Disease classification** | slice + optional sequence tag | P(PKAN) vs mimic vs normal (multi-class) | macro PR-AUC, balanced acc |
| **T3 — GP localization** | slice / volume | 2 centroids + radii, or GP mask | centroid error (mm), Dice |
| **T4 — Rim/core segmentation** | GP crop | 6-class mask | Dice, HD-95, NSD |
| **T5 — Detection** | full slice | 2 boxes with scores | FROC, mAP |
| **T6 — Quantification** | GP crop + masks | Tiger Index, rim thickness, asymmetry | ICC vs human, Bland-Altman |
| **T7 — Retrieval / caption** | figure | nearest cases, structured report | recall@k, factual consistency |

T1 is primary. T2 is what clinicians actually want. T6 is the biomarker contribution. Never train a single head on a mixture of T1 and T2 labels.

---

## 1. Model zoo (all behind one registry: `tigereye.models.registry.build_model(name, cfg)`)

**Classical / interpretable floor**
`radial_profile_lr` — logistic regression on the 1-D radial profile + Tiger Index features.
`radiomics_lgbm` — PyRadiomics (first-order, GLCM, GLRLM, shape) on GP ROI + LightGBM, with ComBat harmonization. *This baseline is frequently competitive at n≈300 and must be beaten honestly.*

**CNNs** — `resnet18/50`, `densenet121`, `efficientnet_b0/b3`, `efficientnetv2_s`, `convnext_tiny/small`, `convnextv2_tiny` (via `timm`), each with `{imagenet, radimagenet, ssl_ours, scratch}` initialization.

**Transformers** — `vit_small_patch16_224`, `vit_base_patch16_224`, `vit_small_patch8_224` (patch-8 matters: the sign is small), `deit3_small`, `swin_tiny/small`, `swinv2_tiny`, `maxvit_tiny`, `medvit_small`.

**Foundation** — `biomedclip` (zero-shot / linear probe / LoRA), `rad_dino`, `dinov2_vitl14` (frozen + kNN), `medsam`/`sam2` (promptable segmentation), `swinunetr_ssl` (3D).

**Segmentation** — `unet_smp`, `nnunetv2`, `swinunetr`, `unetr`, `mednext`, `prob_unet` (multi-rater).

**Detection** — `fasterrcnn_r50_fpn`, `retinanet_r50_fpn`, `deformable_detr`, `nndetection` (3D). *(Ultralytics YOLO is AGPL-3.0 — excluded from the released benchmark; may be reported as a reference number only.)*

**Flagship** — `rapnet_*` (below).

---

## 2. RAP-Net — Radial-Annulus Prior Network

### Motivation
The EoT sign is defined by an *ordering of intensities along the radius* from the pallidal centre, an *angularly closed* dark ring, and *bilateral symmetry*. A generic CNN must learn these invariances from ~300 positives. We build them in.

### Architecture

```
                 ┌── appearance branch: CNN/Swin on Cartesian GP crop (96×96) ──┐
GP crop (L,R) ───┤                                                              ├── fusion (concat + MLP) ── heads
                 ├── polar branch: 2-D conv on log-polar map (r×θ = 64×128),    │
                 │   circular padding along θ, anisotropic kernels (3×7)        │
                 └── profile branch: 1-D CNN / tiny transformer over I(r)       ┘
                     (angle-averaged radial profile, 64 values)

Siamese symmetry module: the same encoder runs on left and right crops;
features f_L, f_R → [f_L, f_R, |f_L − f_R|, f_L ⊙ f_R] → symmetry-aware fusion.

Heads:
  h_sign      : per-side BCE (sign_left, sign_right) + image-level max/mean pooling
  h_grade     : ordinal head over eot_grade (CORAL/CORN ordinal loss)
  h_ti        : regression to the Tiger Index (auxiliary, physics-motivated)
  h_profile   : reconstruct I(r) (auxiliary self-supervision, free labels)
```

### Losses
```
L = λ1·BCE_side + λ2·Ordinal(grade) + λ3·SmoothL1(TI) + λ4·MSE(profile)
  + λ5·AngularConsistency + λ6·SymmetryReg
```
* **AngularConsistency** — penalize variance of the ring response across θ for positives (a true annulus is closed) and reward it for grade-1 iron-only cases (diffuse, no ring).
* **SymmetryReg** — encourage `|f_L − f_R|` to be small for positives (bilateral) and unconstrained for negatives.

### Equivariance
Rotation about the GP centre becomes **translation along θ** in the polar branch → circular convolutions give exact rotation equivariance for free. Optionally use `escnn` steerable convs in the appearance branch as a comparison.

### Ablations (all required for the paper)
`appearance-only` (≡ a standard CNN), `polar-only`, `profile-only`, `+symmetry`, `+TI aux`, `+angular consistency`, full; and **GT-centroid vs predicted-centroid** to separate localization error from classification error; and centroid-jitter sweep 0–5 mm.

### Hypotheses (pre-registered)
* **H1** RAP-Net ≥ best generic backbone in PR-AUC on the external set (ΔPR-AUC > 0.05).
* **H2** RAP-Net's advantage **grows as n_positives shrinks** (interaction term significant on the label-efficiency curve).
* **H3** RAP-Net attributions align better with expert rim/core masks (higher pointing-game / IoU) than generic CNNs.
* **H4** RAP-Net is more robust to JPEG/blur regime shift than generic backbones.

If H1 fails but H2/H3 hold, that is still a publishable and honest result — say so in the pre-registration.

---

## 3. Self-supervised pretraining

**Corpora**: (a) ~50–200 k unlabelled brain-MRI figures harvested from PMC (free, same regime as the positives — nobody has used this); (b) IXI/OASIS/OpenNeuro/ADNI slices and volumes; (c) 3D volumes for the volumetric track.

**Methods**: MAE and DINO (2D ViT), SimCLR/BYOL (2D CNN), SparK (ConvNeXt), Models-Genesis / vox2vec / SwinUNETR-SSL (3D).

**Anatomy-aware pretext tasks (novel)**:
1. *GP inpainting* — mask the pallidal region, reconstruct it (forces the model to model pallidal appearance).
2. *Radial-profile prediction* — predict `I(r)` of a masked ROI.
3. *Hemisphere correspondence* — given left GP, retrieve the matching right GP among distractors.
4. *Slice-position regression* — predict axial level (gives anatomical grounding cheaply).
5. *Sequence-contrast prediction* — predict T1/T2/FLAIR/SWI from the image (free labels from R2 headers).

Evaluation: linear probe, kNN, and fine-tune at 5/10/25/50/100 % labels; CKA between SSL and supervised representations.

---

## 4. Few-shot & long-tail

Prototypical networks / SimpleShot on SSL or BiomedCLIP features; Tip-Adapter-F; LoRA fine-tuning; logit adjustment and class-balanced focal loss for the 1:50 prevalence; deep ensembles + TTA (which is also the uncertainty backbone). **Episodes are grouped by patient and article** — the single most important implementation detail, and a documented flaw in much of the few-shot medical literature.

---

## 5. Generative augmentation (careful, P3)

Latent diffusion / SPADE-style synthesis of pallidal appearance, or **physics-based simulation**: take a healthy T2 volume, add a simulated susceptibility source in GP with a realistic spatial pattern (core spared, rim loaded), forward-model to T2/T2*/SWI signal, render. Advantages over GANs: labels are exact, severity is a controllable parameter, and it does not hallucinate.

**Hard rules**: synthetic data never enters validation or test; every synthetic-trained result is reported alongside its real-only counterpart; a synthetic-detector sanity check is run (if a classifier separates synthetic from real at AUC > 0.9, the synthesis is not usable for augmentation without domain randomization).

---

## 6. Training protocol (identical for all models — this is what makes the benchmark fair)

| Item | Setting |
|---|---|
| Splits | 5×5 nested CV, grouped by `patient_uid` + `article_id`, stratified by (`sign_present`, `sequence`, `regime`) |
| Seeds | 3 per configuration; report mean ± 95 % CI over seeds *and* folds |
| Optimizer | AdamW, lr 3e-4 (CNN) / 1e-4 (ViT), cosine schedule, 5-epoch warmup, wd 0.05 |
| Batch | 32 (adjust by memory); class-balanced sampler |
| Loss | BCE with `pos_weight` (or focal γ=2) — chosen once by CV, then frozen |
| Epochs | 100 with early stopping on inner-fold PR-AUC, patience 15 |
| Precision | AMP bf16/fp16; `torch.compile` where stable |
| EMA | decay 0.999 |
| Model selection | inner fold only; the outer fold is touched once |
| External set | evaluated **once**, at the end, with the config frozen and hash-logged |
| Logging | MLflow: config hash, git SHA, data manifest hash, seed, all metrics, per-image predictions |

Per-image predictions are always written to Parquet (`image_uid, patient_uid, site, sequence, y_true, y_prob, y_pred, model, fold, seed`) because every statistical test in [08](08_statistics_plan.md) reads from that file.

## Priority

**P1** — classical floor, CNN baselines, RAP-Net, ViT/Swin comparison. **P2** — SSL, foundation models, few-shot, segmentation, detection. **P3** — generative/physics synthesis.
