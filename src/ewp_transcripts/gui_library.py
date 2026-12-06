"""Local dictionary editions and named color profiles, without changing past artifacts."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from collections.abc import Callable
from pathlib import Path
from threading import RLock
from typing import Any

from pydantic import ValidationError

from ewp_transcripts.config import (
    EWP_BRAND_PROFILE,
    EWP_BRAND_PROFILE_ALIASES,
    EXAMPLE_YTT_PALETTE,
    SubtitlesConfig,
)
from ewp_transcripts.correction_dictionary import ProjectCorrectionDictionary
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.translation_dictionary import ProjectTranslationDictionary
from ewp_transcripts.user_asset_names import dictionary_destination


class GuiLibrary:
    def __init__(
        self,
        *,
        state_directory: Path,
        resolve_path: Callable[..., Path],
        subtitles: SubtitlesConfig,
        default_directory: Path | None = None,
    ) -> None:
        self._state = state_directory / "library.json"
        self._resolve = resolve_path
        self._subtitles = subtitles
        self._lock = RLock()
        self.default_directory = default_directory

    def directory(self, raw: str) -> Path:
        selected = (
            str(self.default_directory)
            if self.default_directory and raw.strip() in {"", "dictionaries"}
            else raw
        )
        return self._resolve(selected, directory=True)

    def _read(self) -> dict[str, Any]:
        if not self._state.exists():
            return {"hidden": [], "profiles": {}}
        document: dict[str, Any] = json.loads(self._state.read_text(encoding="utf-8"))
        return document

    def _write(self, document: dict[str, Any]) -> None:
        self._state.parent.mkdir(parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(dir=self._state.parent, prefix=".library-")
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(document, handle, ensure_ascii=False, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self._state)
        finally:
            temporary.unlink(missing_ok=True)

    def hidden(self, path: str, digest: str) -> bool:
        with self._lock:
            hidden = self._read()["hidden"]
            return (
                any(item[1] == digest for item in hidden)
                if self.default_directory
                else [path, digest] in hidden
            )

    def visibility(self, *, path: str, digest: str, visible: bool) -> dict[str, Any]:
        source = self._resolve(path)
        self.view(str(source))  # Only valid dictionary documents may be hidden.
        if sha256_file(source) != digest:
            raise ValueError("Dictionary changed; refresh the library before removing it")
        with self._lock:
            document = self._read()
            key = [str(source), digest]
            document["hidden"] = [
                item
                for item in document["hidden"]
                if (item[1] != digest if self.default_directory else item != key)
            ]
            if not visible:
                document["hidden"].append(key)
            self._write(document)
        return {"path": str(source), "visible": visible}

    def view(self, path: str) -> dict[str, Any]:
        source = self._resolve(path)
        payload = source.read_bytes()
        raw = json.loads(payload)
        if not isinstance(raw, dict):
            raise ValueError("Dictionary document must be a JSON object")
        kind = "translation" if "source_language" in raw else "correction"
        model = (
            ProjectTranslationDictionary if kind == "translation" else ProjectCorrectionDictionary
        )
        dictionary = model.model_validate_json(payload)
        return {
            "path": str(source),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "kind": kind,
            "document": dictionary.model_dump(mode="json"),
        }

    @staticmethod
    def dictionary_identity(payload: str) -> tuple[str, str]:
        """Validate an exchanged edition without rewriting its bytes/provenance."""
        raw = json.loads(payload)
        if not isinstance(raw, dict):
            raise ValueError("Dictionary document must be a JSON object")
        model = (
            ProjectTranslationDictionary
            if "source_language" in raw
            else ProjectCorrectionDictionary
        )
        try:
            parsed = model.model_validate_json(payload)
        except ValidationError:
            raise ValueError(
                "Dictionary document does not match a supported dictionary format"
            ) from None
        if len(parsed.dictionary_id) > 180:
            raise ValueError("Dictionary ID is too long for a portable file")
        return parsed.dictionary_id, hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def import_dictionary(self, *, payload: str, directory: str) -> dict[str, Any]:
        identifier, digest = self.dictionary_identity(payload)
        root = self.directory(directory)
        root.mkdir(parents=True, exist_ok=True)
        destination = (
            dictionary_destination(root, payload)
            if self.default_directory
            else root / f"{identifier}.json"
        )
        with self._lock:
            destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if destination.is_symlink():
                raise ValueError("Dictionary destination cannot be a symlink")
            if destination.exists():
                if sha256_file(destination) != digest:
                    raise ValueError(
                        "That dictionary ID already exists with different content; "
                        "import into another directory or create a new version"
                    )
            else:
                self._publish(destination, payload.encode("utf-8"))
        return self.view(str(destination))

    def export_dictionary(self, path: str) -> dict[str, str]:
        source = self._resolve(path)
        payload = source.read_bytes().decode("utf-8")
        identifier, digest = self.dictionary_identity(payload)
        return {"filename": f"{identifier}.json", "payload": payload, "sha256": digest}

    @staticmethod
    def matching_edition(directory: Path, identifier: str, digest: str) -> Path | None:
        """Reuse a durable exact edition on profile import, without following links."""
        if any(p.is_symlink() or p.is_junction() for p in (directory, *directory.parents)):
            raise ValueError("Dictionary directory must not be linked")
        inspected = 0
        for parent, dirs, files in os.walk(directory, followlinks=False):
            dirs[:] = sorted(
                d
                for d in dirs
                if not (Path(parent) / d).is_symlink() and not (Path(parent) / d).is_junction()
            )
            inspected += len(files)
            if inspected > 1000:
                break
            path = Path(parent) / f"{identifier}.json"
            if (
                path.name in files
                and not path.is_symlink()
                and not path.is_junction()
                and path.is_file()
                and path.stat().st_size <= 16 * 1024 * 1024
                and sha256_file(path) == digest
            ):
                return path
        return None

    def edition(
        self, *, document: dict[str, Any], directory: str, previous_path: str, previous_sha256: str
    ) -> dict[str, Any]:
        """Publish a distinct validated ID with a manual-edit provenance manifest."""
        previous = self.view(previous_path) if previous_path else None
        if previous and previous["sha256"] != previous_sha256:
            raise ValueError("Dictionary changed; reopen it before saving a new version")
        kind = "translation" if "source_language" in document else "correction"
        if previous and kind != previous["kind"]:
            raise ValueError("An edited edition must keep the dictionary kind")
        if previous and document.get("dictionary_id") == previous["document"]["dictionary_id"]:
            raise ValueError(
                "Use a new dictionary ID for this version; existing editions are immutable"
            )
        if kind == "translation" and document.get("source_language") == document.get(
            "target_language"
        ):
            raise ValueError("Translation dictionary languages must differ")
        manifest = {
            "method": "manual-dictionary-edit",
            "previous_sha256": previous_sha256 or None,
            "document": document,
        }
        manifest_bytes = (
            json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        ).encode()
        manifest_hash = hashlib.sha256(manifest_bytes).hexdigest()
        edited = dict(document)
        if kind == "correction":
            edited["proposal_sha256"] = manifest_hash
        model = (
            ProjectTranslationDictionary if kind == "translation" else ProjectCorrectionDictionary
        )
        dictionary = model.model_validate_json(json.dumps(edited))
        root = self.directory(directory)
        root.mkdir(parents=True, exist_ok=True)
        output = (
            dictionary_destination(root, dictionary.model_dump_json(indent=2) + "\n")
            if self.default_directory
            else root / f"{dictionary.dictionary_id}.json"
        )
        # Serialize GUI writers and never replace published bytes, even after a race.
        with self._lock:
            if output.exists():
                raise ValueError("That dictionary ID already exists; choose a new version ID")
            provenance = root / ".edits"
            provenance.mkdir(exist_ok=True)
            manifest_path = provenance / f"{manifest_hash}.json"
            try:
                self._publish(manifest_path, manifest_bytes)
            except FileExistsError:
                if manifest_path.read_bytes() != manifest_bytes:
                    raise ValueError("Dictionary edit provenance conflict") from None
            output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            self._publish(output, (dictionary.model_dump_json(indent=2) + "\n").encode())
        return self.view(str(output))

    @staticmethod
    def _publish(path: Path, payload: bytes) -> None:
        """Publish complete immutable bytes atomically; link never overwrites an edition."""
        descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".edition-")
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)

    def profiles(self) -> dict[str, Any]:
        with self._lock:
            custom = self._read()["profiles"]
        profiles: list[dict[str, Any]] = []
        used_ids = set(custom)
        used_names: set[str] = set()

        def configured(name: str, identifier: str, colors: tuple[str, ...]) -> None:
            while identifier in used_ids:
                identifier = "configured:" + identifier
            used_ids.add(identifier)
            used_names.add(name)
            profiles.append(
                {"id": identifier, "name": name, "colors": list(colors), "custom": False}
            )

        # Stable configured/brand IDs preserve old workspaces; the example is independent
        # of explicitly configured production colors, which remain a separate choice.
        configured("Example default", "configured", EXAMPLE_YTT_PALETTE)
        if self._subtitles.ytt_speaker_palette != EXAMPLE_YTT_PALETTE:
            configured("Configured palette", "production", self._subtitles.ytt_speaker_palette)
        brand_key = next(
            (
                name
                for name in EWP_BRAND_PROFILE_ALIASES
                if name in self._subtitles.ytt_color_profiles
            ),
            None,
        )
        for name, colors in self._subtitles.ytt_color_profiles.items():
            configured(
                EWP_BRAND_PROFILE if name == brand_key else name,
                "brand" if name == brand_key else name,
                colors,
            )
        for name, colors in custom.items():
            profiles.append(
                {
                    "id": name,
                    "name": f"{name} (saved)" if name in used_names else name,
                    "colors": colors,
                    "custom": True,
                }
            )
        return {"profiles": profiles}

    def validate_profile(self, *, name: str, colors: list[str]) -> None:
        """Check a custom palette before any profile-import side effects."""
        if name != name.strip():
            raise ValueError("Profile name must not have surrounding whitespace")
        if not name or len(name) > 80 or any(ord(char) < 32 for char in name):
            raise ValueError("Profile name must contain 1–80 printable characters")
        if name in {
            "Example default",
            "Configured palette",
            "Configured production",
            *EWP_BRAND_PROFILE_ALIASES,
            "configured",
            "brand",
            *self._subtitles.ytt_color_profiles,
        }:
            raise ValueError("Use a custom name to preserve configured profiles")
        if name in {
            profile["id"] for profile in self.profiles()["profiles"] if not profile["custom"]
        }:
            raise ValueError("Use a custom name to preserve configured profiles")
        if not 1 <= len(colors) <= 32 or not all(
            re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in colors
        ):
            raise ValueError("A profile needs 1–32 colors in #RRGGBB format")

    def save_profile(self, *, name: str, colors: list[str]) -> dict[str, Any]:
        name = name.strip()
        self.validate_profile(name=name, colors=colors)
        with self._lock:
            document = self._read()
            document["profiles"][name] = [color.upper() for color in colors]
            self._write(document)
        return self.profiles()
