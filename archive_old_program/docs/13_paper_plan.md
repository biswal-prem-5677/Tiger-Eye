# 13 — Publication Portfolio

## Paper P1 — "TigerEye-Bench: a curated multi-source dataset and benchmark for Eye-of-the-Tiger sign detection in PKAN"

* **Type** dataset + benchmark · **Target** *Scientific Data* → *Nature Scientific Reports* → *IEEE Access*
* **Core claim** The first public, provenance-audited, multi-rater-annotated imaging dataset and reproducible benchmark for an ultra-rare radiological sign, with reference baselines and a leakage-safe evaluation protocol.
* **Figures** (1) gap matrix from the literature review; (2) dataset composition sankey (source → regime → sequence → label); (3) example panels: grade 0/1/2/3/4 + mimics; (4) annotation layers (GP/rim/core/arrow masks) with IRR; (5) baseline PR curves with patient-level CIs; (6) shortcut-audit bar chart (original vs inpainted).
* **Tables** composition by source/sequence/diagnosis; licence tiers; IRR statistics; baseline benchmark; anti-leakage checklist.
* **Why it is accepted** it fills a documented void, and the provenance/licence/dedup machinery is unusually rigorous for this genre.

## Paper P2 — "RAP-Net: radial-annulus priors for detecting a named radiological sign from few examples"

* **Type** method · **Target** **MICCAI** → *Medical Image Analysis* / IEEE TMI → *IEEE Access*
* **Core claim** Building the sign's geometry (radial ordering, angular closure, bilateral symmetry) into the architecture yields better accuracy, far better label efficiency, and more anatomically faithful explanations than generic backbones.
* **Figures** (1) sign anatomy → polar transform → profile schematic (the paper's identity figure); (2) architecture; (3) label-efficiency curves (RAP-Net vs ConvNeXt vs ViT vs Swin) — the money figure; (4) ablation forest plot; (5) jitter/robustness curves; (6) attribution comparison vs expert rim/core masks.
* **Tables** main results E1/E2/E3/E4 with CIs and McNemar/DeLong; ablations with q-values.
* **Hook for reviewers** explicitly generalize to hot-cross-bun / putaminal-rim / target signs, with one transfer experiment if data allows.

## Paper P3 — "Arrows, not anatomy: burned-in annotation shortcuts in publication-figure medical image datasets"

* **Type** methodology / cautionary · **Target** MICCAI **FAIMI/iMIMIC** → *Medical Image Analysis* (short) → *Nature Machine Intelligence* (comment, if the effect is dramatic)
* **Core claim** Datasets assembled from case-report figures — the standard practice in rare-disease AI — leak the radiologist's own arrows; we quantify it, release the arrow masks, and give a debiasing protocol.
* **Figures** (1) side-by-side original / arrow mask / inpainted; (2) ΔAUC per architecture; (3) attribution mass inside arrow masks vs inside GP; (4) protocol diagram.
* **Why it matters beyond PKAN** every "we collected N case-report images" paper is a potential victim. High citation potential relative to effort.

## Paper P4 — "Uncertainty-aware, externally validated detection of an ultra-rare sign: conformal coverage under hospital shift"

* **Type** clinical/translational + methods · **Target** *Radiology: Artificial Intelligence* → *npj Digital Medicine* → MICCAI **UNSURE**
* **Core claim** Multi-centre external validation with calibrated probabilities and conformal prediction sets; marginal coverage holds overall but degrades per site; site-conditional conformal restores usable guarantees; abstention yields a favourable workload/sensitivity trade-off.
* **Figures** per-site forest plot; reliability diagrams before/after; nominal-vs-empirical coverage per site; risk-coverage curve with the operating policy marked.
* **Prerequisite** clinical collaborators (start month 0).

## Paper P5 — "Does AI help clinicians recognize a sign they have never seen? A multi-reader multi-case study"

* **Type** reader study · **Target** *Radiology: AI* → *European Radiology* → *npj Digital Medicine*
* **Core claim** AI assistance raises non-expert sensitivity substantially with no specificity cost; showing uncertainty (prediction sets) improves appropriate reliance compared to showing a bare probability.
* **Figures** ROC per reader unassisted vs assisted; sensitivity change by experience level; reading time; reliance matrix (AI correct/incorrect × reader followed/rejected).
* **Prerequisite** ethics approval, 60+ positives, the dashboard.

## Opportunistic papers

* **P6** Tiger Index reliability & validity → *Neuroradiology* / *European Radiology* (Idea 3).
* **P7** Foundation-model rare-sign stress test + PMC contamination audit → MICCAI **MedAGI** (Idea 5). Cheapest paper in the portfolio.
* **P8** Physics-based sim2real for pallidal iron → MICCAI **DGM4MICCAI/SASHIMI** / *Medical Physics* (Idea 6). Highest novelty, highest risk.
* **P9** Label-efficiency laws for rare signs → *Medical Image Analysis* (Idea 12).
* **P10** Hierarchical differential diagnosis of pallidal iron patterns → *European Radiology* (Idea 9).
* **P11** Scoping review of automated NBIA imaging → *Insights into Imaging* / *European Journal of Radiology* (Module 01 by-product).
* **P12** Software paper → **JOSS** / *SoftwareX* (near-free once the code is released).
* **P13** TigerEye Challenge report → MICCAI/ISBI challenge proceedings (Idea 13).

## Sequencing and venue calendar

| Month | Action |
|---|---|
| 3 | P11 (review) submitted — establishes the gap in print early, citable by all later papers |
| 8 | P7 (foundation-model stress test) to a MICCAI workshop |
| 10 | P3 (arrow leakage) to a MICCAI workshop |
| 12 | **P1 (dataset/benchmark)** submitted |
| 14 | **P2 (RAP-Net)** to MICCAI (late-February deadline) or *MedIA* |
| 18 | P6 (Tiger Index), P9 (label-efficiency) |
| 20 | **P4 (external validation + conformal)** |
| 22 | **P5 (reader study)**, P12 (software) |
| 24 | P13 challenge proposal for the next cycle |

MICCAI deadlines fall in late February (main) with workshops in June–July; ISBI in October; *Scientific Data* / *Scientific Reports* / IEEE Access are rolling. Plan the RAP-Net experiments to finish in January.

## Writing standards applied to every paper

* Abstract states n(patients) and the **external** result, not the internal one.
* PR-AUC before ROC-AUC; every number with a patient-level CI; effect sizes with p-values.
* Reference-standard reliability reported before model performance.
* Limitations section names: figure-regime bias, small external n, mimic-class underpowering, potential PMC contamination, reference-standard reliability, single-vendor gaps.
* A "what would change our conclusion" paragraph — rare, and reviewers notice it.
* Completed CLAIM 2024 / TRIPOD+AI checklist as supplementary material; pre-registration linked; code + data DOIs in the data-availability statement.
* Negative and null results included rather than buried.
