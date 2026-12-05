"""Process-local block-map trial; four synthetic cases, no installed-file/workspace writes."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import time
from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path
from typing import Any

from ewp_transcripts import ollama_adapter, ollama_api
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionToken

CASES = ("single-typo", "five-turns", "six-turns", "long-50-turns")
PROFILES = {"five-turns": (3, 2, 44, 66, 85), "six-turns": (3, 2, 44, 39, 33, 79)}


@contextmanager
def overlay(module_path: Path):
    # This alias belongs only to this short-lived Python process, never the running app.
    spec = importlib.util.spec_from_file_location("ewp_block_probe_v3", module_path)
    if spec is None or spec.loader is None:
        raise ValueError("PROBE_MODULE_UNAVAILABLE")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    original = ollama_adapter.ollama_correction
    ollama_adapter.ollama_correction = module
    try:
        yield module
    finally:
        ollama_adapter.ollama_correction = original


def request_for(case: str) -> CorrectionRequest:
    if case not in CASES:
        raise ValueError("Unknown synthetic case")
    lengths = (8,) if case == "single-typo" else PROFILES.get(case, (12,) * 50)
    ordinary = ["Rozmawiamy", "dzisiaj", "o", "nagrywaniu", "głosu", "i", "zapisywaniu", "tekstu."]
    labels = [f"speaker_{turn % 2 + 1:03d}" for turn, n in enumerate(lengths) for _ in range(n)]
    words = (ordinary * 80)[: sum(lengths)]
    if case == "single-typo":
        words = [
            "To",
            "jest",
            "przykładowa",
            "transkrypcjaa",
            "nagrania",
            "z",
            "dzisiejszego",
            "spotkania.",
        ]

    def token(i: int, text: str, speaker: str) -> CorrectionToken:
        return CorrectionToken(
            local_index=i, token_id=f"word_{i + 100:06d}", text=text, speaker_id=speaker
        )

    context = case != "single-typo"
    return CorrectionRequest(
        operation_id="synthetic-block-map-" + case,
        prompt_id="faithful-correction-probe",
        prompt_sha256="0" * 64,
        language="pl",
        editable_tokens=tuple(token(i, word, labels[i]) for i, word in enumerate(words)),
        preceding_context=tuple(
            token(i - 80, ordinary[i % len(ordinary)], "speaker_001") for i in range(80)
        )
        if context
        else (),
        following_context=tuple(
            token(len(words) + i, ordinary[i % len(ordinary)], "speaker_002") for i in range(80)
        )
        if context
        else (),
    )


def run_case(case: str, endpoint: str, model: str) -> dict[str, Any]:
    request = request_for(case)
    metrics: dict[str, Any] = {
        "case": case,
        "source_words": len(request.editable_tokens),
        "source_turns": sum(
            i == 0 or t.speaker_id != request.editable_tokens[i - 1].speaker_id
            for i, t in enumerate(request.editable_tokens)
        ),
        "chat_attempts": 0,
        "expected_blocks": [],
        "returned_blocks": [],
        "matching_key_sets": [],
        "new_valid_responses": 0,
        "changes": None,
        "known_typo_repaired": None,
        "result": "ERROR",
        "error_code": "",
        "mapping_error": "",
    }

    def transport(method: str, url: str, payload: dict | None, timeout: float) -> dict:
        chat = url.endswith("/api/chat")
        expected = set()
        if chat:
            metrics["chat_attempts"] += 1
            task = json.loads(payload["messages"][1]["content"])
            expected = {b["block_id"] for b in task["editable_speaker_blocks"]}
            metrics["expected_blocks"].append(len(expected))
            metrics["returned_blocks"].append(None)
            metrics["matching_key_sets"].append(None)
        document = ollama_api._http_transport(method, url, payload, timeout)
        if chat:
            try:
                reply = json.loads(document["message"]["content"])
                blocks = reply.get("corrected_blocks") if isinstance(reply, dict) else None
                if isinstance(blocks, dict):
                    metrics["returned_blocks"][-1] = len(blocks)
                    metrics["matching_key_sets"][-1] = set(blocks) == expected
            except (ValueError, KeyError, TypeError, RecursionError):
                pass
        return document

    started = time.monotonic()
    provider = ollama_adapter.OllamaCorrectionProvider(
        ollama_adapter.OllamaConfig(model_id=model, endpoint=endpoint), transport=transport
    )
    try:
        result = provider.correct(request, timeout_seconds=120)
        metrics["changes"] = len(result.proposed_changes)
        if case == "single-typo":
            metrics["known_typo_repaired"] = (
                "transkrypcjaa" not in result.corrected_text
                and "transkrypcja" in result.corrected_text
            )
        metrics["result"] = "VALIDATED"
    except Exception as error:
        code = getattr(error, "code", "UNCLASSIFIED_FAILURE")
        metrics["error_code"] = (
            code
            if code
            in {
                "INVALID_CORRECTION_RESPONSE",
                "CORRECTION_PROVIDER_PERMANENT",
                "CORRECTION_PROVIDER_RETRYABLE",
                "OLLAMA_UNAVAILABLE",
                "OLLAMA_HTTP_REJECTED",
                "OLLAMA_MODEL_MISSING",
                "OLLAMA_MODEL_INVALID",
                "OLLAMA_CLOUD_MODEL",
            }
            else "UNCLASSIFIED_FAILURE"
        )
        message = str(error)
        if re.fullmatch(
            r"OLLAMA_BLOCK_MAP_INVALID: expected=\d+; received=\d+; "
            r"reason=(keys|shape|values|duplicate|json)\.",
            message,
        ):
            metrics["mapping_error"] = message
    metrics["new_valid_responses"] = provider.completed_responses
    metrics["elapsed_ms"] = round((time.monotonic() - started) * 1000)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arguments", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    document = json.loads(args.arguments.read_text(encoding="utf-8-sig"))
    endpoint, model = document["endpoint"], document["model"]
    if not re.fullmatch(r"http://(?:127\.0\.0\.1|localhost|\[::1\]):([1-9][0-9]{0,4})/?", endpoint):
        raise ValueError("Literal HTTP loopback root required")
    if not isinstance(model, str) or not model.strip() or len(model) > 256:
        raise ValueError("Exact local model required")
    installed = version("ewp-transcripts")
    if installed != "0.29.3":
        raise ValueError("This probe requires installed EwP 0.29.3")
    base = Path(__file__).resolve().parent
    module_path = base / "correction_probe_module.py"
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    module_sha = hashlib.sha256(module_path.read_bytes()).hexdigest()
    if module_sha != manifest["files"][module_path.name]["sha256"]:
        raise ValueError("PROBE_MODULE_HASH_MISMATCH")
    server_version = "unknown"
    try:
        value = ollama_api._http_transport(
            "GET", endpoint.rstrip("/") + "/api/version", None, 3
        ).get("version")
        if isinstance(value, str) and re.fullmatch(r"\d{1,5}\.\d{1,5}\.\d{1,5}", value):
            server_version = value
    except ollama_api.OllamaError:
        pass
    rows = []
    with overlay(module_path) as module:
        for case in CASES:
            print("Synthetic case: " + case, flush=True)
            row = run_case(case, endpoint, model)
            rows.append(row)
            print("Case result: " + row["result"] + "; code: " + row["error_code"], flush=True)
        contract = module.REQUEST_CONTRACT
    passing = (
        all(row["result"] == "VALIDATED" for row in rows) and rows[0]["known_typo_repaired"] is True
    )
    report = {
        "schema": 1,
        "probe_version": 3,
        "installed_version": installed,
        "server_version": server_version,
        "contract": contract,
        "module_sha256": module_sha,
        "result": "PASS" if passing else "REVIEW_REQUIRED",
        "scope": (
            "synthetic-only; process-local module; no installed files/workspaces/media/"
            "credentials changed; no egress verdict"
        ),
        "cases": rows,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Mapping probe result: " + report["result"], flush=True)


if __name__ == "__main__":
    main()
