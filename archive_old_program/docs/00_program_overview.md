# 00 — Program Overview: Master Module Specification

Every module below is specified with the nine required fields:
**Folder · Roadmap · Libraries · Models · Preprocessing · Metrics · Outputs · Novelty · Publication contribution · Priority**

Priority scale: **P0** = blocking, nothing works without it · **P1** = required for first paper · **P2** = required for the full program / second and third papers · **P3** = stretch, high-novelty.

---

## 0. Clinical and scientific framing (read before any code)

**The sign.** On axial T2-weighted (and T2-FLAIR) images the *Eye-of-the-Tiger* sign is a **bilateral, symmetric central region of hyperintensity within the antero-medial globus pallidus, surrounded by a rim of marked hypointensity** caused by pathological iron accumulation. Three consequences drive the whole design:

1. **It is a geometric pattern, not a texture.** Core + annulus + bilateral symmetry. Generic ImageNet CNN features are a poor inductive bias for a ~10–20 mm annular target inside a 256² slice. This is exploited in Module 6 and Module 10 (RAP-Net).
2. **It is sequence-dependent.** On SWI/QSM/T2* the pallidal iron is uniformly hypointense/high-susceptibility and the "central hyperintensity" is often **absent**; on T1 it is largely invisible. A sequence-agnostic model is scientifically incoherent. Sequence is therefore a first-class metadata field and a stratification variable, never a nuisance.
3. **The sign is not the disease.** EoT is highly suggestive of PKAN (PANK2-confirmed) but is reported in neuroferritinopathy, MSA-P, PSP, CO poisoning, early-onset levodopa-responsive parkinsonism, Wilson disease and cortico-basal degeneration ("faux eye-of-the-tiger"). Conversely PANK2-positive patients may lack it early or lose it late. **Two separate label heads** (`sign_present`, `disease_label`) plus a `mimic_class` head. Papers that conflate them are a known weakness of the field.

**Three data regimes, never mixed silently.**

| Regime | Source | Bit depth / geometry | Role |
|---|---|---|---|
| **R1 figure** | Radiopaedia, PMC OA, journals | 8-bit RGB screenshot, unknown FOV/spacing, JPEG artifacts, burned-in arrows | Training + development only |
| **R2 volumetric public** | IXI, OASIS, OpenNeuro, ADNI, PPMI, 4RTNI, IXI-PD | 16-bit NIfTI, known spacing | Negatives, difficult negatives, SSL pretraining |
| **R3 clinical** | Collaborating hospitals, DICOM | 12–16-bit DICOM, full headers | **Primary external test set** + cross-site validation |

`regime` is a mandatory metadata field. The primary endpoint is R3. Any claim resting only on R1 is labelled *development-set performance* in every table.

---

## 01 — Literature Review

* **Folder** — `docs/01_literature_review.md`, `docs/literature/` (`*.bib`, `screening.csv`, `extraction.csv`, PRISMA counts), `notebooks/01_literature_map.ipynb`
* **Roadmap** — (1) define 10 topic categories; (2) systematic queries on PubMed/PMC/Scopus/IEEE Xplore/arXiv/Semantic Scholar with recorded query strings and dates; (3) two-stage screening (title-abstract → full text) with recorded inclusion/exclusion reasons; (4) structured extraction table (n positives, sequences, modality, model, validation type, external validation Y/N, metrics, code availability, reporting-standard compliance); (5) PRISMA-style flow diagram; (6) gap matrix (topic × maturity) that *generates* Module 09.
* **Libraries** — `pymed`/`biopython (Bio.Entrez)`, `semanticscholar`, `pybliometrics`, `arxiv`, `bibtexparser`, `pandas`, `rispy`, Zotero + Better BibTeX, `litstudy` or `pyalex` for citation graphs, `matplotlib` for the map.
* **Models** — n/a (optionally an LLM-assisted screening *second reader* with the human as adjudicator; report agreement — this is itself a methods note).
* **Preprocessing** — deduplicate DOIs, normalize author strings, extract per-paper cohort sizes into numeric fields.
* **Metrics** — screening κ between reviewers, papers/category, % with external validation, % with released code, median n(positives) in the field (expected: **< 40**, which is the quantitative justification for the whole program).
* **Outputs** — `tigereye.bib` (60–80 entries), `docs/literature/extraction.csv`, PRISMA figure, gap matrix figure, a table "*state of automatic EoT detection*" that goes into every paper's Related Work.
* **Novelty** — the first systematic evidence synthesis for imaging-based automated NBIA/PKAN assessment; the extraction table quantifies that the field has no external validation.
* **Publication contribution** — a standalone scoping review (*Neuroradiology*, *European Journal of Radiology*, *Insights into Imaging*) and Section II of every subsequent paper.
* **Priority** — **P0** (two weeks; it de-risks everything and is required for any venue).

---

## 02 — Dataset Builder / Acquisition

* **Folder** — `src/tigereye/acquisition/{pmc_oa.py, radiopaedia.py, figure_extract.py, public_cohorts.py, dedup.py, provenance.py, cli.py}`, `configs/data/*.yaml`, `data/00_raw/<source>/<article_or_case_id>/`, `scripts/acquire_*.py`
* **Roadmap** — (1) provenance layer first (nothing is downloaded before a record can be written); (2) PMC Open Access harvester via NCBI **E-utilities + OA Web Service** (legitimate bulk access) with licence field parsed from the OA record; (3) figure + caption extraction, caption-based candidate scoring; (4) Radiopaedia via its **API / documented terms** — manual, attributed, permission-based curation, *no scraping* (see [11](11_ethics_licensing_governance.md)); (5) public-cohort manifest loaders (download performed by the credentialed user, repo stores only subject-ID manifests); (6) perceptual-hash dedup across sources; (7) manual radiologist confirmation of every retained positive.
* **Libraries** — `requests` + `tenacity` (retry/backoff, rate-limit honoured), `Bio.Entrez`, `lxml`, `beautifulsoup4`, `pillow`, `imagehash`, `pdffigures2`/`PyMuPDF` for PDF-embedded figures, `pydicom`, `nibabel`, `datalad`/`openneuro-py` for OpenNeuro, `dvc` for data versioning, `pandera` for manifest validation.
* **Models** — a small sequence classifier and a "*is this a brain MRI axial slice?*" filter (Module 03) to auto-triage thousands of harvested figures; optional CLIP/BiomedCLIP zero-shot caption-image consistency check.
* **Preprocessing** — panel splitting of multi-panel figures, EXIF/ICC strip, sha256 content addressing, RGB→grayscale check (true grayscale vs colour overlay), minimum-resolution gate (≥ 128 px short side after panel split).
* **Metrics** — yield per source (candidates → retained), precision of caption-based candidate scoring, duplicate rate, licence distribution, inter-source overlap, radiologist rejection rate.
* **Outputs** — `data/00_raw/**`, `metadata/provenance.jsonl` (one line per file), `metadata/cases.csv`, `metadata/licences.csv`, `metadata/duplicates.csv`, a **Data Card** (`docs/11`) and a reproducible `manifest.lock`.
* **Novelty** — the largest curated EoT/PKAN imaging collection assembled, with a fully auditable provenance-and-licence chain — a template for *any* ultra-rare-disease imaging dataset.
* **Publication contribution** — **Contribution 1** (dataset/benchmark paper: *Scientific Data*, *Nature Scientific Reports*, *IEEE Access*).
* **Priority** — **P0**.

---

## 03 — Data Cleaning / Curation / QC

* **Folder** — `src/tigereye/curation/{quality_control.py, sequence_classifier.py, panel_split.py, shortcut_audit.py}`, `metadata/qc.csv`
* **Roadmap** — (1) automatic QC gates (blur/Laplacian variance, JPEG quality estimate, duplicate, non-brain, non-axial, colour overlay, resolution); (2) train the sequence classifier (T1/T2/FLAIR/SWI/QSM/PD/CT) on R2 volumetric slices where the label is known, then apply to R1 figures and have a human confirm — a self-documenting weak-labelling loop; (3) **burned-in annotation detection**: arrow/letter/text segmentation (classical morphology + OCR + a small U-Net trained on hand-labelled arrows) producing `annotation_burn` flag + arrow mask; (4) inpainting to produce a debiased twin of every figure; (5) final radiologist adjudication.
* **Libraries** — `opencv-python`, `scikit-image`, `easyocr`/`paddleocr`/`pytesseract`, `imagehash`, `torch`+`segmentation_models_pytorch` for the arrow U-Net, `simpleitk`, `pandera`.
* **Models** — EfficientNet-B0 sequence classifier; U-Net (ResNet18 encoder) arrow/text segmenter; LaMa or OpenCV Telea/Navier-Stokes inpainting; optionally Stable-Diffusion inpainting (flagged, never in test sets).
* **Preprocessing** — 8-bit normalization, panel split, deskew, border crop, greyscale enforcement.
* **Metrics** — QC pass rate, sequence-classifier macro-F1 and confusion matrix, arrow-segmentation Dice vs hand labels, OCR recall for burned-in text, **ΔAUC(original − inpainted)** as the headline *shortcut leakage index*.
* **Outputs** — `data/01_interim/{clean,arrow_masks,inpainted}`, `metadata/qc.csv`, `results/tables/shortcut_audit.csv`, reliability figure.
* **Novelty** — first formal quantification of **annotation-arrow shortcut leakage** in publication-figure-derived medical image datasets. This generalizes far beyond PKAN (every rare-disease "we scraped case reports" paper is affected).
* **Publication contribution** — a high-impact methods/cautionary paper (MICCAI workshop **FAIMI/iMIMIC**, or *Medical Image Analysis* short) plus a mandatory subsection of Contribution 1.
* **Priority** — **P0** (this is the credibility of the entire project).

---

## 04 — MRI Preprocessing

* **Folder** — `src/tigereye/preprocessing/{dicom_nifti.py, pipeline2d.py, pipeline3d.py, intensity.py, harmonization.py, registration.py}`, `data/02_processed/`
* **Roadmap** — two explicit pipelines. **P2D (figures)**: panel crop → grayscale → optional arrow inpaint → percentile clip (1–99) → CLAHE (ablated) → isotropic resize 224/256/384 → per-image z-score. **P3D (volumetric)**: DICOM→NIfTI (`dcm2niix`) → RAS reorient → (T2) N4 bias correction → resample to 1 mm iso (and a native-resolution variant) → rigid intra-subject co-registration T1/T2/SWI → affine to MNI152 (for atlas ROI transfer only, never as model input by default) → skull strip (Module 05) → intensity harmonization (WhiteStripe / Nyúl / z-score inside brain mask) → axial slice extraction around the pallidal plane.
* **Libraries** — `dcm2niix`, `pydicom`, `nibabel`, `SimpleITK`, `antspyx`, `torchio`, `MONAI` transforms, `intensity-normalization` (WhiteStripe/Nyúl/RAVEL), `neuroHarmonize`/`neuroCombat` for site-effect removal on derived features, `opencv`, `numpy`.
* **Models** — none (deterministic); N4, `antsRegistration`, `SynthMorph`/`SynthSR` optionally for low-quality or 2D-only inputs — `SynthSR` is genuinely interesting here because figure-derived slices are effectively degraded acquisitions.
* **Preprocessing** — this *is* the preprocessing module; every step is a config-toggled, unit-tested, hash-logged transform so ablations are exact.
* **Metrics** — registration accuracy (Dice of GP label after atlas transfer vs manual, target > 0.75; expect degradation in iron-overloaded/atrophic GP — an interesting finding in itself), intensity-distribution KL divergence across sites before/after harmonization, N4 residual bias, pipeline runtime, and downstream ΔAUC per toggled step.
* **Outputs** — `data/02_processed/{figures,volumes}`, `metadata/preprocess_manifest.csv` (per-image step hashes), QC montages, an ablation table.
* **Novelty** — a documented, reproducible bridge between **publication-figure 2D data and clinical volumetric data** — the *figure↔scanner domain gap*, quantified rather than ignored. Plus the empirical result that standard MNI-atlas GP localization degrades exactly in the pathology of interest.
* **Publication contribution** — Methods core of Contribution 1 and 2; the harmonization/domain-gap analysis is its own MICCAI-workshop paper (**DART/DGM4MICCAI**).
* **Priority** — **P0** (P2D) / **P1** (P3D).

---

## 05 — Brain Extraction / Skull Stripping

* **Folder** — `src/tigereye/preprocessing/skullstrip.py`, `configs/data/skullstrip.yaml`
* **Roadmap** — adapter pattern over multiple engines so the choice is an ablation, not a hard-coded assumption: **SynthStrip** (FreeSurfer ≥7.3, robust across contrasts — default), **HD-BET** (deep, T1/T2/FLAIR), **ROBEX**, **FSL BET** (baseline), `MONAI`/`torchio` fallback. For R1 2D figures, full skull stripping is ill-posed — use instead a **head/brain-region 2D segmenter** + face/text redaction, and record that it is a *different* operation (`brain_extraction_method` metadata field).
* **Libraries** — `freesurfer` SynthStrip (docker/singularity or python wheel), `HD-BET`, `nipype`, `antspynet` (`brain_extraction`), `fsl`, `SimpleITK`.
* **Models** — SynthStrip (contrast-agnostic U-Net), HD-BET (nnU-Net-style), `antspynet` deep BET.
* **Preprocessing** — bias correction before stripping; strip on T1 when available and propagate the mask to co-registered T2/SWI (avoids per-contrast inconsistency).
* **Metrics** — Dice/Jaccard vs a hand-corrected subset (n ≈ 30), Hausdorff-95, failure rate by site/sequence/pathology, runtime per volume.
* **Outputs** — `*_brainmask.nii.gz`, defaced volumes, `metadata/skullstrip_qc.csv`, failure montage.
* **Novelty** — modest as a module; the *reportable* finding is stripping-engine robustness in iron-overload/atrophy and its downstream effect on GP localization.
* **Publication contribution** — an ablation table + a defensible privacy/defacing statement (needed for IRB and for *Scientific Data*).
* **Priority** — **P1**.

---

## 06 — ROI Localization (globus pallidus)

* **Folder** — `src/tigereye/roi/{atlas_gp.py, detector.py, crop.py, polar.py}`, `masks/`
* **Roadmap** — three complementary routes, benchmarked against each other: **(a) atlas/registration** — affine+SyN to MNI152, transfer GP labels from Harvard-Oxford subcortical, CIT168, ATAG (7T) or AHEAD atlases, inverse-warp to native. **(b) learned 3D localization** — nnU-Net v2 / SwinUNETR trained to segment GPe+GPi on public T1 cohorts, then transferred to T2/SWI. **(c) 2D keypoint/detector for figures** — heatmap regression (HRNet/UNet) of left/right GP centroids on R1 figures where atlas registration is impossible, trained from ~300 hand-clicked landmarks. Then **polar re-sampling**: crop a GP-centred patch and map it to log-polar coordinates so the core/annulus becomes a *horizontal band* — the key representation for Module 10.
* **Libraries** — `antspyx`/`SimpleITK` + `nilearn` (atlas fetch), `nnunetv2`, `MONAI` (SwinUNETR, `DiceCELoss`), `mmpose`/custom HRNet, `scikit-image` (`warp_polar`), `napari`/`3D Slicer`/`ITK-SNAP` for manual masks, `label-studio` for 2D clicks.
* **Models** — nnU-Net v2 (3D full-res), SwinUNETR, MedNeXt; HRNet-W32 heatmap regressor; template matching + Hough-circle classical baseline (surprisingly strong for annuli — include it, reviewers love a beaten strong baseline).
* **Preprocessing** — per Module 04; for (c) contrast normalization and midline detection (bilateral symmetry prior: mirror-consistency loss between hemispheres).
* **Metrics** — GP Dice/IoU, centroid localization error in mm (and px for R1), HD-95, detection rate @ tolerance (e.g. % within 5 mm), success rate stratified by iron load / atrophy / sequence, and **downstream ΔAUC (whole-slice vs GP-crop)**.
* **Outputs** — `masks/gp/*.nii.gz` and `*_gp.png`, `metadata/roi.csv` (centroids, radii, polar params), GP-crop dataset, polar-transform dataset, overlay QC figures.
* **Novelty** — **Contribution 2**: the first automatic pallidal localizer validated *specifically under iron-overload pathology*, where standard intensity-driven atlas registration is expected to fail; plus the bilateral-symmetry-constrained and polar-canonicalized ROI representation.
* **Publication contribution** — standalone MICCAI-workshop/ISBI paper; foundational for every classifier.
* **Priority** — **P1** (highest-value single technical module).

---

## 07 — Baseline CNNs

* **Folder** — `src/tigereye/models/{registry.py, cnn.py}`, `src/tigereye/train/loop.py`, `configs/model/*.yaml`
* **Roadmap** — establish an honest floor before anything fancy: (1) logistic regression on hand-crafted radial-profile features (the "clinical rule" baseline); (2) radiomics + gradient boosting (PyRadiomics on the GP ROI + LightGBM); (3) ResNet18/50, DenseNet121, EfficientNet-B0/B3, ConvNeXt-Tiny — ImageNet-init, then RadImageNet-init, then SSL-init (Module 11); (4) fixed protocol: 5×5 nested CV, grouped by `patient_uid`+`article_id`, stratified by (label × sequence × regime), identical augmentation budget, identical epochs/schedule, 3 seeds, mean ± 95% CI.
* **Libraries** — `torch`, `timm`, `torchvision`, `MONAI`, `pyradiomics`, `lightgbm`, `scikit-learn`, `albumentations`/`torchio`, `hydra-core`+`omegaconf`, `mlflow` or `wandb`, `torchmetrics`.
* **Models** — as above; RadImageNet and MedMNIST-pretrained weights as medical-domain inits.
* **Preprocessing** — P2D; augmentation: flips (left-right is *legitimate* here given bilateral symmetry — but ablate, since asymmetry can be informative), small affine, elastic, intensity/gamma/bias-field, JPEG-compression and blur augmentation (**explicitly to close the figure→scanner gap**), CutMix/MixUp ablated.
* **Metrics** — Sensitivity, Specificity, PPV/NPV at a *pre-specified* operating point (rare-disease screening: sensitivity ≥ 0.95), F1, balanced accuracy, MCC, ROC-AUC, **PR-AUC (primary — prevalence is tiny)**, Brier, ECE, per-sequence and per-site breakdown, inference latency.
* **Outputs** — `results/tables/baselines.csv`, ROC/PR curves with CIs, checkpoints, per-image prediction Parquet (needed for McNemar/DeLong later), model cards.
* **Novelty** — low per se; high as *rigour*: a properly grouped, calibrated, PR-AUC-first baseline suite is currently absent from the EoT literature.
* **Publication contribution** — the benchmark table that anchors Contribution 8 (open benchmark).
* **Priority** — **P1**.

---

## 08 — EfficientNet / DenseNet / ConvNeXt scaling study

* **Folder** — `src/tigereye/models/timm_wrap.py`, `configs/experiment/scaling_*.yaml`
* **Roadmap** — a controlled capacity/resolution/pretraining factorial: {EfficientNetV2-S/M, DenseNet121/201, ConvNeXt-T/S/B, ConvNeXt-V2} × {224, 384} × {ImageNet, RadImageNet, in-domain SSL} × {whole slice, GP crop, polar crop}. Fixed data, fixed schedule, 3 seeds. Report the **data-efficiency curve** (AUC vs number of positives: 25/50/100/200/all) — the single most useful figure for the rare-disease community.
* **Libraries** — `timm`, `torch.compile`, `accelerate`, `optuna` (small budget, only for LR/WD), `torchmetrics`, `mlflow`.
* **Models** — as listed; EMA weights; layer-wise LR decay; label smoothing; class-balanced focal loss.
* **Preprocessing** — identical to Module 07 for comparability; resolution is the only deliberately varied axis.
* **Metrics** — PR-AUC/ROC-AUC ± CI, sensitivity@95 %-specificity and specificity@95 %-sensitivity, params/FLOPs/latency, ECE, and **AUC-per-positive-example slope**.
* **Outputs** — scaling figure, Pareto plot (AUC vs FLOPs), `results/tables/scaling.csv`.
* **Novelty** — quantifies where architectural capacity stops helping in the *extreme* low-data regime (n_pos ≈ 300) for a fine-grained geometric sign; ROI-crop vs whole-slice interaction is a genuinely open question.
* **Publication contribution** — core empirical section of the benchmark paper (IEEE Access likes exactly this).
* **Priority** — **P1**.

---

## 09 — Vision Transformers

* **Folder** — `src/tigereye/models/vit.py`, `src/tigereye/explain/attention.py`
* **Roadmap** — ViT-S/B-16, DeiT-III, MedViT, and a **small-data-adapted** ViT track: strong augmentation, LoRA/adapter fine-tuning of a frozen backbone, attention-pooled linear probes, register tokens, and patch size ablation (8 vs 16 — the sign is small, so patch size matters more than depth). Test the hypothesis *"ViTs underperform CNNs here unless SSL-pretrained in-domain or fed polar-canonicalized crops."*
* **Libraries** — `timm`, `transformers`, `peft` (LoRA), `torch`, `MONAI`, `xformers`/FlashAttention.
* **Models** — ViT-S/16, ViT-B/16, DeiT-III-S, MedViT-S/B, EVA-02-S, plus hybrid CoAtNet/MaxViT.
* **Preprocessing** — GP-crop at 224 with patch 8/16; polar variant; mirror-pair batching to encode bilateral symmetry.
* **Metrics** — as Module 07 plus attention-map faithfulness (Module 17) and sample-efficiency slope; report **negative results honestly**.
* **Outputs** — `results/tables/vit.csv`, attention-rollout figures, LoRA adapters (small artifacts, easy to release).
* **Novelty** — a rigorous CNN-vs-ViT comparison at n_pos ≈ 300 on a *fine-grained annular* sign, with patch-size and canonicalization as the explanatory variables rather than "transformers are better".
* **Publication contribution** — benchmark paper section + a crisp finding that reviewers can cite.
* **Priority** — **P1**.

---

## 10 — Swin / hierarchical + **RAP-Net (the flagship architecture)**

* **Folder** — `src/tigereye/models/{swin.py, rapnet.py}`, `src/tigereye/roi/polar.py`
* **Roadmap** — Swin-T/S, Swin-V2, SwinUNETR encoder as classifier baselines; then the program's own architecture:

  **RAP-Net — Radial-Annulus Prior Network.** Take the GP-centred crop, apply a differentiable **log-polar transform** about a predicted centre, and encode with a *ring-aware* branch: (i) radial intensity-profile encoder (1D CNN / small transformer over radius, angle-pooled) which directly measures "hyperintense core, hypointense rim"; (ii) angular-consistency module enforcing that the annulus is closed (rotation-equivariant, circular padding along θ); (iii) a bilateral-symmetry siamese branch comparing left and right GP; (iv) fusion with a conventional CNN/Swin appearance branch. Trained with a physics-motivated auxiliary loss predicting the **radial contrast profile** (i.e. the Tiger Index, Module 13/18) as a regression target.

  Why it should win: it encodes exactly the invariances a radiologist uses (rotation about the GP centre, bilateral symmetry, radial ordering of intensities) and therefore needs far fewer positives.
* **Libraries** — `torch`, `kornia` (differentiable polar/warp, `kornia.geometry`), `e2cnn`/`escnn` (steerable/rotation-equivariant convs), `timm`, `MONAI`, `einops`.
* **Models** — RAP-Net variants (profile-only, polar-only, +symmetry, full), Swin-T, rotation-equivariant CNN baseline, classical annulus template matching / Hough baseline.
* **Preprocessing** — GP centroid from Module 06 (and an ablation using *ground-truth* centroids to decouple localization error from classification error — essential for honest attribution of gains).
* **Metrics** — PR-AUC/ROC-AUC ± CI, **data-efficiency at n_pos ∈ {25,50,100,200}**, robustness to centroid jitter (±1–5 mm), rotation/flip invariance error, cross-site ΔAUC, calibration, and XAI faithfulness. McNemar and DeLong against the best generic backbone.
* **Outputs** — the flagship results table + data-efficiency figure, ablation table, released weights, `results/figures/rapnet_polar.pdf`.
* **Novelty** — **high**: an anatomy- and physics-informed, rotation-equivariant, symmetry-aware architecture designed for a *named radiological sign* rather than a generic label. Directly transferable to other annular/ring signs (hot-cross-bun, target sign, ring-enhancing lesions).
* **Publication contribution** — the main methods paper: **MICCAI main conference / IEEE TMI / Medical Image Analysis**; fallback IEEE Access.
* **Priority** — **P1** (this is the paper's beating heart).

---

## 11 — Medical Foundation Models

* **Folder** — `src/tigereye/models/foundation.py`, `configs/model/foundation/*.yaml`
* **Roadmap** — evaluate, do not worship: **BiomedCLIP** (zero-shot with prompt ensembles like *"axial T2 MRI showing eye-of-the-tiger sign in the globus pallidus"*, then linear probe, then LoRA), **RAD-DINO** and **DINOv2/DINOv3** frozen features + kNN/linear probe, **MedSAM / SAM2 / SAM-Med3D** for promptable GP segmentation, **MONAI model-zoo / BrainSegFounder / SwinUNETR-SSL** for 3D. Explicitly ask: *do medical foundation models represent an ultra-rare structural sign they have effectively never seen?* Expect and report failure. Also test **caption-supervised** training on PMC figure-caption pairs (Module 12 overlap).
* **Libraries** — `open_clip`/`transformers` (BiomedCLIP, RAD-DINO), `segment-anything`/`sam2`, `MedSAM`, `MONAI` bundles, `peft`, `faiss` for kNN probes.
* **Models** — BiomedCLIP-ViT-B/16, RAD-DINO, DINOv2-L, MedSAM/SAM2-Hiera, SAM-Med3D, SwinUNETR-SSL, MedViT.
* **Preprocessing** — each model's native preprocessing respected exactly (a shockingly common source of bogus "foundation models fail" claims); GP-crop and whole-slice variants; text prompt ensembles versioned in config.
* **Metrics** — zero-shot ROC-AUC/PR-AUC, linear-probe and LoRA AUC vs supervised baselines, few-shot curves (1/5/10/25-shot), GP Dice for MedSAM with box/point prompts, image-text retrieval recall@k, compute cost.
* **Outputs** — `results/tables/foundation_zeroshot.csv`, few-shot curves, prompt-sensitivity heatmap, probe weights.
* **Novelty** — a **rare-sign stress test of medical foundation models**: a clean, well-motivated negative-result-or-surprise paper, with prompt-sensitivity analysis.
* **Publication contribution** — MICCAI **MedAGI** workshop paper ("Do medical foundation models see the Eye of the Tiger?"); strong standalone contribution because the community wants rare-disease evidence.
* **Priority** — **P2** (P1 if a fast win is needed — zero-shot costs almost nothing).

---

## 12 — Self-Supervised Learning

* **Folder** — `src/tigereye/models/ssl_heads.py`, `src/tigereye/train/ssl_pretrain.py`, `configs/ssl/*.yaml`
* **Roadmap** — the correct answer to "300 positives". Pretrain on **all unlabelled brain MRI we can legally touch** (IXI, OASIS, OpenNeuro, ADNI/PPMI under DUA, plus tens of thousands of unlabelled PMC brain-MRI figures — a large, free, in-domain, *figure-regime* corpus nobody has exploited): 2D SimCLR/BYOL/DINO/**MAE**/SparK on figure slices; 3D Models-Genesis / vox2vec / SwinUNETR-SSL on volumes. Add **anatomy-aware pretext tasks**: GP-patch inpainting, radial-profile prediction, left-right hemisphere correspondence, slice-position regression, sequence-contrast prediction. Then fine-tune with 5/10/25/50/100 % of labels.
* **Libraries** — `lightly`, `solo-learn`, `mmselfsup`, `MONAI` SSL, `torch`, `timm` (MAE), `SparK`, `pytorch-lightning`.
* **Models** — DINO-ViT-S/16, MAE-ViT-B, SimCLR/BYOL-ResNet50, SparK-ConvNeXt, Models Genesis, vox2vec, SwinUNETR-SSL.
* **Preprocessing** — heavy-but-anatomy-preserving augmentation; *do not* use left-right flip as a positive pair if bilateral asymmetry is a learned cue (ablate); JPEG/blur/downsample augmentation to bridge regimes.
* **Metrics** — linear-probe and fine-tune AUC vs ImageNet/RadImageNet init, **label-efficiency curves**, k-NN accuracy, representation quality (CKA, alignment/uniformity), pretraining compute vs gain.
* **Outputs** — released pretrained checkpoints (a genuinely valuable community artifact), label-efficiency figure, `results/tables/ssl.csv`.
* **Novelty** — **Contribution 3**: SSL for an ultra-rare sign, including the novel idea of pretraining on the *publication-figure corpus itself* (matched to the deployment regime for retrospective literature-scale screening) and anatomy-aware pallidal pretext tasks.
* **Publication contribution** — strong MICCAI/ISBI or *Medical Image Analysis* paper; released weights drive citations.
* **Priority** — **P2** (but start harvesting the unlabelled corpus in P0 — it is free while you are already crawling PMC).

---

## 13 — Few-Shot / Low-Data Learning

* **Folder** — `src/tigereye/models/fewshot.py`, `configs/experiment/fewshot_*.yaml`
* **Roadmap** — ProtoNet / Matching / Relation nets over SSL or foundation features; Tip-Adapter and CLIP-Adapter over BiomedCLIP; **cross-domain few-shot** (train episodes on other basal-ganglia signs, test on EoT); metric learning with hard-negative mining from mimics; MAML/Reptile (report the usual result that simple prototypes on good features win); prototype rectification with the **Tiger Index** as a prior; class-balanced/logit-adjusted losses; deep-ensemble + test-time augmentation.
* **Libraries** — `learn2learn`, `easyfsl`, `pytorch-metric-learning`, `faiss`, `torch`, `scikit-learn`.
* **Models** — ProtoNet, Tip-Adapter-F, SimpleShot/centroid classifiers, LoRA-tuned ViT, ensemble of RAP-Net seeds.
* **Preprocessing** — episode sampling *grouped by patient/article* (leakage is trivially easy in episodic training — a standard flaw worth calling out); mimic-aware negative sampling.
* **Metrics** — n-shot AUC/PR-AUC with CIs across 1000 episodes, ECE per shot, sensitivity at fixed specificity, comparison against full-data supervised ceiling.
* **Outputs** — few-shot curves, `results/tables/fewshot.csv`, an "*how many positives do you actually need?*" figure — the practical takeaway for other rare diseases.
* **Novelty** — establishes the empirical *minimum viable dataset size* for a named radiological sign, with mimic-aware episodes.
* **Publication contribution** — MICCAI workshop / IEEE JBHI; also the most quotable practical result of the whole program.
* **Priority** — **P2**.

---

## 14 — Segmentation

* **Folder** — `src/tigereye/models/seg.py`, `src/tigereye/train/seg_loop.py`, `masks/`
* **Roadmap** — segment three structures, not one: GP whole, **hypointense rim**, **hyperintense core**. 2D U-Net → nnU-Net v2 → SwinUNETR/UNETR → MedNeXt → SAM/MedSAM prompted and fine-tuned. Semi-supervised (Mean-Teacher / UA-MT / cross-pseudo-supervision) because masks are expensive: target 300+ masks, use 3000+ unlabelled. Multi-rater masks (2–3 readers on a 60-case subset) → train with **rater-aware / probabilistic segmentation (Prob-U-Net, SoftSeg)** and report inter-rater ceiling.
* **Libraries** — `nnunetv2`, `MONAI`, `segmentation_models_pytorch`, `torchio`, `simpleitk`, `medpy` (HD/ASSD), `surface-distance`, `ITK-SNAP`/`3D Slicer`/`MITK` for annotation.
* **Models** — nnU-Net v2, SwinUNETR, MedNeXt, Prob-U-Net, MedSAM(-fine-tuned), SAM2 video-mode across slices (cute and defensible for 3D propagation).
* **Preprocessing** — P3D + GP-crop patches (e.g. 64³ / 96²), class-balanced patch sampling, mask harmonization across raters (STAPLE).
* **Metrics** — Dice, IoU, **HD-95**, ASSD, NSD (normalized surface Dice, tolerance = inter-rater ), volume bias + Bland-Altman, rim/core thickness error in mm, per-rater and vs-STAPLE agreement, and inter-rater ceiling reported alongside model scores (per MICCAI *Metrics Reloaded* guidance).
* **Outputs** — `masks/` release, segmentation models, `results/tables/segmentation.csv`, Bland-Altman and boxplot figures.
* **Novelty** — first rim/core decomposition of the pallidal EoT sign; enables the quantitative Tiger Index and thus a *measurable* biomarker rather than a binary call.
* **Publication contribution** — Contribution 2/4; standalone MICCAI-workshop paper; the masks are a citable dataset artifact.
* **Priority** — **P2**.

---

## 15 — Detection / Localization

* **Folder** — `src/tigereye/models/det.py`, `annotations/boxes/`
* **Roadmap** — bilateral EoT detection as 2-class (left/right GP) detection: Faster R-CNN and RetinaNet (`torchvision`/`MONAI`) → DETR/Deformable-DETR → nnDetection (3D) → YOLO family **(licence caution: Ultralytics is AGPL-3.0 — use only if the release plan allows it, otherwise stick to torchvision/MONAI/mmdet)**. 500+ boxes. Add a **paired-detection constraint** (a true positive should be bilateral and roughly symmetric) as post-processing and as a loss.
* **Libraries** — `torchvision.models.detection`, `MONAI` RetinaNet, `mmdetection`, `nnDetection`, `pycocotools`, `label-studio`/`CVAT` for boxes, `sahi` for tiled inference.
* **Models** — Faster R-CNN R50-FPN, RetinaNet, Deformable-DETR, nnDetection, DINO-DETR.
* **Preprocessing** — full-slice input at 512–768 (detection needs resolution), box jitter augmentation, mirror-pair augmentation.
* **Metrics** — mAP@[.5:.95], AP50, FROC (**the right metric for lesion detection**: sensitivity vs false positives per image), free-response sensitivity at 0.5/1/2 FP-per-image, localization error in mm, bilateral-pair agreement rate.
* **Outputs** — COCO-format annotation release, detector weights, FROC curves.
* **Novelty** — moderate; the paired/bilateral-symmetry-constrained detection formulation is the novel bit, plus the first FROC characterization for this sign.
* **Publication contribution** — benchmark task #2 in the open benchmark; ablation section.
* **Priority** — **P2**.

---

## 16 — Explainability

* **Folder** — `src/tigereye/explain/{cam.py, attribution.py, attention.py, counterfactual.py, eval_xai.py}`
* **Roadmap** — do not ship pretty heatmaps; **evaluate** them. Generate GradCAM, GradCAM++, XGradCAM, LayerCAM, HiResCAM, Score-CAM, Integrated Gradients, DeepLIFT, SHAP (Deep/Grad/Kernel), LIME, Occlusion, Attention Rollout, and Chefer-et-al. transformer attribution. Then measure faithfulness with deletion/insertion (AOPC), pointing game and IoU **against radiologist GP/rim/core masks**, sanity checks (model-randomization, label-randomization), stability under noise, and complexity — i.e. `quantus`. Finally **counterfactual explanation**: generate a minimally-edited image where the sign is removed/added (diffusion inpainting or a structural-causal-model / DeepSCM approach) and verify the classifier flips — the only explanation form clinicians consistently find convincing.
* **Libraries** — `pytorch-grad-cam`, `captum`, `shap`, `lime`, `quantus`, `zennit`, `diffusers` (inpainting counterfactuals), `torch`.
* **Models** — the trained classifiers; a conditional diffusion inpainter for counterfactuals.
* **Preprocessing** — attributions computed in the model's input space and mapped back to native space; masks resampled to attribution resolution.
* **Metrics** — AOPC deletion/insertion, pointing-game accuracy, attribution-vs-mask IoU/Dice, Sensitivity-n, infidelity, max-sensitivity, sanity-check pass/fail, counterfactual flip rate + edit magnitude (LPIPS/L1), and **clinician-rated plausibility (5-point Likert, n ≥ 3 readers)**.
* **Outputs** — `results/tables/xai_faithfulness.csv`, qualitative panels, counterfactual pairs, a leaderboard of XAI methods *for this task*.
* **Novelty** — **Contribution 4**: XAI faithfulness benchmarked against *expert anatomical masks* for a specific radiological sign, plus counterfactual sign-removal. Most medical-XAI papers show GradCAM and stop; quantified faithfulness + clinician plausibility is publishable on its own.
* **Publication contribution** — MICCAI **iMIMIC**, *Scientific Reports*, or IEEE JBHI.
* **Priority** — **P1** (required for clinical credibility and for the shortcut audit).

---

## 17 — Uncertainty Estimation

* **Folder** — `src/tigereye/uncertainty/{mc_dropout.py, ensembles.py, conformal.py, ood.py, calibrate.py}`
* **Roadmap** — MC dropout, deep ensembles (5 seeds), SWAG, last-layer Laplace (`laplace-torch`), evidential/Dirichlet heads, test-time augmentation. Post-hoc calibration: temperature/vector scaling, Platt, isotonic, **with a proper calibration split**. Then **split-conformal prediction / risk-controlling prediction sets**: give a distribution-free guarantee such as "sensitivity ≥ 95 % with 90 % confidence", output `{PKAN}`, `{not-PKAN}`, or `{abstain/refer}`. Add **selective prediction** (risk-coverage curves) and **OOD detection** (Mahalanobis, energy, kNN-distance) for wrong-sequence / wrong-body-part / non-brain inputs — the realistic failure mode in deployment.
* **Libraries** — `laplace-torch`, `netcal`, `torch-uncertainty`, `MAPIE`/`TorchCP`/`crepes`, `pytorch-ood`, `scikit-learn`.
* **Models** — ensembles of RAP-Net/ConvNeXt/Swin; a Dirichlet-head variant; Mahalanobis on penultimate features.
* **Preprocessing** — a dedicated held-out calibration set that is **never** used for model selection; site-stratified so conformal validity can be tested under shift.
* **Metrics** — ECE/ACE/MCE, Brier, NLL, reliability diagrams, **empirical conformal coverage vs nominal (in-site and cross-site)**, average prediction-set size, risk-coverage AUC, accuracy at 10/20/30 % abstention, AUROC/FPR95 for OOD, and *calibration-under-shift* Δ.
* **Outputs** — reliability diagrams, risk-coverage curves, coverage-vs-site table, `results/tables/uncertainty.csv`, a triage policy recommendation.
* **Novelty** — **Contribution 5**: conformal risk control for ultra-rare-disease screening, including the empirical demonstration that marginal coverage **breaks under hospital shift** (a real, publishable, clinically important result) and a proposed mitigation (Mondrian/site-conditional conformal, weighted exchangeability).
* **Publication contribution** — MICCAI **UNSURE** workshop, or *Medical Image Analysis*; also the section that makes clinicians trust the system.
* **Priority** — **P1**.

---

## 18 — Statistical Validation

* **Folder** — `src/tigereye/eval/{bootstrap.py, stats_tests.py, metrics.py}`, `docs/08_statistics_plan.md`
* **Roadmap** — pre-register (OSF) primary/secondary endpoints and the analysis plan *before* touching the external test set. Use nested 5×5 CV for development; a single locked evaluation on the external set. Paired tests: **McNemar** (exact, on the pre-specified operating point), **DeLong** for correlated AUCs (plus BCa bootstrap as the robust alternative), Wilcoxon signed-rank across CV folds/seeds, Holm-Bonferroni or Benjamini-Hochberg for multiplicity, BCa bootstrap CIs (10,000 resamples, **resampled at the patient level, not image level**). Report effect sizes, not just p. Power/sample-size analysis for AUC differences at n_pos ≈ 300. Full ablation grid with statistical tests. Reporting per **CLAIM 2024**, **TRIPOD+AI**, **FUTURE-AI**, and MICCAI **Metrics Reloaded**.
* **Libraries** — `scipy.stats`, `statsmodels` (`mcnemar`, multipletests), `scikit-learn`, `pingouin`, `numpy` (`Generator` with fixed seeds), `arch` for bootstrap variants, `pandas`, `R`/`pROC` optionally for DeLong cross-checks.
* **Models** — n/a.
* **Preprocessing** — per-image prediction Parquet with `patient_uid`, `site`, `sequence`, `regime` so every test can be re-run and stratified.
* **Metrics** — p-values with test statistics and CIs, effect sizes (ΔAUC, OR, Cohen's g), ICC and Cohen's/Fleiss' κ for reader agreement, Bland-Altman for continuous outputs, calibration slope/intercept.
* **Outputs** — `results/tables/statistics.csv`, forest plots, pre-registration document, completed CLAIM/TRIPOD+AI checklists in `docs/reporting/`.
* **Novelty** — rigour as a contribution: patient-level bootstrap, pre-registration and reporting-standard compliance are still rare in this literature.
* **Publication contribution** — this is what separates an IEEE Access accept from a reject; also enables the review/checklist paper.
* **Priority** — **P0** (design now, run continuously).

---

## 19 — Cross-Hospital / External Evaluation

* **Folder** — `src/tigereye/eval/site_shift.py`, `configs/experiment/domain_*.yaml`, `data/external/`
* **Roadmap** — (1) leave-one-site-out and leave-one-source-out protocols within the assembled data (Radiopaedia vs PMC vs AJNR vs each hospital); (2) recruit 2–4 clinical collaborators (target 1000+ external images incl. ≥ 30 PANK2-confirmed patients — realistically via an NBIA registry / rare-disease network: NBIAcure, NBIA Alliance, TIRCON); (3) domain-generalization methods: ComBat/neuroHarmonize on features, MixStyle, DANN, GroupDRO, IRM, SWAD, test-time adaptation (TENT, SAR); (4) **federated evaluation** where data cannot leave the hospital (`Flower`/`NVFlare`/`OpenFL`) — model travels, data does not, which is often the only feasible route for rare disease; (5) scanner-metadata-conditioned analysis (vendor, field strength, TE/TR, slice thickness).
* **Libraries** — `neuroHarmonize`/`neuroCombat`, `torch`, `flower`/`nvflare`/`openfl`, `pydicom` (header extraction), `statsmodels`, `sklearn`.
* **Models** — best model from Module 10 + DG variants; a site classifier as a *shift detector* (if a model can tell the site from the image, expect trouble — report its AUC as a shift magnitude).
* **Preprocessing** — identical pipeline executed *inside* each site; harmonization fitted on source sites only (fitting on target = leakage, a common error).
* **Metrics** — per-site sensitivity/specificity/PR-AUC, **ΔAUC (internal − external)** as the headline generalization gap, calibration drift (slope/intercept per site), conformal coverage per site, site-classifier AUC, performance vs field strength/vendor, federated-vs-centralized gap.
* **Outputs** — per-site results table, forest plot, shift-magnitude figure, federated evaluation report, data-sharing agreements.
* **Novelty** — **Contribution 7**: the first multi-centre external validation of automated EoT detection, and a federated protocol usable by rare-disease registries with n ≤ 10 per site.
* **Publication contribution** — the single strongest differentiator for a high-tier venue; likely the flagship clinical paper (*Radiology: AI*, *European Radiology*, *npj Digital Medicine*).
* **Priority** — **P1** (start collaborator recruitment on **day 1** — it has the longest lead time of anything in this program).

---

## 20 — Clinical Dashboard, Report Generation & Deployment

* **Folder** — `src/tigereye/dashboard/app.py`, `src/tigereye/reporting/report_gen.py`, `src/tigereye/serve/{api.py, onnx_export.py}`, `deploy/{Dockerfile, compose.yaml}`
* **Roadmap** — (1) FastAPI inference service: DICOM/NIfTI/PNG in → JSON out (sign probability per side, GP masks, Tiger Index, uncertainty, prediction set, XAI overlay); (2) Streamlit/Gradio dashboard for readers: slice scroller, overlay toggles, abstention banner, side-by-side counterfactual, feedback capture for continual learning; (3) **structured report generation** — template-based first (deterministic, auditable, RadLex/SNOMED-coded), then an LLM-polished narrative *constrained to the structured findings* with hallucination checks; (4) packaging: ONNX/TorchScript export, Docker, optional **MONAI Deploy MAP** / DICOM-SR + DICOM-SEG output for PACS integration, OHIF viewer plugin; (5) monitoring: input-drift detection, prediction-distribution monitoring, audit log, model card + IFU; (6) regulatory posture documented (research-use-only; SaMD Class IIa-ish pathway, IEC 62304 / ISO 14971 gap analysis) — *not* a claim of clearance.
* **Libraries** — `fastapi`+`uvicorn`, `pydantic`, `streamlit`/`gradio`, `MONAI Deploy App SDK`, `highdicom` (DICOM-SEG/SR), `pynetdicom`, `onnx`/`onnxruntime`, `torchserve` optional, `docker`, `prometheus-client`, `evidently` for drift, `jinja2`+`weasyprint` for PDF reports.
* **Models** — the deployed ensemble + segmentation + XAI, exported and version-pinned.
* **Preprocessing** — the *exact* training pipeline, shipped as code inside the container and hash-verified at startup (train/serve skew is the classic killer).
* **Metrics** — latency p50/p95, throughput, memory, ONNX-vs-PyTorch numerical agreement, report factual-consistency rate, clinician usability (SUS score), reader study: **AI-assisted vs unassisted sensitivity/specificity and reading time**, drift alarms.
* **Outputs** — Docker image, OpenAPI spec, dashboard, sample DICOM-SR/SEG, PDF report samples, model card, IFU, reader-study protocol + results.
* **Novelty** — **Contribution 6**: an auditable, uncertainty-aware, sign-specific structured-report generator, and a **reader study measuring whether the AI actually helps non-expert readers detect an ultra-rare sign** (arguably the most clinically meaningful result the program can produce).
* **Publication contribution** — clinical/translational paper (*Radiology: AI*, *npj Digital Medicine*, *JDI*) + the software artifact (JOSS / *SoftwareX*).
* **Priority** — **P2** (dashboard/API), **P1** for the reader-study *protocol* (needs ethics approval early).

---

## Cross-cutting engineering standards

| Concern | Decision |
|---|---|
| Config | Hydra + OmegaConf; every result traceable to a config hash |
| Tracking | MLflow (local) or W&B; log config, git SHA, data manifest hash, seeds |
| Data versioning | DVC (or `datalad`) on `data/` and `metadata/`; content-addressed by sha256 |
| Reproducibility | pinned `requirements/*.txt` + `pyproject.toml`, `--deterministic` flag, seeds recorded per run, Docker image for the exact environment |
| Testing | `pytest` on schema validation, split-leakage assertions, metric implementations, transform shape/dtype invariants; CI on GitHub Actions |
| Code quality | `ruff`, `black`, `mypy` (strict on `src/tigereye/schema` and `eval`), pre-commit |
| Docs | mkdocs-material site built from `docs/` |
| Release | Zenodo DOI for dataset + code; model weights on HuggingFace; benchmark on a hidden-test-set leaderboard |

## Priority summary

| P0 (weeks 1–8) | P1 (months 2–9) | P2 (months 6–18) | P3 |
|---|---|---|---|
| 01 Lit review · 02 Acquisition · 03 QC + shortcut audit · 04 P2D preprocessing · 18 Stats plan + pre-registration · collaborator recruitment (19) | 04 P3D · 05 Skull strip · 06 ROI · 07 Baselines · 08 Scaling · 09 ViT · **10 RAP-Net** · 16 XAI · 17 Uncertainty · 19 External validation · reader-study ethics | 11 Foundation models · 12 SSL · 13 Few-shot · 14 Segmentation · 15 Detection · 20 Dashboard/API/reports | Sim2real QSM synthesis · federated multi-registry · MICCAI challenge · longitudinal staging |
