"""Synthetic NetLogs exercise the privacy boundary of the shareable diagnostic output."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest


def helper():
    path = Path(__file__).resolve().parents[2] / "tools/security/summarize_webview_netlog.py"
    spec = importlib.util.spec_from_file_location("f11_summary", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def fixture():
    return {
        "constants": {
            "clientInfo": {"command_line": "PRIVATE-SECRET"},
            "logEventTypes": {
                "URL_REQUEST_START_JOB": 1,
                "HTTP_TRANSACTION_READ_RESPONSE_HEADERS": 2,
                "HOST_RESOLVER_MANAGER_REQUEST": 3,
                "TCP_CONNECT_ATTEMPT": 4,
                "PRIVATE-SECRET": 5,
            },
        },
        "events": [
            {
                "type": 1,
                "source": {"id": 10},
                "params": {
                    "url": "https://user:PRIVATE-SECRET@telemetry.example.com/PRIVATE-SECRET?key=PRIVATE-SECRET#PRIVATE-SECRET",
                    "method": "POST",
                    "upload_data": "PRIVATE-SECRET",
                },
            },
            {
                "type": 2,
                "source": {"id": 10},
                "params": {
                    "headers": [
                        "HTTP/1.1 200 OK",
                        "Content-Type: application/json; PRIVATE-SECRET",
                        "Content-Length: 42",
                        "Set-Cookie: PRIVATE-SECRET",
                        "Authorization: PRIVATE-SECRET",
                        "X-EWP-Token: PRIVATE-SECRET",
                        "Location: https://example.com/PRIVATE-SECRET",
                    ]
                },
            },
            {
                "type": 1,
                "source": {"id": 11},
                "params": {
                    "url": "http://127.0.0.1:8765/api/v1/audio?path=PRIVATE-SECRET",
                    "method": "GET",
                },
            },
            {"type": 3, "source": {"id": 12}, "params": {"host": "https://dns.example.com:443"}},
            {"type": 4, "source": {"id": 13}, "params": {"address": "8.8.8.8:443"}},
            {"type": 4, "source": {"id": 14}, "params": {"address": "192.168.1.1:443"}},
            {"type": 5, "source": {"id": 15}, "params": {"anything": "PRIVATE-SECRET"}},
        ],
    }


def test_summary_exports_endpoint_clues_without_local_work_or_secret_fields():
    result = helper().summarize(fixture())
    assert "PRIVATE-SECRET" not in json.dumps(result)
    assert "127.0.0.1" not in json.dumps(result)
    assert result["public_addresses"] == ["8.8.8.8"]
    assert result["dns_origins"] == ["https://dns.example.com:443"]
    assert result["source_groups"] == [
        {
            "origins": ["https://telemetry.example.com"],
            "methods": ["POST"],
            "status_codes": [200],
            "content_types": ["application/json"],
            "declared_lengths": [42],
        }
    ]


def test_redirect_sources_are_not_silently_counted_as_separate_requests():
    data = fixture()
    data["events"].append(
        {
            "type": 1,
            "source": {"id": 10},
            "params": {
                "url": "https://second.example.com/PRIVATE-SECRET",
                "method": "GET",
            },
        }
    )
    result = helper().summarize(data)
    assert len(result["source_groups"]) == 1
    assert result["source_groups"][0]["origins"] == [
        "https://second.example.com",
        "https://telemetry.example.com",
    ]
    assert "PRIVATE-SECRET" not in json.dumps(result)


@pytest.mark.parametrize(
    "value",
    [
        "file:///PRIVATE-SECRET",
        "http://localhost/x",
        "https://127.0.0.1/x",
        "http://[::1]:8765/",
        "https://intranet/x",
        "http://box.local/",
        "https://192.168.1.1/",
        "https://bad%20host.example/x",
        "https://x.example:bad/",
    ],
)
def test_non_external_or_invalid_origins_are_omitted(value):
    assert helper().public_origin(value) is None


def test_empty_or_unrecognized_log_never_becomes_a_no_egress_pass():
    with pytest.raises(ValueError):
        helper().summarize({"events": [], "constants": {}})
    result = helper().summarize({"events": [{"type": 999}], "constants": {}})
    assert result["result"] == "SUMMARY_READY"
    assert result["source_groups"] == []
    assert "no observations is not proof of no egress" in " ".join(result["limitations"])


def test_existing_output_is_not_overwritten(tmp_path, monkeypatch, capsys):
    raw, output = tmp_path / "raw.json", tmp_path / "summary.json"
    raw.write_text(json.dumps(fixture()))
    output.write_text("existing output")
    monkeypatch.setattr(sys, "argv", ["tool", "--input", str(raw), "--output", str(output)])
    assert helper().main() == 2
    assert output.read_text() == "existing output"
    assert "PRIVATE-SECRET" not in capsys.readouterr().out


@pytest.mark.parametrize("kind", ["malformed", "oversized", "linked"])
def test_failed_capture_does_not_export_partial_raw_data(tmp_path, monkeypatch, capsys, kind):
    module = helper()
    raw, output = tmp_path / "raw.json", tmp_path / "summary.json"
    raw.write_text("PRIVATE-SECRET invalid JSON")
    if kind == "oversized":
        module.MAX_BYTES = 4
    if kind == "linked":
        link = tmp_path / "link.json"
        link.symlink_to(raw)
        raw = link
    monkeypatch.setattr(sys, "argv", ["tool", "--input", str(raw), "--output", str(output)])
    assert module.main() == 2
    assert not output.exists()
    assert "PRIVATE-SECRET" not in capsys.readouterr().out
