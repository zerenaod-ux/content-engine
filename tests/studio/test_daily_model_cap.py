"""2026-12-09: a Groq per-model daily cap must move to the next Groq model, not cool down all of Groq.
On Dec 9 every How It Ticks build failed on 'tokens per day (TPD)' for openai/gpt-oss-120b while the other Groq
models still had their own daily allowance."""
import io
import json
import urllib.error

import pytest

from studio_lib import providers


def http429(msg, retry_after="455"):
    body = json.dumps({"error": {"message": msg}}).encode()
    return urllib.error.HTTPError("u", 429, "Too Many", {"Retry-After": retry_after}, io.BytesIO(body))


TPD = ("Rate limit reached for model `openai/gpt-oss-120b` in organization `org_x` service tier `on_demand` "
       "on tokens per day (TPD): Limit 200000, Used 199992, Requested 1365.")


def test_daily_cap_detection():
    assert providers.daily_model_cap(TPD)
    assert providers.daily_model_cap("requests per day (RPD)")
    assert not providers.daily_model_cap("Rate limit reached on tokens per minute (TPM)")
    assert not providers.daily_model_cap("")


def test_daily_cap_moves_to_next_model_on_same_service(tmp_path, monkeypatch):
    monkeypatch.setenv("CE_METRICS_PATH", str(tmp_path / "metrics.json"))
    for env in ("GEMINI_API_KEY", "CEREBRAS_API_KEY", "OPENROUTER_API_KEY", "MISTRAL_API_KEY", "GITHUB_MODELS_TOKEN"):
        monkeypatch.delenv(env, raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    providers._UNAVAILABLE.clear()
    monkeypatch.setattr(providers, "KEYLESS", [])
    monkeypatch.setattr(providers, "cooling_down", lambda host: False)
    cooled = []
    monkeypatch.setattr(providers, "remember_cooldown", lambda host, at: cooled.append(host))
    monkeypatch.setattr(providers.llm, "_models", lambda env, base, prefs, key: ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"])
    asked = []

    def fake_req(url, key, body):
        asked.append(body["model"])
        if body["model"] == "openai/gpt-oss-120b":
            # llm._req also records a whole-service limit before raising, as it does in production
            p = tmp_path / "metrics.json"
            m = json.loads(p.read_text()) if p.exists() else {}
            m.setdefault("rate_limits", {})["api.groq.com"] = {"retry_at": 9e18, "retry_after": "455"}
            p.write_text(json.dumps(m))
            raise http429(TPD)
        return {"choices": [{"message": {"content": "{\"ok\": true}"}}]}

    monkeypatch.setattr(providers.llm, "_req", fake_req)
    import contextlib
    monkeypatch.setattr(providers, "lease", lambda name: contextlib.nullcontext())
    assert providers._call_once("s", "p") == {"ok": True}
    assert asked == ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]
    assert cooled == []  # no whole-service cooldown for a single model's daily cap
    ledger = json.loads((tmp_path / "metrics.json").read_text())
    assert ["https://api.groq.com/openai/v1", "openai/gpt-oss-120b"] in ledger["exhausted_models"]
    assert "api.groq.com" not in ledger.get("rate_limits", {})
    providers._UNAVAILABLE.clear()
