"""Durable GUI profiles and dictionaries, independent of results and app versions."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from contextlib import suppress
from pathlib import Path

from ewp_transcripts.gui_library import GuiLibrary
from ewp_transcripts.user_asset_names import dictionary_destination
from ewp_transcripts.web_profiles import PROFILE_LIMIT, GuiProfileController


def _unlinked(path: Path) -> bool:
    return not any(p.is_symlink() or p.is_junction() for p in (path, *path.parents))


def _json_files(root: Path) -> Iterator[Path]:
    """Never traverse links or scan media/model trees during legacy discovery."""
    if not _unlinked(root) or not root.is_dir():
        return
    count = 0
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if _unlinked(Path(directory) / d))
        for name in sorted(files):
            path = Path(directory) / name
            if path.suffix != ".json" or not _unlinked(path) or not path.is_file():
                continue
            count += 1
            if count > 1000:
                return
            if path.stat().st_size <= PROFILE_LIMIT:
                yield path


class GuiUserStorage:
    def __init__(self, state_directory: Path) -> None:
        managed = os.environ.get("EWP_GUI_STATE_DIR", "").strip()
        self.root = (
            state_directory.parent
            if managed and state_directory.name == "work-state"
            else state_directory
        )
        self.profiles = self.root / "profiles"
        self.dictionaries = self.root / "dictionaries"
        self.state = state_directory
        for directory in (self.profiles, self.dictionaries):
            if not _unlinked(directory):
                raise ValueError("User storage directories must not be linked")
            directory.mkdir(mode=0o700, parents=True, exist_ok=True)

    def migrate(self, profiles: GuiProfileController, library: GuiLibrary) -> None:
        """Copy validated editions; never delete originals or overwrite new user files."""
        with suppress(ValueError, OSError):
            profiles.migrate_legacy_snapshot(self.state / "user-profile.json")
        roots = [
            Path(__file__).parent / "resources/dictionaries",
            self.state / "profile-dictionaries",
            self.root / "outputs/dictionaries",
            self.dictionaries / ".editions",
        ]
        # Managed launch runs from versions/<version>/app. Added user files are not
        # distribution files; their location must not become the next default catalog.
        if os.environ.get("EWP_GUI_STATE_DIR"):
            versions = self.root / "versions"
            if _unlinked(versions) and versions.is_dir():
                roots.extend(p / "app/dictionaries" for p in sorted(versions.iterdir())[:100])
        roots.extend(
            p
            for p in self.dictionaries.iterdir()
            if len(p.name) == 64 and all(c in "0123456789abcdef" for c in p.name)
        )
        hidden = library._read().get("hidden", [])
        changed = False
        inspected = copied_bytes = 0
        for source_root in roots:
            for source in _json_files(source_root):
                inspected += 1
                if inspected > 1000 or copied_bytes > 64 * 1024 * 1024:
                    break
                try:
                    raw = source.read_bytes()
                    if copied_bytes + len(raw) > 64 * 1024 * 1024:
                        break
                    _, digest = GuiLibrary.dictionary_identity(raw.decode("utf-8"))
                    destination = dictionary_destination(
                        self.dictionaries, raw.decode("utf-8"), preserve_conflict=True
                    )
                    if not _unlinked(destination):
                        raise ValueError("Dictionary migration destination must not be linked")
                    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                    if not destination.exists():
                        GuiLibrary._publish(destination, raw)
                    elif destination.read_bytes() != raw:
                        raise ValueError("Dictionary migration destination conflicts")
                    copied_bytes += len(raw)
                    if [str(source), digest] in hidden and [str(destination), digest] not in hidden:
                        hidden.append([str(destination), digest])
                        changed = True
                except (ValueError, OSError, UnicodeError):
                    continue
        if changed:
            with library._lock:
                document = library._read()
                document["hidden"] = hidden
                library._write(document)

    def locations(self, profiles: GuiProfileController | None = None) -> dict[str, str]:
        locations = {"profiles": str(self.profiles), "dictionaries": str(self.dictionaries)}
        if profiles is not None:
            with suppress(ValueError, OSError):
                path = profiles.path
                if path.is_file() and path.stat().st_size <= PROFILE_LIMIT:
                    profile = profiles.validate(json.loads(path.read_bytes()))
                    locations["profile_name"] = profile.name
                    locations["profile_filename"] = path.name
        return locations
