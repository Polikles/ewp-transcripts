import sys
import threading
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from ewp_transcripts.config import ApplicationConfig
from ewp_transcripts.domain.enums import LanguageMode
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.media_lock import protect_recording
from ewp_transcripts.web_jobs import GuiTranscriptionJob, GuiTranscriptionQueue, workflow_progress


def wait_for_terminal(queue: GuiTranscriptionQueue, timeout: float = 1.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        job = queue.jobs()[0]
        if job.status in {"completed", "failed"}:
            return job
        time.sleep(0.005)
    raise AssertionError("job did not finish")


def test_pause_finishes_one_of_77_and_requires_explicit_resume(tmp_path: Path) -> None:
    entered, finish = threading.Event(), threading.Event()
    seen = []

    def run(path, **_):
        seen.append(path.stem)
        if len(seen) == 1:
            entered.set()
            assert finish.wait(3)
        return SimpleNamespace(result_path=path.with_suffix(".json"))

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=run)
    identifiers = [f"training-{i:02}" for i in range(77)]
    try:
        for identifier in identifiers:
            source = tmp_path / (identifier + ".wav")
            queue.stage(
                source, tmp_path, planned_job_id=identifier, planned_result_path=str(source)
            )
        assert len(queue.jobs()) == queue.start() == 77
        assert entered.wait(3)
        queue.pause()
        assert queue.pause_state() == "pausing"
        assert sum(job.status == "staged" for job in queue.jobs()) == 76
        with pytest.raises(ValueError, match="resume explicitly"):
            queue.start(resume=True)
        finish.set()
        deadline = time.monotonic() + 3
        while queue.pause_state() == "pausing" and time.monotonic() < deadline:
            time.sleep(0.005)
        assert queue.pause_state() == "paused"
        assert seen == identifiers[:1]
        with pytest.raises(ValueError, match="resume explicitly"):
            queue.start()
        assert queue.start(resume=True) == 76
    finally:
        finish.set()
        queue.close()
    assert seen == identifiers


def test_switch_project_rolls_back_partial_restore_and_keeps_pause(tmp_path: Path) -> None:
    queue = GuiTranscriptionQueue(config=ApplicationConfig())
    try:
        original = queue.stage(
            tmp_path / "a.wav", tmp_path, planned_job_id="A", planned_result_path="a.json"
        )
        queue.restore_pause(True)
        with pytest.raises(ValueError, match="missing track"), queue.replace_inactive_project():
            assert queue.jobs() == ()
            queue.stage(
                tmp_path / "b.wav", tmp_path, planned_job_id="B", planned_result_path="b.json"
            )
            raise ValueError("missing track")
        assert queue.jobs() == (original,)
        assert queue.pause_state() == "paused"
        with queue.replace_inactive_project():
            assert not queue.jobs()
            assert queue.pause_state() == "ready"
        assert not queue.jobs()
    finally:
        queue.close()


def test_cancel_edit_retry_cloud_still_needs_explicit_consent_during_local_run(tmp_path: Path):
    from ewp_transcripts.config import SpeechConfig

    started, release = threading.Event(), threading.Event()
    calls = []

    def transcribe(path, **kwargs):
        calls.append(path.stem)
        started.set()
        assert release.wait(5)
        return SimpleNamespace(result_path=tmp_path / "local_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        queue.stage(
            tmp_path / "local.wav",
            tmp_path,
            planned_job_id="local",
            planned_result_path=str(tmp_path / "local_results.json"),
        )
        queue.start()
        assert started.wait(1)
        cloud = queue.stage(
            tmp_path / "cloud.wav",
            tmp_path,
            planned_job_id="cloud",
            planned_result_path=str(tmp_path / "cloud_results.json"),
            speech=SpeechConfig(provider="openrouter"),
        )
        token = queue.authorize_cloud_start((cloud.job_id,))
        queue.update_options(cloud, language=LanguageMode.POLISH, speaker_count=1)
        with pytest.raises(ValueError):
            queue.start(allow_cloud=True, cloud_consent_token=token)
        queue.cancel(cloud.job_id)
        retry = queue.retry(cloud.job_id, resume_local=True)
        assert retry.status == "staged" and retry.speaker_count == 1
        with pytest.raises(ValueError, match="Confirm"):
            queue.start()
        assert calls == ["local"]
    finally:
        release.set()
        queue.close()


def test_queue_stages_then_runs_application_service_and_records_result(tmp_path: Path) -> None:
    source = tmp_path / "episode.wav"
    output = tmp_path / "output"
    calls = []

    def transcribe(path, **kwargs):
        calls.append((path, kwargs))
        return SimpleNamespace(result_path=output / "episode_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        submitted = queue.stage(
            source,
            output,
            planned_job_id="episode",
            planned_result_path=str(output / "episode_results.json"),
        )
        assert calls == []
        assert queue.start() == 1
        completed = wait_for_terminal(queue)
    finally:
        queue.close()

    assert submitted.status == "staged"
    assert completed.status == "completed"
    assert completed.result_path == str(output / "episode_results.json")
    assert calls[0][0] == source
    assert calls[0][1]["output_directory"] == output


def test_queue_applies_staged_language_and_speaker_count(tmp_path: Path) -> None:
    source = tmp_path / "episode.wav"
    output = tmp_path / "output"
    seen = []

    def transcribe(path, **kwargs):
        seen.append(kwargs["config"])
        return SimpleNamespace(result_path=output / "episode_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        staged = queue.stage(
            source,
            output,
            planned_job_id="episode",
            planned_result_path=str(output / "episode_results.json"),
            language=LanguageMode.ENGLISH,
            speaker_count=4,
        )
        queue.start()
        wait_for_terminal(queue)
    finally:
        queue.close()

    assert staged.language == LanguageMode.ENGLISH
    assert staged.speaker_count == 4
    assert seen[0].general.language == LanguageMode.ENGLISH
    assert seen[0].diarization.speaker_count == 4


def test_queue_sanitizes_unexpected_failure(tmp_path: Path, caplog) -> None:
    def fail(*args, **kwargs):
        raise PermissionError(13, "secret backend detail")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=fail)
    try:
        queue.stage(
            tmp_path / "episode.wav",
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output/episode_results.json"),
        )
        queue.start()
        failed = wait_for_terminal(queue)
    finally:
        queue.close()

    assert failed.status == "failed"
    assert failed.error is not None
    assert failed.error["code"] == "GUI_TRANSCRIPTION_FAILED"
    assert "secret" not in str(failed.error) + caplog.text
    assert failed.error["exception_type"] == "PermissionError"
    assert failed.error["errno"] == "13"
    assert "test_web_jobs.py:" in failed.error["traceback"]
    assert "in fail" in caplog.text and "PermissionError" in caplog.text
    assert str(tmp_path) not in failed.error["traceback"]


def test_staged_job_can_be_removed_before_start(tmp_path: Path) -> None:
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        job = queue.stage(
            tmp_path / "episode.wav",
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output/episode_results.json"),
        )
        assert queue.remove(job.job_id)
        assert queue.jobs() == ()
        assert queue.start() == 0
    finally:
        queue.close()


def test_selected_inactive_jobs_can_be_forgotten_without_touching_files(tmp_path: Path) -> None:
    source = tmp_path / "episode_results.json"
    source.write_text("durable", encoding="utf-8")
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        completed, _ = queue.register_completed_result(
            source,
            output_directory=tmp_path,
            planned_job_id="episode",
            language=LanguageMode.POLISH,
        )
        staged = queue.stage(
            tmp_path / "other.wav",
            tmp_path,
            planned_job_id="other",
            planned_result_path=str(tmp_path / "other_results.json"),
        )

        removed, missing = queue.remove_inactive((completed.job_id, staged.job_id, "missing-job"))

        assert removed == (completed.job_id, staged.job_id)
        assert missing == ("missing-job",)
        assert queue.jobs() == ()
        assert source.read_text(encoding="utf-8") == "durable"
    finally:
        queue.close()


def test_selected_active_job_cannot_be_removed(tmp_path: Path) -> None:
    started = threading.Event()
    release = threading.Event()

    def service(*args: object, **kwargs: object) -> object:
        started.set()
        release.wait(timeout=2)
        return SimpleNamespace(result_path=tmp_path / "output" / "episode_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=service)
    try:
        job = queue.stage(
            tmp_path / "episode.wav",
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output" / "episode_results.json"),
        )
        queue.start()
        assert started.wait(timeout=2)

        with pytest.raises(ValueError, match="Queued or running"):
            queue.remove_inactive((job.job_id,))
    finally:
        release.set()
        queue.close()


def test_queue_registers_existing_completed_result_once(tmp_path: Path) -> None:
    result = tmp_path / "episode_results.json"
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        first, imported = queue.register_completed_result(
            result,
            output_directory=tmp_path / "published",
            planned_job_id="episode",
            language=LanguageMode.POLISH,
        )
        second, repeated = queue.register_completed_result(
            result,
            output_directory=tmp_path / "published",
            planned_job_id="episode",
            language=LanguageMode.POLISH,
        )
    finally:
        queue.close()

    assert imported is True
    assert repeated is False
    assert first == second
    assert first.status == "completed"
    assert first.result_path == str(result)
    assert first.output_directory == str(tmp_path / "published")


def test_reopen_skipped_correction_restores_actionable_pending_state(tmp_path: Path) -> None:
    result = tmp_path / "episode_results.json"
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        job, _ = queue.register_completed_result(
            result,
            output_directory=tmp_path / "published",
            planned_job_id="episode",
            language=LanguageMode.POLISH,
        )
        assert queue.skip_workflow_stage(str(result), "correction")
        assert queue.jobs()[0].workflow_skips == {"correction"}
        assert queue.reopen_workflow_stage(str(result), "correction")
        reopened = queue.jobs()[0]
    finally:
        queue.close()
    assert reopened.job_id == job.job_id
    assert reopened.workflow_skips == set()
    assert workflow_progress(reopened).correction.state == "pending"


def test_batch_skip_changes_every_selected_job_before_refresh(tmp_path: Path) -> None:
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        paths = (tmp_path / "a_results.json", tmp_path / "b_results.json")
        for path in paths:
            queue.register_completed_result(
                path,
                output_directory=tmp_path,
                planned_job_id=path.stem.removesuffix("_results"),
                language=LanguageMode.POLISH,
            )
        skipped = queue.skip_workflow_stages(tuple(map(str, paths)), "correction")
        states = [workflow_progress(job).correction.state for job in queue.jobs()]
    finally:
        queue.close()
    assert skipped == tuple(map(str, paths))
    assert states == ["skipped", "skipped"]


def test_translation_candidate_progress_exposes_exact_review_parent(tmp_path: Path) -> None:
    result = tmp_path / "episode_results.json"
    output = tmp_path / "published"
    candidate = output / "translation-candidates" / "episode_pl-en_translation_001.json"
    candidate.parent.mkdir(parents=True)
    candidate.write_text("{}")
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        job, _ = queue.register_completed_result(
            result, output_directory=output, planned_job_id="episode", language=LanguageMode.POLISH
        )
    finally:
        queue.close()
    progress = workflow_progress(job)
    assert progress.assisted_translation.state == "complete"
    assert progress.assisted_translation.candidate_path == str(candidate)


def test_clear_current_state_forgets_inactive_queue_without_deleting_files(tmp_path: Path) -> None:
    result = tmp_path / "episode_results.json"
    result.write_text("saved artifact")
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        queue.register_completed_result(
            result,
            output_directory=tmp_path,
            planned_job_id="episode",
            language=LanguageMode.POLISH,
        )
        assert queue.clear_current_state() == 1
        assert queue.jobs() == ()
    finally:
        queue.close()
    assert result.read_text() == "saved artifact"


def test_clear_current_state_refuses_active_transcription(tmp_path: Path) -> None:
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        job = queue.stage(
            tmp_path / "episode.wav",
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output" / "episode_results.json"),
        )
        queue._replace(job.job_id, status="running")  # noqa: SLF001 - simulate active worker
        with pytest.raises(ValueError, match="active transcription"):
            queue.clear_current_state()
        assert queue.jobs()[0].job_id == job.job_id
    finally:
        queue.close()


def test_queue_rejects_source_changed_after_dry_run_before_transcription(tmp_path: Path) -> None:
    source = tmp_path / "episode.wav"
    source.write_bytes(b"dry-run bytes")
    calls = []
    queue = GuiTranscriptionQueue(
        config=ApplicationConfig(),
        service=lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    try:
        queue.stage(
            source,
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output/episode_results.json"),
            source_sha256=sha256_file(source),
        )
        source.write_bytes(b"changed after dry-run")
        queue.start()
        failed = wait_for_terminal(queue)
    finally:
        queue.close()

    assert failed.status == "failed"
    assert failed.error == {
        "code": "GUI_SOURCE_FINGERPRINT_MISMATCH",
        "message": (
            "The staged source changed after dry-run. Inspect and stage the current file again."
        ),
    }
    assert calls == []


@pytest.mark.parametrize(
    ("status", "active"),
    [
        ("staged", True),
        ("queued", True),
        ("running", True),
        ("cancel_requested", True),
        ("completed", False),
        ("failed", False),
        ("cancelled", False),
    ],
)
def test_active_queue_exposes_shared_output_and_rejectable_job_identity(
    tmp_path: Path, status: str, active: bool
) -> None:
    output = tmp_path / "output"
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        job = queue.stage(
            tmp_path / "episode.wav",
            output,
            planned_job_id="episode",
            planned_result_path=str(output / "episode_results.json"),
        )
        queue._replace(job.job_id, status=status)
        assert queue.active_output_directory() == (str(output) if active else None)
        assert queue.contains_active_planned_job("episode") is active
        assert not queue.contains_active_planned_job("different")
    finally:
        queue.close()


def test_workflow_progress_is_derived_from_immutable_output_artifacts(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        staged = queue.stage(
            tmp_path / "episode.wav",
            output,
            planned_job_id="episode",
            planned_result_path=str(output / "episode_results.json"),
        )
        completed = staged.model_copy(
            update={"status": "completed", "result_path": str(output / "episode_results.json")}
        )
        assert workflow_progress(completed).model_dump() == {
            "transcription": {
                "state": "complete",
                "path": str(output / "episode_results.json"),
                "candidate_path": None,
            },
            "correction": {"state": "pending", "path": None, "candidate_path": None},
            "review": {"state": "pending", "path": None, "candidate_path": None},
            "original_export": {"state": "pending", "path": None, "candidate_path": None},
            "assisted_translation": {"state": "pending", "path": None, "candidate_path": None},
            "translation": {"state": "pending", "path": None, "candidate_path": None},
            "translated_export": {
                "state": "pending",
                "path": None,
                "candidate_path": None,
            },
        }
        for directory, filename in [
            ("correction-candidates", "episode_revision_001.json"),
            ("revisions", "episode_revision_001.json"),
            ("exports", "episode_transcript_revision_001.txt"),
            ("accepted-translations", "episode_en_translation_001.json"),
            ("translation-exports", "episode_en_translation_001.provenance.json"),
        ]:
            destination = output / directory
            destination.mkdir()
            (destination / filename).write_text("{}", encoding="utf-8")
        progress = workflow_progress(completed)
    finally:
        queue.close()

    assert progress.transcription.state == "complete"
    assert progress.correction.state == "complete"
    assert progress.review.state == "complete"
    assert progress.original_export.state == "complete"
    assert progress.translation.state == "complete"
    assert progress.translated_export.state == "complete"


def test_workflow_progress_tracks_versioned_result_revision_artifacts(tmp_path: Path) -> None:
    output = tmp_path / "output"
    completed = GuiTranscriptionJob(
        job_id="queue-job",
        status="completed",
        input_path=str(tmp_path / "episode.wav"),
        output_directory=str(output),
        planned_job_id="episode",
        planned_result_path=str(output / "episode_results_v003.json"),
        result_path=str(output / "episode_results_v003.json"),
        language=LanguageMode.POLISH,
        speaker_count="auto",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    for directory, filename in [
        ("correction-candidates", "episode_v003_revision_001.json"),
        ("revisions", "episode_v003_revision_001.json"),
        ("exports", "episode_v003_transcript_revision_001.txt"),
        ("translation-candidates", "episode_en_translation_001.json"),
        ("accepted-translations", "episode_en_translation_002.json"),
        ("translation-exports", "episode_en_translation_002.provenance.json"),
    ]:
        destination = output / directory
        destination.mkdir(parents=True)
        (destination / filename).write_text("{}", encoding="utf-8")

    progress = workflow_progress(completed)

    assert progress.correction.state == "complete"
    assert progress.review.state == "complete"
    assert progress.original_export.state == "complete"
    assert progress.assisted_translation.state == "complete"
    assert progress.translation.state == "complete"
    assert progress.translated_export.state == "complete"


def test_workflow_progress_marks_failed_transcription_red(tmp_path: Path) -> None:
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        job = queue.stage(
            tmp_path / "episode.wav",
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output/episode_results.json"),
        ).model_copy(update={"status": "failed"})
        assert workflow_progress(job).transcription.state == "failed"
    finally:
        queue.close()


def test_queue_records_later_workflow_error_for_its_matching_result(tmp_path: Path) -> None:
    output = tmp_path / "output"
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        staged = queue.stage(
            tmp_path / "episode.wav",
            output,
            planned_job_id="episode",
            planned_result_path=str(output / "episode_results.json"),
        )
        queue._replace(  # noqa: SLF001 - assert the queue's immutable public job view
            staged.job_id,
            status="completed",
            result_path=str(output / "episode_results.json"),
        )
        assert queue.record_workflow_error(
            str(output / "episode_results.json"), "translation", "INVALID_TRANSLATION_RESPONSE"
        )
        assert workflow_progress(queue.jobs()[0]).translation.state == "failed"
        assert not queue.record_workflow_error(
            str(output / "other_results.json"), "translation", "INVALID_TRANSLATION_RESPONSE"
        )
    finally:
        queue.close()


def test_queue_clears_resolved_workflow_error_for_its_matching_result(tmp_path: Path) -> None:
    output = tmp_path / "output"
    result = str(output / "episode_results.json")
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        staged = queue.stage(
            tmp_path / "episode.wav",
            output,
            planned_job_id="episode",
            planned_result_path=result,
        )
        queue._replace(staged.job_id, status="completed", result_path=result)  # noqa: SLF001
        assert queue.record_workflow_error(
            result, "assisted_translation", "GUI_TRANSLATION_CONFIRMATION_REQUIRED"
        )

        assert queue.clear_workflow_error(result, "assisted_translation")
        assert queue.jobs()[0].workflow_errors == {}
        assert not queue.clear_workflow_error(str(output / "other_results.json"), "translation")
    finally:
        queue.close()


def test_queue_marks_optional_stages_skipped_for_its_matching_result(tmp_path: Path) -> None:
    output = tmp_path / "output"
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        staged = queue.stage(
            tmp_path / "episode.wav",
            output,
            planned_job_id="episode",
            planned_result_path=str(output / "episode_results.json"),
        )
        queue._replace(  # noqa: SLF001 - assert the queue's immutable public job view
            staged.job_id,
            status="completed",
            result_path=str(output / "episode_results.json"),
        )
        assert queue.skip_workflow_stage(str(output / "episode_results.json"), "correction")
        assert queue.skip_workflow_stage(
            str(output / "episode_results.json"), "assisted_translation"
        )
        progress = workflow_progress(queue.jobs()[0])
    finally:
        queue.close()

    assert progress.correction.state == "skipped"
    assert progress.assisted_translation.state == "skipped"
    assert progress.translation.state == "pending"
    assert progress.translated_export.state == "pending"


def test_queue_restores_only_terminal_history_from_saved_workspace(tmp_path: Path) -> None:
    output = tmp_path / "output"
    result = output / "episode_results.json"
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    restored_queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        staged = queue.stage(
            tmp_path / "episode.wav",
            output,
            planned_job_id="episode",
            planned_result_path=str(result),
            source_sha256="a" * 64,
        )
        terminal = staged.model_copy(
            update={
                "status": "completed",
                "result_path": str(result),
                "workflow_skips": {"correction"},
                "workflow_errors": {"translation": "INVALID_TRANSLATION_RESPONSE"},
            }
        )
        assert restored_queue.replace_terminal_jobs((terminal,)) == 1
        restored = restored_queue.jobs()
    finally:
        queue.close()
        restored_queue.close()

    assert restored == (terminal,)
    progress = workflow_progress(restored[0])
    assert progress.correction.state == "skipped"
    assert progress.translation.state == "failed"


def test_restoring_terminal_history_preserves_active_staged_jobs(tmp_path: Path) -> None:
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    try:
        active = queue.stage(
            tmp_path / "active.wav",
            tmp_path / "output",
            planned_job_id="active",
            planned_result_path=str(tmp_path / "output/active_results.json"),
            source_sha256="a" * 64,
        )
        terminal = active.model_copy(
            update={
                "job_id": "7d927d4e-96e0-439e-a3d7-1626d1ee89cc",
                "status": "completed",
                "planned_job_id": "finished",
                "planned_result_path": str(tmp_path / "output/finished_results.json"),
                "result_path": str(tmp_path / "output/finished_results.json"),
            }
        )
        queue.replace_terminal_jobs((terminal,))
        restored = queue.jobs()
    finally:
        queue.close()

    assert [job.job_id for job in restored] == [active.job_id, terminal.job_id]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows share modes")
def test_recording_allows_readers_and_blocks_writers_until_release(tmp_path: Path) -> None:
    source = tmp_path / "nagranie.wav"
    source.write_bytes(b"audio")
    with pytest.raises(RuntimeError, match="cancel"), protect_recording(source):
        assert source.read_bytes() == b"audio"
        with pytest.raises(PermissionError):
            source.write_bytes(b"overwrite")
        with pytest.raises(PermissionError):
            source.rename(tmp_path / "renamed.wav")
        with pytest.raises(PermissionError):
            source.unlink()
        raise RuntimeError("cancel")
    source.write_bytes(b"released")
    assert source.read_bytes() == b"released"


@pytest.mark.parametrize("changed", [False, True, "locked"])
def test_group_queue_verifies_every_source_and_passes_explicit_group(
    tmp_path: Path, changed, monkeypatch
) -> None:
    sources = [tmp_path / f"s0e00-{name}.wav" for name in ("Szymon", "Damian")]
    for source in sources:
        source.write_bytes(source.name.encode())
    fingerprints = {str(source): sha256_file(source) for source in sources}
    output = tmp_path / "output"
    seen = []
    locked = []

    @contextmanager
    def lock(source):
        if changed == "locked" and source == sources[1]:
            raise PermissionError
        locked.append(source)
        try:
            yield
        finally:
            assert locked.pop() == source

    monkeypatch.setattr("ewp_transcripts.web_jobs.protect_recording", lock)

    def transcribe(path, **kwargs):
        assert locked == sources
        seen.append(kwargs)
        return SimpleNamespace(result_path=output / "s0e00_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        queue.stage(
            sources[0],
            output,
            planned_job_id="s0e00",
            planned_result_path=str(output / "s0e00_results.json"),
            source_sha256=fingerprints[str(sources[0])],
            group_sources=fingerprints,
        )
        assert queue.contains_active_input(sources[1])
        if changed is True:
            sources[1].write_bytes(b"changed second source")
        queue.start()
        outcome = wait_for_terminal(queue)
    finally:
        queue.close()
    assert not locked
    if changed == "locked":
        assert outcome.status == "failed"
        assert outcome.error["code"] == "GUI_SOURCE_UNAVAILABLE"
        assert seen == []
    elif changed:
        assert outcome.status == "failed"
        assert outcome.error["code"] == "GUI_SOURCE_FINGERPRINT_MISMATCH"
        assert seen == []
    else:
        assert outcome.status == "completed"
        assert seen[0]["explicit_group_paths"] == tuple(sources)
        assert seen[0]["explicit_group_id"] == "s0e00"


@pytest.mark.parametrize("cause", ["native library unavailable", "torchcodec is not available"])
def test_controlled_engine_failure_keeps_code_and_action(tmp_path: Path, cause: str) -> None:
    from ewp_transcripts.domain.errors import SpeechEngineError

    def fail(*args, **kwargs):
        try:
            raise ImportError(cause)
        except ImportError as error:
            raise SpeechEngineError("WhisperX ASR execution failed") from error

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=fail)
    try:
        queue.stage(
            tmp_path / "episode.wav",
            tmp_path / "output",
            planned_job_id="episode",
            planned_result_path=str(tmp_path / "output/episode_results.json"),
        )
        queue.start()
        failed = wait_for_terminal(queue)
    finally:
        queue.close()
    assert failed.error["code"] == "SPEECH_ENGINE_ERROR"
    assert failed.error["cause_type"] == "ImportError"
    assert "Test local dependencies" in failed.error["action"]
    if "torchcodec" in cause:
        assert failed.error["help_url"] == "/help/ubuntu-upgrade"
        assert "after upgrading Ubuntu 24.04 to Ubuntu 26.04" in failed.error["upgrade_guidance"]
    else:
        assert "help_url" not in failed.error


def test_backend_failure_details_redact_credentials(monkeypatch) -> None:
    from ewp_transcripts.domain.errors import SpeechEngineError
    from ewp_transcripts.web_jobs import _backend_failure_detail

    secret = "private-runtime-token"
    monkeypatch.setenv("HF_TOKEN", secret)
    try:
        raise RuntimeError(f"missing native library {secret}")
    except RuntimeError as cause:
        error = SpeechEngineError("WhisperX ASR execution failed")
        error.__cause__ = cause
    detail = _backend_failure_detail(error)["backend_detail"]
    assert "missing native library" in detail
    assert secret not in detail
    assert "[redacted]" in detail


def test_remove_completed_preserves_unfinished_failed_and_staged_workflows(tmp_path: Path) -> None:
    """A completed ASR job is retained until its downstream workflow is finished."""
    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=lambda *a, **k: None)
    now = datetime.now(UTC)
    root = tmp_path / "outputs"
    for folder, name in [
        ("revisions", "done_revision_001.json"),
        ("exports", "done_transcript_revision_001.txt"),
    ]:
        path = root / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("synthetic artifact", encoding="utf-8")
    try:
        jobs = []
        for identifier, status in [
            ("done", "completed"),
            ("unfinished", "completed"),
            ("failed", "failed"),
        ]:
            jobs.append(
                GuiTranscriptionJob(
                    job_id=identifier,
                    planned_job_id=identifier,
                    input_path=str(tmp_path / f"{identifier}.wav"),
                    output_directory=str(root),
                    language="pl",
                    speaker_count=2,
                    status=status,
                    planned_result_path=str(root / f"{identifier}_results.json"),
                    result_path=str(root / f"{identifier}_results.json")
                    if status == "completed"
                    else None,
                    source_sha256="0" * 64,
                    created_at=now,
                    updated_at=now,
                    workflow_skips=(
                        "correction",
                        "assisted_translation",
                        "translation",
                        "translated_export",
                    )
                    if identifier == "done"
                    else (),
                )
            )
        queue.replace_terminal_jobs(tuple(jobs))
        staged = queue.stage(
            tmp_path / "staged.wav",
            root,
            planned_job_id="staged",
            planned_result_path=str(root / "staged_results.json"),
        )
        assert queue.remove_completed() == ("done",)
        assert {job.job_id for job in queue.jobs()} == {"unfinished", "failed", staged.job_id}
        assert (root / "revisions/done_revision_001.json").exists()
        assert queue.remove_completed() == ()
    finally:
        queue.close()


def test_start_later_staged_work_preserves_completed_and_failed_history(tmp_path: Path) -> None:
    calls = []

    def transcribe(path, **kwargs):
        calls.append(path.name)
        if path.name == "bad.wav":
            raise RuntimeError("synthetic worker failure")
        return SimpleNamespace(result_path=tmp_path / f"{path.stem}_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        for name in ("first", "bad", "later"):
            staged = queue.stage(
                tmp_path / f"{name}.wav",
                tmp_path,
                planned_job_id=name,
                planned_result_path=str(tmp_path / f"{name}_results.json"),
            )
            assert queue.start() == 1
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                current = next(job for job in queue.jobs() if job.job_id == staged.job_id)
                if current.status in {"completed", "failed"}:
                    break
                time.sleep(0.005)
            assert current.status == ("failed" if name == "bad" else "completed")
        assert calls == ["first.wav", "bad.wav", "later.wav"]
        assert queue.start() == 0
        assert len(queue.jobs()) == 3
    finally:
        queue.close()


@pytest.mark.parametrize("fails", [False, True])
def test_queue_reports_live_phase_and_finishes_only_after_service_returns(
    tmp_path: Path, fails
) -> None:
    from ewp_transcripts.progress import ProgressEvent

    entered, release = threading.Event(), threading.Event()

    def service(path, **kwargs):
        observer = kwargs["progress"]
        observer(ProgressEvent("plan", "planned", phases=("transcribe:1",), media_duration_ms=1000))
        observer(ProgressEvent("transcribe", "started"))
        entered.set()
        release.wait(2)
        if fails:
            raise RuntimeError("synthetic failure")
        observer(ProgressEvent("transcribe", "completed", duration_ms=1000))
        return SimpleNamespace(result_path=tmp_path / "result.json")

    queue = GuiTranscriptionQueue(
        config=ApplicationConfig(), service=service, history_path=tmp_path / "timings.json"
    )
    try:
        queue.stage(
            tmp_path / "source.wav",
            tmp_path,
            planned_job_id="job",
            planned_result_path=str(tmp_path / "result.json"),
        )
        queue.start()
        assert entered.wait(1)
        active = queue.jobs()[0]
        assert active.status == "running" and active.runtime_progress.phase == "transcribe"
        assert active.runtime_progress.percent < 100
        release.set()
        terminal = wait_for_terminal(queue)
        assert (
            terminal.runtime_progress.percent < 100
            if fails
            else terminal.runtime_progress.percent == 100
        )
        assert (tmp_path / "timings.json").exists() is not fails
    finally:
        release.set()
        queue.close()


def test_cancel_waiting_running_and_retry_uses_new_attempt(tmp_path: Path) -> None:

    entered, release = threading.Event(), threading.Event()
    calls = []

    def transcribe(path, **kwargs):
        calls.append(path)
        entered.set()
        assert release.wait(2)
        kwargs["cancellation"].check()
        return SimpleNamespace(result_path=tmp_path / "episode_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        first = queue.stage(
            tmp_path / "first.wav",
            tmp_path,
            planned_job_id="first",
            planned_result_path=str(tmp_path / "first_results.json"),
        )
        second = queue.stage(
            tmp_path / "second.wav",
            tmp_path,
            planned_job_id="second",
            planned_result_path=str(tmp_path / "second_results.json"),
        )
        queue.start()
        assert entered.wait(1)
        assert queue.cancel(second.job_id).status == "cancelled"
        assert queue.cancel(first.job_id).status == "cancel_requested"
        assert (
            next(job for job in queue.jobs() if job.job_id == first.job_id).status
            == "cancel_requested"
        )
        release.set()
        deadline = time.monotonic() + 2
        while next(job for job in queue.jobs() if job.job_id == first.job_id).status != "cancelled":
            assert time.monotonic() < deadline
            time.sleep(0.005)
        assert calls == [tmp_path / "first.wav"]
        retry = queue.retry(first.job_id)
        assert retry.job_id != first.job_id and retry.status == "staged"
        assert first.job_id not in {job.job_id for job in queue.jobs()}
        assert len(queue.jobs()) == 2
        queue.start()
        assert wait_for_terminal(queue).status == "completed"
        assert calls == [tmp_path / "first.wav"] * 2
    finally:
        release.set()
        queue.close()


def test_cancel_rejected_after_publication_boundary(tmp_path: Path) -> None:
    entered, release = threading.Event(), threading.Event()

    def transcribe(path, **kwargs):
        kwargs["cancellation"].begin_publication()
        entered.set()
        assert release.wait(2)
        return SimpleNamespace(result_path=tmp_path / "episode_results.json")

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        job = queue.stage(
            tmp_path / "first.wav",
            tmp_path,
            planned_job_id="first",
            planned_result_path=str(tmp_path / "first_results.json"),
        )
        queue.start()
        assert entered.wait(1)
        with pytest.raises(ValueError, match="publication"):
            queue.cancel(job.job_id)
        assert queue.jobs()[0].status == "running"
    finally:
        release.set()
        queue.close()


def test_manual_review_downstream_artifacts_imply_skipped_optional_correction(
    tmp_path: Path,
) -> None:
    now = datetime.now(UTC)
    job = GuiTranscriptionJob(
        job_id="completed",
        status="completed",
        input_path=str(tmp_path / "episode.wav"),
        output_directory=str(tmp_path),
        planned_job_id="episode",
        planned_result_path=str(tmp_path / "episode_results.json"),
        result_path=str(tmp_path / "episode_results.json"),
        language="pl",
        speaker_count=2,
        created_at=now,
        updated_at=now,
    )
    assert workflow_progress(job).correction.state == "pending"
    (tmp_path / "revisions").mkdir()
    (tmp_path / "revisions/episode_revision_001.json").write_text("{}")
    assert workflow_progress(job).correction.state == "skipped"
    (tmp_path / "correction-candidates").mkdir()
    (tmp_path / "correction-candidates/episode_revision_001.json").write_text("{}")
    assert workflow_progress(job).correction.state == "complete"


def test_retry_of_cancelled_waiting_entry_does_not_run_the_stale_pending_item(tmp_path: Path):
    entered, release = threading.Event(), threading.Event()
    calls = []

    def transcribe(path, **kwargs):
        calls.append(path.name)
        entered.set()
        assert release.wait(2)
        return SimpleNamespace(result_path=tmp_path / (path.stem + "_results.json"))

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        queue.stage(
            tmp_path / "first.wav",
            tmp_path,
            planned_job_id="first",
            planned_result_path=str(tmp_path / "first_results.json"),
        )
        waiting = queue.stage(
            tmp_path / "second.wav",
            tmp_path,
            planned_job_id="second",
            planned_result_path=str(tmp_path / "second_results.json"),
        )
        queue.start()
        assert entered.wait(1)
        queue.cancel(waiting.job_id)
        retry = queue.retry(waiting.job_id)
        assert waiting.job_id not in {job.job_id for job in queue.jobs()}
        queue.start()
        release.set()
        assert wait_for_terminal(queue).job_id == retry.job_id
        assert calls == ["first.wav", "second.wav"]
    finally:
        release.set()
        queue.close()


@pytest.mark.parametrize(
    "extension,role",
    [("srt", "subtitles"), ("vtt", "subtitles"), ("ytt", "subtitles_srv3"), ("html", "transcript")],
)
@pytest.mark.parametrize("version", [1, 3])
def test_source_export_progress_does_not_require_txt_and_uses_exporter_version_order(
    tmp_path, extension, role, version
):
    suffix = "" if version == 1 else f"_v{version:03d}"
    now = datetime.now(UTC)
    job = GuiTranscriptionJob(
        job_id="queue",
        status="completed",
        input_path=str(tmp_path / "episode.mp4"),
        output_directory=str(tmp_path),
        planned_job_id="episode",
        planned_result_path=str(tmp_path / f"episode_results{suffix}.json"),
        result_path=str(tmp_path / f"episode_results{suffix}.json"),
        language="pl",
        speaker_count=2,
        created_at=now,
        updated_at=now,
    )
    exports = tmp_path / "exports"
    exports.mkdir()
    # A different canonical version, unrelated names or directory entries are not completion.
    (exports / "other_subtitles_revision_001.srt").write_text("other")
    (exports / f"episode_{role}{suffix}_revision_001.{extension}").mkdir()
    assert workflow_progress(job).original_export.state == "pending"
    artifact = exports / f"episode_{role}{suffix}_revision_002_v002.{extension}"
    artifact.write_text("published")
    progress = workflow_progress(job)
    assert progress.original_export.state == "complete"
    assert progress.original_export.path == str(artifact)


def test_waiting_options_and_cancel_edit_retry_preserve_active_local_order(tmp_path: Path):
    started, release = threading.Event(), threading.Event()
    calls = []

    def transcribe(path, **kwargs):
        config = kwargs["config"]
        calls.append((path.stem, config.general.language.value, config.diarization.speaker_count))
        started.set()
        assert release.wait(5)
        return SimpleNamespace(result_path=tmp_path / (path.stem + "_results.json"))

    queue = GuiTranscriptionQueue(config=ApplicationConfig(), service=transcribe)
    try:
        first, second, third = [
            queue.stage(
                tmp_path / (name + ".wav"),
                tmp_path,
                planned_job_id=name,
                planned_result_path=str(tmp_path / (name + "_results.json")),
            )
            for name in ("first", "second", "third")
        ]
        queue.start()
        assert started.wait(1)
        with pytest.raises(ValueError, match="already started"):
            queue.update_options(first, language=LanguageMode.ENGLISH, speaker_count=1)
        waiting = queue.jobs()[0]
        assert waiting.job_id == third.job_id and waiting.status == "queued"
        changed = queue.update_options(waiting, language=LanguageMode.ENGLISH, speaker_count=2)
        assert changed.status == "queued"
        with pytest.raises(ValueError, match="changed"):
            queue.update_options(waiting, language=LanguageMode.AUTO, speaker_count="auto")
        with pytest.raises(ValueError, match="already started"):
            queue.cancel(first.job_id, waiting_only=True)
        cancelled = queue.cancel(second.job_id, waiting_only=True)
        assert cancelled.on_hold
        edited = queue.update_options(cancelled, language=LanguageMode.POLISH, speaker_count=1)
        assert edited.status == "cancelled"
        retry = queue.retry(second.job_id, resume_local=True)
        assert retry.status == "queued" and retry.job_id != second.job_id and not retry.on_hold
        assert [j.job_id for j in queue.jobs()] == [third.job_id, retry.job_id, first.job_id]
        release.set()
        assert wait_for_terminal(queue).status == "completed"
        assert calls == [("first", "pl", "auto"), ("second", "pl", 1), ("third", "en", 2)]
    finally:
        release.set()
        queue.close()


def test_option_changes_do_not_bypass_pause_or_change_track_identity(tmp_path: Path):
    queue = GuiTranscriptionQueue(config=ApplicationConfig())
    try:
        item = queue.stage(
            tmp_path / "a.wav",
            tmp_path,
            planned_job_id="group",
            planned_result_path=str(tmp_path / "group_results.json"),
            group_sources={"a": "1", "b": "2"},
        )
        with pytest.raises(ValueError, match="one speaker"):
            queue.update_options(item, language=LanguageMode.ENGLISH, speaker_count=1)
        changed = queue.update_options(item, language=LanguageMode.ENGLISH, speaker_count="auto")
        assert changed.group_sources == item.group_sources
        queue.pause()
        queue.cancel(item.job_id)
        assert queue.retry(item.job_id, resume_local=True).status == "staged"
        assert queue.pause_state() == "paused"
    finally:
        queue.close()
