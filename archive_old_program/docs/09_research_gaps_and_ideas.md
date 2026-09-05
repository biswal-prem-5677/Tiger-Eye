# 09 — Research Gaps and Publishable Ideas

## Part A — Gaps that are genuinely unsolved

| # | Gap | Evidence it is open | Why it matters |
|---|---|---|---|
| G1 | **No public dataset or benchmark** for the Eye-of-the-Tiger sign or any NBIA imaging task | No entry in any medical-imaging benchmark index; no released code | Nothing is comparable across papers; every result is unfalsifiable |
| G2 | **The sign has no quantitative definition.** It is a qualitative gestalt with no published reliability statistics | No ICC/κ for EoT reading anywhere in the literature | Cannot measure progression, treatment effect (e.g. iron chelation), or model quality against a reliable standard |
| G3 | **Pallidal localization is untested under iron overload.** GP segmentation tools are validated on T1 in healthy/PD brains, where the GP is *bright*; in PKAN it is profoundly *dark* and often atrophic | No published GP segmentation evaluation on iron-loaded pallidum | Every downstream ROI method silently inherits this failure |
| G4 | **Sequence dependence of the sign is unquantified.** T2 vs FLAIR vs T2* vs SWI vs QSM appearance has never been systematically compared in a cohort | Scattered case-level observations only | A "sequence-agnostic detector" is scientifically incoherent; also determines which sequences a screening tool can accept |
| G5 | **Publication-figure datasets are contaminated by burned-in annotations** (arrows, letters) and nobody has measured the resulting shortcut learning | No paper quantifies it, despite dozens of "we collected case-report figures" studies | Potentially invalidates an entire genre of rare-disease AI papers |
| G6 | **Foundation-model contamination via PMC.** BiomedCLIP and similar models were trained on PMC figure-caption pairs — the same source as almost all EoT positives | Never audited in any rare-sign evaluation | Zero-shot "successes" may be memorization, not generalization |
| G7 | **No calibration or uncertainty work in rare-disease neuroimaging;** conformal validity under hospital shift is theoretically known to break but empirically unmeasured here | Conformal-under-shift literature is generic; no rare-disease imaging instance | With prevalence ~1e-6, an uncalibrated positive prediction is almost always wrong; abstention is the only safe design |
| G8 | **Saliency maps in radiology are known to be unreliable, yet almost no rare-disease study evaluates faithfulness against expert anatomical masks** | Arun et al. and Adebayo et al. show the problem; medical papers keep shipping unvalidated GradCAM | Clinicians are being asked to trust maps that may be noise |
| G9 | **Differential diagnosis among EoT mimics is unaddressed** (PKAN vs PSP vs MSA-P vs neuroferritinopathy vs CO poisoning vs pallidal calcification) | The literature treats EoT as binary | Binary EoT detection has limited clinical value; the real question is "which of these is it?" |
| G10 | **No external, multi-centre validation of any automated NBIA imaging model** | – | Single-site rare-disease models are the least generalizable class of medical AI |
| G11 | **No evidence on whether AI assistance actually helps humans detect ultra-rare signs.** Non-experts miss EoT because they have never seen one — exactly the case where AI should help most, and exactly where it has never been tested | No reader study exists for any NBIA sign | This is the only endpoint that measures clinical value |
| G12 | **The minimum viable dataset size for a named radiological sign is unknown** | Few-shot medical papers use resampled common-disease datasets, not genuinely rare ones | Determines whether rare-disease AI is feasible at all, and guides every future rare-disease project |
| G13 | **Longitudinal/progression modelling is impossible with current data**, yet iron-chelation trials (e.g. deferiprone) need an imaging endpoint | Trials used clinical scales; imaging endpoints under-developed | A validated imaging biomarker could serve as a trial endpoint — the highest-impact possible outcome |

## Part B — Thirteen publishable ideas

Each is stated as a paper: **claim → method → data → evaluation → venue → risk**.

---

### Idea 1 — TigerEye-Bench: the first curated, provenance-audited EoT/PKAN imaging dataset and benchmark
**Claim.** A multi-source, licence-cleared, deduplicated, multi-rater-annotated dataset (250–500 positives, 4000+ negatives incl. difficult negatives, 300+ masks, 500+ boxes, arrow masks, full metadata) with reference baselines and a hidden clinical test set.
**Method.** Modules 02–04, 07. Emphasis on provenance JSONL, licence gating, patient-level dedup across papers, and the figure-regime negative control set.
**Evaluation.** Reference baselines with patient-level CIs; inter-rater reliability; a data card.
**Venue.** *Scientific Data* / *Nature Scientific Reports* / IEEE Access; benchmark track at ISBI.
**Risk.** Licence heterogeneity limits Tier-A size → mitigated by the rebuild-manifest pattern.
**Why it lands.** G1. Datasets are the most-cited artifacts in rare-disease AI.

---

### Idea 2 — RAP-Net: anatomy- and geometry-informed detection of an annular radiological sign
**Claim.** Encoding radial ordering, angular closure and bilateral symmetry as architectural priors (log-polar branch + circular convolutions + siamese symmetry + radial-profile auxiliary loss) beats generic CNNs/ViTs and, crucially, **degrades far more slowly as positives shrink**.
**Method.** Module 10, with the full ablation grid and GT-vs-predicted-centroid decomposition.
**Evaluation.** E1–E4, label-efficiency curves, jitter robustness, H1–H4 in [08](08_statistics_plan.md).
**Venue.** **MICCAI main** / IEEE TMI / *Medical Image Analysis*; fallback IEEE Access.
**Risk.** RAP-Net may not beat a well-tuned ConvNeXt at full data → the paper is then framed on the low-data interaction (H2) and interpretability (H3), which is still novel.
**Generalizes to.** Hot-cross-bun sign, putaminal rim sign, target sign, ring-enhancing lesions — say so explicitly; it widens the audience enormously.

---

### Idea 3 — The Tiger Index: a reproducible quantitative biomarker for pallidal EoT severity
**Claim.** A radial-contrast index computed from GP-centred polar resampling has ICC > 0.75 against expert readers, correlates with clinical severity, is robust to compression/resampling, and can be extracted automatically.
**Method.** Modules 06/14; reliability study (intra/inter-rater, test-retest), construct validity, automatic-vs-manual Bland-Altman.
**Evaluation.** ICC, Spearman vs BFMDRS/UPDRS, LoA, discrimination AUC of TI alone.
**Venue.** *European Radiology* / *Neuroradiology* / *Journal of Digital Imaging*; the reliability angle makes it a clinical-journal paper, not an ML paper.
**Risk.** Clinical scores are frequently unavailable in case reports → requires the clinical collaborators; can be partially validated against radiologist grade alone.
**Why it lands.** G2, G13. Turns a gestalt into a measurable endpoint — potentially usable in chelation trials.

---

### Idea 4 — Arrow leakage: quantifying and removing burned-in-annotation shortcuts in publication-figure medical datasets
**Claim.** Models trained on case-report figures learn arrows and letters, not pathology; we measure the effect (ΔAUC after inpainting), release arrow masks, and propose a debiasing protocol (inpainting + attribution masking + an adversarial regime head) that recovers genuine performance.
**Method.** Module 03; arrow segmenter; paired evaluation on original vs inpainted twins; attribution overlap with arrow masks as direct evidence.
**Evaluation.** Shortcut-leakage index per architecture; H7; XAI overlap with arrow masks.
**Venue.** MICCAI **FAIMI/iMIMIC** workshop, *Medical Image Analysis* short, or *Nature Machine Intelligence* comment/brief if the effect is large.
**Risk.** The effect could be small → still publishable as a null result *with* the released masks and protocol, and it protects your own main paper from exactly this criticism.
**Why it lands.** G5. Broad methodological reach far beyond PKAN.

---

### Idea 5 — Do medical foundation models see the Eye of the Tiger? A rare-sign stress test with contamination audit
**Claim.** BiomedCLIP/RAD-DINO/DINOv2/MedSAM perform near chance zero-shot on a genuinely rare structural sign; apparent successes on figure-derived data are partly **PMC training contamination**; frozen features + a tiny probe are nonetheless the best low-data strategy.
**Method.** Module 11; prompt-ensemble sensitivity analysis; a membership-style contamination probe (caption completion / retrieval of the exact figure); clean evaluation on never-published clinical data (Tier C).
**Evaluation.** Zero-shot/linear-probe/LoRA/few-shot curves; contamination-flagged tables.
**Venue.** MICCAI **MedAGI** / *IEEE JBHI* / NeurIPS datasets-and-benchmarks workshop.
**Risk.** Low. Either outcome is interesting; the contamination audit is the novel part and is currently missing from the whole field.
**Why it lands.** G6.

---

### Idea 6 — Physics-based sim2real: simulating pallidal iron deposition to train a detector with almost no real positives
**Claim.** Forward-modelling susceptibility sources in the globus pallidus of *healthy* volumes (core spared, rim loaded, severity as a continuous parameter) generates unlimited, exactly-labelled positives; pretraining on them plus fine-tuning on ≤ 25 real positives approaches full-data performance.
**Method.** QSM forward model (dipole convolution) → T2*/SWI/T2 signal simulation → domain randomization; Module 06 §5. Compare against diffusion-based synthesis and against a synthetic-vs-real detector sanity check.
**Evaluation.** Sim-only, sim→real, real-only at matched budgets; severity-controlled sensitivity analysis (does the model's score track simulated iron load? — a *causal* validity check no observational study can do).
**Venue.** MICCAI **DGM4MICCAI/SASHIMI** / *Medical Physics* / IEEE TMI.
**Risk.** Simulation realism; mitigated by domain randomization and by reporting the sim/real detector AUC honestly.
**Why it lands.** Highest technical novelty in the program; also the only route to a *controlled dose-response* validation of a rare-disease detector.

---

### Idea 7 — Conformal risk control for ultra-rare-disease screening, and its failure under hospital shift
**Claim.** Split-conformal prediction gives valid marginal guarantees in-distribution but **breaks per site**; Mondrian/site-conditional and weighted-exchangeability variants restore usable coverage; an abstention policy yields large workload reduction at guaranteed sensitivity.
**Method.** Module 17; per-site coverage analysis; risk-coverage curves; OOD gate for wrong-sequence inputs.
**Evaluation.** Nominal vs empirical coverage (overall/per-site), set size, risk-coverage AUC, H6.
**Venue.** MICCAI **UNSURE** / *Medical Image Analysis* / IEEE TMI.
**Risk.** Needs ≥ 3 sites for a credible per-site analysis → tied to collaborator recruitment.
**Why it lands.** G7. Rare-disease screening without calibrated abstention is not deployable, and this makes that concrete.

---

### Idea 8 — Faithfulness-first explainability for a named radiological sign, with counterfactual sign removal
**Claim.** Popular saliency methods disagree and mostly fail sanity checks on this task; faithfulness measured against **expert rim/core masks** ranks methods differently from visual appeal; diffusion-based counterfactuals (remove/add the sign with minimal edits) are the only explanation form that both flips the model and convinces readers.
**Method.** Module 16 + `quantus` + clinician Likert ratings (n ≥ 3 readers, 100 cases).
**Evaluation.** AOPC, pointing game, IoU vs masks, sanity checks, counterfactual flip rate + edit magnitude, clinician plausibility, and the correlation (or lack of it) between plausibility and faithfulness — that dissociation is the paper's punchline.
**Venue.** MICCAI **iMIMIC** / *Scientific Reports* / *Radiology: AI* (as a methods paper).
**Risk.** Low.
**Why it lands.** G8.

---

### Idea 9 — Beyond binary: hierarchical differential diagnosis of pallidal iron patterns
**Claim.** A hierarchical model (iron present? → ring present? → which disease?) that explicitly separates *grade-1 iron-only* pallidal hypointensity from true EoT, and PKAN from PSP/MSA/neuroferritinopathy/Wilson/CO-poisoning/calcification, is both more accurate and more clinically actionable than binary EoT detection.
**Method.** Multi-task hierarchical head, mimic-aware sampling, ordinal grade head, plus an "unknown/other" open-set option (open-set recognition is honest here — new mimics exist).
**Evaluation.** Macro PR-AUC, per-class sensitivity, confusion structure, open-set AUROC, and a comparison against radiologist differential lists.
**Venue.** *European Radiology* / *Neuroradiology* / *IEEE JBHI*.
**Risk.** Mimic class sizes will be tiny → few-shot methods and honest per-class CIs; possibly framed as a feasibility study.
**Why it lands.** G9. This is the version a neuroradiologist would actually want.

---

### Idea 10 — Federated evaluation for ultra-rare disease: validating a detector across registries without moving data
**Claim.** With ≤ 10 patients per centre, federated *evaluation* (and optionally federated fine-tuning) is the only viable multi-centre design; we show the federated-vs-centralized gap is small and that per-site metrics with tiny n require specific statistical handling (hierarchical shrinkage / random-effects meta-analysis rather than naive per-site rates).
**Method.** Module 19 with Flower/NVFlare; random-effects meta-analysis of per-site sensitivity; secure aggregation; a protocol other rare-disease networks can copy.
**Evaluation.** Per-site forest plot, pooled estimate with heterogeneity (I²), federated-vs-centralized ΔAUC, communication cost.
**Venue.** *npj Digital Medicine* / *Journal of Biomedical Informatics* / MICCAI **DeCaF** workshop.
**Risk.** Purely organizational (agreements, IT) — technically easy, socially hard. Start early.
**Why it lands.** G10, and it is a template the NBIA community can reuse.

---

### Idea 11 — Does AI help humans see what they have never seen? An MRMC reader study on an ultra-rare sign
**Claim.** AI assistance (probability + prediction set + faithful overlay + Tiger Index) improves *non-expert* reader sensitivity substantially with no specificity loss, and appropriate reliance depends on showing uncertainty rather than a bare probability.
**Method.** Module 20 §7; fully crossed 6 readers × 200 cases, two arms with washout; a third arm variant showing probability *without* uncertainty to isolate the effect of the abstention/prediction-set display.
**Evaluation.** ORH/DBM MRMC AUC, sensitivity/specificity change, reading time, appropriate-reliance rate, SUS.
**Venue.** *Radiology: Artificial Intelligence* / *European Radiology* / *npj Digital Medicine*.
**Risk.** Ethics + reader recruitment time; needs 60+ positives for a credible case mix.
**Why it lands.** G11. The single most clinically meaningful result the program can produce, and reviewers at clinical venues weight it heavily.

---

### Idea 12 — How many positives do you actually need? Label-efficiency laws for rare radiological signs
**Claim.** Across 12 architectures × 5 pretraining regimes × 5 dataset sizes on a *genuinely* rare sign, performance follows a predictable power law whose exponent depends on pretraining and on anatomical priors; ~50–100 well-curated positives with SSL + priors reach ~90 % of the full-data ceiling.
**Method.** Modules 08/12/13; subsampling with grouped splits; fit power-law scaling; report the extrapolated n needed for a target sensitivity.
**Evaluation.** Label-efficiency curves with CIs, fitted exponents, H2/H5, and a practical planning table for other rare diseases.
**Venue.** *Medical Image Analysis* / MICCAI / *Nature Scientific Reports*.
**Risk.** Low; it is mostly compute and discipline.
**Why it lands.** G12, and it is the paper other rare-disease researchers will cite when writing grant applications.

---

### Idea 13 — An open challenge: TigerEye Challenge at a MICCAI/ISBI workshop
**Claim.** A community challenge (classification + localization + segmentation, hidden clinical test set, mandatory pretraining-data declaration to control contamination) establishes the state of the art and produces a citable consensus paper.
**Method.** Module 07 §4 + Grand-Challenge.org hosting, Metrics-Reloaded-compliant ranking with bootstrap-based ranking stability analysis.
**Evaluation.** Ranking stability, aggregate ensemble performance, lessons-learned analysis.
**Venue.** Challenge proposal to **MICCAI/ISBI**, then a joint challenge paper (typically high-citation).
**Risk.** Requires the dataset and the hidden set to exist first → this is the capstone, month 18+.
**Why it lands.** G1/G6, and it converts the whole program into community infrastructure.

---

## Part C — Mapping to the user's eight target contributions

| Target contribution | Delivered by | Paper |
|---|---|---|
| 1. Largest curated PKAN dataset | Modules 02–04 | Idea 1 |
| 2. Automatic globus pallidus localization | Module 06 (+G3 finding) | Idea 2 (and a standalone ISBI paper) |
| 3. SSL for extremely rare MRI | Module 12 | Ideas 5, 12 |
| 4. Explainable diagnosis | Module 16 | Idea 8 |
| 5. Confidence estimation | Module 17 | Idea 7 |
| 6. Clinical report generation | Module 20 | Idea 11 (+ software paper) |
| 7. Cross-hospital validation | Module 19 | Ideas 10, 11 |
| 8. Open benchmark | Module 07 | Ideas 1, 13 |
| *(added)* Quantitative biomarker | Modules 06/14 | Idea 3 |
| *(added)* Shortcut/contamination methodology | Modules 03/07 | Ideas 4, 5 |
| *(added)* Physics-based sim2real | Module 06 §5 | Idea 6 |
| *(added)* Differential diagnosis | Module 06 T2 | Idea 9 |

## Part D — Sequencing advice

The two ideas that make the rest possible are **1** (dataset) and **2** (RAP-Net). The two with the longest lead time are **10/11** (collaborators, ethics) — start those on day one even though they publish last. The two cheapest publishable wins are **5** (foundation-model stress test: weeks of compute, no new data) and **4** (arrow leakage: needs only annotation effort you must spend anyway). **6** is the highest-novelty gamble. **13** is the capstone.
