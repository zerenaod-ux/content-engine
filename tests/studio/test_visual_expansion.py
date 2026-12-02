import unittest
from unittest.mock import patch

from studio_lib.factory_slots import available_visuals, decision
from studio_lib.production import expand_visual_pairs


class AutomaticVisualExpansionTests(unittest.TestCase):
    def test_candidate_idea_already_in_history_is_skipped(self):
        from tempfile import TemporaryDirectory
        from studio_lib.machine_writer import pick_idea
        with TemporaryDirectory() as root:
            rows=[{"topic":"How a retractable ballpoint pen works","state":"created"}]
            self.assertEqual(pick_idea(specs_dir=root,rows=rows),"garage door torsion spring")

    def test_factory_admits_a_slot_when_a_validatable_visual_can_be_built(self):
        with patch("studio_lib.factory_slots.novelty.available_pairs", return_value=[]), patch(
            "studio_lib.machine_writer.pick_idea", return_value="retractable ballpoint pen"
        ):
            available = available_visuals({}, [], owner=None)

        status = decision(
            __import__("datetime").datetime(2026, 12, 1, 18, 0, tzinfo=__import__("datetime").timezone.utc),
            [],
            available,
            active=False,
            pending=0,
            cap=None,
        )
        self.assertEqual(available, [("_automatic_machine_writer", "retractable ballpoint pen")])
        self.assertTrue(status["should_build"])

    def test_factory_still_holds_when_no_unused_or_new_visual_candidate_exists(self):
        with patch("studio_lib.factory_slots.novelty.available_pairs", return_value=[]), patch(
            "studio_lib.machine_writer.pick_idea", return_value=None
        ):
            available = available_visuals({}, [], owner=None)

        status = decision(
            __import__("datetime").datetime(2026, 12, 1, 18, 0, tzinfo=__import__("datetime").timezone.utc),
            [],
            available,
            active=False,
            pending=0,
            cap=None,
        )
        self.assertFalse(status["should_build"])
        self.assertEqual(status["reason"], "No unused supported visuals remain")

    def test_empty_catalog_uses_only_a_sandbox_validated_machine_writer_result(self):
        spec = {"key": "mw_test_component", "code": "validated-in-isolated-sandbox"}
        with patch("studio_lib.machine_writer.auto", return_value=spec) as build, patch(
            "studio_lib.machine_spec.install", return_value="mw_test_component"
        ) as install:
            result = expand_visual_pairs([])

        self.assertEqual(result, [("mw_test_component", None)])
        build.assert_called_once_with(rows=None)
        self.assertIs(install.call_args.args[0], spec)

    def test_existing_unspent_visuals_do_not_trigger_new_machine_generation(self):
        existing = [("wind_turbine", None)]
        with patch("studio_lib.machine_writer.auto") as build:
            self.assertIs(expand_visual_pairs(existing), existing)
        build.assert_not_called()


if __name__ == "__main__":
    unittest.main()
