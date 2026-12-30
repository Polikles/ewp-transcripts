"""Portable, credential-free GUI preferences, workspace manifests and dictionary editions."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import threading
import unicodedata
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal
from urllib.parse import parse_qsl, urlsplit
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from ewp_transcripts.config import SpeechConfig
from ewp_transcripts.gui_library import GuiLibrary
from ewp_transcripts.input_options import recording_identity, stream_choices
from ewp_transcripts.user_asset_names import dictionary_destination, profile_filename
from ewp_transcripts.web_projects import GuiProjects, ProjectCatalog
from ewp_transcripts.web_workspaces import (
    _FIELD_NAMES,
    GuiWorkspaceController,
    GuiWorkspaceDocument,
    workspace_filename,
)

PROFILE_LIMIT = 16 * 1024 * 1024


class GuiPreferences(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    locale: Literal["en", "pl"] = "en"
    theme: Literal["system", "light", "dark"] = "system"
    defaultPalette: str = Field(default="configured", min_length=1, max_length=80)
    titleBarMode: Literal["system", "application", "custom"] = "system"
    titleBarColor: str = Field(default="#24485c", pattern=r"^#[a-fA-F0-9]{6}$")
    showEta: bool = False
    playbackSpeed: float = 1
    reviewLayout: Literal["one", "all"] = "one"
    translationLayout: Literal["few", "all"] = "few"
    dictionaryDirectory: str = Field(default="dictionaries", max_length=4096)

    @field_validator("playbackSpeed")
    @classmethod
    def supported_speed(cls, value: float) -> float:
        if not 0.25 <= value <= 4:
            raise ValueError("Unsupported playback speed")
        return value


class ProfileDictionary(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    source_path: str = Field(max_length=4096)
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    payload: str = Field(max_length=PROFILE_LIMIT)
    hidden: bool = False


class GuiUserProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile_version: Literal[1] = 1
    name: str = Field(min_length=1, max_length=100)
    saved_at: datetime
    preferences: GuiPreferences
    fields: dict[str, str | bool | int] = Field(default_factory=dict)
    workspaces: tuple[GuiWorkspaceDocument, ...] = Field(default=(), max_length=50)
    dictionaries: tuple[ProfileDictionary, ...] = Field(default=(), max_length=200)
    palettes: dict[str, list[str]] = Field(default_factory=dict, max_length=50)
    projects: ProjectCatalog = Field(default_factory=ProjectCatalog)


def _portable_fields(fields: dict[str, Any]) -> None:
    for key, value in fields.items():
        if key not in _FIELD_NAMES or type(value) not in (str, int, bool):
            raise ValueError("Profile contains unsupported workspace fields")
        if isinstance(value, str) and len(value) > 4096:
            raise ValueError("Profile workspace field is too long")
        if key in {"correction-endpoint", "translation-endpoint"} and isinstance(value, str):
            url = urlsplit(value)
            if (
                url.username
                or url.password
                or any(
                    name.lower() in {"key", "api_key", "apikey", "token", "secret", "access_token"}
                    for name, _ in parse_qsl(url.query)
                )
            ):
                raise ValueError("Profile API endpoints must not contain credentials")


def _portable_workspace(workspace: GuiWorkspaceDocument) -> None:
    """Validate structure now; normal workspace Load still validates every live path/hash."""
    UUID(workspace.workspace_id)
    if not 1 <= len(workspace.name.strip()) <= 100 or len(workspace.current_step) > 100:
        raise ValueError("Profile workspace identity is invalid")
    _portable_fields(workspace.fields)
    if len(workspace.staged_jobs) > 50 or len(workspace.terminal_jobs) > 50:
        raise ValueError("Profile workspace queue is too large")
    required = {
        "input_path",
        "output_directory",
        "planned_job_id",
        "planned_result_path",
        "source_sha256",
        "language",
        "speaker_count",
    }
    for job in workspace.staged_jobs:
        if not required.issubset(job) or set(job) - required - {
            "group_sources",
            "selected_streams",
            "recording_id",
            "speech",
            "project_audio",
        }:
            raise ValueError("Profile workspace staged job is invalid")
        if "project_audio" in job and type(job["project_audio"]) is not bool:
            raise ValueError("Profile workspace audio setting is invalid")
        if any(
            not isinstance(job[key], str) or len(job[key]) > 4096
            for key in required - {"speaker_count"}
        ):
            raise ValueError("Profile workspace staged job is invalid")
        if job["language"] not in {"pl", "en", "auto"} or len(job["source_sha256"]) != 64:
            raise ValueError("Profile workspace staged job is invalid")
        count = job["speaker_count"]
        if count != "auto" and (type(count) is not int or not 1 <= count <= 32):
            raise ValueError("Profile workspace staged job is invalid")
        SpeechConfig.model_validate(job.get("speech", {}))
        recording_identity(job.get("recording_id"))
        group = job.get("group_sources", {})
        stream_choices(
            job.get("selected_streams", {}),
            [job["input_path"], *(group if isinstance(group, dict) else {})],
        )
        if (
            not isinstance(group, dict)
            or len(group) > 6
            or any(
                not isinstance(path, str)
                or not isinstance(digest, str)
                or len(path) > 4096
                or len(digest) != 64
                for path, digest in group.items()
            )
        ):
            raise ValueError("Profile workspace grouped source is invalid")
    if any(
        job.status not in {"completed", "failed", "cancelled"} for job in workspace.terminal_jobs
    ):
        raise ValueError("Profiles cannot contain running queue jobs")


def _without_runtime(workspace: GuiWorkspaceDocument) -> GuiWorkspaceDocument:
    version = 5 if workspace.queue_paused else 4 if workspace.pending_plans else 3
    if any(item.track_group or item.recording_id_draft for item in workspace.pending_media):
        version = 6
    return workspace.model_copy(
        update={
            "workspace_version": version,
            "fields": {
                key: False
                if key in {"correction-allow-remote", "translation-allow-remote"}
                else value
                for key, value in workspace.fields.items()
            },
            "terminal_jobs": tuple(
                job.model_copy(update={"error": None, "runtime_progress": None})
                for job in workspace.terminal_jobs
            ),
        }
    )


def _profile_snapshots(
    workspaces: tuple[GuiWorkspaceDocument, ...],
) -> tuple[tuple[GuiWorkspaceDocument, ...], int]:
    """Export one latest snapshot per identity; retain genuinely ambiguous ties.

    Recovery and user-selected catalogs can both contain the same workspace. Their
    timestamps describe successive saves, not separate workspaces. Equal-time
    differing content cannot be ordered safely: retain that version under a stable
    derived identity instead of dropping it or making our own export unimportable.
    Original catalog files are never modified here.
    """
    groups: dict[str, list[GuiWorkspaceDocument]] = {}
    for workspace in workspaces:
        clean = _without_runtime(workspace)
        groups.setdefault(clean.workspace_id, []).append(clean)
    used = set(groups)
    result = []
    recovered = 0
    for identifier, copies in groups.items():

        def instant(item: GuiWorkspaceDocument) -> datetime:
            value = item.saved_at
            return (value if value.tzinfo else value.replace(tzinfo=UTC)).astimezone(UTC)

        latest = max(instant(item) for item in copies)
        variants = {}
        for item in copies:
            if instant(item) != latest:
                continue
            data = item.model_dump(mode="json")
            data["saved_at"] = instant(item).isoformat()
            encoded = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            variants[encoded] = item
        for index, (encoded, item) in enumerate(sorted(variants.items())):
            if index:
                digest = hashlib.sha256(encoded.encode()).hexdigest()
                salt = 0
                while True:
                    variant_id = str(
                        uuid5(NAMESPACE_URL, f"ewp-profile-snapshot:{identifier}:{digest}:{salt}")
                    )
                    if variant_id not in used:
                        break
                    salt += 1
                used.add(variant_id)
                item = item.model_copy(
                    update={
                        "workspace_id": variant_id,
                        "name": f"{item.name[:70]} · {variant_id[:8]}",
                    }
                )
                recovered += 1
            result.append(item)
    return tuple(result), recovered


class GuiProfileController:
    def __init__(
        self,
        *,
        state_directory: Path,
        workspaces: GuiWorkspaceController,
        library: GuiLibrary,
        projects: GuiProjects | None = None,
        profile_directory: Path | None = None,
        dictionary_directory: Path | None = None,
    ) -> None:
        self.directory = state_directory
        self.profile_directory = profile_directory or state_directory
        self.selection_path = state_directory / "active-profile.json"
        self.legacy_path = self.profile_directory / "user-profile.json"
        self.dictionary_directory = dictionary_directory or state_directory / "profile-dictionaries"
        self.workspaces, self.library = workspaces, library
        self.projects = projects
        self._lock = threading.RLock()

    @property
    def path(self) -> Path:
        if not self.selection_path.exists():
            return self.legacy_path
        _check_import_path(self.selection_path)
        if self.selection_path.stat().st_size > 4096:
            raise ValueError("Saved profile selection is invalid")
        selected = json.loads(self.selection_path.read_text(encoding="utf-8"))
        filename = selected.get("filename") if isinstance(selected, dict) else None
        if (
            not isinstance(filename, str)
            or set(selected) != {"filename"}
            or not filename.endswith(".json")
            or any(c in filename for c in "/\\:\x00")
            or len(filename.encode("utf-8")) > 220
            or profile_filename(filename[:-5]) != filename
        ):
            raise ValueError("Saved profile selection is invalid")
        path = self.profile_directory / filename
        _check_import_path(path)
        return path

    def profile_path(self, name: str) -> Path:
        path = self.profile_directory / profile_filename(name)
        _check_import_path(path)
        if path.exists():
            previous = self.validate(json.loads(path.read_bytes()))
            if (
                unicodedata.normalize("NFC", previous.name).casefold()
                != unicodedata.normalize("NFC", name).casefold()
            ):
                raise ValueError("That profile filename is used by a different named profile")
        return path

    def _selection(self, path: Path) -> bytes:
        _check_import_path(self.selection_path)
        return (json.dumps({"filename": path.name}) + "\n").encode()

    def migrate_legacy_snapshot(self, previous: Path) -> None:
        if self.selection_path.exists():
            return
        source = self.legacy_path if self.legacy_path.exists() else previous
        _check_import_path(source)
        if not source.is_file() or source.stat().st_size > PROFILE_LIMIT:
            return
        raw = source.read_bytes()
        profile = self.validate(json.loads(raw))
        target = self.profile_path(profile.name)
        writes = {self.selection_path: self._selection(target)}
        if not target.exists():
            writes[target] = raw
        _publish_import(writes)

    @staticmethod
    def validate(document: dict[str, Any]) -> GuiUserProfile:
        if len(json.dumps(document, ensure_ascii=False).encode()) > PROFILE_LIMIT:
            raise ValueError("User profile exceeds the 16 MiB limit")
        try:
            profile = GuiUserProfile.model_validate(document)
        except ValidationError:
            raise ValueError("User profile contains invalid or unsupported settings") from None
        if not profile.name.strip() or any(ord(char) < 32 for char in profile.name):
            raise ValueError("User profile name is invalid")
        _portable_fields(profile.fields)
        for workspace in profile.workspaces:
            _portable_workspace(workspace)
        for item in profile.dictionaries:
            _, digest = GuiLibrary.dictionary_identity(item.payload)
            if digest != item.sha256:
                raise ValueError("Profile dictionary hash does not match its contents")
        for name, colors in profile.palettes.items():
            if not name.strip() or len(name) > 80 or not 1 <= len(colors) <= 32:
                raise ValueError("Profile palette is invalid")
            if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in colors):
                raise ValueError("Profile palette is invalid")
        return profile.model_copy(
            update={
                "fields": {
                    key: False
                    if key in {"correction-allow-remote", "translation-allow-remote"}
                    else value
                    for key, value in profile.fields.items()
                },
                "workspaces": tuple(_without_runtime(item) for item in profile.workspaces),
                "palettes": {
                    name: [color.upper() for color in colors]
                    for name, colors in profile.palettes.items()
                },
            }
        )

    def capture(
        self,
        *,
        name: str,
        preferences: dict[str, Any],
        fields: dict[str, Any],
        workspaces: tuple[GuiWorkspaceDocument, ...],
        dictionary_paths: list[str],
    ) -> GuiUserProfile:
        with self._lock, self.workspaces._publication_lock, self.library._lock:
            return self._capture(
                name=name,
                preferences=preferences,
                fields=fields,
                workspaces=workspaces,
                dictionary_paths=dictionary_paths,
            )

    def _capture(
        self,
        *,
        name: str,
        preferences: dict[str, Any],
        fields: dict[str, Any],
        workspaces: tuple[GuiWorkspaceDocument, ...],
        dictionary_paths: list[str],
    ) -> GuiUserProfile:
        # Validate all copies before reconciliation, including copies not exported.
        for workspace in workspaces:
            _portable_workspace(workspace)
        workspaces, _ = _profile_snapshots(workspaces)
        dictionaries = []
        for path in dict.fromkeys(dictionary_paths):
            exported = self.library.export_dictionary(path)
            dictionaries.append(
                {
                    "source_path": path,
                    "payload": exported["payload"],
                    "sha256": exported["sha256"],
                    "hidden": self.library.hidden(path, exported["sha256"]),
                }
            )
        palettes = {
            item["id"]: item["colors"]
            for item in self.library.profiles()["profiles"]
            if item["custom"]
        }
        profile = self.validate(
            {
                "name": name.strip(),
                "saved_at": datetime.now(UTC).isoformat(),
                "preferences": preferences,
                "fields": fields,
                "workspaces": [item.model_dump(mode="json") for item in workspaces],
                "dictionaries": dictionaries,
                "palettes": palettes,
                "projects": self.projects.catalog().model_dump(mode="json")
                if self.projects
                else {},
            }
        )
        profile = profile.model_copy(
            update={"workspaces": tuple(_without_runtime(item) for item in profile.workspaces)}
        )
        destination = self.profile_path(profile.name)
        _publish_import(
            {
                destination: (profile.model_dump_json(indent=2) + "\n").encode(),
                self.selection_path: self._selection(destination),
            }
        )
        return profile

    def load(self) -> dict[str, Any]:
        if self.path.is_symlink() or not self.path.is_file():
            raise ValueError("No user profile has been saved on this computer")
        return self.restore(json.loads(self.path.read_text(encoding="utf-8")))

    def restore(self, document: dict[str, Any]) -> dict[str, Any]:
        profile = self.validate(document)
        # Shared publication locks also protect against ordinary workspace/library writers.
        with ExitStack() as locks:
            locks.enter_context(self._lock)
            locks.enter_context(self.workspaces._publication_lock)
            locks.enter_context(self.library._lock)
            if self.projects is not None:
                locks.enter_context(self.projects._lock)
            return self._restore(profile)

    def _restore(self, profile: GuiUserProfile) -> dict[str, Any]:
        writes: dict[Path, bytes] = {}

        def plan(path: Path, document: dict[str, Any]) -> None:
            writes[path] = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode()

        profile_path = self.profile_path(profile.name)
        for path in (profile_path, self.selection_path, self.library._state):
            _check_import_path(path)
        if self.projects is not None:
            _check_import_path(self.projects.path)
            plan(
                self.projects.path,
                self.projects.merged_catalog(profile.projects).model_dump(mode="json"),
            )
        library = self.library._read()
        palette_names: dict[str, str] = {}
        existing = {item["id"]: item for item in self.library.profiles()["profiles"]}
        for name, colors in profile.palettes.items():
            target = name
            suffix = hashlib.sha256(json.dumps(colors).encode()).hexdigest()[:8]
            counter = 0
            while target in existing and (
                not existing[target]["custom"] or existing[target]["colors"] != colors
            ):
                counter += 1
                target = f"{name[:60]}-{suffix}" + (f"-{counter}" if counter > 1 else "")
            self.library.validate_profile(name=target, colors=colors)
            palette_names[name] = target
            existing[target] = {"custom": True, "colors": colors}
            library["profiles"][target] = colors

        paths: dict[str, str] = {}
        for item in profile.dictionaries:
            identifier, _ = self.library.dictionary_identity(item.payload)
            _check_import_path(self.dictionary_directory / item.sha256 / f"{identifier}.json")
            root = self.library._resolve(str(self.dictionary_directory), directory=True)
            destination = dictionary_destination(root, item.payload, preserve_conflict=True)
            destination = (
                self.library.matching_edition(self.dictionary_directory, identifier, item.sha256)
                or destination
            )
            _check_import_path(destination)
            raw = item.payload.encode("utf-8")
            if destination.exists():
                if destination.read_bytes() != raw:
                    raise ValueError("Imported dictionary conflicts with existing bytes")
            else:
                writes[destination] = raw
            paths[item.source_path] = str(destination)
            hidden_key = [str(destination), item.sha256]
            library["hidden"] = [
                entry
                for entry in library["hidden"]
                if (
                    entry[1] != item.sha256
                    if self.library.default_directory
                    else entry != hidden_key
                )
            ]
            if item.hidden:
                library["hidden"].append(hidden_key)
        plan(self.library._state, library)

        def remap(fields: dict[str, str | bool | int]) -> dict[str, str | bool | int]:
            result = dict(fields)
            for key in ("correction-dictionary", "translation-dictionary", "dictionary-previous"):
                value = fields.get(key)
                if isinstance(value, str):
                    result[key] = paths.get(value, value)
            value = fields.get("gui-palette-profile")
            if isinstance(value, str):
                result["gui-palette-profile"] = palette_names.get(value, value)
            return result

        aliases_path = self.directory / "profile-workspaces.json"
        _check_import_path(aliases_path)
        aliases = (
            json.loads(aliases_path.read_text(encoding="utf-8")) if aliases_path.exists() else {}
        )
        if not isinstance(aliases, dict) or len(aliases) > 10000:
            raise ValueError("Imported workspace identity catalog is invalid")
        for source, target in aliases.items():
            if not isinstance(source, str) or not isinstance(target, str):
                raise ValueError("Imported workspace identity catalog is invalid")
            UUID(source)
            UUID(target)
        normalized, recovered_snapshots = _profile_snapshots(profile.workspaces)
        snapshots = [*normalized]
        settings_id = str(uuid5(NAMESPACE_URL, "ewp-profile-settings:" + profile.name))
        add_settings = bool(profile.fields) and not any(
            item.workspace_id == settings_id for item in snapshots
        )
        if add_settings:
            snapshots.append(
                GuiWorkspaceDocument(
                    workspace_id=settings_id,
                    name=profile.name[:80] + " · settings",
                    saved_at=profile.saved_at,
                    current_step="workspace-heading",
                    fields=profile.fields,
                )
            )
        existing_work = self.workspaces.documents()
        used_names = {
            unicodedata.normalize("NFC", item.name.strip()).casefold() for item in existing_work
        }
        imported: dict[str, GuiWorkspaceDocument] = {}
        incoming: dict[str, GuiWorkspaceDocument] = {}
        preserved = renamed = 0
        for workspace in snapshots:
            sanitized = _without_runtime(workspace)
            source_id = sanitized.workspace_id
            if source_id in incoming:
                if incoming[source_id] != sanitized:
                    raise ValueError("Profile contains conflicting snapshots of one workspace")
                continue
            incoming[source_id] = sanitized
            identifier = aliases.get(source_id, source_id)
            previous = self.workspaces.document_path(identifier)
            if not previous.exists() and source_id not in aliases:
                # Recognize the content-derived IDs used by releases through 0.27.0.
                legacy = sanitized.model_dump(mode="json")
                if add_settings and source_id == settings_id:
                    legacy["workspace_id"] = str(uuid5(NAMESPACE_URL, "ewp-profile-current-fields"))
                legacy_id = str(
                    uuid5(NAMESPACE_URL, json.dumps(legacy, sort_keys=True, ensure_ascii=False))
                )
                legacy_path = self.workspaces.document_path(legacy_id)
                if legacy_path.exists():
                    identifier, previous = legacy_id, legacy_path
                    aliases[source_id] = identifier
            _check_import_path(previous)
            candidate = sanitized.model_copy(
                update={"workspace_id": identifier, "fields": remap(sanitized.fields)}
            )
            if previous.exists():
                current = self.workspaces._read(previous)
                if current.workspace_id != identifier:
                    raise ValueError("Saved workspace identity does not match its file")
                if current != candidate:
                    preserved += 1
                imported[identifier] = current
                continue  # Local edits, names and timestamps always win a merge.
            name = candidate.name.strip()
            counter = 0
            while unicodedata.normalize("NFC", name).casefold() in used_names:
                counter += 1
                name = f"{candidate.name[:72].strip()} · {identifier[:8]}" + (
                    f"-{counter}" if counter > 1 else ""
                )
            renamed += name != candidate.name
            used_names.add(unicodedata.normalize("NFC", name).casefold())
            candidate = candidate.model_copy(update={"name": name})
            destination = self.workspaces.state_directory / workspace_filename(name, identifier)
            _check_import_path(destination)
            if destination.exists() or destination in writes:
                raise ValueError("Imported workspace destination is already occupied")
            plan(destination, candidate.model_dump(mode="json"))
            imported[identifier] = candidate
        if aliases:
            plan(aliases_path, aliases)
        preferences = profile.preferences.model_dump()
        preferences["defaultPalette"] = palette_names.get(
            profile.preferences.defaultPalette, profile.preferences.defaultPalette
        )
        if profile.dictionaries:
            preferences["dictionaryDirectory"] = str(self.dictionary_directory)
        restored = profile.model_copy(
            update={
                "preferences": GuiPreferences.model_validate(preferences),
                "workspaces": normalized,
            }
        )
        plan(profile_path, restored.model_dump(mode="json"))
        writes[self.selection_path] = self._selection(profile_path)
        _publish_import(writes)
        return {
            "consolidated_workspaces": len(profile.workspaces) - len(normalized),
            "recovered_snapshots": recovered_snapshots,
            "profile": restored.model_dump(mode="json"),
            "filename": profile_path.name,
            "imported_workspaces": len(imported),
            "imported_dictionaries": len(paths),
            "preserved_workspaces": preserved,
            "renamed_workspaces": renamed,
        }

    @staticmethod
    def _write(path: Path, document: dict[str, Any]) -> None:
        _check_import_path(path)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".profile-")
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(document, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def _check_import_path(path: Path) -> None:
    if any(parent.is_symlink() or parent.is_junction() for parent in (path, *path.parents)):
        raise ValueError("Profile destination cannot be a symlink")
    if path.exists() and not path.is_file():
        raise ValueError("Profile destination is not a regular file")


def _publish_import(writes: dict[Path, bytes]) -> None:
    """Stage all files before publication; roll back completed writes on an IO failure.

    Each replacement is atomic. This is not a power-loss-atomic multi-file filesystem.
    Caller holds the workspace, library and project publication locks throughout.
    """
    staged: dict[Path, Path] = {}
    backups: dict[Path, Path] = {}
    committed: list[Path] = []
    keep_backups = False

    def stage(path: Path, raw: bytes) -> Path:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".profile-")
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
        return temporary

    try:
        for path, raw in writes.items():
            _check_import_path(path)
            if path.exists():
                previous = path.read_bytes()
                if previous == raw:
                    continue
                backups[path] = stage(path, previous)
            staged[path] = stage(path, raw)
        for path, temporary in staged.items():
            os.replace(temporary, path)
            committed.append(path)
    except BaseException:
        try:
            for path in reversed(committed):
                if path in backups:
                    os.replace(backups[path], path)
                else:
                    path.unlink()
        except OSError:
            keep_backups = True
            raise OSError(
                "Profile import rollback failed; preserve .profile- backup files before retrying"
            ) from None
        raise
    finally:
        for temporary in staged.values():
            temporary.unlink(missing_ok=True)
        if not keep_backups:
            for temporary in backups.values():
                temporary.unlink(missing_ok=True)
