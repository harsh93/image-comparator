from __future__ import annotations

import json
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from ..config.models import DeletionConfig
from ..core.models import DuplicateCluster


@dataclass(slots=True)
class RollbackEntry:
    """Represents a single file moved to trash for potential rollback."""

    original_path: str
    trash_path: str
    cluster_id: int


def _load_existing_manifest(path: Path) -> list[RollbackEntry]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf8"))
    entries: list[RollbackEntry] = []
    for item in data:
        entries.append(
            RollbackEntry(
                original_path=item["original_path"],
                trash_path=item["trash_path"],
                cluster_id=item["cluster_id"],
            )
        )
    return entries


def _write_manifest(path: Path, entries: Iterable[RollbackEntry]) -> None:
    payload = [asdict(e) for e in entries]
    path.write_text(json.dumps(payload, indent=2), encoding="utf8")


def apply_deletions(
    clusters: Iterable[DuplicateCluster],
    cfg: DeletionConfig,
) -> list[RollbackEntry]:
    """
    Apply deletions according to the configured mode.

    For each cluster, the first image is retained and subsequent members are
    considered duplicates to delete or move to trash.
    """
    if cfg.mode == "dry_run":
        return []

    trash_dir = cfg.trash_dir
    trash_dir.mkdir(parents=True, exist_ok=True)

    existing_entries = _load_existing_manifest(cfg.rollback_manifest)
    entries: list[RollbackEntry] = list(existing_entries)

    for cluster in clusters:
        members = sorted(cluster.members, key=lambda r: str(r.path))
        # Keep the first as canonical
        for dup in members[1:]:
            src = dup.path
            if not src.exists():
                continue
            if cfg.mode == "trash":
                dest = trash_dir / src.name
                # Avoid collisions by appending a counter
                counter = 1
                while dest.exists():
                    dest = trash_dir / f"{src.stem}_{counter}{src.suffix}"
                    counter += 1
                shutil.move(str(src), str(dest))
                entries.append(
                    RollbackEntry(
                        original_path=str(src),
                        trash_path=str(dest),
                        cluster_id=cluster.id,
                    )
                )
            elif cfg.mode == "delete":
                src.unlink(missing_ok=True)

    _write_manifest(cfg.rollback_manifest, entries)
    return entries


def rollback(cfg: DeletionConfig) -> None:
    """Restore files from trash directory using the rollback manifest."""
    entries = _load_existing_manifest(cfg.rollback_manifest)
    for entry in entries:
        src = Path(entry.trash_path)
        dest = Path(entry.original_path)
        if not src.exists():
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
    if cfg.rollback_manifest.exists():
        cfg.rollback_manifest.unlink()

