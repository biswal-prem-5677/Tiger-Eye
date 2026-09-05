"""Filesystem layout. One place that knows where anything lives."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Paths:
    root: Path
    raw: Path
    interim: Path
    processed: Path
    splits: Path
    external: Path
    metadata: Path
    masks: Path
    annotations: Path
    results: Path

    @classmethod
    def from_config(cls, cfg: dict[str, Any]) -> Paths:
        p = cfg.get("paths", {})
        root = Path(p.get("root", ".")).resolve()

        def sub(key: str, default: str) -> Path:
            return (root / p.get(key, default)).resolve()

        return cls(
            root=root,
            raw=sub("raw", "data/00_raw"),
            interim=sub("interim", "data/01_interim"),
            processed=sub("processed", "data/02_processed"),
            splits=sub("splits", "data/03_splits"),
            external=sub("external", "data/external"),
            metadata=sub("metadata", "metadata"),
            masks=sub("masks", "masks"),
            annotations=sub("annotations", "annotations"),
            results=sub("results", "results"),
        )

    # --- canonical file locations -------------------------------------------------

    @property
    def cases_csv(self) -> Path:
        return self.metadata / "cases.csv"

    @property
    def images_csv(self) -> Path:
        return self.metadata / "images.csv"

    @property
    def licences_csv(self) -> Path:
        return self.metadata / "licences.csv"

    @property
    def scanner_csv(self) -> Path:
        return self.metadata / "scanner.csv"

    @property
    def sites_csv(self) -> Path:
        return self.metadata / "sites.csv"

    @property
    def annotations_csv(self) -> Path:
        return self.metadata / "annotations.csv"

    @property
    def qc_csv(self) -> Path:
        return self.metadata / "qc.csv"

    @property
    def duplicates_csv(self) -> Path:
        return self.metadata / "duplicates.csv"

    @property
    def provenance_jsonl(self) -> Path:
        return self.metadata / "provenance.jsonl"

    @property
    def external_seal(self) -> Path:
        """Sealed manifest of the locked external test set. Opening it is a logged event."""
        return self.splits / "external_locked.json"

    def run_dir(self, run_id: str) -> Path:
        return self.results / "checkpoints" / run_id

    def predictions(self, run_id: str, fold: int | str = "all") -> Path:
        return self.results / "predictions" / f"{run_id}__fold{fold}.parquet"

    def table(self, name: str) -> Path:
        return self.results / "tables" / f"{name}.csv"

    def figure(self, name: str, ext: str = "pdf") -> Path:
        return self.results / "figures" / f"{name}.{ext}"

    def ensure(self) -> Paths:
        """Create every directory that should exist. Safe to call repeatedly."""
        for d in (
            self.raw, self.interim, self.processed, self.splits, self.external,
            self.metadata, self.masks, self.annotations, self.results,
            self.results / "tables", self.results / "figures",
            self.results / "logs", self.results / "checkpoints",
            self.results / "predictions",
        ):
            d.mkdir(parents=True, exist_ok=True)
        return self
