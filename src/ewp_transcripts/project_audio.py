"""Persist the ASR working tracks for video review without altering the canonical result."""

from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
import wave
from pathlib import Path
from typing import Any

from ewp_transcripts.domain.canonical import CanonicalResult
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.media.ffmpeg import mix_working_audio
from ewp_transcripts.output_names import fit_stem
from ewp_transcripts.project_ownership import note_artifact
from ewp_transcripts.project_paths import child, intermediate
from ewp_transcripts.web_workspaces import _write_private_json


def playable_wave(path: Path) -> bool:
    try:
        with wave.open(str(path), "rb") as stream:
            return (
                stream.getnchannels() in (1, 2)
                and stream.getsampwidth() == 2
                and stream.getnframes() > 0
            )
    except (OSError, EOFError, wave.Error):
        return False


def playback_index(result: Path) -> Path:
    return intermediate(result.parent.parent, result) / "playback.json"


def stored_tracks(result: Path, result_hash: str) -> dict[str, tuple[Path, str]]:
    """Accept only EwP WAV basenames below this result's sibling audio folder."""
    if result.parent.name != "asr":
        return {}
    index = playback_index(result)
    if not index.is_file() or index.is_symlink() or index.stat().st_size > 64_000:
        return {}
    metadata = json.loads(index.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict) or metadata.get("result") != result_hash:
        return {}
    root = child(result.parent.parent, "audio")
    tracks = metadata.get("tracks")
    if not isinstance(tracks, dict):
        return {}
    answer = {}
    for key, entry in tracks.items():
        if not isinstance(entry, dict):
            continue
        name, digest = str(entry.get("name")), str(entry.get("sha256"))
        if re.fullmatch(r"ewp-[\w.-]{1,60}-[a-z0-9_]{8}\.wav", name) and re.fullmatch(
            r"[a-f0-9]{64}", digest
        ):
            answer[key] = (root / name, digest)
    return answer


def retain_video_tracks(result: Path, base: CanonicalResult, work: Path) -> None:
    if not any(item.media_type == "video" for item in base.sources):
        return
    if result.parent.name != "asr":
        raise ValueError("Unexpected project audio destination")
    folder = child(result.parent.parent, "audio")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    index = playback_index(result)
    if index.exists() or index.is_symlink():
        raise ValueError("A playback record already exists")
    tracks: dict[str, Any] = {}
    created: list[Path] = []
    try:
        for i, source in enumerate(base.sources, 1):
            if source.media_type != "video":
                continue
            if base.episode.source_topology == "split_channels":
                wav = mix_working_audio(
                    sorted(work.glob("stream_*-working.wav")), work / "playback.wav"
                )
            elif base.episode.source_topology == "file_group":
                wav = work / f"stream_{i:03d}-working.wav"
            else:
                wav = work / "source_001-working.wav"
            if wav.is_symlink() or not playable_wave(wav):
                raise ValueError("Prepared video audio is missing")
            stem = re.sub(r"[^\w.-]", "_", result.stem)[:40]
            stem = fit_stem(folder, stem, reserve=22)
            fd, name = tempfile.mkstemp(prefix=f"ewp-{stem}-{i}-", suffix=".wav", dir=folder)
            target = Path(name)
            created.append(target)
            with os.fdopen(fd, "wb") as out, wav.open("rb") as data:
                shutil.copyfileobj(data, out, 1024 * 1024)
                out.flush()
                os.fsync(out.fileno())
            tracks[source.source_id] = {"name": target.name, "sha256": sha256_file(target)}
        _write_private_json(index, {"result": sha256_file(result), "tracks": tracks})
        note_artifact(index)
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise
