"""Export narration windows as numbered review cues."""


def _vtt_timestamp(milliseconds):
    seconds, milliseconds = divmod(milliseconds, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"


def narration_webvtt(gaps):
    cues = ["WEBVTT", ""]
    for index, (start, end) in enumerate(gaps, start=1):
        cues.extend([
            str(index),
            f"{_vtt_timestamp(start)} --> {_vtt_timestamp(end)}",
            f"화면해설 후보 {index}",
            "",
        ])
    return "\n".join(cues) + "\n"
