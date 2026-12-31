"""Single-worker transcription queue for the local browser GUI."""

from __future__ import annotations

import json
import logging
import os
import re
import secrets
import threading
import traceback
from collections import deque
from collections.abc import Callable, Iterator
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ewp_transcripts.application import transcribe_one
from ewp_transcripts.cancellation import CancellationToken, TranscriptionCancelled
from ewp_transcripts.config import ApplicationConfig, SpeechConfig
from ewp_transcripts.domain.canonical import CanonicalResult
from ewp_transcripts.domain.enums import LanguageMode
from ewp_transcripts.domain.errors import ApplicationError, UnsafeOutputNameError
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.input_options import stream_choices
from ewp_transcripts.media_lock import protect_recording
from ewp_transcripts.output_names import fit_stem
from ewp_transcripts.progress import ProgressHistory, RuntimeProgress, runtime_profile
from ewp_transcripts.project_paths import asr_directory, intermediate
from ewp_transcripts.telemetry import enforce_telemetry_policy

WorkflowStageName = Literal[
    "correction",
    "review",
    "original_export",
    "assisted_translation",
    "translation",
    "translated_export",
]
MAX_GUI_QUEUE_JOBS = 300


class GuiRuntimeProgress(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    phase: str
    percent: int = Field(ge=0, le=100)
    estimated: bool
    elapsed_seconds: int = Field(ge=0)
    phase_elapsed_seconds: int = Field(ge=0)
    eta_seconds: int | None = None
    eta_min_seconds: int | None = None
    eta_max_seconds: int | None = None
    calibrated: bool
    calibration_runs: int = Field(default=0, ge=0)
    calibration_required: int = Field(default=3, ge=1)
    overdue: bool
    stream_index: int = Field(ge=1)
    stream_count: int = Field(ge=1)


class GuiCloudKeyRequired(ValueError):
    code = "GUI_OPENROUTER_KEY_REQUIRED"


class GuiCloudPreflightFailed(ValueError):
    code = "GUI_OPENROUTER_PREFLIGHT_FAILED"


class GuiTranscriptionJob(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    job_id: str
    status: Literal[
        "staged", "queued", "running", "cancel_requested", "cancelled", "completed", "failed"
    ]
    input_path: str
    output_directory: str
    planned_job_id: str
    planned_result_path: str
    # None denotes an earlier flat-output job. Both boolean values use project folders.
    project_audio: bool | None = Field(default=None, strict=True, exclude_if=lambda v: v is None)
    audio_retention_failed: bool = Field(default=False, exclude_if=lambda v: not v)
    on_hold: bool = Field(default=False, exclude_if=lambda v: not v)
    stereo_auto: bool = Field(default=False, exclude_if=lambda v: not v)
    omitted_caption_ms: int | None = Field(default=None, ge=0, exclude_if=lambda v: v is None)
    unassigned_words: int = Field(default=0, ge=0, exclude_if=lambda v: not v)
    source_sha256: str = ""
    group_sources: dict[str, str] = Field(default_factory=dict)
    selected_streams: dict[str, int] = Field(default_factory=dict)
    recording_id: str | None = None
    speech: SpeechConfig = SpeechConfig()
    asr_model_name: str = ""
    language: LanguageMode
    speaker_count: Literal["auto"] | int
    created_at: datetime
    updated_at: datetime
    result_path: str | None = None
    error: dict[str, str] | None = None
    workflow_errors: dict[WorkflowStageName, str] = Field(default_factory=dict)
    workflow_skips: set[WorkflowStageName] = Field(default_factory=set)
    runtime_progress: GuiRuntimeProgress | None = None

    @field_validator("selected_streams", mode="before")
    @classmethod
    def valid_stream_choices(cls, value: object) -> dict[str, int]:
        return stream_choices(value)


class GuiWorkflowStage(BaseModel):
    """One artifact-derived stage in the GUI's per-job workflow tracker."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    state: Literal["pending", "complete", "failed", "skipped"]
    path: str | None = None
    candidate_path: str | None = None


class GuiWorkflowProgress(BaseModel):
    """Compact, durable workflow progress inferred from published artifacts."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    transcription: GuiWorkflowStage
    correction: GuiWorkflowStage
    review: GuiWorkflowStage
    original_export: GuiWorkflowStage
    assisted_translation: GuiWorkflowStage
    translation: GuiWorkflowStage
    translated_export: GuiWorkflowStage


TranscriptionService = Callable[..., Any]


class GuiTranscriptionQueue:
    """Run at most one GPU-intensive transcription at a time."""

    def __init__(
        self,
        *,
        config: ApplicationConfig,
        service: TranscriptionService = transcribe_one,
        history_path: Path | None = None,
        api_key_provider: Callable[[], str] = lambda: "",
        model_validator: Callable[[ApplicationConfig], None] | None = None,
    ) -> None:
        self._api_key_provider = api_key_provider
        self._model_validator = model_validator
        self._config = config
        self._service = service
        self._history = ProgressHistory(history_path)
        self._cancellations: dict[str, CancellationToken] = {}
        self._live_progress: dict[str, RuntimeProgress] = {}
        self._pending: deque[str] = deque()
        self._jobs: dict[str, GuiTranscriptionJob] = {}
        self._order: deque[str] = deque()
        self._lock = threading.RLock()
        self._ready = threading.Condition(self._lock)
        self._paused = False
        self._closing = False
        self._cloud_consent_grant: tuple[str, tuple[str, ...]] | None = None
        self._worker = threading.Thread(
            target=self._run,
            name="ewp-gui-transcription",
            daemon=False,
        )
        self._worker.start()

    def stage(
        self,
        input_path: Path,
        output_directory: Path,
        *,
        planned_job_id: str,
        planned_result_path: str,
        project_audio: bool | None = None,
        source_sha256: str = "",
        group_sources: dict[str, str] | None = None,
        selected_streams: dict[str, int] | None = None,
        recording_id: str | None = None,
        speech: SpeechConfig | None = None,
        language: LanguageMode = LanguageMode.POLISH,
        speaker_count: Literal["auto"] | int = "auto",
    ) -> GuiTranscriptionJob:
        now = datetime.now(UTC)
        job = GuiTranscriptionJob(
            job_id=str(uuid4()),
            status="staged",
            input_path=str(input_path),
            output_directory=str(output_directory),
            planned_job_id=planned_job_id,
            planned_result_path=planned_result_path,
            project_audio=project_audio,
            source_sha256=source_sha256,
            group_sources=group_sources or {},
            selected_streams=selected_streams or {},
            recording_id=recording_id,
            speech=speech or SpeechConfig(),
            asr_model_name=(
                speech.model
                if speech and speech.provider == "openrouter"
                else speech.local_model
                if speech and speech.local_model != "configured"
                else self._config.models.asr_model
            ),
            language=language,
            speaker_count=speaker_count,
            created_at=now,
            updated_at=now,
        )
        with self._lock:
            self._check_capacity()
            self._jobs[job.job_id] = job
            self._order.appendleft(job.job_id)
        return job

    def register_completed_result(
        self,
        result_path: Path,
        *,
        output_directory: Path,
        planned_job_id: str,
        language: LanguageMode,
        project_audio: bool | None = None,
        source_sha256: str = "",
        asr_model_name: str = "",
    ) -> tuple[GuiTranscriptionJob, bool]:
        """Expose an existing canonical result to the local GUI workflow queues.

        The caller has already validated the immutable result through the GUI path-safety policy.
        This is terminal queue history, never a request to rerun ASR.
        """

        normalized = str(result_path)
        with self._lock:
            for job in self._jobs.values():
                if job.result_path == normalized:
                    return job, False
            self._check_capacity()
            now = datetime.now(UTC)
            job = GuiTranscriptionJob(
                job_id=str(uuid4()),
                status="completed",
                input_path=normalized,
                output_directory=str(output_directory),
                planned_job_id=planned_job_id,
                planned_result_path=normalized,
                project_audio=project_audio,
                language=language,
                speaker_count="auto",
                created_at=now,
                updated_at=now,
                result_path=normalized,
                source_sha256=source_sha256,
                asr_model_name=asr_model_name,
            )
            self._jobs[job.job_id] = job
            self._order.appendleft(job.job_id)
            return job, True

    def _check_capacity(self) -> None:
        if len(self._jobs) >= MAX_GUI_QUEUE_JOBS:
            raise ValueError(
                f"Queue has {MAX_GUI_QUEUE_JOBS} recordings. Remove inactive entries first."
            )

    def _has_active_recording(self) -> bool:
        return any(job.status in {"running", "cancel_requested"} for job in self._jobs.values())

    def pause(self) -> None:
        """Stop dispatch atomically with the worker's transition to running."""
        with self._lock:
            self._paused = True
            self._cloud_consent_grant = None
            now = datetime.now(UTC)
            for job_id in self._pending:
                job = self._jobs.get(job_id)
                if job is not None and job.status == "queued":
                    self._jobs[job_id] = job.model_copy(
                        update={"status": "staged", "updated_at": now}
                    )
            self._pending.clear()

    def pause_state(self) -> Literal["pausing", "paused", "ready"]:
        with self._lock:
            if not self._paused:
                return "ready"
            return "pausing" if self._has_active_recording() else "paused"

    def restore_pause(self, paused: bool) -> None:
        with self._lock:
            if not self._pending and not self._has_active_recording():
                self._paused = paused

    def revoke_cloud_consent(self) -> None:
        """Discard process-only authorization when restoring work or withdrawing consent."""
        with self._lock:
            self._cloud_consent_grant = None

    def authorize_cloud_start(self, cloud_job_ids: tuple[str, ...]) -> str:
        """Issue one grant for the exact currently staged queue after explicit disclosure."""
        with self._lock:
            self._cloud_consent_grant = None
            expected = tuple(
                sorted(
                    job.job_id
                    for job in self._jobs.values()
                    if job.status == "staged" and job.speech.provider == "openrouter"
                )
            )
            if not expected or tuple(sorted(cloud_job_ids)) != expected:
                raise ValueError("Cloud queue changed; review it and select upload consent again")
            token = secrets.token_urlsafe(32)
            staged = tuple(
                sorted(job.job_id for job in self._jobs.values() if job.status == "staged")
            )
            self._cloud_consent_grant = token, staged
            return token

    def _validate_cloud_grant(self, allow_cloud: bool, token: str) -> None:
        """Check under the queue lock without consuming before read-only authentication."""
        grant = self._cloud_consent_grant
        staged = tuple(sorted(job.job_id for job in self._jobs.values() if job.status == "staged"))
        if (
            not allow_cloud
            or not grant
            or grant[1] != staged
            or not secrets.compare_digest(grant[0].encode(), token.encode())
        ):
            raise ValueError(
                "Select fresh cloud audio upload and paid-usage consent before starting"
            )

    def cloud_start_key(self, *, allow_cloud: bool, token: str) -> str | None:
        """Return the active shared key for preflight, without queuing or preparing media."""
        with self._lock:
            if not any(
                job.status == "staged" and job.speech.provider == "openrouter"
                for job in self._jobs.values()
            ):
                return None
            self._validate_cloud_grant(allow_cloud, token)
            key = self._api_key_provider()
            if not key:
                raise GuiCloudKeyRequired(
                    "OpenRouter API key is missing; enter it or load a previously saved key"
                )
            return key

    def preflight_models(self) -> None:
        with self._lock:
            self._preflight_models()

    def _preflight_models(self) -> None:
        if self._model_validator is not None:
            for job in self._jobs.values():
                if job.status == "staged":
                    self._model_validator(self._config.model_copy(update={"speech": job.speech}))

    def start(
        self,
        *,
        allow_cloud: bool = False,
        cloud_consent_token: str | None = None,
        validated_api_key: str | None = None,
        resume: bool = False,
    ) -> int:
        """Queue every staged job in stable insertion order."""

        enforce_telemetry_policy()
        count = 0
        with self._ready:
            if self._closing or (self._paused and (not resume or self._has_active_recording())):
                raise ValueError(
                    "Wait for the current recording to finish, then resume explicitly."
                )
            self._preflight_models()
            cloud_pending = any(
                job.status == "staged" and job.speech.provider == "openrouter"
                for job in self._jobs.values()
            )
            # Trusted Python callers may explicitly authorize with allow_cloud=True.
            # The HTTP adapter always supplies a string, requiring a one-use queue grant.
            if cloud_pending and cloud_consent_token is not None:
                try:
                    self._validate_cloud_grant(allow_cloud, cloud_consent_token)
                finally:
                    self._cloud_consent_grant = None
                if validated_api_key is not None and self._api_key_provider() != validated_api_key:
                    raise GuiCloudKeyRequired(
                        "OpenRouter key changed during the start check; "
                        "check it again before starting"
                    )
            else:
                self._cloud_consent_grant = None
            if not allow_cloud and cloud_pending:
                raise ValueError(
                    "Confirm sending staged cloud audio to OpenRouter and its model "
                    "provider, with paid API usage"
                )
            for job_id in reversed(self._order):
                job = self._jobs[job_id]
                if job.status != "staged":
                    continue
                self._jobs[job_id] = job.model_copy(
                    update={"status": "queued", "updated_at": datetime.now(UTC)}
                )
                self._pending.append(job_id)
                count += 1
            self._paused = False
            self._ready.notify()
        return count

    def cancel(self, job_id: str, *, waiting_only: bool = False) -> GuiTranscriptionJob:
        """Cancel waiting work immediately or request a safe checkpoint from its worker."""
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise ValueError("Queue job does not exist")
            if waiting_only and job.status not in {"staged", "queued"}:
                raise ValueError("This job has changed or already started. Refresh the queue.")
            if job.status in {"staged", "queued"}:
                status = "cancelled"
            elif job.status in {"running", "cancel_requested"}:
                if not self._cancellations[job_id].request():
                    raise ValueError(
                        "Final publication has started; this job can no longer be cancelled"
                    )
                status = "cancel_requested"
            else:
                raise ValueError("Only waiting or running jobs can be cancelled")
            job = job.model_copy(
                update={"status": status, "on_hold": waiting_only, "updated_at": datetime.now(UTC)}
            )
            self._jobs[job_id] = job
            return job

    def update_options(
        self,
        expected: GuiTranscriptionJob,
        *,
        language: LanguageMode,
        speaker_count: Literal["auto"] | int,
    ) -> GuiTranscriptionJob:
        """Apply a revalidated plan only if dispatch or another edit has not overtaken it."""
        with self._lock:
            job = self._jobs.get(expected.job_id)
            if (
                self._closing
                or job is None
                or job.updated_at != expected.updated_at
                or job.status != expected.status
                or job.status not in {"staged", "queued", "cancelled", "failed"}
            ):
                raise ValueError("This job has changed or already started. Refresh the queue.")
            if job.status == "queued" and job.speech.provider == "openrouter":
                raise ValueError("Pause this cloud job before changing its settings.")
            if job.group_sources and speaker_count != job.speaker_count:
                raise ValueError("Grouped tracks use one speaker per file.")
            if not isinstance(language, LanguageMode) or (
                speaker_count != "auto"
                and (type(speaker_count) is not int or not 1 <= speaker_count <= 6)
            ):
                raise ValueError("Invalid language or speaker count.")
            self._cloud_consent_grant = None
            self._replace(job.job_id, language=language, speaker_count=speaker_count)
            return self._jobs[job.job_id]

    def retry(self, job_id: str, *, resume_local: bool = False) -> GuiTranscriptionJob:
        """Replace one attempt. Rejoin a running local queue only on explicit request."""
        with self._lock:
            previous = self._jobs.get(job_id)
            if previous is None or previous.status not in {"failed", "cancelled"}:
                raise ValueError("Only failed or cancelled jobs can be retried")
            previous_sources = {previous.input_path, *previous.group_sources}
            if any(
                (
                    job.planned_job_id == previous.planned_job_id
                    or previous_sources.intersection({job.input_path, *job.group_sources})
                )
                and job.status in {"staged", "queued", "running", "cancel_requested"}
                for job in self._jobs.values()
            ):
                raise ValueError("This recording already has an active attempt")
            now = datetime.now(UTC)
            job = previous.model_copy(
                update={
                    "job_id": str(uuid4()),
                    "status": "staged",
                    "on_hold": False,
                    "created_at": now,
                    "updated_at": now,
                    "error": None,
                    "runtime_progress": None,
                    "result_path": None,
                    "workflow_errors": {},
                    "workflow_skips": set(),
                }
            )
            resume = (
                resume_local
                and not self._closing
                and not self._paused
                and previous.speech.provider != "openrouter"
                and any(other.status in {"running", "queued"} for other in self._jobs.values())
            )
            if resume:
                if self.active_output_directory() != previous.output_directory:
                    raise ValueError("All active queue jobs must use the same output directory.")
                job = job.model_copy(update={"status": "queued"})
                if previous.job_id in self._pending:
                    self._pending[self._pending.index(previous.job_id)] = job.job_id
                else:
                    self._pending.append(job.job_id)
            if resume or (
                previous.status == "cancelled"
                and previous.runtime_progress is None
                and previous.job_id not in self._live_progress
            ):
                self._order[self._order.index(previous.job_id)] = job.job_id
            else:
                self._order.remove(previous.job_id)
                self._order.appendleft(job.job_id)
            del self._jobs[previous.job_id]
            self._live_progress.pop(previous.job_id, None)
            self._cancellations.pop(previous.job_id, None)
            self._jobs[job.job_id] = job
            self._cloud_consent_grant = None
            if resume:
                self._ready.notify()
            return job

    def remove(self, job_id: str) -> bool:
        """Remove one staged job; running/history entries remain immutable."""

        with self._lock:
            job = self._jobs.get(job_id)
            if job is None or job.status != "staged":
                return False
            del self._jobs[job_id]
            self._order.remove(job_id)
            return True

    def remove_completed(self) -> tuple[str, ...]:
        """Forget fully finished workflows, preserving unfinished/failed and active entries."""
        with self._lock:
            finished = tuple(
                job_id
                for job_id in self._order
                if self._jobs[job_id].status == "completed"
                and all(
                    stage["state"] in {"complete", "skipped"}
                    for stage in workflow_progress(self._jobs[job_id]).model_dump().values()
                )
            )
            for job_id in finished:
                del self._jobs[job_id]
                self._order.remove(job_id)
            return finished

    def remove_inactive(self, job_ids: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """Forget selected inactive jobs without deleting any referenced files."""

        with self._lock:
            active = tuple(
                job_id
                for job_id in job_ids
                if (job := self._jobs.get(job_id)) is not None
                and job.status in {"queued", "running", "cancel_requested"}
            )
            if active:
                raise ValueError("Queued or running transcription jobs cannot be removed")
            removed: list[str] = []
            missing: list[str] = []
            for job_id in job_ids:
                if job_id not in self._jobs:
                    missing.append(job_id)
                    continue
                del self._jobs[job_id]
                self._order.remove(job_id)
                removed.append(job_id)
            return tuple(removed), tuple(missing)

    def active_output_directory(self) -> str | None:
        with self._lock:
            return next(
                (
                    self._jobs[job_id].output_directory
                    for job_id in self._order
                    if self._jobs[job_id].status
                    in {"staged", "queued", "running", "cancel_requested"}
                ),
                None,
            )

    def contains_active_planned_job(self, planned_job_id: str) -> bool:
        with self._lock:
            return any(
                job.planned_job_id == planned_job_id
                and job.status in {"staged", "queued", "running", "cancel_requested"}
                for job in self._jobs.values()
            )

    def contains_active_input(self, input_path: Path) -> bool:
        with self._lock:
            return any(
                (job.input_path == str(input_path) or str(input_path) in job.group_sources)
                and job.status in {"staged", "queued", "running", "cancel_requested"}
                for job in self._jobs.values()
            )

    def jobs(self) -> tuple[GuiTranscriptionJob, ...]:
        with self._lock:
            jobs = []
            for job_id in self._order:
                job = self._jobs[job_id]
                if job_id in self._live_progress:
                    snapshot = self._live_progress[job_id].snapshot()
                    if job.status != "completed":
                        snapshot["percent"] = min(99, snapshot["percent"])
                    job = job.model_copy(
                        update={"runtime_progress": GuiRuntimeProgress.model_validate(snapshot)}
                    )
                jobs.append(job)
            return tuple(jobs)

    def record_workflow_error(self, result_path: str, stage: WorkflowStageName, code: str) -> bool:
        """Record one non-secret later-stage error against its queue job for this GUI process."""

        with self._lock:
            for job_id, job in self._jobs.items():
                if result_path not in {job.result_path, job.planned_result_path}:
                    continue
                errors = {**job.workflow_errors, stage: code}
                self._jobs[job_id] = job.model_copy(
                    update={"workflow_errors": errors, "updated_at": datetime.now(UTC)}
                )
                return True
        return False

    def clear_workflow_error(self, result_path: str, stage: WorkflowStageName) -> bool:
        """Clear a resolved later-stage error from its matching queue job."""

        with self._lock:
            for job_id, job in self._jobs.items():
                if result_path not in {job.result_path, job.planned_result_path}:
                    continue
                self._jobs[job_id] = job.model_copy(
                    update={
                        "workflow_errors": {
                            key: value for key, value in job.workflow_errors.items() if key != stage
                        },
                        "updated_at": datetime.now(UTC),
                    }
                )
                return True
        return False

    def skip_workflow_stage(self, result_path: str, stage: WorkflowStageName) -> bool:
        """Mark one optional workflow stage skipped for the active GUI process."""

        return bool(self.skip_workflow_stages((result_path,), stage))

    def skip_workflow_stages(
        self, result_paths: tuple[str, ...], stage: WorkflowStageName
    ) -> tuple[str, ...]:
        """Mark a selected set in one queue mutation, before the browser refreshes."""

        changed: list[str] = []
        with self._lock:
            for result_path in result_paths:
                for job_id, job in self._jobs.items():
                    if result_path not in {job.result_path, job.planned_result_path}:
                        continue
                    skips = {*job.workflow_skips, stage}
                    self._jobs[job_id] = job.model_copy(
                        update={"workflow_skips": skips, "updated_at": datetime.now(UTC)}
                    )
                    changed.append(result_path)
                    break
        return tuple(changed)

    def reopen_workflow_stage(self, result_path: str, stage: WorkflowStageName) -> bool:
        """Make one previously skipped optional stage actionable again."""

        with self._lock:
            for job_id, job in self._jobs.items():
                if result_path not in {job.result_path, job.planned_result_path}:
                    continue
                self._jobs[job_id] = job.model_copy(
                    update={
                        "workflow_skips": job.workflow_skips - {stage},
                        "workflow_errors": {
                            key: value for key, value in job.workflow_errors.items() if key != stage
                        },
                        "updated_at": datetime.now(UTC),
                    }
                )
                return True
        return False

    def replace_terminal_jobs(self, jobs: tuple[GuiTranscriptionJob, ...]) -> int:
        """Replace inactive queue history from a validated saved workspace.

        Only terminal entries can cross a GUI-process boundary.  Never revive an interrupted
        GPU operation: staged, queued, and running entries require their separate hash-bound
        restoration path.
        """

        if any(job.status not in {"completed", "failed", "cancelled"} for job in jobs):
            raise ValueError("Only completed or failed jobs can be restored as queue history")
        with self._lock:
            if len({job.job_id for job in jobs}) != len(jobs):
                raise ValueError("Saved queue history contains duplicate job IDs")
            active = tuple(
                self._jobs[job_id]
                for job_id in self._order
                if self._jobs[job_id].status in {"staged", "queued", "running", "cancel_requested"}
            )
            if {job.job_id for job in active} & {job.job_id for job in jobs}:
                raise ValueError("Saved queue history conflicts with an active job")
            if len(active) + len(jobs) > MAX_GUI_QUEUE_JOBS:
                raise ValueError("Saved queue exceeds the recording limit")
            self._jobs = {job.job_id: job for job in (*active, *jobs)}
            self._order = deque(job.job_id for job in (*active, *jobs))
        return len(jobs)

    @contextmanager
    def replace_inactive_project(self) -> Iterator[None]:
        """Publish the new queue only after every restored entry has passed validation."""
        with self._lock:
            if self._closing or any(
                job.status in {"queued", "running", "cancel_requested"}
                for job in self._jobs.values()
            ):
                raise ValueError("Finish or pause the running queue before switching projects.")
            previous = self._jobs, self._order, self._pending, self._paused
            self._jobs, self._order, self._pending = {}, deque(), deque()
            self._paused = False
            self._cloud_consent_grant = None
            try:
                yield
            except BaseException:
                self._jobs, self._order, self._pending, self._paused = previous
                raise

    def clear_current_state(self) -> int:
        """Forget only inactive queue entries; never interrupt active GPU work."""

        with self._lock:
            if any(
                job.status in {"queued", "running", "cancel_requested"}
                for job in self._jobs.values()
            ):
                raise ValueError("Stop or finish active transcription jobs before clearing state")
            count = len(self._jobs)
            self._jobs.clear()
            self._order.clear()
            self._pending.clear()
            self._paused = False
            return count

    def close(self) -> None:
        with self._ready:
            self._closing = True
            self._ready.notify()
        self._worker.join()

    def _replace(self, job_id: str, **updates: Any) -> None:
        with self._lock:
            self._jobs[job_id] = self._jobs[job_id].model_copy(
                update={**updates, "updated_at": datetime.now(UTC)}
            )

    def _run(self) -> None:
        while True:
            with self._ready:
                self._ready.wait_for(lambda: self._pending or self._closing)
                if not self._pending:
                    return
                job_id = self._pending.popleft()
                job = self._jobs.get(job_id)
                if job is None or job.status != "queued":
                    continue
                token = CancellationToken()
                self._cancellations[job_id] = token
                self._jobs[job_id] = job.model_copy(
                    update={"status": "running", "updated_at": datetime.now(UTC)}
                )
            input_path = Path(job.input_path)
            fingerprints = job.group_sources or {job.input_path: job.source_sha256}
            guards = ExitStack()
            tracker: RuntimeProgress | None = None
            try:
                # Acquire all tracks before verifying their bytes. Release previously
                # opened handles even if a later track is missing or already writable.
                try:
                    for path, digest in fingerprints.items():
                        if digest:
                            guards.enter_context(protect_recording(Path(path)))
                except OSError:
                    self._replace(
                        job_id,
                        status="failed",
                        error={
                            "code": "GUI_SOURCE_UNAVAILABLE",
                            "message": (
                                "A recording is missing or locked. Restore it or close the "
                                "application editing it, then retry."
                            ),
                        },
                    )
                    continue
                if any(
                    digest and not _matches_staged_source(Path(path), digest)
                    for path, digest in fingerprints.items()
                ):
                    self._replace(
                        job_id,
                        status="failed",
                        error={
                            "code": "GUI_SOURCE_FINGERPRINT_MISMATCH",
                            "message": (
                                "The staged source changed after dry-run. Inspect and stage the "
                                "current file again."
                            ),
                        },
                    )
                    continue
                config = self._config.model_copy(
                    update={
                        "speech": job.speech,
                        "general": self._config.general.model_copy(
                            update={"language": job.language}
                        ),
                        "diarization": self._config.diarization.model_copy(
                            update={"speaker_count": job.speaker_count}
                        ),
                    }
                )
                group_options: dict[str, Any] = (
                    {
                        "explicit_group_paths": tuple(Path(path) for path in job.group_sources),
                        "explicit_group_id": job.planned_job_id,
                    }
                    if job.group_sources
                    else {}
                )
                if job.recording_id:
                    group_options["recording_id"] = job.recording_id
                if job.selected_streams:
                    group_options["selected_streams"] = {
                        Path(path): index for path, index in job.selected_streams.items()
                    }
                if job.speech.provider == "openrouter":
                    group_options.update(api_key=self._api_key_provider(), allow_cloud=True)
                from ewp_transcripts.local_asr import resolve_local_asr

                config = resolve_local_asr(config)
                if self._model_validator is not None:
                    self._model_validator(config)
                tracker = RuntimeProgress(
                    self._history,
                    runtime_profile(
                        config,
                        len(job.group_sources) or 1,
                        "group" if job.group_sources else "single",
                    ),
                )
                with self._lock:
                    self._live_progress[job_id] = tracker
                audio_failed = False

                def keep_audio(result: Path, base: CanonicalResult, work: Path) -> None:
                    from ewp_transcripts.project_audio import retain_video_tracks

                    nonlocal audio_failed
                    try:
                        retain_video_tracks(result, base, work)
                    except (ApplicationError, OSError, ValueError):
                        # The canonical result already exists. Keep it available for review.
                        audio_failed = True

                if job.project_audio:
                    group_options["audio_ready"] = keep_audio
                outcome = self._service(
                    input_path,
                    config=config,
                    output_directory=asr_directory(Path(job.output_directory), job.project_audio),
                    progress=tracker,
                    cancellation=token,
                    **group_options,
                )
                tracker.finish(True)
                self._replace(
                    job_id,
                    status="completed",
                    result_path=str(outcome.result_path) if outcome.result_path else None,
                    audio_retention_failed=audio_failed,
                    stereo_auto=getattr(outcome, "stereo_auto", False),
                    omitted_caption_ms=getattr(
                        getattr(outcome, "exports", None), "omitted_caption_ms", None
                    ),
                    unassigned_words=getattr(
                        getattr(outcome, "exports", None), "unassigned_words", 0
                    ),
                )
            except TranscriptionCancelled:
                if tracker is not None:
                    tracker.finish(False)
                self._replace(job_id, status="cancelled", error=None)
            except ApplicationError as error:
                if tracker is not None:
                    tracker.finish(False)
                detail = _backend_failure_detail(error)
                logging.getLogger(__name__).error(
                    "Transcription failed: %s\n%s",
                    error.code,
                    _unexpected_failure_detail(error.__cause__ or error)["traceback"],
                )
                self._replace(
                    job_id,
                    status="failed",
                    error={
                        "code": error.code,
                        "message": str(error),
                        **detail,
                        "exception_type": type(error).__name__,
                        "cause_type": type(error.__cause__).__name__ if error.__cause__ else "",
                        "action": (
                            "Check the ASR result and the export details before retrying."
                            if error.code == "INVALID_CANONICAL_RESULT"
                            else ""
                            if error.code == "GUI_LOCAL_ASR_MODEL_REQUIRED"
                            or "OpenRouter API key is missing;" in str(error)
                            else "Cloud ASR failed. Check the shared key, credits, selected model, "
                            "timed-word support and current cost estimate; retry explicitly."
                            if job.speech.provider == "openrouter"
                            else "Transcription failed. Open Settings & About and use "
                            "Test local dependencies, "
                            "then retry after fixing failed checks."
                        ),
                    },
                )
            except Exception as error:
                if tracker is not None:
                    tracker.finish(False)
                detail = _unexpected_failure_detail(error)
                logging.getLogger(__name__).error("Transcription failed: %s", detail["traceback"])
                self._replace(
                    job_id,
                    status="failed",
                    error={
                        **detail,
                        "code": "GUI_TRANSCRIPTION_FAILED",
                        "message": (
                            "Transcription failed unexpectedly. Open failure technical details "
                            "to identify the failed operation."
                        ),
                    },
                )
            finally:
                guards.close()


def _unexpected_failure_detail(error: BaseException) -> dict[str, str]:
    # No locals, transcript/provider payloads, source lines or arbitrary exception text.
    frames = traceback.extract_tb(error.__traceback__)
    location = "\n".join(
        f"{Path(frame.filename).name}:{frame.lineno} in {frame.name}" for frame in frames
    )
    return {
        "exception_type": type(error).__name__,
        "errno": str(getattr(error, "errno", "") or ""),
        "winerror": str(getattr(error, "winerror", "") or ""),
        "traceback": f"{type(error).__name__}\n{location}",
    }


def _backend_failure_detail(error: ApplicationError) -> dict[str, str]:
    # Backend exception text is only shown in the local technical-details disclosure.
    # Do not expose arbitrary unexpected exceptions or environment credentials.
    context = getattr(error, "technical_context", None)
    cloud_details = {}
    if (
        isinstance(context, dict)
        and set(context)
        <= {
            "asr_model",
            "chunk",
            "has_provider_error",
            "text_characters",
            "words_type",
            "word_count",
            "segment_count",
        }
        and all(isinstance(value, str) for value in context.values())
    ):
        cloud_details = {"cloud_response": json.dumps(context)}
    if error.__cause__ is None:
        return cloud_details
    if error.code != "SPEECH_ENGINE_ERROR":
        cause = error.__cause__
        details = _unexpected_failure_detail(cause)
        return {
            "cause_traceback": details["traceback"],
            "errno": details["errno"],
            "winerror": details["winerror"],
        }
    cause = error.__cause__
    while cause.__cause__ is not None:
        cause = cause.__cause__
    detail = f"{type(cause).__name__}: {cause}"
    for name, value in os.environ.items():
        if value and any(word in name.upper() for word in ("TOKEN", "KEY", "SECRET", "PASSWORD")):
            detail = detail.replace(value, "[redacted]")
    instructions = (
        {
            "help_url": "/help/ubuntu-upgrade",
            "upgrade_guidance": "If this error started after upgrading Ubuntu 24.04 to Ubuntu "
            "26.04, follow WSL config/UBUNTU_UPGRADE.md.",
        }
        if any(word in detail.casefold() for word in ("torchcodec", "libavutil", "ffmpeg"))
        else {}
    )
    return {"backend_detail": detail[:4000], **instructions, **cloud_details}


def _matches_staged_source(path: Path, expected_sha256: str) -> bool:
    """Check the dry-run source bytes immediately before opening them for transcription."""

    try:
        return path.is_file() and sha256_file(path) == expected_sha256
    except OSError:
        return False


def workflow_progress(job: GuiTranscriptionJob) -> GuiWorkflowProgress:
    """Infer completed workflow stages from immutable files below a job's output root.

    This deliberately does not treat a transient browser message as progress.  A green
    indicator always corresponds to an artifact that survives a GUI restart. Errors from
    the transcription queue are likewise durable in the queue entry itself. Later workflow
    failures are retained for the active GUI process without storing request contents or
    credentials; a general cross-process operation journal remains deliberately out of scope.
    """

    root = Path(job.output_directory)
    prefix = f"{job.planned_job_id}_"
    result = Path(job.result_path or job.planned_result_path)

    def stored_id(directory: Path) -> str:
        try:
            return fit_stem(directory, job.planned_job_id)
        except UnsafeOutputNameError:
            return job.planned_job_id

    def stems(directory: Path) -> str:
        # Keep files created by older releases discoverable after shortening names.
        return f"(?:{re.escape(job.planned_job_id)}|{re.escape(stored_id(directory))})"

    version_match = re.fullmatch(
        rf"{stems(result.parent)}_results(?P<suffix>_v[0-9]{{3,}})?\.json",
        result.name,
    )
    revision_prefix = (
        f"{job.planned_job_id}{version_match.group('suffix') or ''}_" if version_match else prefix
    )

    revision_name = re.compile(rf"{re.escape(revision_prefix)}revision_([0-9]{{3,}})\.json")

    def first(directory: str, pattern: str) -> str | None:
        locations = [root / directory]
        if job.result_path and directory not in {"exports", "translation-exports"}:
            locations.insert(0, intermediate(root, Path(job.result_path)) / directory)
        for candidate_root in locations:
            if (
                not candidate_root.is_dir()
                or candidate_root.is_symlink()
                or candidate_root.is_junction()
            ):
                continue
            if directory in {"revisions", "correction-candidates"}:
                revisions = [
                    (int(match[1]), path)
                    for path in candidate_root.glob(pattern)
                    if (match := revision_name.fullmatch(path.name))
                    and path.is_file()
                    and not path.is_symlink()
                ]
                if revisions:
                    return str(max(revisions)[1])
                continue
            matches = sorted(
                path
                for path in candidate_root.glob(pattern)
                if path.is_file() and not path.is_symlink()
            )
            if matches:
                return str(matches[-1])
        return None

    if job.status == "cancelled":
        transcription = GuiWorkflowStage(state="skipped")
    elif job.status == "failed":
        transcription = GuiWorkflowStage(state="failed")
    elif job.status == "completed":
        transcription = GuiWorkflowStage(state="complete", path=job.result_path)
    else:
        transcription = GuiWorkflowStage(state="pending")

    correction_path = first("correction-candidates", "*.json")
    review_path = first("revisions", "*.json")
    # A verified source export can contain only subtitles (no TXT). Exporter places
    # the canonical version after its role, unlike revision JSON filenames.
    suffix = (version_match.group("suffix") or "") if version_match else ""
    export_pattern = re.compile(
        rf"{stems(root / 'exports')}_(?:transcript|subtitles|subtitles_srv3|segments)"
        rf"{re.escape(suffix)}_revision_[0-9]{{3,}}(?:_v[0-9]{{3,}})?"
        r"\.(?:txt|html|srt|vtt|ytt|json)"
    )
    exports = root / "exports"
    source_exports = (
        sorted(
            path
            for path in exports.iterdir()
            if path.is_file() and not path.is_symlink() and export_pattern.fullmatch(path.name)
        )
        if exports.is_dir()
        else []
    )
    original_export_path = (
        str(source_exports[-1])
        if source_exports
        else first("exports", f"{revision_prefix}transcript_revision_*.txt")
    )
    translation_path = first("accepted-translations", f"{prefix}*_translation_*.json")
    translation_candidate_path = first("translation-candidates", f"{prefix}*_translation_*.json")
    translated_export_path = None
    for directory in ("exports", "translation-exports"):
        for stem in dict.fromkeys((job.planned_job_id, stored_id(root / directory))):
            translated_export_path = first(directory, f"{stem}_*_translation_*.provenance.json")
            if translated_export_path:
                break
        if translated_export_path:
            break

    def stage(
        name: WorkflowStageName, path: str | None, candidate_path: str | None = None
    ) -> GuiWorkflowStage:
        if path:
            return GuiWorkflowStage(state="complete", path=path, candidate_path=candidate_path)
        if name in job.workflow_skips:
            return GuiWorkflowStage(state="skipped")
        return GuiWorkflowStage(state="failed" if name in job.workflow_errors else "pending")

    return GuiWorkflowProgress(
        transcription=transcription,
        correction=(
            GuiWorkflowStage(state="skipped")
            if not correction_path
            and any((review_path, original_export_path, translation_path, translated_export_path))
            else stage("correction", correction_path)
        ),
        review=stage("review", review_path),
        original_export=stage("original_export", original_export_path),
        assisted_translation=stage(
            "assisted_translation", translation_candidate_path, translation_candidate_path
        ),
        translation=stage("translation", translation_path),
        translated_export=stage("translated_export", translated_export_path),
    )
