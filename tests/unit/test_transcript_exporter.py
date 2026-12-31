"""Tests for deterministic plain-text transcript exports."""

import json
from pathlib import Path
from typing import Any

import pytest

from ewp_transcripts.domain.canonical import CanonicalResult, load_canonical_result
from ewp_transcripts.exporters.transcript import render_transcript, split_sentences

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_PATH = ROOT / "examples/results.example.json"


def test_renders_example_with_speaker_blocks_and_no_timestamps() -> None:
    result = load_canonical_result(EXAMPLE_PATH)

    rendered = render_transcript(result)

    assert rendered == (
        "jan:\nWelcome to another episode.\n\nanna:\nToday we discuss transcription.\n"
    )
    assert "1240" not in rendered


def test_consecutive_segments_from_same_speaker_share_one_block() -> None:
    example = _example_data()
    example["transcript"]["segments"][1]["speaker_id"] = "speaker_001"
    example["transcript"]["segments"][1]["active_speaker_ids"] = ["speaker_001"]
    for word in example["transcript"]["segments"][1]["words"]:
        word["speaker_id"] = "speaker_001"
    result = CanonicalResult.model_validate_json(json.dumps(example))

    assert render_transcript(result) == (
        "jan:\nWelcome to another episode.\nToday we discuss transcription.\n"
    )


def test_single_speaker_omits_label_and_splits_sentences() -> None:
    example = _example_data()
    example["sources"] = example["sources"][:1]
    example["speakers"] = example["speakers"][:1]
    example["transcript"]["segments"] = example["transcript"]["segments"][:1]
    example["transcript"]["segments"][0]["text"] = "Pierwsze zdanie. Drugie zdanie!"
    result = CanonicalResult.model_validate_json(json.dumps(example))

    assert render_transcript(result) == "Pierwsze zdanie.\nDrugie zdanie!\n"


def test_sentence_split_preserves_abbreviations_and_repetitions() -> None:
    assert split_sentences("Rozmawiam z dr. Kowalskim. Tak, tak. Naprawdę?") == (
        "Rozmawiam z dr. Kowalskim.",
        "Tak, tak.",
        "Naprawdę?",
    )


@pytest.mark.parametrize("abbreviation", ["m.in.", "np.", "tzw.", "tys.", "vs."])
def test_sentence_split_does_not_break_after_common_abbreviation(abbreviation: str) -> None:
    assert split_sentences(f"Obejmuje to {abbreviation} ten przykład. Następne zdanie.") == (
        f"Obejmuje to {abbreviation} ten przykład.",
        "Następne zdanie.",
    )


@pytest.mark.parametrize(
    "address",
    [
        "etykawpetli.pl",
        "ethicsintheloop.eu",
        "example.com",
        "university.edu",
    ],
)
def test_sentence_split_does_not_break_after_domain_suffix(address: str) -> None:
    assert split_sentences(f"Więcej na {address} oraz w archiwum. Koniec.") == (
        f"Więcej na {address} oraz w archiwum.",
        "Koniec.",
    )


def _example_data() -> dict[str, Any]:
    return json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))


def test_lecture_paragraphs_preserve_text_and_only_label_speaker_changes():
    base = load_canonical_result(EXAMPLE_PATH)
    segment = base.transcript.segments[0]
    speech = " ".join([f"Zdanie {i}." for i in range(11)] + ["dalej"] * 251)
    segment = segment.model_copy(update={"text": speech, "words": ()})
    result = base.model_copy(
        update={"transcript": base.transcript.model_copy(update={"segments": (segment,)})}
    )
    text = render_transcript(result)
    assert text.split() == ["jan:", *speech.split()]
    assert text.count("jan:") == 1
    paragraphs = text.strip().split("\n\n")
    assert len(paragraphs) == 6
    assert paragraphs[1].startswith("Zdanie 5.")
    assert all(len(paragraph.split()) <= 120 for paragraph in paragraphs)


def test_long_pause_separates_paragraphs_even_inside_a_segment():
    base = load_canonical_result(EXAMPLE_PATH)
    segment = base.transcript.segments[0]
    first = segment.words[0].model_copy(update={"text": "Raz", "start_ms": 0, "end_ms": 500})
    second = first.model_copy(update={"text": "dwa", "start_ms": 3500, "end_ms": 4000})
    segment = segment.model_copy(update={"text": "Raz dwa", "words": (first, second)})
    result = base.model_copy(
        update={"transcript": base.transcript.model_copy(update={"segments": (segment,)})}
    )
    assert render_transcript(result) == "jan:\nRaz\n\ndwa\n"
