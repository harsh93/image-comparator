from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal


DeletionMode = Literal["dry_run", "trash", "delete"]


@dataclass(slots=True)
class HashingConfig:
    """Configuration for perceptual hashing and image normalization."""

    target_size: int = 256
    grayscale: bool = True
    phash_bits: int = 64
    dhash_bits: int = 64
    max_hamming_distance: int = 8


@dataclass(slots=True)
class SsimConfig:
    """Configuration for SSIM-based validation."""

    enabled: bool = True
    threshold: float = 0.95


@dataclass(slots=True)
class DeletionConfig:
    """Configuration for deletion behavior."""

    mode: DeletionMode = "dry_run"
    trash_dir: Path = Path(".image_dedup_trash")
    rollback_manifest: Path = Path(".image_dedup_rollback.json")


@dataclass(slots=True)
class LoggingConfig:
    """Configuration for structured logging."""

    level: str = "INFO"
    json: bool = True


@dataclass(slots=True)
class MultiprocessingConfig:
    """Configuration for multiprocessing behavior."""

    enabled: bool = True
    workers: int | None = None


@dataclass(slots=True)
class ThresholdsConfig:
    """High-level thresholds for duplicate classification."""

    strict_phash_distance: int = 4
    relaxed_phash_distance: int = 8
    ssim_threshold: float = 0.95


@dataclass(slots=True)
class AppConfig:
    """Top-level configuration loaded from YAML."""

    roots: list[Path] = field(default_factory=lambda: [Path(".")])
    include_extensions: list[str] = field(
        default_factory=lambda: [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"]
    )
    hashing: HashingConfig = field(default_factory=HashingConfig)
    ssim: SsimConfig = field(default_factory=SsimConfig)
    deletion: DeletionConfig = field(default_factory=DeletionConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    multiprocessing: MultiprocessingConfig = field(default_factory=MultiprocessingConfig)
    thresholds: ThresholdsConfig = field(default_factory=ThresholdsConfig)
    report_dir: Path = Path("reports")

