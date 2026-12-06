import unittest

from scenevoice.gaps import find_dialogue_gaps


class DialogueGapTests(unittest.TestCase):
    def test_merges_overlapping_nested_and_touching_segments(self):
        segments = [(650, 700), (250, 400), (300, 500), (500, 550), (350, 375)]
        self.assertEqual(
            find_dialogue_gaps(segments, 1000),
            [(0, 250), (550, 650), (700, 1000)],
        )

    def test_clips_intervals_to_media_and_ignores_empty_ranges(self):
        segments = [(-150, -10), (-50, 100), (200, 200), (450, 700), (800, 900)]
        self.assertEqual(find_dialogue_gaps(segments, 500), [(100, 450)])

    def test_minimum_gap_applies_at_all_positions_and_includes_equal_lengths(self):
        self.assertEqual(
            find_dialogue_gaps([(99, 200), (300, 400)], 500, minimum_gap_ms=100),
            [(200, 300), (400, 500)],
        )

    def test_empty_dialogue_allows_the_entire_video(self):
        self.assertEqual(find_dialogue_gaps([], 500), [(0, 500)])
        self.assertEqual(find_dialogue_gaps([], 0), [])

    def test_rejects_invalid_ranges(self):
        with self.assertRaises(ValueError):
            find_dialogue_gaps([(250, 200)], 500)
        with self.assertRaises(ValueError):
            find_dialogue_gaps([], -1)
        with self.assertRaises(ValueError):
            find_dialogue_gaps([], 500, minimum_gap_ms=0)

    def test_padding_reserves_time_around_dialogue_before_filtering(self):
        self.assertEqual(
            find_dialogue_gaps([(50, 200), (350, 450), (700, 900)], 1000,
                               dialogue_padding_ms=100, minimum_gap_ms=40),
            [(550, 600)],
        )
        self.assertEqual(find_dialogue_gaps([], 500, dialogue_padding_ms=100), [(0, 500)])
        with self.assertRaises(ValueError):
            find_dialogue_gaps([], 500, dialogue_padding_ms=-1)
