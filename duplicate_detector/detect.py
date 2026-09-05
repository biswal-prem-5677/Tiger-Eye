"""Near-duplicate detection for harvested figure images.

Two passes:
  1. **Exact**: SHA-256 match — already captured in seed_cases.py, re-used here.
  2. **Near**: perceptual hashing (difference hash / dhash) — catches cropped,
     resized, or lightly re-compressed copies of the same figure.

Output goes to metadata/duplicates.csv: one row per duplicate pair/group.

Usage
-----
    python -m duplicate_detector.detect            # full run
    python -m duplicate_detector.detect --threshold 5  # custom Hamming distance
"""

import argparse
import hashlib
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image

# project root is two levels up
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import CASES_CSV, RAW, DUPLICATES_CSV, ensure_dirs  # noqa: E402


# ---------------------------------------------------------------------------
# Image loading
# ---------------------------------------------------------------------------

def load_gray(path: Path, size: tuple[int, int] = (256, 256)) -> np.ndarray | None:
    """Resize to a fixed canvas, return grayscale uint8 ndarray."""
    try:
        with Image.open(path) as img:
            img = img.convert("L")
            img = img.resize(size, Image.Resampling.LANCZOS)
            return np.asarray(img, dtype=np.uint8)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Perceptual hashing
# ---------------------------------------------------------------------------

def dhash(arr: np.ndarray) -> int:
    """Difference hash: compare adjacent column pixels across the image."""
    small = cv2.resize(arr, (9, 8), interpolation=cv2.INTER_AREA)
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = (bits << 1) | int(small[row, col] < small[row, col + 1])
    return bits


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


# ---------------------------------------------------------------------------
# SHA-256 (exact match)
# ---------------------------------------------------------------------------

def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def detect_duplicates(threshold: int = 8) -> pd.DataFrame:
    """Run exact + perceptual duplicate detection across all raw images."""
    ensure_dirs()

    records: list[dict] = []
    if not CASES_CSV.exists():
        raise FileNotFoundError(f"Manifest not found: {CASES_CSV}")

    cases = pd.read_csv(CASES_CSV, dtype=str, keep_default_na=False).fillna("")
    missing_columns = {"image_id", "path"} - set(cases.columns)
    if missing_columns:
        raise ValueError(f"Manifest is missing required columns: {sorted(missing_columns)}")

    case_paths = cases["path"].str.replace("\\", "/", regex=False)
    path_to_id = dict(zip(case_paths, cases["image_id"]))

    exact_map: dict[str, str] = {}       # sha256 -> first image_id
    dhash_bins: dict[int, list[str]] = {}  # dhash -> list of image_ids

    image_paths = sorted(
        p for p in RAW.rglob("*")
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".gif", ".bmp"}
    )

    print(f"Scanning {len(image_paths)} images for duplicates...")

    for idx, path in enumerate(image_paths):
        if (idx + 1) % 100 == 0:
            print(f"  {idx + 1}/{len(image_paths)}...")

        project_path = path.relative_to(CASES_CSV.parent.parent).as_posix()
        image_id = path_to_id.get(project_path)
        if image_id is None:
            print(f"  ! skipped untracked image: {project_path}")
            continue

        # --- exact match ---
        try:
            file_hash = sha256_of(path)
        except Exception:
            continue

        if file_hash in exact_map:
            records.append({
                "image_id": image_id,
                "duplicate_of": exact_map[file_hash],
                "match_type": "EXACT",
                "hamming_distance": 0,
            })
            continue

        exact_map[file_hash] = image_id

        # --- perceptual hash ---
        gray = load_gray(path)
        if gray is None:
            continue

        img_hash = dhash(gray)

        best_dist = threshold + 1
        best_match = None
        for other_hash, other_ids in dhash_bins.items():
            dist = hamming(img_hash, other_hash)
            if dist <= threshold and dist < best_dist:
                best_dist = dist
                best_match = other_ids[0]

        if best_match is not None:
            records.append({
                "image_id": image_id,
                "duplicate_of": best_match,
                "match_type": "NEAR",
                "hamming_distance": best_dist,
            })

        dhash_bins.setdefault(img_hash, []).append(image_id)

    df = pd.DataFrame(records) if records else pd.DataFrame(
        columns=["image_id", "duplicate_of", "match_type", "hamming_distance"]
    )

    if df.empty:
        print("  No duplicates found.")
        return df

    exact = (df["match_type"] == "EXACT").sum()
    near = (df["match_type"] == "NEAR").sum()
    print(f"  Duplicates found: {len(df)} ({exact} exact, {near} near)")
    return df


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Detect duplicate figure images")
    ap.add_argument("--threshold", type=int, default=8,
                    help="max Hamming distance for near-duplicate (default: 8)")
    ap.add_argument("--output", default=DUPLICATES_CSV)
    args = ap.parse_args()

    ensure_dirs()
    df = detect_duplicates(threshold=args.threshold)
    if not df.empty:
        df.to_csv(args.output, index=False, encoding="utf8")
        print(f"\nWrote {args.output} ({len(df)} rows)")
    else:
        print("\nNo duplicates detected — nothing written.")


if __name__ == "__main__":
    main()
