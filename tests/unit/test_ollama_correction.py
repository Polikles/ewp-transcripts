"""Synthetic native correction: context compaction, subdivision and fail-closed budgets."""

import io
import json
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest

from ewp_transcripts import ollama_api, ollama_correction
from ewp_transcripts.domain.correction import (
    CorrectionDictionaryTerm,
    CorrectionRequest,
    CorrectionToken,
)
from ewp_transcripts.domain.errors import (
    CorrectionNumericLiteralError,
    CorrectionTokenDriftError,
    InvalidCorrectionResponseError,
    PermanentCorrectionProviderError,
    RetryableCorrectionProviderError,
)
from ewp_transcripts.ollama_adapter import OllamaConfig, OllamaCorrectionProvider
from ewp_transcripts.ollama_api import OllamaError


def request(count=600):
    def token(i, text):
        return CorrectionToken(
            local_index=i,
            token_id=f"word_{i + 100:06d}",
            text=text,
            speaker_id=f"speaker_{max(i, 0) // 12 % 2 + 1:03d}",
        )

    return CorrectionRequest(
        operation_id="synthetic",
        prompt_id="faithful",
        prompt_sha256="0" * 64,
        language="pl",
        editable_tokens=tuple(
            token(i, "transkrypcjaa" if i % 199 == 0 else "tekst") for i in range(count)
        ),
        preceding_context=tuple(token(i, "przed") for i in range(-80, 0)),
        following_context=tuple(token(count + i, "po") for i in range(80)),
    )


def provider(
    *,
    limit=None,
    truncate=False,
    invalid=False,
    mode="json-schema",
    drift_limit=None,
    numeric_limit=None,
):
    calls = []
    accepted = []

    def transport(method, url, payload, timeout):
        assert timeout > 0
        if url.endswith("/api/tags"):
            return {"models": [{"name": "synthetic:local", "digest": "a" * 64, "size": 500}]}
        if url.endswith("/api/show"):
            return {"capabilities": ["completion"]}
        content = payload["messages"][1]["content"]
        task = json.loads(content)
        assert ("format" in payload) == (mode == "json-schema")
        if mode == "json-schema":
            assert payload["format"] == task["response_schema"]
        calls.append(task)
        count = sum(len(b["text"].split()) for b in task["editable_speaker_blocks"])
        rejected = limit is not None and count > limit
        if rejected and not truncate:
            raise OllamaError(
                "OLLAMA_CONTEXT_LIMIT", "Ollama input exceeds the local context limit."
            )
        if not rejected:
            accepted.append(task)
        answer = {
            "corrected_blocks": {
                "wrong" if invalid else b["block_id"]: b["text"].replace(
                    "transkrypcjaa", "transkrypcja"
                )
                for b in task["editable_speaker_blocks"]
            }
        }
        if drift_limit is not None and count > drift_limit:
            first = max(
                answer["corrected_blocks"], key=lambda k: len(answer["corrected_blocks"][k].split())
            )
            answer["corrected_blocks"][first] = "tekst"
        if numeric_limit is not None and count > numeric_limit:
            answer["corrected_blocks"] = {
                key: value.replace("41.2", "42.2")
                for key, value in answer["corrected_blocks"].items()
            }
        return {
            "model": "synthetic:local",
            "done": True,
            "done_reason": "length" if rejected else "stop",
            "message": {"content": json.dumps(answer)},
            "prompt_eval_count": 10,
            "eval_count": 20,
        }

    instance = OllamaCorrectionProvider(
        OllamaConfig(model_id="synthetic:local", output_mode=mode), transport=transport
    )
    return instance, calls, accepted


def numeric_request(count=160):
    source = request(count)
    tokens = list(source.editable_tokens)
    tokens[0] = tokens[0].model_copy(update={"text": "41.2"})
    return source.model_copy(update={"editable_tokens": tuple(tokens), "operation_id": "a" * 64})


def test_changed_numbers_retry_smaller_spans_and_still_preserve_parent():
    instance, calls, _ = provider(numeric_limit=80)
    source = numeric_request()
    response = instance.correct(source, timeout_seconds=30)
    assert len(calls) == 3 and instance.completed_responses == 2
    assert response.corrected_text.split()[0] == "41.2"
    assert "42.2" not in response.corrected_text
    assert len(response.corrected_text.split()) == len(source.editable_tokens)


def test_persistent_numeric_failure_is_content_free_and_not_cached(tmp_path):
    from ewp_transcripts.correction_state import call_correction_resumable

    instance, calls, _ = provider(numeric_limit=0)
    with pytest.raises(CorrectionNumericLiteralError) as raised:
        call_correction_resumable(instance, numeric_request(12), state_directory=tmp_path)
    assert raised.value.source_count == raised.value.received_count == 1
    assert raised.value.first_difference == 1
    assert "41.2" not in str(raised.value) and "42.2" not in str(raised.value)
    assert not list(tmp_path.glob("*.json")) and instance.completed_responses == 0
    assert 1 < len(calls) < 16


@pytest.mark.parametrize("mode", ["json-schema", "json-text"])
@pytest.mark.parametrize("adaptive", [None, "context", "length"])
def test_all_words_speakers_and_change_offsets_survive_subdivision(mode, adaptive):
    instance, calls, accepted = provider(
        limit=100 if adaptive else None, truncate=adaptive == "length", mode=mode
    )
    source = request()
    result = instance.correct(source, timeout_seconds=30)
    assert result.operation_id == source.operation_id and len(result.corrected_text.split()) == 600
    assert [c.start_index for c in result.proposed_changes] == [0, 199, 398, 597]
    assert instance.completed_responses == len(accepted) == (6 if adaptive else 3)
    assert len(calls) == (9 if adaptive else 3)
    assert result.usage.input_tokens == len(accepted) * 10
    assert result.usage.output_tokens == len(accepted) * 20
    original = [(t.speaker_id, t.text) for t in source.editable_tokens]
    transmitted = [
        (b["speaker_id"], word)
        for t in accepted
        for b in t["editable_speaker_blocks"]
        for word in b["text"].split()
    ]
    assert transmitted == original
    for task in calls:
        for side in ["preceding_read_only_context", "following_read_only_context"]:
            assert all(set(block) == {"speaker_id", "text"} for block in task[side])
    assert len(json.dumps(calls[0], ensure_ascii=False)) < 10000


def test_failed_smallest_unit_and_invalid_schema_never_become_zero_edit_success():
    instance, _, _ = provider(limit=0)
    with pytest.raises(PermanentCorrectionProviderError, match="OLLAMA_CONTEXT_LIMIT"):
        instance.correct(request(1), timeout_seconds=10)
    instance, calls, _ = provider(invalid=True)
    with pytest.raises(InvalidCorrectionResponseError):
        instance.correct(request(10), timeout_seconds=10)
    assert len(calls) == 1 and instance.completed_responses == 0


def test_request_count_and_deadline_are_bounded(monkeypatch):
    monkeypatch.setattr(ollama_correction, "MAX_CALLS", 2)
    instance, calls, _ = provider()
    with pytest.raises(PermanentCorrectionProviderError, match="OLLAMA_CORRECTION_LIMIT"):
        instance.correct(request(), timeout_seconds=30)
    assert len(calls) == 2
    clock = iter([10.0, 11.0])
    monkeypatch.setattr(ollama_correction, "time", SimpleNamespace(monotonic=lambda: next(clock)))
    with pytest.raises(RetryableCorrectionProviderError, match="timed out"):
        instance.correct(request(), timeout_seconds=0.1)


@pytest.mark.parametrize(
    "status,body,code",
    [
        (400, b'{"error":"input length exceeds context window PRIVATE"}', "OLLAMA_CONTEXT_LIMIT"),
        (400, b'{"error":"PRIVATE_TOKEN"}', "OLLAMA_HTTP_REJECTED"),
        (400, b"{}", "OLLAMA_HTTP_REJECTED"),
        (400, b"x" * 16385, "OLLAMA_HTTP_REJECTED"),
        (403, b'{"error":"context window"}', "OLLAMA_HTTP_REJECTED"),
    ],
)
def test_native_http_context_classification_is_bounded_and_content_free(
    monkeypatch, status, body, code
):
    error = HTTPError("http://127.0.0.1:11434", status, "PRIVATE_REASON", {}, io.BytesIO(body))

    def reject(*args, **kwargs):
        raise error

    monkeypatch.setattr(ollama_api, "open_provider", reject)
    with pytest.raises(OllamaError) as raised:
        ollama_api._http_transport("POST", "http://127.0.0.1:11434/api/chat", {}, 3)
    assert raised.value.code == code and "PRIVATE" not in str(raised.value)
    assert error.fp.closed


@pytest.mark.parametrize("lengths", [(3, 2, 44, 66, 85), (3, 2, 44, 39, 33, 79)])
@pytest.mark.parametrize("mode", ["json-schema", "json-text"])
def test_repeated_speaker_turns_have_separate_required_keys(lengths, mode):
    tokens = []
    for turn, length in enumerate(lengths):
        for _ in range(length):
            i = len(tokens)
            tokens.append(
                CorrectionToken(
                    local_index=i,
                    token_id=f"word_{i:06d}",
                    text="tekst",
                    speaker_id=f"speaker_{turn % 2:03d}",
                )
            )
    source = request(1).model_copy(update={"editable_tokens": tuple(tokens)})
    from ewp_transcripts.lm_studio_adapter import LmStudioAdapterConfig

    payload = ollama_correction._request(
        LmStudioAdapterConfig(model_id="synthetic", output_mode=mode), source
    )
    task = json.loads(payload["messages"][1]["content"])
    schema = task["response_schema"]
    blocks = task["editable_speaker_blocks"]
    ids = [b["block_id"] for b in blocks]
    assert len(set(b["speaker_id"] for b in blocks)) == 2
    assert len(ids) == len(lengths) and len(set(ids)) == len(ids)
    assert schema["properties"]["corrected_blocks"]["required"] == ids
    assert schema["properties"]["corrected_blocks"]["additionalProperties"] is False
    assert ("response_format" in payload) == (mode == "json-schema")
    # A model may reorder object keys; binding uses IDs, never dict/response position.
    answer = {"corrected_blocks": {b["block_id"]: b["text"] for b in reversed(blocks)}}
    document = {"choices": [{"message": {"content": json.dumps(answer)}}]}
    result = ollama_correction._response(document, source)
    assert result.corrected_text == " ".join(t.text for t in source.editable_tokens)
    assert result.operation_id == source.operation_id
    # Collapsing turns into two speaker entries is rejected, never filled from source.
    document["choices"][0]["message"]["content"] = json.dumps(
        {"corrected_blocks": {"speaker_000": "tekst", "speaker_001": "tekst"}}
    )
    with pytest.raises(
        InvalidCorrectionResponseError,
        match=f"expected={len(lengths)}; received=2; reason=keys",
    ):
        ollama_correction._response(document, source)


@pytest.mark.parametrize(
    "content,reason",
    [
        ('{"corrected_blocks":{}}', "keys"),
        ('{"corrected_blocks":{"block_000001":"tekst","PRIVATE_TRANSCRIPT":"secret"}}', "keys"),
        ('{"corrected_blocks":{"block_000001":null}}', "values"),
        ('{"corrected_blocks":{"block_000001":" "}}', "values"),
        ('{"corrected_blocks":{"block_000001":"tekst","block_000001":"other"}}', "duplicate"),
        (
            '{"corrected_blocks":{"block_000001":"tekst"},"explanation":"PRIVATE_TRANSCRIPT"}',
            "shape",
        ),
        ('{"speaker_blocks":[]}', "shape"),
        ("PRIVATE_TRANSCRIPT", "json"),
    ],
)
def test_invalid_map_has_content_free_diagnostics(content, reason):
    document = {"choices": [{"message": {"content": content}}]}
    with pytest.raises(InvalidCorrectionResponseError) as error:
        ollama_correction._response(document, request(1))
    assert "reason=" + reason in str(error.value)
    assert "PRIVATE_TRANSCRIPT" not in str(error.value)


def test_protocol_change_invalidates_resume_identity():
    from ewp_transcripts import ollama_adapter

    instance, _, _ = provider()
    instance.preflight()
    before = instance.prompt_sha256("faithful")
    original = ollama_adapter.ollama_correction.REQUEST_CONTRACT
    try:
        ollama_adapter.ollama_correction.REQUEST_CONTRACT = "compact-speaker-context-v1"
        assert instance.prompt_sha256("faithful") != before
    finally:
        ollama_adapter.ollama_correction.REQUEST_CONTRACT = original


def test_owned_block_parts_retain_the_selected_dictionary_terms():
    service, calls, accepted = provider()
    document = request().model_copy(
        update={
            "dictionary_id": "synthetic-v1",
            "dictionary_sha256": "d" * 64,
            "dictionary_terms": (
                CorrectionDictionaryTerm(source="transkrypcjaa", target="transkrypcja"),
            ),
        }
    )
    service.correct(document, timeout_seconds=30)
    assert len(calls) == 3
    for task in calls:
        terms = task["approved_project_dictionary"]
        assert terms["dictionary_id"] == "synthetic-v1"
        assert terms["sha256"] == "d" * 64
        assert terms["terms"] == [{"source": "transkrypcjaa", "target": "transkrypcja"}]


def test_ollama_retries_drift_with_smaller_parts_without_weakening_validation():
    service, calls, accepted = provider(drift_limit=100)
    result = service.correct(request(), timeout_seconds=30)
    assert len(result.corrected_text.split()) == 600
    assert len(calls) == 9 and service.completed_responses == 6
    assert [c.start_index for c in result.proposed_changes] == [0, 199, 398, 597]


def test_drift_retry_budget_reports_safe_counts_and_retains_source(monkeypatch):
    monkeypatch.setattr(ollama_correction, "MAX_CALLS", 2)
    service, calls, accepted = provider(drift_limit=10)
    original = request()
    before = original.model_dump_json()
    with pytest.raises(PermanentCorrectionProviderError) as failure:
        service.correct(original, timeout_seconds=30)
    message = str(failure.value)
    assert "OLLAMA_CORRECTION_LIMIT" in message and "block_token_drift" in message
    assert "expected=" in message and "received=" in message and "allowed=" in message
    assert "LM Studio" not in message and "transkrypcjaa" not in message
    assert len(calls) == 2 and service.completed_responses == 0
    assert original.model_dump_json() == before


def test_smaller_valid_parts_cannot_bypass_original_speaker_drift_limit():
    service, calls, accepted = provider(drift_limit=0)
    source = request(20)
    source = source.model_copy(
        update={
            "editable_tokens": tuple(
                t.model_copy(update={"speaker_id": "speaker_001"}) for t in source.editable_tokens
            )
        }
    )
    with pytest.raises(CorrectionTokenDriftError, match="expected=10; received=2; allowed=4"):
        service.correct(source, timeout_seconds=30)


def test_regular_native_part_boundary_rechecks_the_original_short_turn():
    def transport(method, url, payload, timeout):
        if url.endswith("/api/tags"):
            return {"models": [{"name": "synthetic:local", "digest": "a" * 64, "size": 1}]}
        if url.endswith("/api/show"):
            return {"capabilities": ["completion"]}
        task = json.loads(payload["messages"][1]["content"])
        blocks = {
            b["block_id"]: "tekst" if len(b["text"].split()) <= 4 else b["text"]
            for b in task["editable_speaker_blocks"]
        }
        return {
            "model": "synthetic:local",
            "done": True,
            "done_reason": "stop",
            "message": {"content": json.dumps({"corrected_blocks": blocks})},
        }

    service = OllamaCorrectionProvider(
        OllamaConfig(model_id="synthetic:local"), transport=transport
    )
    source = request(204)
    source = source.model_copy(
        update={
            "editable_tokens": tuple(
                t.model_copy(
                    update={
                        "speaker_id": "speaker_001" if i < 196 else "speaker_002",
                        "text": "tekst",
                    }
                )
                for i, t in enumerate(source.editable_tokens)
            )
        }
    )
    with pytest.raises(CorrectionTokenDriftError, match="expected=8; received=2; allowed=4"):
        service.correct(source, timeout_seconds=30)
