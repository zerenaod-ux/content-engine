"""2026-12-09: a stocked machine that fails the production picture check is switched off before a build picks it
(Dec 9: 'clothespin' failed inside a real build with 110 shades and 13% fill)."""
import json
from pathlib import Path

from studio_lib import machine_foundry


def test_audit_switches_off_only_failing_unchecked_machines(tmp_path, monkeypatch):
    m = tmp_path / "machines"; m.mkdir()
    (m / "weak.json").write_text(json.dumps({"key": "weak"}))
    (m / "good.json").write_text(json.dumps({"key": "good"}))
    (m / "proven.json").write_text(json.dumps({"key": "proven", "picture_check": {"score": 9}}))
    monkeypatch.setattr(machine_foundry, "ROOT", tmp_path)
    seen = []

    def check(key):
        seen.append(key)
        return (key != "weak", "too few facets/shades" if key == "weak" else "")

    off = machine_foundry.audit_stock(check=check, keys=["weak", "good", "proven"])
    assert off == ["weak"] and "proven" not in seen  # a machine that already passed is not re-checked
    weak = json.loads((m / "weak.json").read_text())
    assert weak["production_enabled"] is False and "facets" in weak["picture_audit"]["reason"]
    good = json.loads((m / "good.json").read_text())
    assert good["picture_audit"]["ok"] and "production_enabled" not in good
    # second run: nothing is checked again
    seen.clear(); machine_foundry.audit_stock(check=check, keys=["weak", "good"]); assert seen == []


def test_clothespin_is_out_of_production():
    spec = json.loads(Path("machines/clothespin.json").read_text())
    assert spec["production_enabled"] is False
