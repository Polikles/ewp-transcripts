"""The workstation helper validates managed identity and does not export diagnostic context."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


def module():
    path = Path(__file__).resolve().parents[2] / "tools/security/windows_probe.py"
    spec = importlib.util.spec_from_file_location("ewp_windows_probe_unit", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@pytest.mark.parametrize(
    "active", ["../outside", "versions/../../outside", "/versions/x", "versions/x/y"]
)
def test_active_identity_cannot_escape_root(tmp_path, active):
    identity = {"kind": "ewp-transcripts-managed-v1", "root": str(tmp_path), "active": active}
    for name in ("installation.json", "owner.json"):
        (tmp_path / name).write_text(json.dumps(identity))
    with pytest.raises(ValueError, match="Invalid active"):
        module().active_app(tmp_path)


def test_active_identity_rejects_linked_release(tmp_path):
    identity = {
        "kind": "ewp-transcripts-managed-v1",
        "root": str(tmp_path),
        "active": "versions/test",
    }
    for name in ("installation.json", "owner.json"):
        (tmp_path / name).write_text(json.dumps(identity))
    outside = tmp_path / "unrelated"
    outside.mkdir()
    (tmp_path / "versions").mkdir()
    (tmp_path / "versions/test").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match="Linked active"):
        module().active_app(tmp_path)


def test_report_excludes_raw_error_context_and_arguments(tmp_path, monkeypatch):
    helper = module()
    data = {
        "ready": False,
        "checks": [
            {
                "code": "speech_runtime",
                "status": "fail",
                "message": "Speech dependencies failed to load.",
                "context": {"detail": "private-api-key and recording path", "path": "private-path"},
            }
        ],
    }
    monkeypatch.setattr(
        helper.subprocess,
        "run",
        lambda *a, **kw: SimpleNamespace(
            stdout=json.dumps(data), stderr="private backend output", returncode=3
        ),
    )
    report = helper.workflow_result(tmp_path)
    assert report["exit_code"] == 3
    assert "private" not in json.dumps(report)
    assert "context" not in report["checks"][0]
