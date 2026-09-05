# 02 — Dataset Strategy: The Master PKAN Dataset

> The model is not the hard part. The dataset is the contribution.

## 1. Reality check (read this before writing a crawler)

| Assumption | Reality |
|---|---|
| "There must be a PKAN MRI dataset somewhere" | There is not. PKAN prevalence ≈ 1–3 / 1,000,000. The world's largest single-centre series are tens of patients. |
| "I'll scrape Radiopaedia" | Radiopaedia's Terms of Use **prohibit automated scraping/bulk downloading**. Cases are mostly **CC BY-NC-SA 3.0**, which permits reuse *with attribution, non-commercially, share-alike* — but the licence does not override the site's access terms. Correct route: their **API / explicit written permission**, or manual, attributed, per-case curation. See [11](11_ethics_licensing_governance.md). |
| "PMC is free, so I can redistribute everything" | Only the **PMC Open Access Subset** is licence-cleared, and it is a mix of CC BY / CC BY-NC / CC BY-NC-ND / CC BY-SA / CC0. **ND licences forbid derivative distribution** → keep them for *reading and internal analysis*, exclude them from any released dataset. The "Author Manuscript Collection" is *not* reuse-licensed. |
| "ADNI/OASIS/PPMI images can go in my repo" | No. All require a **Data Use Agreement** and forbid redistribution. Ship **manifests only** (subject IDs + preprocessing recipe + hashes). |
| "Figures are as good as DICOM" | They are 8-bit, JPEG-compressed, window/level-baked, spacing-unknown, often **annotated with arrows** and cropped inconsistently. They are a *different modality*. Treat them as regime R1 and never report R1-only numbers as clinical performance. |

Two honest consequences: (a) the realistic ceiling for **PANK2-confirmed, volumetric, clinical** positives is a few dozen — obtainable only through clinical collaboration; (b) therefore the scientific design must be low-data-first (SSL, few-shot, anatomical priors) and the dataset paper's value is *curation quality and provenance*, not raw size.

## 2. Target composition

| Split role | Class | Target n (images) | Target n (patients) | Source regime |
|---|---|---|---|---|
| Development positives | EoT sign present | **250–500** | 150–300 | R1 figures (+ R3 where available) |
| Development negatives — healthy | no sign | 2000+ | 800+ | R2 (IXI, OASIS, OpenNeuro) |
| Development negatives — **difficult** | no sign, basal-ganglia disease | 1500+ | 600+ | R2 (PPMI/4RTNI/OpenNeuro) + R1 figures of PD/MSA/PSP/HD/Wilson |
| Development negatives — figure-regime controls | no sign, brain MRI from papers | 500+ | — | R1 (critical: matches the positives' *regime*, so the model cannot cheat on JPEG statistics) |
| **External validation (locked)** | mixed | **1000+** | 300+ | **R3 clinical, ≥ 2 independent hospitals**, ≥ 30 PANK2-confirmed |
| Segmentation masks | GP / rim / core | **300+** | — | multi-rater subset of 60 |
| Detection boxes | left/right GP | **500+** | — | — |
| Reader study | mixed, enriched | 200 | — | R3 |

**The figure-regime negative control set is non-optional.** If all positives come from papers and all negatives from IXI, a model reaches AUC ≈ 0.99 by detecting JPEG artifacts. This single design decision is the difference between a real result and a retraction.

## 3. Directory layout on disk

```
data/
  00_raw/
    pmc/<pmcid>/{article.xml, fig1.jpg, fig2.jpg, meta.json}
    radiopaedia/<case_id>/{img_001.jpg, meta.json}        # API/permission-based only
    journals/<doi_slug>/{...}                             # manually curated, per-publisher terms
    public/<cohort>/                                      # symlink or DVC pointer, never committed
    clinical/<site_id>/<patient_uid>/                     # DICOM, never leaves the site unless DTA allows
  01_interim/
    panels/            multi-panel figures split into single panels
    clean/             QC-passed, grayscale, deskewed
    arrow_masks/       burned-in annotation masks
    inpainted/         debiased twins
    nifti/             dcm2niix output
  02_processed/
    figures/{T1,T2,FLAIR,SWI,QSM,PD}/                     # 224/256/384 px, z-scored
    volumes/{sub-XXX}/{t1.nii.gz,t2.nii.gz,brainmask.nii.gz,gp_mask.nii.gz}
    gp_crops/          GP-centred patches
    polar/             log-polar canonicalized crops (for RAP-Net)
  03_splits/
    grouped_cv_fold{0..4}.json
    site_holdout.json
    external_locked.json      # hash-sealed; opening it is logged
  external/            # collaborator drops, read-only
metadata/  masks/  annotations/
```

**Master dataset view** (the user-facing logical layout, produced by a symlink/index generator so the physical layout stays provenance-first):

```
master_dataset/
  positive/{T2,FLAIR,SWI,QSM}/
  negative/{healthy,parkinson,msa,psp,huntington,wilson,other_bg}/
  metadata/{cases.csv,images.csv,scanner.csv,sites.csv,diagnosis.csv,licences.csv}
  masks/  annotations/
```

## 4. Source-by-source acquisition plan

### 4.1 PMC Open Access (primary positive engine) — **automatable, legitimate**

* **Access path**: `esearch`/`efetch` (E-utilities) to find candidate PMCIDs → **OA Web Service** (`https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id=PMCxxxx`) to confirm OA membership and licence → retrieve the article package/JATS XML → extract `<fig>` elements with `<caption>` and graphic hrefs.
* **Rules**: honour rate limits (≤ 3 req/s without an API key, ≤ 10 with; set `tool` and `email`), exponential backoff, cache everything, never re-download.
* **Candidate scoring**: caption/label regex + keyword scoring (`eye of the tiger`, `pantothenate`, `PKAN`, `NBIA`, `Hallervorden`, `globus pallidus`, `T2`, `axial`), and a *negative* regex (`histology`, `western blot`, `pedigree`, `gel`, `flow cytometry`, `chart`, `graph`) to drop non-imaging figures. Then a "is this a brain MRI?" CNN filter, then human confirmation.
* **Yield estimate**: EoT-related OA articles are on the order of a few hundred; usable distinct positive panels realistically **150–400**, with heavy patient duplication across papers → dedup is essential.
* **Licence handling**: store the licence string verbatim; tag `redistributable ∈ {yes, no}`; ND → `no`.

### 4.2 Radiopaedia — **permission-based, manual, attributed**

* Request API access / written permission stating the research purpose and the non-commercial share-alike compliance plan.
* Until granted: **manual** curation only (open case, save image, record case URL, author, licence, date) with a strict cap on volume and full attribution in `metadata/licences.csv`. No crawler in the repo — `radiopaedia.py` therefore implements an *ingest-and-validate* function for manually saved files plus an optional authenticated API client, and **refuses** to bulk-crawl HTML.
* Value: high — Radiopaedia cases are radiologist-curated with sequence labels, which is exactly what PMC figures lack.

### 4.3 Journals (AJNR, Neurology, Movement Disorders, rare-disease journals)

* AJNR and many society journals allow non-commercial research reuse of figures with attribution, but terms vary per publisher and per article. Route: check each article's licence; for non-OA, request permission via RightsLink/publisher for *dataset inclusion*, or use for **reading only** and record it as non-redistributable.
* `Orphanet Journal of Rare Diseases`, `BMC Neurology`, `Case Reports in Neurology`, `Cureus`, `Frontiers in Neurology`, `Journal of Movement Disorders`, `Parkinsonism & Related Disorders` — many are fully OA (CC BY) and are the best redistributable positives.

### 4.4 Public volumetric cohorts (negatives, difficult negatives, SSL corpus)

| Cohort | Content | Access | Use |
|---|---|---|---|
| **IXI** | ~600 healthy, T1/T2/PD/MRA/DTI, 1.5T+3T | free, CC BY-NC-SA 3.0 | **T2 healthy negatives — the most valuable single negative source (T2 is the key sequence)** |
| **OASIS-1/2/3/4** | healthy + AD, T1 (3/4 add more) | registration + DUA | negatives, SSL |
| **OpenNeuro** | thousands of BIDS datasets incl. PD, HD, dystonia | mostly CC0 → **redistributable** | negatives + SSL; search for T2/SWI/QSM datasets specifically |
| **ADNI** | AD/MCI/CN, T1 + some T2*/FLAIR | DUA via LONI | negatives, SSL |
| **PPMI** | Parkinson, incl. some SWI/T2 | DUA via LONI | **difficult negatives** |
| **4RTNI** | PSP/CBS | DUA via LONI | **difficult negatives (PSP mimics EoT)** |
| **NIFD/FTLDNI** | FTD | DUA | negatives |
| **CamCAN, SALD, HCP, MIRIAD, ABIDE, ADHD-200, AOMIC** | healthy adults, many with T2/FLAIR | mixed open | SSL corpus |
| **fastMRI brain** | raw k-space + recon | DUA | SSL / reconstruction-robustness experiments only |
| **AHEAD (7T)** | ultra-high-res whole-brain incl. QSM | open | **GP atlas/ROI reference; the best available GP ground truth** |
| **UK Biobank** | 50k+ brain MRI | paid application | out of scope for v1 |

Wilson disease and Huntington: **no meaningful public MRI dataset** — difficult negatives must come from case-report figures (R1) and clinical collaborators. Be explicit about this limitation.

### 4.5 Clinical collaborators (the primary external test set)

Start on day 1; this is the long-lead item. Routes: NBIA patient/clinician networks (NBIA Alliance, NBIAcure, TIRCON registry), paediatric-neurology and neuroradiology departments, national rare-disease reference centres, and the corresponding authors of the case reports you harvest (they hold the original DICOM). Deliverables needed: IRB/ethics approval, data-transfer agreement, de-identification + defacing protocol, a data dictionary, and either data transfer or a **federated evaluation** (model travels to the site).

## 5. Deduplication (mandatory, non-trivial)

Duplication happens at four levels; each needs its own key:

1. **Byte-identical** → `sha256`.
2. **Re-encoded / rescaled same image** → perceptual hashes (`phash`, `dhash`, `whash`) with Hamming distance ≤ 6, plus ORB/SIFT geometric verification for crops.
3. **Same patient across papers** (very common in rare disease: a case is reported, then reviewed, then included in a series) → manual `patient_uid` assignment using age/sex/genotype/institution/figure identity; when uncertain, **merge conservatively** (assume same patient) so splits stay honest.
4. **Same figure panel appearing as sub-panels** → panel-level hashing after split.

Everything is recorded in `metadata/duplicates.csv` with the decision and the evidence. `patient_uid` is the grouping key for **all** splits.

## 6. Size, power and honesty

With n_positive_patients ≈ 200 and a locked external set of ~30 confirmed patients, a 95 % CI on sensitivity at n=30 is roughly ±15 points. Say so. The program's power comes from (a) patient-level bootstrap CIs, (b) paired tests between models on the *same* cases, (c) label-efficiency curves where the interesting quantity is a *slope*, not a point estimate, and (d) the reader study, where each reader sees every case (paired design → far more power per patient).

## 7. Release plan

* **v0.1 (internal)** — everything, including non-redistributable items, with `redistributable=no` enforced by the loader.
* **v1.0 (public, Zenodo + DOI)** — only `redistributable=yes` images (CC BY / CC BY-SA / CC BY-NC / CC BY-NC-SA / CC0), released under the **most restrictive inherited licence (CC BY-NC-SA 4.0)** with a per-image attribution manifest; plus all masks, boxes, metadata, splits, and code. Non-redistributable items ship as **URL + hash + preprocessing recipe** so anyone can rebuild the full set legally (the "download-it-yourself manifest" pattern used by many benchmarks).
* **Hidden test set** — the clinical external set stays private and backs a leaderboard (Module 07/19; see [09](09_research_gaps_and_ideas.md) idea 13).
* **Data Card** — following the Datasheets-for-Datasets / Croissant format; see [11](11_ethics_licensing_governance.md).

## Priority

**P0.** Nothing downstream is meaningful without §4.1, §4.5 (started), §5, and the figure-regime negative control set.
