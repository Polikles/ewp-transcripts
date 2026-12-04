"""Content discovery boundaries and request-local probe reuse."""

from pathlib import Path

import pytest

from ewp_transcripts.application import discover
from ewp_transcripts.discovery import discover_input
from ewp_transcripts.domain import AudioStream, MediaProbeResult
from ewp_transcripts.domain.errors import (
    MediaProbeExecutionError,
    MediaProbeRejectedError,
    NoAudioStreamError,
)
from ewp_transcripts.media.discovery_probe import DiscoveryProbeCache


def result(path: Path) -> MediaProbeResult:
    return MediaProbeResult(
        path=path,
        format_names=("wav",),
        duration_ms=1000,
        audio_streams=(
            AudioStream(
                index=0, codec="pcm_s16le", channels=1, sample_rate_hz=16000, duration_ms=1000
            ),
        ),
    )


def test_unknown_suffix_audio_is_accepted_and_non_media_is_a_structured_skip(tmp_path):
    for name in ["episode10.data", "episode2", "notes.txt", "cover.png"]:
        (tmp_path / name).write_bytes(b"synthetic")

    def probe(path):
        if path.name == "notes.txt":
            raise MediaProbeRejectedError("not a recording")
        if path.name == "cover.png":
            raise NoAudioStreamError("image")
        return result(path)

    found = discover(tmp_path, probe=probe)
    assert [f.filename for f in found.files] == ["episode2", "episode10.data"]
    assert {s.path.name: s.reason.value for s in found.skipped} == {
        "cover.png": "non-media",
        "notes.txt": "non-media",
    }


def test_missing_probe_is_never_reported_as_a_successful_empty_directory(tmp_path):
    (tmp_path / "episode.data").write_bytes(b"synthetic")

    def missing(path):
        raise MediaProbeExecutionError("missing ffprobe")

    with pytest.raises(MediaProbeExecutionError):
        discover(tmp_path, probe=missing)


def test_successful_cache_is_request_local_and_invalidates_changed_source(tmp_path):
    path = tmp_path / "episode.data"
    path.write_bytes(b"first")
    calls = []

    def probe(path):
        calls.append(path)
        return result(path)

    cache = DiscoveryProbeCache(probe)
    cache.probe(path)
    cache.probe(path)
    assert calls == [path]
    path.write_bytes(b"changed contents")
    cache.probe(path)
    assert calls == [path, path]
    DiscoveryProbeCache(probe).probe(path)
    assert len(calls) == 3


def test_content_probe_preserves_recursion_symlink_guards_and_known_corrupt_sources(tmp_path):
    (tmp_path / "episode.data").write_bytes(b"audio")
    (tmp_path / "broken.wav").write_bytes(b"broken")
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested/inside.data").write_bytes(b"audio")
    (tmp_path / "alias.data").symlink_to(tmp_path / "episode.data")
    calls = []

    def probe(path):
        calls.append(path)
        if path.name == "broken.wav":
            raise MediaProbeRejectedError("corrupt media")
        return result(path)

    flat = discover_input(tmp_path, supported_extensions=("wav",), content_probe=probe)
    assert {f.filename for f in flat.files} == {"episode.data", "broken.wav"}
    assert [(s.path.name, s.reason.value) for s in flat.skipped] == [("alias.data", "symlink")]
    assert not any(p.name in {"alias.data", "inside.data"} for p in calls)
    nested = discover_input(
        tmp_path, supported_extensions=("wav",), recursive=True, content_probe=probe
    )
    assert "inside.data" in {f.filename for f in nested.files}
