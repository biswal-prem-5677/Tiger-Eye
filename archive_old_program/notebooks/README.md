# Notebooks

Notebooks are **narrative only**. They import from `src/tigereye/` and must contain no
algorithmic logic — if a cell grows past ~15 lines of real logic, it belongs in the library.
Rule of thumb: a notebook should still make sense as a figure-producing appendix of a paper.

| # | Notebook | Module | Produces |
|---|---|---|---|
| 01 | `01_literature_map.ipynb` | Lit review | PRISMA flow, gap matrix, publication timeline |
| 02 | `02_dataset_builder.ipynb` | Acquisition | harvest run log, yield-per-source table, licence distribution |
| 03 | `03_data_cleaning.ipynb` | Curation/QC | QC pass rates, duplicate report, sequence-classifier confusion matrix |
| 04 | `04_mri_preprocessing.ipynb` | Preprocessing | QC montages, preprocessing ablation table |
| 05 | `05_brain_extraction.ipynb` | Skull stripping | Dice vs hand-corrected, failure montage |
| 06 | `06_roi_localization.ipynb` | ROI | centroid error, GP Dice, polar-transform figure |
| 07 | `07_baseline_cnn.ipynb` | Baselines | classical floor vs CNNs, PR curves |
| 08 | `08_efficientnet_convnext.ipynb` | Scaling | Pareto plot, data-efficiency curves |
| 09 | `09_vision_transformer.ipynb` | ViT | CNN-vs-ViT table, patch-size ablation |
| 10 | `10_swin_rapnet.ipynb` | **RAP-Net** | flagship results, ablation forest plot |
| 11 | `11_foundation_models.ipynb` | Foundation | zero-shot table, prompt sensitivity, contamination probe |
| 12 | `12_self_supervised.ipynb` | SSL | label-efficiency curves, kNN probes, CKA |
| 13 | `13_few_shot.ipynb` | Few-shot | n-shot curves, minimum-viable-n figure |
| 14 | `14_segmentation.ipynb` | Segmentation | Dice/HD-95 vs inter-rater ceiling, Bland-Altman |
| 15 | `15_detection.ipynb` | Detection | FROC curves, bilateral consistency |
| 16 | `16_explainability.ipynb` | XAI | faithfulness leaderboard, qualitative panels, counterfactuals |
| 17 | `17_uncertainty.ipynb` | Uncertainty | reliability diagrams, risk-coverage, per-site coverage |
| 18 | `18_statistical_validation.ipynb` | Statistics | McNemar/DeLong/bootstrap tables, power analysis |
| 19 | `19_cross_site.ipynb` | External | per-site forest plot, shift magnitude, federated report |
| 20 | `20_clinical_dashboard.ipynb` | Deployment | latency benchmarks, ONNX parity, report samples |

Convention: every notebook starts with

```python
from tigereye.config import load_config
from tigereye.paths import Paths
cfg = load_config("configs/base.yaml")
paths = Paths.from_config(cfg)
```

and ends by writing its artifacts to `results/{tables,figures}/` with the config hash in the
filename, so no figure in a paper is ever orphaned from the configuration that produced it.
