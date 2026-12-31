"""Remove a named save and only its exclusive, unchanged GUI artifacts."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any
from uuid import UUID

from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.project_audio import stored_tracks
from ewp_transcripts.project_ownership import owned_digest, receipt
from ewp_transcripts.project_paths import intermediate
from ewp_transcripts.web_reviews import GuiReviewController
from ewp_transcripts.web_workspaces import GuiWorkspaceController, GuiWorkspaceDocument

_ERRORS = (ValueError, RuntimeError, OSError)


def _results(save: GuiWorkspaceDocument) -> set[tuple[Path, Path]]:
    pairs = {
        (Path(job.output_directory), Path(job.result_path))
        for job in save.terminal_jobs
        if job.result_path and job.output_directory
    }
    fields = save.fields
    for result_key, output_key in (
        ("review-result-path", "review-project-path"),
        ("gui-translation-result-path", "translation-output-root"),
        ("translation-result-path", "translation-output-root"),
        ("correction-result-path", "correction-output-root"),
    ):
        result = fields.get(result_key)
        root = fields.get(output_key) or fields.get("output-path")
        if result and root:
            pairs.add((Path(str(root)), Path(str(result))))
    return pairs


def _media_copies(save: GuiWorkspaceDocument) -> dict[Path, str]:
    """Restrict candidates to recorded, content-addressed GUI imports under the project."""
    copies: dict[Path, str] = {}

    def add(root: Path, raw: str, digest: str) -> None:
        path = Path(raw)
        if (
            root.is_absolute()
            and re.fullmatch("[a-f0-9]{64}", digest)
            and path.parent == root / ".ewp-gui-sources" / "media" / digest
            and path.name not in {"", ".", ".."}
        ):
            copies[path] = digest

    root = Path(str(save.fields.get("output-path", "")))
    for media in save.pending_media:
        add(root, media.path, media.source_sha256)
    jobs = [*save.staged_jobs, *(job.model_dump(mode="json") for job in save.terminal_jobs)]
    for job in jobs:
        output = Path(str(job.get("output_directory", "")))
        add(output, str(job.get("input_path", "")), str(job.get("source_sha256", "")))
        group = job.get("group_sources")
        if isinstance(group, dict):
            for raw, digest in group.items():
                add(output, str(raw), str(digest))
    return copies


def _paths(data: Any) -> set[Path]:
    if isinstance(data, str) and Path(data).is_absolute():
        return {Path(data).resolve()}
    if isinstance(data, (tuple, list, set)):
        return {path for item in data for path in _paths(item)}
    if isinstance(data, dict):
        return _paths(list(data.keys())) | _paths(list(data.values()))
    return set()


def _references(catalogs: tuple[GuiWorkspaceController, ...], target: Path) -> dict[Path, set[str]]:
    references: dict[Path, set[str]] = defaultdict(set)
    for controller in catalogs:
        directory = controller.state_directory
        if not directory.exists():
            continue
        for path in directory.iterdir():
            if path == target or path.suffix.lower() != ".json":
                continue
            if not path.name.lower().endswith(".workspace.json"):
                try:
                    UUID(path.stem)
                except ValueError:
                    continue
            if path.is_symlink() or not path.is_file():
                raise ValueError("Unreadable workspace")
            save = controller._read(path)
            for reference in _paths(save.model_dump(mode="json")):
                references[reference].add(save.name)
    return references


def _verified(path: Path, digest: str) -> bool:
    return bool(
        re.fullmatch("[a-f0-9]{64}", digest)
        and path.resolve() == path
        and not path.is_symlink()
        and path.is_file()
        and path.stat().st_nlink == 1
        and sha256_file(path) == digest
    )


def _candidates(root: Path, result: Path) -> list[Path]:
    folder = intermediate(root, result)
    candidates: list[Path] = []
    if folder.is_dir():
        for directory, subdirs, names in folder.walk():
            subdirs[:] = [
                name
                for name in subdirs
                if not (directory / name).is_junction() and not (directory / name).is_symlink()
            ]
            candidates.extend(directory / name for name in names)
    project = folder.parent
    for pointer in (
        project / ".ewp-gui-review-session.json",
        GuiReviewController._result_session_path(project, str(result)),
    ):
        if (
            pointer.is_file()
            and pointer.resolve() == pointer
            and pointer.stat().st_size <= 65536
            and owned_digest(pointer)
        ):
            metadata = json.loads(pointer.read_text(encoding="utf-8"))
            if isinstance(metadata, dict) and metadata.get("result_path") == str(result):
                candidates.append(pointer)
    return candidates


def delete_project_save(
    controller: GuiWorkspaceController,
    workspace_id: str,
    expected_name: str,
    catalogs: tuple[GuiWorkspaceController, ...],
    *,
    complete: bool,
    remove_media_copies: bool = False,
) -> dict[str, Any]:
    """Fail closed for unavailable catalogs, changed bytes, links and unknown files."""
    with GuiWorkspaceController._publication_lock:
        target = controller.document_path(workspace_id)
        save = controller._read(target)
        if save.workspace_id != workspace_id or save.name != expected_name:
            raise ValueError("The selected saved workspace has changed. Refresh the list.")
        removed: list[str] = []
        retained: list[dict[str, Any]] = []
        failed: list[str] = []
        response = dict(deleted=True, removed=removed, retained=retained, failed=failed)
        try:
            references = _references(catalogs, target)
            results = sorted(_results(save))
            copies = _media_copies(save) if remove_media_copies else {}
        except _ERRORS:
            complete = False
        controller.delete(workspace_id)
        if not complete:
            return {**response, "incomplete": True}

        def remove(path: Path, digest: str, shared: set[str], *, audio: bool = False) -> bool:
            names = shared | references.get(path, set())
            if names:
                retained.append({"name": path.name, "workspaces": sorted(names)})
                return False
            if not _verified(path, digest):
                failed.append(path.name)
                return False
            path.unlink()
            removed.append(path.name)
            if not audio:
                receipt(path).unlink(missing_ok=True)
            return True

        for path, digest in copies.items():
            try:
                if path.exists() or path.is_symlink():
                    remove(path, digest, set(), audio=True)
            except _ERRORS:
                failed.append(path.name)

        for root, result in results:
            try:
                shared = references.get(result.resolve(), set())
                folder = intermediate(root, result)
                candidates = _candidates(root, result)
            except _ERRORS:
                failed.append(result.name)
                continue
            for path in sorted(candidates):
                try:
                    digest = owned_digest(path)
                    if not digest:
                        continue
                    if path == folder / "playback.json":
                        if (
                            result.parent.parent != root
                            or not _verified(path, digest)
                            or not (tracks := stored_tracks(result, sha256_file(result)))
                        ):
                            failed.append(path.name)
                            continue
                        users = shared | references.get(path, set())
                        saved_audio = False
                        for wav, sha in tracks.values():
                            if not remove(wav, sha, users, audio=True):
                                saved_audio = True
                        if saved_audio and not users:
                            failed.append(path.name)
                            continue
                    remove(path, digest, shared)
                except _ERRORS:
                    failed.append(path.name)
        return response
