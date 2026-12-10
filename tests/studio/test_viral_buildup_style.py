"""vidIQ study 2026-12-10: build-up Shorts ("How Two Simple Wheels Become a Gearbox") went viral on small channels. The writer is offered that style."""
import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


class BuildUpStyle(unittest.TestCase):
    def test_hook_rotation_includes_build_up(self):
        from studio_lib import variety
        self.assertTrue(any(h.startswith('build it up') for h in variety.HOOKS))
        styles = {variety.hook_style([{'mechanism': 'x'}] * n) for n in range(len(variety.HOOKS))}
        self.assertEqual(len(styles), len(variety.HOOKS))

    def test_title_prompt_offers_becomes_style(self):
        src = (ROOT / 'studio_lib/director.py').read_text()
        self.assertIn('How Two Simple Wheels Become a Gearbox', src)
        self.assertIn('only when it is true for this machine', src)


if __name__ == '__main__':
    unittest.main()
