"""Consistent speaker attribution for derived text without modifying the ASR record."""

from ewp_transcripts.domain.canonical import CanonicalResult, CanonicalSegment, CanonicalWord


def resolved_speaker(word: CanonicalWord, segment: CanonicalSegment) -> str | None:
    if word.speaker_id or segment.speaker_id:
        return word.speaker_id or segment.speaker_id
    return segment.active_speaker_ids[0] if len(segment.active_speaker_ids) == 1 else None


def unassigned_id(base: CanonicalResult) -> str:
    """Reserve a distinct review label even for imported IDs starting at zero."""
    taken = {speaker.speaker_id for speaker in base.speakers}
    index = 0
    while f"speaker_{index:03d}" in taken:
        index += 1
    return f"speaker_{index:03d}"


def unassigned_label(base: CanonicalResult) -> str:
    return "Nieustalony mówca" if base.transcript.language == "pl" else "Unassigned speaker"
