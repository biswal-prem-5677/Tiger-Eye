"""Every path in the project, in one place.

The only shared module. Import it from anywhere:

    from paths import RAW, METADATA, CASES_CSV
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data"
RAW = DATA / "raw"                # harvested figures, never edited
REVIEWED = DATA / "reviewed"      # accepted images, copied here after review
CLEANED = DATA / "cleaned"        # final images (deduped + inpainted where needed)
DUPLICATES = DATA / "duplicates"  # duplicate-group contact sheets
INPAINTED = DATA / "inpainted"    # arrow masks, inpainted twins, comparisons

METADATA = ROOT / "metadata"
REPORTS = ROOT / "reports"

CASES_CSV = METADATA / "cases.csv"              # one row per image — the main table
ANNOTATIONS_CSV = METADATA / "annotations.csv"  # one row per label event (audit trail)
METADATA_CSV = METADATA / "metadata.csv"        # one row per source paper
DUPLICATES_CSV = METADATA / "duplicates.csv"    # duplicate groups
ARROWS_CSV = METADATA / "arrows.csv"            # arrow-detection results

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".gif", ".bmp"}


def ensure_dirs() -> None:
    """Create every directory the project writes to."""
    for d in (RAW, REVIEWED, CLEANED, DUPLICATES, INPAINTED, METADATA, REPORTS):
        d.mkdir(parents=True, exist_ok=True)


def iter_raw_images():
    """Yield every image under data/raw/, sorted, as Path objects."""
    for p in sorted(RAW.rglob("*")):
        if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES:
            yield p


def rel(path) -> str:
    """Project-relative path string, with forward slashes — safe for CSV."""
    return Path(path).resolve().relative_to(ROOT).as_posix()
