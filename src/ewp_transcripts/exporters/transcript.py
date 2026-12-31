"""Plain-text transcript rendering from the canonical result model."""

from __future__ import annotations

import re

from ewp_transcripts.domain.canonical import CanonicalResult, CanonicalSegment

_SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+|(?<=[.!?][\"”’»])\s+")
_NON_BREAKING_ABBREVIATIONS = frozenset(
    {
        "dr.",
        "etc.",
        "inż.",
        "itd.",
        "itp.",
        "m.in.",
        "mgr.",
        "mr.",
        "mrs.",
        "np.",
        "prof.",
        "st.",
        "tj.",
        "tzn.",
        "tzw.",
        "tys.",
        "v.",
        "vs.",
    }
)
_NON_BREAKING_TOKEN_SUFFIXES = (".com", ".edu", ".eu", ".pl")


def split_sentences(text: str) -> tuple[str, ...]:
    """Split canonical text without changing its words or punctuation."""

    normalized = " ".join(text.split())
    if not normalized:
        return ()
    pieces = _SENTENCE_BOUNDARY.split(normalized)
    sentences: list[str] = []
    pending = pieces[0]
    for piece in pieces[1:]:
        final_token = pending.rsplit(maxsplit=1)[-1].casefold()
        if is_non_breaking_sentence_token(final_token):
            pending = f"{pending} {piece}"
        else:
            sentences.append(pending)
            pending = piece
    sentences.append(pending)
    return tuple(sentences)


def _speech_spans(segment: CanonicalSegment) -> list[str]:
    """Use pauses when word timing describes the displayed text exactly."""
    words = segment.words
    text = " ".join(segment.text.split())
    if not words or text != " ".join(" ".join(w.text for w in words).split()):
        return [text]
    spans = []
    start = 0
    for i in range(1, len(words)):
        if words[i].start_ms - words[i - 1].end_ms >= 2500:
            spans.append(" ".join(w.text for w in words[start:i]))
            start = i
    spans.append(" ".join(w.text for w in words[start:]))
    return spans


def render_transcript(result: CanonicalResult) -> str:
    """Render UTF-8-ready TXT with one sentence per line and speaker blocks."""

    labels = {speaker.speaker_id: speaker.speaker_label for speaker in result.speakers}
    show_labels = len(result.speakers) > 1
    blocks: list[str] = []
    current_speaker: str | None | object = object()
    current_lines: list[str] = []
    previous_end: int | None = None
    word_count = sentence_count = 0

    def flush() -> None:
        nonlocal word_count, sentence_count
        if current_lines:
            blocks.append("\n".join(current_lines))
            current_lines.clear()
        word_count = sentence_count = 0

    for segment in result.transcript.segments:
        speaker_id = _effective_speaker(segment)
        if not segment.text.strip():
            continue
        if speaker_id != current_speaker:
            flush()
            current_speaker = speaker_id
            if show_labels:
                label = labels[speaker_id] if speaker_id is not None else "Unknown"
                current_lines.append(f"{label}:")
        elif previous_end is not None and segment.start_ms - previous_end >= 2500:
            flush()
        previous_end = segment.end_ms
        for index, span in enumerate(_speech_spans(segment)):
            if index:
                flush()
            for sentence in split_sentences(span):
                words = sentence.split()
                # Prefer sentence boundaries. Cap uninterrupted, unpunctuated speech too.
                for start in range(0, len(words), 120):
                    part = words[start : start + 120]
                    if sentence_count >= 5 or (word_count and word_count + len(part) > 120):
                        flush()
                    current_lines.append(" ".join(part))
                    word_count += len(part)
                    sentence_count += 1
    flush()
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def _effective_speaker(segment: CanonicalSegment) -> str | None:
    if segment.speaker_id is not None:
        return segment.speaker_id
    if len(segment.active_speaker_ids) == 1:
        return segment.active_speaker_ids[0]
    return None


def _looks_like_initial(token: str) -> bool:
    return len(token) == 2 and token[0].isalpha() and token[1] == "."


def is_non_breaking_sentence_token(token: str) -> bool:
    """Return whether terminal punctuation belongs to an abbreviation or address token."""

    return (
        token in _NON_BREAKING_ABBREVIATIONS
        or token.endswith(_NON_BREAKING_TOKEN_SUFFIXES)
        or _looks_like_initial(token)
    )
