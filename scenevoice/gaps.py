"""Find intervals available for audio description."""

from typing import Iterable, List, Tuple

Interval = Tuple[int, int]


def find_dialogue_gaps(
    segments: Iterable[Interval],
    duration_ms: int,
    *,
    minimum_gap_ms: int = 1,
    dialogue_padding_ms: int = 0,
) -> List[Interval]:
    """Return half-open millisecond ranges with enough room for narration."""
    if duration_ms < 0:
        raise ValueError("duration_ms must be non-negative")
    if minimum_gap_ms < 1:
        raise ValueError("minimum_gap_ms must be positive")

    if dialogue_padding_ms < 0:
        raise ValueError("dialogue_padding_ms must be non-negative")

    dialogue = []
    for start, end in segments:
        if end < start:
            raise ValueError("dialogue end must be at or after its start")
        start = max(0, start)
        end = min(duration_ms, end)
        if start < end:
            dialogue.append((
                max(0, start - dialogue_padding_ms),
                min(duration_ms, end + dialogue_padding_ms),
            ))

    gaps = []
    cursor = 0
    for start, end in sorted(dialogue):
        if start - cursor >= minimum_gap_ms:
            gaps.append((cursor, start))
        cursor = max(cursor, end)

    if duration_ms - cursor >= minimum_gap_ms:
        gaps.append((cursor, duration_ms))
    return gaps
