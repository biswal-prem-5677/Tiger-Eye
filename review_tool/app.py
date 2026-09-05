"""Streamlit-based review tool for labeling Tiger Eye images.

Classify each harvested figure as POSITIVE (Eye-of-the-Tiger sign) or NEGATIVE,
assign MRI sequence, plane, and flag annotation arrows. Labels are written
directly to metadata/cases.csv, so they survive re-runs of seed_cases.py.

Run with:
    streamlit run review_tool/app.py
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT))
from paths import (  # noqa: E402
    CASES_CSV,
    RAW,
    ensure_dirs,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LABELS = ["UNREVIEWED", "POSITIVE", "NEGATIVE", "DUPLICATE", "UNCERTAIN"]
SEQUENCES = ["UNKNOWN", "T1", "T2", "T2STAR", "FLAIR", "SWI", "QSM", "DWI", "CT"]
PLANES = ["UNKNOWN", "AXIAL", "CORONAL", "SAGITTAL"]
ARROW_OPTS = ["UNKNOWN", "TRUE", "FALSE"]
REVIEW_FILTERS = ["ALL", "UNREVIEWED", "POSITIVE", "NEGATIVE", "DUPLICATE", "UNCERTAIN"]


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

@st.cache_data
def load_cases() -> pd.DataFrame:
    if not CASES_CSV.exists():
        st.error(f"Dataset not found: {CASES_CSV}\nRun `python scripts/seed_cases.py` first.")
        st.stop()
    df = pd.read_csv(CASES_CSV, dtype=str, keep_default_na=False)
    df.fillna("", inplace=True)
    return df


def save_row(df: pd.DataFrame, row_idx: int, updates: dict) -> None:
    for col, val in updates.items():
        if col in df.columns:
            df.at[row_idx, col] = val
    df.to_csv(CASES_CSV, index=False, encoding="utf8")


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

def sidebar(df: pd.DataFrame) -> dict:
    st.sidebar.title("Tiger Eye Reviewer")

    reviewed = (df["label"] != "UNREVIEWED").sum()
    positives = (df["label"] == "POSITIVE").sum()
    negatives = (df["label"] == "NEGATIVE").sum()
    st.sidebar.metric("Reviewed", f"{reviewed} / {len(df)}")
    st.sidebar.metric("Positive / Negative", f"{positives} / {negatives}")

    st.sidebar.subheader("Queue")
    filter_choice = st.sidebar.selectbox("Show", REVIEW_FILTERS, index=1)
    if filter_choice == "ALL":
        view = df.copy()
    elif filter_choice == "UNREVIEWED":
        view = df[df["label"] == "UNREVIEWED"].copy()
    else:
        view = df[df["label"] == filter_choice].copy()

    sort_col = st.sidebar.selectbox(
        "Sort by",
        ["image_id", "has_arrow", "quality_ok", "year", "paper_title"],
        index=0,
    )
    if sort_col in view.columns:
        view = view.sort_values(sort_col).reset_index(drop=True)

    return {"filter": filter_choice, "view": view}


def label_form(row: pd.Series, idx: int) -> dict:
    updates: dict = {}
    col1, col2, col3 = st.columns(3)

    with col1:
        label = st.selectbox(
            "Label",
            LABELS,
            index=LABELS.index(row["label"]) if row["label"] in LABELS else 0,
            key=f"label_{idx}",
        )
        if label != row["label"]:
            updates["label"] = label

    with col2:
        seq = st.selectbox(
            "Sequence",
            SEQUENCES,
            index=SEQUENCES.index(row["sequence"]) if row["sequence"] in SEQUENCES else 0,
            key=f"seq_{idx}",
        )
        if seq != row["sequence"]:
            updates["sequence"] = seq

    with col3:
        plane = st.selectbox(
            "Plane",
            PLANES,
            index=PLANES.index(row["plane"]) if row["plane"] in PLANES else 0,
            key=f"plane_{idx}",
        )
        if plane != row["plane"]:
            updates["plane"] = plane

    col4, col5 = st.columns(2)
    with col4:
        arrow = st.selectbox(
            "Arrow",
            ARROW_OPTS,
            index=ARROW_OPTS.index(row["has_arrow"])
            if str(row.get("has_arrow", "UNKNOWN")) in ARROW_OPTS
            else 0,
            key=f"arrow_{idx}",
        )
        if arrow != row.get("has_arrow", "UNKNOWN"):
            updates["has_arrow"] = arrow

    with col5:
        notes = st.text_area("Notes", value=row.get("notes", ""), key=f"notes_{idx}", height=68)
        if notes != row.get("notes", ""):
            updates["notes"] = notes

    return updates


def main() -> None:
    st.set_page_config(page_title="Tiger Eye Reviewer", layout="wide")
    ensure_dirs()

    df = load_cases()
    ctx = sidebar(df)
    view = ctx["view"]

    st.title("Tiger Eye — Image Labeling Tool")
    st.caption(
        "Classify figures as POSITIVE / NEGATIVE for the Eye-of-the-Tiger sign. "
        "Labels are saved to metadata/cases.csv."
    )

    # Navigation
    if len(view) == 0:
        st.info("No images match the current filter.")
        return

    key = "current_review_pos"
    if key not in st.session_state:
        st.session_state[key] = 0
    st.session_state[key] = min(st.session_state[key], len(view) - 1)

    previous_col, next_col, jump_col = st.columns([1, 1, 3])
    with previous_col:
        if st.button("Previous"):
            st.session_state[key] = max(st.session_state[key] - 1, 0)
    with next_col:
        if st.button("Next"):
            st.session_state[key] = min(st.session_state[key] + 1, len(view) - 1)
    with jump_col:
        target_id = st.text_input("Go to image_id (e.g. PMC10149840_001)").strip()
        if target_id:
            mask = view["image_id"] == target_id
            if mask.any():
                st.session_state[key] = int(mask.idxmax())
            else:
                st.warning(f"'{target_id}' not in current view.")

    current_pos = st.session_state[key]
    row = view.iloc[current_pos]

    # Image + metadata side by side
    img_path = PROJECT_ROOT / row["path"]
    img_col, meta_col = st.columns([3, 2])

    with img_col:
        if img_path.exists():
            st.image(
                str(img_path),
                caption=f"{row['image_id']} — {row['fig_label']}",
                use_container_width=True,
            )
        else:
            st.error(f"Image not found: {img_path}")

    with meta_col:
        st.subheader("Metadata")
        st.write(f"**Paper:** {row['paper_title'][:80]}...")
        st.write(f"**Journal:** {row['journal']}  |  **Year:** {row['year']}")
        st.write(f"**Licence:** {row['licence']}")
        st.write(f"**Size:** {row['width']} x {row['height']}  ({row['megapixels']} MP)")
        st.write(f"**Format:** {row['file_format']}  |  **Grayscale:** {row['is_grayscale']}")
        st.write(f"**File:** {row['file_kb']} KB")

        st.divider()
        caption = row["caption"] if row["caption"] != "UNKNOWN" else ""
        if caption:
            st.caption("**Caption:**")
            st.text(caption[:600])
        else:
            st.caption("No caption available.")

    st.divider()

    # Labeling form
    with st.form(f"label_form_{row['image_id']}", clear_on_submit=False):
        updates = label_form(row, current_pos)
        submitted = st.form_submit_button("Save", type="primary")
        if submitted and updates:
            master = df[df["image_id"] == row["image_id"]]
            if not master.empty:
                master_idx = master.index[0]
                reviewed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                save_row(df, master_idx, {**updates, "reviewed_at": reviewed_at})
                st.success(f"Saved labels for {row['image_id']}")
                st.cache_data.clear()
            else:
                st.error("Could not find row in master CSV.")


if __name__ == "__main__":
    main()
