"""Offline readiness checks use production factories but never private recordings or downloads."""

import json
import os
import subprocess
import sys
import wave
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from ewp_transcripts import local_workflow
from ewp_transcripts.cli import app
from ewp_transcripts.config import ApplicationConfig
from ewp_transcripts.domain import DiagnosticStatus


def configured(tmp_path):
    config = ApplicationConfig()
    models = config.models.model_copy(
        update={
            "asr_snapshot_path": tmp_path / config.models.asr_revision,
            "alignment_snapshot_path": tmp_path / config.models.alignment_revision,
            "english_alignment_snapshot_path": tmp_path / config.models.english_alignment_revision,
        }
    )
    diarization = config.diarization.model_copy(
        update={
            "local_model_path": tmp_path / config.diarization.model_revision,
        }
    )
    return config.model_copy(update={"models": models, "diarization": diarization})


def test_missing_models_are_not_reported_as_tested_or_downloaded(tmp_path, monkeypatch):
    monkeypatch.setattr(local_workflow, "resolve_local_asr", lambda c: c)
    checks = local_workflow.test_local_workflow(
        configured(tmp_path), runner=lambda _: pytest.fail("Missing model executed")
    )
    assert len(checks) == 4
    assert all(c.status is DiagnosticStatus.WARNING and not c.context["tested"] for c in checks)


@pytest.mark.parametrize("progress", [False, True])
def test_installer_progress_is_opt_in_and_keeps_cli_stdout_clean(
    tmp_path, monkeypatch, capsys, progress
):
    monkeypatch.setenv("EWP_WORKFLOW_PROGRESS_JSON", "1" if progress else "0")
    monkeypatch.setattr(local_workflow, "resolve_local_asr", lambda c: c)
    local_workflow.test_local_workflow(configured(tmp_path))
    captured = capsys.readouterr()
    assert captured.out == ""
    events = [json.loads(line) for line in captured.err.splitlines()]
    assert len(events) == (4 if progress else 0)
    if progress:
        assert [event["item"] for event in events] == [1, 2, 3, 4]
        assert all(event["total_items"] == 4 for event in events)


def test_present_models_run_sequentially_and_a_failure_does_not_hide_other_results(
    tmp_path, monkeypatch
):
    config = configured(tmp_path)
    for path in (
        config.models.asr_snapshot_path,
        config.models.alignment_snapshot_path,
        config.diarization.local_model_path,
    ):
        path.mkdir()

    # Optional models stay absent regardless of the developer's cache.
    def resolve(candidate):
        return (
            candidate
            if candidate.speech.local_model == "configured"
            else candidate.model_copy(
                update={
                    "models": candidate.models.model_copy(
                        update={"asr_snapshot_path": tmp_path / candidate.speech.local_model}
                    )
                }
            )
        )

    monkeypatch.setattr(local_workflow, "resolve_local_asr", resolve)
    calls = []

    def run(stage):
        calls.append(stage.code)
        if stage.role == "pl":
            raise subprocess.TimeoutExpired("must-not-expose-command", 600)
        return True

    checks = local_workflow.test_local_workflow(config, runner=run)
    assert calls == ["asr_configured", "alignment_pl", "diarization"]
    assert [c.status for c in checks] == [
        DiagnosticStatus.PASS,
        DiagnosticStatus.FAIL,
        DiagnosticStatus.WARNING,
        DiagnosticStatus.PASS,
    ]
    assert "must-not-expose" not in str(checks)


def test_child_is_offline_secret_free_bounded_and_uses_neutral_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "private-hf")
    monkeypatch.setenv("OPENROUTER_API_KEY", "private-or")
    seen = []

    def run(arguments, **kwargs):
        seen.append(kwargs)
        assert kwargs["env"]["HF_HUB_OFFLINE"] == "1"
        assert kwargs["env"]["TRANSFORMERS_OFFLINE"] == "1"
        assert "private-hf" not in str(kwargs) and "private-or" not in str(kwargs)
        assert kwargs["timeout"] == 600
        assert kwargs["stdout"] == kwargs["stderr"] == subprocess.DEVNULL
        assert Path(kwargs["cwd"]).is_dir()
        assert set(json.loads(kwargs["input"])["config"]) == {"models", "diarization"}
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(local_workflow.subprocess, "run", run)
    stage = local_workflow.WorkflowStage("asr_configured", "asr", configured(tmp_path), True)
    assert local_workflow._run_stage(stage)
    assert not Path(seen[0]["cwd"]).exists()


def test_worker_blocks_socket_access_without_contacting_any_host(tmp_path):
    script = """
from ewp_transcripts.engines.offline import deny_worker_network
import socket
deny_worker_network()
for action in (lambda: socket.getaddrinfo('synthetic.invalid',443),
               lambda: socket.gethostbyname('synthetic.invalid'),
               lambda: socket.gethostbyaddr('192.0.2.1'),
               lambda: socket.socket().connect(('127.0.0.1',8765)),
               lambda: socket.socket(type=socket.SOCK_DGRAM).sendto(b'x',('127.0.0.1',8765))):
    try: action()
    except OSError as error: assert 'prohibit network' in str(error)
    else: raise AssertionError('Network was allowed')
print('blocked')
"""
    result = subprocess.run(
        [sys.executable, "-c", script], cwd=tmp_path, capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == "blocked"


def test_offline_policy_repairs_already_imported_hub_and_preserves_cloud_settings(monkeypatch):
    from ewp_transcripts.engines.offline import enforce_local_offline

    for name in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"):
        monkeypatch.setenv(name, "0")
    hub = SimpleNamespace(HF_HUB_OFFLINE=False)
    transformer = SimpleNamespace(_is_offline_mode=False)
    monkeypatch.setitem(sys.modules, "huggingface_hub.constants", hub)
    monkeypatch.setitem(sys.modules, "transformers.utils.hub", transformer)
    monkeypatch.setenv("OPENROUTER_API_KEY", "unchanged")
    enforce_local_offline()
    assert hub.HF_HUB_OFFLINE is transformer._is_offline_mode is True
    assert os.environ["OPENROUTER_API_KEY"] == "unchanged"


def test_worker_creates_only_synthetic_audio_and_cleans_it_even_on_failure(monkeypatch):
    import io

    audio_paths = []

    def exercise(role, config, audio):
        audio_paths.append(audio)
        with wave.open(str(audio), "rb") as data:
            assert (data.getnchannels(), data.getframerate(), data.getnframes()) == (
                1,
                16000,
                80000,
            )
            assert set(data.readframes(80000)) == {0}
        raise RuntimeError("private failure must be sanitized")

    monkeypatch.setattr("ewp_transcripts.engines.offline.deny_worker_network", lambda: None)
    monkeypatch.setattr(local_workflow, "_exercise", exercise)
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"role": "asr", "config": {}})))
    assert local_workflow._worker() == 3
    assert audio_paths and not audio_paths[0].parent.exists()


def test_explicit_cli_flag_reaches_application_without_changing_default_doctor(monkeypatch):
    calls = []

    def doctor(**kwargs):
        from ewp_transcripts.domain import DoctorResult

        calls.append(kwargs)
        return DoctorResult(application_version="test", ready=True, checks=())

    monkeypatch.setattr("ewp_transcripts.cli.doctor", doctor)
    runner = CliRunner()
    assert runner.invoke(app, ["doctor", "--json-output"]).exit_code == 0
    assert runner.invoke(app, ["doctor", "--test-local-workflow", "--json-output"]).exit_code == 0
    assert not calls[0].get("test_local_workflow")
    assert calls[1]["test_local_workflow"] is True
