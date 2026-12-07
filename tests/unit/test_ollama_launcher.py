"""Explicit launch guards: no shell/PATH/download/elevation/model/secret transfer."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from ewp_transcripts import ollama_launcher as launcher
from ewp_transcripts.ollama_api import OllamaError


@pytest.fixture
def installed(tmp_path, monkeypatch):
    binary = tmp_path / "Programs/Ollama/ollama.exe"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"not executable; mocked Popen only")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.delenv("ProgramFiles", raising=False)
    monkeypatch.setattr(launcher.platform, "system", lambda: "Windows")
    monkeypatch.setattr(launcher.subprocess, "CREATE_NO_WINDOW", 0x08000000, raising=False)
    monkeypatch.setattr(launcher.subprocess, "CREATE_NEW_PROCESS_GROUP", 512, raising=False)
    launch = Mock(return_value=SimpleNamespace(poll=lambda: None))
    monkeypatch.setattr(launcher.subprocess, "Popen", launch)
    return binary, launch


def test_stopped_server_starts_once_cloud_disabled_then_waits_for_metadata(installed, monkeypatch):
    binary, launch = installed
    monkeypatch.setenv("OLLAMA_HOST", "0.0.0.0:11434")
    monkeypatch.setenv("OLLAMA_NO_CLOUD", "0")
    monkeypatch.setenv("OLLAMA_MODELS", "kept-model-location")
    for key in ["EWP_RUNTIME_TOKEN", "HF_TOKEN", "OPENROUTER_API_KEY", "GITHUB_TOKEN"]:
        monkeypatch.setenv(key, "PRIVATE_CANARY")
    ready = iter([False, False, True])
    monkeypatch.setattr(launcher, "_ready", lambda *a: next(ready))
    monkeypatch.setattr(launcher.time, "sleep", lambda _: None)
    assert launcher.start_local_ollama("http://localhost:11434") == {"status": "started"}
    args, kwargs = launch.call_args
    assert args == ([str(binary), "serve"],)
    assert kwargs["cwd"] == binary.parent and kwargs.get("shell") is None
    assert kwargs["close_fds"] and kwargs["creationflags"]
    assert kwargs["env"]["OLLAMA_NO_CLOUD"] == "1"
    assert kwargs["env"]["OLLAMA_HOST"] == "127.0.0.1:11434"
    assert kwargs["env"]["OLLAMA_MODELS"] == "kept-model-location"
    assert "PRIVATE_CANARY" not in repr(kwargs)


def test_running_server_not_reconfigured_or_started_again(installed, monkeypatch):
    _, launch = installed
    monkeypatch.setattr(launcher, "_ready", lambda *a: True)
    assert launcher.start_local_ollama("http://127.0.0.1:11434")["status"] == "already_running"
    launch.assert_not_called()


@pytest.mark.parametrize(
    "endpoint",
    [
        "http://remote:11434",
        "http://127.0.0.1:9999",
        "http://127.0.0.1:11434/custom",
        "https://localhost:11434",
        "http://a:b@localhost:11434",
    ],
)
def test_arbitrary_address_never_starts_a_process(installed, endpoint):
    _, launch = installed
    with pytest.raises((ValueError, OllamaError)):
        launcher.start_local_ollama(endpoint)
    launch.assert_not_called()


def test_missing_or_linked_binary_never_uses_path_or_download(installed, monkeypatch, tmp_path):
    binary, launch = installed
    monkeypatch.setattr(launcher, "_ready", lambda *a: False)
    binary.unlink()
    other = tmp_path / "other.exe"
    other.write_bytes(b"canary")
    binary.symlink_to(other)
    with pytest.raises(OllamaError, match="OLLAMA_NOT_INSTALLED"):
        launcher.start_local_ollama("http://127.0.0.1:11434")
    launch.assert_not_called()


def test_unsupported_system_and_concurrent_start_are_explicit(installed, monkeypatch):
    _, launch = installed
    monkeypatch.setattr(launcher.platform, "system", lambda: "Linux")
    with pytest.raises(OllamaError, match="OLLAMA_START_PLATFORM"):
        launcher.start_local_ollama("http://127.0.0.1:11434")
    monkeypatch.setattr(launcher.platform, "system", lambda: "Windows")
    launcher._LOCK.acquire()
    try:
        with pytest.raises(OllamaError, match="OLLAMA_START_BUSY"):
            launcher.start_local_ollama("http://127.0.0.1:11434")
    finally:
        launcher._LOCK.release()
    launch.assert_not_called()


def test_exited_process_and_timeout_do_not_claim_success(installed, monkeypatch):
    _, launch = installed
    monkeypatch.setattr(launcher, "_ready", lambda *a: False)
    launch.return_value = SimpleNamespace(poll=lambda: 1)
    with pytest.raises(OllamaError, match="OLLAMA_START_FAILED"):
        launcher.start_local_ollama("http://127.0.0.1:11434")
    launch.return_value = SimpleNamespace(poll=lambda: None)
    clock = iter([0.0, 21.0])
    monkeypatch.setattr(launcher.time, "monotonic", lambda: next(clock))
    with pytest.raises(OllamaError, match="OLLAMA_START_TIMEOUT"):
        launcher.start_local_ollama("http://127.0.0.1:11434")
