"""2026-12-09: a Groq per-model daily cap must move to the next Groq model, not cool down all of Groq.
On Dec 9 every How It Ticks build failed on 'tokens per day (TPD)' for openai/gpt-oss-120b while the other Groq
models still had their own daily allowance."""
import contextlib, io, json, os, tempfile, unittest, urllib.error
from pathlib import Path
from unittest.mock import patch

from studio_lib import providers

TPD = ("Rate limit reached for model `openai/gpt-oss-120b` in organization `org_x` service tier `on_demand` "
       "on tokens per day (TPD): Limit 200000, Used 199992, Requested 1365.")


def http429(msg):
    body = json.dumps({"error": {"message": msg}}).encode()
    return urllib.error.HTTPError("u", 429, "Too Many", {"Retry-After": "455"}, io.BytesIO(body))


class DailyModelCapTests(unittest.TestCase):
    def test_daily_cap_detection(self):
        self.assertTrue(providers.daily_model_cap(TPD))
        self.assertTrue(providers.daily_model_cap("requests per day (RPD)"))
        self.assertFalse(providers.daily_model_cap("Rate limit reached on tokens per minute (TPM)"))
        self.assertFalse(providers.daily_model_cap(""))

    def test_daily_cap_moves_to_next_model_on_same_service(self):
        with tempfile.TemporaryDirectory() as d:
            metrics = Path(d) / "metrics.json"
            env = {k: v for k, v in os.environ.items() if k not in (
                "GEMINI_API_KEY", "CEREBRAS_API_KEY", "OPENROUTER_API_KEY", "MISTRAL_API_KEY", "GITHUB_MODELS_TOKEN")}
            env.update({"CE_METRICS_PATH": str(metrics), "GROQ_API_KEY": "gsk_test"})
            asked, cooled = [], []

            def fake_req(url, key, body):
                asked.append(body["model"])
                if body["model"] == "openai/gpt-oss-120b":
                    m = json.loads(metrics.read_text()) if metrics.exists() else {}
                    m.setdefault("rate_limits", {})["api.groq.com"] = {"retry_at": 9e18, "retry_after": "455"}
                    metrics.write_text(json.dumps(m))   # llm._req records a whole-service limit, as in production
                    raise http429(TPD)
                return {"choices": [{"message": {"content": "{\"ok\": true}"}}]}

            providers._UNAVAILABLE.clear()
            with patch.dict(os.environ, env, clear=True), \
                 patch.object(providers, "KEYLESS", []), \
                 patch.object(providers, "cooling_down", lambda host: False), \
                 patch.object(providers, "remember_cooldown", lambda host, at: cooled.append(host)), \
                 patch.object(providers, "lease", lambda name: contextlib.nullcontext()), \
                 patch.object(providers.llm, "_models", lambda e, b, p, k: ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]), \
                 patch.object(providers.llm, "_req", fake_req):
                self.assertEqual(providers._call_once("s", "p"), {"ok": True})
            providers._UNAVAILABLE.clear()
            self.assertEqual(asked, ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"])
            self.assertEqual(cooled, [])   # no whole-service cooldown for one model's daily cap
            ledger = json.loads(metrics.read_text())
            self.assertIn(["https://api.groq.com/openai/v1", "openai/gpt-oss-120b"], ledger["exhausted_models"])
            self.assertNotIn("api.groq.com", ledger.get("rate_limits", {}))


if __name__ == "__main__":
    unittest.main()
