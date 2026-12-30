"""Model-free transcript review operations for the local browser GUI."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
from typing import Any

from ewp_transcripts.application import (
    ExportFormat,
    apply_review_file,
    export_result,
    prepare_review_file,
    preview_review_file,
)
from ewp_transcripts.config import ApplicationConfig
from ewp_transcripts.domain.canonical import CanonicalResult
from ewp_transcripts.domain.errors import ApplicationError
from ewp_transcripts.domain.review import (
    ReviewAnchor,
    ReviewExtensionHeader,
    ReviewSpeakerBlock,
    validate_review_base,
)
from ewp_transcripts.domain.revision import load_transcript_revision, sha256_file
from ewp_transcripts.project_ownership import note_artifact
from ewp_transcripts.review_format import load_review, render_review
from ewp_transcripts.review_service import bounded_review_document, review_sentence_warning
from ewp_transcripts.revision_service import playback_block_mappings
from ewp_transcripts.web_workflows import require_completed_canonical_result


class GuiReviewError(ApplicationError):
    """Controlled browser review failure with one stable diagnostic code."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(message)


PathResolver = Callable[..., Path]


class GuiReviewController:
    """Prepare, edit, preview, and immutably apply transcript reviews."""

    def __init__(self, *, config: ApplicationConfig, resolve_path: PathResolver) -> None:
        self._config = config
        self._resolve_path = resolve_path
        self._previewed: dict[str, str] = {}

    def prepare(
        self, result: str, output_directory: str, source_revision: str = ""
    ) -> dict[str, Any]:
        result_path = self._resolve_path(result)
        output_path = self._resolve_path(output_directory, directory=True)
        source_path = self._resolve_path(source_revision) if source_revision else None
        self._require_canonical_result(result_path)
        outcome = prepare_review_file(
            result_path,
            output_directory=output_path,
            source_revision_path=source_path,
            anchor_target_words=self._config.revision.anchor_target_words,
            anchor_target_speaker_blocks=self._config.revision.anchor_target_speaker_blocks,
            lock_timeout_seconds=self._config.runtime.lock_timeout_seconds,
        )
        note_artifact(outcome.path)
        return {
            **self.document(outcome.path, result_path),
            "source_revision_path": str(source_path) if source_path is not None else "",
        }

    def document(self, review: str | Path, result: str | Path) -> dict[str, Any]:
        review_path = self._resolve_path(str(review))
        result_path = self._resolve_path(str(result))
        parsed = load_review(review_path)
        base = self._require_canonical_result(result_path)
        if parsed.header.base_result_sha256 != sha256_file(result_path):
            raise GuiReviewError(
                "GUI_REVIEW_RESULT_MISMATCH",
                "The saved review does not belong to the selected canonical result.",
            )
        verification = next(
            # Original headers and saved bytes remain authoritative for lineage.
            (
                extension.value
                for extension in parsed.header.extensions
                if extension.key == "x_source_verification"
            ),
            "canonical_asr" if parsed.header.source_revision_number is None else "revision",
        )
        words = {
            word.word_id: word for segment in base.transcript.segments for word in segment.words
        }
        parsed = bounded_review_document(
            parsed,
            base,
            target_words=self._config.revision.anchor_target_words,
            target_blocks=self._config.revision.anchor_target_speaker_blocks,
        )
        base_speakers = [speaker.speaker_id for speaker in base.speakers]
        speakers = [
            *base_speakers,
            *sorted(set(parsed.header.speaker_labels) - set(base_speakers)),
        ]
        base_labels = {speaker.speaker_id: speaker.speaker_label for speaker in base.speakers}
        source_names = {source.source_id: source.filename for source in base.sources}
        original_sources = {speaker.speaker_id: speaker.source_ids for speaker in base.speakers}
        word_sources = {
            word.word_id: original_sources.get(
                word.speaker_id or segment.speaker_id or "", segment.source_ids
            )
            for segment in base.transcript.segments
            for word in segment.words
        }

        def block_sources(anchor: ReviewAnchor) -> list[list[str]]:
            if len(base.sources) == 1:
                return [[base.sources[0].filename] for _ in anchor.speaker_blocks]
            if (
                len(anchor.speaker_blocks) > 20
                or sum(len(block.text.split()) for block in anchor.speaker_blocks) > 1000
            ):
                return [list(source_names.values()) for _ in anchor.speaker_blocks]
            mappings = playback_block_mappings(anchor, tuple(words.values()))
            return [
                list(
                    dict.fromkeys(
                        source_names[source_id]
                        for word_id in refs
                        for source_id in word_sources.get(word_id, ())
                        if source_id in source_names
                    )
                )
                or list(source_names.values())
                for _, _, refs in mappings
            ]

        return {
            "review_path": str(review_path),
            "result_path": str(result_path),
            "review_sha256": sha256_file(review_path),
            "job_id": parsed.header.job_id,
            "language": parsed.header.language,
            "playback_sources": [
                {
                    "source_id": source.source_id,
                    "filename": source.filename,
                    "speaker_label": source.speaker_label,
                    "channel_selection": source.channel_selection,
                }
                for source in base.sources
            ],
            "source_verification": verification,
            "sentence_boundary_warning": review_sentence_warning(parsed),
            "speaker_continuity_warning": any(
                warning.code == "CLOUD_SPEAKER_CONTINUITY_UNCERTAIN" for warning in base.warnings
            ),
            "canonical_speakers": base_speakers,
            "configured_speaker_colors": {
                speaker_id: self._config.subtitles.ytt_speaker_palette[
                    index % len(self._config.subtitles.ytt_speaker_palette)
                ]
                for index, speaker_id in enumerate(base_speakers)
            },
            "speakers": speakers,
            "speaker_labels": {
                **base_labels,
                **parsed.header.speaker_labels,
            },
            "anchors": [
                {
                    "first_word_id": anchor.first_word_id,
                    "last_word_id": anchor.last_word_id,
                    "start_ms": words[anchor.first_word_id].start_ms
                    if anchor.first_word_id in words
                    else None,
                    "end_ms": words[anchor.last_word_id].end_ms
                    if anchor.last_word_id in words
                    else None,
                    "blocks": [block.model_dump(mode="json") for block in anchor.speaker_blocks],
                    "block_sources": block_sources(anchor),
                }
                for anchor in parsed.anchors
            ],
        }

    def playback_position(
        self,
        review: str,
        result: str,
        anchor_index: int,
        block_index: int,
        *,
        expected_sha256: str,
    ) -> dict[str, Any]:
        """Resolve a saved block through the existing anchored alignment without publishing."""
        if sha256_file(self._resolve_path(review)) != expected_sha256:
            raise GuiReviewError(
                "GUI_REVIEW_CONFLICT",
                "The review changed after it was loaded; reload before saving.",
            )
        document = self.document(review, result)
        if not 0 <= anchor_index < len(document["anchors"]):
            raise ValueError("Choose an existing transcript section.")
        raw_anchor = document["anchors"][anchor_index]
        anchor = ReviewAnchor(
            first_word_id=raw_anchor["first_word_id"],
            last_word_id=raw_anchor["last_word_id"],
            speaker_blocks=tuple(
                ReviewSpeakerBlock.model_validate(block) for block in raw_anchor["blocks"]
            ),
        )
        if not 0 <= block_index < len(anchor.speaker_blocks):
            raise ValueError("Choose an existing transcript block.")
        base = self._require_canonical_result(self._resolve_path(result))
        words = tuple(word for segment in base.transcript.segments for word in segment.words)
        start, approximate, refs = playback_block_mappings(anchor, words)[block_index]
        selected = set(refs)
        end = max(
            (w.end_ms for w in words if w.word_id in selected and w.end_ms is not None),
            default=start,
        )
        return {
            "start_ms": start,
            "approximate": approximate,
            **({"end_ms": end} if end > start else {}),
        }

    def save(
        self,
        review: str,
        result: str,
        *,
        expected_sha256: str,
        anchors: list[dict[str, Any]],
        speaker_labels: dict[str, Any] | None = None,
        text_only: bool = False,
        join_sections: bool = False,
    ) -> dict[str, Any]:
        review_path = self._resolve_path(review)
        result_path = self._resolve_path(result)
        if sha256_file(review_path) != expected_sha256:
            raise GuiReviewError(
                "GUI_REVIEW_CONFLICT",
                "The review changed after it was loaded; reload before saving.",
            )
        parsed = load_review(review_path)
        base = self._require_canonical_result(result_path)
        validate_review_base(parsed, base, base_sha256=sha256_file(result_path))
        parsed = bounded_review_document(
            parsed,
            base,
            target_words=self._config.revision.anchor_target_words,
            target_blocks=self._config.revision.anchor_target_speaker_blocks,
        )
        known_speakers = {speaker.speaker_id for speaker in base.speakers}
        base_labels = {speaker.speaker_id: speaker.speaker_label for speaker in base.speakers}
        if speaker_labels is not None:
            if not isinstance(speaker_labels, dict):
                raise GuiReviewError(
                    "GUI_REVIEW_STRUCTURE_INVALID", "Speaker labels must be an object"
                )
            revised_labels: dict[str, str] = {}
            for speaker_id, label in speaker_labels.items():
                if re.fullmatch(r"speaker_[0-9]{3,}", speaker_id) is None or not isinstance(
                    label, str
                ):
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "A speaker label is malformed"
                    )
                normalized = " ".join(label.split())
                if not normalized:
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "Speaker labels cannot be empty"
                    )
                if speaker_id in base_labels and normalized == base_labels[speaker_id]:
                    revised_labels.pop(speaker_id, None)
                else:
                    revised_labels[speaker_id] = normalized
        else:
            revised_labels = dict(parsed.header.speaker_labels)
        allowed_speakers = known_speakers | set(revised_labels)
        extensions = list(parsed.header.extensions)
        manual = join_sections and not text_only
        if not anchors or any(not isinstance(item, dict) for item in anchors):
            raise GuiReviewError("GUI_REVIEW_STRUCTURE_INVALID", "Invalid review sections")
        if not manual and len(anchors) != len(parsed.anchors):
            raise GuiReviewError("GUI_REVIEW_STRUCTURE_INVALID", "Review anchors cannot change")
        if manual:
            # Only entire adjacent sections can join. Remember the original ends
            # so Undo after autosave may restore a removed boundary, never invent one.
            marker = next((e for e in extensions if e.key == "x_gui_section_ends"), None)
            if marker is None:
                marker = ReviewExtensionHeader(
                    key="x_gui_section_ends",
                    value=",".join(item.last_word_id for item in parsed.anchors),
                )
                extensions.append(marker)
            ends = set(marker.value.split(","))
            words = [word.word_id for segment in base.transcript.segments for word in segment.words]
            positions = {word: i for i, word in enumerate(words)}
            offset = 0
            for item in anchors:
                last = item.get("last_word_id")
                if (
                    offset >= len(words)
                    or item.get("first_word_id") != words[offset]
                    or not isinstance(last, str)
                    or last not in ends
                    or positions.get(last, -1) < offset
                ):
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "Invalid joined section boundary"
                    )
                offset = positions[last] + 1
            if offset != len(words):
                raise GuiReviewError(
                    "GUI_REVIEW_STRUCTURE_INVALID", "Joined sections must cover the full recording"
                )
        updated: list[ReviewAnchor] = []
        for index, supplied in enumerate(anchors):
            original = None if manual else parsed.anchors[index]
            if original and (
                supplied.get("first_word_id") != original.first_word_id
                or supplied.get("last_word_id") != original.last_word_id
            ):
                raise GuiReviewError(
                    "GUI_REVIEW_STRUCTURE_INVALID", "Review anchor identity cannot change"
                )
            raw_blocks = supplied.get("blocks")
            if not isinstance(raw_blocks, list) or not raw_blocks:
                raise GuiReviewError(
                    "GUI_REVIEW_STRUCTURE_INVALID", "Every review anchor needs at least one block"
                )
            blocks: list[ReviewSpeakerBlock] = []
            for block in raw_blocks:
                if not isinstance(block, dict):
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "Every review block must be an object"
                    )
                normalized_text = " ".join(str(block.get("text", "")).split())
                if not normalized_text:
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "Review blocks cannot be empty"
                    )
                try:
                    parsed_block = ReviewSpeakerBlock.model_validate(
                        {**block, "text": normalized_text}
                    )
                except ValueError as error:
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "A review block is malformed"
                    ) from error
                if parsed_block.speaker_id not in allowed_speakers:
                    raise GuiReviewError(
                        "GUI_REVIEW_STRUCTURE_INVALID", "Review references an unknown speaker"
                    )
                blocks.append(parsed_block)
            if (
                text_only
                and original
                and [block.speaker_id for block in blocks]
                != [block.speaker_id for block in original.speaker_blocks]
            ):
                raise GuiReviewError(
                    "GUI_EXTERNAL_REVIEW_STRUCTURE",
                    "External correction must preserve transcript block order and speakers.",
                )
            updated.append(
                ReviewAnchor(
                    first_word_id=supplied["first_word_id"],
                    last_word_id=supplied["last_word_id"],
                    speaker_blocks=tuple(blocks),
                )
            )
        revised = parsed.model_copy(
            update={
                "header": parsed.header.model_copy(
                    update={"speaker_labels": revised_labels, "extensions": tuple(extensions)}
                ),
                "anchors": tuple(updated),
            }
        )
        validate_review_base(revised, base, base_sha256=parsed.header.base_result_sha256)
        self._atomic_replace(review_path, render_review(revised).encode("utf-8"))
        note_artifact(review_path)
        self._previewed.pop(str(review_path), None)
        return self.document(review_path, result_path)

    def preview(self, review: str, result: str, source_revision: str = "") -> dict[str, Any]:
        review_path = self._resolve_path(review)
        result_path = self._resolve_path(result)
        self._require_canonical_result(result_path)
        source_path = self._resolve_path(source_revision) if source_revision else None
        outcome = preview_review_file(
            review_path,
            results_directory=result_path.parent,
            parent_revision_path=source_path,
            long_gap_warning_ms=self._config.revision.long_gap_warning_ms,
        )
        digest = sha256_file(review_path)
        self._previewed[str(review_path)] = digest
        return {
            "review_path": str(review_path),
            "review_sha256": digest,
            "job_id": outcome.revision.job_id,
            "revision_number": outcome.revision.revision_number,
            "statistics": outcome.revision.statistics.model_dump(mode="json"),
            "warnings": [warning.model_dump(mode="json") for warning in outcome.revision.warnings],
        }

    def apply(
        self, review: str, result: str, output_directory: str, source_revision: str = ""
    ) -> dict[str, Any]:
        review_path = self._resolve_path(review)
        result_path = self._resolve_path(result)
        self._require_canonical_result(result_path)
        output_path = self._resolve_path(output_directory, directory=True)
        source_path = self._resolve_path(source_revision) if source_revision else None
        digest = sha256_file(review_path)
        if self._previewed.get(str(review_path)) != digest:
            raise GuiReviewError(
                "GUI_REVIEW_PREVIEW_REQUIRED",
                "Preview the current saved review before applying it.",
            )
        outcome = apply_review_file(
            review_path,
            config=self._config,
            results_directory=result_path.parent,
            parent_revision_path=source_path,
            output_directory=output_path,
        )
        note_artifact(outcome.revision_path)
        return {
            "revision_path": str(outcome.revision_path),
            "revision_number": outcome.revision.revision_number,
            "job_id": outcome.revision.job_id,
            "warnings": [warning.model_dump(mode="json") for warning in outcome.revision.warnings],
        }

    def export(
        self,
        result: str,
        revision: str,
        output_directory: str,
        formats: list[str],
        speaker_colors: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        result_path = self._resolve_path(result)
        base = self._require_canonical_result(result_path)
        revision_path = self._resolve_path(revision)
        output_path = self._resolve_path(output_directory, directory=True)
        subtitles = self._config.subtitles
        if speaker_colors is not None:
            revised = load_transcript_revision(revision_path)
            ids = list(
                dict.fromkeys(
                    [
                        *(speaker.speaker_id for speaker in base.speakers),
                        *revised.transcript.speaker_labels,
                    ]
                )
            )
            if not isinstance(speaker_colors, dict) or any(
                key not in ids
                or not isinstance(color, str)
                or re.fullmatch(r"#[0-9a-fA-F]{6}", color) is None
                for key, color in speaker_colors.items()
            ):
                raise GuiReviewError(
                    "GUI_EXPORT_COLOR_INVALID", "Choose a #RRGGBB color for a known speaker."
                )
            palette = subtitles.ytt_speaker_palette
            subtitles = subtitles.model_copy(
                update={
                    "ytt_speaker_palette": tuple(
                        speaker_colors.get(key, palette[index % len(palette)])
                        for index, key in enumerate(ids)
                    )
                    + (palette[0],)
                }
            )
        try:
            selected = tuple(ExportFormat(item) for item in formats)
        except ValueError as error:
            raise GuiReviewError("GUI_EXPORT_FORMAT_INVALID", "Unknown export format") from error
        outcome = export_result(
            result_path,
            formats=selected,
            output_directory=output_path,
            subtitles_config=subtitles,
            revision=revision_path,
            force=speaker_colors is not None,
        )
        return {
            "revision_number": outcome.revision_number,
            "written": [str(path) for path in outcome.written],
            "skipped": [str(path) for path in outcome.skipped],
        }

    def remember_session(
        self,
        *,
        project_output_directory: str,
        result: str,
        review: str,
        review_output_directory: str,
        revision_output_directory: str,
        export_output_directory: str,
        applied_revision: str = "",
        source_revision: str = "",
    ) -> dict[str, Any]:
        """Persist one non-secret review pointer set inside its project output root."""

        root = self._resolve_path(project_output_directory, directory=True)
        root.mkdir(parents=True, exist_ok=True)
        result_path = str(self._resolve_path(result))
        document = {
            "session_version": 1,
            "result_path": result_path,
            "review_path": str(self._resolve_path(review)),
            "review_output_directory": str(
                self._resolve_path(review_output_directory, directory=True)
            ),
            "revision_output_directory": str(
                self._resolve_path(revision_output_directory, directory=True)
            ),
            "export_output_directory": str(
                self._resolve_path(export_output_directory, directory=True)
            ),
            "applied_revision_path": (
                str(self._resolve_path(applied_revision)) if applied_revision else ""
            ),
            "source_revision_path": (
                str(self._resolve_path(source_revision)) if source_revision else ""
            ),
        }
        payload = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        latest_path = root / ".ewp-gui-review-session.json"
        self._atomic_replace(latest_path, payload)
        per_result = self._result_session_path(root, result_path)
        per_result.parent.mkdir(parents=True, exist_ok=True)
        self._atomic_replace(per_result, payload)
        note_artifact(latest_path)
        note_artifact(per_result)
        return {"session_path": str(latest_path), "result_session_path": str(per_result)}

    def restore_session(self, project_output_directory: str, result: str = "") -> dict[str, Any]:
        """Reload the latest or result-specific review pointer under one output root."""

        root = self._resolve_path(project_output_directory, directory=True)
        path = (
            self._result_session_path(root, str(self._resolve_path(result)))
            if result
            else root / ".ewp-gui-review-session.json"
        )
        if not path.is_file() or path.is_symlink():
            raise GuiReviewError(
                "GUI_REVIEW_SESSION_NOT_FOUND",
                "No saved GUI review session exists under this output root.",
            )
        try:
            session = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise GuiReviewError(
                "GUI_REVIEW_SESSION_INVALID", "The saved GUI review session is invalid."
            ) from error
        if not isinstance(session, dict) or session.get("session_version") != 1:
            raise GuiReviewError(
                "GUI_REVIEW_SESSION_INVALID", "The saved GUI review session is invalid."
            )
        required = (
            "result_path",
            "review_path",
            "review_output_directory",
            "revision_output_directory",
            "export_output_directory",
        )
        if not all(isinstance(session.get(key), str) and session[key] for key in required):
            raise GuiReviewError(
                "GUI_REVIEW_SESSION_INVALID", "The saved GUI review session is incomplete."
            )
        review_document = self.document(session["review_path"], session["result_path"])
        applied = session.get("applied_revision_path", "")
        if not isinstance(applied, str):
            raise GuiReviewError(
                "GUI_REVIEW_SESSION_INVALID", "The saved GUI review session is invalid."
            )
        if applied:
            self._resolve_path(applied)
        source_revision = session.get("source_revision_path", "")
        if not isinstance(source_revision, str):
            raise GuiReviewError(
                "GUI_REVIEW_SESSION_INVALID", "The saved GUI review session is invalid."
            )
        if source_revision:
            self._resolve_path(source_revision)
        return {**review_document, "session": session, "session_path": str(path)}

    @staticmethod
    def _result_session_path(root: Path, result_path: str) -> Path:
        digest = sha256(result_path.encode("utf-8")).hexdigest()[:16]
        return root / ".ewp-gui-review-sessions" / f"{digest}.json"

    @staticmethod
    def _require_canonical_result(result_path: Path) -> CanonicalResult:
        try:
            return require_completed_canonical_result(result_path)
        except ValueError as error:
            raise GuiReviewError("GUI_REVIEW_RESULT_INVALID", str(error)) from error

    @staticmethod
    def _atomic_replace(path: Path, payload: bytes) -> None:
        temporary = path.parent / f".{path.name}.{os.getpid()}.gui.tmp"
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, path)
        finally:
            if temporary.exists():
                temporary.unlink()
