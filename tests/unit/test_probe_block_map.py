"""Process-local diagnostic overlay and synthetic-only report projection."""

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

from ewp_transcripts import ollama_adapter, ollama_correction

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "block_probe", ROOT / "tests/manual/ollama-diagnostic-v3/probe.py"
)
assert SPEC is not None and SPEC.loader is not None
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


@pytest.fixture
def fake_server(monkeypatch):
    calls = []
    state = {"mode": "valid"}

    def transport(method, url, payload, timeout):
        calls.append(url)
        if url.endswith("/api/version"):
            return {"version": "0.40.21"}
        if url.endswith("/api/tags"):
            return {"models": [{"name": "synthetic:local", "digest": "a" * 64, "size": 500}]}
        if url.endswith("/api/show"):
            return {"capabilities": ["completion"]}
        task = json.loads(payload["messages"][1]["content"])
        expected = [b["block_id"] for b in task["editable_speaker_blocks"]]
        assert payload["format"]["properties"]["corrected_blocks"]["required"] == expected
        blocks = {
            b["block_id"]: b["text"].replace("transkrypcjaa", "transkrypcja")
            for b in reversed(task["editable_speaker_blocks"])
        }
        if state["mode"] == "merge":
            blocks = {"speaker_001": "PRIVATE_TEXT", "speaker_002": "PRIVATE_TEXT"}
        if state["mode"] == "exception":
            raise RuntimeError("PRIVATE_SECRET")
        return {
            "model": "synthetic:local",
            "done": True,
            "done_reason": "stop",
            "message": {"content": json.dumps({"corrected_blocks": blocks})},
            "prompt_eval_count": 100,
            "eval_count": 50,
        }

    monkeypatch.setattr(probe.ollama_api, "_http_transport", transport)
    return state, calls


@pytest.mark.parametrize("case", probe.CASES)
def test_cases_validate_required_blocks_without_exporting_text(fake_server, case):
    row = probe.run_case(case, "http://127.0.0.1:11434", "synthetic:local")
    assert row["result"] == "VALIDATED"
    assert row["expected_blocks"] == row["returned_blocks"]
    assert all(row["matching_key_sets"])
    assert (
        row["source_turns"]
        == {"single-typo": 1, "five-turns": 5, "six-turns": 6, "long-50-turns": 50}[case]
    )
    assert row["new_valid_responses"] == (3 if case == "long-50-turns" else 1)
    assert row["known_typo_repaired"] is (True if case == "single-typo" else None)
    for private in ["synthetic:local", "PRIVATE", "Rozmawiamy", "transkrypcja", "http://"]:
        assert private not in json.dumps(row)


@pytest.mark.parametrize("mode", ["merge", "exception"])
def test_bad_responses_fail_with_safe_metadata(fake_server, mode):
    fake_server[0]["mode"] = mode
    row = probe.run_case("six-turns", "http://127.0.0.1:11434", "synthetic:local")
    assert row["result"] == "ERROR" and row["new_valid_responses"] == 0
    assert "PRIVATE" not in json.dumps(row)
    if mode == "merge":
        assert (
            row["mapping_error"] == "OLLAMA_BLOCK_MAP_INVALID: expected=6; received=2; reason=keys."
        )


def test_full_entrypoint_hashes_module_and_restores_alias(tmp_path, monkeypatch, fake_server):
    shutil.copyfile(
        ROOT / "src/ewp_transcripts/ollama_correction.py", tmp_path / "correction_probe_module.py"
    )
    module_sha = hashlib.sha256((tmp_path / "correction_probe_module.py").read_bytes()).hexdigest()
    (tmp_path / "manifest.json").write_text(
        json.dumps({"files": {"correction_probe_module.py": {"sha256": module_sha}}})
    )
    (tmp_path / "arguments.json").write_text(
        json.dumps({"endpoint": "http://127.0.0.1:11434", "model": "synthetic:local"})
    )
    monkeypatch.setattr(probe, "__file__", str(tmp_path / "probe.py"))
    monkeypatch.setattr(probe, "version", lambda _: "0.29.3")
    monkeypatch.setattr(
        "sys.argv",
        [
            "probe.py",
            "--arguments",
            str(tmp_path / "arguments.json"),
            "--output",
            str(tmp_path / "metadata.json"),
        ],
    )
    original = ollama_adapter.ollama_correction
    probe.main()
    assert ollama_adapter.ollama_correction is original is ollama_correction
    report = json.loads((tmp_path / "metadata.json").read_text())
    assert report["result"] == "PASS" and report["probe_version"] == 3
    assert len(report["cases"]) == 4 and report["contract"] == "owned-block-map-v1"
    assert report["module_sha256"] == module_sha
    for private in [str(tmp_path), "synthetic:local", "PRIVATE_TEXT", "http://"]:
        assert private not in json.dumps(report)
    (tmp_path / "correction_probe_module.py").write_text('raise RuntimeError("DO_NOT_RUN")')
    with pytest.raises(ValueError, match="PROBE_MODULE_HASH_MISMATCH"):
        probe.main()
