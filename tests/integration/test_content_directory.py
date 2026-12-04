"""Actual model-free directory inspection with misleading media names and ordinary siblings."""

import json
import shutil
import subprocess
import sys
import wave

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.skipif(not shutil.which("ffprobe"), reason="ffprobe required")
def test_cli_content_directory_and_probe_reuse(tmp_path, monkeypatch):
    from ewp_transcripts import application

    folder = tmp_path / "media with spaces"
    folder.mkdir()
    source = folder / "episode.data"
    with wave.open(str(source), "wb") as w:
        w.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        w.writeframes(b"\0\0" * 8000)
    (folder / "notes.txt").write_text("ordinary notes")
    (folder / "nested").mkdir()
    (folder / "nested/unrelated.txt").write_text("notes")
    calls = []
    original = application.probe_media

    def counted(path):
        calls.append(path)
        return original(path)

    monkeypatch.setattr(application, "probe_media", counted)
    result = application.inspect_input(folder)
    assert len(result.episodes) == 1 and result.episodes[0].duration_ms == 500
    assert calls.count(source) == 1
    assert [(s.path.name, s.reason.value) for s in result.discovery.skipped] == [
        ("notes.txt", "non-media")
    ]
    before = source.read_bytes()
    cli = subprocess.run(
        [sys.executable, "-m", "ewp_transcripts", "inspect", str(folder), "--json-output"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert cli.returncode == 0, cli.stderr
    document = json.loads(cli.stdout)
    assert (
        len(document["episodes"]) == 1
        and document["discovery"]["skipped"][0]["reason"] == "non-media"
    )
    assert source.read_bytes() == before
