"""Machine writer: an AI model designs a NEW hand-built machine, and nothing it writes is trusted until it passes the same gates as a human-built one.

The model returns JSON: object words, eight beat facts, narration words and the machine's python code. This module then
  1. checks the code against a strict allow-list (no files, network, imports outside the drawing helpers, dunders, loops without end),
  2. runs it in a separate, time- and memory-limited python process,
  3. MEASURES the motion contract from what state() really does (the model never states what moves),
  4. proves each listed part is visible (hiding it changes the picture),
  5. runs the picture check (richness, motion) on a fixture timeline,
  6. only then writes machines/<key>.json (code included) for the normal spec loader.
Failures go back to the model as plain feedback, up to three tries. Videos made from the new machine still wait for the owner's review."""
import ast,json,os,re,subprocess,sys,types,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
MAX_CODE=24000
ALLOWED_MODULES={'math','functools','numpy','studio_lib.mesh','studio_lib.narration_timing','studio_lib.solid_parts','studio_lib.parts_rich','studio_lib.hb'}
ALLOWED_FROM_STUDIO={'mesh','narration_timing','solid_parts','parts_rich','hb'}
BAD_NAMES={'eval','exec','open','compile','__import__','getattr','setattr','delattr','globals','locals','vars','input','breakpoint','type','object','memoryview','classmethod','staticmethod','super','exit','quit','print'}
BAD_NODES=(ast.While,ast.ClassDef,ast.Global,ast.Nonlocal,ast.AsyncFunctionDef,ast.Await,ast.AsyncFor,ast.AsyncWith,ast.Yield,ast.YieldFrom,ast.Delete)
ACTIONS=['intro','cutaway','drive','response','hold','repeat','limit','payoff']
NEVER=r'(?!x)x'   # regular expression that matches nothing

class WriterError(ValueError):pass

def _unbound_locals(tree):
 """Flow check for the commonest crash in model code: a local read before it is certainly assigned (UnboundLocalError)."""
 problems=[]
 def expr_names(node):
  loads=[];stores=set()
  for x in ast.walk(node):
   if isinstance(x,ast.Name):
    (loads.append(x) if isinstance(x.ctx,ast.Load) else stores.add(x.id))
   elif isinstance(x,ast.arg):stores.add(x.arg)
  return loads,stores
 def targets(t):
  return {x.id for x in ast.walk(t) if isinstance(x,ast.Name)}
 def run(stmts,cur,allst,fname):
  cur=set(cur)
  for st in stmts:
   if isinstance(st,(ast.FunctionDef,ast.ClassDef)):continue
   if isinstance(st,ast.If):
    check(st.test,cur,allst,fname)
    a=run(st.body,cur,allst,fname);b=run(st.orelse,cur,allst,fname)
    cur=cur|(a&b)
   elif isinstance(st,(ast.For,)):
    check(st.iter,cur,allst,fname)
    run(st.body,cur|targets(st.target),allst,fname);run(st.orelse,cur,allst,fname)
   elif isinstance(st,ast.While):
    check(st.test,cur,allst,fname);run(st.body,cur,allst,fname)
   elif isinstance(st,ast.With):
    for it in st.items:
     check(it.context_expr,cur,allst,fname)
     if it.optional_vars is not None:cur|=targets(it.optional_vars)
    cur=run(st.body,cur,allst,fname)
   elif isinstance(st,ast.Try):
    run(st.body,cur,allst,fname)
    for h in st.handlers:run(h.body,cur|({h.name} if h.name else set()),allst,fname)
   elif isinstance(st,ast.Assign):
    check(st.value,cur,allst,fname)
    for t in st.targets:cur|=targets(t)
   elif isinstance(st,ast.AugAssign):
    check(st.value,cur,allst,fname)
    if isinstance(st.target,ast.Name) and st.target.id in allst and st.target.id not in cur:problems.append('%s() updates %s before assigning it (line %d): assign %s=0.0 at the top of the function first'%(fname,st.target.id,st.lineno,st.target.id))
    cur|=targets(st.target)
   elif isinstance(st,ast.AnnAssign):
    if st.value is not None:check(st.value,cur,allst,fname);cur|=targets(st.target)
   else:
    for ch in ast.iter_child_nodes(st):
     if isinstance(ch,ast.expr):check(ch,cur,allst,fname)
  return cur
 def check(node,cur,allst,fname):
  loads,stores=expr_names(node)
  for x in loads:
   if x.id in allst and x.id not in cur and x.id not in stores:
    problems.append('%s() reads %s before it is certainly assigned (line %d): assign %s=0.0 at the top of the function, before any if/for'%(fname,x.id,x.lineno,x.id));cur.add(x.id)
 for fn in [n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)]:
  params={a.arg for a in fn.args.args+fn.args.kwonlyargs}
  allst={x.id for x in ast.walk(fn) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}-params
  run(fn.body,params,allst,fn.name)
 return problems

IMPORT_FIXES={
 'math':'import math',
 'np':'import numpy as np',
 'numpy':'import numpy',
 'functools':'import functools',
 'P':'from studio_lib import parts_rich as P',
 'parts_rich':'from studio_lib import parts_rich',
 'ease':'from studio_lib.mesh import ease',
 'progress':'from studio_lib.narration_timing import progress',
 'mesh':'from studio_lib import mesh',
 'solid_parts':'from studio_lib import solid_parts',
 'narration_timing':'from studio_lib import narration_timing',
 'hb':'from studio_lib import hb',
 'sphere':'from studio_lib.solid_parts import sphere',
}

def normalize_generated_code(code):
 """Add the safe imports the model forgot (2026-12-08: 'math is not defined' and similar sank whole ideas)."""
 if not isinstance(code,str):return code
 try:tree=ast.parse(code)
 except SyntaxError:return code
 bound=set()
 for node in ast.walk(tree):
  if isinstance(node,ast.Import):bound.update((a.asname or a.name).split('.')[0] for a in node.names)
  elif isinstance(node,ast.ImportFrom):bound.update(a.asname or a.name for a in node.names)
  elif isinstance(node,(ast.FunctionDef,ast.Lambda)):
   bound.update(a.arg for a in node.args.args+node.args.kwonlyargs)
   if isinstance(node,ast.FunctionDef):bound.add(node.name)
  elif isinstance(node,ast.Name) and isinstance(node.ctx,ast.Store):bound.add(node.id)
  elif isinstance(node,ast.arg):bound.add(node.arg)
 used={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
 add=[line for name,line in IMPORT_FIXES.items() if name in used and name not in bound]
 return ''.join(l+'\n' for l in add)+code if add else code

def check_code(code):
 """Raise WriterError naming the first thing the allow-list does not permit."""
 if not isinstance(code,str) or not code.strip():raise WriterError('code is empty')
 if len(code)>MAX_CODE:raise WriterError('code is longer than %d characters'%MAX_CODE)
 try:tree=ast.parse(code)
 except SyntaxError as e:raise WriterError('code does not parse: %s (line %s)'%(e.msg,e.lineno))
 bad=_unbound_locals(tree)
 if bad:raise WriterError(bad[0])
 names=set()
 for n in ast.walk(tree):
  if isinstance(n,BAD_NODES):raise WriterError('not allowed in machine code: '+type(n).__name__+' (line %s)'%getattr(n,'lineno','?'))
  if isinstance(n,ast.Import):
   for a in n.names:
    if a.name not in ALLOWED_MODULES:raise WriterError('import not allowed: '+a.name)
  elif isinstance(n,ast.ImportFrom):
   if n.level:raise WriterError('relative import not allowed')
   if n.module=='studio_lib':
    bad=[a.name for a in n.names if a.name not in ALLOWED_FROM_STUDIO]
    if bad:raise WriterError('import not allowed: studio_lib.'+bad[0])
   elif n.module not in ALLOWED_MODULES:raise WriterError('import not allowed: '+str(n.module))
  elif isinstance(n,ast.Attribute) and n.attr.startswith('_'):raise WriterError('private attribute not allowed: '+n.attr)
  elif isinstance(n,ast.Name):
   if n.id in BAD_NAMES or n.id.startswith('__'):raise WriterError('name not allowed: '+n.id)
   names.add(n.id)
  elif isinstance(n,ast.Constant) and isinstance(n.value,str) and '__' in n.value:raise WriterError('text with double underscores is not allowed')
 defs={n.name for n in tree.body if isinstance(n,ast.FunctionDef)}
 for need in ('state','draw','background','elevation','shot'):
  if need not in defs:raise WriterError('code must define '+need+'()')

def _import(name,globals=None,locals=None,fromlist=(),level=0):
 if level or (name not in ALLOWED_MODULES and name!='studio_lib'):raise ImportError('import not allowed: '+name)
 import importlib
 mod=importlib.import_module(name)
 if name=='studio_lib':
  for f in fromlist or ():
   if f not in ALLOWED_FROM_STUDIO:raise ImportError('import not allowed: studio_lib.'+f)
   importlib.import_module('studio_lib.'+f)
 return mod

def _safe_builtins():
 import builtins
 keep='abs all any bool dict divmod enumerate filter float int isinstance len list map max min pow range reversed round set sorted str sum tuple zip slice repr hasattr callable iter next frozenset complex True False None ValueError TypeError KeyError IndexError ZeroDivisionError ArithmeticError Exception StopIteration'.split()
 b={k:getattr(builtins,k) for k in keep if hasattr(builtins,k)};b['__import__']=_import;b['__build_class__']=None
 return b

def build_module(name,code):
 """Compile checked code into a module object that only sees the safe builtins."""
 check_code(code)
 mod=types.ModuleType(name);mod.__dict__['__builtins__']=_safe_builtins()
 exec(compile(code,'<machine:%s>'%name,'exec'),mod.__dict__)
 return mod

def fixture_tl():
 return {'beats':[{'start':i*6.,'end':(i+1)*6.,'action':a,'camera':'wide' if i in (0,7) else 'mechanism'} for i,a in enumerate(ACTIONS)],'duration':48.}

def derive_contract(module):
 """Per-beat movement signs and holds, measured from state(). Returns (moves,holds)."""
 import numpy as np
 from studio_lib.action_contracts import channels
 tl=fixture_tl();moves={};holds={};names=None
 for i in range(8):
  ss=[channels(module.state(float(t),tl)) for t in np.linspace(i*6+1e-5,(i+1)*6-1e-5,41)]
  if names is None:names=set(ss[0])
  if any(set(s)!=names for s in ss):raise WriterError('state() must return the same channels at every moment')
  for k in sorted(names):
   if k=='beat':continue
   d=ss[-1][k]-ss[0][k];span=max(s[k] for s in ss)-min(s[k] for s in ss)
   if abs(d)>=.02:moves.setdefault(str(i),{})[k]=1 if d>0 else -1
   elif span<=1e-5:holds.setdefault(str(i),[]).append(k)
 moving=[b for b in moves if 1<=int(b)<=6]
 if len(moving)<3:raise WriterError('at least three of beats 1-6 must show a measurable movement in state(); found %d'%len(moving))
 return moves,holds

def _words(items):
 out=[]
 for w in items:
  w=re.sub(r'[^a-z0-9 \-]','',str(w).lower()).strip()
  if 2<=len(w)<=30:out.append(w)
 return sorted(set(out))

def assemble(draft,key,moves,holds,visible):
 """Build the spec dict (everything but derived values comes from the draft)."""
 words=_words(draft.get('words',[]))
 if not 1<=len(words)<=8:raise WriterError('words needs 1-8 short names people use for this object')
 pat=r'\b('+'|'.join(re.escape(w) for w in words)+r')s?\b'
 subs=draft.get('subjects')
 if not isinstance(subs,list) or len(subs)!=8:raise WriterError('subjects needs 8 lists of words, one per beat')
 subjects=[]
 for i,s in enumerate(subs):
  w=_words(s if isinstance(s,list) else [])
  if not w:raise WriterError('subjects[%d] needs at least one visible-part word'%i)
  subjects.append(r'\b('+'|'.join(re.escape(x) for x in w)+r')')
 cues=draft.get('cues',{})
 anchors={}
 for a in ('cutaway','payoff'):
  v=cues.get(a,[]) if isinstance(cues,dict) else []
  w=_words(re.split(r'[ ,;]+',v) if isinstance(v,str) else v if isinstance(v,list) else [])
  if not w:raise WriterError('cues.%s must be a JSON list of lowercase words spoken at that moment, e.g. {"cutaway":["cover","lifts"],"payoff":["finally","released"]}'%a)
  anchors[a]='|'.join(re.escape(x) for x in w)
 title=str(draft.get('title','')).strip()[:60]
 return {'key':key,'module':'studio_lib.'+key,'family':key,'pattern':pat,'detect':'|'.join(re.escape(w) for w in words),'block':NEVER,
  'description':str(draft.get('description',title))[:300],'actions':list(ACTIONS),'facts':dict(draft.get('facts',{})),
  'source':str(draft.get('source','')),'contract':{'subjects':subjects,'moves':moves,'holds':holds,'visible':visible},
  'transitions':['cutaway','payoff'],'anchors':anchors,'narration_rules':[],'cue_bans':[],'bounds':[],
  'label':{'from':1,'to':6,'text':'Simplified model · illustration'},'title':title,'writer':'machine_writer','code':draft['code']}

VISIBLE_PIXELS=120   # director needs 45; margin for camera differences
def prove_visible(key,module,parts):
 """A part counts as visible only when hiding it really changes the picture."""
 import numpy as np
 from studio_lib import director
 tl=fixture_tl();plan={'mechanism':key,'hook':'Test','picture_zoom':1.0};director.COMPONENTS[key]=module;rows=[]
 for part in parts[:8]:
  for b in (2,3,4,5):
   t=b*6+3.;a=np.array(director.component_picture(t,tl,plan)).astype(int);z=np.array(director.component_picture(t,tl,plan,hidden=(part,))).astype(int)
   # Same test as director.verify_component, with margin (2026-12-08): the studio lighting shifts the whole
   # frame by 1-2 levels when any geometry changes, so a summed difference called every part visible.
   if int(np.count_nonzero(np.max(np.abs(a-z),axis=2)>22))>=VISIBLE_PIXELS:rows.append([b,part]);break
 seen={p for _,p in rows};missing=[p for p in parts[:8] if p not in seen]
 if len(seen)<3:raise WriterError('at least three listed parts must clearly change the picture when hidden (found %d: %s). Not visible: %s. Make those parts large, in front, and skipped by draw() when named in hidden'%(len(seen),', '.join(sorted(seen)) or 'none',', '.join(missing[:6])))
 return rows

def check_spec(draft,key,outdir):
 """Everything that executes the model's code. Returns the finished spec or raises WriterError."""
 from studio_lib import machine_spec,director,action_contracts,picture_check
 module=build_module('studio_lib.'+key,draft['code'])
 for n in ('state','draw'):
  if not callable(getattr(module,n,None)):raise WriterError(n+' is not callable')
 moves,holds=derive_contract(module)
 parts=[str(p) for p in draft.get('parts',[]) if re.fullmatch(r'[a-z][a-z0-9_]{1,24}',str(p))]
 visible=prove_visible(key,module,parts)
 spec=assemble(draft,key,moves,holds,visible)
 try:machine_spec.validate(spec)
 except machine_spec.SpecError as e:raise WriterError('spec: '+str(e))
 for other,pat in __import__('studio_lib.novelty',fromlist=['x']).PATTERNS.items():
  if other!=key and re.search(pat,' '.join(_words(draft.get('words',[])))):raise WriterError('name words collide with the existing machine '+other)
 machine_spec.install(spec,director.COMPONENTS)
 tl=fixture_tl();plan={'mechanism':key,'hook':'How it works','picture_zoom':1.0}
 os.environ['CE_VISION_CHECK']='off';Path(outdir).mkdir(parents=True,exist_ok=True)
 preflight=Path(outdir)/'director-preflight';preflight.mkdir(parents=True,exist_ok=True)
 try:director.verify_component(plan,tl,preflight)
 except ValueError as e:raise WriterError('director component preflight failed: '+str(e))
 def picture(x,z):
  r=director.component_picture(x,tl,plan,want_scene=True,zoom_scale=z/float(plan.get('picture_zoom',1.0)));return r[0],r[1].faces
 os.environ['CE_VISION_CHECK']='off';Path(outdir).mkdir(parents=True,exist_ok=True)
 try:verdict=picture_check.run(picture,tl,plan,action_contracts.CONTRACTS[key],outdir)
 except ValueError as e:raise WriterError(str(e))
 spec['picture_check']={'score':verdict['score'],'zoom':verdict['zoom'],'faces':verdict['measures']['faces'],'colours':verdict['measures']['colours']}
 return spec

def run_sandbox(draft,key,outdir,timeout=300):
 """Run check_spec in a fresh limited python process; the parent never executes the model's code."""
 outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
 inp=outdir/'draft.json';res=outdir/'checked.json';inp.write_text(json.dumps(draft))
 def limits():
  try:
   import resource;resource.setrlimit(resource.RLIMIT_AS,(3<<30,3<<30));resource.setrlimit(resource.RLIMIT_CPU,(timeout,timeout))
  except Exception:pass
 env={k:v for k,v in os.environ.items() if k in ('PATH','PYTHONPATH','HOME','LANG','CE_VISION_CHECK')};env['WRITER_PATH']=os.pathsep.join(filter(None,[str(ROOT),env.get('PYTHONPATH','')]))
 try:p=subprocess.run([sys.executable,'-I','-c',"import os,sys;[sys.path.insert(0,x) for x in reversed(os.environ['WRITER_PATH'].split(os.pathsep))];from studio_lib import machine_writer as m;m._cli(sys.argv[1:])",str(inp),key,str(res)],cwd=str(ROOT),env=env,capture_output=True,text=True,timeout=timeout,preexec_fn=limits)
 except subprocess.TimeoutExpired:raise WriterError('machine code took too long to run')
 if res.exists():
  data=json.loads(res.read_text())
  if data.get('error'):raise WriterError(data['error'])
  return data['spec']
 raise WriterError('machine code crashed: '+(p.stderr or p.stdout)[-300:])

def _cli(argv):
 inp,key,res=argv
 try:
  spec=check_spec(json.loads(Path(inp).read_text()),key,Path(res).parent/'picture')
  Path(res).write_text(json.dumps({'spec':spec}))
 except Exception as e:
  where=''
  try:
   import traceback
   code=(json.loads(Path(inp).read_text()).get('code') or '').splitlines()
   for fr in reversed(traceback.extract_tb(e.__traceback__)):
    if str(fr.filename).startswith('<machine:'):
     n=fr.lineno or 0;where=' [in your code, line %d (function %s): %s]'%(n,fr.name,(code[n-1].strip() if 0<n<=len(code) else '')[:120]);break
  except Exception:pass
  Path(res).write_text(json.dumps({'error':((type(e).__name__+': ' if not isinstance(e,WriterError) else '')+str(e)[:300]+where)[:500]}))

PROMPT='''You design ONE new simplified machine for a vertical (9:16) science-explainer channel called How It Ticks. Return JSON only.
Machine idea: {idea}
{feedback}
Return {{"title","description","words","parts","subjects","cues","facts","source","code"}}:
- title: short plain name. description: one line saying what is shown and what is NOT shown.
- words: 1-6 lowercase names people use for the object (used to detect topics).
- parts: 5-8 lowercase_names of parts that draw() hides when its `hidden` tuple contains the name; each must visibly change the picture.
- subjects: list of 8 lists of words, one list per beat, naming what is visible and described in that beat.
- cues: {{"cutaway":[words spoken when the cover lifts],"payoff":[words spoken at the final result]}}.
- facts: object with exactly these 8 keys {actions}; each 25-400 characters, plain, naming the real part and its physical action. Facts must match the source and mechanism; do not invent parts such as gears, motors, or linkages. Do not describe camera moves, screen text, or production staging as mechanism facts. If the source does not support the named action, leave the idea for the system to reject rather than guessing.
- source: an https link to a trustworthy page about the real machine.
- REALISM (an art director rejects anything below 7/10): the model must be instantly recognisable as a real {idea}: its true overall shape and proportions, every signature part a viewer expects, sensible materials (steel, brass, painted metal, rubber, plastic). Never an abstract arrangement of bars and loose gears. Many detailed parts, the machine large in frame.
- code: python source defining state(t,tl), draw(s,t,tl,hidden=()), background(), elevation(t,tl), shot(i). Rules:
  * imports ONLY: math, functools, numpy, and from studio_lib: mesh (ease), narration_timing (progress), solid_parts (background, sphere), parts_rich (P), hb (machined helpers and colours). No other imports, no classes, no while loops, no names starting with underscore, no open/eval/exec/getattr/type/print.
  * Python scoping: assign EVERY local variable unconditionally at the top of each function (e.g. offset=0.0) BEFORE any if/elif; never define a name only inside a branch and use it after. Every subject list must contain at least one word that is a part name.
  * tl['beats'] is a list of 8 dicts with start/end seconds. Beat 0 intro, 1 cover lifts (cutaway), 2 drive, 3 response, 4 hold (nothing moves), 5 repeat, 6 limit, 7 payoff.
  * OWNER STYLE (2026-12-13, docs/vidiq/WHY-WE-STOP-AT-1300-2026-12-13.md): something must already MOVE in beat 0 from its first frame (never a still opening: viewers swipe in about 2 s), showing the everyday problem or the machine's result so it reads with the sound off; and beat 7 should end on the same picture beat 0 starts on, so the Short loops. FULL SCREEN WORLD (owner 2026-12-13): never a small model in a studio box; build the real place around the machine (sky, ground, water, street, room) edge to edge, set THEME=((ground r,g,b),(sky/wall r,g,b)) to match it, and move the camera closer and around between beats.
  * state(t,tl) returns a dict with 'beat' and float channels (e.g. cut, turn, slide) that really move per beat; a channel must stay constant in the beats where nothing moves it. At least three of beats 1-6 must move something.
  * draw() uses parts_rich helpers: P.plate, P.gear, P.spring, P.tube, P.disc, P.annulus, P.hex_prism, P.piston_cylinder, P.rivets, P.hook_link, P.chamfer_box, P.tooth_profile. Use several colours and many faces: a rich, detailed model, never plain boxes. HARD LIMITS of the automatic picture check: at least 300 faces and 150 distinct shades in total, at least 7 brightness steps visible in every shot, and the machine must fill at least 14% of the frame in most shots. So: build 10+ parts, favour curved helpers (P.gear, P.spring, P.tube, P.disc, P.annulus, P.tooth_profile, P.rivets) over P.plate/P.chamfer_box, give every part its OWN colour from a palette of 8+ metals/plastics (light, mid and dark of each), add rivets/holes/teeth for detail, SCALE: coordinates are scene units; the example machine is about 6 units wide with gears of radius 0.7-1.25 and plates 5-6 wide, so a part of radius 0.03 is invisible. Build at that scale (whole machine 4-6 units wide, centred near x=0, z=2.5) and use shots like ((0,0,2.6),1.3..2.4,.30). Make shot(i) zoom so the machine is large (target size about 60% of the frame width).
  * shot(i) returns ((x,y,z) target, zoom, floor) per beat, framing the machine inside a 9:16 frame.
  * EXACT signatures of the parts helpers (call them exactly like this; every argument without a default is REQUIRED, colour is always a (r,g,b) tuple; the first argument s is the scene passed to draw):
{signatures}
Here is a real, published machine module (a ball bearing) showing the quality bar: machined rings with lit edge strips, shaded faces, brass rivets, a cover that lifts away, honest state(). Match this level of craft for YOUR object; do not copy its shapes:
{example}'''

def part_signatures():
 import inspect
 from studio_lib import parts_rich as _p,hb as _h,solid_parts as _s
 names=('plate','gear','spring','tube','disc','annulus','hex_prism','piston_cylinder','rivets','hook_link','chamfer_box','tooth_profile','sweep')
 rows=['    P.'+n+str(inspect.signature(getattr(_p,n))) for n in names if hasattr(_p,n)]
 rows+=['    hb.'+n+str(inspect.signature(getattr(_h,n))) for n in ('sh','pin','bar','block','thread','arrow','hexhead','rack','wheel_spokes') if hasattr(_h,n)]
 rows+=['    sphere'+str(inspect.signature(_s.sphere)),'    hb colours: STEEL DARK MID BRASS RED WARM PLATE ARROW COVER; hb.sh(colour,k) shades a colour (k 0.5 dark .. 1.3 bright)']
 return '\n'.join(rows)

def example_code():
 """A real published machine (2026-12-08): the old crude scaffold was copied as plates and bars."""
 return (ROOT/'studio_lib'/'ball_bearing.py').read_text()

def write(idea,ask=None,workdir='machine-writer',max_tries=10,judge=None):
 """Ask the model for a machine; return the checked spec (also saved to machines/<key>.json by save()). ask(prompt)->dict."""
 if ask is None:
  from studio_lib import providers
  ask=lambda p:providers.call('You write careful, safe python for a small 3D animation library.',p,max_tokens=12000,temperature=.6)
 slug=re.sub(r'[^a-z0-9]+','_',str(idea).lower()).strip('_')[:24] or 'machine';key='mw_'+slug
 feedback='';last=None
 for attempt in range(1,max_tries+1):
  draft=ask(PROMPT.format(idea=idea,feedback=feedback,actions=', '.join(ACTIONS),example=example_code(),signatures=part_signatures()))
  try:
   if not isinstance(draft,dict):raise WriterError('answer was not a JSON object')
   draft['code']=normalize_generated_code(draft.get('code'))
   check_code(draft.get('code'))
   spec=run_sandbox(draft,key,Path(workdir)/('try%d'%attempt));spec['writer_tries']=attempt
   if judge is not None:   # foundry: the art director must accept the look before the machine is kept
    sheet=Path(workdir)/('try%d'%attempt)/'picture'/'director-preflight'/'contact.jpg'
    verdict=judge(idea,sheet);spec['beauty_judge']=verdict
    print('art director: looks like %.0f/10, beauty %.0f/10'%(verdict['looks_like'],verdict['beauty']),flush=True)
    if not verdict['pass']:
     from studio_lib import beauty_judge
     raise WriterError(beauty_judge.feedback(verdict,idea))
   return spec
  except WriterError as e:
   if str(e).startswith(('ModuleNotFoundError','ImportError')):   # the job lacks a package; the model cannot fix that (2026-12-08)
    raise RuntimeError('machine checks cannot run here: '+str(e)[:200])
   last=str(e);feedback='Your previous attempt was rejected: %s\nFix exactly that and return the full JSON again.'%last;print('machine writer try %d rejected: %s'%(attempt,last),flush=True)
 raise WriterError('No acceptable machine after %d tries. Last problem: %s'%(max_tries,last))

def save(spec,folder=None):
 folder=Path(folder) if folder else ROOT/'machines';folder.mkdir(parents=True,exist_ok=True)
 p=folder/(spec['key']+'.json');p.write_text(json.dumps(spec,indent=1)+'\n');return p

IDEAS=['retractable ballpoint pen','garage door torsion spring','mechanical pencil','toilet flush valve','hand-crank pencil sharpener','car jack scissor lift','window blind cord lock','tape measure with locking blade','hand-cranked can opener','salad spinner','drip coffee valve','sewing machine bobbin hook','music box comb','hand egg beater','spring-loaded mousetrap','cam-operated pop-up sprinkler','folding pocketknife lock','manual citrus press']

WRITER_PROMPT_VERSION='foundry-v4'   # v4: real example + hb helpers + art-director judge
REJECTION_PATH='data/scenes/machine-writer-rejections.json'

def _rejection_rows():
 if os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GH_TOKEN'):
  from studio_lib.service_queue import read_document
  rows,_=read_document(REJECTION_PATH,[])
 else:
  path=ROOT/REJECTION_PATH
  rows=json.loads(path.read_text()) if path.exists() else []
 if not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows):raise ValueError('Machine-writer rejection ledger is malformed')
 return rows

def _read_rejected_ideas():
 """Ideas resting after a failure (2026-12-08: a failure is no longer a permanent ban; see machine_ideas)."""
 from studio_lib import machine_ideas
 return machine_ideas.resting(_rejection_rows(),version=WRITER_PROMPT_VERSION)

def _remember_rejected_idea(idea,reason):
 import datetime
 row={'idea':idea,'reason':str(reason)[:500],'prompt_version':WRITER_PROMPT_VERSION,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
 if os.environ.get('GITHUB_ACTIONS')!='true' or not os.environ.get('GH_TOKEN'):
  path=ROOT/REJECTION_PATH;path.parent.mkdir(parents=True,exist_ok=True)
  rows=json.loads(path.read_text()) if path.exists() else []
  if not isinstance(rows,list):raise ValueError('Machine-writer rejection ledger is malformed')
  rows.append(row)
  path.write_text(json.dumps(rows,indent=2)+'\n');return
 from studio_lib.service_queue import read_document,write_document
 for attempt in range(6):
  rows,sha=read_document(REJECTION_PATH,[])
  if not isinstance(rows,list):raise ValueError('Machine-writer rejection ledger is malformed')
  rows.append(row)
  try:write_document(REJECTION_PATH,rows,sha,'Remember a machine idea that failed structural review');return
  except urllib.error.HTTPError as e:
   if e.code not in (409,422) or attempt==5:raise

def pick_idea(specs_dir=None, rows=None, rejected=(), ideas=None):
 """Next idea from the bank (and AI-proposed ideas) that is not resting and names no existing machine."""
 from studio_lib import novelty,machine_ideas
 excluded={machine_ideas._clean(x) for x in rejected}
 have=sorted((Path(specs_dir) if specs_dir else ROOT/'machines').glob('mw_*.json'))
 used={json.loads(f.read_text()).get('title','').lower() for f in have}
 if rows is None:rows=novelty.records()
 spent=set().union(*(novelty.families(r) for r in rows)) if rows else set()
 for idea in (ideas if ideas is not None else machine_ideas.all_ideas()):
  if machine_ideas._clean(idea) in excluded or idea.lower() in used or novelty.duplicate(idea,rows):continue
  if novelty.families({'topic':idea}) & spent:continue
  if machine_ideas.taken(idea,novelty.PATTERNS):continue
  return idea
 return None

def auto(ask=None,workdir='machine-writer',rows=None):
 forced=os.environ.get('MACHINE_IDEA')
 rejected=_read_rejected_ideas();max_candidates=1 if forced else 3
 for _ in range(max_candidates):
  idea=forced or pick_idea(rows=rows,rejected=rejected)
  if not idea:print('No untried supported machine idea remains');return None
  try:spec=write(idea,ask=ask,workdir=workdir,max_tries=3)
  except WriterError as e:
   rejected.add(idea.casefold())
   try:_remember_rejected_idea(idea,str(e))
   except Exception as save_error:print('could not persist rejected machine idea:',str(save_error)[:160],flush=True)
   print('machine idea held; trying a different concept: %s: %s'%(idea,str(e)[:300]),flush=True)
   if forced:raise
   continue
  print('wrote',save(spec));return spec
 print('Machine writer exhausted its bounded candidate attempts; temporary provider errors remain eligible for recovery',flush=True)
 return None

if __name__=='__main__':
 if len(sys.argv)>=2 and sys.argv[1]=='--check':_cli(sys.argv[2:])
 else:
  auto()
