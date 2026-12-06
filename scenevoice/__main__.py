"""Read Whisper JSON and emit available narration intervals."""

import argparse
import json
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

from .captions import narration_webvtt
from .gaps import find_dialogue_gaps
from .media import probe_duration_ms


def read_whisper_segments(path, duration_ms):
    with path.open(encoding="utf-8") as source:
        transcript = json.load(source, parse_float=Decimal, parse_int=Decimal)
    if not isinstance(transcript, dict) or not isinstance(transcript.get("segments"), list):
        raise ValueError("Whisper JSON must contain a segments array")

    duration_seconds = Decimal(duration_ms) / 1000
    intervals = []
    for index, segment in enumerate(transcript["segments"], start=1):
        if not isinstance(segment, dict):
            raise ValueError(f"segment {index} must contain numeric start and end times")
        start, end = segment.get("start"), segment.get("end")
        if not all(isinstance(time, Decimal) and time.is_finite() for time in (start, end)):
            raise ValueError(f"segment {index} must contain finite numeric start and end times")
        if end < start:
            raise ValueError(f"segment {index} ends before it starts")

        start = max(start, Decimal(0))
        end = min(end, duration_seconds)
        if start < end:
            # Round outwards to keep narration clear of sub-millisecond dialogue.
            intervals.append((
                int((start * 1000).to_integral_value(rounding=ROUND_FLOOR)),
                int((end * 1000).to_integral_value(rounding=ROUND_CEILING)),
            ))
    return intervals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path, help="Whisper JSON file")
    duration = parser.add_mutually_exclusive_group(required=True)
    duration.add_argument("--duration-ms", type=int, help="media duration in milliseconds")
    duration.add_argument("--media", type=Path, help="read duration from a local media file with ffprobe")
    parser.add_argument("--minimum-gap-ms", type=int, default=1, help="minimum narration window in milliseconds")
    parser.add_argument("--dialogue-padding-ms", type=int, default=0,
                        help="reserve time on each side of dialogue")
    parser.add_argument("--format", choices=("json", "vtt"), default="json",
                        help="choose JSON or WebVTT review cues")
    parser.add_argument("--output", type=Path, help="write to a new file instead of standard output")
    args = parser.parse_args()

    try:
        duration_ms = probe_duration_ms(args.media) if args.media is not None else args.duration_ms
        if duration_ms < 0:
            raise ValueError("--duration-ms must be non-negative")
        dialogue = read_whisper_segments(args.transcript, duration_ms)
        gaps = find_dialogue_gaps(
            dialogue, duration_ms,
            minimum_gap_ms=args.minimum_gap_ms,
            dialogue_padding_ms=args.dialogue_padding_ms,
        )
        if args.format == "vtt":
            output = narration_webvtt(gaps)
        else:
            output = json.dumps({"gaps": [
                {"start_ms": start, "end_ms": end} for start, end in gaps
            ]}) + "\n"

        if args.output is None:
            print(output, end="")
        else:
            with args.output.open("x", encoding="utf-8", newline="\n") as destination:
                destination.write(output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
