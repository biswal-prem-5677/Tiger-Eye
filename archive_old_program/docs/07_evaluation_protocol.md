# 07 — Evaluation Protocol & Open Benchmark

## 1. Splitting rules (the integrity core)

```
patient_uid  ─┐
article_id   ─┴─► grouping keys (a group never spans train and eval)
sign_present ─┐
sequence     ─┼─► stratification keys
regime       ─┘
```

Four evaluation regimes, reported side by side in every paper:

| Name | Definition | Purpose |
|---|---|---|
| **E1 internal CV** | 5×5 nested, grouped + stratified | model development, hyperparameters |
| **E2 leave-one-source-out** | hold out Radiopaedia, or PMC, or a journal | source/regime generalization |
| **E3 site-held-out** | hold out an entire hospital | the realistic deployment question |
| **E4 external locked** | clinical cohort, opened once | **primary endpoint** |

Plus **E5 reader study** (MRMC) and **E6 stress tests** (JPEG q=30, blur, 2× downsample, rotation, centroid jitter, wrong-sequence inputs, non-brain inputs).

### Anti-leakage checklist (automated in `tests/test_splits.py`)
- [ ] no `patient_uid` in two folds
- [ ] no `article_id` in two folds
- [ ] no near-duplicate pair (phash ≤ 6) split across folds
- [ ] no panel and its parent figure split across folds
- [ ] harmonization/normalization statistics fitted on train only
- [ ] calibration set disjoint from train, val and test
- [ ] external manifest sha256 matches the sealed value; every open is logged
- [ ] synthetic images absent from val/test
- [ ] `equivocal` handling matches the pre-specified plan

## 2. Metric suite

**Discrimination (T1/T2)** — Sensitivity (recall), Specificity, PPV, NPV, F1, MCC, balanced accuracy, ROC-AUC, **PR-AUC (primary — prevalence ≪ 50 %)**, partial AUC in the high-sensitivity region (0.9–1.0 sensitivity), sensitivity@95 %-specificity and specificity@95 %-sensitivity, Youden's J, number needed to review (NNR) per detected case.

**Operating point** — pre-specified *before* unblinding: threshold chosen on the inner CV to achieve **sensitivity ≥ 0.95** (screening posture for a treatable-ish, chelation-relevant rare disease); the same threshold is applied unchanged to E4.

**Calibration** — ECE (15 equal-mass bins), adaptive ECE, MCE, Brier score + decomposition, NLL, calibration slope/intercept, reliability diagram; pre- and post-temperature-scaling.

**Uncertainty / selective prediction** — conformal empirical coverage vs nominal (overall and per site), mean prediction-set size, risk-coverage AUC, accuracy at 10/20/30 % abstention, OOD AUROC and FPR@95TPR.

**Segmentation (T4)** — Dice, IoU, **HD-95**, ASSD, NSD at inter-rater tolerance, volume bias + Bland-Altman limits of agreement, rim/core thickness MAE (mm), topology validity rate (core inside rim), and the **inter-rater ceiling** printed in the same table.

**Detection (T5)** — FROC (sensitivity vs FP/image), sensitivity @ {0.25, 0.5, 1, 2} FP/image, mAP@[.5:.95], AP50, centroid error, bilateral-pair consistency.

**Quantification (T6)** — ICC(2,1) model-vs-human TI, Pearson/Spearman, Bland-Altman bias and LoA, test-retest coefficient of variation, correlation with clinical severity.

**Explainability (Module 16)** — AOPC deletion/insertion, pointing game, attribution-mask IoU, Sensitivity-n, infidelity, max-sensitivity, sanity-check pass/fail, counterfactual flip rate, clinician plausibility (Likert).

**Robustness** — ΔAUC per stress test; **cross-site ΔAUC (E1 − E4)** as the single headline generalization number; site-classifier AUC as shift magnitude; performance by field strength/vendor/sequence.

**Efficiency** — params, FLOPs, peak memory, latency p50/p95 (GPU and CPU), training GPU-hours, CO₂e estimate (`codecarbon`) — increasingly expected by reviewers.

**Fairness / subgroup** — sensitivity and specificity by sex, age band (paediatric vs adult — PKAN is often paediatric, so this is clinically real), field strength, site, sequence; report the worst subgroup, not just the average.

## 3. Reporting rules

1. Every number carries a **95 % CI** (BCa bootstrap, 10 000 resamples, **resampled at the patient level**).
2. Every table states n(patients) and n(images) separately.
3. E4 (external) numbers are in the abstract; E1 numbers are labelled *development*.
4. Negative results are reported (e.g. "ViT-B underperformed ResNet18 by 4 PR-AUC points").
5. **Metrics Reloaded** guidance is followed for problem-fingerprint → metric selection, and the choice is justified in one paragraph.
6. Completed **CLAIM 2024** and **TRIPOD+AI** checklists ship in `docs/reporting/`.
7. Per-image predictions for every reported model are released, so anyone can recompute every metric.

## 4. The open benchmark ("TigerEye-Bench")

**Tasks**: T1 sign classification (primary), T3 GP localization, T4 rim/core segmentation, T5 detection.

**Data tiers**:
* *Tier A (public)* — redistributable figure-derived images + masks + boxes + splits, on Zenodo (DOI), CC BY-NC-SA 4.0 with per-image attribution manifest.
* *Tier B (rebuild)* — manifest of URLs + hashes + preprocessing recipe for non-redistributable items.
* *Tier C (hidden)* — the clinical external set; evaluated by us on submission (leaderboard), never released.

**Submission format**
```
submission/
  predictions.csv      image_uid, y_prob[, y_prob_left, y_prob_right]
  masks/<image_uid>.png            (T4, palette-encoded)
  detections.json                  (T5, COCO)
  meta.yaml            model name, params, pretraining data, seeds, runtime,
                       declaration: "no Tier-C data used in training"
```
Scored by `scripts/score_submission.py` (the exact code we use ourselves), producing a fixed table + CIs. Leaderboard rules: max 2 submissions/month/team, mandatory method description, mandatory declaration of pretraining data (to prevent leakage via foundation models trained on PMC — a genuine and *underappreciated* contamination risk here, since our positives come from PMC and BiomedCLIP was trained on PMC. **We must audit and report this.**)

> **Contamination caveat, stated loudly**: BiomedCLIP, RAD-DINO-adjacent models and LLM/VLMs trained on PMC-OA may have already seen our figure-derived positives *with their captions*. Any zero-shot/foundation result on Tier A is therefore potentially contaminated. Mitigations: (a) report Tier-C (clinical, never published) results as the only clean foundation-model evidence; (b) run a membership-style probe (does the model complete the caption?); (c) flag every affected number in the tables.

## 5. Expected outputs

```
results/tables/{baselines,scaling,vit,rapnet,ssl,fewshot,foundation,
                segmentation,detection,uncertainty,xai_faithfulness,
                robustness,subgroups,statistics}.csv
results/figures/{roc,pr,reliability,risk_coverage,froc,label_efficiency,
                 forest_sites,xai_panels,counterfactuals}.pdf
results/predictions/<model>_<fold>_<seed>.parquet
docs/reporting/{CLAIM_2024.md,TRIPOD_AI.md,METRICS_RELOADED.md}
```

## Priority

**P0** — splitting rules + anti-leakage tests + metric implementations. **P1** — E1–E4, full metric suite. **P2** — leaderboard infrastructure, E5 reader study, contamination probe.
