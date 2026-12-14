import unittest
from unittest.mock import patch
from types import SimpleNamespace
from studio_lib.duration import require_duration, require_video_duration, MIN_SECONDS, MAX_SECONDS


class DurationTests(unittest.TestCase):
    def test_owner_range_is_inclusive_and_rejects_bad_measurements(self):
        # 2026-12-14: read the bounds from short_format.SECONDS so this test follows the owner's current length rule.
        for value in (MIN_SECONDS, (MIN_SECONDS + MAX_SECONDS) / 2, MAX_SECONDS):
            self.assertEqual(require_duration(value), value)
        for value in (MIN_SECONDS - 0.01, MAX_SECONDS + 0.01, float('nan'), float('inf'), 0):
            with self.assertRaises(ValueError):
                require_duration(value)

    def test_final_media_is_probed_instead_of_trusting_the_plan(self):
        with patch('studio_lib.duration.subprocess.run', return_value=SimpleNamespace(stdout='24.2\n')) as probe:
            with self.assertRaises(ValueError):
                require_video_duration('finished.mp4')
        self.assertIn('ffprobe', probe.call_args.args[0])
