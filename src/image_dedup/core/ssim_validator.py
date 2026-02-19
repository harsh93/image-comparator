from __future__ import annotations

from pathlib import Path

from PIL import Image, UnidentifiedImageError
import numpy as np
from skimage.metrics import structural_similarity as ssim

from ..config.models import SsimConfig


def _load_grayscale(path: Path, size: int) -> np.ndarray:
    with Image.open(path) as img:
        img = img.convert("L")
        img = img.resize((size, size), Image.LANCZOS)
        arr: np.ndarray = np.asarray(img, dtype=np.float32) / 255.0
    return arr


def compute_ssim(
    path_a: Path,
    path_b: Path,
    cfg: SsimConfig,
    size: int = 256,
) -> float | None:
    """
    Compute SSIM between two image paths.

    Returns None if either image cannot be loaded, ensuring graceful handling
    of corrupt inputs.
    """
    if not cfg.enabled:
        return None

    try:
        a = _load_grayscale(path_a, size)
        b = _load_grayscale(path_b, size)
    except (FileNotFoundError, PermissionError, IsADirectoryError, UnidentifiedImageError, OSError):
        return None

    value, _ = ssim(a, b, full=True, data_range=1.0)
    return float(value)

