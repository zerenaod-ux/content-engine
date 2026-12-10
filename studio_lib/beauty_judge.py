"""Vision judge for machines made by the foundry (2026-12-08).

The machine writer's checks prove a machine moves, has visible parts and fills the frame. They cannot
tell a believable bicycle derailleur from a blue bar with two small gears. The owner asked for
beautiful, realistic machines, so a foundry machine is kept only when a vision model, looking at
its frames, scores it at least FLOOR for looking like the real object AND for detail and beauty.
The judge's notes go back to the writer as feedback for its next try.
"""
import json,os
FLOOR=7.0

def prompt(idea):
 return ('You are the art director of "How It Ticks", a premium animated channel that explains real machines with '
  'beautiful, realistic 3D models. The image is a contact sheet: 8 frames of one short animation of a model of: '+idea+'. '
  'Judge only the machine model, not the titles or captions. Reply JSON only: '
  '{"looks_like":0-10,"beauty":0-10,"problems":["short concrete fix", "..."]}. '
  'looks_like: would a viewer instantly recognise a real '+idea+' from its shape, proportions and signature parts? '
  'Give 3 or less for an abstract arrangement of bars, boxes or loose gears. '
  'beauty: rich detail, believable materials, satisfying form, the machine large and well framed. '
  'Give 4 or less for plain flat boxes, tiny parts in an empty frame, or a sparse model. Be strict: 7 means good enough to publish.')

FIXED_MODELS=('gemini-flash-latest','gemini-2.5-flash','gemini-2.0-flash')
BUSY_CODES=('429','500','502','503','504')

def candidate_models(listed=None):
 """2026-12-10: fixed names go stale (gemini-2.5-flash and gemini-2.0-flash answered 404 while gemini-flash-latest answered 503 busy),
 so ask Google which flash models this key can use first, then the fixed names, without repeats."""
 if listed is None:
  try:
   from scene_lib.quality import _gemini_models
   listed=_gemini_models(os.environ.get('GEMINI_API_KEY','').strip())
  except Exception:listed=[]
 out=[]
 for m in list(listed or [])+list(FIXED_MODELS):
  if m and m not in out:out.append(m)
 return out

def ask_gemini(text,image_bytes,ask=None,models=None,sleep=None):
 """Tries every candidate model; a busy model (429/5xx) gets one more try after a short wait.
 The error names every model's answer, so a 404 on an old name no longer hides a busy live model."""
 import time
 if ask is None:
  from studio_lib.picture_check import gemini_ask as ask
  if not os.environ.get('GEMINI_API_KEY'):raise RuntimeError('vision judge needs GEMINI_API_KEY')
 sleep=sleep or time.sleep
 errors=[]
 for model in (models if models is not None else candidate_models()):
  for attempt in (1,2):
   try:return ask(text,image_bytes,model=model,timeout=60)
   except Exception as e:
    msg=str(e)[:80];busy=any(c in msg for c in BUSY_CODES)
    if busy and attempt==1:sleep(20);continue
    errors.append('%s: %s'%(model,msg));break
 raise RuntimeError('vision judge unavailable: '+'; '.join(errors)[:400])

def judge(idea,sheet_path,ask=None):
 """Returns {'pass','looks_like','beauty','problems'}. Raises RuntimeError when no judge is reachable (the machine is then not kept)."""
 ask=ask or ask_gemini
 answer=ask(prompt(idea),open(sheet_path,'rb').read())
 if not isinstance(answer,dict):raise RuntimeError('vision judge gave no usable answer')
 try:look=float(answer.get('looks_like'));beauty=float(answer.get('beauty'))
 except (TypeError,ValueError):raise RuntimeError('vision judge gave no scores')
 problems=[str(p)[:160] for p in (answer.get('problems') or [])[:5]]
 return {'pass':look>=FLOOR and beauty>=FLOOR,'looks_like':look,'beauty':beauty,'problems':problems}

def feedback(verdict,idea):
 return ('The art director rejected the look (looks like a %s: %.0f/10, detail and beauty: %.0f/10; 7 needed). '
  'Their notes: %s. Rebuild the model so it is instantly recognisable as a real %s: true proportions, its signature '
  'shapes, many detailed parts with distinct materials, large in frame.'%(idea,verdict['looks_like'],verdict['beauty'],json.dumps(verdict['problems']),idea))
