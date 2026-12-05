"""Real loopback HTTP and application/CLI consent tests; synthetic model responses only."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from typer.testing import CliRunner

from ewp_transcripts.application import preview_correction
from ewp_transcripts.cli import app
from ewp_transcripts.config import ApplicationConfig, CorrectionConfig
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionToken
from ewp_transcripts.domain.errors import CorrectionConsentError
from ewp_transcripts.ollama_adapter import OllamaConfig, OllamaCorrectionProvider
from ewp_transcripts.ollama_api import OllamaClient, OllamaError


def test_native_http_context_rejection_splits_without_losing_source(local_server):
    endpoint, calls, settings = local_server
    settings.update(context_word_limit=100, source_word="Welcom", replace_welcome="Welcome")
    request = CorrectionRequest(
        operation_id="synthetic-long",
        prompt_id="faithful",
        prompt_sha256="0" * 64,
        language="en",
        editable_tokens=tuple(
            CorrectionToken(
                local_index=i,
                token_id=f"word_{i:06d}",
                text="Welcom" if i % 199 == 0 else "tekst",
                speaker_id=f"speaker_{i // 12 % 2:03d}",
            )
            for i in range(600)
        ),
    )
    provider = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL, endpoint=endpoint))
    result = provider.correct(request, timeout_seconds=30)
    assert len(result.corrected_text.split()) == 600
    assert [c.start_index for c in result.proposed_changes] == [0, 199, 398, 597]
    assert provider.completed_responses == 6
    assert sum(path == "/api/chat" for _, path, _, _ in calls) == 9


ROOT = Path(__file__).resolve().parents[2]
MODEL = "synthetic:local"


@pytest.fixture
def local_server():
    calls = []
    settings = {"digest": "a" * 64, "redirect_chat": False}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, document, status=200):
            raw = json.dumps(document).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            calls.append(("GET", self.path, None, dict(self.headers)))
            assert self.path == "/api/tags"
            self.respond({"models": [{"name": MODEL, "digest": settings["digest"], "size": 500}]})

        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append(("POST", self.path, data, dict(self.headers)))
            if self.path == "/api/show":
                assert data == {"model": MODEL}
                self.respond({"capabilities": ["completion"]})
                return
            assert self.path == "/api/chat"
            if settings["redirect_chat"] or settings.get("redirect_chat_at") == sum(
                path == "/api/chat" for _, path, _, _ in calls
            ):
                self.send_response(307)
                self.send_header("Location", "/must-not-receive-text")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            task = json.loads(data["messages"][1]["content"])
            if "editable_speaker_blocks" in task:
                if sum(
                    len(b["text"].split()) for b in task["editable_speaker_blocks"]
                ) > settings.get("context_word_limit", 10000):
                    self.respond(
                        {"error": "input length exceeds context window SYNTHETIC_PRIVATE"}, 400
                    )
                    return
                content = {
                    "operation_id": task["operation_id"],
                    "speaker_blocks": [
                        {
                            "speaker_id": b["speaker_id"],
                            "corrected_text": b["text"].replace(
                                settings.get("source_word", "Welcome"),
                                settings.get("replace_welcome", "Welcome"),
                            ),
                        }
                        for b in task["editable_speaker_blocks"]
                    ],
                }
            else:
                assert "owned_unit" in task
                content = {"target_text": "Syntetyczne tłumaczenie."}
            self.respond(
                {
                    "model": MODEL,
                    "done": True,
                    "done_reason": "stop",
                    "message": {"role": "assistant", "content": json.dumps(content)},
                    "prompt_eval_count": 11,
                    "eval_count": 7,
                }
            )

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", calls, settings
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_application_rejects_before_even_metadata_or_resume_state(tmp_path, local_server):
    endpoint, calls, _ = local_server
    provider = OllamaCorrectionProvider(OllamaConfig(model_id=MODEL, endpoint=endpoint))
    config = ApplicationConfig(correction=CorrectionConfig(consent_store=tmp_path / "consent.json"))
    with pytest.raises(CorrectionConsentError):
        preview_correction(
            ROOT / "examples/results.example.json",
            config=config,
            provider=provider,
            consent_choice="reject",
            resume_directory=tmp_path / "state",
        )
    assert calls == [] and not (tmp_path / "state").exists()


@pytest.mark.parametrize("operation", ["correction", "translation"])
def test_cli_native_http_produces_non_final_candidate_with_digest(
    tmp_path, local_server, operation, monkeypatch
):
    endpoint, calls, _ = local_server
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
    config = tmp_path / "test.toml"
    config.write_text(
        "[general]\ninteractive = false\n[correction]\nconsent_store = "
        + json.dumps(str(tmp_path / "consent.json"))
        + "\n"
    )
    commands = ["revise", "correct"] if operation == "correction" else ["translate", "automate"]
    arguments = [
        *commands,
        str(ROOT / "examples/results.example.json"),
        "--provider",
        "ollama",
        "--model",
        MODEL,
        "--endpoint",
        endpoint,
        "--consent",
        "once",
        "--config",
        str(config),
        "--output-dir",
        str(tmp_path / "out"),
        "--resume-dir",
        str(tmp_path / "state"),
    ]
    if operation == "translation":
        arguments += ["--target-language", "pl"]
    result = CliRunner().invoke(app, arguments)
    assert result.exit_code == 0, result.output
    files = list((tmp_path / "out").glob("*.json"))
    assert len(files) == 1
    doc = json.loads(files[0].read_text())
    assert doc["provenance"]["llm"]["provider"] == "ollama"
    assert doc["provenance"]["llm"]["parameters"]["model_digest"] == "a" * 64
    assert calls[0][1] == "/api/tags" and calls[1][1] == "/api/show"
    chats = [body for _, path, body, _ in calls if path == "/api/chat"]
    assert chats and all(
        c["stream"] is False and c["think"] is False and c["truncate"] is False for c in chats
    )
    assert all("Authorization" not in headers for _, _, _, headers in calls)
    assert all(path in {"/api/tags", "/api/show", "/api/chat"} for _, path, _, _ in calls)
    assert not (tmp_path / "consent.json").exists()


def test_generation_redirect_is_rejected_without_second_text_transfer(local_server):
    endpoint, calls, settings = local_server
    settings["redirect_chat"] = True
    client = OllamaClient(endpoint)
    with pytest.raises(OllamaError, match="HTTP 307"):
        client.chat(
            MODEL, {"messages": [{"role": "user", "content": "SYNTHETIC-TEXT"}]}, timeout_seconds=5
        )
    assert [path for _, path, _, _ in calls] == ["/api/tags", "/api/show", "/api/chat"]


def test_generated_lexical_change_reaches_revision_and_source_stays_immutable(
    tmp_path, local_server
):
    endpoint, calls, settings = local_server
    settings["source_word"] = "Welcom"
    source = tmp_path / "synthetic_results.json"
    source.write_text(
        (ROOT / "examples/results.example.json").read_text().replace("Welcome", "Welcom")
    )
    original = source.read_bytes()
    outcome = preview_correction(
        source,
        config=ApplicationConfig(correction=CorrectionConfig(consent_store=tmp_path / "consent")),
        provider=OllamaCorrectionProvider(OllamaConfig(model_id=MODEL, endpoint=endpoint)),
        consent_choice="accept_once",
        resume_directory=tmp_path / "state",
    )
    assert outcome.revision.statistics.substitutions == 1
    assert any(t.text == "Welcome" for t in outcome.revision.transcript.tokens)
    assert source.read_bytes() == original
    assert any(path == "/api/chat" for _, path, _, _ in calls)


def test_resume_reuses_only_the_same_advertised_model_digest(tmp_path, local_server):
    endpoint, calls, settings = local_server
    config = ApplicationConfig(correction=CorrectionConfig(consent_store=tmp_path / "consent.json"))

    def preview():
        return preview_correction(
            ROOT / "examples/results.example.json",
            config=config,
            provider=OllamaCorrectionProvider(OllamaConfig(model_id=MODEL, endpoint=endpoint)),
            consent_choice="accept_once",
            resume_directory=tmp_path / "resume",
        )

    first = preview()
    count = sum(path == "/api/chat" for _, path, _, _ in calls)
    assert count > 0
    preview()
    assert sum(path == "/api/chat" for _, path, _, _ in calls) == count
    settings["digest"] = "b" * 64
    changed = preview()
    assert sum(path == "/api/chat" for _, path, _, _ in calls) == 2 * count
    old_llm, new_llm = first.revision.provenance.llm, changed.revision.provenance.llm
    assert old_llm.parameters["model_digest"] == "a" * 64
    assert new_llm.parameters["model_digest"] == "b" * 64
    assert old_llm.prompt_sha256 != new_llm.prompt_sha256


def test_gui_saved_zero_result_then_explicit_fresh_and_restart(tmp_path, local_server):
    from ewp_transcripts.web_corrections import GuiCorrectionController

    endpoint, calls, settings = local_server
    source = tmp_path / "episode_results.json"
    source.write_text(
        (ROOT / "examples/results.example.json").read_text().replace("Welcome", "Welcom")
    )
    settings.update(source_word="Welcom", replace_welcome="Welcom")
    config = ApplicationConfig(correction=CorrectionConfig(consent_store=tmp_path / "consent"))

    def service():
        return GuiCorrectionController(config=config, resolve_path=lambda raw, **_: Path(raw))

    request = dict(
        result=str(source),
        output_directory=str(tmp_path / "candidates"),
        resume_directory=str(tmp_path / "state"),
        provider_name="ollama",
        model=MODEL,
        endpoint=endpoint,
        allow_remote_endpoint=False,
        allow_cloud=False,
        reasoning_max_tokens=None,
        dictionary_path="",
        project_id="",
        confirmed=True,
    )
    first = service().generate(**request)
    second = service().generate(**request)
    assert first["execution"]["new_api_responses"] > 0
    assert second["execution"]["saved_responses_only"] is True
    assert second["execution"]["new_api_responses"] == 0
    assert second["statistics"]["substitutions"] == 0
    old = {p.name: p.read_bytes() for p in (tmp_path / "state").glob("*.json")}
    settings["replace_welcome"] = "Welcome"
    fresh = service().generate(**request, fresh_generation=True)
    assert fresh["execution"]["new_api_responses"] > 0
    assert fresh["statistics"]["substitutions"] == 1
    restarted = service().generate(**request)
    assert restarted["execution"]["new_api_responses"] == 0
    assert restarted["statistics"]["substitutions"] == 1
    assert old == {p.name: p.read_bytes() for p in (tmp_path / "state").glob("*.json")}
    assert (
        len(
            {
                first["candidate_path"],
                second["candidate_path"],
                fresh["candidate_path"],
                restarted["candidate_path"],
            }
        )
        == 4
    )
    assert source.read_text().count("Welcom") == 2


def test_failed_fresh_attempt_reuses_its_partial_chunks_on_retry(tmp_path, local_server):
    from ewp_transcripts.web_corrections import GuiCorrectionController

    endpoint, calls, settings = local_server
    source = tmp_path / "episode_results.json"
    source.write_text(
        (ROOT / "examples/results.example.json").read_text().replace("Welcome", "Welcom")
    )
    settings.update(source_word="Welcom", replace_welcome="Welcom")
    config = ApplicationConfig(
        correction=CorrectionConfig(
            consent_store=tmp_path / "consent", target_tokens=4, max_tokens=4, context_tokens=0
        )
    )
    controller = GuiCorrectionController(config=config, resolve_path=lambda raw, **_: Path(raw))
    request = dict(
        result=str(source),
        output_directory=str(tmp_path / "out"),
        resume_directory=str(tmp_path / "state"),
        provider_name="ollama",
        model=MODEL,
        endpoint=endpoint,
        allow_remote_endpoint=False,
        allow_cloud=False,
        reasoning_max_tokens=None,
        dictionary_path="",
        project_id="",
        confirmed=True,
    )
    controller.generate(**request)
    previous_calls = sum(path == "/api/chat" for _, path, _, _ in calls)
    settings.update(replace_welcome="Welcome", redirect_chat_at=previous_calls + 2)
    from ewp_transcripts.domain.errors import ApplicationError

    with pytest.raises(ApplicationError):
        controller.generate(**request, fresh_generation=True)
    del settings["redirect_chat_at"]
    before = sum(path == "/api/chat" for _, path, _, _ in calls)
    retried = controller.generate(**request)
    assert retried["statistics"]["substitutions"] == 1
    assert sum(path == "/api/chat" for _, path, _, _ in calls) - before == 1
    assert retried["execution"]["new_api_responses"] == 1
