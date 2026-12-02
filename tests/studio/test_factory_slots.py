import datetime
import unittest

from studio_lib.factory_slots import decision
from zoneinfo import ZoneInfo


class FactorySlotStatusTests(unittest.TestCase):
    def test_before_first_slot_does_not_claim_daily_target_is_covered(self):
        now = datetime.datetime(2026, 12, 1, 7, 35, tzinfo=datetime.timezone.utc)
        result = decision(now, [], [], active=False, pending=0, cap=None)
        self.assertEqual(result["due_slots"], 0)
        self.assertEqual(result["ready_today"], 0)
        self.assertFalse(result["should_build"])
        self.assertEqual(result["reason"], "Waiting for the next scheduled slot")

    def test_due_slot_with_no_unused_visuals_is_reported_as_a_hold(self):
        now = datetime.datetime(2026, 12, 1, 11, 12, tzinfo=datetime.timezone.utc)
        result = decision(now, [], [], active=False, pending=0, cap=None)
        self.assertEqual(result["due_slots"], 1)
        self.assertEqual(result["ready_today"], 0)
        self.assertFalse(result["should_build"])
        self.assertEqual(result["reason"], "No unused supported visuals remain")

    def test_remaining_due_slot_builds_when_a_new_visual_is_available(self):
        now = datetime.datetime(2026, 12, 1, 18, 0, tzinfo=datetime.timezone.utc)
        videos = [{"tag": "ce-20261201-0800"}]
        result = decision(now, videos, [("new_component", None)], active=False, pending=0, cap=None)
        self.assertEqual(result["due_slots"], 2)
        self.assertEqual(result["ready_today"], 1)
        self.assertTrue(result["should_build"])
        self.assertEqual(result["reason"], "A due generation slot needs a fresh video")

    def test_only_reports_due_slots_covered_not_the_full_daily_target(self):
        now = datetime.datetime(2026, 12, 1, 18, 0, tzinfo=datetime.timezone.utc)
        videos = [{"tag": "ce-20261201-0800"}, {"tag": "ce-20261201-1400"}]
        result = decision(now, videos, [], active=False, pending=0, cap=None)
        self.assertEqual(result["due_slots"], 2)
        self.assertEqual(result["ready_today"], 2)
        self.assertFalse(result["should_build"])
        self.assertEqual(result["reason"], "All currently due slots have output")

    def test_reports_daily_target_when_three_outputs_exist(self):
        now = datetime.datetime(2026, 12, 1, 18, 0, tzinfo=datetime.timezone.utc)
        videos = [{"tag": "ce-20261201-0800"}, {"tag": "ce-20261201-1400"}, {"tag": "ce-20261201-1700"}]
        result = decision(now, videos, [], active=False, pending=0, cap=None)
        self.assertEqual(result["ready_today"], 3)
        self.assertEqual(result["reason"], "Daily target reached")


if __name__ == "__main__":
    unittest.main()
