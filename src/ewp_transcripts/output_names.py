"""Bound generated names without changing input paths or dropping role/version suffixes."""

from __future__ import annotations

import hashlib
from pathlib import Path

from ewp_transcripts.domain.errors import UnsafeOutputNameError
from ewp_transcripts.platform_runtime import WINDOWS


def _units(value: str) -> int:
    if WINDOWS:
        return len(value.encode("utf-16-le")) // 2
    return len(value.encode("utf-8"))


def fit_stem(directory: Path, stem: str, *, reserve: int = 52, limit: int = 255) -> str:
    """Budget for role, version/revision suffixes and the longest publication names."""
    if not stem or stem in {".", ".."} or Path(stem).name != stem or "\x00" in stem:
        raise UnsafeOutputNameError("Invalid output filename")
    available = 255
    if WINDOWS:
        # Count the actual absolute prefix including its separator. MAX_PATH includes NUL.
        available = min(available, 259 - (_units(str(directory.absolute() / "x")) - 1))
    budget = min(limit, available - reserve)
    if _units(stem) <= budget:
        return stem
    suffix = "-" + hashlib.sha256(stem.encode("utf-8")).hexdigest()[:12]
    if budget <= len(suffix):
        raise UnsafeOutputNameError(
            "The output path is too long. Choose a shorter folder before processing."
        )
    remaining = budget - len(suffix)
    for index, character in enumerate(stem):
        remaining -= _units(character)
        if remaining < 0:
            return (stem[:index].rstrip(" .") or "x") + suffix
    return stem
