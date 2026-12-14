import unittest
from unittest.mock import patch
from types import SimpleNamespace
from studio_lib.duration import require_duration, require_video_duration


class DurationTests(unittest.TestCase):
    def test_owner_range_is_inclusive_and_rejects_bad_measurements(self):
        for value in (36, 46, 56):   # short_format.SECONDS (2026-12-13 owner: about 45-50 s)
            self.assertEqual(require_duration(value), value)
        for value in (35.99, 56.01, float('nan'), float('inf'), 0):
            with self.assertRaises(ValueError):
                require_duration(value)

    def test_final_media_is_probed_instead_of_trusting_the_plan(self):
        with patch('studio_lib.duration.subprocess.run', return_value=SimpleNamespace(stdout='24.2\n')) as probe:
            with self.assertRaises(ValueError):
                require_video_duration('finished.mp4')
        self.assertIn('ffprobe', probe.call_args.args[0])
