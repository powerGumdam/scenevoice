"""Read the duration of local media with ffprobe."""

import subprocess
from decimal import Decimal, InvalidOperation, ROUND_FLOOR


def probe_duration_ms(path):
    if not path.is_file():
        raise ValueError(f"media file not found: {path}")
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path.resolve())],
            capture_output=True, text=True, check=True, timeout=30,
        )
    except FileNotFoundError as error:
        raise ValueError("ffprobe is required for --media; install FFmpeg or use --duration-ms") from error
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"ffprobe could not read the duration of {path}") from error

    try:
        seconds = Decimal(result.stdout.strip())
    except InvalidOperation as error:
        raise ValueError(f"media duration is unavailable: {path}") from error
    if not seconds.is_finite() or seconds < 0:
        raise ValueError(f"media duration is invalid: {path}")
    return int((seconds * 1000).to_integral_value(rounding=ROUND_FLOOR))
