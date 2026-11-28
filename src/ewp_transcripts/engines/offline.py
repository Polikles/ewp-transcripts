"""Process-local cache-only policy for local speech backends, never model setup."""

from __future__ import annotations

import os
import sys


def enforce_local_offline() -> None:
    """Disable Hub lookups, including constants cached before a local engine starts.

    Cloud providers use separate HTTP adapters. Explicit downloads run in setup
    processes, not in the application process that has initialized local engines.
    These supported controls are not an OS firewall for arbitrary native code.
    """
    from ewp_transcripts.telemetry import enforce_telemetry_policy

    enforce_telemetry_policy()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    hub = sys.modules.get("huggingface_hub.constants")
    if hub is not None:
        hub.__dict__["HF_HUB_OFFLINE"] = True
    transformers = sys.modules.get("transformers.utils.hub")
    if transformers is not None:
        transformers.__dict__["_is_offline_mode"] = True


def deny_worker_network() -> None:
    """Fail Python socket attempts in a disposable diagnostic worker only.

    An audit hook cannot be removed, so this must never run in the GUI/server.
    Native libraries/child executables remain outside this Python-level control.
    """
    enforce_local_offline()

    def deny(event: str, arguments: tuple[object, ...]) -> None:
        if event in {
            "socket.connect",
            "socket.getaddrinfo",
            "socket.gethostbyname",
            "socket.gethostbyaddr",
            "socket.getnameinfo",
            "socket.sendto",
            "socket.sendmsg",
        }:
            raise OSError("Local workflow diagnostics prohibit network access")

    sys.addaudithook(deny)
