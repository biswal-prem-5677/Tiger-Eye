"""Configuration loading with deterministic hashing.

Deliberately dependency-light: uses PyYAML only, so the schema/acquisition/stats layers
work on a laptop without the deep-learning extras. If `omegaconf` is installed we use it
for ``${oc.env:VAR,default}`` interpolation; otherwise a small resolver handles that one
pattern, which is the only interpolation the configs use.

The config hash is the project's comparability contract: two runs may only be compared
if their resolved-config hashes differ solely in keys listed in ``COMPARABLE_FREE_KEYS``.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

_ENV_PATTERN = re.compile(r"^\$\{oc\.env:([A-Za-z_][A-Za-z0-9_]*)(?:,([^}]*))?\}$")

# Keys that may differ between two runs that are still considered "the same experiment".
COMPARABLE_FREE_KEYS = frozenset(
    {"project.seed", "experiment.seeds", "logging.backend", "data.num_workers"}
)


class ConfigError(ValueError):
    """Raised when a configuration is malformed or violates a project invariant."""


def _resolve_env(value: Any) -> Any:
    if isinstance(value, str):
        m = _ENV_PATTERN.match(value.strip())
        if m:
            var, default = m.group(1), m.group(2)
            raw = os.environ.get(var)
            if raw is not None:
                return raw
            if default is None or default.strip() in {"null", "None", ""}:
                return None
            return default.strip()
        return value
    if isinstance(value, dict):
        return {k: _resolve_env(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env(v) for v in value]
    return value


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for key, val in override.items():
        if key in out and isinstance(out[key], dict) and isinstance(val, dict):
            out[key] = _deep_merge(out[key], val)
        else:
            out[key] = val
    return out


def load_config(path: str | Path, overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load a YAML config, following a single-level ``defaults: <file>`` chain.

    Args:
        path: config file, e.g. ``configs/experiment/rapnet.yaml``.
        overrides: dotted-key overrides, e.g. ``{"train.lr": 1e-4}``.
    """
    path = Path(path)
    if not path.exists():
        raise ConfigError(f"config not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}

    parent = cfg.pop("defaults", None)
    if parent:
        parent_path = (path.parent / parent) if not Path(parent).is_absolute() else Path(parent)
        if not parent_path.exists():  # configs reference base.yaml from the repo root
            parent_path = Path(parent)
        cfg = _deep_merge(load_config(parent_path), cfg)

    cfg = _resolve_env(cfg)

    for dotted, value in (overrides or {}).items():
        set_dotted(cfg, dotted, value)

    validate_config(cfg)
    return cfg


def get_dotted(cfg: dict[str, Any], dotted: str, default: Any = None) -> Any:
    node: Any = cfg
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


def set_dotted(cfg: dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    node = cfg
    for part in parts[:-1]:
        node = node.setdefault(part, {})
        if not isinstance(node, dict):
            raise ConfigError(f"cannot set {dotted}: {part} is not a mapping")
    node[parts[-1]] = value


def validate_config(cfg: dict[str, Any]) -> None:
    """Enforce project invariants that must never be silently violated."""
    if get_dotted(cfg, "project.research_use_only") is False:
        raise ConfigError(
            "project.research_use_only must remain true; this codebase makes no clinical claim"
        )
    if get_dotted(cfg, "acquisition.radiopaedia.allow_html_crawl") is True:
        raise ConfigError(
            "acquisition.radiopaedia.allow_html_crawl must be false: bulk HTML scraping is "
            "prohibited by Radiopaedia's terms of use (see docs/11_ethics_licensing_governance.md)"
        )
    group_keys = get_dotted(cfg, "data.group_keys", [])
    if group_keys and "patient_uid" not in group_keys:
        raise ConfigError("data.group_keys must include 'patient_uid' or splits will leak")
    alpha = get_dotted(cfg, "eval.conformal.alpha")
    if alpha is not None and not 0.0 < float(alpha) < 1.0:
        raise ConfigError("eval.conformal.alpha must be in (0, 1)")


def config_hash(cfg: dict[str, Any], ignore: frozenset[str] = COMPARABLE_FREE_KEYS) -> str:
    """Stable 16-hex-char hash of the resolved config, excluding non-comparability keys."""
    reduced = json.loads(json.dumps(cfg, sort_keys=True, default=str))
    for dotted in ignore:
        parts = dotted.split(".")
        node = reduced
        for part in parts[:-1]:
            node = node.get(part) if isinstance(node, dict) else None
            if node is None:
                break
        if isinstance(node, dict):
            node.pop(parts[-1], None)
    blob = json.dumps(reduced, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


@dataclass(frozen=True)
class RunId:
    """Identifies a run by (experiment name, config hash, seed). Used in every artifact name."""

    experiment: str
    cfg_hash: str
    seed: int

    def __str__(self) -> str:  # noqa: D105
        return f"{self.experiment}__{self.cfg_hash}__seed{self.seed}"

    @classmethod
    def from_config(cls, cfg: dict[str, Any], seed: int | None = None) -> RunId:
        name = get_dotted(cfg, "experiment.name") or get_dotted(cfg, "project.name", "run")
        s = seed if seed is not None else int(get_dotted(cfg, "project.seed", 0))
        return cls(experiment=str(name), cfg_hash=config_hash(cfg), seed=s)
