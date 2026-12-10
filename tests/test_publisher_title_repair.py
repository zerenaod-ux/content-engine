"""The publisher repairs a missing emoji instead of skipping an approved video forever (Bascule Drawbridge, 2026-12-10)."""
import os, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('BUFFER_TOKEN', '')
import ce_publisher as P


class TitleRepair(unittest.TestCase):
    def test_missing_emoji_is_added_and_passes(self):
        t = P.repair_title('Why a Bascule Drawbridge Lifts for Ships')
        self.assertTrue(P.title_ok(t))
        self.assertTrue(t.startswith('Why a Bascule Drawbridge Lifts for Ships'))

    def test_good_title_is_unchanged(self):
        self.assertEqual(P.repair_title('How Wind Powers Home ⚡'), 'How Wind Powers Home ⚡')

    def test_wrong_shape_still_fails(self):
        self.assertFalse(P.title_ok(P.repair_title('This machine is very cool and you should watch it now')))


if __name__ == '__main__':
    unittest.main()
