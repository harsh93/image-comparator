from __future__ import annotations

from collections import defaultdict
from typing import Iterable, List

from ..config.models import ThresholdsConfig
from .models import DuplicateCluster, ImageRecord


def _hamming_distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def build_duplicate_clusters(
    images: Iterable[ImageRecord],
    cfg: ThresholdsConfig,
) -> list[DuplicateCluster]:
    """
    Build deterministic duplicate clusters from a collection of ImageRecords.

    Clustering strategy (accuracy-focused, deterministic):
    - Sort images by path to ensure stable ordering
    - Use pHash as primary key; group by similar pHash within relaxed distance
    - Within each group, assign images to clusters based on strict distance
    """
    sorted_images: List[ImageRecord] = sorted(images, key=lambda r: str(r.path))

    # Group by coarse pHash bins for efficiency while keeping determinism
    bins: dict[int, list[ImageRecord]] = defaultdict(list)
    for record in sorted_images:
        # Use the upper bits of the pHash as a bin identifier
        bin_key = record.hashes.phash >> 8
        bins[bin_key].append(record)

    clusters: list[DuplicateCluster] = []
    next_cluster_id = 1

    for bin_key in sorted(bins.keys()):
        group = bins[bin_key]
        assigned_cluster_idx: dict[ImageRecord, int] = {}

        for record in group:
            if record in assigned_cluster_idx:
                continue

            # Start a new cluster
            members = [record]
            assigned_cluster_idx[record] = len(clusters)

            for other in group:
                if other is record or other in assigned_cluster_idx:
                    continue
                dist = _hamming_distance(record.hashes.phash, other.hashes.phash)
                if dist <= cfg.strict_phash_distance:
                    members.append(other)
                    assigned_cluster_idx[other] = len(clusters)

            if len(members) > 1:
                clusters.append(
                    DuplicateCluster(
                        id=next_cluster_id,
                        members=sorted(members, key=lambda r: str(r.path)),
                    )
                )
                next_cluster_id += 1

    # Deterministic ordering by cluster id already maintained
    return clusters

