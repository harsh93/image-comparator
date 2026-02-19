from __future__ import annotations

from pathlib import Path
from typing import Iterable, Iterator


def scan_for_images(
    roots: Iterable[Path],
    include_extensions: Iterable[str],
) -> Iterator[Path]:
    """
    Recursively scan root directories for image files with the given extensions.

    Returned paths are yielded in sorted order per directory to ensure
    deterministic behavior across runs.
    """
    exts = {e.lower() for e in include_extensions}
    for root in roots:
        root = root.resolve()
        if not root.exists():
            continue
        for dirpath, _, filenames in sorted(
            [(dp, ds, fs) for dp, ds, fs in os_walk_sorted(root)],
            key=lambda t: str(t[0]),
        ):
            for name in sorted(filenames):
                path = dirpath / name
                if path.suffix.lower() in exts:
                    yield path


def os_walk_sorted(root: Path):
    """
    Wrapper around os.walk that ensures deterministic ordering.
    """
    import os

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        filenames.sort()
        yield Path(dirpath), dirnames, filenames

