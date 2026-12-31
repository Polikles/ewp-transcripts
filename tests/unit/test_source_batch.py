import json
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock

import pytest

from ewp_transcripts.application import apply_review_file, prepare_review_file
from ewp_transcripts.config import ApplicationConfig
from ewp_transcripts.domain.canonical import CanonicalResult
from ewp_transcripts.domain.enums import LanguageMode
from ewp_transcripts.external_review import compare_external_text
from ewp_transcripts.web_batch import (
    CorrectionBatchSettings,
    GuiCorrectionBatch,
    export_selected_results,
    selected_results,
)
from ewp_transcripts.web_jobs import GuiTranscriptionJob
from ewp_transcripts.web_workflows import GuiWorkflowController

EXAMPLE = Path(__file__).resolve().parents[2] / "examples/results.example.json"


def _recording(tmp_path, identifier):
    result = tmp_path / f"{identifier}_results.json"
    base = CanonicalResult.model_validate_json(EXAMPLE.read_bytes())
    result.write_text(base.model_copy(update={"job_id": identifier}).model_dump_json())
    return GuiTranscriptionJob(
        job_id=identifier,
        planned_job_id=identifier,
        result_path=str(result),
        planned_result_path=str(result),
        input_path=str(result),
        output_directory=str(tmp_path),
        status="completed",
        language=LanguageMode.POLISH,
        speaker_count="auto",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


@pytest.mark.parametrize("project", [True, False])
def test_batch_export_selection_raw_corrected_and_missing_candidate(tmp_path, monkeypatch, project):
    from ewp_transcripts.project_paths import intermediate

    monkeypatch.setenv("EWP_GUI_STATE_DIR", str(tmp_path / "state"))
    first, second = (_recording(tmp_path, name) for name in ("S01E01", "S01E02"))
    root = tmp_path
    if project:
        first = first.model_copy(update={"project_audio": False})
        root = intermediate(tmp_path, Path(first.result_path))
    review = prepare_review_file(Path(first.result_path), output_directory=root / "reviews")
    candidate = apply_review_file(
        review.path,
        results_directory=tmp_path,
        output_directory=root / "correction-candidates",
        config=ApplicationConfig(),
    )
    manual_bytes = candidate.revision_path.read_bytes()
    proposal = json.loads(manual_bytes)
    proposal["provenance"].update(
        method="llm",
        llm=dict(provider="test", model="test", endpoint_kind="mock", prompt_sha256="a" * 64),
    )
    candidate.revision_path.write_text(json.dumps(proposal))
    opts = dict(
        formats=["txt", "srt"],
        confirmed=True,
        subtitles=ApplicationConfig().subtitles,
        resolve_path=GuiWorkflowController().resolve_allowed_path,
    )
    selected = selected_results([first.job_id], (first, second))
    with pytest.raises(ValueError, match="distinct"):
        selected_results([first.job_id, first.job_id], (first, second))
    raw = export_selected_results(selected, source="asr", **opts)
    assert len(raw["items"]) == 1
    raw_folder = tmp_path / ("exports/asr" if project else "batch-asr-exports")
    assert all(Path(f["written"][0]).parent == raw_folder for f in raw["items"][0]["formats"])
    repeated = export_selected_results(selected, source="asr", **opts)
    assert all(f["skipped"] and not f["written"] for f in repeated["items"][0]["formats"])
    corrected = export_selected_results((first, second), source="llm", **opts)
    folder = tmp_path / ("exports/unverified" if project else "batch-llm-unreviewed-exports")
    assert all(Path(f["written"][0]).parent == folder for f in corrected["items"][0]["formats"])
    assert corrected["items"][1]["error"] == "GUI_BATCH_CANDIDATE_MISSING"

    verified_path = root / "revisions" / candidate.revision_path.name
    verified_path.parent.mkdir()
    verified_path.write_bytes(manual_bytes)
    # An audit file must not displace a saved revision, even with a later name.
    (verified_path.parent / "S01E01_revision_001_audit.json").write_text("{}")
    manual = export_selected_results((first, second), source="manual", **opts)
    assert manual["items"][1]["error"] == "GUI_BATCH_REVIEW_MISSING"
    assert not manual["items"][1]["formats"]
    for entry in manual["items"][0]["formats"]:
        assert Path(entry["written"][0]).parent == tmp_path / "exports"
    mixed = export_selected_results((first, second), source="unreviewed", **opts)
    assert [item["source"] for item in mixed["items"]] == ["llm", "asr"]
    assert all(f["skipped"] for f in mixed["items"][0]["formats"])
    assert all(f["written"] for f in mixed["items"][1]["formats"])

    # Moving a proposal to the verified folder must not publish it as a manual review.
    verified_path.write_bytes(candidate.revision_path.read_bytes())
    wrong = export_selected_results(selected, source="manual", **opts)
    assert all("error" in f for f in wrong["items"][0]["formats"])
    candidate.revision_path.write_bytes(manual_bytes)
    wrong = export_selected_results(selected, source="unreviewed", **opts)
    assert all("error" in f for f in wrong["items"][0]["formats"])


def test_correction_batch_pauses_then_resumes_after_controller_restart(tmp_path):
    jobs = tuple(_recording(tmp_path, f"S01E{i:02}") for i in range(3))
    entered, finish = threading.Event(), threading.Event()
    calls = []

    def generate(**options):
        calls.append(options["result"])
        if len(calls) == 1:
            entered.set()
            assert finish.wait(3)
        return {"candidate_path": str(tmp_path / "synthetic-revision.json")}

    opts = dict(
        path=tmp_path / "batch.json",
        resolve_path=GuiWorkflowController().resolve_allowed_path,
        corrections=Mock(generate=generate),
        asr_busy=lambda: False,
    )
    batch = GuiCorrectionBatch(**opts)
    try:
        batch.start(
            jobs,
            CorrectionBatchSettings(provider="openrouter", model="test/model"),
            confirmed=True,
            allow_remote_endpoint=False,
            api_key="fixture-only-key",
        )
        assert entered.wait(3)
        batch.pause()
        assert batch.status()["status"] == "pausing"
    finally:
        finish.set()
        batch.close()
    assert calls == [jobs[0].result_path]
    assert "fixture-only-key" not in opts["path"].read_text()
    reloaded = GuiCorrectionBatch(**opts)
    assert reloaded.status()["status"] == "paused"
    with pytest.raises(ValueError, match="Confirm"):
        reloaded.resume(confirmed=False, allow_remote_endpoint=False, api_key="")
    reloaded.resume(confirmed=True, allow_remote_endpoint=False, api_key="new-fixture-key")
    deadline = time.monotonic() + 3
    while reloaded.active() and time.monotonic() < deadline:
        time.sleep(0.005)
    reloaded.close()
    assert calls == [job.result_path for job in jobs]
    assert [item["status"] for item in reloaded.status()["items"]] == ["completed"] * 3

    # A process can disappear after a provider call has started but before its outcome is saved.
    state = json.loads(opts["path"].read_text())
    state["items"][0]["status"] = "running"
    state["items"][1]["status"] = "pending"
    opts["path"].write_text(json.dumps(state))
    recovery = GuiCorrectionBatch(**opts)
    assert [item["status"] for item in recovery.status()["items"]] == [
        "interrupted",
        "pending",
        "completed",
    ]


def test_external_preview_suggests_only_edits_with_a_known_block():
    document = {
        "speaker_labels": {"speaker_001": "Jan", "speaker_002": "Anna"},
        "anchors": [
            {
                "blocks": [
                    {
                        "speaker_id": "speaker_001",
                        "text": "Ten bardzo ważny temad zaczyna naszą prezentację",
                    },
                    {
                        "speaker_id": "speaker_002",
                        "text": "Za chwilę pokażę wyniki z tego ćwiczenia",
                    },
                ]
            }
        ],
    }
    own = (
        "Jan:\nTen bardzo ważny temat zaczyna naszą prezentację\n"
        "Anna:\nZa chwilę pokażę wyniki z tego ćwiczenia"
    )
    preview = compare_external_text(document, own)
    assert preview["conflicts"] == []
    assert [
        (change["anchor"], change["block"], change["after"]) for change in preview["changes"]
    ] == [(0, 0, "Ten bardzo ważny temat zaczyna naszą prezentację")]
    crossed = own.replace("naszą prezentację\nAnna:\nZa chwilę", "nową część\nAnna:\nJuż niedługo")
    preview = compare_external_text(document, crossed)
    assert preview["conflicts"] and all(change["anchor"] == 0 for change in preview["changes"])
