"""Full one-minute Doodles test with movement (owner 2026-12-12): same Leo and Mia, moving, with their voices and talking mouths.
Voices: Qwen3-TTS (same model and speakers as the channel, here on CPU). Movement: free Wan 2.2 image-to-video Space (scene_lib/hf_motion.py),
every shot starts from the approved Leo and Mia picture so the look never drifts. Mouths: the channel's own fastlip, re-found on every frame.
Usage: python make.py <shelfmade-dashboard checkout>"""
import json, os, subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
HERE = Path(__file__).resolve().parent; SM = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(SM / 'doodles_engine'))
from scene_lib.hf_motion import animate
import voices as V, fastlip, cv2
REF = SM / 'data/production/reference-v1/Opening-frame.png'
OUT = HERE / 'out'; OUT.mkdir(exist_ok=True); RES = HERE / 'result'; RES.mkdir(exist_ok=True)
ST = json.loads((HERE / 'story.json').read_text()); SR = V.SR
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
# 1) voices
import torch
from qwen_tts import Qwen3TTSModel
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice', device_map='cpu', dtype=torch.float32)
try: avail = [x.lower() for x in m.get_supported_speakers()]
except Exception: avail = []
def pick(pref):
    for p in pref:
        if not avail or p.lower() in avail: return p
    return pref[0]
SPK = {'leo': pick(['Ryan', 'Aiden', 'Eric']), 'mia': pick(['Vivian', 'Serena'])}; log('voices', SPK)
for si, sh in enumerate(ST['shots']):
    for li, (who, feel, text) in enumerate(sh['lines']):
        p = OUT / f'line_{si:02d}_{li:02d}.wav'
        if p.is_file(): continue
        w, sr = m.generate_custom_voice(text=text, language='English', speaker=SPK[who], instruct=V.BASE[who] + V.FEEL.get(feel, V.FEEL['warm']))
        a = np.array(w[0], dtype='float32').reshape(-1)
        if int(sr) != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a).astype('float32')
        a = a * (0.9 / max(1e-3, float(np.abs(a).max())))
        sf.write(p, a, SR); log('voice', p.name, round(len(a) / SR, 2))
del m
# 2) timing
GAP, TAIL = 0.18, 0.35; t = 0.25; plan = []
for si, sh in enumerate(ST['shots']):
    s0 = t; lines = []
    for li, (who, feel, text) in enumerate(sh['lines']):
        a, _ = sf.read(OUT / f'line_{si:02d}_{li:02d}.wav', dtype='float32'); lines.append({'who': who, 'start': t, 'a': a}); t += len(a) / SR + GAP
    t += TAIL - GAP; plan.append({'start': s0, 'end': t, 'lines': lines})
TOTAL = t + 0.4; log('total seconds', round(TOTAL, 1))
# 3) movement clips
NEG = 'static, frozen, still image, blurry, deformed face, face changes, different person, extra fingers, extra limbs, morphing, new room, scene change, text, watermark, open mouth, talking, teeth'
for si, sh in enumerate(ST['shots']):
    c = OUT / f'motion_{si:02d}.mp4'
    if c.is_file(): continue
    d = plan[si]['end'] - plan[si]['start']
    prompt = ('Pixar style 3D cartoon animation, the same room and the same two characters. ' + sh['act'] +
              '. Big lively cartoon body acting, both stay large and fully visible with faces toward the camera, mouths closed, the camera holds still.')
    r = animate(str(REF), prompt, str(c), log=log, seconds=round(min(5.0, max(3.0, d)), 1), raw=True, neg=NEG)
    log('clip', si, 'OK' if r else 'FAILED')
# 4) frames: clip time-fitted to the shot, mouths drawn per frame for whoever speaks
W, H, FPS = 720, 1280, 24
def frames(path):
    cap = cv2.VideoCapture(str(path)); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr
still = cv2.cvtColor(cv2.imread(str(REF)), cv2.COLOR_BGR2RGB)
def fit(rgb):
    h, w = rgb.shape[:2]; s = max(W / w, H / h); r = cv2.resize(rgb, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_CUBIC)
    y = (r.shape[0] - H) // 2; x = (r.shape[1] - W) // 2; return r[y:y + H, x:x + W]
def env(a):
    hop = SR // 50; n = len(a) // hop; e = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]) if n else np.zeros(1)
    return e / max(1e-4, np.percentile(e, 95))
for sh in plan:
    for ln in sh['lines']: ln['env'] = env(ln['a']); ln['end'] = ln['start'] + len(ln['a']) / SR
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', str(OUT / 'silent.mp4')], stdin=subprocess.PIPE)
geo_s = {}; mo = {'leo': 0.0, 'mia': 0.0}; moving = 0
for si, sh in enumerate(plan):
    c = OUT / f'motion_{si:02d}.mp4'; fr = frames(c) if c.is_file() else []
    moving += bool(fr); last = si == len(plan) - 1
    end = TOTAL if last else sh['end']; n = int(round((end - sh['start']) * FPS)); geo_s.clear()
    for k in range(n):
        tt = sh['start'] + k / FPS
        src = fit(fr[min(len(fr) - 1, int(k * len(fr) / max(1, n)))] if fr else still)   # stretch the clip over the whole shot
        active = next((ln for ln in sh['lines'] if ln['start'] - .02 <= tt <= ln['end'] + .05), None)
        for who in ('leo', 'mia'):
            if active and active['who'] == who:
                i = int((tt - active['start']) * 50); raw = float(active['env'][i]) if 0 <= i < len(active['env']) else 0.0
                mo[who] += (min(1.0, raw) - mo[who]) * (0.7 if raw > mo[who] else 0.4)
            else: mo[who] *= 0.6
            o = max(0.0, min(1.0, (mo[who] - 0.12) / 0.5)); o = o * o * (3 - 2 * o)
            if o < 0.03: continue
            f = fastlip.pick(fastlip.detect(src), who, W)
            if not f: continue
            g = fastlip.mouth_geom(f); p = geo_s.get(who)
            if p: g = {kk: p[kk] * .5 + g[kk] * .5 for kk in g}   # steady the mouth between frames
            geo_s[who] = g; src = fastlip.apply(src, g, o)
        ff.stdin.write(np.ascontiguousarray(src).tobytes())
ff.stdin.close(); ff.wait()
mix = np.zeros(int(TOTAL * SR) + SR, dtype='float32')
for sh in plan:
    for ln in sh['lines']: s = int(ln['start'] * SR); mix[s:s + len(ln['a'])] += ln['a']
sf.write(OUT / 'voice.wav', mix * 0.95, SR)
final = RES / 'doodles-moving-full-test.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'silent.mp4'), '-i', str(OUT / 'voice.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', str(final)], check=True)
log('DONE', final, round(TOTAL, 1), 's, moving shots', moving, 'of', len(plan))
