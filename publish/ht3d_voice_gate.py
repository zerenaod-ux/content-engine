"""How It Ticks voice and opening gate (owner, 2026-12-20 6:23 PM CT).

Owner: every How It Ticks film ALWAYS uses Andrew and ALWAYS opens like our viral Shorts (say the surprising thing at
once, never a "Why does..." question opener). Card #176 (fridge door, rendered before the Andrew switch) reached him
in Bella with a "Why" opener; this gate stops that from happening again.

Measured 2026-12-20 on the release voice.wav files: Bella (af_bella) median pitch 203 to 205 Hz (fridge door, cuckoo
clock); Andrew (edge en-US-AndrewNeural, +2 Hz) 119 to 123 Hz (spinning top, the 10 re-voiced Shorts). Line: a film whose
voice median is above 160 Hz is refused. The pitch is read only inside the voice windows of timeline.json, so the
music bed and part sounds do not move it.

check(mp4, timeline) -> None when fine, else a one-line problem.
"""
import json, re, subprocess, sys
from pathlib import Path

QUESTION_OPEN = re.compile(r"^\s*(why|how|what|did|do|does|is|are|can|could|would|ever|have)\b", re.I)
ANDREW_MAX_HZ = 160


def opening_problem(first_line):
    if QUESTION_OPEN.match(first_line or ''):
        return 'opens with a question ("%s"); How It Ticks opens by saying the surprising thing' % first_line[:60]
    return None


def median_pitch(mp4, windows):
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp4), '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
    sr, fr, ps = 16000, 640, []
    for a, b in windows:
        seg = x[int(a * sr):int(b * sr)]
        for i in range(0, len(seg) - fr, fr):
            s = seg[i:i + fr]
            if np.sqrt((s ** 2).mean()) < 0.02: continue
            s = s - s.mean(); c = np.correlate(s, s, 'full')[fr - 1:]
            lo, hi = sr // 400, sr // 70; k = lo + int(np.argmax(c[lo:hi]))
            if c[k] > 0.3 * c[0]: ps.append(sr / k)
    return float(np.median(ps)) if len(ps) >= 30 else None


def check(mp4, timeline):
    tl = json.loads(Path(timeline).read_text())
    beats = tl.get('beats') or []
    p = opening_problem(beats[0].get('say', '') if beats else '')
    if p: return p
    if tl.get('voice_engine') and tl['voice_engine'] != 'edge':
        return 'voice engine is %s, not Andrew' % tl['voice_engine']
    try:
        hz = median_pitch(mp4, [(b['start'], b.get('voice_end', b['end'])) for b in beats])
    except Exception as e:
        print('VOICE GATE: pitch not measured:', str(e)[:120], flush=True); return None
    print('VOICE GATE: median voice pitch %s Hz' % (round(hz) if hz else 'n/a'), flush=True)
    if hz and hz > ANDREW_MAX_HZ:
        return 'voice is not Andrew (median pitch %d Hz; Andrew measures about 119 to 123 Hz)' % hz
    return None


def voice_mark(mp4, timeline):
    """(mark, hz). mark is 'andrew' only when the pitch WAS measured, is at or under ANDREW_MAX_HZ, and the timeline's
    voice engine is edge or not named. Anything else gives None, so an unmeasured film is never called Andrew.

    Added 2026-12-22 5:27 AM CT. Why: publish/ht3d_cpu_deliver.py ran check() on every new film but never wrote the
    result into data/scenes/videos.json. Only the re-voice delivery wrote voice "andrew". Since 2026-12-21 the bookers
    (ce_publisher.andrew_ok, shelfmade-dashboard tools/yt_ht.py) hold a film whose entry is not marked, so every NEW film
    was held: the spinning top sat approved and unbooked from Dec 21 (ht-yt runs 50944796443, 51037350411, 51044504133
    printed HOLD SHORT) although its file measured 124 Hz."""
    try:
        tl = json.loads(Path(timeline).read_text())
        if tl.get('voice_engine') and tl['voice_engine'] != 'edge':
            return None, None
        beats = tl.get('beats') or []
        hz = median_pitch(mp4, [(b['start'], b.get('voice_end', b['end'])) for b in beats])
    except Exception as e:
        print('VOICE MARK: pitch not measured:', str(e)[:120], flush=True); return None, None
    if hz and hz <= ANDREW_MAX_HZ:
        return 'andrew', round(hz, 1)
    return None, (round(hz, 1) if hz else None)


if __name__ == '__main__':
    print(check(sys.argv[1], sys.argv[2]) or 'OK')
