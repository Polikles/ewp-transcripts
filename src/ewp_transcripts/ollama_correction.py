"""Compact faithful Ollama correction with bounded, lossless request subdivision."""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Callable
from dataclasses import replace
from typing import Any, NoReturn

from ewp_transcripts.correction import (
    _require_numeric_literals_unchanged,
    validate_correction_response,
)
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionResponse, CorrectionUsage
from ewp_transcripts.domain.errors import (
    CorrectionNumericLiteralError,
    CorrectionTokenDriftError,
    InvalidCorrectionResponseError,
    PermanentCorrectionProviderError,
    RetryableCorrectionProviderError,
)
from ewp_transcripts.lm_studio_adapter import (
    LmStudioAdapterConfig,
    _chat_request,
    _parse_chat_response,
    _require_block_token_count,
    _speaker_blocks,
)
from ewp_transcripts.ollama_api import OllamaClient, OllamaError

SYSTEM_PROMPT = """Repair only clear ASR recognition or spelling errors in the supplied
transcript. Preserve the spoken words, meaning, grammar, fillers, repetitions, order,
punctuation, capitalization and speakers. Never paraphrase, polish, translate or add facts.
Keep uncertain words unchanged. The context is read-only. Return only the required JSON:
one corrected_blocks object with every supplied block_id as a required key and that block's
corrected text as its value. Never merge separate turns, even when they have the same speaker.
Keep each block's words in its own block. Do not return speaker IDs, context or operation_id.
Separate words by one ASCII space. Correct only unmistakable lexical errors; otherwise copy text.
Copy every numeric literal exactly, including digits and decimal separators.
Never convert numbers to words or words to digits, round values or normalize their notation.
"""
REQUEST_CONTRACT = "owned-block-map-v1"
MAX_EDITABLE_WORDS = 200
MAX_CALLS = 16
RETRY_POLICY = "bounded-context-length-drift-numeric-parent-v4"


def correct(
    client: OllamaClient,
    wire: LmStudioAdapterConfig,
    request: CorrectionRequest,
    *,
    timeout_seconds: float,
    completed: Callable[[], None],
) -> CorrectionResponse:
    deadline = time.monotonic() + timeout_seconds
    calls = 0
    last_rejection: CorrectionTokenDriftError | CorrectionNumericLiteralError | None = None
    context_limit = max(len(request.preceding_context), len(request.following_context))

    def part(start: int, end: int) -> CorrectionResponse:
        nonlocal calls, last_rejection
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RetryableCorrectionProviderError("Ollama correction timed out.")
        if calls >= MAX_CALLS:
            detail = f" Last rejection: {last_rejection}" if last_rejection is not None else ""
            raise PermanentCorrectionProviderError(
                "OLLAMA_CORRECTION_LIMIT: Ollama correction exceeded its bounded request budget."
                + detail
            )
        child = request
        if start or end != len(request.editable_tokens):
            before = request.preceding_context + request.editable_tokens[:start]
            before = before[-context_limit:] if context_limit else ()
            after = request.editable_tokens[end:] + request.following_context
            child = request.model_copy(
                update={
                    "operation_id": hashlib.sha256(
                        f"{request.operation_id}:{start}:{end}:{REQUEST_CONTRACT}".encode()
                    ).hexdigest(),
                    "editable_tokens": tuple(
                        t.model_copy(update={"local_index": i})
                        for i, t in enumerate(request.editable_tokens[start:end])
                    ),
                    "preceding_context": tuple(
                        t.model_copy(update={"local_index": i - len(before)})
                        for i, t in enumerate(before)
                    )
                    if context_limit
                    else (),
                    "following_context": tuple(
                        t.model_copy(update={"local_index": end - start + i})
                        for i, t in enumerate(after[:context_limit])
                    ),
                }
            )
        calls += 1
        try:
            document = client.chat(
                wire.model_id,
                _request(wire, child),
                timeout_seconds=remaining,
            )
        except OllamaError as error:
            if (
                error.code in {"OLLAMA_CONTEXT_LIMIT", "OLLAMA_RESPONSE_TRUNCATED"}
                and end - start > 1
            ):
                middle = start + (end - start) // 2
                left, right = part(start, middle), part(middle, end)
                return _combine(child, [(0, left), (middle - start, right)])
            error_type = (
                RetryableCorrectionProviderError
                if error.retryable
                else PermanentCorrectionProviderError
            )
            raise error_type(str(error)) from None
        try:
            result = _response(document, child)
            _require_numeric_literals_unchanged(child, result)
        except (CorrectionTokenDriftError, CorrectionNumericLiteralError) as error:
            last_rejection = error
            if end - start <= 1:
                raise
            middle = start + (end - start) // 2
            left, right = part(start, middle), part(middle, end)
            return _combine(child, [(0, left), (middle - start, right)])
        completed()
        return result

    pieces = [
        (start, part(start, min(start + MAX_EDITABLE_WORDS, len(request.editable_tokens))))
        for start in range(0, len(request.editable_tokens), MAX_EDITABLE_WORDS)
    ]
    return _combine(request, pieces)


def _request(wire: LmStudioAdapterConfig, request: CorrectionRequest) -> dict[str, Any]:
    # Reuse the faithful input/dictionary serializer, then replace only Ollama's wire shape.
    payload = _chat_request(
        replace(wire, output_mode="json-schema"),
        request,
        system_prompt=SYSTEM_PROMPT,
        compact_context=True,
    )
    task = json.loads(payload["messages"][1]["content"])
    blocks = task["editable_speaker_blocks"]
    identifiers = [f"block_{i + 1:06d}" for i in range(len(blocks))]
    for identifier, block in zip(identifiers, blocks, strict=True):
        block["block_id"] = identifier
    schema = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "corrected_blocks": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    identifier: {"type": "string", "minLength": 1} for identifier in identifiers
                },
                "required": identifiers,
            }
        },
        "required": ["corrected_blocks"],
    }
    task["output_contract"] = (
        "Return exactly the required corrected_blocks keys; never group by speaker."
    )
    # Ground the instruction in both modes; do not populate a copy-the-source response template.
    task["response_schema"] = schema
    payload["messages"][1]["content"] = json.dumps(task, ensure_ascii=False)
    if wire.output_mode == "json-schema":
        payload["response_format"]["json_schema"]["schema"] = schema
    else:
        payload.pop("response_format")
    return payload


class _DuplicateKey(ValueError):
    pass


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateKey()
        result[key] = value
    return result


def _response(document: dict[str, Any], request: CorrectionRequest) -> CorrectionResponse:
    source = _speaker_blocks(request)
    identifiers = [f"block_{i + 1:06d}" for i in range(len(source))]

    def fail(reason: str, received: int = 0) -> NoReturn:
        raise InvalidCorrectionResponseError(
            f"OLLAMA_BLOCK_MAP_INVALID: expected={len(source)}; "
            f"received={received}; reason={reason}."
        )

    try:
        raw = json.loads(
            document["choices"][0]["message"]["content"], object_pairs_hook=_unique_pairs
        )
    except _DuplicateKey:
        fail("duplicate")
    except (ValueError, TypeError, KeyError, IndexError, RecursionError):
        fail("json")
    if not isinstance(raw, dict) or set(raw) != {"corrected_blocks"}:
        fail("shape")
    texts = raw["corrected_blocks"]
    if not isinstance(texts, dict):
        fail("shape")
    if set(texts) != set(identifiers):
        fail("keys", len(texts))
    if any(not isinstance(value, str) or not value.strip() for value in texts.values()):
        fail("values", len(texts))
    # Speaker ownership is fixed by the request, never assigned/inferred by the model.
    converted = {
        "operation_id": request.operation_id,
        "speaker_blocks": [
            {"speaker_id": block[0], "corrected_text": texts[identifier]}
            for identifier, block in zip(identifiers, source, strict=True)
        ],
    }
    response = {
        **document,
        "choices": [{"message": {"content": json.dumps(converted)}, "finish_reason": "stop"}],
    }
    return _parse_chat_response(
        response, request, output_mode="json-schema", provider_label="Ollama"
    )


def _combine(
    request: CorrectionRequest, pieces: list[tuple[int, CorrectionResponse]]
) -> CorrectionResponse:
    def total(name: str) -> int | None:
        values = [getattr(response.usage, name, None) for _, response in pieces]
        return (
            sum(value for value in values if value is not None)
            if all(value is not None for value in values)
            else None
        )

    result = CorrectionResponse(
        operation_id=request.operation_id,
        corrected_text=" ".join(response.corrected_text for _, response in pieces),
        proposed_changes=tuple(
            change.model_copy(
                update={
                    "start_index": change.start_index + offset,
                    "end_index": change.end_index + offset,
                }
            )
            for offset, response in pieces
            for change in response.proposed_changes
        ),
        usage=CorrectionUsage(
            input_tokens=total("input_tokens"),
            output_tokens=total("output_tokens"),
            cost_usd_micros=total("cost_usd_micros"),
        ),
    )
    validate_correction_response(request, result)
    _require_numeric_literals_unchanged(request, result)
    for block, (_, start, end, text) in enumerate(_speaker_blocks(request), start=1):
        received = len(text.split())
        for change in result.proposed_changes:
            if change.start_index == change.end_index:
                position = change.start_index
                if (
                    position not in {0, len(request.editable_tokens)}
                    and request.editable_tokens[position - 1].speaker_id
                    != request.editable_tokens[position].speaker_id
                ):
                    raise InvalidCorrectionResponseError(
                        "Correction insertion is at an ambiguous speaker boundary"
                    )
                belongs = start <= position < end or position == end == len(request.editable_tokens)
            else:
                belongs = change.start_index < end and change.end_index > start
                if belongs and not (start <= change.start_index <= change.end_index <= end):
                    raise InvalidCorrectionResponseError(
                        "Correction change crosses an original speaker boundary"
                    )
            if belongs:
                received += len(change.after.split()) - len(change.before.split())
        _require_block_token_count(end - start, received, block=block, provider="Ollama")
    return result
