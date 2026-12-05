"""Synthetic native correction: context compaction, subdivision and fail-closed budgets."""

import io
import json
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest

from ewp_transcripts import ollama_api, ollama_correction
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionToken
from ewp_transcripts.domain.errors import (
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


def provider(*, limit=None, truncate=False, invalid=False, mode="json-schema"):
    calls = []
    accepted = []

    def transport(method, url, payload, timeout):
        assert timeout > 0
        if url.endswith("/api/tags"):
            return {"models": [{"name": "synthetic:local", "digest": "a" * 64, "size": 500}]}
        if url.endswith("/api/show"):
            return {"capabilities": ["completion"]}
        content = payload["messages"][1]["content"]
        if mode == "json-text":
            content = content.split("TASK_INPUT:\n", 1)[1].split(
                "\n\nREQUIRED_RESPONSE_TEMPLATE:", 1
            )[0]
        task = json.loads(content)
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
            "speaker_blocks": [
                {
                    "speaker_id": "wrong" if invalid else b["speaker_id"],
                    "corrected_text": b["text"].replace("transkrypcjaa", "transkrypcja"),
                }
                for b in task["editable_speaker_blocks"]
            ]
        }
        if mode == "json-schema":
            answer["operation_id"] = task["operation_id"]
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
