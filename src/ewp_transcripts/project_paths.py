"""GUI project destinations. Explicit CLI paths and existing queues stay independent."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any


def state_root() -> Path:
    managed = os.environ.get("EWP_GUI_STATE_DIR", "").strip()
    if managed:
        return Path(managed).expanduser().resolve()
    state = os.environ.get("XDG_STATE_HOME", "").strip()
    base = Path(state).expanduser() if state else Path.home() / ".local" / "state"
    return (base / "ewp-transcripts").resolve()


def path_id(path: Path) -> str:
    location = os.path.normcase(str(path.resolve(strict=False)))
    return hashlib.sha256(location.encode("utf-8")).hexdigest()[:20]


def child(parent: Path, name: str) -> Path:
    """Never follow a substituted storage folder outside the chosen parent."""
    path = parent / name
    if path.is_symlink() or path.is_junction() or (path.exists() and not path.is_dir()):
        raise ValueError(f"Invalid project directory: {name}")
    return path


def intermediate(root: Path, result: Path | None = None) -> Path:
    project = child(child(state_root(), "intermediate"), path_id(root))
    return child(project, path_id(result)) if result else project


def asr_directory(root: Path, project_audio: bool | None) -> Path:
    return child(root, "asr") if project_audio is not None else root


_INTERNAL = frozenset(
    {
        "reviews",
        "revisions",
        "correction-candidates",
        "correction-state",
        "translation-candidates",
        "translation-state",
        "translation-reviews",
        "accepted-translations",
        "translation-audits",
    }
)


def route_artifacts(document: dict[str, Any]) -> None:
    """Translate only standard GUI destinations. Preserve custom paths and legacy sessions."""
    if document.get("project_folders") is not True or document.get("custom_review_paths"):
        return
    result = str(document.get("result_path", ""))
    if not result:
        return
    for key in (
        "output_directory",
        "resume_directory",
        "review_output_directory",
        "revision_output_directory",
        "translation_output_directory",
        "audit_output_directory",
    ):
        target = document.get(key)
        if not isinstance(target, str) or not target:
            continue
        directory = Path(target)
        if directory.name not in _INTERNAL:
            continue
        if directory.is_relative_to(state_root() / "intermediate"):
            continue
        document[key] = str(child(intermediate(directory.parent, Path(result)), directory.name))
