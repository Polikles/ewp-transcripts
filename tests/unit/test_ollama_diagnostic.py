"""Synthetic owner probe: actual installed adapter, redacted failure/quality counters."""

import importlib.util
import io
import json
from pathlib import Path
from urllib.error import HTTPError

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "ollama_diagnostic", ROOT / "tests/manual/ollama-diagnostic-v1/probe.py"
)
assert SPEC is not None and SPEC.loader is not None
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


class Response(io.BytesIO):
    status = 200


@pytest.fixture
def fake_server(monkeypatch):
    settings = {"mode": "edit"}
    calls = []

    def open_provider(request, *, timeout):
        calls.append(request.full_url)
        assert 0 < timeout <= 120
        if request.full_url.endswith("/api/version"):
            document = {"version": "0.40.21"}
        elif request.full_url.endswith("/api/tags"):
            document = {"models": [{"name": "synthetic:local", "size": 500, "digest": "a" * 64}]}
        elif request.full_url.endswith("/api/show"):
            document = {"capabilities": ["completion"]}
        else:
            assert request.full_url == "http://127.0.0.1:11434/api/chat"
            wire = json.loads(request.data)
            assert wire["stream"] is False and wire["think"] is False
            task = json.loads(wire["messages"][1]["content"])
            if settings["mode"] == "http-error":
                raise HTTPError(
                    request.full_url,
                    400,
                    "PRIVATE_ERROR",
                    {},
                    io.BytesIO(b'{"error":"input length exceeds context window PRIVATE_TOKEN"}'),
                )
            content = {
                "operation_id": task["operation_id"],
                "speaker_blocks": [
                    {
                        "speaker_id": b["speaker_id"] if settings["mode"] != "invalid" else "WRONG",
                        "corrected_text": b["text"]
                        .replace("transkrypcjaa", "transkrypcja")
                        .replace("transcripton", "transcription")
                        if settings["mode"] != "echo"
                        else b["text"],
                    }
                    for b in task["editable_speaker_blocks"]
                ],
            }
            document = {
                "model": "synthetic:local",
                "done": True,
                "done_reason": "length" if settings["mode"] == "truncated" else "stop",
                "message": {"content": json.dumps(content)},
                "prompt_eval_count": 220,
                "eval_count": 120,
            }
        return Response(json.dumps(document).encode())

    monkeypatch.setattr(probe, "open_provider", open_provider)
    return settings, calls


@pytest.mark.parametrize("case", probe.CASES)
def test_synthetic_cases_validate_edits_and_export_no_text(fake_server, case):
    _, calls = fake_server
    result = probe.run_case(case, "http://127.0.0.1:11434", "synthetic:local")
    assert result["result"] == "VALID_RESPONSE"
    requests = 3 if "long" in case else 1
    assert result["http_status"] == 200 and result["chat_attempts"] == requests
    assert result["known_typo_repaired"] is (None if case == "pl-clean" else True)
    assert result["changes"] == (0 if case == "pl-clean" else 1)
    assert result["editable_words"] == (
        600 if "long" in case else len(probe.request_for(case).editable_tokens)
    )
    assert result["context_words"] == (160 if "long" in case else 0)
    assert len(calls) == 3 * requests
    exported = json.dumps(result)
    for private in (
        "synthetic:local",
        "transkrypcja",
        "transcription",
        "http://",
        "speaker_001",
        "PRIVATE",
    ):
        assert private not in exported


@pytest.mark.parametrize(
    ("mode", "code"),
    [
        ("http-error", "OLLAMA_HTTP_REJECTED"),
        ("truncated", "OLLAMA_RESPONSE_TRUNCATED"),
        ("invalid", "CORRECTION_RESPONSE_INVALID"),
    ],
)
def test_specific_failures_are_content_free(fake_server, mode, code):
    settings, _ = fake_server
    settings["mode"] = mode
    result = probe.run_case("pl-typo-current", "http://127.0.0.1:11434", "synthetic:local")
    assert result["result"] == "FAIL" and result["error_code"] == code
    if mode == "http-error":
        assert result["http_status"] == 400
        assert result["server_error_category"] == "context-limit"
    assert "PRIVATE" not in json.dumps(result)


def test_valid_unchanged_response_is_not_false_edit_success(fake_server):
    fake_server[0]["mode"] = "echo"
    result = probe.run_case("pl-typo-concise", "http://127.0.0.1:11434", "synthetic:local")
    assert result["result"] == "VALID_RESPONSE"
    assert result["known_typo_repaired"] is False and result["changes"] == 0


@pytest.mark.parametrize(
    "body", [b"[]", b"null", b'{"error":{}}', b"PRIVATE", b'{"error":"PRIVATE_TOKEN"}']
)
def test_arbitrary_error_body_is_not_exported(body):
    assert probe.error_category(body) == "unclassified"


def test_schema_and_model_version_checks_stop_before_requests(tmp_path, monkeypatch):
    args = tmp_path / "PRIVATE-arguments.json"
    out = tmp_path / "report.json"
    monkeypatch.setattr("sys.argv", ["probe.py", "--arguments", str(args), "--output", str(out)])
    args.write_text(json.dumps({"endpoint": "https://ollama.com", "model": "x"}))
    with pytest.raises(ValueError, match="loopback"):
        probe.main()
    args.write_text(json.dumps({"endpoint": "http://127.0.0.1:11434", "model": "x"}))
    monkeypatch.setattr(probe, "version", lambda _: "0.28.2")
    with pytest.raises(ValueError, match="0.29.2"):
        probe.main()
    assert not out.exists()


def test_complete_helper_exports_six_cases_and_version_only(tmp_path, monkeypatch, fake_server):
    args = tmp_path / "PRIVATE-arguments.json"
    out = tmp_path / "report.json"
    args.write_text(json.dumps({"endpoint": "http://127.0.0.1:11434", "model": "synthetic:local"}))
    monkeypatch.setattr("sys.argv", ["probe.py", "--arguments", str(args), "--output", str(out)])
    monkeypatch.setattr(probe, "version", lambda _: "0.29.2")
    probe.main()
    report = json.loads(out.read_text())
    assert report["server_version"] == "0.40.21"
    assert len(report["cases"]) == 6
    assert len(fake_server[1]) == 31
    assert all(row["result"] == "VALID_RESPONSE" for row in report["cases"])
    for private in (str(tmp_path), "synthetic:local", "transkrypcja", "http://"):
        assert private not in out.read_text()
