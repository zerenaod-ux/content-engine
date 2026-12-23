"""full_videos_to_review.api: token sent when given, waits and retries on a rate limit (offline, writes nothing)."""
import io, json, sys, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import full_videos_to_review as F


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def test_retries_rate_limit_then_succeeds(monkeypatch):
    calls, waits = [], []
    def fake(req, timeout=60):
        calls.append(req.headers.get("Authorization"))
        if len(calls) < 3: raise urllib.error.HTTPError(req.full_url, 403, "rate limit exceeded", {}, None)
        return Resp(json.dumps([{"tag_name": "x"}]).encode())
    monkeypatch.setattr(F.urllib.request, "urlopen", fake)
    monkeypatch.setenv("GITHUB_TOKEN", "t0k")
    assert F.api("releases", sleep=waits.append) == [{"tag_name": "x"}]
    assert waits == [30, 60] and calls == ["Bearer t0k"] * 3


def test_other_errors_raise_at_once(monkeypatch):
    def fake(req, timeout=60): raise urllib.error.HTTPError(req.full_url, 404, "nf", {}, None)
    monkeypatch.setattr(F.urllib.request, "urlopen", fake)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    waits = []
    try: F.api("releases", sleep=waits.append); assert False
    except urllib.error.HTTPError as e: assert e.code == 404 and waits == []
