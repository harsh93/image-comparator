from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Iterable

from ..config.loader import load_config
from ..config.models import AppConfig
from ..core.clusterer import build_duplicate_clusters
from ..core.models import ImageRecord
from ..core.ssim_validator import compute_ssim
from ..infrastructure.deletion_manager import apply_deletions, rollback
from ..infrastructure.filesystem_scanner import scan_for_images
from ..infrastructure.logging_config import configure_logging
from ..infrastructure.multiprocessing_executor import compute_hashes_parallel
from ..infrastructure.report_writer import write_csv_report, write_json_report

LOGGER = logging.getLogger(__name__)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="image-dedup",
        description="Local, offline image deduplication tool.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        required=True,
        help="Path to YAML configuration file.",
    )
    parser.add_argument(
        "--rollback",
        action="store_true",
        help="Rollback the last trash operation instead of scanning.",
    )
    return parser.parse_args()


def _run_rollback(app_cfg: AppConfig) -> None:
    LOGGER.info("Starting rollback operation.")
    rollback(app_cfg.deletion)
    LOGGER.info("Rollback completed.")


def _scan_and_dedup(app_cfg: AppConfig) -> None:
    LOGGER.info("Starting scan.", extra={"roots": [str(r) for r in app_cfg.roots]})
    image_paths = list(scan_for_images(app_cfg.roots, app_cfg.include_extensions))
    LOGGER.info("Discovered images.", extra={"count": len(image_paths)})

    # Hashing with (optional) multiprocessing
    results = list(
        compute_hashes_parallel(
            image_paths,
            hashing_cfg=app_cfg.hashing,
            mp_cfg=app_cfg.multiprocessing,
        )
    )

    images: list[ImageRecord] = []
    error_count = 0
    for res in results:
        if res.record is not None:
            images.append(res.record)
        elif res.error:
            error_count += 1
            LOGGER.warning("Failed to hash image.", extra={"error": res.error})

    LOGGER.info(
        "Hashing finished.",
        extra={"ok": len(images), "errors": error_count},
    )

    # Build clusters based on hashes
    clusters = build_duplicate_clusters(images, app_cfg.thresholds)
    LOGGER.info(
        "Clusters built.",
        extra={"cluster_count": len(clusters)},
    )

    # Optionally refine with SSIM (accuracy prioritized)
    if app_cfg.ssim.enabled:
        LOGGER.info("Running SSIM validation for clusters.")
        validated_clusters = []
        for cluster in clusters:
            if len(cluster.members) < 2:
                continue
            canonical = cluster.members[0]
            kept_members = [canonical]
            for member in cluster.members[1:]:
                score = compute_ssim(canonical.path, member.path, app_cfg.ssim)
                if score is None:
                    continue
                if score >= app_cfg.ssim.threshold:
                    kept_members.append(member)
            if len(kept_members) > 1:
                cluster.members = kept_members
                validated_clusters.append(cluster)
        clusters = validated_clusters
        LOGGER.info(
            "SSIM validation complete.",
            extra={"cluster_count": len(clusters)},
        )

    # Reporting
    json_path = write_json_report(clusters, app_cfg.report_dir)
    csv_path = write_csv_report(clusters, app_cfg.report_dir)
    LOGGER.info(
        "Reports written.",
        extra={"json": str(json_path), "csv": str(csv_path)},
    )

    # Deletion / trash handling
    rollback_entries = apply_deletions(clusters, app_cfg.deletion)
    LOGGER.info(
        "Deletion phase completed.",
        extra={
            "mode": app_cfg.deletion.mode,
            "affected_files": len(rollback_entries),
        },
    )


def main(argv: Iterable[str] | None = None) -> None:
    """CLI entrypoint for the image deduplication application."""
    args = _parse_args()
    app_cfg = load_config(args.config)
    configure_logging(app_cfg.logging)

    LOGGER.info("Configuration loaded.", extra={"config_path": str(args.config)})

    if args.rollback:
        _run_rollback(app_cfg)
        return

    _scan_and_dedup(app_cfg)


if __name__ == "__main__":
    main()

