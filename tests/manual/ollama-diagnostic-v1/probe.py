"""Synthetic correction comparison using the installed adapter; no workspace/media access."""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.error
import urllib.request
from contextlib import suppress
from importlib.metadata import version
from pathlib import Path
from typing import Any

from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionToken
from ewp_transcripts.domain.errors import InvalidCorrectionResponseError
from ewp_transcripts.ollama_adapter import OllamaConfig, OllamaCorrectionProvider
from ewp_transcripts.ollama_api import OllamaError
from ewp_transcripts.provider_http import open_provider, read_provider_response

CONCISE_PROMPT = """Repair only clear ASR recognition or spelling errors in the supplied
transcript. Preserve the spoken words, meaning, grammar, fillers, repetitions, order,
punctuation, capitalization and speakers. Never paraphrase, polish, translate or add facts.
Keep uncertain words unchanged. The context is read-only. Return only the required JSON:
copy operation_id exactly and return one speaker_blocks item per editable_speaker_blocks
item, in the same order, with the same speaker_id and corrected_text. Separate words by
one ASCII space. Correct only unmistakable lexical errors; otherwise copy the text.
"""
CASES = (
    "pl-clean",
    "pl-typo-current",
    "pl-typo-concise",
    "en-typo-current",
    "pl-long-current",
    "pl-long-concise",
)
ERROR_CODES = {
    "OLLAMA_TIMEOUT",
    "OLLAMA_UNAVAILABLE",
    "OLLAMA_HTTP_REJECTED",
    "OLLAMA_RESPONSE_INVALID",
    "OLLAMA_RESPONSE_TRUNCATED",
    "OLLAMA_MODEL_MISSING",
    "OLLAMA_CLOUD_MODEL",
    "OLLAMA_MODEL_INVALID",
    "OLLAMA_MODEL_CHANGED",
    "OLLAMA_PREFLIGHT_REQUIRED",
}


def request_for(case: str) -> CorrectionRequest:
    if case not in CASES:
        raise ValueError("Unknown synthetic case")
    english = case.startswith("en-")
    sentence = (
        "The transcripton contains one obvious spelling error."
        if english
        else "To jest przykładowa transkrypcjaa nagrania z dzisiejszego spotkania."
    )
    if case == "pl-clean":
        sentence = sentence.replace("transkrypcjaa", "transkrypcja")
    words = sentence.split()
    if "long" in case:
        words = (
            words
            + ["Rozmawiamy", "dzisiaj", "o", "nagrywaniu", "głosu", "i", "zapisywaniu", "tekstu."]
            * 80
        )[:600]

    def token(index: int, word: str) -> CorrectionToken:
        return CorrectionToken(
            local_index=index,
            token_id=f"word_{index + 100:06d}",
            text=word,
            speaker_id=f"speaker_{(max(0, index) // 12) % 2 + 1:03d}",
        )

    context = [
        "To",
        "jest",
        "wyłącznie",
        "syntetyczny",
        "kontekst",
        "do",
        "testu",
        "długości",
        "zapytania.",
    ] * 10
    return CorrectionRequest(
        operation_id="synthetic-ollama-correction-diagnostic-" + case,
        prompt_id="faithful-correction-diagnostic",
        prompt_sha256="0" * 64,
        language="en" if english else "pl",
        editable_tokens=tuple(token(i, word) for i, word in enumerate(words)),
        preceding_context=tuple(token(i - 80, word) for i, word in enumerate(context[:80]))
        if "long" in case
        else (),
        following_context=tuple(token(i + 600, word) for i, word in enumerate(context[:80]))
        if "long" in case
        else (),
    )


def error_category(body: bytes) -> str:
    """Classify a bounded server error in memory; never export the error text."""
    try:
        text = json.loads(body).get("error", "")
    except (ValueError, AttributeError):
        return "unclassified"
    if not isinstance(text, str):
        return "unclassified"
    text = text.lower()
    if any(
        fragment in text
        for fragment in (
            "input length exceeds",
            "context length",
            "context window",
            "too many tokens",
            "prompt is too long",
            "input is too long",
        )
    ):
        return "context-limit"
    if any(
        fragment in text
        for fragment in ("out of memory", "unable to load model", "failed to load model")
    ):
        return "model-load"
    if any(
        fragment in text for fragment in ("invalid schema", "invalid format", "invalid json schema")
    ):
        return "format-rejected"
    return "unclassified"


def safe_count(value: Any) -> int | None:
    return value if type(value) is int and 0 <= value <= 1_000_000_000 else None


def transport_for(metrics: dict[str, Any]):
    def transport(method: str, url: str, payload: dict | None, timeout: float) -> dict:
        body = json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None
        chat = url.endswith("/api/chat")
        if chat:
            metrics["chat_attempts"] += 1
            metrics["request_bytes"] = len(body or b"")
            if metrics["concise_prompt"]:
                payload["messages"][0]["content"] = CONCISE_PROMPT
                body = json.dumps(payload, ensure_ascii=False).encode()
                metrics["request_bytes"] = len(body)
        request = urllib.request.Request(
            url,
            data=body,
            method=method,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with open_provider(request, timeout=timeout) as response:  # noqa: S310
                raw = read_provider_response(response, limit=4_194_304 if chat else 1_048_576)
                if chat:
                    metrics["http_status"] = response.status
            document = json.loads(raw)
        except urllib.error.HTTPError as error:
            if chat:
                metrics["http_status"] = safe_count(error.code)
                with suppress(OSError, ValueError):
                    metrics["server_error_category"] = error_category(
                        read_provider_response(error, limit=16_384)
                    )
            error.close()
            raise OllamaError(
                "OLLAMA_HTTP_REJECTED",
                "Synthetic request rejected.",
                retryable=error.code == 429 or error.code >= 500,
            ) from None
        except (TimeoutError, urllib.error.URLError):
            raise OllamaError("OLLAMA_UNAVAILABLE", "Synthetic connection failed.") from None
        except (OSError, ValueError):
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Synthetic response invalid.") from None
        if not isinstance(document, dict):
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Synthetic response invalid.")
        if chat:
            reason = document.get("done_reason")
            metrics["done_reason"] = (
                reason if reason in ("stop", "length", "load", "unload") else "other"
            )
            metrics["input_tokens"] = safe_count(document.get("prompt_eval_count"))
            metrics["output_tokens"] = safe_count(document.get("eval_count"))
            message = document.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            metrics["response_chars"] = len(content) if isinstance(content, str) else None
        return document

    return transport


def run_case(case: str, endpoint: str, model: str) -> dict[str, Any]:
    request = request_for(case)
    metrics: dict[str, Any] = {
        "case": case,
        "concise_prompt": case.endswith("concise"),
        "editable_words": len(request.editable_tokens),
        "context_words": len(request.preceding_context) + len(request.following_context),
        "speaker_blocks": sum(
            i == 0 or t.speaker_id != request.editable_tokens[i - 1].speaker_id
            for i, t in enumerate(request.editable_tokens)
        ),
        "chat_attempts": 0,
        "request_bytes": None,
        "http_status": None,
        "done_reason": "unavailable",
        "input_tokens": None,
        "output_tokens": None,
        "response_chars": None,
        "server_error_category": "unclassified",
        "result": "FAIL",
        "error_code": "",
        "changes": None,
        "known_typo_repaired": None,
    }
    started = time.monotonic()
    try:
        provider = OllamaCorrectionProvider(
            OllamaConfig(model_id=model, endpoint=endpoint),
            transport=transport_for(metrics),
        )
        response = provider.correct(request, timeout_seconds=120)
        metrics["changes"] = len(response.proposed_changes)
        typo, repaired = (
            ("transcripton", "transcription")
            if request.language == "en"
            else ("transkrypcjaa", "transkrypcja")
        )
        source = " ".join(t.text for t in request.editable_tokens)
        metrics["known_typo_repaired"] = (
            typo not in response.corrected_text and repaired in response.corrected_text
            if typo in source
            else None
        )
        metrics["result"] = "VALID_RESPONSE"
    except InvalidCorrectionResponseError:
        metrics["error_code"] = "CORRECTION_RESPONSE_INVALID"
    except Exception as error:
        # Adapter exceptions may wrap OllamaError; reject all free-form text.
        prefix = str(error).split(":", 1)[0]
        metrics["error_code"] = prefix if prefix in ERROR_CODES else "UNCLASSIFIED_FAILURE"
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
    if installed != "0.29.2":
        raise ValueError("This probe requires installed EwP 0.29.2")
    server_version = "unknown"
    try:
        candidate = transport_for({})("GET", endpoint.rstrip("/") + "/api/version", None, 3).get(
            "version"
        )
        if isinstance(candidate, str) and re.fullmatch(r"\d{1,5}\.\d{1,5}\.\d{1,5}", candidate):
            server_version = candidate
    except OllamaError:
        pass
    rows = []
    for case in CASES:
        print("Synthetic case: " + case, flush=True)
        rows.append(run_case(case, endpoint, model))
    report = {
        "schema": 1,
        "probe_version": 1,
        "installed_version": installed,
        "server_version": server_version,
        "scope": (
            "synthetic-only; no workspace, transcript, credentials or model management; "
            "no egress verdict"
        ),
        "cases": rows,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
