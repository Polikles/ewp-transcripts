"""Conservative placement of external text in existing transcript blocks."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator
from typing import Any

MAX_EXTERNAL_TEXT_BYTES = 750_000


def _unique_windows(words: list[str], width: int) -> dict[tuple[str, ...], int]:
    windows = (tuple(words[i : i + width]) for i in range(len(words) - width + 1))
    first: dict[tuple[str, ...], int] = {}
    counts: Counter[tuple[str, ...]] = Counter()
    for position, window in enumerate(windows):
        first.setdefault(window, position)
        counts[window] += 1
    return {window: first[window] for window, count in counts.items() if count == 1}


def _differences(before: list[str], after: list[str]) -> Iterator[tuple[int, int, int, int, bool]]:
    """Use unique, ordered text anchors without quadratic whole-transcript alignment."""
    width = 3 if min(len(before), len(after)) >= 6 else 1
    right = _unique_windows(after, width)
    pairs = sorted(
        (position, right[window])
        for window, position in _unique_windows(before, width).items()
        if window in right
    )
    left_end = right_end = 0
    matched = False
    for left_start, right_start in pairs:
        if left_start < left_end or right_start < right_end:
            continue
        yield left_end, left_start, right_end, right_start, True
        left_end, right_end = left_start + width, right_start + width
        matched = True
    yield left_end, len(before), right_end, len(after), matched


def compare_external_text(document: dict[str, Any], text: str) -> dict[str, Any]:
    """Suggest only short substitutions with unique context and an existing owner block."""
    if not text.strip() or "\0" in text or len(text.encode("utf-8")) > MAX_EXTERNAL_TEXT_BYTES:
        raise ValueError("Choose a non-empty UTF-8 text file within the import size limit.")
    headers = {f"{label}:" for label in document["speaker_labels"].values()} | {"Unknown:"}
    lines = text.removeprefix("\ufeff").splitlines()
    external = "\n".join(line for line in lines if line.strip() not in headers)
    after = external.split()
    if not after:
        raise ValueError("The external file contains no transcript text.")
    before: list[str] = []
    owners: list[tuple[int, int]] = []
    offsets: dict[tuple[int, int], int] = {}
    original_blocks: dict[tuple[int, int], list[str]] = {}
    for anchor_index, anchor in enumerate(document["anchors"]):
        for block_index, block in enumerate(anchor["blocks"]):
            key = (anchor_index, block_index)
            tokens = block["text"].split()
            offsets[key] = len(before)
            original_blocks[key] = tokens
            before.extend(tokens)
            owners.extend([key] * len(tokens))
    proposed: dict[tuple[int, int], list[tuple[int, int, list[str]]]] = defaultdict(list)
    conflicts = []
    header_sequence = [line.strip() for line in lines if line.strip() in headers]
    expected_headers = []
    previous_speaker = None
    for anchor in document["anchors"]:
        for block in anchor["blocks"]:
            speaker = block["speaker_id"]
            if speaker != previous_speaker:
                expected_headers.append(f"{document['speaker_labels'].get(speaker, speaker)}:")
            previous_speaker = speaker
    if header_sequence and header_sequence != expected_headers:
        conflicts.append(
            {"anchor": 0, "block": 0, "before": "", "after": "", "reason": "speaker_headers"}
        )
    elif before != after:
        for i, j, a, b, anchored in _differences(before, after):
            while i < j and a < b and before[i] == after[a]:
                i += 1
                a += 1
            while i < j and a < b and before[j - 1] == after[b - 1]:
                j -= 1
                b -= 1
            if i == j and a == b:
                continue
            owner = owners[min(i, len(owners) - 1)] if owners else (0, 0)
            if anchored and 0 < j - i == b - a <= 12 and owner == owners[j - 1]:
                offset = offsets[owner]
                proposed[owner].append((i - offset, j - offset, after[a:b]))
            else:
                conflicts.append(
                    {
                        "anchor": owner[0],
                        "block": owner[1],
                        "before": " ".join(before[i:j][:40]),
                        "after": " ".join(after[a:b][:40]),
                        "reason": "ambiguous",
                    }
                )
    changes = []
    for (anchor, block), edits in proposed.items():
        original = original_blocks[(anchor, block)]
        tokens = original.copy()
        for start, end, replacement in reversed(edits):
            tokens[start:end] = replacement
        changes.append(
            {
                "anchor": anchor,
                "block": block,
                "before": " ".join(original),
                "after": " ".join(tokens),
            }
        )
    return {"changes": changes, "conflicts": conflicts, "external": text}
