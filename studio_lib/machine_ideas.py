"""Where new machine ideas come from, and when a failed idea may be tried again.

Before 2026-12-08 the machine writer had 18 fixed ideas. A failed idea was banned forever, so
after 18 failures the factory had nothing to build for ten days. Now:
  * BANK holds well over a hundred everyday mechanisms with a visible moving part.
  * When the bank runs dry, the AI proposes new ideas; each is checked against every
    existing machine name before it is kept (data/scenes/machine-ideas-ai.json).
  * A failed idea rests for REST_DAYS and gets MAX_TRIES chances in total, because most
    failures were small code mistakes, not bad ideas.
"""
import datetime,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
AI_IDEAS_PATH='data/scenes/machine-ideas-ai.json'
REST_DAYS=3
MAX_TRIES=3

BANK=[
 # kitchen
 'hand-crank pencil sharpener','hand-cranked can opener','salad spinner','manual citrus press','rotary cheese grater',
 'hand-crank pasta roller','nutcracker lever','garlic press','pepper grinder burr','manual coffee grinder',
 'spring-loaded tongs','pump soap dispenser','trigger spray bottle','apple peeler corer','ice cream scoop release',
 'rotary egg timer','kitchen scale spring dial','lever corkscrew','pop-up toaster latch','bottle opener lever',
 'french press plunger','mechanical whisk drum','hand mixer gears','kitchen timer escapement','pie crimper wheel',
 # household
 'retractable ballpoint pen','mechanical pencil','click-top pen ratchet','tape measure with locking blade','window blind cord lock',
 'roller blind spring','toilet flush valve','door latch and strike','door closer piston','deadbolt cylinder throw',
 'lever door handle spring','spring hinge','sliding drawer ball slide','hole punch lever','paper clip binder clip',
 'mechanical doorbell chime','push-button light switch','retractable dog leash brake','umbrella runner and ribs','folding chair lock',
 'cabinet push latch','spring-loaded mousetrap','mechanical counter clicker','rotary dial telephone','wind-up music box comb',
 'cuckoo clock bellows','wind-up toy spring motor','yo-yo clutch','spinning top gyroscope','jack-in-the-box latch',
 'retractable badge reel','keyring split ring','padlock shackle spring','bike lock coil cable','sliding window latch',
 # tools
 'car jack scissor lift','bottle jack hydraulic','adjustable wrench worm','vise screw jaw','c-clamp screw',
 'hand drill bevel gears','brace and bit crank','bolt cutter compound lever','locking pliers toggle','pipe wrench jaw',
 'staple gun spring hammer','caulking gun ratchet','pop rivet tool','wire stripper jaws','tube cutter wheel',
 'hand saw set teeth','spirit level bubble','ratcheting screwdriver','torque wrench click','hand crank winch drum',
 'block plane blade adjuster','grease gun lever pump','tire pressure gauge piston','spring scale hook','post hole digger scissors',
 # vehicles and outdoors
 'bicycle freewheel pawls','bicycle caliper brake','bicycle rear derailleur','bicycle pedal crank','bicycle bell striker',
 'car door lock rod','car seat belt retractor','car window regulator','car disc brake caliper','car drum brake shoes',
 'car hand brake ratchet','car steering rack','car differential','car clutch plate','car piston and crank',
 'garage door torsion spring','garden hose reel','pop-up sprinkler cam','impulse sprinkler arm','hand water pump',
 'wheelbarrow axle','fishing reel drag','fishing reel bail','sail winch','anchor windlass',
 'lawn mower reel blades','push mower ratchet','hand tiller tines','rope pulley clothesline','tent pole shock cord',
 # machines and mechanisms
 'sewing machine bobbin hook','sewing machine needle bar','typewriter key lever','piano hammer action','metronome escapement',
 'mechanical watch balance wheel','pendulum escapement anchor','orrery planet gears','hand-cranked music box drum','mechanical calculator stepped drum',
 'film projector claw','camera shutter blades','turntable belt drive','cassette tape reels','floppy disk shutter',
 'steam engine slide valve','beam engine walking beam','watt linkage','pantograph linkage','toggle clamp',
 'oil pump jack','water wheel buckets','windmill brake','archimedes screw','treadle wheel crank',
 'elevator brake governor','escalator step chain','revolving door brake','turnstile ratchet','vending machine coil',
 'gumball machine wheel','coin sorter rails','parking meter crank','ticket punch','combination dial wheels',
 'mechanical odometer wheels','speedometer magnet cup','fuel gauge float','carburetor float bowl','thermostat bimetal coil',
 'pressure cooker valve','safety pin spring','zipper slider','snap fastener','buckle prong',
 'ball point click mechanism','hydraulic press pistons','foot pump bellows','air pump check valve','syringe plunger',
 'stapler anvil','hand loom heddle','spinning wheel flyer','butter churn dasher','well windlass',
]

def _clean(s):return re.sub(r'\s+',' ',str(s).strip().lower())

def _load(path,default):
 p=ROOT/path
 try:return json.loads(p.read_text()) if p.exists() else default
 except Exception:return default

def ai_ideas(read=None):
 rows=(read(AI_IDEAS_PATH,[])[0] if read else _load(AI_IDEAS_PATH,[]))
 return [_clean(r['idea']) for r in rows if isinstance(r,dict) and r.get('idea')] if isinstance(rows,list) else []

def all_ideas(read=None):
 seen=set();out=[]
 for i in [_clean(x) for x in BANK]+ai_ideas(read):
  if i and i not in seen:seen.add(i);out.append(i)
 return out

def resting(rows,now=None,version=None):
 """Ideas that may not be tried right now: too many failures, or a recent failure still resting."""
 now=now or datetime.datetime.now(datetime.timezone.utc);count={};last={}
 for r in rows if isinstance(rows,list) else []:
  if not isinstance(r,dict):continue
  idea=_clean(r.get('idea',''))
  if not idea:continue
  count[idea]=count.get(idea,0)+1
  at=r.get('at')
  try:t=datetime.datetime.fromisoformat(at) if at else None
  except ValueError:t=None
  if t and (idea not in last or t>last[idea]):last[idea]=t
  if not t and version and r.get('prompt_version')==version:last[idea]=now   # old undated rejection of this prompt: rest it once
 out=set()
 for idea,n in count.items():
  if n>=MAX_TRIES:out.add(idea)
  elif idea in last and (now-last[idea]).total_seconds()<REST_DAYS*86400:out.add(idea)
 return out

def taken(idea,patterns,have_titles=()):
 """True when the idea names an existing machine (its words match a machine's topic pattern)."""
 words=_clean(idea)
 if words in {_clean(t) for t in have_titles}:return True
 return any(re.search(p,words) for p in patterns.values())

def propose(ask,patterns,known,count=12):
 """Ask the AI for new everyday mechanisms; keep only ones that name no existing machine or idea."""
 answer=ask('List new everyday machines for a short animated explainer channel. Return JSON only: {"ideas":["..."]}. '
  'Each idea: 2-6 words, a real physical object with a visible moving mechanism (levers, gears, springs, cams, valves, linkages), '
  'safe and ordinary, not electronic-only, not a weapon. Give %d ideas. Do not repeat any of these (data): %s'%(count,json.dumps(sorted(known)[-200:])))
 ideas=answer.get('ideas',[]) if isinstance(answer,dict) else []
 out=[]
 for i in ideas:
  c=_clean(i)
  if not 2<=len(c.split())<=7 or not re.fullmatch(r'[a-z0-9 \-]+',c):continue
  if c in known or taken(c,patterns):continue
  known=set(known)|{c};out.append(c)
 return out
