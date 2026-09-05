"""Metadata table definitions and the empty-table constructors.

The tables in ``metadata/`` are the project's single source of truth (docs/03). This module
defines their columns and dtypes once; ``validate.py`` enforces the invariants.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from .enums import (
    AnnotationBurnType,
    Diagnosis,
    DiagnosisCertainty,
    EotGrade,
    LabelSource,
    Pank2Status,
    Plane,
    QCFlag,
    Regime,
    Sequence,
    Sex,
    SliceLevel,
    Source,
    SplitRole,
    Structure,
    TernaryLabel,
)


@dataclass(frozen=True)
class ColumnSpec:
    name: str
    dtype: str                       # pandas dtype string
    required: bool = True
    enum: type | None = None         # StrEnum subclass, if categorical
    nullable: bool = False
    description: str = ""


@dataclass(frozen=True)
class TableSpec:
    name: str
    filename: str
    primary_key: str
    columns: list[ColumnSpec] = field(default_factory=list)

    @property
    def column_names(self) -> list[str]:
        return [c.name for c in self.columns]

    def empty(self) -> pd.DataFrame:
        """An empty DataFrame with the right columns and dtypes."""
        df = pd.DataFrame({c.name: pd.Series(dtype=c.dtype) for c in self.columns})
        return df

    def spec_for(self, column: str) -> ColumnSpec | None:
        for c in self.columns:
            if c.name == column:
                return c
        return None


def _c(name: str, dtype: str = "string", **kw: Any) -> ColumnSpec:
    return ColumnSpec(name=name, dtype=dtype, **kw)


CASES = TableSpec(
    name="cases",
    filename="cases.csv",
    primary_key="patient_uid",
    columns=[
        _c("patient_uid", description="grouping key for every split; 12 lowercase hex chars"),
        _c("source", enum=Source),
        _c("source_id"),
        _c("regime", enum=Regime),
        _c("site_id", description="pseudonymized; PUB-<journal> for figure regime"),
        _c("diagnosis", enum=Diagnosis),
        _c("diagnosis_certainty", enum=DiagnosisCertainty),
        _c("pank2_status", enum=Pank2Status),
        _c("age_years", "Float64", nullable=True),
        _c("age_min", "Float64", nullable=True),
        _c("age_max", "Float64", nullable=True),
        _c("sex", enum=Sex),
        _c("age_at_onset", "Float64", nullable=True),
        _c("disease_duration_y", "Float64", nullable=True),
        _c("clinical_score_type", required=False, nullable=True),
        _c("clinical_score_value", "Float64", required=False, nullable=True),
        _c("n_images", "Int64", nullable=True),
        _c("notes", required=False, nullable=True),
    ],
)

IMAGES = TableSpec(
    name="images",
    filename="images.csv",
    primary_key="image_uid",
    columns=[
        _c("image_uid", description="sha256[:16] of the original file bytes"),
        _c("patient_uid"),
        _c("article_id", nullable=True, description="second grouping key: PMCID / DOI slug"),
        _c("file_path"),
        _c("file_sha256"),
        _c("parent_image_uid", required=False, nullable=True),
        _c("panel_label", required=False, nullable=True),
        _c("modality", required=False, nullable=True),
        _c("sequence", enum=Sequence),
        _c("sequence_source", enum=LabelSource, required=False, nullable=True),
        _c("plane", enum=Plane),
        _c("slice_level", enum=SliceLevel),
        _c("width_px", "Int64", nullable=True),
        _c("height_px", "Int64", nullable=True),
        _c("bit_depth", "Int64", required=False, nullable=True),
        _c("pixel_spacing_mm", "Float64", required=False, nullable=True),
        _c("slice_thickness_mm", "Float64", required=False, nullable=True),
        _c("is_volume", "boolean", required=False, nullable=True),
        _c("sign_present", enum=TernaryLabel, description="LABEL A: the sign, not the disease"),
        _c("sign_left", enum=TernaryLabel, required=False, nullable=True),
        _c("sign_right", enum=TernaryLabel, required=False, nullable=True),
        _c("eot_grade", enum=EotGrade, required=False, nullable=True),
        _c("sign_confidence", "Int64", required=False, nullable=True),
        _c("disease_label", enum=Diagnosis, description="LABEL B"),
        _c("label_source", enum=LabelSource),
        _c("annotation_burn", "boolean", nullable=True),
        _c("annotation_burn_type", required=False, nullable=True, description="|-joined set"),
        _c("has_gp_mask", "boolean", required=False, nullable=True),
        _c("has_bbox", "boolean", required=False, nullable=True),
        _c("qc_pass", "boolean", nullable=True),
        _c("qc_flags", required=False, nullable=True, description="|-joined set"),
        _c("regime", enum=Regime),
        _c("split_role", enum=SplitRole),
        _c("redistributable", "boolean", nullable=True),
        _c("licence"),
        _c("attribution", nullable=True),
        _c("source_url", nullable=True),
        _c("accessed_utc", nullable=True),
    ],
)

SCANNER = TableSpec(
    name="scanner",
    filename="scanner.csv",
    primary_key="image_uid",
    columns=[
        _c("image_uid"),
        _c("manufacturer", nullable=True),
        _c("model", nullable=True),
        _c("field_strength_t", "Float64", nullable=True),
        _c("tr_ms", "Float64", nullable=True),
        _c("te_ms", "Float64", nullable=True),
        _c("ti_ms", "Float64", nullable=True),
        _c("flip_angle", "Float64", nullable=True),
        _c("echo_train_length", "Int64", nullable=True),
        _c("acquisition_matrix", nullable=True),
        _c("pixel_bandwidth", "Float64", nullable=True),
        _c("coil", nullable=True),
        _c("software_version", nullable=True),
        _c("scan_date_shifted", nullable=True, description="per-patient random offset applied"),
        _c("protocol_name", nullable=True),
    ],
)

SITES = TableSpec(
    name="sites",
    filename="sites.csv",
    primary_key="site_id",
    columns=[
        _c("site_id"),
        _c("country", nullable=True),
        _c("institution_type", nullable=True),
        _c("n_patients", "Int64", nullable=True),
        _c("n_images", "Int64", nullable=True),
        _c("scanners", nullable=True),
        _c("dua_reference", nullable=True),
        _c("contact_role", nullable=True),
        _c("ethics_approval_id", nullable=True),
        _c("data_received_utc", nullable=True),
    ],
)

LICENCES = TableSpec(
    name="licences",
    filename="licences.csv",
    primary_key="image_uid",
    columns=[
        _c("image_uid"),
        _c("licence"),
        _c("licence_url", nullable=True),
        _c("attribution", nullable=True),
        _c("copyright_holder", nullable=True),
        _c("redistributable", "boolean"),
        _c("evidence_url", nullable=True),
        _c("checked_by", nullable=True),
        _c("checked_utc", nullable=True),
    ],
)

ANNOTATIONS = TableSpec(
    name="annotations",
    filename="annotations.csv",
    primary_key="annotation_uid",
    columns=[
        _c("annotation_uid"),
        _c("image_uid"),
        _c("rater_id"),
        _c("rater_experience_y", "Float64", nullable=True),
        _c("created_utc"),
        _c("tool", nullable=True),
        _c("type", description="mask | bbox | point | label"),
        _c("structure", enum=Structure, nullable=True),
        _c("path_or_geometry", nullable=True),
        _c("tiger_index", "Float64", nullable=True),
        _c("notes", nullable=True),
        _c("time_spent_s", "Float64", nullable=True),
    ],
)

QC = TableSpec(
    name="qc",
    filename="qc.csv",
    primary_key="image_uid",
    columns=[
        _c("image_uid"),
        _c("laplacian_var", "Float64", nullable=True),
        _c("jpeg_quality_est", "Float64", nullable=True),
        _c("is_grayscale", "boolean", nullable=True),
        _c("min_side_px", "Int64", nullable=True),
        _c("brain_fraction", "Float64", nullable=True),
        _c("qc_pass", "boolean"),
        _c("qc_flags", nullable=True),
        _c("checked_by", nullable=True),
        _c("checked_utc", nullable=True),
    ],
)

ALL_TABLES: dict[str, TableSpec] = {
    t.name: t for t in (CASES, IMAGES, SCANNER, SITES, LICENCES, ANNOTATIONS, QC)
}

#: Values used to encode a set-valued column in CSV.
SET_SEPARATOR = "|"


def encode_set(values: list[str] | set[str] | None) -> str:
    if not values:
        return AnnotationBurnType.NONE.value if values is not None else ""
    return SET_SEPARATOR.join(sorted(set(values)))


def decode_set(value: object) -> set[str]:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return set()
    text = str(value).strip()
    if not text or text in {"none", "nan", "<NA>"}:
        return set()
    return {p for p in text.split(SET_SEPARATOR) if p}


def content_uid(data: bytes, length: int = 16) -> str:
    """Content-addressed identifier used for ``image_uid``."""
    return hashlib.sha256(data).hexdigest()[:length]


def patient_uid_from(source: str, source_id: str, extra: str = "") -> str:
    """Deterministic 12-char patient uid.

    Deliberately derived from stable source identifiers so that re-running acquisition
    produces identical uids, while still being opaque enough not to leak identifiers.
    Cross-paper duplicate patients are merged manually afterwards (docs/02 §5).
    """
    blob = f"{source}|{source_id}|{extra}".encode()
    return hashlib.sha256(blob).hexdigest()[:12]


def write_table(df: pd.DataFrame, spec: TableSpec, metadata_dir: Path) -> Path:
    """Write a table as CSV (authoritative) and Parquet (fast path)."""
    metadata_dir.mkdir(parents=True, exist_ok=True)
    csv_path = metadata_dir / spec.filename
    ordered = df.reindex(columns=spec.column_names)
    ordered.to_csv(csv_path, index=False, encoding="utf-8")
    try:
        ordered.to_parquet(csv_path.with_suffix(".parquet"), index=False)
    except Exception:  # pyarrow optional at runtime; CSV remains authoritative
        pass
    return csv_path


def read_table(spec: TableSpec, metadata_dir: Path) -> pd.DataFrame:
    csv_path = metadata_dir / spec.filename
    if not csv_path.exists():
        return spec.empty()
    dtypes = {c.name: c.dtype for c in spec.columns if c.dtype == "string"}
    df = pd.read_csv(csv_path, dtype=dtypes, keep_default_na=True)
    for col in spec.columns:
        if col.name in df.columns and col.dtype not in {"string", "object"}:
            try:
                df[col.name] = df[col.name].astype(col.dtype)
            except (TypeError, ValueError):
                pass  # validation will report it precisely
    return df


def init_all_tables(metadata_dir: Path) -> dict[str, Path]:
    """Create empty, schema-correct tables. Never overwrites an existing file."""
    written: dict[str, Path] = {}
    for name, spec in ALL_TABLES.items():
        target = metadata_dir / spec.filename
        if target.exists():
            written[name] = target
            continue
        written[name] = write_table(spec.empty(), spec, metadata_dir)
    return written
