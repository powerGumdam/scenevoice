import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from scenevoice.media import probe_duration_ms


class MediaDurationTests(unittest.TestCase):
    def test_rejects_missing_local_file(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "media file not found"):
                probe_duration_ms(Path(folder) / "missing.wav")

    @unittest.skipUnless(shutil.which("ffprobe"), "requires ffprobe")
    def test_command_reads_duration_from_local_wav(self):
        with tempfile.TemporaryDirectory() as folder:
            media = Path(folder) / "sample clip.wav"
            with wave.open(str(media), "wb") as audio:
                audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                audio.writeframes(bytes(20000))
            transcript = Path(folder) / "transcript.json"
            transcript.write_text('{"segments": []}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "scenevoice", str(transcript), "--media", str(media)],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(json.loads(result.stdout), {"gaps": [{"start_ms": 0, "end_ms": 1250}]})
