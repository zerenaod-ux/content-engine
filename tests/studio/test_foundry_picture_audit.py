"""2026-12-09: a stocked machine that fails the production picture check is switched off before a build picks it
(Dec 9: 'clothespin' failed inside a real build with 110 shades and 13% fill)."""
import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

from studio_lib import machine_foundry


class PictureAuditTests(unittest.TestCase):
    def test_audit_switches_off_only_failing_unchecked_machines(self):
        with tempfile.TemporaryDirectory() as d:
            m = Path(d) / "machines"; m.mkdir()
            (m / "weak.json").write_text(json.dumps({"key": "weak"}))
            (m / "good.json").write_text(json.dumps({"key": "good"}))
            (m / "proven.json").write_text(json.dumps({"key": "proven", "picture_check": {"score": 9}}))
            seen = []

            def check(key):
                seen.append(key)
                return (key != "weak", "too few facets/shades" if key == "weak" else "")

            with patch.object(machine_foundry, "ROOT", Path(d)):
                off = machine_foundry.audit_stock(check=check, keys=["weak", "good", "proven"])
                self.assertEqual(off, ["weak"]); self.assertNotIn("proven", seen)
                weak = json.loads((m / "weak.json").read_text())
                self.assertIs(weak["production_enabled"], False); self.assertIn("facets", weak["picture_audit"]["reason"])
                good = json.loads((m / "good.json").read_text())
                self.assertTrue(good["picture_audit"]["ok"]); self.assertNotIn("production_enabled", good)
                seen.clear(); machine_foundry.audit_stock(check=check, keys=["weak", "good"]); self.assertEqual(seen, [])

    def test_clothespin_is_out_of_production(self):
        spec = json.loads(Path("machines/clothespin.json").read_text())
        self.assertIs(spec["production_enabled"], False)


if __name__ == "__main__":
    unittest.main()
