# Project Status — 5 September 2026

## Research direction

Tiger Eye is in the **dataset-preparation phase**. The research question is
whether the available, legally retained publication figures can support a
carefully defined future study of the visual Eye-of-the-Tiger sign. The present
work is curation and quality control only; it is not a trained diagnostic system.

## What has been built

- A case-manifest builder with image dimensions, hashes, captions, provenance,
  and manual-review fields.
- Caption retrieval and simple sequence/plane keyword helpers.
- Image-quality metrics for brightness, contrast, blur, entropy, resolution,
  compression, and related flags.
- A Streamlit reviewer prototype.
- Initial duplicate and burned-in-arrow detection prototypes.
- A summary-report command.

## Verified local state

| Item | Current state |
| --- | ---: |
| Case-manifest rows | 707 |
| Raw image files currently available | 206 |
| Manifest paths whose image is missing | 501 |
| Manual review labels completed | 0 |
| Captions missing in the manifest | 51 |
| Arrow records | 206 |

The manifest/file mismatch means curation must pause before a new manifest is
written. Running the normal seeding command now would replace the 707-row
manifest with one based only on the remaining 206 files.

## Immediate engineering work

1. Recover or deliberately retire the 501 missing source files, while retaining
   provenance and licence records.
2. Make one canonical image ID shared by the manifest, duplicate detector, arrow
   detector, masks, and reviewer.
3. Repair the review workflow so it requires an explicit label, records the real
   review time, and writes an audit trail.
4. Revalidate annotation detection against manually checked images before any
   masks or inpainting outputs are used.
5. Make the statistics report tolerate absent quality columns and validate all
   joins before reporting a result.

## Guardrails

- Do not commit or redistribute raw, reviewed, cleaned, inpainted, or derived
  medical images.
- Do not delete source files automatically based on a duplicate or quality flag.
- Treat automated quality, duplicate, and annotation results as recommendations
  until manually verified.
- Do not start ML experiments until the curation milestones above are complete.
