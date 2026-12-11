"""Authored plans (2026-12-11): scripts written ahead of time, so a build needs no AI call for the topic, the script, the edit or the fact check.

Why: every How It Ticks build asked the free AI for the topic, the eight narration lines, an editor pass and a fact check. On Dec 10-11
the free daily token cap (Groq 200,000 tokens) ran out and two of three overnight runs made nothing. An authored plan is written by hand
against the machine's own fact sheet (machines/<key>.json) and checked by the same validators (director.validate, story checks,
narration timing). Only the AI calls are skipped; every picture, motion, voice and audio check still runs.

File: data/scenes/authored-plans.json, a list of {"mechanism", "topic", "plan": {"title", "hook", "beats": [{"action", "say", "camera"}, x8]}}.
A plan is used once: the normal history and novelty checks stop the same machine from being picked again."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
FILE=ROOT/'data'/'scenes'/'authored-plans.json'
AUDITOR='authored plan: narration written and fact-checked by hand against the machine fact sheet; no AI call'

def load(path=None):
    p=Path(path) if path else FILE
    try:rows=json.loads(p.read_text())
    except (OSError,ValueError):return []
    return [r for r in rows if isinstance(r,dict) and isinstance(r.get('plan'),dict) and r.get('mechanism') and r.get('topic')]

def pick(pairs,rows=None):
    """First authored entry whose machine is still unused (pairs from novelty.available_pairs)."""
    free={k for k,s in pairs if s is None}
    for r in (load() if rows is None else rows):
        if r['mechanism'] in free:return r
    return None

def for_topic(topic,rows=None):
    for r in (load() if rows is None else rows):
        if r['topic']==topic:return r
    return None

def plan(entry):
    """The stored plan as the director expects it (policies set, cues normalised)."""
    from studio_lib import narration_timing
    from studio_lib.director import STORY_VERSION,normalize_narration
    p=json.loads(json.dumps(entry['plan']));p['mechanism']=entry['mechanism']
    p['motion_policy']=narration_timing.VERSION;p['story_policy']=STORY_VERSION;p['authored']=True
    return narration_timing.normalize_cues(normalize_narration(p))

def write_audit(out):
    (Path(out)/'narration-critique.json').write_text(json.dumps({'errors':[],'auditor':AUDITOR},indent=2))
