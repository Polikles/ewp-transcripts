"""Privacy opt-outs must precede third-party import and survive runtime reactivation."""

import json
import os
import subprocess
import sys
from types import SimpleNamespace

from ewp_transcripts import telemetry


def test_fresh_process_disables_inherited_telemetry_before_ml_import(tmp_path):
    program = """
import json, sys
from ewp_transcripts.telemetry import enforce_telemetry_policy, processing_telemetry_warning
report = enforce_telemetry_policy()
print(json.dumps({'report': report, 'repairs': processing_telemetry_warning(),
                 'heavy': any(n in sys.modules for n in ('torch', 'pyannote.audio',
                                                      'transformers'))}))
"""
    result = subprocess.run(
        [sys.executable, "-c", program],
        env={**os.environ, "PYANNOTE_METRICS_ENABLED": "1"},
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(result.stdout)
    assert data["heavy"] is False
    assert "PYANNOTE_METRICS_ENABLED" in data["repairs"]
    assert data["report"]["network_verified"] is False


def test_check_repairs_cached_hf_flag_and_records_removed_controls(monkeypatch):
    telemetry.processing_telemetry_warning()
    cached = SimpleNamespace(HF_HUB_DISABLE_TELEMETRY=False)
    monkeypatch.setitem(sys.modules, "huggingface_hub.constants", cached)
    monkeypatch.delenv("PYANNOTE_METRICS_ENABLED")
    monkeypatch.setenv("HF_HUB_DISABLE_TELEMETRY", "private-value-never-return")
    report = telemetry.enforce_telemetry_policy()
    assert cached.HF_HUB_DISABLE_TELEMETRY is True
    assert os.environ["PYANNOTE_METRICS_ENABLED"] == "0"
    assert "private-value-never-return" not in json.dumps(report)
    assert "PYANNOTE_METRICS_ENABLED" in report["repaired"]
    assert telemetry.processing_telemetry_warning()
    assert not telemetry.processing_telemetry_warning()


def test_supported_opt_out_spellings_do_not_create_false_reactivation_warnings(monkeypatch):
    telemetry.processing_telemetry_warning()
    monkeypatch.setenv("PYANNOTE_METRICS_ENABLED", "false")
    monkeypatch.setenv("HF_HUB_DISABLE_TELEMETRY", "YES")
    monkeypatch.setenv("HF_XET_TELEMETRY_ENABLED", "false")
    monkeypatch.setenv("DO_NOT_TRACK", "true")
    assert not telemetry.enforce_telemetry_policy()["repaired"]
    assert not telemetry.processing_telemetry_warning()
