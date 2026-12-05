"""Native Ollama wire/local-model guards; synthetic data, no model/server installation."""

import json
from pathlib import Path
from urllib.error import HTTPError

import pytest

from ewp_transcripts.automated_translation import build_automated_translation_request
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionToken
from ewp_transcripts.domain.errors import PermanentCorrectionProviderError
from ewp_transcripts.ollama_adapter import (
    OllamaConfig,
    OllamaCorrectionProvider,
    OllamaTranslationProvider,
)
from ewp_transcripts.ollama_api import OllamaClient, OllamaError, normalized_endpoint
from ewp_transcripts.translation_review_service import prepare_translation_review

ROOT = Path(__file__).resolve().parents[2]
MODEL = "qwen3:8b"


def local_model(**updates):
    return {"name": MODEL, "model": MODEL, "digest": "a" * 64, "size": 500, **updates}


def server(*, models=None, show=None, content="{}", response=None):
    calls = []

    def transport(method, url, payload, timeout):
        calls.append((method, url, payload, timeout))
        if url.endswith("/api/tags"):
            return {"models": [local_model()] if models is None else models}
        if url.endswith("/api/show"):
            return {"capabilities": ["completion"]} if show is None else show
        assert url.endswith("/api/chat") and method == "POST"
        return response or {
            "model": MODEL,
            "done": True,
            "done_reason": "stop",
            "message": {"role": "assistant", "content": content},
            "prompt_eval_count": 11,
            "eval_count": 7,
        }

    return calls, transport


def correction_request():
    return CorrectionRequest(
        operation_id="synthetic-operation",
        prompt_id="faithful-correction-v11",
        prompt_sha256="0" * 64,
        language="pl",
        editable_tokens=(
            CorrectionToken(
                local_index=0, token_id="word_000001", text="Test.", speaker_id="speaker_001"
            ),
        ),
    )


@pytest.mark.parametrize(
    "endpoint", ["http://127.0.0.1:11434", "http://localhost:11434/", "http://[::1]:11434"]
)
def test_loopback_endpoint_and_no_constructor_network(endpoint):
    calls, transport = server()
    OllamaCorrectionProvider(OllamaConfig(model_id=MODEL, endpoint=endpoint), transport=transport)
    assert calls == []


@pytest.mark.parametrize(
    "endpoint",
    [
        "file:///tmp/test",
        "http://user:pass@localhost:11434",
        "http://localhost:11434?token=x",
        "http://localhost:11434#x",
        "http://other.invalid:11434",
        "http://localhost:bad",
    ],
)
def test_unsafe_endpoints_rejected(endpoint):
    with pytest.raises(ValueError):
        normalized_endpoint(endpoint)


def test_remote_endpoint_requires_opt_in_and_direct_ollama_cloud_is_rejected():
    assert (
        normalized_endpoint("https://lan.example/ollama", allow_remote=True)
        == "https://lan.example/ollama"
    )
    with pytest.raises(ValueError):
        normalized_endpoint("https://ollama.com", allow_remote=True)


def test_metadata_preflight_does_not_send_text_or_generate():
    calls, transport = server()
    provider = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL), transport=transport)
    provider.preflight()
    assert [c[1].rsplit("/", 1)[-1] for c in calls] == ["tags", "show"]
    assert calls[1][2] == {"model": MODEL}
    assert provider.provider_id == "ollama" and provider.endpoint_kind == "local"


@pytest.mark.parametrize(
    "record",
    [
        local_model(remote_host="https://ollama.com"),
        local_model(remote_model="model"),
        local_model(size=0),
        local_model(digest="unknown"),
    ],
)
def test_advertised_remote_or_invalid_model_stops_before_transcript(record):
    calls, transport = server(models=[record])
    provider = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL), transport=transport)
    with pytest.raises(PermanentCorrectionProviderError, match="OLLAMA_"):
        provider.correct(correction_request(), timeout_seconds=5)
    assert not any(c[1].endswith("/chat") for c in calls)


@pytest.mark.parametrize(
    "show",
    [
        {"remote_host": "https://ollama.com", "capabilities": ["completion"]},
        {"remote_model": "remote-alias", "capabilities": ["completion"]},
        {"capabilities": ["embedding"]},
        {},
    ],
)
def test_show_guard_blocks_remote_alias_and_non_text_model(show):
    calls, transport = server(show=show)
    provider = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL), transport=transport)
    with pytest.raises(PermanentCorrectionProviderError, match="OLLAMA_"):
        provider.correct(correction_request(), timeout_seconds=5)
    assert not any(c[1].endswith("/chat") for c in calls)


def test_missing_model_has_no_pull_or_generation():
    calls, transport = server(models=[])
    with pytest.raises(OllamaError, match="OLLAMA_MODEL_MISSING"):
        OllamaClient(transport=transport).inspect(MODEL)
    assert len(calls) == 1 and calls[0][0] == "GET"


def test_list_excludes_cloud_models_and_does_not_generate():
    calls, transport = server(
        models=[local_model(), local_model(name="remote:cloud", remote_host="https://ollama.com")]
    )
    models = OllamaClient(transport=transport).models()
    assert [item["id"] for item in models] == [MODEL]
    assert len(calls) == 1


def test_correction_uses_native_schema_faithful_prompt_usage_and_provenance():
    content = json.dumps(
        {
            "operation_id": "synthetic-operation",
            "speaker_blocks": [{"speaker_id": "speaker_001", "corrected_text": "Test."}],
        }
    )
    calls, transport = server(content=content)
    provider = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL), transport=transport)
    result = provider.correct(correction_request(), timeout_seconds=9)
    method, url, wire, timeout = calls[-1]
    assert method == "POST" and url == "http://127.0.0.1:11434/api/chat"
    assert timeout <= 9 and wire["stream"] is False and wire["think"] is False
    assert wire["options"]["temperature"] == 0
    assert wire["format"]["type"] == "object" and wire["tools"] == []
    assert "Never paraphrase, polish, translate or add facts." in wire["messages"][0]["content"]
    assert result.corrected_text == "Test." and result.usage.input_tokens == 11
    assert provider.provenance_parameters["api_contract"] == "ollama-native-chat-v1"
    assert len(provider.prompt_sha256("faithful-correction-v11")) == 64


def test_translation_reuses_owned_unit_contract_and_local_identity():
    project = prepare_translation_review(
        ROOT / "examples/results.example.json", target_language="pl"
    )
    calls, transport = server(content=json.dumps({"target_text": "Synthetic translation."}))
    provider = OllamaTranslationProvider(OllamaConfig(model_id=MODEL), transport=transport)
    provider.preflight()
    request = build_automated_translation_request(project, 0, provider=provider)
    result = provider.translate(request, timeout_seconds=5)
    assert result.target_text == "Synthetic translation."
    assert provider.provider_id == "ollama"
    assert "owned_unit" in calls[-1][2]["messages"][1]["content"]


@pytest.mark.parametrize(
    "change",
    [
        {"done": False},
        {"done_reason": "length"},
        {"remote_host": "https://ollama.com"},
        {"model": "different:latest"},
        {"message": {"content": "", "thinking": "must-not-be-published"}},
    ],
)
def test_incomplete_remote_or_wrong_model_response_is_not_a_candidate(change):
    response = {
        "model": MODEL,
        "done": True,
        "done_reason": "stop",
        "message": {"content": "{}"},
        **change,
    }
    calls, transport = server(response=response)
    with pytest.raises(OllamaError):
        OllamaClient(transport=transport).chat(
            MODEL, {"messages": [], "temperature": 0}, timeout_seconds=5
        )


def test_advertised_model_change_between_units_is_rejected():
    calls, transport = server()
    client = OllamaClient(transport=transport)
    client.inspect(MODEL)
    _, changed = server(models=[local_model(digest="b" * 64)])
    client.transport = changed
    with pytest.raises(OllamaError, match="OLLAMA_MODEL_CHANGED"):
        client.inspect(MODEL)


def test_model_digest_binds_prompt_and_resume_identity_across_restarts():
    _, first = server()
    _, changed = server(models=[local_model(digest="b" * 64)])
    old = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL), transport=first)
    new = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL), transport=changed)
    with pytest.raises(OllamaError, match="OLLAMA_PREFLIGHT_REQUIRED"):
        old.prompt_sha256("faithful-correction-v11")
    old.preflight()
    new.preflight()
    assert old.provenance_parameters["model_digest"] == "a" * 64
    assert new.provenance_parameters["model_digest"] == "b" * 64
    assert old.prompt_sha256("faithful-correction-v11") != new.prompt_sha256(
        "faithful-correction-v11"
    )


def test_http_errors_do_not_echo_server_response_or_secrets(monkeypatch):
    import ewp_transcripts.ollama_api as api

    def reject(*args, **kwargs):
        raise HTTPError("http://localhost:11434", 400, "private-transcript-secret", {}, None)

    monkeypatch.setattr(api, "open_provider", reject)
    with pytest.raises(OllamaError) as error:
        OllamaClient().models()
    assert "private-transcript-secret" not in str(error.value)
