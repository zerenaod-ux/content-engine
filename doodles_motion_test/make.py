"""Doodles motion test (owner 2026-12-12: keep Leo and Mia exactly as they look, but make them MOVE).
Uses the free Wan 2.2 image-to-video Hugging Face Spaces (same path How It Ticks uses, scene_lib/hf_motion.py), starting from the
approved Leo and Mia picture, so the look stays theirs. Kaggle's 2 GPU slots were blocked on Dec 12, so this runs on Hugging Face."""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scene_lib.hf_motion import animate
REF = sys.argv[1]; OUT = Path(__file__).resolve().parent / 'result'; OUT.mkdir(exist_ok=True)
NEG = 'static, frozen, still image, blurry, deformed face, face changes, extra fingers, extra limbs, morphing, text, watermark, open mouth talking'
SHOTS = [
 'Pixar style 3D cartoon animation. The boy in the yellow hoodie jumps up from his chair in surprise and throws both arms up, waving the oven mitts, while the girl in the green sweater laughs and claps her hands. Big lively cartoon body movement, the camera holds still.',
 'Pixar style 3D cartoon animation. The girl in the green sweater uncrosses her arms, leans over the desk and taps the boy on the head, the boy ducks and shakes his head. Big cartoon acting with arms and bodies, the camera holds still.',
]
for i, p in enumerate(SHOTS):
    r = animate(REF, p, str(OUT / f'clip_{i}.mp4'), seconds=4, raw=True, neg=NEG)
    print('clip', i, 'OK' if r else 'FAILED', flush=True)
