"""Process-scoped opt-outs for known dependency telemetry; no ML imports or network I/O."""

from __future__ import annotations

import logging
import os
import sys
import threading
from typing import Any

# Keep the standalone installer's child environment in sync with these controls.
TELEMETRY_ENVIRONMENT = {
    "PYANNOTE_METRICS_ENABLED": "0",
    "HF_HUB_DISABLE_TELEMETRY": "1",
    "HF_XET_TELEMETRY_ENABLED": "0",
    "DO_NOT_TRACK": "1",
    "OTEL_SDK_DISABLED": "true",
}
_lock = threading.RLock()
_repairs: set[str] = set()
_checks = 0
_disabled_values = {
    "PYANNOTE_METRICS_ENABLED": {"0", "false"},
    "HF_HUB_DISABLE_TELEMETRY": {"1", "true", "yes", "on"},
    "HF_XET_TELEMETRY_ENABLED": {"0", "false"},
    "DO_NOT_TRACK": {"1", "true", "yes", "on"},
    "OTEL_SDK_DISABLED": {"true"},
}


def enforce_telemetry_policy() -> dict[str, Any]:
    """Apply supported opt-outs before imports and again at processing boundaries.

    Reports contain fixed control names only. Do not expose inherited values, paths,
    token-bearing environment variables, or claim that configuration proves no traffic.
    """
    global _checks
    repaired: set[str] = set()
    with _lock:
        for name, expected in TELEMETRY_ENVIRONMENT.items():
            previous = os.environ.get(name)
            if (previous is not None and previous.casefold() not in _disabled_values[name]) or (
                previous is None and _checks > 0
            ):
                repaired.add(name)
            os.environ[name] = expected
        # HF caches the env flag at import. Repair that documented constant without
        # importing the library (or pyannote, which would initialize its exporter).
        hub = sys.modules.get("huggingface_hub.constants")
        if hub is not None and getattr(hub, "HF_HUB_DISABLE_TELEMETRY", True) is not True:
            hub.__dict__["HF_HUB_DISABLE_TELEMETRY"] = True
            repaired.add("huggingface_hub.constants.HF_HUB_DISABLE_TELEMETRY")
        _repairs.update(repaired)
        _checks += 1
        return {
            "policy": "disabled",
            "scope": "known dependency configuration in this EwP process and its children",
            "network_verified": False,
            "repaired": sorted(repaired),
            "warning_pending": bool(_repairs),
            "checks": _checks,
            "modules": [
                {"name": "pyannote.audio", "disabled": True},
                {"name": "huggingface_hub / transformers", "disabled": True},
                {"name": "hf_xet", "disabled": True},
                {"name": "OpenTelemetry SDK", "disabled": True},
            ],
        }


def processing_telemetry_warning() -> tuple[str, ...]:
    """Check each job and retain earlier startup/Settings/queue repairs in its report."""
    enforce_telemetry_policy()
    with _lock:
        if not _repairs:
            return ()
        controls = tuple(sorted(_repairs))
        _repairs.clear()
        logging.getLogger(__name__).warning(
            "TELEMETRY_REACTIVATED_DISABLED: restored known telemetry opt-outs before processing"
        )
        return controls
