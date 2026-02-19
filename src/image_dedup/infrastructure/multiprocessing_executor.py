from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Iterable, Iterator

from ..config.models import HashingConfig, MultiprocessingConfig
from ..core.hashing import ImageHashingResult, compute_hashes


def _hash_single(path: Path, cfg: HashingConfig) -> ImageHashingResult:
    return compute_hashes(path, cfg)


def compute_hashes_parallel(
    paths: Iterable[Path],
    hashing_cfg: HashingConfig,
    mp_cfg: MultiprocessingConfig,
) -> Iterator[ImageHashingResult]:
    """
    Compute hashes using a process pool, yielding results as they complete.

    If multiprocessing is disabled, falls back to sequential computation.
    """
    if not mp_cfg.enabled:
        from ..core.hashing import compute_hashes_bulk

        yield from compute_hashes_bulk(paths, hashing_cfg)
        return

    paths_list = list(paths)
    if not paths_list:
        return

    workers = mp_cfg.workers or None
    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(_hash_single, path, hashing_cfg): path for path in paths_list
        }
        for future in as_completed(futures):
            yield future.result()

