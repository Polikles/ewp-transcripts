"""Tests for safe model-free export orchestration."""

import json
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

import pytest

from ewp_transcripts import export_service
from ewp_transcripts.application import apply_review_file, prepare_review_file
from ewp_transcripts.config import ApplicationConfig
from ewp_transcripts.domain.errors import InvalidCanonicalResultError
from ewp_transcripts.export_service import ExportFormat, export_result

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_PATH = ROOT / "examples/results.example.json"
FIXED_TIME = datetime(2026, 8, 3, 12, 0, tzinfo=UTC)


def test_exports_all_formats_without_source_audio_or_models(tmp_path: Path) -> None:
    result_path = tmp_path / "S01E01_results.json"
    result_path.write_bytes(EXAMPLE_PATH.read_bytes())

    outcome = export_result(
        result_path,
        formats=(
            ExportFormat.TXT,
            ExportFormat.SRT,
            ExportFormat.VTT,
            ExportFormat.SEGMENTS,
            ExportFormat.YTT,
            ExportFormat.HTML,
        ),
        generated_at=FIXED_TIME,
    )

    assert outcome.result_version == 1
    assert {path.name for path in outcome.written} == {
        "S01E01_transcript.txt",
        "S01E01_subtitles.srt",
        "S01E01_subtitles.vtt",
        "S01E01_segments.json",
        "S01E01_subtitles_srv3.ytt",
        "S01E01_transcript.html",
    }
    assert outcome.skipped == ()
    assert (tmp_path / "S01E01_subtitles.vtt").read_text(encoding="utf-8").startswith("WEBVTT\n")
    segments = json.loads((tmp_path / "S01E01_segments.json").read_text(encoding="utf-8"))
    assert segments["derived_from"]["results_file"] == "S01E01_results.json"
    assert ET.parse(tmp_path / "S01E01_subtitles_srv3.ytt").getroot().attrib["format"] == "3"
    html = (tmp_path / "S01E01_transcript.html").read_text(encoding="utf-8")
    assert html.startswith('<section class="ewp-transcript" lang="en">')
    assert not Path("D:/podcast/S01E01-jan.wav").exists()


def test_existing_export_skips_without_force_and_force_uses_shared_next_version(
    tmp_path: Path,
) -> None:
    result_path = tmp_path / "S01E01_results.json"
    result_path.write_bytes(EXAMPLE_PATH.read_bytes())
    transcript = tmp_path / "S01E01_transcript.txt"
    transcript.write_text("keep me", encoding="utf-8")

    unforced = export_result(
        result_path,
        formats=(ExportFormat.TXT, ExportFormat.SRT),
        generated_at=FIXED_TIME,
    )
    forced = export_result(
        result_path,
        formats=(ExportFormat.TXT, ExportFormat.SRT),
        force=True,
        generated_at=FIXED_TIME,
    )

    assert unforced.result_version == 1
    assert unforced.skipped == (transcript,)
    assert (tmp_path / "S01E01_subtitles.srt") in unforced.written
    assert transcript.read_text(encoding="utf-8") == "keep me"
    assert forced.result_version == 2
    assert {path.name for path in forced.written} == {
        "S01E01_transcript_v002.txt",
        "S01E01_subtitles_v002.srt",
    }


def test_export_rejects_invalid_or_noncompleted_results(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{}", encoding="utf-8")
    with pytest.raises(InvalidCanonicalResultError, match="Cannot read"):
        export_result(invalid, formats=(ExportFormat.TXT,))

    data = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    data["status"] = "running"
    data["completed_at"] = None
    running = tmp_path / "running.json"
    running.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(InvalidCanonicalResultError, match="Only completed"):
        export_result(running, formats=(ExportFormat.TXT,))


def test_export_rejects_unsafe_canonical_job_id(tmp_path: Path) -> None:
    data = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    data["job_id"] = "../escape"
    path = tmp_path / "unsafe.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(InvalidCanonicalResultError, match="unsafe"):
        export_result(path, formats=(ExportFormat.TXT,))


def test_export_sanitizes_rendering_value_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result_path = tmp_path / "S01E01_results.json"
    result_path.write_bytes(EXAMPLE_PATH.read_bytes())

    def fail(*args, **kwargs):
        raise ValueError("internal rendering detail")

    monkeypatch.setattr(export_service, "build_subtitle_cues", fail)

    with pytest.raises(
        InvalidCanonicalResultError,
        match="Cannot render srt export: invalid renderer input",
    ) as captured:
        export_result(result_path, formats=(ExportFormat.SRT,))
    assert "internal rendering detail" not in str(captured.value)


def test_export_reports_safe_subtitle_invariant(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result_path = tmp_path / "S01E01_results.json"
    result_path.write_bytes(EXAMPLE_PATH.read_bytes())

    def fail(*args, **kwargs):
        raise ValueError("ordinary subtitle cues must not overlap")

    monkeypatch.setattr(export_service, "build_subtitle_cues", fail)

    with pytest.raises(
        InvalidCanonicalResultError,
        match="Cannot render vtt export: ordinary subtitle cues must not overlap",
    ):
        export_result(result_path, formats=(ExportFormat.VTT,))


def test_revision_exports_corrected_text_with_distinct_names_and_provenance(
    tmp_path: Path,
) -> None:
    result_path = tmp_path / "S01E01_results.json"
    result_path.write_bytes(EXAMPLE_PATH.read_bytes())
    review = prepare_review_file(
        result_path,
        output_directory=tmp_path / "reviews",
    ).path
    review.write_text(
        review.read_text(encoding="utf-8").replace(
            "Today we discuss transcription.",
            "Today we carefully discuss corrected transcription.",
        ),
        encoding="utf-8",
    )
    applied = apply_review_file(review, config=ApplicationConfig())

    outcome = export_result(
        result_path,
        formats=(
            ExportFormat.TXT,
            ExportFormat.SRT,
            ExportFormat.SEGMENTS,
            ExportFormat.YTT,
            ExportFormat.HTML,
        ),
        revision=applied.revision_path,
        generated_at=FIXED_TIME,
    )

    assert outcome.revision_number == 1
    assert {path.name for path in outcome.written} == {
        "S01E01_transcript_revision_001.txt",
        "S01E01_subtitles_revision_001.srt",
        "S01E01_segments_revision_001.json",
        "S01E01_subtitles_srv3_revision_001.ytt",
        "S01E01_transcript_revision_001.html",
    }
    transcript = (tmp_path / "S01E01_transcript_revision_001.txt").read_text(encoding="utf-8")
    assert "carefully discuss corrected transcription" in transcript
    segments = json.loads(
        (tmp_path / "S01E01_segments_revision_001.json").read_text(encoding="utf-8")
    )
    assert segments["derived_from"]["revision_number"] == 1
    assert segments["derived_from"]["revision_file"] == applied.revision_path.name
    ytt_root = ET.parse(tmp_path / "S01E01_subtitles_srv3_revision_001.ytt").getroot()
    assert "carefully discuss corrected transcription" in " ".join(
        " ".join(ytt_root.itertext()).split()
    )
    html = (tmp_path / "S01E01_transcript_revision_001.html").read_text(encoding="utf-8")
    assert "carefully discuss corrected transcription" in html


def test_latest_revision_selection_does_not_change_raw_export(tmp_path: Path) -> None:
    result_path = tmp_path / "S01E01_results.json"
    result_path.write_bytes(EXAMPLE_PATH.read_bytes())
    review = prepare_review_file(result_path, output_directory=tmp_path / "reviews").path
    apply_review_file(review, config=ApplicationConfig())

    revised = export_result(
        result_path,
        formats=(ExportFormat.TXT,),
        revision="latest",
    )
    raw = export_result(result_path, formats=(ExportFormat.TXT,), revision="none")

    assert revised.revision_number == 1
    assert raw.revision_number is None
    assert (tmp_path / "S01E01_transcript.txt").is_file()


@pytest.mark.parametrize("active", [[], ["speaker_001", "speaker_002"], ["speaker_002"]])
def test_unassigned_last_segment_keeps_every_word_in_export_review_and_revision(
    tmp_path: Path, active: list[str]
) -> None:
    from ewp_transcripts.domain.canonical import load_canonical_result
    from ewp_transcripts.effective_transcript import resolve_effective_transcript

    path = tmp_path / "S01E01_results.json"
    data = json.loads(EXAMPLE_PATH.read_bytes())
    first, last = data["transcript"]["segments"]
    first["words"][0]["speaker_id"] = None
    last.update(speaker_id=None, active_speaker_ids=active, overlap=len(active) > 1)
    for word in last["words"]:
        word["speaker_id"] = None
    before = json.dumps(data).encode()
    path.write_bytes(before)
    base = load_canonical_result(path)
    timed = resolve_effective_transcript(base)
    assert [(t.text, t.start_ms, t.end_ms) for t in timed.tokens] == [
        (w.text, w.start_ms, w.end_ms) for seg in base.transcript.segments for w in seg.words
    ]
    assert timed.tokens[0].speaker_id == "speaker_001"
    assert timed.tokens[-1].speaker_id == ("speaker_002" if len(active) == 1 else "speaker_000")
    assert set(timed.tokens[-1].active_speaker_ids) == set(active)
    raw = export_result(path, formats=tuple(ExportFormat))
    assert raw.unassigned_words == (0 if len(active) == 1 else len(last["words"]))
    assert len(raw.written) == 6
    text = (tmp_path / "S01E01_transcript.txt").read_text(encoding="utf-8")
    assert last["text"] in text
    assert ("Unassigned speaker" in text) == (len(active) != 1)
    review = prepare_review_file(path, output_directory=tmp_path / "reviews")
    revision = apply_review_file(review.path, config=ApplicationConfig())
    revised = export_result(path, formats=tuple(ExportFormat), revision=revision.revision_path)
    assert len(revised.written) == 6
    assert last["text"] in next(p for p in revised.written if p.suffix == ".txt").read_text(
        encoding="utf-8"
    )
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    "case", ["isolated", "speaker", "active", "adjacent", "quote", "different"]
)
def test_only_isolated_unattributed_credit_is_omitted_from_raw_derivatives(tmp_path, case):
    path = tmp_path / "S01E01_results.json"
    data = json.loads(EXAMPLE_PATH.read_bytes())
    first, last = data["transcript"]["segments"]
    caption = "Napisy stworzone przez społeczność Amara.org."
    if case == "quote":
        caption = "Powiedział " + caption
    start = first["end_ms"] + (200 if case == "adjacent" else 6000)
    words = [
        dict(
            last["words"][0],
            word_id=f"word_{100 + i:06}",
            start_ms=start + i * 200,
            end_ms=start + i * 200 + 190,
            speaker_id="speaker_002" if case == "speaker" else None,
            text=word,
        )
        for i, word in enumerate(caption.split())
    ]
    last.update(
        text=caption if case != "different" else "Other content.",
        start_ms=start,
        end_ms=words[-1]["end_ms"],
        speaker_id=None,
        active_speaker_ids=["speaker_002"] if case == "active" else [],
        words=words,
    )
    before = json.dumps(data).encode()
    path.write_bytes(before)
    raw = export_result(path, formats=tuple(ExportFormat))
    assert raw.omitted_caption_ms == (start if case == "isolated" else None)
    txt = (tmp_path / "S01E01_transcript.txt").read_text(encoding="utf-8")
    assert ("Amara.org" in txt) == (case != "isolated")
    if case == "isolated":
        assert raw.unassigned_words == 0
        assert all(b"Amara.org" not in p.read_bytes() for p in raw.written)
        review = prepare_review_file(path, output_directory=tmp_path / "reviews")
        revision = apply_review_file(review.path, config=ApplicationConfig())
        revised = export_result(path, formats=(ExportFormat.TXT,), revision=revision.revision_path)
        assert revised.omitted_caption_ms is None
        assert b"Amara.org" in revised.written[0].read_bytes()
    assert path.read_bytes() == before
