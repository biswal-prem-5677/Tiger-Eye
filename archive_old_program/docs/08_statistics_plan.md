# 08 — Statistical Analysis Plan (pre-registration draft)

> Register on **OSF** (or AsPredicted) before the external test set is opened. Version this file; the registered version is `v1.0` and any later change is an amendment with a reason.

## 1. Objectives and endpoints

**Primary objective** — estimate the diagnostic accuracy of automated Eye-of-the-Tiger sign detection on an independent clinical (regime R3) cohort.

**Primary endpoint** — **PR-AUC** of the pre-specified best model (selected on internal CV, frozen) on the external locked set (E4), with a 95 % BCa CI computed by patient-level bootstrap.

**Co-primary** — sensitivity and specificity at the pre-specified operating point (threshold chosen on internal CV for sensitivity ≥ 0.95).

**Secondary endpoints**
1. ROC-AUC, PPV, NPV, F1, MCC on E4.
2. ΔPR-AUC between RAP-Net and the best generic backbone (paired, on E4).
3. Calibration: ECE and calibration slope/intercept before and after temperature scaling.
4. Conformal coverage vs nominal 90 %, overall and per site.
5. Segmentation Dice/HD-95 vs the inter-rater ceiling.
6. Tiger-Index agreement with human readers (ICC) and correlation with clinical severity.
7. Label-efficiency slope (ΔPR-AUC per doubling of n_positives) by architecture.
8. Reader study: change in sensitivity/specificity/AUC and reading time, AI-assisted vs unassisted.
9. Shortcut-leakage index: ΔAUC(original − arrow-inpainted).
10. Cross-site generalization gap ΔAUC(E1 − E4).

## 2. Hypotheses

| ID | Hypothesis | Test | Side |
|---|---|---|---|
| H1 | RAP-Net PR-AUC > best generic backbone on E4 | bootstrap ΔPR-AUC + DeLong on ROC-AUC | one-sided |
| H2 | RAP-Net's advantage increases as n_pos decreases | interaction term in a mixed model on the label-efficiency curve | two-sided |
| H3 | RAP-Net attributions align better with expert rim/core masks | Wilcoxon signed-rank on per-image pointing-game/IoU | one-sided |
| H4 | RAP-Net is more robust to regime shift (JPEG/blur) | Wilcoxon on per-condition ΔAUC | one-sided |
| H5 | SSL (in-domain, incl. PMC figure corpus) beats ImageNet init at ≤ 25 % labels | Wilcoxon across folds/seeds | one-sided |
| H6 | Marginal conformal coverage fails under site shift (empirical < nominal − 5 pp at ≥ 1 site) | exact binomial CI on per-site coverage | two-sided |
| H7 | ≥ 1 baseline model exhibits significant shortcut leakage (ΔAUC after inpainting > 0.05) | paired bootstrap | one-sided |
| H8 | AI assistance improves non-expert reader sensitivity | MRMC ORH/DBM analysis | one-sided |
| H9 | Tiger Index correlates with clinical severity (\|ρ\| ≥ 0.4) | Spearman with bootstrap CI | two-sided |
| H10 | Foundation models fail zero-shot (PR-AUC < 0.6) on clean Tier-C data | CI excludes 0.6 | descriptive |

Confirmatory family: **H1, H5, H8**. Everything else is exploratory and labelled as such.

## 3. Statistical methods

**Paired model comparison at a fixed threshold** — **McNemar's exact test** on discordant pairs (`statsmodels.stats.contingency_tables.mcnemar(exact=True)`), applied at the pre-specified operating point, at the **patient level** (a patient's prediction is aggregated by max probability across their images — pre-specified aggregation).

**AUC comparison** — **DeLong** test for correlated ROC-AUCs; in parallel a **patient-level BCa bootstrap** of ΔAUC / ΔPR-AUC (10 000 resamples). If the two disagree, the bootstrap is reported as primary (fewer assumptions) and both are shown.

**Across folds/seeds** — **Wilcoxon signed-rank** on paired per-fold metrics (n = 25 outer folds × 3 seeds; note the dependence and treat as exploratory), or a linear mixed model `metric ~ model + (1|fold) + (1|seed)` where appropriate.

**CIs** — BCa bootstrap, 10 000 resamples, resampling **patients** (clustered bootstrap: all images of a sampled patient are included). Fixed RNG seed recorded. For sensitivity/specificity, also report Wilson/Clopper-Pearson exact intervals.

**Agreement** — Cohen's/Fleiss' κ (with quadratic weights for ordinal grade), ICC(2,1) two-way random effects for TI, Bland-Altman with LoA for continuous outputs, Dice for masks.

**Reader study** — MRMC ROC via Obuchowski-Rockette-Hillis (`RJafroc`, `iMRMC`); reading time by linear mixed model with reader and case random effects.

**Multiplicity** — within the confirmatory family, **Holm-Bonferroni** at family-wise α = 0.05. Across the many exploratory comparisons (architectures × conditions), **Benjamini-Hochberg** FDR at 0.05, reported as q-values, with the exploratory label attached.

**Missing data** — sequence/age/site missingness reported as counts; **no imputation** for stratification variables (a separate `unknown` stratum is used). Cases missing the primary label are excluded and counted in the flow diagram.

**Effect sizes** — always reported next to p-values: ΔAUC with CI, odds ratios from the McNemar table, Cohen's g, Spearman ρ. A p-value never appears alone.

## 4. Sample size and power

The external cohort size is constrained by disease rarity, so this is a **precision-based** rather than power-based justification:

* With 30 EoT-positive patients, the 95 % Wilson CI half-width for a sensitivity of 0.90 is ≈ ±10 pp. With 50 positives, ≈ ±8 pp. This is stated as a limitation, not hidden.
* Paired designs buy power: for McNemar at α = 0.05, 80 % power, detecting a 10 pp accuracy difference with a discordance rate of 0.15 requires roughly 120–150 paired cases — feasible with the full external set (positives + difficult negatives).
* The **reader study** is the highest-power component: 200 cases × 6 readers fully crossed detects an AUC difference of ~0.05 with ≈ 80 % power under typical MRMC variance assumptions.
* Label-efficiency curves are analyzed as *slopes* over 3 seeds × 5 subsample levels, which is far better powered than any single point comparison.

Power calculations are computed in `notebooks/18_power_analysis.ipynb` with `statsmodels` and a simulation-based MRMC power estimate; assumptions recorded explicitly.

## 5. Pre-specified analysis decisions (locked before unblinding)

1. `equivocal` (grade 2) images are **excluded** from the primary binary analysis; a sensitivity analysis includes them as positive.
2. Patient-level aggregation = **maximum** predicted probability across that patient's eligible images.
3. Eligible images = axial, T2-type, pallidal-plane, `qc_pass=true`.
4. The operating point comes from internal CV only and is applied unchanged externally.
5. The best model is selected by **inner-fold PR-AUC**, ties broken by ECE.
6. Temperature scaling is fitted on the dedicated calibration split, never on E4.
7. Conformal calibration uses the calibration split; per-site conditional coverage is a secondary, exploratory analysis.
8. Any post-hoc analysis run after E4 is opened is labelled **post-hoc** in the manuscript.

## 6. Ablation grid (statistically tested, BH-corrected)

Preprocessing (inpainting, CLAHE, resolution, harmonization) × Input (whole slice / GP crop / polar / GT-centroid) × Init (scratch / ImageNet / RadImageNet / SSL) × Architecture × Loss (BCE / focal / logit-adjusted) × RAP-Net components. Each cell: 3 seeds, mean ± CI, Wilcoxon vs the reference cell, q-values.

## 7. Reproducibility of the analysis

* All statistics in `src/tigereye/eval/{bootstrap,stats_tests,metrics}.py`, unit-tested against known-answer cases (e.g. sklearn AUC, statsmodels McNemar, published DeLong examples).
* Every reported number regenerable by `python scripts/make_report.py --all` from the released per-image prediction Parquet files.
* Seeds: data split 1337, training {0, 1, 2}, bootstrap 20260726.

## Priority

**P0** — write and register this plan before opening the external set. **P1** — implement and unit-test the tests. **P2** — MRMC analysis.
