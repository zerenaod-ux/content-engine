import datetime
import unittest
from unittest.mock import patch

from studio_lib.factory_slots import available_visuals, decision
from studio_lib.production import NoMachineReady, expand_visual_pairs

EVENING = datetime.datetime(2026, 12, 1, 18, 0, tzinfo=datetime.timezone.utc)


class AutomaticVisualExpansionTests(unittest.TestCase):
    def test_candidate_idea_already_in_history_is_skipped(self):
        from tempfile import TemporaryDirectory
        from studio_lib.machine_writer import pick_idea
        with TemporaryDirectory() as root:
            rows = [{"topic": "How a retractable ballpoint pen works", "state": "created"}]
            ideas = ["retractable ballpoint pen", "mechanical pencil"]
            self.assertEqual(pick_idea(specs_dir=root, rows=rows, ideas=ideas), "mechanical pencil")

    def test_an_untried_idea_no_longer_counts_as_an_available_machine(self):
        # 2026-12-08: counting ideas made every build start, fail to invent a machine and retry.
        with patch("studio_lib.factory_slots.novelty.available_pairs", return_value=[]), patch(
            "studio_lib.machine_writer.pick_idea", return_value="retractable ballpoint pen"
        ):
            available = available_visuals({}, [], owner=None)
        status = decision(EVENING, [], available, active=False, pending=0, cap=None)
        self.assertEqual(available, [])
        self.assertFalse(status["should_build"])
        self.assertEqual(status["reason"], "No unused supported visuals remain")

    def test_stocked_machine_is_available(self):
        with patch("studio_lib.factory_slots.novelty.available_pairs", return_value=[("mw_salad_spinner", None)]):
            available = available_visuals({}, [], owner=None)
        self.assertTrue(decision(EVENING, [], available, active=False, pending=0, cap=None)["should_build"])

    def test_empty_stock_asks_the_foundry_and_stops_cleanly(self):
        with patch("studio_lib.machine_foundry.kick") as kick, patch("studio_lib.machine_writer.auto") as build:
            with self.assertRaises(NoMachineReady):
                expand_visual_pairs([])
        kick.assert_called_once()
        build.assert_not_called()

    def test_existing_unspent_visuals_do_not_trigger_new_machine_generation(self):
        existing = [("wind_turbine", None)]
        with patch("studio_lib.machine_foundry.kick") as kick:
            self.assertIs(expand_visual_pairs(existing), existing)
        kick.assert_not_called()


if __name__ == "__main__":
    unittest.main()


class WastedBuildTests(unittest.TestCase):
    def test_failed_build_without_video_gives_its_machine_back(self):
        from studio_lib import novelty
        failed = {"topic": "Why a Drum Brake Stops a Wheel", "mechanism": "drum_brake", "failed": True, "failure_cause": "free request/time budget exhausted"}
        made = dict(failed, failed=False, failure_cause="", state="created", media_sha256="abc")
        catalog = {"drum_brake": {}}
        self.assertEqual(novelty.available_pairs(catalog, [failed]), [("drum_brake", None)])
        self.assertEqual(novelty.available_pairs(catalog, [made]), [])
        self.assertTrue(novelty.wasted(failed))
        self.assertFalse(novelty.wasted(made))
