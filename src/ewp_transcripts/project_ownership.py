"""Identify disposable GUI files by the exact path and bytes published by EwP."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.project_paths import child, state_root


def receipt(path: Path) -> Path:
    key = hashlib.sha256(os.path.normcase(str(path.absolute())).encode()).hexdigest()
    return child(child(state_root(), "intermediate"), ".receipts") / f"{key}.json"


def note_artifact(path: Path | None) -> None:
    """Never adopt legacy or custom files outside the managed directory."""
    if path is None:
        return
    try:
        if not path.is_relative_to(state_root() / "intermediate") or path.resolve() != path:
            return
        from ewp_transcripts.web_workspaces import _write_private_json

        _write_private_json(receipt(path), {"sha256": sha256_file(path)})
    except (OSError, ValueError, RuntimeError):
        # A missing receipt leaves the artifact in place during cleanup.
        return


def owned_digest(path: Path) -> str:
    record = receipt(path)
    if not record.is_file() or record.is_symlink() or record.stat().st_size > 256:
        return ""
    data = json.loads(record.read_text(encoding="utf-8"))
    return str(data.get("sha256", "")) if isinstance(data, dict) else ""
