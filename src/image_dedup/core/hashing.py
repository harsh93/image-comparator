from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, UnidentifiedImageError
import imagehash

from ..config.models import HashingConfig
from .models import ImageHashes, ImageRecord


@dataclass(slots=True)
class ImageHashingResult:
    record: ImageRecord | None
    error: str | None = None


def _normalize_image(image: Image.Image, cfg: HashingConfig) -> Image.Image:
    if cfg.grayscale:
        image = image.convert("L")
    else:
        image = image.convert("RGB")
    image = image.resize((cfg.target_size, cfg.target_size), Image.LANCZOS)
    return image


def compute_hashes(path: Path, cfg: HashingConfig) -> ImageHashingResult:
    """
    Compute perceptual hashes for a single image.

    Returns a result containing either an ImageRecord or an error message.
    Corrupt or unsupported images are handled gracefully.
    """
    try:
        stat = path.stat()
        with Image.open(path) as img:
            normalized = _normalize_image(img, cfg)
            phash_val = imagehash.phash(normalized, hash_size=cfg.phash_bits // 8)
            dhash_val = imagehash.dhash(normalized, hash_size=cfg.dhash_bits // 8)
    except (FileNotFoundError, PermissionError, IsADirectoryError) as exc:
        return ImageHashingResult(record=None, error=str(exc))
    except (UnidentifiedImageError, OSError) as exc:
        # Corrupt or unsupported image
        return ImageHashingResult(record=None, error=f"Unusable image: {exc}")

    width, height = normalized.size
    phash_int = int(str(phash_val), 16)
    dhash_int = int(str(dhash_val), 16)
    record = ImageRecord(
        path=path,
        size_bytes=stat.st_size,
        width=width,
        height=height,
        hashes=ImageHashes(phash_int, dhash_int),
    )
    return ImageHashingResult(record=record)


def compute_hashes_bulk(
    paths: Iterable[Path],
    cfg: HashingConfig,
) -> list[ImageHashingResult]:
    """Compute hashes for a collection of image paths sequentially."""
    return [compute_hashes(p, cfg) for p in paths]

