# 01 — Literature Review: Structure, Protocol, Reading List

## Purpose

Two deliverables: (a) a **scoping review** publishable in its own right, (b) a **gap matrix** that mechanically generates the research questions in [09](09_research_gaps_and_ideas.md). Reading 60–80 papers randomly produces nothing; reading them into a structured extraction table produces a paper.

## Folder layout

```
docs/literature/
  queries.yaml            exact query strings + database + date run + hit count
  raw/                    exported RIS/BibTeX per database
  screening.csv           one row per record: id, title, doi, stage1, stage2, reason
  extraction.csv          one row per included paper: 30 structured fields
  tigereye.bib            final curated bibliography
  prisma.json             counts for the flow diagram
  notes/<citekey>.md      one note per paper (what/why/limitation/what-we-reuse)
```

## The 10 categories

| # | Category | What we need from it | Target n |
|---|---|---|---|
| C1 | PKAN / NBIA clinical & genetics | Phenotypes, PANK2, classic vs atypical, prevalence, natural history | 8–10 |
| C2 | Eye-of-the-Tiger radiology: appearance, sequence dependence, mimics | The operational definition used in [04](04_annotation_protocol.md); which mimics exist; SWI/QSM behaviour | 10–12 |
| C3 | Brain iron quantification (QSM / R2* / SWI) | Physics of the sign; basis for the sim2real idea and the Tiger Index | 6–8 |
| C4 | Deep learning on brain MRI (classification, basal ganglia, movement disorders) | Nearest prior art; PD/MSA/PSP/Wilson classifiers and their protocols | 8–10 |
| C5 | Medical image segmentation (subcortical, small structures) | nnU-Net/SwinUNETR/MedNeXt evidence; GP segmentation baselines | 6–8 |
| C6 | Vision Transformers for medical imaging / low data | Whether ViTs are viable at n≈300; patch-size and canonicalization effects | 6–8 |
| C7 | Self-supervised & foundation models in medical imaging | BiomedCLIP, RAD-DINO, MedSAM, Models Genesis, vox2vec; label-efficiency evidence | 8–10 |
| C8 | Few-shot / rare-disease / long-tail medical AI | Minimum-viable-n evidence; episodic-leakage pitfalls | 6–8 |
| C9 | Explainable AI in radiology + XAI evaluation | Faithfulness metrics, pointing game, counterfactuals, clinician studies | 6–8 |
| C10 | Uncertainty, calibration, conformal prediction, domain shift, reporting standards | Conformal validity under shift; CLAIM/TRIPOD+AI/FUTURE-AI/Metrics Reloaded | 8–10 |

Plus **C0 — methodology sources we must comply with**: CLAIM 2024, TRIPOD+AI, PROBAST-AI, FUTURE-AI, Metrics Reloaded, STARD-AI, CONSORT-AI/DECIDE-AI (for the reader study), PRISMA-ScR (for this review itself).

## Search protocol

```yaml
# docs/literature/queries.yaml  (excerpt — record every query verbatim with its run date)
- id: Q1
  db: PubMed
  string: >
    ("eye of the tiger sign"[tiab] OR "eye-of-the-tiger"[tiab]
     OR "pantothenate kinase"[tiab] OR PKAN[tiab] OR "Hallervorden-Spatz"[tiab]
     OR "neurodegeneration with brain iron accumulation"[tiab] OR NBIA[tiab])
    AND (MRI[tiab] OR "magnetic resonance"[tiab] OR imaging[tiab])
- id: Q2
  db: PMC
  string: >
    ("eye of the tiger" AND (MRI OR "T2-weighted")) AND "open access"[filter]
- id: Q3
  db: IEEE Xplore + Scopus + arXiv
  string: >
    (("rare disease" OR "few-shot" OR "long-tail") AND ("brain MRI") AND
     (classification OR detection OR segmentation))
- id: Q4
  db: PubMed + Scopus
  string: >
    ("globus pallidus" AND (segmentation OR localization) AND (MRI) AND (deep learning OR CNN OR transformer))
- id: Q5
  db: arXiv + MICCAI proceedings
  string: >
    ("conformal prediction" OR "selective prediction" OR calibration) AND (medical imaging)
```

**Inclusion** — human brain MRI; PKAN/NBIA/EoT clinical-imaging papers of any design (case reports included, since they *are* our data source); methodological papers relevant to C4–C10 published 2019+ (earlier only for seminal work); English.
**Exclusion** — animal-only; non-imaging genetics-only (unless phenotype-defining); duplicate cohorts (keep the most complete report — and record the duplication, because duplicated figures across journals are a leakage source for our dataset); preprints superseded by a journal version.

**Two-stage screening.** Two reviewers, κ reported. Optionally add an LLM as a third screener and report human-LLM agreement — a small, honest methods contribution.

## Extraction fields (`extraction.csv`)

`citekey, year, venue, category, study_type, n_patients, n_positive_sign, n_controls, genetic_confirmation(Y/N), sequences, field_strength, vendor, sites, task(classification/segmentation/detection/quantification), model_family, pretraining, roi_used, augmentation, split_scheme, grouped_split(Y/N), external_validation(Y/N), metrics_reported, auc, sensitivity, specificity, calibration_reported(Y/N), uncertainty_reported(Y/N), xai_reported(Y/N), xai_evaluated(Y/N), code_available, data_available, reporting_standard_used, key_limitation, what_we_reuse`

The three columns `grouped_split`, `external_validation`, `xai_evaluated` are the ones that will produce the review's punchline.

## Expected findings (pre-stated, to be confirmed or refuted)

1. Median n(EoT-positive patients) per imaging study is **< 40**; no study exceeds ~100.
2. **Zero** studies report automatic EoT detection with external validation.
3. **Zero** report calibration or uncertainty for any NBIA imaging task.
4. GP segmentation literature is almost entirely T1-based in healthy/PD brains — i.e. untested where the GP is iron-loaded and hypointense.
5. No public dataset, no benchmark, no released code for this sign.

If (1)–(5) hold, the program's framing is empirically justified in one paragraph of every paper.

## Seed reading list (organize by category; fill `tigereye.bib` as you go)

> The list below is a *search plan by topic and known landmark*, not a claim of exact citation strings. Verify every entry in PubMed/DOI before citing; record it in `tigereye.bib` with its DOI. Do not cite anything you have not read.

**C1 PKAN/NBIA clinical** — Hayflick et al. on PANK2 genotype-phenotype in Hallervorden-Spatz syndrome; Hogarth et al. NBIA consensus/diagnosis and management; Kurian & Hayflick reviews of NBIA subtypes; TIRCON natural-history cohort papers; prevalence epidemiology of NBIA; deferiprone RCT (TIRCON) for iron chelation and its imaging endpoints.

**C2 EoT radiology** — Sethi et al. original description of the "eye-of-the-tiger" sign; Savoiardo et al. on the sign in MSA/PSP (the mimic literature); Hayflick's "eye-of-the-tiger is not pathognomonic" line of work; AJNR case series and progression papers; McNeill et al. on MRI patterns across NBIA subtypes (the single most useful paper for our label taxonomy); "faux eye-of-the-tiger" reports; reports of the sign on SWI/T2* and its absence/alteration there; Radiopaedia's own case collection and article.

**C3 iron quantification** — QSM consensus/reconstruction papers (MEDI, STAR-QSM, QSMnet); R2*/susceptibility vs post-mortem iron validation (Langkammer et al.); pallidal iron across the lifespan (Hallgren & Sourander as the classical reference); QSM in NBIA/PKAN.

**C4 brain-MRI deep learning / movement disorders** — CNN and transformer classification of PD vs atypical parkinsonism from structural MRI; "hot-cross-bun" and putaminal-rim sign detection work (closest methodological analogue to ours); Wilson-disease MRI ML papers; radiomics of basal ganglia; DL for Huntington; multi-site harmonization studies (ComBat family) in these cohorts.

**C5 segmentation** — nnU-Net (Isensee et al.); SwinUNETR / UNETR (Hatamizadeh et al.); MedNeXt; Probabilistic U-Net (Kohl et al.); Metrics Reloaded (Maier-Hein et al.); subcortical segmentation atlases: Harvard-Oxford, CIT168 (Pauli et al.), ATAG (Keuken/Forstmann), AHEAD; FreeSurfer/FIRST/FastSurfer as baselines.

**C6 ViT / low data** — ViT (Dosovitskiy); DeiT-III; Swin/Swin-V2 (Liu et al.); MedViT; "how to train your ViT with little data"; patch-size effects for small lesions; ConvNeXt & ConvNeXt-V2 as the modern CNN control.

**C7 SSL / foundation** — SimCLR, BYOL, DINO, DINOv2, MAE, SparK; Models Genesis (Zhou et al.); vox2vec; SwinUNETR SSL pretraining; BiomedCLIP (Zhang et al.); RAD-DINO; MedSAM (Ma et al.) and SAM/SAM2; RadImageNet; MedMNIST; surveys on foundation models in medical imaging and their rare-disease limitations.

**C8 few-shot / rare disease** — ProtoNet (Snell et al.); SimpleShot; Tip-Adapter; cross-domain few-shot medical benchmarks; long-tailed medical recognition; "how many labels do you need" label-efficiency studies; rare-disease AI reviews and their reported failure modes.

**C9 XAI** — Grad-CAM / Grad-CAM++ / Score-CAM / HiResCAM; Integrated Gradients; SHAP; LIME; attention rollout (Abnar & Zuidema); Chefer et al. transformer attribution; Adebayo et al. sanity checks (mandatory); Quantus (Hedström et al.); Arun et al. on the unreliability of saliency maps in medical imaging (mandatory — cite it and then *do better*); counterfactual explanation / DeepSCM (Pawlowski, Castro et al.); clinician-facing XAI evaluation studies.

**C10 uncertainty / shift / reporting** — Guo et al. calibration; Lakshminarayanan deep ensembles; Gal & Ghahramani MC dropout; SWAG; laplace-torch (Daxberger et al.); Angelopoulos & Bates conformal-prediction gentle introduction; risk-controlling prediction sets; conformal prediction under distribution shift (Tibshirani et al. weighted exchangeability); Mondrian/class-conditional conformal; selective prediction/risk-coverage; DANN, IRM, GroupDRO, MixStyle, SWAD, TENT; CLAIM 2024 (Tejani et al.); TRIPOD+AI (Collins et al.); FUTURE-AI (Lekadir et al.); PROBAST-AI; Metrics Reloaded; MI-CLAIM.

**Target: 60–80 entries, ≥ 6 per category, ≥ 50 % from 2021 onward, with C0 fully covered.**

## Notes template (`docs/literature/notes/<citekey>.md`)

```markdown
# <citekey> — <short title>
**Category:** C? | **Venue/Year:** | **DOI:**
**Problem:**
**Method (1–3 sentences):**
**Cohort/data:** n, sequences, sites, availability
**Result that matters to us:**
**Limitation / what they did wrong:**
**What we reuse:** (metric, baseline, atlas, protocol, figure idea)
**Cite in:** (which paper, which section)
```

## Deliverable figures

1. **PRISMA-ScR flow** (records → screened → included).
2. **Gap matrix heatmap**: 10 categories × {dataset public, external validation, calibration, uncertainty, XAI evaluated, code released} — visually empty in the PKAN row. This one figure justifies the program and belongs in the introduction of every paper.
3. **Timeline** of EoT/NBIA imaging publications with cumulative count of *distinct* patients (showing how few there are).

## Priority

**P0.** Weeks 1–2 for the searches and stage-1 screening, weeks 3–4 for extraction; the gap matrix must exist before any model is trained, or the modelling will drift into "yet another classifier".
