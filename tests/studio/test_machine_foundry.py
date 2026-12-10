import datetime
import unittest
from unittest.mock import patch

from studio_lib import machine_foundry, machine_ideas, machine_writer

NOW = datetime.datetime(2026, 12, 9, tzinfo=datetime.timezone.utc)


def ago(days):
    return (NOW - datetime.timedelta(days=days)).isoformat()


class IdeaRestTests(unittest.TestCase):
    def test_bank_is_large_and_unique(self):
        ideas = machine_ideas.all_ideas()
        self.assertGreaterEqual(len(ideas), 150)
        self.assertEqual(len(ideas), len(set(ideas)))

    def test_recent_failure_rests_and_old_failure_returns(self):
        rows = [{"idea": "salad spinner", "at": ago(1)}, {"idea": "garlic press", "at": ago(5)}]
        resting = machine_ideas.resting(rows, now=NOW)
        self.assertNotIn("salad spinner", machine_ideas.resting([{"idea": "salad spinner", "at": ago(1), "prompt_version": "old"}], now=NOW, version="new"))
        self.assertIn("salad spinner", resting)
        self.assertNotIn("garlic press", resting)

    def test_three_failures_retire_an_idea(self):
        rows = [{"idea": "garlic press", "at": ago(d)} for d in (30, 20, 10)]
        self.assertIn("garlic press", machine_ideas.resting(rows, now=NOW))

    def test_old_prompt_failures_do_not_rest_an_idea(self):
        rows = [{"idea": "mechanical pencil", "prompt_version": "production-preflight-v2"}]
        self.assertNotIn("mechanical pencil", machine_ideas.resting(rows, now=NOW, version="foundry-v3"))

    def test_ai_ideas_that_name_an_existing_machine_are_dropped(self):
        ask = lambda prompt: {"ideas": ["Stapler with long arm", "sliding gate latch", "sliding gate latch", "x"]}
        out = machine_ideas.propose(ask, {"stapler": r"\bstapler"}, known=set())
        self.assertEqual(out, ["sliding gate latch"])


class ImportFixTests(unittest.TestCase):
    def test_missing_helper_imports_are_added(self):
        code = "def state(t,tl):\n return {'x':np.sin(t)+math.pi}\ndef draw(s,t,tl,hidden=()):\n P.disc(s)\n"
        fixed = machine_writer.normalize_generated_code(code)
        self.assertIn("import math\n", fixed)
        self.assertIn("import numpy as np\n", fixed)
        self.assertIn("from studio_lib import parts_rich as P\n", fixed)

    def test_local_names_are_not_mistaken_for_missing_imports(self):
        code = "def draw(s,t,tl,hidden=()):\n P=1\n return P\n"
        self.assertEqual(machine_writer.normalize_generated_code(code), code)


class FoundryRunTests(unittest.TestCase):
    def run_foundry(self, stock, ideas, write, target=3):
        picks = iter(ideas)
        saved = []
        with patch.object(machine_foundry, "ready_machines", return_value=["m"] * stock), patch.object(
            machine_writer, "_read_rejected_ideas", return_value=set()
        ), patch.object(machine_writer, "pick_idea", side_effect=lambda **k: next(picks, None)), patch.object(
            machine_writer, "_remember_rejected_idea"
        ) as remember, patch.object(machine_foundry, "_more_ideas", return_value=0):
            report = machine_foundry.run(target=target, budget=999, write=write, save=lambda s: saved.append(s) or "p", judge=None)
        return report, saved, remember

    def test_full_stock_makes_nothing(self):
        write = unittest.mock.Mock()
        report, saved, _ = self.run_foundry(3, ["a"], write)
        write.assert_not_called()
        self.assertEqual(report["made"], [])

    def test_fills_stock_and_rests_failed_ideas(self):
        def write(idea, **k):
            if idea == "bad":
                raise machine_writer.WriterError("parts not visible")
            return {"key": "mw_" + idea, "writer_tries": 2}

        report, saved, remember = self.run_foundry(1, ["bad", "good", "fine", "extra"], write)
        self.assertEqual([m["idea"] for m in report["made"]], ["good", "fine"])
        self.assertEqual(report["stock"], 3)
        remember.assert_called_once_with("bad", "parts not visible")

    def test_service_outage_stops_the_run_without_resting_the_idea(self):
        def write(idea, **k):
            raise RuntimeError("all providers cooling down")

        report, saved, remember = self.run_foundry(0, ["a", "b"], write)
        self.assertEqual(len(report["failed"]), 1)
        remember.assert_not_called()

    def test_runs_out_of_ideas_cleanly(self):
        report, saved, _ = self.run_foundry(0, [], unittest.mock.Mock())
        self.assertEqual(report["made"], [])


if __name__ == "__main__":
    unittest.main()


class SetupErrorTests(unittest.TestCase):
    def test_missing_package_stops_at_once_and_is_not_blamed_on_the_idea(self):
        calls = []
        def ask(prompt):
            calls.append(1)
            return {"code": "x"}
        with patch.object(machine_writer, "check_code"), patch.object(
            machine_writer, "run_sandbox", side_effect=machine_writer.WriterError("ModuleNotFoundError: No module named 'edge_tts'")
        ):
            with self.assertRaises(RuntimeError):
                machine_writer.write("salad spinner", ask=ask, max_tries=5)
        self.assertEqual(len(calls), 1)


class BeautyJudgeTests(unittest.TestCase):
    def test_low_look_is_sent_back_as_feedback_and_good_look_is_kept(self):
        import tempfile, os
        from studio_lib import beauty_judge
        verdicts = iter([{"pass": False, "looks_like": 3, "beauty": 6, "problems": ["looks like a bar"]},
                         {"pass": True, "looks_like": 8, "beauty": 8, "problems": []}])
        prompts = []
        def ask(prompt):
            prompts.append(prompt)
            return {"code": "x"}
        with patch.object(machine_writer, "check_code"), patch.object(machine_writer, "run_sandbox", return_value={"key": "mw_salad_spinner"}):
            spec = machine_writer.write("salad spinner", ask=ask, max_tries=3, judge=lambda idea, sheet: next(verdicts))
        self.assertEqual(spec["beauty_judge"]["looks_like"], 8)
        self.assertIn("looks like a bar", prompts[1])

    def test_judge_needs_both_scores(self):
        from studio_lib import beauty_judge
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".jpg") as f:
            ok = beauty_judge.judge("salad spinner", f.name, ask=lambda p, b: {"looks_like": 9, "beauty": 6, "problems": []})
            self.assertFalse(ok["pass"])
            with self.assertRaises(RuntimeError):
                beauty_judge.judge("salad spinner", f.name, ask=lambda p, b: {"problems": []})


class VisionJudgeModelTests(unittest.TestCase):
    def test_listed_models_come_first_without_repeats(self):
        from studio_lib import beauty_judge
        models = beauty_judge.candidate_models(listed=["gemini-3-flash", "gemini-flash-latest"])
        self.assertEqual(models[0], "gemini-3-flash")
        self.assertEqual(len(models), len(set(models)))
        self.assertIn("gemini-2.5-flash", models)

    def test_busy_model_gets_a_second_try_and_old_names_are_skipped(self):
        from studio_lib import beauty_judge
        calls = []
        def ask(text, image, model, timeout):
            calls.append(model)
            if model == "old":
                raise RuntimeError("HTTP Error 404: Not Found")
            if calls.count(model) == 1:
                raise RuntimeError("HTTP Error 503: Service Unavailable")
            return {"looks_like": 8, "beauty": 8}
        answer = beauty_judge.ask_gemini("t", b"x", ask=ask, models=["old", "live"], sleep=lambda s: None)
        self.assertEqual(answer["beauty"], 8)
        self.assertEqual(calls, ["old", "live", "live"])

    def test_error_names_every_model(self):
        from studio_lib import beauty_judge
        def ask(text, image, model, timeout):
            raise RuntimeError("HTTP Error 404: Not Found" if model == "a" else "HTTP Error 503: busy")
        with self.assertRaises(RuntimeError) as e:
            beauty_judge.ask_gemini("t", b"x", ask=ask, models=["a", "b"], sleep=lambda s: None)
        self.assertIn("a: HTTP Error 404", str(e.exception))
        self.assertIn("b: HTTP Error 503", str(e.exception))


class SafeTitleTests(unittest.TestCase):
    def test_fallback_title_uses_the_machine_name_and_passes_the_title_rules(self):
        from studio_lib import director, machine_spec
        machine_spec.ensure_loaded()
        r = director.safe_title({"mechanism": "planetary_gears", "title": "How a car gearbox works", "beats": []})
        self.assertEqual(r["title"], "How a Planetary Gear Set Works")
        self.assertFalse([e for e in director.validate(r) if e.startswith("title")])
        self.assertIsNone(director.safe_title({"mechanism": "nope", "title": "x"}))
