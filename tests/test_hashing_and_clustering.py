from __future__ import annotations

from pathlib import Path

from PIL import Image

from image_dedup.config.models import AppConfig, HashingConfig, ThresholdsConfig
from image_dedup.core.clusterer import build_duplicate_clusters
from image_dedup.core.hashing import compute_hashes


def _make_image(path: Path, color: int) -> None:
    img = Image.new("L", (256, 256), color=color)
    img.save(path)


def test_hashing_and_clustering_tmpdir(tmp_path: Path) -> None:
    img1 = tmp_path / "a.png"
    img2 = tmp_path / "b.png"
    img3 = tmp_path / "c.png"

    _make_image(img1, 128)
    _make_image(img2, 128)
    _make_image(img3, 10)

    hashing_cfg = HashingConfig()
    r1 = compute_hashes(img1, hashing_cfg).record
    r2 = compute_hashes(img2, hashing_cfg).record
    r3 = compute_hashes(img3, hashing_cfg).record

    assert r1 is not None and r2 is not None and r3 is not None

    thresholds = ThresholdsConfig(strict_phash_distance=0, relaxed_phash_distance=8, ssim_threshold=0.95)
    clusters = build_duplicate_clusters([r1, r2, r3], thresholds)

    # Expect one cluster containing the two identical images
    assert len(clusters) == 1
    members_paths = sorted(str(m.path) for m in clusters[0].members)
    assert members_paths == [str(img1), str(img2)]


def test_app_config_defaults() -> None:
    cfg = AppConfig()
    assert cfg.hashing.target_size == 256
    assert cfg.ssim.threshold == cfg.thresholds.ssim_threshold

