from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(slots=True, frozen=True)
class ImageHashes:
    """Perceptual hashes associated with an image."""

    phash: int
    dhash: int


@dataclass(slots=True, frozen=True)
class ImageRecord:
    """Represents a normalized image and its hashes."""

    path: Path
    size_bytes: int
    width: int
    height: int
    hashes: ImageHashes


@dataclass(slots=True)
class DuplicatePair:
    """Pairwise near-duplicate relationship between two images."""

    reference: ImageRecord
    candidate: ImageRecord
    phash_distance: int
    dhash_distance: int
    ssim: float | None = None


@dataclass(slots=True)
class DuplicateCluster:
    """Cluster of mutually near-duplicate images."""

    id: int
    members: list[ImageRecord]

    def to_dict(self) -> dict[str, Any]:
        return {
            "cluster_id": self.id,
            "members": [
                {
                    "path": str(m.path),
                    "size_bytes": m.size_bytes,
                    "width": m.width,
                    "height": m.height,
                    "phash": int(m.hashes.phash),
                    "dhash": int(m.hashes.dhash),
                }
                for m in self.members
            ],
        }

