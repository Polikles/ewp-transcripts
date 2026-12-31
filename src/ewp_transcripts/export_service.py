"""Application service for safe, model-free derived exports."""

from __future__ import annotations

import hashlib
import os
import re
from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import ValidationError

from ewp_transcripts.config import SubtitlesConfig
from ewp_transcripts.domain.canonical import CanonicalResult, CanonicalSpeaker
from ewp_transcripts.domain.errors import (
    ApplicationError,
    InvalidCanonicalResultError,
    InvalidRevisionError,
    OutputReservationError,
)
from ewp_transcripts.domain.revision import (
    TranscriptRevision,
    load_transcript_revision,
    validate_revision_base,
)
from ewp_transcripts.effective_transcript import (
    EffectiveTranscript,
    effective_canonical_result,
    resolve_effective_transcript,
)
from ewp_transcripts.exporters import (
    build_subtitle_cues,
    render_html_transcript,
    render_segments_json,
    render_srt,
    render_transcript,
    render_vtt,
    render_ytt,
)
from ewp_transcripts.output_lock import output_directory_lock
from ewp_transcripts.output_names import fit_stem
from ewp_transcripts.platform_runtime import fsync_directory
from ewp_transcripts.review_discovery import discover_review_results
from ewp_transcripts.speaker_resolution import unassigned_id


class ExportFormat(StrEnum):
    TXT = "txt"
    SRT = "srt"
    VTT = "vtt"
    SEGMENTS = "segments"
    YTT = "ytt"
    HTML = "html"


_SAFE_RENDER_FAILURES = frozenset(
    {
        "subtitle line limits must be positive",
        "subtitle cue text must not be empty",
        "a subtitle word exceeds max_chars_per_line",
        "subtitle cue exceeds max_lines",
        "subtitle cue timestamps are invalid",
        "subtitle cues must contain non-empty lines",
        "subtitle cues must be sorted chronologically",
        "ordinary subtitle cues must not overlap",
        "results_sha256 must be a lowercase hexadecimal SHA-256",
        "generated_at must be timezone-aware",
    }
)


@dataclass(frozen=True, slots=True)
class ExportOutcome:
    result_version: int
    written: tuple[Path, ...]
    skipped: tuple[Path, ...]
    revision_number: int | None = None
    revision_path: Path | None = None
    unassigned_words: int = 0
    omitted_caption_ms: int | None = None


@dataclass(frozen=True, slots=True)
class BatchExportJobOutcome:
    results_path: Path
    status: str
    outcome: ExportOutcome | None = None
    failure_code: str | None = None
    failure_message: str | None = None


@dataclass(frozen=True, slots=True)
class BatchExportOutcome:
    jobs: tuple[BatchExportJobOutcome, ...]
    stopped_early: bool = False

    @property
    def exported(self) -> int:
        return sum(job.status == "exported" for job in self.jobs)

    @property
    def failed(self) -> int:
        return sum(job.status == "failed" for job in self.jobs)

    @property
    def written(self) -> int:
        return sum(len(job.outcome.written) for job in self.jobs if job.outcome is not None)

    @property
    def skipped(self) -> int:
        return sum(len(job.outcome.skipped) for job in self.jobs if job.outcome is not None)


def export_result(
    results_path: Path,
    *,
    formats: tuple[ExportFormat, ...],
    output_directory: Path | None = None,
    force: bool = False,
    subtitles_config: SubtitlesConfig | None = None,
    generated_at: datetime | None = None,
    revision: Path | str | None = None,
    required_revision_method: Literal["manual", "llm"] | None = None,
) -> ExportOutcome:
    """Generate requested exports atomically from one completed canonical result."""

    if not formats:
        raise InvalidCanonicalResultError("At least one export format is required")
    unique_formats = tuple(dict.fromkeys(formats))
    result, payload = _read_result(results_path)
    if result.status != "completed":
        raise InvalidCanonicalResultError("Only completed canonical results can be exported")
    destination = results_path.parent if output_directory is None else output_directory.expanduser()
    if not destination.is_absolute():
        destination = (Path.cwd() / destination).absolute()

    selected_revision, revision_path = _select_revision(
        revision,
        result=result,
        results_path=results_path,
        results_sha256=hashlib.sha256(payload).hexdigest(),
    )
    if required_revision_method and (
        selected_revision is None or selected_revision.provenance.method != required_revision_method
    ):
        raise InvalidRevisionError("Revision does not match the selected export stage")
    # Keep the canonical file and review source intact. Explicit revisions always
    # win, including a reviewer who actually wants to publish the closing credit.
    omit_tail = selected_revision is None and _isolated_caption_credit(result)
    source = result
    if omit_tail:
        transcript = result.transcript.model_copy(
            update={"segments": result.transcript.segments[:-1]}
        )
        source = result.model_copy(update={"transcript": transcript})
    effective, rendered_result = _resolve_export_content(source, selected_revision, results_path)

    with output_directory_lock(destination):
        if selected_revision is None:
            version = _select_version(
                destination,
                job_id=result.job_id,
                formats=unique_formats,
                base_version=result.result_version,
                force=force,
            )
            paths = {
                format_: _export_path(destination, result.job_id, format_, version)
                for format_ in unique_formats
            }
        else:
            version = _select_revision_export_version(
                destination,
                result=result,
                revision=selected_revision,
                formats=unique_formats,
                force=force,
            )
            paths = {
                format_: _revision_export_path(
                    destination,
                    result=result,
                    revision_number=selected_revision.revision_number,
                    format_=format_,
                    export_version=version,
                )
                for format_ in unique_formats
            }
        skipped = tuple(path for path in paths.values() if path.exists()) if not force else ()
        pending = tuple((format_, path) for format_, path in paths.items() if path not in skipped)
        rendered = _render_exports(
            rendered_result,
            pending,
            results_path=results_path,
            results_sha256=hashlib.sha256(payload).hexdigest(),
            subtitles_config=subtitles_config or SubtitlesConfig(),
            generated_at=generated_at or datetime.now(UTC),
            revision=selected_revision,
            revision_path=revision_path,
            effective_transcript=effective,
        )
        for path, content in rendered:
            _publish_exclusive(path, content)
        unknown = unassigned_id(result)
        return ExportOutcome(
            omitted_caption_ms=result.transcript.segments[-1].start_ms
            if omit_tail and rendered
            else None,
            unassigned_words=sum(t.speaker_id == unknown for t in effective.tokens)
            if selected_revision is None
            else 0,
            result_version=version,
            written=tuple(path for path, _ in rendered),
            skipped=skipped,
            revision_number=(
                selected_revision.revision_number if selected_revision is not None else None
            ),
            revision_path=revision_path,
        )


def _isolated_caption_credit(result: CanonicalResult) -> bool:
    """Recognize only a complete, isolated, unattributed closing credit."""
    segments = result.transcript.segments
    if len(segments) < 2:
        return False
    last = segments[-1]
    if (
        last.speaker_id
        or last.active_speaker_ids
        or last.overlap
        or last.kind != "speech"
        or not last.words
        or any(word.speaker_id for word in last.words)
        or last.start_ms - max(s.end_ms for s in segments[:-1]) < 5000
        or not any(s.words for s in segments[:-1])
    ):
        return False

    def normalized(text: str) -> str:
        return "".join(text.casefold().split()).rstrip(".!?")

    credit = normalized("Napisy stworzone przez społeczność Amara.org")
    return normalized(last.text) == normalized(" ".join(w.text for w in last.words)) == credit


def _resolve_export_content(
    result: CanonicalResult, selected_revision: TranscriptRevision | None, results_path: Path
) -> tuple[EffectiveTranscript, CanonicalResult]:
    try:
        effective = resolve_effective_transcript(
            result,
            selected_revision,
            base_path=results_path if selected_revision is not None else None,
        )
        rendered_result = effective_canonical_result(result, effective)
        if selected_revision is not None and selected_revision.transcript.speaker_labels:
            labels = selected_revision.transcript.speaker_labels
            existing_speakers = {speaker.speaker_id for speaker in rendered_result.speakers}
            additional_speakers = tuple(
                CanonicalSpeaker(
                    speaker_id=speaker_id,
                    speaker_label=label,
                    speaker_source="default",
                    first_seen_ms=next(
                        (
                            token.start_ms
                            for token in effective.tokens
                            if token.speaker_id == speaker_id
                        ),
                        0,
                    ),
                )
                for speaker_id, label in labels.items()
                if speaker_id not in existing_speakers
            )
            rendered_result = rendered_result.model_copy(
                update={
                    "speakers": tuple(
                        speaker.model_copy(
                            update={
                                "speaker_label": labels.get(
                                    speaker.speaker_id, speaker.speaker_label
                                )
                            }
                        )
                        for speaker in rendered_result.speakers
                    )
                    + additional_speakers
                }
            )
    except (ValidationError, ValueError) as error:
        if selected_revision is not None:
            raise InvalidCanonicalResultError(
                "Cannot resolve revised transcript for export"
            ) from error
        raise InvalidCanonicalResultError("Cannot resolve transcript for export") from error

    return effective, rendered_result


def verified_existing_revision_exports(
    results_path: Path, revision_path: Path, directory: Path, subtitles: SubtitlesConfig
) -> tuple[Path, ...]:
    """Read-only legacy discovery: accept only exact deterministic bytes for this revision."""
    result, payload = _read_result(results_path)
    revision, selected_path = _select_revision(
        revision_path,
        result=result,
        results_path=results_path,
        results_sha256=hashlib.sha256(payload).hexdigest(),
    )
    if revision is None or revision.provenance.method != "manual":
        raise InvalidRevisionError("Only manually verified revision exports can be downloaded")
    effective, rendered = _resolve_export_content(result, revision, results_path)
    found = []
    if not directory.is_dir():
        return ()
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 * 1024 * 1024:
            continue
        match = re.search(
            r"_revision_" + f"{revision.revision_number:03d}" + r"(?:_v(\d{3,}))?\.[a-z]+$",
            path.name,
        )
        if match is None:
            continue
        version = int(match[1]) if match[1] else 1
        for format_ in ExportFormat:
            expected = _revision_export_path(
                directory,
                result=result,
                revision_number=revision.revision_number,
                format_=format_,
                export_version=version,
            )
            if path != expected:
                continue
            generated = datetime.now(UTC)
            if format_ is ExportFormat.SEGMENTS:
                try:
                    import json

                    generated = datetime.fromisoformat(
                        json.loads(path.read_bytes())["generated_at"]
                    )
                except (ValueError, KeyError, TypeError):
                    continue
            expected_bytes = _render_exports(
                rendered,
                ((format_, path),),
                results_path=results_path,
                results_sha256=hashlib.sha256(payload).hexdigest(),
                subtitles_config=subtitles,
                generated_at=generated,
                revision=revision,
                revision_path=selected_path,
                effective_transcript=effective,
            )[0][1].encode("utf-8")
            if path.read_bytes() == expected_bytes:
                found.append(path)
    return tuple(found)


def export_batch(
    input_path: Path,
    *,
    formats: tuple[ExportFormat, ...],
    output_directory: Path | None = None,
    force: bool = False,
    subtitles_config: SubtitlesConfig | None = None,
    revision: Path | str | None = None,
    recursive: bool = False,
    continue_after_error: bool = True,
) -> BatchExportOutcome:
    """Export discovered canonical results sequentially with per-result isolation."""

    results = discover_review_results(input_path, recursive=recursive)
    if not results:
        raise InvalidCanonicalResultError(
            f"No completed canonical result files were found in: {input_path}"
        )
    jobs: list[BatchExportJobOutcome] = []
    stopped_early = False
    for results_path in results:
        try:
            outcome = export_result(
                results_path,
                formats=formats,
                output_directory=output_directory,
                force=force,
                subtitles_config=subtitles_config,
                revision=revision,
            )
            jobs.append(
                BatchExportJobOutcome(
                    results_path=results_path,
                    status="exported",
                    outcome=outcome,
                )
            )
        except ApplicationError as error:
            jobs.append(
                BatchExportJobOutcome(
                    results_path=results_path,
                    status="failed",
                    failure_code=error.code,
                    failure_message=str(error),
                )
            )
            if not continue_after_error:
                stopped_early = True
                break
    return BatchExportOutcome(tuple(jobs), stopped_early=stopped_early)


def _select_revision(
    requested: Path | str | None,
    *,
    result: CanonicalResult,
    results_path: Path,
    results_sha256: str,
) -> tuple[TranscriptRevision | None, Path | None]:
    if requested is None or requested == "none":
        return None, None
    if requested == "latest":
        result_suffix = "" if result.result_version == 1 else f"_v{result.result_version:03d}"
        pattern = re.compile(
            rf"^{re.escape(result.job_id + result_suffix)}_revision_(?P<number>[0-9]{{3,}})\.json$"
        )
        candidates = sorted(
            (
                (int(match.group("number")), path)
                for path in results_path.parent.iterdir()
                if path.is_file() and (match := pattern.fullmatch(path.name)) is not None
            ),
            reverse=True,
        )
        for _, path in candidates:
            candidate = load_transcript_revision(path)
            try:
                validate_revision_base(candidate, result, base_sha256=results_sha256)
            except InvalidRevisionError:
                continue
            return candidate, path
        raise InvalidRevisionError("No compatible transcript revision was found")
    path = Path(requested).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).absolute()
    if path.is_dir():
        return _latest_compatible_revision(
            path,
            result=result,
            results_sha256=results_sha256,
        )
    selected = load_transcript_revision(path)
    validate_revision_base(selected, result, base_sha256=results_sha256)
    return selected, path


def _latest_compatible_revision(
    directory: Path,
    *,
    result: CanonicalResult,
    results_sha256: str,
) -> tuple[TranscriptRevision, Path]:
    result_suffix = "" if result.result_version == 1 else f"_v{result.result_version:03d}"
    pattern = re.compile(
        rf"^{re.escape(result.job_id + result_suffix)}_revision_(?P<number>[0-9]{{3,}})\.json$"
    )
    candidates = sorted(
        (
            (int(match.group("number")), path)
            for path in directory.iterdir()
            if path.is_file() and (match := pattern.fullmatch(path.name)) is not None
        ),
        reverse=True,
    )
    for _, candidate_path in candidates:
        candidate = load_transcript_revision(candidate_path)
        try:
            validate_revision_base(candidate, result, base_sha256=results_sha256)
        except InvalidRevisionError:
            continue
        return candidate, candidate_path
    raise InvalidRevisionError(f"No compatible transcript revision was found for {result.job_id}")


def _read_result(path: Path) -> tuple[CanonicalResult, bytes]:
    try:
        payload = path.read_bytes()
        return CanonicalResult.model_validate_json(payload), payload
    except (OSError, ValidationError) as error:
        raise InvalidCanonicalResultError(f"Cannot read canonical result: {path}") from error


def _select_version(
    directory: Path,
    *,
    job_id: str,
    formats: tuple[ExportFormat, ...],
    base_version: int,
    force: bool,
) -> int:
    if not force:
        return base_version
    version = max(2, base_version + 1)
    while any(_export_path(directory, job_id, format_, version).exists() for format_ in formats):
        version += 1
    return version


def _export_path(directory: Path, job_id: str, format_: ExportFormat, version: int) -> Path:
    if (
        not job_id
        or job_id in {".", ".."}
        or Path(job_id).name != job_id
        or any(character in job_id for character in ("/", "\\", "\x00"))
    ):
        raise InvalidCanonicalResultError("Canonical job_id is unsafe for export filenames")
    suffix = "" if version == 1 else f"_v{version:03d}"
    role, extension = {
        ExportFormat.TXT: ("transcript", "txt"),
        ExportFormat.SRT: ("subtitles", "srt"),
        ExportFormat.VTT: ("subtitles", "vtt"),
        ExportFormat.SEGMENTS: ("segments", "json"),
        ExportFormat.YTT: ("subtitles_srv3", "ytt"),
        ExportFormat.HTML: ("transcript", "html"),
    }[format_]
    return directory / f"{fit_stem(directory, job_id)}_{role}{suffix}.{extension}"


def _revision_export_path(
    directory: Path,
    *,
    result: CanonicalResult,
    revision_number: int,
    format_: ExportFormat,
    export_version: int,
) -> Path:
    role, extension = {
        ExportFormat.TXT: ("transcript", "txt"),
        ExportFormat.SRT: ("subtitles", "srt"),
        ExportFormat.VTT: ("subtitles", "vtt"),
        ExportFormat.SEGMENTS: ("segments", "json"),
        ExportFormat.YTT: ("subtitles_srv3", "ytt"),
        ExportFormat.HTML: ("transcript", "html"),
    }[format_]
    result_suffix = "" if result.result_version == 1 else f"_v{result.result_version:03d}"
    export_suffix = "" if export_version == 1 else f"_v{export_version:03d}"
    stem = fit_stem(directory, result.job_id)
    return directory / (
        f"{stem}_{role}{result_suffix}_revision_{revision_number:03d}{export_suffix}.{extension}"
    )


def _select_revision_export_version(
    directory: Path,
    *,
    result: CanonicalResult,
    revision: TranscriptRevision,
    formats: tuple[ExportFormat, ...],
    force: bool,
) -> int:
    if not force:
        return 1
    version = 2
    while any(
        _revision_export_path(
            directory,
            result=result,
            revision_number=revision.revision_number,
            format_=format_,
            export_version=version,
        ).exists()
        for format_ in formats
    ):
        version += 1
    return version


def _render_exports(
    result: CanonicalResult,
    pending: tuple[tuple[ExportFormat, Path], ...],
    *,
    results_path: Path,
    results_sha256: str,
    subtitles_config: SubtitlesConfig,
    generated_at: datetime,
    revision: TranscriptRevision | None,
    revision_path: Path | None,
    effective_transcript: EffectiveTranscript,
) -> tuple[tuple[Path, str], ...]:
    cues = None
    rendered: list[tuple[Path, str]] = []
    for format_, path in pending:
        try:
            if format_ is ExportFormat.TXT:
                content = render_transcript(result)
            elif format_ is ExportFormat.HTML:
                content = render_html_transcript(
                    effective_transcript,
                    speaker_labels={
                        speaker.speaker_id: speaker.speaker_label for speaker in result.speakers
                    },
                )
            elif format_ is ExportFormat.SEGMENTS:
                content = render_segments_json(
                    result,
                    results_file=results_path,
                    results_sha256=results_sha256,
                    generated_at=generated_at,
                    revision_file=revision_path,
                    revision_number=revision.revision_number if revision else None,
                )
            else:
                if cues is None:
                    cues = build_subtitle_cues(result, subtitles_config)
                if format_ is ExportFormat.SRT:
                    content = render_srt(cues)
                elif format_ is ExportFormat.VTT:
                    content = render_vtt(cues)
                else:
                    content = render_ytt(
                        cues,
                        speaker_ids=(speaker.speaker_id for speaker in result.speakers),
                        speaker_palette=subtitles_config.ytt_speaker_palette,
                    )
        except ValueError as error:
            detail = str(error)
            safe_detail = detail if detail in _SAFE_RENDER_FAILURES else "invalid renderer input"
            raise InvalidCanonicalResultError(
                f"Cannot render {format_.value} export: {safe_detail}"
            ) from error
        rendered.append((path, content))
    return tuple(rendered)


def _publish_exclusive(path: Path, content: str) -> None:
    temporary = path.parent / f".ewp-{uuid4().hex}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    created = False
    try:
        descriptor = os.open(temporary, flags, 0o600)
        created = True
        try:
            payload = content.encode("utf-8")
            while payload:
                written = os.write(descriptor, payload)
                payload = payload[written:]
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        os.link(temporary, path)
        fsync_directory(path.parent)
    except FileExistsError as error:
        raise OutputReservationError(f"Export already exists: {path}") from error
    except OSError as error:
        raise OutputReservationError(f"Cannot publish export: {path}") from error
    finally:
        if created:
            with suppress(FileNotFoundError):
                temporary.unlink()
