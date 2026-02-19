from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from ..core.models import DuplicateCluster


def write_json_report(
    clusters: Iterable[DuplicateCluster],
    report_dir: Path,
    filename: str = "duplicates.json",
) -> Path:
    report_dir.mkdir(parents=True, exist_ok=True)
    path = report_dir / filename
    data = [cluster.to_dict() for cluster in clusters]
    path.write_text(json.dumps(data, indent=2), encoding="utf8")
    return path


def write_csv_report(
    clusters: Iterable[DuplicateCluster],
    report_dir: Path,
    filename: str = "duplicates.csv",
) -> Path:
    report_dir.mkdir(parents=True, exist_ok=True)
    path = report_dir / filename
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "cluster_id",
                "path",
                "size_bytes",
                "width",
                "height",
                "phash",
                "dhash",
            ]
        )
        for cluster in clusters:
            for member in cluster.members:
                writer.writerow(
                    [
                        cluster.id,
                        str(member.path),
                        member.size_bytes,
                        member.width,
                        member.height,
                        int(member.hashes.phash),
                        int(member.hashes.dhash),
                    ]
                )
    return path

