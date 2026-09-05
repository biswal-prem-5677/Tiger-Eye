"""Arrow / annotation detection for medical figure images.

Scans harvested images for annotation arrows — the classic red, yellow, or
bright arrows that radiologists draw to highlight the Eye-of-the-Tiger sign.

Arrows are a known shortcut risk in ML datasets: a model trained on figures
with arrows may learn "arrow = EoTT positive" rather than the actual MRI
sign. This pipeline detects them so they can be inpainted or flagged.

Strategy
--------
1.  **Color segmentation**: medical-paper arrows are typically red or yellow
    on top of grayscale MRI panels. We threshold the hue channel for warm
    colors and test saturation/brightness ranges.
2.  **Edge-based line detection**: fall back to Canny + HoughLinesP to find
    thin line segments that could be arrow shafts.
3.  **Arrow-tip heuristics**: connected components that look like an arrow
    (pointed tip + shaft) get scored.
4.  **Mask output**: confident detections can produce binary masks saved to
    data/inpainted/ for later inpainting.

Usage
-----
    # Detect arrows on all 707 images
    python -m arrow_pipeline.detect

    # Or from the project root
    python scripts/detect_arrows.py
"""

import argparse
import csv
import hashlib
import sys
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import pandas as pd
from PIL import Image

# project root is two levels up from this file
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import RAW, METADATA, ARROWS_CSV, INPAINTED, ensure_dirs  # noqa: E402

# ---------------------------------------------------------------------------
# Detection thresholds
# ---------------------------------------------------------------------------

RED_HUE_LOW = 0
RED_HUE_HIGH_1 = 15
RED_HUE_HIGH_2 = 165
YELLOW_HUE_LOW = 20
YELLOW_HUE_HIGH = 35

SAT_MIN = 80
VAL_MIN = 100
SAT_MAX = 255
VAL_MAX = 255

MIN_ARROW_AREA = 20
MAX_ARROW_AREA = 5000

ARROW_CONFIDENCE_THRESHOLD = 0.35

COLUMNS = [
    "image_id",
    "has_arrow",
    "arrow_confidence",
    "needs_manual_review",
    "arrow_area_px",
    "arrow_color_hue",
    "num_components",
    "detection_method",
    "mask_path",
]


# ---------------------------------------------------------------------------
# Core detection helpers
# ---------------------------------------------------------------------------

def load_image(path: Path) -> Optional[np.ndarray]:
    """Load as BGR uint8. Returns None on failure."""
    try:
        img = cv2.imread(str(path), cv2.IMREAD_COLOR)
        return img if img is not None else None
    except Exception:
        return None


def detect_arrow_by_color(bgr: np.ndarray) -> dict:
    """Detect red/yellow annotation arrows via HSV color segmentation."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)

    red_mask1 = cv2.inRange(hsv, np.array([RED_HUE_LOW, SAT_MIN, VAL_MIN]),
                            np.array([RED_HUE_HIGH_1, SAT_MAX, VAL_MAX]))
    red_mask2 = cv2.inRange(hsv, np.array([RED_HUE_HIGH_2, SAT_MIN, VAL_MIN]),
                            np.array([180, SAT_MAX, VAL_MAX]))
    red_mask = cv2.bitwise_or(red_mask1, red_mask2)

    yellow_mask = cv2.inRange(hsv,
                              np.array([YELLOW_HUE_LOW, SAT_MIN, VAL_MIN]),
                              np.array([YELLOW_HUE_HIGH, SAT_MAX, VAL_MAX]))

    warm_mask = cv2.bitwise_or(red_mask, yellow_mask)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    warm_mask = cv2.morphologyEx(warm_mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    warm_mask = cv2.morphologyEx(warm_mask, cv2.MORPH_OPEN, kernel, iterations=1)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
        warm_mask, connectivity=8
    )

    arrow_components = []
    for i in range(1, num_labels):
        area = stats[i, cv2.CC_STAT_AREA]
        if MIN_ARROW_AREA <= area <= MAX_ARROW_AREA:
            w = stats[i, cv2.CC_STAT_WIDTH]
            hgt = stats[i, cv2.CC_STAT_HEIGHT]
            aspect = max(w, hgt) / max(1, min(w, hgt))
            if aspect >= 1.5 or (w * hgt) < 5000:
                arrow_components.append({"area": area, "aspect": aspect})

    total_area = sum(c["area"] for c in arrow_components)
    image_area = bgr.shape[0] * bgr.shape[1]
    fill_ratio = total_area / max(1, image_area)

    red_px = cv2.countNonZero(red_mask)
    yellow_px = cv2.countNonZero(yellow_mask)
    if red_px > yellow_px and red_px > 0:
        dominant_hue = "red"
    elif yellow_px > 0:
        dominant_hue = "yellow"
    else:
        dominant_hue = "unknown"

    confidence = min(1.0, (fill_ratio * 20) + (len(arrow_components) * 0.05))

    return {
        "num_components": len(arrow_components),
        "total_area": total_area,
        "fill_ratio": fill_ratio,
        "confidence": confidence,
        "dominant_hue": dominant_hue,
        "mask": warm_mask,
    }


def detect_arrow_by_lines(bgr: np.ndarray) -> dict:
    """Fallback: detect thin line segments via Canny + HoughLinesP."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=30,
                            minLineLength=15, maxLineGap=5)

    if lines is None or len(lines) == 0:
        return {"num_components": 0, "confidence": 0.0,
                "dominant_hue": "unknown", "mask": edges}

    short_lines = sum(1 for l in lines
                      if np.hypot(l[0][2] - l[0][0], l[0][3] - l[0][1]) < 80)
    confidence = min(1.0, short_lines * 0.02)
    return {
        "num_components": short_lines,
        "total_area": short_lines * 2,
        "fill_ratio": 0,
        "confidence": confidence,
        "dominant_hue": "unknown",
        "mask": edges,
    }


def detect_arrows(path: Path, image_id: str) -> dict:
    """Run all detection strategies and return the best result."""
    bgr = load_image(path)
    if bgr is None:
        return {column: "" for column in COLUMNS if column != "image_id"}

    color_result = detect_arrow_by_color(bgr)
    has_arrow = color_result["confidence"] >= ARROW_CONFIDENCE_THRESHOLD
    needs_manual_review = False
    if has_arrow:
        method = "color"
        result = color_result
    else:
        line_result = detect_arrow_by_lines(bgr)
        if line_result["confidence"] > color_result["confidence"]:
            method = "lines_candidate"
            result = line_result
            needs_manual_review = True
        else:
            method = "color"
            result = color_result

    mask_path = ""
    if has_arrow and method == "color" and result.get("mask") is not None:
        mask_path = save_mask(image_id, result["mask"])

    return {
        "has_arrow": has_arrow,
        "needs_manual_review": needs_manual_review,
        "arrow_confidence": round(result["confidence"], 4),
        "arrow_area_px": result.get("total_area", 0),
        "arrow_color_hue": result.get("dominant_hue", "unknown"),
        "num_components": result.get("num_components", 0),
        "detection_method": method,
        "mask_path": mask_path,
    }


def save_mask(image_id: str, mask: np.ndarray) -> str:
    """Save arrow mask as PNG in data/inpainted/."""
    ensure_dirs()
    mask_name = f"{image_id}_arrow_mask.png"
    mask_path = INPAINTED / mask_name
    cv2.imwrite(str(mask_path), mask)
    return mask_path.name


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def detect_all(limit: Optional[int] = None) -> pd.DataFrame:
    """Run arrow detection on all raw images."""
    # Load cases.csv for the image_id -> path mapping (handles irregular filenames)
    cases_df = pd.read_csv(METADATA / "cases.csv", dtype=str).fillna("")
    path_to_id = dict(zip(cases_df["path"].str.replace("\\", "/", regex=False), cases_df["image_id"]))

    image_paths = sorted(
        p for p in RAW.rglob("*")
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".gif", ".bmp"}
    )
    total = len(image_paths) if limit is None else min(limit, len(image_paths))

    print(f"Detecting arrows in {total} images...")

    rows = []

    for idx, path in enumerate(image_paths[:total]):
        if (idx + 1) % 50 == 0:
            print(f"  {idx + 1}/{total}...")

        rel = path.relative_to(METADATA.parent).as_posix()
        image_id = path_to_id.get(rel)
        if image_id is None:
            raise KeyError(f"Raw image is not present in cases.csv: {rel}")

        result = detect_arrows(path, image_id)
        row = {"image_id": image_id, **result}
        rows.append(row)

    df = pd.DataFrame(rows, columns=COLUMNS)
    has_arrow_count = df["has_arrow"].sum()
    print(f"\n  arrows detected: {has_arrow_count}/{total} "
          f"({100 * has_arrow_count / max(1, total):.1f}%)")
    return df


def main() -> None:
    ap = argparse.ArgumentParser(description="Detect annotation arrows in figure images")
    ap.add_argument("--limit", type=int, default=None, help="process only N images")
    ap.add_argument("--output", default=ARROWS_CSV, help="output CSV path")
    args = ap.parse_args()

    ensure_dirs()
    df = detect_all(limit=args.limit)
    df.to_csv(args.output, index=False, encoding="utf8")
    print(f"\nWrote {args.output} ({len(df)} rows)")


if __name__ == "__main__":
    main()
