import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TranscriptCommandTests(unittest.TestCase):
    def run_command(self, transcript, *extra_args):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "transcript.json"
            path.write_text(transcript, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-m", "scenevoice", str(path),
                 "--duration-ms", "3000", "--minimum-gap-ms", "500", *extra_args],
                check=False, capture_output=True, text=True,
            )

    def test_converts_whisper_seconds_and_filters_short_gaps(self):
        result = self.run_command(
            '{"segments": [{"start": 1.2509, "end": 2.2501}, {"start": -1, "end": 0.3}]}'
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "gaps": [{"start_ms": 300, "end_ms": 1250},
                     {"start_ms": 2251, "end_ms": 3000}],
        })

    def test_rejects_reversed_dialogue_timestamps(self):
        result = self.run_command('{"segments": [{"start": 1.0009, "end": 1.0001}]}')
        self.assertEqual(result.returncode, 2)
        self.assertIn("segment 1 ends before it starts", result.stderr)

    def test_rejects_invalid_json_and_non_numeric_timestamps(self):
        for transcript in ("{", '{"segments": [{"start": true, "end": 1}]}'):
            with self.subTest(transcript=transcript):
                self.assertEqual(self.run_command(transcript).returncode, 2)

    def test_exports_review_cues_as_webvtt(self):
        result = self.run_command('{"segments": [{"start": 1, "end": 2}]}', "--format", "vtt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (
            "WEBVTT\n\n1\n00:00:00.000 --> 00:00:01.000\n화면해설 후보 1\n\n"
            "2\n00:00:02.000 --> 00:00:03.000\n화면해설 후보 2\n\n"
        ))
        empty = self.run_command('{"segments": [{"start": 0, "end": 3}]}', "--format", "vtt")
        self.assertEqual(empty.stdout, "WEBVTT\n\n")

    def test_writes_a_new_output_file_and_preserves_an_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "review.vtt"
            args = ("--format", "vtt", "--output", str(output))
            result = self.run_command('{"segments": []}', *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            original = output.read_text(encoding="utf-8")
            self.assertIn("00:00:00.000 --> 00:00:03.000", original)
            error = self.run_command('{"segments": [{"start": 0, "end": 3}]}', *args)
            self.assertEqual(error.returncode, 2)
            self.assertEqual(output.read_text(encoding="utf-8"), original)
