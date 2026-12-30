"""Hash-bound, session-private audio previews with bounded byte-range streaming."""

from __future__ import annotations

import os
import re
import secrets
import tempfile
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, BinaryIO
from uuid import uuid4

from ewp_transcripts.domain import WorkDirectory
from ewp_transcripts.domain.errors import ApplicationError
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.media.ffmpeg import mix_working_audio, prepare_working_audio
from ewp_transcripts.project_audio import playable_wave, stored_tracks
from ewp_transcripts.web_workflows import require_completed_canonical_result
from ewp_transcripts.workdirs import allocate_work_directory, cleanup_work_directory


def media_byte_range(value: str | None, size: int) -> tuple[int, int]:
    """Return inclusive bounds; reject malformed, multipart and unsatisfiable ranges."""
    if value is None:
        return 0, size - 1
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", value)
    if match is None or size <= 0:
        raise ValueError("Unsatisfiable audio byte range")
    first, last = match.groups()
    if not first:
        if not last or int(last) == 0:
            raise ValueError("Unsatisfiable audio byte range")
        return max(0, size - int(last)), size - 1
    start = int(first)
    end = min(int(last), size - 1) if last else size - 1
    if start > end:
        raise ValueError("Unsatisfiable audio byte range")
    return start, end


class GuiMediaController:
    """Keep one decoded preview, never expose a browser-supplied filesystem URL."""

    def __init__(self, *, resolve_path: Callable[..., Path]) -> None:
        self._resolve_path = resolve_path
        self._temporary = tempfile.TemporaryDirectory(prefix="ewp-gui-playback-")
        self._lock = threading.RLock()
        self._workspace: WorkDirectory | None = None
        self._key: tuple[str, str, str] | None = None
        self._token = ""
        self._audio: Path | None = None
        self._audio_stat: os.stat_result | None = None

    def prepare(self, result: str, source_id: str) -> dict[str, Any]:
        """Explicitly verify original bytes and decode the canonical selected stream/channel."""
        with self._lock:
            result_path = self._resolve_path(result)
            base = require_completed_canonical_result(result_path)
            sources = tuple(
                source
                for source in base.sources
                if source_id == "mix" or source.source_id == source_id
            )
            if not sources:
                raise ValueError("Choose an audio source from the current recording.")
            key = (str(result_path), sha256_file(result_path), source_id)
            try:
                retained = stored_tracks(result_path, key[1])
            except (OSError, ValueError):
                retained = {}
            resolved = []
            for source in sources:
                if source.media_type == "video" and source.source_id in retained:
                    candidate, digest = retained[source.source_id]
                    try:
                        verified = self._resolve_path(str(candidate))
                        if (
                            verified == candidate
                            and playable_wave(verified)
                            and sha256_file(verified) == digest
                        ):
                            resolved.append((source, verified, True))
                            continue
                    except (OSError, ValueError):
                        pass
                try:
                    path = self._resolve_path(source.normalized_path)
                except FileNotFoundError as error:
                    raise ValueError(
                        "The original recording is unavailable. Restore it at its "
                        "original location, "
                        "then reload recording audio. Transcript editing remains available."
                    ) from error
                if path.stat().st_size != source.size_bytes or (
                    (self._key != key or source.media_type == "audio")
                    and sha256_file(path) != source.sha256
                ):
                    raise ValueError(
                        "The recording source differs from its transcription. "
                        "Restore the original file before playback."
                    )
                direct = (
                    source.media_type == "audio"
                    and path.suffix.lower() == ".wav"
                    and not isinstance(source.channel_selection, int)
                    and playable_wave(path)
                )
                resolved.append((source, path, direct))
            if self._key != key:
                self._clear()
                workspace = allocate_work_directory(
                    Path(self._temporary.name), run_id=uuid4(), job_id="playback"
                )
                try:
                    prepared = [
                        path
                        if direct
                        else prepare_working_audio(
                            path,
                            workspace.path / f"source-{index}.wav",
                            stream_index=source.stream_index,
                            channel_index=source.channel_selection
                            if isinstance(source.channel_selection, int)
                            else None,
                        )
                        for index, (source, path, direct) in enumerate(resolved)
                    ]
                    audio = (
                        mix_working_audio(prepared, workspace.path / "preview.wav")
                        if len(prepared) > 1
                        else prepared[0]
                    )
                    if any(
                        sha256_file(path) != source.sha256
                        for source, path, direct in resolved
                        if not direct
                    ):
                        raise ValueError("The recording source changed while preparing playback.")
                except (ApplicationError, OSError, ValueError):
                    cleanup_work_directory(workspace)
                    raise
                self._workspace, self._audio, self._key = workspace, audio, key
                self._audio_stat = audio.stat()
                self._token = secrets.token_urlsafe(32)
            return {"url": f"/api/v1/review-audio/{self._token}", "source_id": source_id}

    def open(self, token: str) -> BinaryIO:
        """Open before cache replacement, so an in-flight stream retains its own descriptor."""
        with self._lock:
            if (
                not self._token
                or not secrets.compare_digest(token, self._token)
                or self._audio is None
            ):
                raise FileNotFoundError("No audio preview exists for this session.")
            saved = self._audio_stat
            if saved is None or self._audio.is_symlink():
                raise FileNotFoundError("Audio preview changed")
            handle = self._audio.open("rb")
            current = os.fstat(handle.fileno())
            if not os.path.samestat(saved, current) or (saved.st_size, saved.st_mtime_ns) != (
                current.st_size,
                current.st_mtime_ns,
            ):
                handle.close()
                raise FileNotFoundError("Audio preview changed")
            return handle

    def _clear(self) -> None:
        if self._workspace is not None:
            cleanup_work_directory(self._workspace)
        self._workspace, self._audio, self._key, self._token = None, None, None, ""
        self._audio_stat = None

    def close(self) -> None:
        with self._lock:
            self._clear()
            self._temporary.cleanup()
