"""Build metadata/cases.csv — one row per harvested image.

This is the spine of the whole project. Every later module reads and writes it.

Rules:
  * one row per image file under data/raw/
  * only facts that are already known are filled in
  * anything not known is the literal string UNKNOWN — never a guess
  * label starts as UNREVIEWED; only the review tool may change it
  * re-running is safe: existing rows keep their labels, new images get appended

    python scripts/seed_cases.py
    python scripts/seed_cases.py --dry-run
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import CASES_CSV, METADATA, RAW, ensure_dirs, iter_raw_images, rel  # noqa: E402

UNKNOWN = "UNKNOWN"

# Columns written by this script. The review tool adds nothing new — it only fills these in.
COLUMNS = [
    "image_id",       # stable short id, e.g. PMC8121601_001
    "path",           # project-relative path to the file
    "pmcid",          # source paper
    "filename",       # basename on disk
    "fig_label",      # "Figure 2" etc, from the article XML
    "caption",        # full figure caption
    "width",
    "height",
    "megapixels",
    "aspect_ratio",
    "file_kb",
    "file_format",    # JPEG / PNG / TIFF ...
    "mode",           # RGB / L / P
    "is_grayscale",   # measured, not guessed
    "sha256",         # exact-duplicate detection, and provenance
    "journal",
    "year",
    "licence",
    "paper_title",
    # --- filled in by humans or later modules; UNKNOWN until then ---
    "label",          # UNREVIEWED -> POSITIVE / NEGATIVE / DUPLICATE / ...
    "sequence",       # T1 / T2 / FLAIR / SWI / UNKNOWN
    "plane",          # AXIAL / CORONAL / SAGITTAL / UNKNOWN
    "has_arrow",      # UNKNOWN until the arrow pipeline or a human says otherwise
    "notes",
    "reviewed_at",
]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def measure_grayscale(img: Image.Image) -> bool:
    """True when the image carries essentially no colour.

    Radiology panels are grey even when stored as RGB, so the file mode alone
    is not enough. Sample a small thumbnail and look at channel spread.
    """
    if img.mode in ("L", "1", "I;16"):
        return True
    thumb = img.convert("RGB").resize((64, 64))
    pixels = list(thumb.getdata())
    mean_saturation = sum(max(p) - min(p) for p in pixels) / len(pixels)
    return mean_saturation < 12.0


def build_caption_index() -> dict[tuple[str, str], dict]:
    """Map (pmcid, image-basename-without-extension) -> figure record.

    Article XML references graphics without a file extension, so match on the stem.
    """
    figures_json = METADATA / "figures.json"
    if not figures_json.exists():
        print("! metadata/figures.json missing — run scripts/fetch_captions.py first")
        return {}
    index = {}
    for fig in json.loads(figures_json.read_text(encoding="utf8")):
        for fname in fig["files"]:
            index[(fig["pmcid"], Path(fname).stem.lower())] = fig
    return index


def load_papers() -> dict[str, dict]:
    papers_json = METADATA / "papers.json"
    if not papers_json.exists():
        return {}
    return json.loads(papers_json.read_text(encoding="utf8"))


def describe(path: Path, captions: dict, papers: dict, seq: int) -> dict:
    """One CSV row for one image file."""
    pmcid = path.parent.name
    try:
        with Image.open(path) as img:
            width, height = img.size
            fmt = img.format or UNKNOWN
            mode = img.mode
            grayscale = measure_grayscale(img)
        corrupted = False
    except Exception:
        width = height = 0
        fmt = mode = UNKNOWN
        grayscale = False
        corrupted = True

    fig = captions.get((pmcid, path.stem.lower()), {})
    paper = papers.get(pmcid, {})

    return {
        "image_id": f"{pmcid}_{seq:03d}",
        "path": rel(path),
        "pmcid": pmcid,
        "filename": path.name,
        "fig_label": fig.get("fig_label") or UNKNOWN,
        "caption": fig.get("caption") or UNKNOWN,
        "width": width,
        "height": height,
        "megapixels": round(width * height / 1e6, 3),
        "aspect_ratio": round(width / height, 3) if height else 0,
        "file_kb": round(path.stat().st_size / 1024, 1),
        "file_format": fmt,
        "mode": mode,
        "is_grayscale": grayscale,
        "sha256": UNKNOWN if corrupted else sha256_of(path),
        "journal": paper.get("journal", UNKNOWN),
        "year": paper.get("year", UNKNOWN),
        "licence": paper.get("licence", UNKNOWN),
        "paper_title": paper.get("title", UNKNOWN),
        "label": "CORRUPTED" if corrupted else "UNREVIEWED",
        "sequence": UNKNOWN,
        "plane": UNKNOWN,
        "has_arrow": UNKNOWN,
        "notes": "",
        "reviewed_at": UNKNOWN,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true", help="print, do not write")
    ap.add_argument(
        "--allow-missing-existing",
        action="store_true",
        help="allow replacing cases.csv when existing manifest paths are absent from data/raw/",
    )
    args = ap.parse_args()

    ensure_dirs()
    captions = build_caption_index()
    papers = load_papers()

    rows, per_paper = [], {}
    for path in iter_raw_images():
        pmcid = path.parent.name
        per_paper[pmcid] = per_paper.get(pmcid, 0) + 1
        rows.append(describe(path, captions, papers, per_paper[pmcid]))

    fresh = pd.DataFrame(rows, columns=COLUMNS)
    print(f"images found  : {len(fresh)} across {fresh['pmcid'].nunique()} papers")

    if CASES_CSV.exists():
        old = pd.read_csv(CASES_CSV, dtype=str, keep_default_na=False)
        if "path" not in old.columns:
            raise ValueError(f"Existing manifest has no path column: {CASES_CSV}")

        missing_existing = sorted(set(old["path"]) - set(fresh["path"]))
        if missing_existing:
            print(
                f"existing manifest: {len(missing_existing)} paths are absent from data/raw/"
            )
            if not args.dry_run and not args.allow_missing_existing:
                raise SystemExit(
                    "Refusing to shrink cases.csv. Restore the files or rerun with "
                    "--allow-missing-existing after reviewing the missing-path inventory."
                )

        # human decisions win; everything measured is refreshed
        keep = ["label", "sequence", "plane", "has_arrow", "notes", "reviewed_at"]
        merged = fresh.merge(
            old[["image_id"] + keep], on="image_id", how="left", suffixes=("", "_old")
        )
        for col in keep:
            old_col = merged[f"{col}_old"].fillna("")
            merged[col] = old_col.where(old_col != "", merged[col])
            merged.drop(columns=[f"{col}_old"], inplace=True)
        reviewed = (merged["label"] != "UNREVIEWED").sum()
        print(f"existing csv  : preserved {reviewed} reviewed rows")
        fresh = merged[COLUMNS]

    with_caption = (fresh["caption"] != UNKNOWN).sum()
    print(f"with caption  : {with_caption} ({100 * with_caption / len(fresh):.0f}%)")
    print(f"grayscale     : {fresh['is_grayscale'].sum()}")
    print(f"corrupted     : {(fresh['label'] == 'CORRUPTED').sum()}")

    if args.dry_run:
        print("\n(dry run — nothing written)")
        print(fresh.head(3).to_string())
        return

    fresh.to_csv(CASES_CSV, index=False, encoding="utf8")
    print(f"\nwrote {rel(CASES_CSV)}  ({len(fresh)} rows x {len(COLUMNS)} cols)")


if __name__ == "__main__":
    main()
