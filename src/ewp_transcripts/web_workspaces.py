"""Versioned non-secret GUI workspace field persistence."""

from __future__ import annotations

import json
import os
import re
import tempfile
import threading
import unicodedata
from builtins import list as builtin_list
from collections.abc import Callable
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path, PureWindowsPath
from typing import Any, ClassVar, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ewp_transcripts.config import SpeechConfig
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.input_options import recording_identity, stream_choices
from ewp_transcripts.project_paths import asr_directory, state_root
from ewp_transcripts.storage import is_preserved_gui_result
from ewp_transcripts.web_jobs import MAX_GUI_QUEUE_JOBS, GuiTranscriptionJob
from ewp_transcripts.web_plan_state import GuiPlanSnapshot

_FIELD_NAMES = frozenset(
    {
        "retain-video-audio",
        "gui-translation-applied-path",
        "gui-translation-review-path",
        "gui-translation-result-path",
        "gui-translation-revision-path",
        "gui-translation-parent-path",
        "gui-translation-target",
        "gui-speaker-colors",
        "gui-palette-profile",
        "local-asr-model",
        "cloud-asr-provider",
        "cloud-asr-model",
        "cloud-asr-budget",
        "input-path",
        "output-path",
        "workflow-language",
        "workflow-speaker-count",
        "workflow-speaker-auto",
        "correction-result-path",
        "correction-output-root",
        "correction-provider",
        "correction-model",
        "correction-endpoint",
        "correction-reasoning",
        "correction-provider-route",
        "correction-allow-remote",
        "correction-dictionary",
        "review-result-path",
        "review-project-path",
        "custom-review-paths",
        "review-output-path",
        "revision-output-path",
        "export-output-path",
        "translation-result-path",
        "translation-revision-path",
        "translation-output-root",
        "translation-target",
        "translation-model",
        "translation-endpoint",
        "translation-allow-remote",
        "translation-output-mode",
        "translation-dictionary",
        "translation-provider",
        "translation-reasoning",
        "translation-provider-route",
        "dictionary-canonical-directory",
        "dictionary-revision-directory",
        "dictionary-output-root",
        "dictionary-project-id",
        "dictionary-minimum",
        "dictionary-previous",
    }
)
_PATH_FIELDS = frozenset(
    {
        "gui-translation-applied-path",
        "gui-translation-review-path",
        "gui-translation-result-path",
        "gui-translation-revision-path",
        "gui-translation-parent-path",
        "input-path",
        "output-path",
        "correction-result-path",
        "correction-output-root",
        "correction-dictionary",
        "review-result-path",
        "review-project-path",
        "review-output-path",
        "revision-output-path",
        "export-output-path",
        "translation-result-path",
        "translation-revision-path",
        "translation-output-root",
        "translation-dictionary",
        "dictionary-canonical-directory",
        "dictionary-revision-directory",
        "dictionary-output-root",
        "dictionary-previous",
    }
)
_FILE_FIELDS = frozenset(
    {
        "gui-translation-applied-path",
        "gui-translation-review-path",
        "gui-translation-result-path",
        "gui-translation-revision-path",
        "gui-translation-parent-path",
        "input-path",
        "correction-result-path",
        "correction-dictionary",
        "review-result-path",
        "translation-result-path",
        "translation-revision-path",
        "translation-dictionary",
        "dictionary-previous",
    }
)


class GuiWorkspaceSummary(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    workspace_id: str
    name: str
    saved_at: datetime
    field_count: int = Field(ge=0)
    available: bool
    queue_count: int = Field(default=0, ge=0)


@lru_cache(maxsize=600)
def _pending_digest(path: Path, stamp: tuple[int, ...]) -> str:
    digest = sha256_file(path)
    if _source_stamp(path) != stamp:
        raise ValueError("A pending source changed while it was being read")
    return digest


def _source_stamp(path: Path) -> tuple[int, ...]:
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def pending_media_digest(path: Path) -> str:
    """Avoid rereading videos on every autosave and catalog refresh.

    Never use this cache for loading a workspace, planning or running a job.
    """
    return _pending_digest(path, _source_stamp(path))


class GuiWorkspaceMedia(BaseModel):
    """Hash-bound selection metadata; no media bytes or saved plan approval."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    path: str = Field(min_length=1, max_length=4096)
    name: str = Field(min_length=1, max_length=255)
    source_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    language: Literal["pl", "en", "auto"] = "pl"
    speaker_count: Literal["auto"] | int = "auto"
    recording_id: str | None = None
    # Unfinished editor text is never an output filename or an approved plan.
    recording_id_draft: str | None = Field(
        default=None, min_length=1, max_length=100, exclude_if=lambda value: value is None
    )
    track_group: str | None = Field(
        default=None,
        pattern=r"^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$",
        exclude_if=lambda value: value is None,
    )
    stream_index: int | None = Field(default=None, ge=0)

    @field_validator("speaker_count", mode="before")
    @classmethod
    def valid_speaker_count(cls, value: object) -> object:
        if value != "auto" and (type(value) is not int or not 1 <= value <= 32):
            raise ValueError("Workspace pending media selection is invalid")
        return value

    @field_validator("name")
    @classmethod
    def valid_name(cls, value: str) -> str:
        if Path(value).name != value or "\\" in value or value in {".", ".."}:
            raise ValueError("Workspace pending media selection is invalid")
        return value

    @field_validator("recording_id")
    @classmethod
    def valid_recording_id(cls, value: str | None) -> str | None:
        return recording_identity(value)


class GuiWorkspaceDocument(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    workspace_version: Literal[1, 2, 3, 4, 5, 6] = 3
    workspace_id: str
    name: str
    saved_at: datetime
    current_step: str
    fields: dict[str, str | bool | int]
    staged_jobs: tuple[dict[str, Any], ...] = ()
    terminal_jobs: tuple[GuiTranscriptionJob, ...] = ()
    queue_paused: bool = Field(default=False, exclude_if=lambda value: not value)
    pending_media: tuple[GuiWorkspaceMedia, ...] = Field(default=(), max_length=300)
    pending_plans: tuple[GuiPlanSnapshot, ...] = Field(
        default=(), max_length=300, exclude_if=lambda value: not value
    )

    @model_validator(mode="after")
    def plan_references(self) -> GuiWorkspaceDocument:
        pending = {item.path: item.source_sha256 for item in self.pending_media}
        groups: dict[str, set[str]] = {}
        for item in self.pending_media:
            if item.recording_id_draft and (item.recording_id or self.workspace_version < 6):
                raise ValueError("Unfinished recording IDs require a separate version 6 draft")
            if item.track_group:
                groups.setdefault(item.track_group, set()).add(item.path)
        if groups and self.workspace_version < 6:
            raise ValueError("Selected track groups require workspace version 6")
        if groups and (
            len(pending) != len(self.pending_media)
            or any(not 2 <= len(paths) <= 6 for paths in groups.values())
        ):
            raise ValueError("Each episode requires two to six distinct tracks")
        if self.pending_plans and self.workspace_version < 4:
            raise ValueError("Saved plans require workspace version 4 or later")
        if self.queue_paused and self.workspace_version < 5:
            raise ValueError("A saved pause requires workspace version 5")
        for snapshot in self.pending_plans:
            paths = snapshot.request.get("group_paths") or [snapshot.request["path"]]
            if set(paths) != set(snapshot.sources) or any(
                pending.get(path) != digest for path, digest in snapshot.sources.items()
            ):
                raise ValueError("Saved plan does not match pending media fingerprints")
        return self


ResolvePath = Callable[..., Path]


class GuiWorkspaceNameExists(ValueError):
    """A new save would introduce an ambiguous display name."""


def workspace_filename(name: str, workspace_id: str) -> str:
    """Keep the display name recognizable and the identity portable on Windows and Linux."""
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", unicodedata.normalize("NFC", name))
    stem = stem.strip(" ._")[:100].encode("utf-8")[:180].decode("utf-8", errors="ignore")
    stem = stem.rstrip(" .") or "workspace"
    if PureWindowsPath(stem).is_reserved():
        stem = "_" + stem
    return f"{stem}--{UUID(workspace_id)}.workspace.json"


def _write_private_json(path: Path, document: dict[str, Any]) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError("Saved state must not be a symbolic link")
    fd, temporary = tempfile.mkstemp(prefix=".workspace-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(document, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def resolve_optional_workspace_file(raw: str, resolve_path: ResolvePath) -> Path:
    """Validate a saved file location without confusing a future result with a directory."""
    candidate = Path(raw.strip()).expanduser()
    if not candidate.name or candidate.name in {".", ".."}:
        raise ValueError("Saved file reference is invalid")
    try:
        resolved = resolve_path(raw)
    except FileNotFoundError:
        if candidate.is_symlink():
            raise ValueError("Symbolic-link paths are not allowed") from None
        return resolve_path(str(candidate.parent), directory=True) / candidate.name
    if resolved.is_dir():
        raise ValueError("Saved file reference must not be a directory")
    return resolved


def default_workspace_directory() -> Path:
    return state_root() / "gui-workspaces"


class GuiWorkspaceController:
    """Store a bounded catalog of non-secret form values outside project artifacts."""

    _publication_lock: ClassVar[threading.RLock] = threading.RLock()

    def __init__(
        self,
        *,
        state_directory: Path,
        resolve_path: ResolvePath,
        temporary_selection_root: Path | None = None,
    ) -> None:
        self._state_directory = state_directory
        self._resolve_path = resolve_path
        self._temporary_selection_root = temporary_selection_root

    @property
    def state_directory(self) -> Path:
        """Return this catalog's normalized storage directory for catalog deduplication."""

        return self._state_directory.resolve(strict=False)

    def is_temporary_selection(self, value: str) -> bool:
        """Identify exact GUI-owned picker copies, including expired sessions."""

        path = Path(value.strip())
        return bool(
            self._temporary_selection_root
            and path.is_absolute()
            and path.is_relative_to(self._temporary_selection_root)
        )

    def documents(self) -> tuple[GuiWorkspaceDocument, ...]:
        """Return readable workspace records without requiring every referenced path to exist."""

        with self._publication_lock:
            if not self._state_directory.is_dir() or self._state_directory.is_symlink():
                return ()
            documents: list[GuiWorkspaceDocument] = []
            for path in sorted(self._state_directory.glob("*.json")):
                try:
                    documents.append(self._read(path))
                except ValueError:
                    continue
            return tuple(documents)

    def save(
        self,
        *,
        name: str,
        current_step: str,
        fields: dict[str, Any],
        staged_jobs: builtin_list[dict[str, Any]] | None = None,
        terminal_jobs: builtin_list[dict[str, Any]] | None = None,
        pending_media: builtin_list[dict[str, Any]] | None = None,
        pending_plans: builtin_list[dict[str, Any]] | None = None,
        workspace_id: str = "",
        omit_unavailable: bool = False,
        catalogs: tuple[GuiWorkspaceController, ...] = (),
        queue_paused: bool = False,
    ) -> GuiWorkspaceDocument:
        clean_name = name.strip()
        if not clean_name or len(clean_name) > 100:
            raise ValueError("Workspace name must contain 1 to 100 characters")
        clean_fields = self._validate_fields(fields, omit_unavailable=omit_unavailable)
        clean_staged_jobs = self._validate_staged_jobs(
            staged_jobs or [], omit_unavailable=omit_unavailable
        )
        clean_terminal_jobs = self._validate_terminal_jobs(
            terminal_jobs or [], omit_unavailable=omit_unavailable
        )
        clean_media = self._validate_pending_media(pending_media or [], allow_cached=True)
        identifier = (
            self._normalize_workspace_id(workspace_id) if workspace_id.strip() else str(uuid4())
        )
        version: Literal[3, 4, 5, 6] = 5 if queue_paused else 4 if pending_plans else 3
        if any(media.track_group or media.recording_id_draft for media in clean_media):
            version = 6
        document = GuiWorkspaceDocument(
            workspace_version=version,
            workspace_id=identifier,
            name=clean_name,
            saved_at=datetime.now(UTC),
            current_step=current_step[:100],
            fields=clean_fields,
            staged_jobs=clean_staged_jobs,
            terminal_jobs=clean_terminal_jobs,
            queue_paused=queue_paused,
            pending_media=clean_media,
            pending_plans=tuple(GuiPlanSnapshot.model_validate(p) for p in (pending_plans or [])),
        )
        with self._publication_lock:
            self.ensure_name_available(clean_name, workspace_id=workspace_id, catalogs=catalogs)
            previous = self._workspace_path(identifier)
            if previous.exists() and self._read(previous).workspace_id != identifier:
                raise ValueError("Saved workspace identity does not match its file")
            destination = self._state_directory / workspace_filename(clean_name, identifier)
            _write_private_json(destination, document.model_dump(mode="json"))
            if previous != destination and previous.exists():
                previous.unlink()
        return document

    def ensure_name_available(
        self,
        name: str,
        *,
        workspace_id: str = "",
        catalogs: tuple[GuiWorkspaceController, ...] = (),
    ) -> None:
        """Reject ambiguous new names, preserving updates to older duplicate-name records."""
        clean = name.strip()
        key = unicodedata.normalize("NFC", clean).casefold()
        with self._publication_lock:
            if workspace_id:
                previous = self._workspace_path(workspace_id)
                if previous.exists() and self._read(previous).name == clean:
                    return
            for catalog in (self, *catalogs):
                for saved in catalog.documents():
                    same_record = saved.workspace_id == workspace_id
                    if (
                        not same_record
                        and unicodedata.normalize("NFC", saved.name.strip()).casefold() == key
                    ):
                        raise GuiWorkspaceNameExists(
                            "A workspace with this name already exists; try a different name"
                        )

    def list(self) -> tuple[GuiWorkspaceSummary, ...]:
        if not self._state_directory.exists():
            return ()
        summaries: list[GuiWorkspaceSummary] = []
        for path in self._state_directory.glob("*.json"):
            try:
                document = self._read(path)
                available = self._paths_available(
                    document.fields,
                    document.staged_jobs,
                    document.terminal_jobs,
                    document.pending_media,
                )
                summaries.append(
                    GuiWorkspaceSummary(
                        workspace_id=document.workspace_id,
                        name=document.name,
                        saved_at=document.saved_at,
                        field_count=len(document.fields),
                        available=available,
                        queue_count=len(document.staged_jobs) + len(document.terminal_jobs),
                    )
                )
            except (OSError, ValueError):
                continue
        summaries.sort(key=lambda item: item.saved_at, reverse=True)
        return tuple(summaries[:20])

    def load(
        self, workspace_id: str, *, on_read: Callable[[int], None] | None = None
    ) -> GuiWorkspaceDocument:
        path = self._workspace_path(workspace_id)
        document = self._read(path)
        if on_read is not None:
            on_read(len(document.staged_jobs) + len(document.terminal_jobs))
        document = document.model_copy(
            update={"fields": self._restored_fields(document.fields, document.terminal_jobs)}
        )
        self._validate_pending_media(
            [item.model_dump(mode="json") for item in document.pending_media]
        )
        self._validate_staged_jobs(list(document.staged_jobs))
        self._validate_terminal_jobs(
            [job.model_dump(mode="json") for job in document.terminal_jobs]
        )
        return document

    def delete(self, workspace_id: str) -> None:
        """Delete one exact workspace record without touching its referenced artifacts."""

        with self._publication_lock:
            path = self._workspace_path(workspace_id)
            if path.is_symlink() or not path.is_file():
                raise ValueError("Saved workspace does not exist")
            path.unlink()

    def import_file(self, path: Path) -> GuiWorkspaceDocument:
        """Validate one selected workspace document and save it in this workspace catalog."""

        document = self._read(path)
        return self.save(
            name=document.name,
            current_step=document.current_step,
            fields=document.fields,
            staged_jobs=list(document.staged_jobs),
            terminal_jobs=[item.model_dump(mode="json") for item in document.terminal_jobs],
            pending_media=[item.model_dump(mode="json") for item in document.pending_media],
            pending_plans=[item.model_dump(mode="json") for item in document.pending_plans],
            workspace_id=document.workspace_id,
        )

    def _validate_fields(
        self, fields: dict[str, Any], *, omit_unavailable: bool = False
    ) -> dict[str, str | bool | int]:
        if not isinstance(fields, dict):
            raise ValueError("Workspace fields must be an object")
        clean: dict[str, str | bool | int] = {}
        for name, value in fields.items():
            if name == "retain-video-audio" and type(value) is not bool:
                raise ValueError("Invalid project audio setting")
            if name not in _FIELD_NAMES:
                raise ValueError(f"Workspace contains an unsupported field: {str(name)[:80]}")
            if not isinstance(value, (str, bool, int)):
                raise ValueError(f"Workspace field has an invalid value: {name}")
            if isinstance(value, str) and len(value) > 4096:
                raise ValueError("Workspace field is too long")
            if name in _PATH_FIELDS and isinstance(value, str) and value.strip():
                if self.is_temporary_selection(value):
                    clean[name] = ""
                    continue
                try:
                    self._resolve_path(value, directory=name not in _FILE_FIELDS)
                except FileNotFoundError:
                    if not omit_unavailable:
                        raise
                    clean[name] = ""
                    continue
            clean[name] = value
        return clean

    def _validate_staged_jobs(
        self,
        staged_jobs: builtin_list[dict[str, Any]],
        *,
        omit_unavailable: bool = False,
    ) -> tuple[dict[str, Any], ...]:
        if not isinstance(staged_jobs, builtin_list) or len(staged_jobs) > MAX_GUI_QUEUE_JOBS:
            raise ValueError("Workspace staged jobs are invalid")
        required = {
            "input_path",
            "output_directory",
            "planned_job_id",
            "planned_result_path",
            "source_sha256",
            "language",
            "speaker_count",
        }
        clean: builtin_list[dict[str, Any]] = []
        for item in staged_jobs:
            if (
                not isinstance(item, dict)
                or not required.issubset(item)
                or set(item)
                - required
                - {"group_sources", "selected_streams", "recording_id", "speech", "project_audio"}
                or ("project_audio" in item and type(item["project_audio"]) is not bool)
            ):
                raise ValueError("Workspace staged job is invalid")
            speaker_count = item["speaker_count"]
            if (
                not isinstance(speaker_count, int) or isinstance(speaker_count, bool)
            ) and speaker_count != "auto":
                raise ValueError("Workspace staged job is invalid")
            if any(not isinstance(item[key], str) for key in required - {"speaker_count"}):
                raise ValueError("Workspace staged job is invalid")
            if item["language"] not in {"pl", "en", "auto"} or len(item["source_sha256"]) != 64:
                raise ValueError("Workspace staged job is invalid")
            try:
                SpeechConfig.model_validate(item.get("speech", {}))
                recording_identity(item.get("recording_id"))
                self._resolve_path(item["input_path"])
                group_sources = item.get("group_sources", {})
                selected_streams = stream_choices(
                    item.get("selected_streams", {}),
                    [
                        item["input_path"],
                        *(group_sources if isinstance(group_sources, dict) else {}),
                    ],
                )
                if not isinstance(group_sources, dict) or (
                    group_sources and not 2 <= len(group_sources) <= 6
                ):
                    raise ValueError("Workspace grouped sources are invalid")
                for path, digest in group_sources.items():
                    if (
                        not isinstance(path, str)
                        or not isinstance(digest, str)
                        or len(digest) != 64
                    ):
                        raise ValueError("Workspace grouped source is invalid")
                    self._resolve_path(path)
                if group_sources and group_sources.get(item["input_path"]) != item["source_sha256"]:
                    raise ValueError("Workspace group primary source is invalid")
            except FileNotFoundError:
                if omit_unavailable:
                    continue
                raise
            self._resolve_path(item["output_directory"], directory=True)
            clean.append(
                {
                    **{key: item[key] for key in required},
                    **({"project_audio": item["project_audio"]} if "project_audio" in item else {}),
                    **(
                        {
                            "speech": SpeechConfig.model_validate(item["speech"]).model_dump(
                                mode="json"
                            )
                        }
                        if item.get("speech")
                        else {}
                    ),
                    **({"group_sources": group_sources} if group_sources else {}),
                    **({"selected_streams": selected_streams} if selected_streams else {}),
                    **({"recording_id": item["recording_id"]} if item.get("recording_id") else {}),
                }
            )
        return tuple(clean)

    def _validate_pending_media(
        self, items: builtin_list[dict[str, Any]], *, allow_cached: bool = False
    ) -> tuple[GuiWorkspaceMedia, ...]:
        if not isinstance(items, builtin_list) or len(items) > 300:
            raise ValueError("Workspace pending media selection is invalid")
        clean: builtin_list[GuiWorkspaceMedia] = []
        seen: set[tuple[str, str]] = set()
        for item in items:
            media = GuiWorkspaceMedia.model_validate(item)
            path = self._resolve_path(media.path)
            digest = pending_media_digest if allow_cached else sha256_file
            if not path.is_file() or digest(path) != media.source_sha256:
                raise ValueError("A pending source changed since this workspace was saved")
            identity = (media.name, media.source_sha256)
            if identity not in seen:
                clean.append(media)
                seen.add(identity)
        return tuple(clean)

    def _validate_terminal_jobs(
        self,
        terminal_jobs: builtin_list[dict[str, Any]],
        *,
        omit_unavailable: bool = False,
    ) -> tuple[GuiTranscriptionJob, ...]:
        if not isinstance(terminal_jobs, builtin_list) or len(terminal_jobs) > MAX_GUI_QUEUE_JOBS:
            raise ValueError("Workspace completed jobs are invalid")
        clean: builtin_list[GuiTranscriptionJob] = []
        seen_job_ids: set[str] = set()
        for item in terminal_jobs:
            try:
                job = GuiTranscriptionJob.model_validate(item)
            except ValueError:
                raise ValueError("Workspace completed job is invalid") from None
            if job.status not in {"completed", "failed", "cancelled"} or job.job_id in seen_job_ids:
                raise ValueError("Workspace completed job is invalid")
            if not job.source_sha256 or len(job.source_sha256) != 64:
                raise ValueError("Workspace completed job is invalid")
            try:
                if job.status in {"failed", "cancelled"}:
                    resolve_optional_workspace_file(job.input_path, self._resolve_path)
                output = self._resolve_path(job.output_directory, directory=True)
                planned = (
                    resolve_optional_workspace_file(job.planned_result_path, self._resolve_path)
                    if job.status in {"failed", "cancelled"}
                    else self._resolve_path(job.planned_result_path)
                )
            except FileNotFoundError:
                if omit_unavailable:
                    continue
                raise
            imported = (
                job.status == "completed"
                and job.input_path == job.result_path == job.planned_result_path
                and is_preserved_gui_result(planned, output, job.source_sha256)
            )
            if not imported and planned.parent != asr_directory(output, job.project_audio):
                raise ValueError("Workspace completed job has an invalid result location")
            if job.status == "completed":
                if not job.result_path or self._resolve_path(job.result_path) != planned:
                    raise ValueError("Workspace completed job has an invalid result")
                if imported:
                    try:
                        unchanged = sha256_file(planned) == job.source_sha256
                    except FileNotFoundError:
                        if omit_unavailable:
                            continue
                        raise
                    if not unchanged:
                        raise ValueError("Saved imported canonical result changed on disk")
            elif job.result_path is not None:
                raise ValueError("Workspace failed job cannot have a result")
            clean.append(job)
            seen_job_ids.add(job.job_id)
        return tuple(clean)

    def _restored_fields(
        self, fields: dict[str, str | bool | int], jobs: tuple[GuiTranscriptionJob, ...]
    ) -> dict[str, str | bool | int]:
        # A completed job can be reviewed from the result and retained audio.
        # An obsolete picker value must not block opening that result.
        current = fields.get("input-path")
        if (
            isinstance(current, str)
            and current
            and any(
                job.status == "completed"
                and (current == job.input_path or current in job.group_sources)
                for job in jobs
            )
        ):
            try:
                self._resolve_path(current)
            except FileNotFoundError:
                fields = {**fields, "input-path": ""}
        return self._validate_fields(fields)

    def _paths_available(
        self,
        fields: dict[str, str | bool | int],
        staged_jobs: tuple[dict[str, Any], ...],
        terminal_jobs: tuple[GuiTranscriptionJob, ...],
        pending_media: tuple[GuiWorkspaceMedia, ...] = (),
    ) -> bool:
        try:
            self._validate_pending_media(
                [item.model_dump(mode="json") for item in pending_media], allow_cached=True
            )
            self._restored_fields(fields, terminal_jobs)
            self._validate_staged_jobs(list(staged_jobs))
            self._validate_terminal_jobs([job.model_dump(mode="json") for job in terminal_jobs])
        except (FileNotFoundError, OSError, ValueError):
            return False
        return True

    def _workspace_path(self, workspace_id: str) -> Path:
        identifier = self._normalize_workspace_id(workspace_id)
        with self._publication_lock:
            matches = sorted(self._state_directory.glob(f"*--{identifier}.workspace.json"))
            if len(matches) > 1:
                raise ValueError("Saved workspace has duplicate identity files")
            path = matches[0] if matches else self._state_directory / f"{identifier}.json"
            if path.is_symlink():
                raise ValueError("Saved workspace must not be a symbolic link")
            return path

    def document_path(self, workspace_id: str) -> Path:
        """Resolve a stable ID to its readable filename or an older UUID-only filename."""
        return self._workspace_path(workspace_id)

    @staticmethod
    def _normalize_workspace_id(workspace_id: str) -> str:
        try:
            return str(UUID(workspace_id))
        except (ValueError, AttributeError):
            raise ValueError("Workspace ID is invalid") from None

    @staticmethod
    def _read(path: Path) -> GuiWorkspaceDocument:
        try:
            return GuiWorkspaceDocument.model_validate_json(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise ValueError("Saved workspace does not exist") from None
        except (OSError, ValueError):
            raise ValueError("Saved workspace is invalid") from None


class GuiWorkspaceLocationState(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    version: Literal[1] = 1
    output_directory: str = Field(default="", max_length=4096)
    storage_directory: str = Field(default="", max_length=4096)
    catalogs: tuple[str, ...] = Field(default=(), max_length=20)


class GuiWorkspaceLocations:
    """Remember only local directory references, independently of browser/session secrets."""

    def __init__(self, path: Path, resolve_path: ResolvePath) -> None:
        self.path, self.resolve = path, resolve_path
        self._lock = threading.RLock()

    def _read(self) -> GuiWorkspaceLocationState:
        try:
            if self.path.is_symlink():
                return GuiWorkspaceLocationState()
            with self.path.open(encoding="utf-8") as handle:
                text = handle.read(262_145)
            if len(text) > 262_144:
                return GuiWorkspaceLocationState()
            return GuiWorkspaceLocationState.model_validate_json(text)
        except (OSError, ValueError):
            return GuiWorkspaceLocationState()

    def _directory(self, raw: str) -> str:
        if not raw.strip():
            return ""
        return str(self.resolve(raw, directory=True))

    def remember(self, *, output_directory: str, storage_directory: str) -> None:
        output, storage = self._directory(output_directory), self._directory(storage_directory)
        with self._lock:
            old = self._read()
            catalog = storage or output
            catalogs = tuple(dict.fromkeys([catalog, *old.catalogs])) if catalog else old.catalogs
            record = GuiWorkspaceLocationState(
                output_directory=output, storage_directory=storage, catalogs=catalogs[:20]
            )
            _write_private_json(self.path, record.model_dump(mode="json"))

    def unavailable_catalog_count(self) -> int | None:
        """Only zero confirms the full history is accessible. None means unknown."""
        with self._lock:
            if self.path.is_symlink():
                return None
            if not self.path.exists():
                return 0
            try:
                if self.path.stat().st_size > 262_144:
                    return None
                saved = GuiWorkspaceLocationState.model_validate_json(self.path.read_bytes())
                available = self.available().catalogs
                if len(saved.catalogs) >= 20:
                    return None
                if saved.catalogs == available:
                    return 0
                return len(saved.catalogs) - len(available) or None
            except (OSError, ValueError):
                return None

    def available(self) -> GuiWorkspaceLocationState:
        with self._lock:
            old = self._read()

        def readable(raw: str) -> str:
            try:
                path = self._directory(raw)
                return path if path and Path(path).is_dir() else ""
            except (OSError, ValueError):
                return ""

        return GuiWorkspaceLocationState(
            output_directory=readable(old.output_directory),
            storage_directory=readable(old.storage_directory),
            catalogs=tuple(path for raw in old.catalogs if (path := readable(raw))),
        )
