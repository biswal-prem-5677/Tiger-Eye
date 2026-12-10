<p align="center"><img src="https://raw.githubusercontent.com/biswal-prem-5677/Tiger-Eye/main/assets/banner.svg" alt="Tiger Eye" width="100%"/></p>

# Tiger Eye

Practical research pipeline for curating and analysing publication figures that
may show the **Eye-of-the-Tiger (EoT) sign** in brain MRI. The sign is associated
with pantothenate kinase-associated neurodegeneration (PKAN), but this project
labels the *visual sign* in a figure; it does not diagnose PKAN or any other
condition.

## Scope

This is a dataset-preparation project, not an ML project. Its purpose is to make
the available publication figures inspectable, traceable, and suitable for a
later research decision.

The fixed workflow is:

1. Reconcile local source files with the metadata manifest.
2. Produce preview and exploratory quality reports.
3. Identify exact and near duplicates as review recommendations.
4. Manually review figures using a controlled annotation workflow.
5. Detect and manually verify burned-in arrows and other annotations.
6. Generate final curation statistics.

There is deliberately **no model training, benchmarking, deployment, or clinical
claim** in the current phase. Those decisions come only after the dataset is
complete and reviewed.

## Data safety and provenance

The repository contains code, documentation, and metadata needed to reproduce
the local workflow. It does **not** distribute harvested figures, derived image
files, medical volumes, or a public medical-image dataset. Those assets remain
local under `data/` and are blocked by `.gitignore`.

Licensing and source provenance are retained in metadata for internal curation.
No image should be redistributed merely because its metadata is present here.

## Current status

The active code is a small Python workflow:

- `scripts/seed_cases.py` builds the image manifest from local files.
- `scripts/fetch_captions.py` refreshes source-paper metadata and captions.
- `preview/` contains caption and image-quality analysis helpers.
- `duplicate_detector/` proposes exact and near-duplicate relationships.
- `review_tool/` provides a local Streamlit review interface.
- `arrow_pipeline/` flags potential burned-in annotations.
- `statistics/summary.py` reports review and curation status.

The former large modelling programme is retained only as historical reference in
`archive_old_program/`; it is not part of the active roadmap.

The latest local audit found a data-integrity gap: `metadata/cases.csv` has 707
rows while only 206 raw image files are currently present. Reconciliation and
safe repair of that mismatch are the immediate priority. See
[`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md).

## Local setup

Python 3.10+ is required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Useful read-only checks:

```powershell
python scripts/seed_cases.py --dry-run
python -m statistics.summary --no-json
```

Do not run a non-dry-run seeding command until the manifest/file mismatch has
been resolved.

## Repository layout

```text
arrow_pipeline/       classical annotation-detection helpers
duplicate_detector/   exact and perceptual duplicate detection
metadata/             manifest, provenance, captions, and source metadata
preview/              quality and caption analysis helpers
review_tool/          local reviewer interface
scripts/              manifest and source-metadata commands
statistics/           curation summary report
data/                 local-only image assets (ignored by Git)
archive_old_program/  frozen historical research scaffold
```

## Licence

No repository licence has been selected yet. Until one is added, the code is
visible on GitHub but no reuse permission is granted. This is separate from the
licensing of the source publications and images.
