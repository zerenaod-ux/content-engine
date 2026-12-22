"""The voice mark (2026-12-22): a new film is marked Andrew in videos.json only when its pitch was measured as Andrew.
Without the mark the bookers hold the film; the spinning top was held from Dec 21 for this reason."""
import json, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'publish'))
import ht3d_voice_gate as g


def timeline(engine='edge'):
    d = Path(tempfile.mkdtemp()) / 'timeline.json'
    d.write_text(json.dumps({'voice_engine': engine, 'beats': [{'start': 0, 'end': 5, 'say': 'This door weighs a lot.'}]}))
    return d


class VoiceMark(unittest.TestCase):
    def test_andrew_pitch_is_marked(self):
        with mock.patch.object(g, 'median_pitch', return_value=124.0):
            self.assertEqual(g.voice_mark('x.mp4', timeline()), ('andrew', 124.0))

    def test_bella_pitch_is_not_marked(self):
        with mock.patch.object(g, 'median_pitch', return_value=204.0):
            self.assertEqual(g.voice_mark('x.mp4', timeline()), (None, 204.0))

    def test_unmeasured_is_not_marked(self):
        with mock.patch.object(g, 'median_pitch', return_value=None):
            self.assertEqual(g.voice_mark('x.mp4', timeline()), (None, None))
        with mock.patch.object(g, 'median_pitch', side_effect=RuntimeError('no ffmpeg')):
            self.assertEqual(g.voice_mark('x.mp4', timeline()), (None, None))

    def test_other_engine_is_not_marked(self):
        with mock.patch.object(g, 'median_pitch', return_value=120.0):
            self.assertEqual(g.voice_mark('x.mp4', timeline('kokoro')), (None, None))

    def test_delivery_writes_the_mark(self):
        src = (ROOT / 'publish' / 'ht3d_cpu_deliver.py').read_text()
        self.assertIn('voice_mark(mp4, tl)', src)
        self.assertIn('videos[-1].update(voice=mark, voice_hz=mark_hz)', src)

    def test_no_approved_new_film_is_left_unmarked(self):
        """Every approved 3D film rendered from the first Andrew run on (50673817510) that may post carries the mark."""
        vids = json.loads((ROOT / 'data/scenes/videos.json').read_text())
        saved = {i['tag'] for i in json.loads((ROOT / 'data/scenes/review/index.json').read_text())['items'] if i.get('folder') == 'saved'}
        bad = []
        for v in vids:
            rel = str(v.get('source_release', ''))
            run = rel.rsplit('-', 1)[-1]
            if rel.startswith('ht3d-') and run.isdigit() and int(run) >= 50673817510 and v['tag'] in saved and not v.get('no_post'):
                if v.get('voice') != 'andrew': bad.append(v['tag'])
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
