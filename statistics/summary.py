"""Summary statistics for the Tiger Eye dataset.

Reads every metadata CSV and produces a single structured report:

  - dataset overview          (images, papers, years)
  - review progress           (label breakdown, by sequence, by plane)
  - quality flags             (blurry, dark, low-contrast ...)
  - duplicate report          (exact + near matches)
  - arrow detection           (has_arrow counts, confidence distribution)
  - filter reasons            (NON_MRI, corrupted, etc.)
  - caption coverage          (missing captions, EoTT mentions)

Usage
-----
    python -m statistics.summary          # print + write reports/summary.json
    python -m statistics.summary --no-json  # print only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import (  # noqa: E402
    ARROWS_CSV,
    CASES_CSV,
    DUPLICATES_CSV,
    METADATA,
    REPORTS,
    ensure_dirs,
)

UNKNOWN = "UNKNOWN"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_csv_safe(path: Path) -> pd.DataFrame:
    """Return an empty DataFrame if the file does not exist."""
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=False).fillna("")


def _pct(part: int, total: int) -> str:
    if total == 0:
        return "0%"
    return f"{100 * part / total:.1f}%"


def _count_distribution(df: pd.DataFrame, col: str) -> dict[str, int]:
    if col not in df.columns or df.empty:
        return {}
    return df[col].value_counts().to_dict()


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------

def section_overview(df: pd.DataFrame) -> dict[str, Any]:
    """High-level dataset counts."""
    total = len(df)
    papers = df["pmcid"].nunique() if "pmcid" in df.columns else 0
    years: list[int] = []
    if "year" in df.columns:
        years = (
            pd.to_numeric(df["year"], errors="coerce").dropna().astype(int).tolist()
        )
    year_range = f"{min(years)}-{max(years)}" if years else "unknown"
    journals = df["journal"].nunique() if "journal" in df.columns else 0

    return {
        "total_images": total,
        "total_papers": papers,
        "year_range": year_range,
        "journals": journals,
    }


def section_review(df: pd.DataFrame) -> dict[str, Any]:
    """Review label breakdown."""
    if "label" not in df.columns or df.empty:
        return {"reviewed": 0, "unreviewed": 0, "labels": {}}

    labels = _count_distribution(df, "label")
    reviewed = int((df["label"] != "UNREVIEWED").sum())
    unreviewed = int((df["label"] == "UNREVIEWED").sum())
    positive = int((df["label"] == "POSITIVE").sum())
    negative = int((df["label"] == "NEGATIVE").sum())

    by_seq: dict[str, int] = {}
    if "sequence" in df.columns:
        reviewed_df = df[df["label"].isin(["POSITIVE", "NEGATIVE"])]
        by_seq = _count_distribution(reviewed_df, "sequence")

    by_plane: dict[str, int] = {}
    if "plane" in df.columns:
        reviewed_df = df[df["label"].isin(["POSITIVE", "NEGATIVE"])]
        by_plane = _count_distribution(reviewed_df, "plane")

    return {
        "reviewed": reviewed,
        "unreviewed": unreviewed,
        "positive": positive,
        "negative": negative,
        "pct_reviewed": _pct(reviewed, len(df)),
        "labels": labels,
        "by_sequence": by_seq,
        "by_plane": by_plane,
    }


def section_quality(df: pd.DataFrame) -> dict[str, Any]:
    """Image quality flag counts."""
    quality_col = None
    for candidate in ("quality_flags", "quality_flag"):
        if candidate in df.columns:
            quality_col = candidate
            break

    if quality_col is None or df.empty:
        return {"flagged": 0, "ok": 0, "pct_flagged": "0%", "flags": {}}

    flags_series = df[quality_col]
    ok = int((flags_series == "OK").sum())
    flagged = int((flags_series != "OK").sum())

    flag_counter: Counter = Counter()
    for val in flags_series:
        if val and val != "OK":
            for f in val.split("|"):
                flag_counter[f.strip()] += 1

    return {
        "ok": ok,
        "flagged": flagged,
        "pct_flagged": _pct(flagged, len(df)),
        "flags": dict(flag_counter.most_common()),
    }


def section_duplicates(df: pd.DataFrame) -> dict[str, Any]:
    """Duplicate pair statistics."""
    if df.empty:
        return {"total_pairs": 0, "exact": 0, "near": 0, "near_distances": {}}

    by_type = _count_distribution(df, "match_type")
    exact = int((df["match_type"] == "EXACT").sum())
    near = int((df["match_type"] == "NEAR").sum())

    near_df = df[df["match_type"] == "NEAR"]
    distances: dict[str, int] = {}
    if "hamming_distance" in near_df.columns:
        distances = near_df["hamming_distance"].value_counts().sort_index().to_dict()
        distances = {str(k): v for k, v in distances.items()}

    return {
        "total_pairs": len(df),
        "exact": exact,
        "near": near,
        "near_distances": distances,
    }


def section_arrows(df: pd.DataFrame) -> dict[str, Any]:
    """Arrow detection results."""
    if df.empty or "has_arrow" not in df.columns:
        return {"detected": 0, "total_scanned": 0}

    detected = int((df["has_arrow"].astype(str).str.lower() == "true").sum())
    total = len(df)

    by_hue: dict[str, int] = {}
    if "arrow_color_hue" in df.columns:
        arrow_rows = df[df["has_arrow"].astype(str).str.lower() == "true"]
        by_hue = _count_distribution(arrow_rows, "arrow_color_hue")

    conf_bins = {"low (0.35-0.5)": 0, "medium (0.5-0.7)": 0, "high (>0.7)": 0}
    if "arrow_confidence" in df.columns:
        arrow_rows = df[df["has_arrow"].astype(str).str.lower() == "true"]
        if not arrow_rows.empty:
            conf_vals = pd.to_numeric(arrow_rows["arrow_confidence"], errors="coerce")
            conf_bins = {
                "low (0.35-0.5)": int(((conf_vals >= 0.35) & (conf_vals < 0.5)).sum()),
                "medium (0.5-0.7)": int(((conf_vals >= 0.5) & (conf_vals < 0.7)).sum()),
                "high (>0.7)": int((conf_vals >= 0.7).sum()),
            }

    return {
        "detected": detected,
        "total_scanned": total,
        "pct_detected": _pct(detected, total),
        "by_color_hue": by_hue,
        "confidence_bins": conf_bins,
    }


def section_filters(df: pd.DataFrame) -> dict[str, Any]:
    """Filter / exclusion reasons from tigereye_dataset.csv."""
    if df.empty or "filter_reason" not in df.columns:
        return {"filtered_out": 0, "reasons": {}}

    reasons = _count_distribution(df[df["filter_reason"] != ""], "filter_reason")
    filtered_out = sum(reasons.values())

    return {
        "filtered_out": filtered_out,
        "included": len(df) - filtered_out,
        "pct_filtered": _pct(filtered_out, len(df)),
        "reasons": reasons,
    }


def section_captions(df: pd.DataFrame) -> dict[str, Any]:
    """Caption coverage and medical-term mentions."""
    if df.empty or "caption" not in df.columns:
        return {"with_caption": 0, "missing": 0}

    captions = df["caption"].tolist()
    total = len(captions)
    missing = sum(1 for c in captions if not c or c == UNKNOWN)
    present = total - missing

    eot_re = re.compile(r"eye[-\s]of[-\s]the[-\s]tiger", re.I)
    pall_re = re.compile(r"globus pallid|pallidal|basal ganglia", re.I)
    mri_re = re.compile(r"\bmri\b|magnetic resonance|\bt1\b|\bt2\b|flair|\bswi\b", re.I)

    has_eot = sum(1 for c in captions if eot_re.search(c))
    has_pall = sum(1 for c in captions if pall_re.search(c))
    has_mri = sum(1 for c in captions if mri_re.search(c))

    lengths = [len(c) for c in captions if c and c != UNKNOWN]
    return {
        "with_caption": present,
        "missing": missing,
        "pct_with_caption": _pct(present, total),
        "mentions_eot": has_eot,
        "mentions_pallidum": has_pall,
        "mentions_mri": has_mri,
        "caption_length": {
            "min": min(lengths) if lengths else 0,
            "median": sorted(lengths)[len(lengths) // 2] if lengths else 0,
            "max": max(lengths) if lengths else 0,
        },
    }


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def build_summary() -> dict[str, Any]:
    """Read every CSV and return the full summary dict."""
    cases = _read_csv_safe(CASES_CSV)
    dupes = _read_csv_safe(DUPLICATES_CSV)
    arrows = _read_csv_safe(ARROWS_CSV)

    root = Path(__file__).resolve().parent.parent
    raw_dataset = _read_csv_safe(root / "tigereye_dataset.csv")

    # Quality flags may live in the raw dataset or fall back to cases.csv
    quality_source = raw_dataset if not raw_dataset.empty else cases

    summary: dict[str, Any] = {
        "overview": section_overview(cases),
        "review": section_review(cases),
        "quality": section_quality(quality_source),
        "duplicates": section_duplicates(dupes),
        "arrows": section_arrows(arrows),
        "captions": section_captions(cases),
    }

    if not raw_dataset.empty:
        summary["filters"] = section_filters(raw_dataset)

    return summary


# ---------------------------------------------------------------------------
# Pretty-print
# ---------------------------------------------------------------------------

def _bar(value: int, total: int, width: int = 30) -> str:
    if total == 0:
        return ""
    filled = round(width * value / total)
    return "#" * filled + "-" * (width - filled)


def print_summary(summary: dict[str, Any]) -> None:
    """Pretty-print the summary to stdout."""
    ov = summary["overview"]
    rev = summary["review"]
    qual = summary["quality"]
    dup = summary["duplicates"]
    arr = summary["arrows"]
    filt = summary.get("filters", {})
    cap = summary["captions"]

    sep = "=" * 64
    print(sep)
    print("  TIGER EYE -- Dataset Summary")
    print(sep)

    print(f"\n  Dataset: {ov['total_images']} images across {ov['total_papers']} papers")
    print(f"  Years: {ov['year_range']}  |  Journals: {ov['journals']}")

    print(f"\n  Review progress: {rev['reviewed']}/{ov['total_images']} ({rev['pct_reviewed']})")
    bar = _bar(rev["reviewed"], ov["total_images"])
    print(f"  [{bar}] {rev['reviewed']}")
    print(f"    POSITIVE: {rev.get('positive', 0)}   NEGATIVE: {rev.get('negative', 0)}   "
          f"UNREVIEWED: {rev.get('unreviewed', 0)}")
    other_labels = {k: v for k, v in rev.get("labels", {}).items()
                    if k not in ("POSITIVE", "NEGATIVE", "UNREVIEWED")}
    if other_labels:
        for k, v in other_labels.items():
            print(f"    {k}: {v}")

    if rev.get("by_sequence"):
        print(f"\n  By MRI sequence (reviewed only):")
        for seq, cnt in sorted(rev["by_sequence"].items(), key=lambda x: -x[1]):
            print(f"    {seq:12s}: {cnt}")
    if rev.get("by_plane"):
        print(f"\n  By plane (reviewed only):")
        for plane, cnt in sorted(rev["by_plane"].items(), key=lambda x: -x[1]):
            print(f"    {plane:12s}: {cnt}")

    if qual:
        print(f"\n  Quality: {qual['flagged']} flagged ({qual['pct_flagged']}), "
              f"{qual['ok']} OK")
        if qual.get("flags"):
            for flag, cnt in sorted(qual["flags"].items(), key=lambda x: -x[1]):
                print(f"    {flag}: {cnt}")

    if dup and dup["total_pairs"] > 0:
        print(f"\n  Duplicates: {dup['total_pairs']} pairs")
        print(f"    Exact: {dup['exact']}   Near: {dup['near']}")
        if dup.get("near_distances"):
            print("    Near-match Hamming distances:")
            for dist, cnt in sorted(dup["near_distances"].items(), key=lambda x: int(x[0])):
                print(f"      d={dist}: {cnt}")

    if arr and arr["total_scanned"] > 0:
        print(f"\n  Arrows: {arr['detected']}/{arr['total_scanned']} ({arr['pct_detected']})")
        if arr.get("by_color_hue"):
            for hue, cnt in arr["by_color_hue"].items():
                print(f"    {hue}: {cnt}")
        if arr.get("confidence_bins"):
            for bin_name, cnt in arr["confidence_bins"].items():
                print(f"    {bin_name}: {cnt}")

    if filt and filt.get("reasons"):
        print(f"\n  Filtered out: {filt['filtered_out']} ({filt['pct_filtered']})")
        for reason, cnt in sorted(filt["reasons"].items(), key=lambda x: -x[1]):
            print(f"    {reason}: {cnt}")

    if cap:
        print(f"\n  Captions: {cap['with_caption']} present ({cap['pct_with_caption']}), "
              f"{cap['missing']} missing")
        print(f"    EoTT mentions: {cap['mentions_eot']}")
        print(f"    Pallidum mentions: {cap['mentions_pallidum']}")
        print(f"    MRI mentions: {cap['mentions_mri']}")
        cl = cap.get("caption_length", {})
        if cl.get("max", 0) > 0:
            print(f"    Length: min {cl['min']} / median {cl['median']} / max {cl['max']} chars")

    print(f"\n{sep}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Tiger Eye dataset summary statistics")
    ap.add_argument("--no-json", action="store_true",
                    help="print only, skip writing JSON")
    ap.add_argument("--output", default=str(REPORTS / "summary.json"),
                    help="output JSON path (default: reports/summary.json)")
    args = ap.parse_args()

    ensure_dirs()
    summary = build_summary()
    print_summary(summary)

    if not args.no_json:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(summary, indent=2, ensure_ascii=False),
            encoding="utf8",
        )
        print(f"\n  Wrote {out}")


if __name__ == "__main__":
    main()
