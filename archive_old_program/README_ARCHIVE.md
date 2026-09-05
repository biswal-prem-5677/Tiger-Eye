# Archived — the old research program

**Frozen. Do not modify or build on anything in this folder.**

Archived on 2026-07-26. This was a 20-module research program: benchmark, dataset release,
RAP-Net, foundation models, SSL, segmentation, detection, federated evaluation, dashboard,
API, reader study, and a 13-paper portfolio.

It was abandoned because a data investigation showed most of it was impossible with publicly
available data and a single laptop:

* no public PKAN/NBIA imaging dataset exists anywhere (Kaggle, OpenNeuro, Zenodo, Figshare,
  PhysioNet, NITRC, TCIA, HuggingFace, Mendeley — all checked, all empty)
* Radiopaedia's Terms of Use forbid ML dataset use and bulk download
* MedPix retired from NLM and is not CC-licensed
* everything volumetric, multi-site or reader-study-based needs a hospital, an IRB and
  collaborators

What survived the investigation, and is now the entire project:

* PMC / Europe PMC Open Access figures — **707 files harvested**, kept in `data/raw/`
* ROCOv2 as a regime-matched negative pool, if negatives are ever needed

The current project builds **only a clean dataset** — review, dedup, arrow removal,
statistics. No machine learning until the dataset is finished.

Kept only for reference: the clinical framing in `docs/00_program_overview.md` §0 (what the
sign is, why it is sequence-dependent, why the sign is not the disease) and the annotation
criteria in `docs/04_annotation_protocol.md` are still correct and worth reading before
labelling images.
