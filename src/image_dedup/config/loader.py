from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .models import AppConfig, DeletionConfig, HashingConfig, LoggingConfig, MultiprocessingConfig, SsimConfig, ThresholdsConfig


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError("Configuration root must be a mapping.")
    return data


def _load_section(mapping: dict[str, Any], key: str, model_type: type[Any]) -> Any:
    section = mapping.get(key, {}) or {}
    if not isinstance(section, dict):
        raise ValueError(f"Section {key} must be a mapping.")
    return model_type(**section)


def load_config(path: Path) -> AppConfig:
    """Load application configuration from a YAML file."""
    raw = _load_yaml(path)

    roots = [Path(p) for p in raw.get("roots", ["."])]
    include_extensions = [e.lower() for e in raw.get("include_extensions", [])] or [
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
        ".bmp",
        ".tiff",
    ]

    hashing = _load_section(raw, "hashing", HashingConfig)
    ssim = _load_section(raw, "ssim", SsimConfig)
    deletion = _load_section(raw, "deletion", DeletionConfig)
    logging_cfg = _load_section(raw, "logging", LoggingConfig)
    mp_cfg = _load_section(raw, "multiprocessing", MultiprocessingConfig)
    thresholds = _load_section(raw, "thresholds", ThresholdsConfig)

    report_dir = Path(raw.get("report_dir", "reports"))

    # Ensure coherence between SsimConfig and ThresholdsConfig
    if thresholds.ssim_threshold != ssim.threshold:
        thresholds.ssim_threshold = ssim.threshold

    return AppConfig(
        roots=roots,
        include_extensions=include_extensions,
        hashing=hashing,
        ssim=ssim,
        deletion=deletion,
        logging=logging_cfg,
        multiprocessing=mp_cfg,
        thresholds=thresholds,
        report_dir=report_dir,
    )

