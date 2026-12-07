"""Explicit Windows-only start of an installed, local, cloud-disabled Ollama server."""

from __future__ import annotations

import os
import platform
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

from ewp_transcripts.ollama_api import OllamaClient, OllamaError

_LOCK = threading.Lock()
_PROCESS: subprocess.Popen[bytes] | None = None


def _installed_binary() -> Path:
    # Do not execute a name from PATH/the working directory, a request-supplied
    # command or a downloaded executable. These are standard installed locations.
    for variable, parts in (
        ("LOCALAPPDATA", ("Programs", "Ollama", "ollama.exe")),
        ("ProgramFiles", ("Ollama", "ollama.exe")),
    ):
        root = os.environ.get(variable, "")
        if not root or not Path(root).is_absolute():
            continue
        candidate = Path(root).joinpath(*parts)
        if any(p.is_symlink() or p.is_junction() for p in (candidate, *candidate.parents)):
            continue
        if candidate.is_file():
            return candidate
    raise OllamaError(
        "OLLAMA_NOT_INSTALLED",
        "Ollama was not found in a standard installation folder. Install it or start it manually.",
    )


def _ready(client: OllamaClient, timeout: float = 1.0) -> bool:
    try:
        client.models(timeout_seconds=timeout)
        return True
    except OllamaError as error:
        if error.code not in {"OLLAMA_UNAVAILABLE", "OLLAMA_TIMEOUT"}:
            raise
        return False


def start_local_ollama(endpoint: str) -> dict[str, str]:
    """Never download/load a model, elevate, change settings or start a remote server."""
    global _PROCESS
    client = OllamaClient(endpoint)
    address = urlsplit(client.endpoint)
    if (
        address.scheme != "http"
        or address.port != 11434
        or address.path
        or address.hostname not in {"127.0.0.1", "localhost", "::1"}
    ):
        raise OllamaError("OLLAMA_START_ADDRESS", "Start Ollama using the default local address.")
    if platform.system() != "Windows":
        raise OllamaError("OLLAMA_START_PLATFORM", "Start Ollama manually on this system.")
    if not _LOCK.acquire(blocking=False):
        raise OllamaError("OLLAMA_START_BUSY", "Ollama is already being started. Please wait.")
    try:
        if _ready(client):
            return {"status": "already_running"}
        executable = _installed_binary()
        environment = {
            key: value
            for key, value in os.environ.items()
            if not key.upper().startswith(("EWP_", "HF_", "HUGGING_FACE_"))
            and key.upper()
            not in {"OPENROUTER_API_KEY", "OPENAI_API_KEY", "GH_TOKEN", "GITHUB_TOKEN"}
        }
        environment["OLLAMA_NO_CLOUD"] = "1"
        environment["OLLAMA_HOST"] = (
            "[::1]:11434" if address.hostname == "::1" else "127.0.0.1:11434"
        )
        try:
            _PROCESS = subprocess.Popen(
                [str(executable), "serve"],
                cwd=executable.parent,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                close_fds=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200),
            )
        except OSError:
            raise OllamaError(
                "OLLAMA_START_FAILED", "Could not start the installed Ollama server."
            ) from None
        deadline = time.monotonic() + 20
        while (remaining := deadline - time.monotonic()) > 0:
            if _ready(client, min(1.0, remaining)):
                return {"status": "started"}
            if _PROCESS.poll() is not None:
                raise OllamaError(
                    "OLLAMA_START_FAILED", "Ollama exited before its API became ready."
                )
            time.sleep(min(0.25, max(0, deadline - time.monotonic())))
        raise OllamaError(
            "OLLAMA_START_TIMEOUT", "Ollama has not responded yet. Retry the model list shortly."
        )
    finally:
        _LOCK.release()
