"""Build-up opening (vidIQ study 2026-12-10): one part first, one more at a time, whole machine by 75% of the opening beat."""
import os, sys, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studio_lib import buildup, picture_check

TL = {'beats': [{'start': 0.0, 'end': 4.0}, {'start': 4.0, 'end': 8.0}]}


class Mod:
    @staticmethod
    def draw(s, t, tl, hidden=()):
        if 'frame' not in hidden: pass
        if 'drum' not in hidden: pass
        if 'gears' not in hidden: pass
        if 'crank' not in hidden: pass
        if 'cover' not in hidden: pass


class BuildUp(unittest.TestCase):
    def test_parts_in_drawing_order_without_cover(self):
        self.assertEqual(buildup.parts_of(Mod), ['frame', 'drum', 'gears', 'crank'])

    def test_reveal_grows_then_stops(self):
        parts = buildup.parts_of(Mod)
        self.assertEqual(buildup.hidden_at(0.0, TL, parts), ('drum', 'gears', 'crank', 'cover'))
        self.assertEqual(buildup.hidden_at(1.0, TL, parts), ('gears', 'crank', 'cover'))
        self.assertEqual(buildup.hidden_at(3.0, TL, parts), ())   # 75% of a 4 s beat
        self.assertEqual(buildup.hidden_at(5.0, TL, parts), ())

    def test_too_few_parts_means_no_buildup(self):
        self.assertEqual(buildup.hidden_at(0.0, TL, ['a', 'b']), ())

    def test_every_real_machine_has_parts(self):
        from studio_lib import ball_bearing, winch_crane
        self.assertGreaterEqual(len(buildup.parts_of(ball_bearing)), 3)
        self.assertEqual(buildup.parts_of(winch_crane)[0], 'frame')

    def test_only_the_build_up_style_turns_it_on(self):
        from studio_lib import variety
        self.assertTrue(buildup.wanted([h for h in variety.HOOKS if h.startswith('build')][0]))
        self.assertFalse(buildup.wanted(variety.HOOKS[0]))
        self.assertFalse(buildup.wanted(None))

    def test_picture_check_looks_after_the_machine_is_built(self):
        normal = picture_check.sample_times(TL)
        built = picture_check.sample_times(dict(TL, buildup=True))
        self.assertLess(normal[0][1], 3.0)
        self.assertGreaterEqual(min(t for i, t in built if i == 0), 3.0)
        self.assertEqual(normal[2:], built[2:])


if __name__ == '__main__':
    unittest.main()
