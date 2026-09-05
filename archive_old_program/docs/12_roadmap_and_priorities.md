# 12 — Roadmap, Priorities, Risks

## 1. Phase plan (24 months, single researcher + 1–2 collaborators; compress by ~40 % with a team of 3)

### Phase 0 — Foundations (months 0–2) · **P0**
* Repo, configs, schema, provenance log, licence gate, CI, tests.
* Literature review searches + stage-1 screening + gap matrix figure.
* **Start ethics/IRB + collaborator outreach + Radiopaedia permission request** (longest lead times in the whole program — do these in week 1, not month 12).
* Write and register the statistical analysis plan ([08](08_statistics_plan.md)) on OSF.
* **Gate G0:** schema validated, provenance working, ≥ 3 collaborator conversations opened, SAP registered.

### Phase 1 — Dataset (months 2–6) · **P0**
* PMC OA harvest → candidate scoring → radiologist confirmation.
* Radiopaedia curation (permission-dependent), journal figures, rare-disease journals.
* Public cohort manifests (IXI T2 first — the most valuable negatives).
* Dedup (4 levels), QC, sequence classification, **arrow masks + inpainted twins**.
* Figure-regime negative control set.
* Annotation: 300+ masks, 500+ boxes, multi-rater subset of 60, IRR statistics.
* **Gate G1:** ≥ 200 confirmed positives, ≥ 3000 negatives incl. difficult negatives and figure-regime controls, IRR κ > 0.6 for `sign_present`, zero group leakage in splits, licence table complete. *If G1 fails, pivot: reframe as a few-shot/simulation paper (Idea 6/12) rather than a dataset paper.*

### Phase 2 — Baselines and integrity (months 5–9) · **P1**
* P2D preprocessing ablations; classical floor (radial-profile LR, radiomics+LGBM).
* CNN/ViT/Swin baselines under the frozen protocol; scaling study.
* **Shortcut audit** (original vs inpainted) → Idea 4.
* Calibration + conformal + OOD gate; XAI faithfulness suite.
* **Gate G2:** a baseline with PR-AUC > classical floor by a statistically significant margin *and* a shortcut-leakage index below 0.05 after debiasing. *If the leakage index stays high, that becomes the first paper (Idea 4) and the modelling paper waits.*

### Phase 3 — Method (months 8–14) · **P1**
* ROI localization (atlas vs learned vs 2D keypoint) + polar canonicalization.
* **RAP-Net** + full ablations + label-efficiency curves + jitter robustness.
* SSL pretraining on the PMC figure corpus + public volumes; few-shot track.
* Foundation-model stress test + contamination audit (cheap, parallelizable).
* **Gate G3:** RAP-Net beats the best generic backbone on E1/E2 (H1 direction) *or* shows the low-data interaction (H2). Either outcome is publishable; both failing → publish the benchmark + negative result honestly and pivot to Idea 6.

### Phase 4 — Validation (months 12–20) · **P1**
* Clinical data arrival / federated evaluation setup; per-site analysis; DG methods.
* **Open the external locked set once.** Freeze everything first.
* Segmentation + detection + Tiger-Index reliability study.
* Reader study execution (ethics approved in Phase 0–1).
* **Gate G4:** external ΔAUC gap characterized; conformal coverage measured per site; reader study completed.

### Phase 5 — Release and dissemination (months 18–24) · **P2**
* Zenodo dataset release, HuggingFace weights, leaderboard, dashboard + API + Docker.
* Papers submitted (see [13](13_paper_plan.md)); challenge proposal for the following year.

---

## 2. Priority matrix

| | Do first | Do next | Do if time |
|---|---|---|---|
| **High impact** | Provenance + licence gate · PMC harvest · arrow masks · grouped splits · SAP registration · collaborator/IRB outreach | RAP-Net · ROI localizer · external validation · calibration/conformal · XAI faithfulness | Physics sim2real · challenge · federated |
| **Low impact** | — | Detection track · dashboard polish | Exotic architectures · hyperparameter tuning beyond LR/WD |

**The three things most likely to be under-invested and most likely to sink the project**: (1) grouped splitting + dedup, (2) the figure-regime negative control set, (3) starting the ethics/collaborator paperwork early. None of them are fun. All of them are load-bearing.

---

## 3. Risk register

| Risk | P | Impact | Mitigation | Trigger / fallback |
|---|---|---|---|---|
| Fewer than 150 usable positives | Med | High | Broaden to all NBIA subtypes with pallidal iron; add mimic-positive grade-1 class; simulation (Idea 6); few-shot framing (Idea 12) | At G1 → reframe as low-data-methods paper |
| Radiopaedia permission denied | Med | Med | PMC + OA journals only; manual low-volume curation; report the resulting bias | Document it as a limitation |
| No clinical collaborator materializes | Med | **Very high** (kills external validation) | Approach case-report corresponding authors directly; NBIA Alliance/TIRCON; offer federated evaluation so data never moves; offer co-authorship | At month 12 → the strongest available substitute is leave-one-source-out (E2) + honest limitation, and the flagship becomes the methods paper not the clinical one |
| Arrow leakage is severe and irreducible | Low-Med | Med | Inpainting + attribution masking + adversarial regime head; restrict to unannotated panels | Becomes Idea 4 as the lead paper |
| Foundation-model contamination confounds everything | Med | Med | Tier-C clean evaluation; contamination probe; flag every affected number | Report as a headline finding (Idea 5) |
| RAP-Net does not beat baselines | Med | Med | H2/H3/H4 framings; ablation-driven insight paper | Publish benchmark + negative result |
| Reviewer objects "n too small for deep learning" | **High** | Med | Pre-empt: patient-level CIs, label-efficiency curves, classical floor comparison, precision-based sample-size justification, reader study, no over-claiming | This objection is best defeated in the abstract, not the rebuttal |
| Compute limits (single GPU) | Med | Low | 2D-first design, GP crops (96×96) are cheap, LoRA/frozen probes, mixed precision; SSL pretraining is the only heavy item — budget ~1–2 GPU-weeks or use public checkpoints | Drop 3D nnU-Net track to P3 |
| Scope explosion (20 modules is a lot) | **High** | High | Gates G0–G4; each paper shippable independently; P2/P3 items are explicitly droppable | Ship Ideas 1+2+4 as the minimum viable program |

---

## 4. Minimum viable program (if everything goes wrong)

**Three papers, no clinical collaborator, one GPU:**
1. **Idea 1** — dataset + benchmark (figure regime only, honest about it) → *Scientific Data* / IEEE Access.
2. **Idea 4** — arrow-leakage methodology → MICCAI workshop.
3. **Idea 2 or 12** — RAP-Net *or* label-efficiency laws, validated with leave-one-source-out → MICCAI / *Medical Image Analysis*.

That is already a coherent, publishable PhD chapter set. Everything beyond it is upside.

---

## 5. Resource estimate

| Resource | Need |
|---|---|
| Compute | 1× 24 GB GPU minimum (2D tracks fit easily); SSL pretraining ~1–2 GPU-weeks; 3D nnU-Net ~1 GPU-week per task |
| Storage | ~200 GB (figures are tiny; volumetric cohorts dominate — IXI ~15 GB, ADNI subsets ~100 GB) |
| Human | PI + 1 ML engineer + 1 neuroradiologist (≈ 40 h annotation) + 1 junior rater (≈ 80 h) + 6 readers × 6 h for the reader study |
| Money | Zenodo free; Grand-Challenge hosting free/low; publication APCs 0–3000 USD depending on venue; possible RightsLink permission fees |
| Time | 24 months solo; ~14 months with a team of three |

## 6. Definition of done (program level)

- [ ] Dataset released with DOI, data card, licences, splits, masks, arrow masks
- [ ] Benchmark with ≥ 12 models, all metrics, patient-level CIs, per-image predictions released
- [ ] RAP-Net with full ablations and label-efficiency curves
- [ ] External validation (clinical or, failing that, leave-one-source-out) with a characterized generalization gap
- [ ] Calibration + conformal coverage reported, per site
- [ ] XAI faithfulness benchmarked against expert masks
- [ ] Tiger Index reliability established (ICC reported)
- [ ] Reader study completed or protocol published
- [ ] Pre-registration + CLAIM + TRIPOD+AI checklists public
- [ ] Code, weights, dashboard, Docker released
- [ ] ≥ 3 papers submitted
