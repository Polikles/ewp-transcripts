"""Compact faithful Ollama correction with bounded, lossless request subdivision."""

from __future__ import annotations

import hashlib
import time
from collections.abc import Callable

from ewp_transcripts.correction import validate_correction_response
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionResponse, CorrectionUsage
from ewp_transcripts.domain.errors import (
    PermanentCorrectionProviderError,
    RetryableCorrectionProviderError,
)
from ewp_transcripts.lm_studio_adapter import (
    LmStudioAdapterConfig,
    _chat_request,
    _parse_chat_response,
)
from ewp_transcripts.ollama_api import OllamaClient, OllamaError

SYSTEM_PROMPT = """Repair only clear ASR recognition or spelling errors in the supplied
transcript. Preserve the spoken words, meaning, grammar, fillers, repetitions, order,
punctuation, capitalization and speakers. Never paraphrase, polish, translate or add facts.
Keep uncertain words unchanged. The context is read-only. Return only the required JSON:
copy operation_id exactly and return one speaker_blocks item per editable_speaker_blocks
item, in the same order, with the same speaker_id and corrected_text. Separate words by
one ASCII space. Correct only unmistakable lexical errors; otherwise copy the text.
"""
REQUEST_CONTRACT = "compact-speaker-context-v1"
MAX_EDITABLE_WORDS = 200
MAX_CALLS = 16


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
    context_limit = max(len(request.preceding_context), len(request.following_context))

    def part(start: int, end: int) -> CorrectionResponse:
        nonlocal calls
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RetryableCorrectionProviderError("Ollama correction timed out.")
        if calls >= MAX_CALLS:
            raise PermanentCorrectionProviderError(
                "OLLAMA_CORRECTION_LIMIT: Ollama correction exceeded its bounded request budget."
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
                _chat_request(wire, child, system_prompt=SYSTEM_PROMPT, compact_context=True),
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
        result = _parse_chat_response(
            document, child, output_mode=wire.output_mode, provider_label="Ollama"
        )
        completed()
        return result

    pieces = [
        (start, part(start, min(start + MAX_EDITABLE_WORDS, len(request.editable_tokens))))
        for start in range(0, len(request.editable_tokens), MAX_EDITABLE_WORDS)
    ]
    return _combine(request, pieces)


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
    return result
