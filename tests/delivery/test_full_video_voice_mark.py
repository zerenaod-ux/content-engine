"""A new full How It Ticks video gets its voice mark from a measurement (2026-12-28). Before, compilation_job never wrote one
and the YouTube booker held 3 approved full videos from Dec 23 to Dec 28 ("HOLD FULL ... voice is unmarked")."""
import os, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'publish'))
os.environ.setdefault('GITHUB_REPOSITORY', 'x/y'); os.environ.setdefault('GH_TOKEN', 'x'); os.environ.setdefault('SOURCE_RUN', '1')
import ht3d_voice_gate as g
from studio_lib import compilation_job as c


class FullVideoVoiceMark(unittest.TestCase):
    def test_measured_andrew_is_marked(self):
        with mock.patch.object(g, 'median_pitch', return_value=121.2):
            self.assertEqual(c.voice_mark_of('x.mp4', 240), ('andrew', 121.2))

    def test_measured_other_voice_is_not_marked(self):
        with mock.patch.object(g, 'median_pitch', return_value=205.1):
            self.assertEqual(c.voice_mark_of('x.mp4', 240), (None, 205.1))

    def test_not_measured_is_never_called_andrew(self):
        with mock.patch.object(g, 'median_pitch', return_value=None):
            self.assertEqual(c.voice_mark_of('x.mp4', 240), (None, None))
        with mock.patch.object(g, 'median_pitch', side_effect=RuntimeError('no ffmpeg')):
            self.assertEqual(c.voice_mark_of('x.mp4', 240), (None, None))

    def test_the_new_video_path_writes_the_mark(self):
        src = (ROOT / 'studio_lib/compilation_job.py').read_text()
        self.assertIn("_vm=voice_mark_of(out,", src)
        self.assertIn("v.update(voice=_vm[0],voice_hz=_vm[1])", src)


if __name__ == '__main__':
    unittest.main()
