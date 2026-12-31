"""Local batch export and restart-safe correction dispatch."""

from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ewp_transcripts.config import SubtitlesConfig
from ewp_transcripts.domain.errors import ApplicationError
from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.export_service import ExportFormat, export_result
from ewp_transcripts.project_paths import child, intermediate
from ewp_transcripts.web_corrections import GuiCorrectionController
from ewp_transcripts.web_jobs import MAX_GUI_QUEUE_JOBS, GuiTranscriptionJob, workflow_progress
from ewp_transcripts.web_workspaces import ResolvePath, _write_private_json


def selected_results(
    supplied: object, jobs: tuple[GuiTranscriptionJob, ...]
) -> tuple[GuiTranscriptionJob, ...]:
    if (
        not isinstance(supplied, list)
        or not 1 <= len(supplied) <= MAX_GUI_QUEUE_JOBS
        or any(not isinstance(value, str) or not value for value in supplied)
        or len(set(supplied)) != len(supplied)
    ):
        raise ValueError("Select one or more distinct completed recordings.")
    indexed = {job.job_id: job for job in jobs if job.status == "completed" and job.result_path}
    if any(job_id not in indexed for job_id in supplied):
        raise ValueError("A selected recording is no longer available as a completed result.")
    return tuple(indexed[job_id] for job_id in supplied)


def _batch_source(job: GuiTranscriptionJob, source: str) -> tuple[str, str | None]:
    if source == "asr":
        return "asr", None
    progress = workflow_progress(job)
    if source == "manual":
        return "manual", progress.review.path
    if source == "unreviewed" and not progress.correction.path:
        return "asr", None
    return "llm", progress.correction.path


def _batch_directory(job: GuiTranscriptionJob, kind: str) -> Path:
    root = Path(job.output_directory)
    if kind == "manual":
        return child(root, "exports")
    if job.project_audio is not None:
        return child(child(root, "exports"), "asr" if kind == "asr" else "unverified")
    return child(root, "batch-asr-exports" if kind == "asr" else "batch-llm-unreviewed-exports")


def export_selected_results(
    jobs: tuple[GuiTranscriptionJob, ...],
    *,
    source: object,
    formats: object,
    confirmed: bool,
    subtitles: SubtitlesConfig,
    resolve_path: ResolvePath,
) -> dict[str, Any]:
    if (
        not confirmed
        or not isinstance(source, str)
        or source not in ("asr", "llm", "unreviewed", "manual")
    ):
        raise ValueError("Confirm the selected export source.")
    if not isinstance(formats, list) or not 1 <= len(formats) <= len(ExportFormat):
        raise ValueError("Select one or more supported export formats.")
    selected_formats = tuple(dict.fromkeys(ExportFormat(item) for item in formats))
    # Freeze the candidate paths before writing any files. Each exporter validates base lineage.
    sources = tuple((job, *_batch_source(job, source)) for job in jobs)
    items: list[dict[str, Any]] = []
    for job, kind, candidate in sources:
        item: dict[str, Any] = {
            "job_id": job.job_id,
            "recording": job.planned_job_id,
            "source": kind,
            "formats": [],
        }
        items.append(item)
        if kind != "asr" and not candidate:
            item["error"] = (
                "GUI_BATCH_REVIEW_MISSING" if kind == "manual" else "GUI_BATCH_CANDIDATE_MISSING"
            )
            continue
        try:
            result_path = resolve_path(job.result_path or "")
            directory = _batch_directory(job, kind)
            output_path = resolve_path(str(directory), directory=True)
            revision = resolve_path(candidate) if candidate else "none"
        except (OSError, ValueError, ApplicationError):
            item["error"] = "GUI_BATCH_SOURCE_UNAVAILABLE"
            continue
        for format_ in selected_formats:
            try:
                outcome = export_result(
                    result_path,
                    formats=(format_,),
                    output_directory=output_path,
                    subtitles_config=subtitles,
                    revision=revision,
                    required_revision_method=(
                        "manual" if kind == "manual" else "llm" if kind == "llm" else None
                    ),
                )
                item["formats"].append(
                    {
                        "format": format_,
                        "written": [str(path) for path in outcome.written],
                        "skipped": [str(path) for path in outcome.skipped],
                    }
                )
            except (OSError, ValueError, ApplicationError) as error:
                item["formats"].append(
                    {"format": format_, "error": getattr(error, "code", "GUI_BATCH_EXPORT_FAILED")}
                )
    return {"source": source, "items": items}


class CorrectionBatchSettings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    provider: Literal["openrouter", "lm-studio", "ollama"]
    model: str = Field(min_length=1, max_length=400)
    endpoint: str = Field(default="", max_length=2000)
    provider_route: str = Field(default="", max_length=500)
    reasoning_max_tokens: int | None = Field(default=None, ge=0)
    dictionary_path: str = Field(default="", max_length=4096)
    project_id: str = Field(default="", max_length=200)
    fresh_generation: bool = False

    @field_validator("endpoint")
    @classmethod
    def endpoint_without_secrets(cls, value: str) -> str:
        url = urlsplit(value)
        if url.username is not None or url.password is not None or url.query or url.fragment:
            raise ValueError("The batch endpoint must not contain credentials or URL parameters.")
        return value


class CorrectionBatchItem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    recording: str
    result: str
    output_directory: str
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    status: Literal["pending", "running", "completed", "failed", "interrupted", "skipped"] = (
        "pending"
    )
    error: str = ""
    candidate: str = ""


class CorrectionBatchState(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    settings: CorrectionBatchSettings
    dictionary_sha256: str = Field(default="", pattern=r"^(?:[0-9a-f]{64})?$")
    items: tuple[CorrectionBatchItem, ...] = Field(min_length=1, max_length=MAX_GUI_QUEUE_JOBS)


class GuiCorrectionBatch:
    """Persist intent before each correction call and its outcome before the next dispatch."""

    def __init__(
        self,
        *,
        path: Path,
        resolve_path: ResolvePath,
        corrections: GuiCorrectionController,
        asr_busy: Callable[[], bool],
    ) -> None:
        self._path = path
        self._resolve_path = resolve_path
        self._corrections = corrections
        self._asr_busy = asr_busy
        self._lock = threading.Lock()
        self._worker: threading.Thread | None = None
        self._active_provider: str | None = None
        self._pause = False
        self._fault = ""

    def _read(self) -> CorrectionBatchState | None:
        if self._path.is_symlink():
            raise ValueError("Correction batch state must not be a symbolic link.")
        if not self._path.exists():
            return None
        if self._path.stat().st_size > 8 * 1024 * 1024:
            raise ValueError("Correction batch state exceeds the size limit.")
        state = CorrectionBatchState.model_validate_json(self._path.read_bytes())
        if self._worker is None and any(item.status == "running" for item in state.items):
            state = state.model_copy(
                update={
                    "items": tuple(
                        item.model_copy(
                            update={"status": "interrupted", "error": "GUI_BATCH_INTERRUPTED"}
                        )
                        if item.status == "running"
                        else item
                        for item in state.items
                    )
                }
            )
        return state

    def _write(self, state: CorrectionBatchState) -> None:
        _write_private_json(self._path, state.model_dump(mode="json"))

    def active(self, *, local_only: bool = False) -> bool:
        with self._lock:
            return self._active_provider is not None and (
                not local_only or self._active_provider != "openrouter"
            )

    def status(self) -> dict[str, Any]:
        with self._lock:
            state = self._read()
            if state is None:
                return {"status": "empty", "items": []}
            pending = any(item.status == "pending" for item in state.items)
            status = (
                ("pausing" if self._pause else "running")
                if self._worker is not None
                else "paused"
                if pending
                else "finished"
            )
            return {"status": status, "fault": self._fault, **state.model_dump(mode="json")}

    def start(
        self,
        jobs: tuple[GuiTranscriptionJob, ...],
        settings: CorrectionBatchSettings,
        *,
        confirmed: bool,
        allow_remote_endpoint: bool,
        api_key: str,
    ) -> None:
        with self._lock:
            previous = self._read()
            if self._worker is not None or (
                previous and any(i.status == "pending" for i in previous.items)
            ):
                raise ValueError(
                    "Resume or discard the remaining items in the current correction batch first."
                )
            self._check_start(settings, confirmed)
            dictionary = (
                self._resolve_path(settings.dictionary_path) if settings.dictionary_path else None
            )
            items = tuple(
                CorrectionBatchItem(
                    recording=job.planned_job_id,
                    result=job.result_path or "",
                    output_directory=(
                        str(intermediate(Path(job.output_directory), Path(job.result_path or "")))
                        if job.project_audio is not None
                        else job.output_directory
                    ),
                    sha256=sha256_file(self._resolve_path(job.result_path or "")),
                )
                for job in jobs
            )
            state = CorrectionBatchState(
                settings=settings,
                items=items,
                dictionary_sha256=sha256_file(dictionary) if dictionary else "",
            )
            self._launch(state, allow_remote_endpoint, api_key)

    def resume(self, *, confirmed: bool, allow_remote_endpoint: bool, api_key: str) -> None:
        with self._lock:
            state = self._read()
            if (
                self._worker is not None
                or state is None
                or not any(i.status == "pending" for i in state.items)
            ):
                raise ValueError("There is no paused correction batch with pending recordings.")
            self._check_start(state.settings, confirmed)
            self._launch(state, allow_remote_endpoint, api_key)

    def _check_start(self, settings: CorrectionBatchSettings, confirmed: bool) -> None:
        if not confirmed:
            raise ValueError("Confirm provider disclosure and review requirements for this batch.")
        if settings.provider != "openrouter" and self._asr_busy():
            raise ValueError("Pause or finish transcription before using local correction.")

    def _launch(
        self, state: CorrectionBatchState, allow_remote_endpoint: bool, api_key: str
    ) -> None:
        self._write(state)
        self._pause = False
        self._fault = ""
        self._active_provider = state.settings.provider
        self._worker = threading.Thread(
            target=self._run,
            args=(state, allow_remote_endpoint, api_key),
            name="ewp-correction-batch",
            daemon=True,
        )
        self._worker.start()

    def pause(self) -> None:
        with self._lock:
            self._pause = True

    def discard_pending(self) -> None:
        with self._lock:
            state = self._read()
            if self._worker is not None or state is None:
                raise ValueError("Pause the correction batch before discarding pending items.")
            self._write(
                state.model_copy(
                    update={
                        "items": tuple(
                            item.model_copy(update={"status": "skipped"})
                            if item.status == "pending"
                            else item
                            for item in state.items
                        )
                    }
                )
            )

    def close(self) -> None:
        with self._lock:
            self._pause = True
            worker = self._worker
        if worker is not None:
            worker.join()

    def _run(self, state: CorrectionBatchState, allow_remote_endpoint: bool, api_key: str) -> None:
        settings = state.settings
        items = list(state.items)
        try:
            for index, item in enumerate(state.items):
                if item.status != "pending":
                    continue
                with self._lock:
                    if self._pause or (settings.provider != "openrouter" and self._asr_busy()):
                        return
                    items[index] = item.model_copy(update={"status": "running"})
                    self._write(state.model_copy(update={"items": tuple(items)}))
                try:
                    items[index] = self._correct(item, state, allow_remote_endpoint, api_key)
                except (ApplicationError, OSError, ValueError) as error:
                    items[index] = item.model_copy(
                        update={
                            "status": "failed",
                            "error": getattr(error, "code", "GUI_BATCH_CORRECTION_FAILED"),
                        }
                    )
                with self._lock:
                    self._write(state.model_copy(update={"items": tuple(items)}))
        except (OSError, ValueError):
            with self._lock:
                self._fault = "GUI_BATCH_STATE_SAVE_FAILED"
        finally:
            with self._lock:
                self._worker = None
                self._active_provider = None

    def _correct(
        self,
        item: CorrectionBatchItem,
        state: CorrectionBatchState,
        allow_remote_endpoint: bool,
        api_key: str,
    ) -> CorrectionBatchItem:
        settings = state.settings
        if sha256_file(self._resolve_path(item.result)) != item.sha256:
            return item.model_copy(update={"status": "failed", "error": "GUI_BATCH_SOURCE_CHANGED"})
        if (
            settings.dictionary_path
            and sha256_file(self._resolve_path(settings.dictionary_path)) != state.dictionary_sha256
        ):
            return item.model_copy(
                update={"status": "failed", "error": "GUI_BATCH_DICTIONARY_CHANGED"}
            )
        root = Path(item.output_directory)
        result = self._corrections.generate(
            result=item.result,
            output_directory=str(root / "correction-candidates"),
            resume_directory=str(root / "correction-state"),
            provider_name=settings.provider,
            model=settings.model,
            endpoint=settings.endpoint,
            allow_remote_endpoint=allow_remote_endpoint,
            allow_cloud=settings.provider == "openrouter",
            reasoning_max_tokens=settings.reasoning_max_tokens,
            dictionary_path=settings.dictionary_path,
            project_id=settings.project_id,
            confirmed=True,
            api_key=api_key,
            provider_route=settings.provider_route,
            fresh_generation=settings.fresh_generation,
        )
        return item.model_copy(
            update={"status": "completed", "candidate": result["candidate_path"]}
        )
