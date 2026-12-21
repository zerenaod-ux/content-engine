"""Full How It Ticks video made from 5 to 6 Shorts the owner already approved (owner 2026-12-16: "combine five to six Shorts
in one full video and change it into a full style... make sure it follows the rules of full video style, like the size").
It meets the full-video rules of studio_lib/longform/contract.require_media: native 16:9 1920x1080, 120 to 300 seconds,
How/Why title of 4 to 8 words, chapter list in the description, shared loudness mastering (-16 LUFS).
(Before 2026-12-16 this made an 8 to 10 minute compilation every 14 days.)

Only videos in the review index folder 'saved' are used, so nothing the owner has not accepted ever reaches a long video.
Each short becomes a numbered chapter on a 16:9 canvas (blurred fill behind the vertical picture) with a title card whose spoken line
is a BRIDGE from the last chapter into this one (2026-12-20; before: "Number N. <title>"); an intro and an outro frame the whole,
and the title names the video's own machines and never repeats an earlier full video's (before: always "How 5 Everyday
Machines Really Work"). The result is a normal review card for the owner to approve."""
import json,math,os,re,subprocess,urllib.request
from pathlib import Path
W,H,FPS=1920,1080,30
CARD=2.5;MIN_TOTAL,MAX_TOTAL=120.,300.;MIN_CLIPS,MAX_CLIPS=5,6
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BACK='0x0f1b27'
CLIP_MIN,CLIP_MAX=20.,75.

def clean(text,limit=60):
 text=str(text).replace('\u2011','-').replace('\u2010','-')
 t=re.sub(r'[^\w\s\-\'?!.,]','',str(text)).strip();return (t[:limit]).rstrip()

def probe(path):
 return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)],text=True).strip())

def fetch_url(url,dest,limit=60_000_000):
 """Download one approved short (CI only). Refuses oversized or non-https sources."""
 if not str(url).startswith('https://'):raise ValueError('only https sources')
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'how-it-ticks-compilation'}),timeout=120) as r:
  data=r.read(limit+1)
 if len(data)>limit:raise ValueError('short is too large')
 Path(dest).write_bytes(data);return dest

def _posted_tags():
 try:return {k.rsplit('/',1)[0] for k in json.loads(Path('publish/state.json').read_text()).get('done',{})}
 except Exception:return set()

SM_RAW='https://raw.githubusercontent.com/zerenaod-ux/shelfmade-dashboard/master/data/howitticks/'

def views_by_tag(videos,get=None):
 """Latest YouTube views per review tag, from shelfmade-dashboard's How It Ticks views history (API uploads by id,
 older Buffer uploads by title). Fails soft to {} so the job never stops on it."""
 def _get(name):
  with urllib.request.urlopen(urllib.request.Request(SM_RAW+name,headers={'User-Agent':'how-it-ticks-compilation'}),timeout=30) as r:return json.load(r)
 get=get or _get
 try:hist=get('views-history.json');ids=get('yt-api-state.json').get('done',{})
 except Exception:return {}
 def norm(t):return re.sub(r'[^a-z0-9]+',' ',str(t).lower()).strip()
 last={vid:(h.get('snaps') or [[0,0]])[-1][1] for vid,h in hist.items()}
 by_title={norm(x.get('t')):vid for vid,h in hist.items() for x in h.get('titles',[])}
 out={}
 for r in videos:
  if not isinstance(r,dict):continue
  vid=(ids.get(r.get('tag')) or {}).get('video') or by_title.get(norm(r.get('title')))
  if vid in last:out[r['tag']]=last[vid]
 return out

def _only_3d():
 try:return bool(json.loads(Path('posting-slots.json').read_text()).get('only_3d'))
 except Exception:return False

def candidates(videos,index_items,rank=None,views=None,only_3d=None):
 """Owner-approved shorts, best machines first, one per machine. While posting-slots.json "only_3d" is true (owner
 2026-12-16: new realistic 3D style only), only 3D Shorts (topic_key ending '-3d') are used."""
 saved={i['tag'] for i in index_items if isinstance(i,dict) and i.get('folder')=='saved'}
 pinned=[x.strip() for x in os.environ.get('CE_CHAPTERS','').split(',') if x.strip()]
 if pinned:   # 2026-12-20: remake of one full video with the SAME chapters (new voice or sound), in the given order
  by={v.get('tag'):v for v in videos if isinstance(v,dict)}
  return [by[t] for t in pinned if t in by and t in saved and by[t].get('video') and not by[t].get('no_post')]
 if (_only_3d() if only_3d is None else only_3d):
  saved={t for t in saved if any(isinstance(v,dict) and v.get('tag')==t and str(v.get('topic_key') or '').endswith('-3d') and not v.get('no_post') for v in videos)}
 rows=[r for r in videos if isinstance(r,dict) and r.get('tag') in saved and r.get('video') and r.get('format') in (None,'short') and r.get('kind') in (None,'short') and not str(r.get('tag')).startswith('ce-long')]
 order={m:i for i,m in enumerate(rank or [])}
 def machine(r):return r.get('mechanism') or r.get('subject') or re.sub(r'\W+','_',str(r.get('title','')).lower())[:20]
 rows.sort(key=lambda r:(order.get(machine(r),len(order)),str(r.get('date')) ),reverse=False)
 posted=_posted_tags();views=views or {}
 # owner 2026-12-16: best-performing, already posted Shorts first (most YouTube views), then the rest in rank order
 rows.sort(key=lambda r:(0 if r.get('tag') in views else 1 if r.get('tag') in posted else 2,-views.get(r.get('tag'),0)))
 # 2026-12-20 (owner 2026-12-19: Bella is the permanent voice): once at least MIN_CLIPS approved Shorts carry the
 # Bella voice, a full video uses ONLY those, so no full video mixes two narrators. And a Short that was a chapter of
 # the newest full video is not used again in the next one (the Dec 16 and Dec 19 full videos shared 2 of 5 chapters).
 # 2026-12-21: the channel voice is Andrew again (owner 2026-12-20), so the filter keeps Andrew Shorts; the Bella rule is reversed.
 andrew=[r for r in rows if r.get('voice')=='andrew']
 if len({machine(r) for r in andrew})>=MIN_CLIPS:rows=andrew
 last=sorted((v for v in videos if isinstance(v,dict) and v.get('format')=='compilation' and v.get('chapters')),key=lambda v:str(v.get('tag')))
 used=set(last[-1]['chapters']) if last else set()
 fresh=[r for r in rows if r.get('tag') not in used]
 if len({machine(r) for r in fresh})>=MIN_CLIPS:rows=fresh
 seen={};out=[]
 for r in rows:
  m=machine(r)
  if seen.get(m,0)>=1:continue
  seen[m]=seen.get(m,0)+1;out.append(r)
 return out

def choose(rows,durations):
 """Walk the ranked list and keep videos until the total sits inside 8-10 minutes. durations: tag->seconds (None = unknown, skipped)."""
 pick=[];total=CARD*2   # intro + outro cards
 for r in rows:
  d=durations.get(r['tag'])
  if not d:continue
  add=d+CARD
  if total+add>MAX_TOTAL:continue
  pick.append(r);total+=add
  if len(pick)>=MAX_CLIPS or (len(pick)>=MIN_CLIPS and total>=MIN_TOTAL):break
 if total<MIN_TOTAL or len(pick)<MIN_CLIPS:raise ValueError(f'Only {len(pick)} Shorts / {total:.0f}s of owner-approved shorts fit; a full video needs {MIN_CLIPS} Shorts and at least {MIN_TOTAL:.0f}s. Approve more shorts first.')
 return pick,total

# 2026-12-20 B3 (studio road plan): every full video had the SAME title, "How 5 Everyday Machines Really Work" (all five
# since Nov 29), and the same "Number N. <title>" lead-ins glued between chapters. The owner (2:49 PM CT Dec 20): on his
# channels the long videos "look like only one video". Now the title names the video's own machines and never repeats the
# opening words or most topic words of an earlier full video, and the spoken cards are bridges that carry one chapter
# into the next. Covers are checked by the shared variety guard (shelfmade-dashboard systems/shared/variety_guard.py) at upload.
NAMES={'toilet-siphon':'Toilet','windup-car':'Wind-Up Car','automatic-watch':'Watch','elevator-brake':'Elevator',
 'disc-brake':'Bike Brake','ballpoint-pen':'Ballpoint Pen','power-window':'Car Window','dog-leash':'Dog Leash',
 'gate-arm':'Parking Gate','egg-timer':'Kitchen Timer','spray-can':'Spray Can','click-pen':'Click Pen',
 'door-closer':'Door Closer','coaster-clack':'Roller Coaster','water-tower':'Water Tower','sewing-machine':'Sewing Machine'}
TITLE_FORMS=['How a {A} and a {B} Really Work','Why a {A} and a {B} Never Fail','How a {A} Works, Plus {k} More',
 'Why a {B} and a {A} Work So Well','How a {C}, {A} and {B} Work','Inside Machines: How a {A} Works']
BRIDGES=['The {p} used one hidden part. The {c} hides another.','From the {p} to the {c}: a new problem, a new trick.',
 'Leave the {p} behind. Now, the {c}.','The {c} looks simple. It is not.','Same kind of idea, new job. Here is the {c}.',
 'The {p} was about force. The {c} is about timing.']

def machine_name(r):
 k=re.sub(r'-3d$','',str(r.get('topic_key') or ''))
 if k in NAMES:return NAMES[k]
 if k:return ' '.join(w.capitalize() for w in k.split('-')[:2])
 t=re.sub(r'[^\x00-\x7f]+','',str(r.get('title') or '')).strip()
 m=re.search(r"\b(?:a|an|the|your)\s+([A-Z][\w-]*(?:\s+[A-Z][\w-]*)?)",t)
 return m.group(1) if m else 'Machine'

def _norm_words(t):
 stop={'how','why','a','an','the','and','really','work','works','never','fail','so','well','plus','more','inside','machines'}
 return {w for w in re.findall(r"[a-z]+",re.sub(r'[^\x00-\x7f]+','',t).lower()) if w not in stop and len(w)>2}

def pick_title(names,prior=()):
 """A How/Why title of 4 to 8 words naming this video's own machines (TITLE_RULE in ce_publisher.title_ok), whose first
 3 words and whose topic words differ from every earlier full video title in prior."""
 prior=[p for p in prior if p]
 opens={' '.join(re.findall(r"[a-z0-9']+",re.sub(r'[^\x00-\x7f]+','',p).lower())[:3]) for p in prior}
 n=len(names);pairs=[(i,j) for i in range(n) for j in range(n) if i!=j]
 for form in TITLE_FORMS:
  for i,j in pairs:
   c=names[(j+1)%n] if n>2 else names[j]
   t=form.format(A=names[i],B=names[j],C=c,k=n-1)
   words=t.split()
   if not 4<=len(words)<=8 or len(t)>66:continue
   op=' '.join(re.findall(r"[a-z0-9']+",t.lower())[:3])
   if op in opens:continue
   w=_norm_words(t)
   if any(w and len(w&_norm_words(p))/len(w)>=0.5 for p in prior):continue
   return t   # the job adds the emoji (compilation_job: title=plan['title']+' \u2699\ufe0f')
 return f'How {n} Hidden Machine Tricks Work'

def _title_ok(t,prior):
 """True when t keeps the variety rule against prior titles: different first 3 words, under half shared topic words."""
 op=' '.join(re.findall(r"[a-z0-9']+",re.sub(r'[^\x00-\x7f]+','',t).lower())[:3])
 if op in {' '.join(re.findall(r"[a-z0-9']+",re.sub(r'[^\x00-\x7f]+','',p).lower())[:3]) for p in prior if p}:return False
 w=_norm_words(t)
 return not any(w and len(w&_norm_words(p))/len(w)>=0.5 for p in prior if p)

def bridge_lines(names):
 """Spoken cards: an intro that names the first and last machine, one bridge before each later chapter that carries the
 last chapter into the next (rotating, never the same line twice in one video), and an outro."""
 names=[x.lower() for x in names];n=len(names)   # spoken, so plain lower case
 intro=f'{n} machines you use without thinking, from the {names[0]} to the {names[-1]}.'
 lines=[intro,f'First, the {names[0]}.']
 for k in range(1,n):lines.append(BRIDGES[(k-1)%len(BRIDGES)].format(p=names[k-1],c=names[k]))
 lines.append(f'{n} machines, {n} hidden tricks. That is how they tick.')
 return lines

def plan(pick,durations,cards=None,title=None):
 """cards: seconds of each title card in order (intro, one per chapter, outro). Default: CARD each.
 2026-12-20: a card now lasts as long as its spoken line, so chapter times are added up from the real lengths."""
 cards=cards or [CARD]*(len(pick)+2)
 t=cards[0];chapters=[]
 for n,r in enumerate(pick,1):
  chapters.append({'n':n,'tag':r['tag'],'title':clean(re.sub(r'[^\x00-\x7f]+','',r.get('title','')).strip() or r.get('topic','')),'start':round(t,1),'duration':durations[r['tag']]})
  t+=cards[n]+durations[r['tag']]
 total=t+cards[-1]
 title=title or f'How {len(chapters)} Everyday Machines Really Work'
 desc=title+'.\n\n'+'\n'.join(f'{int(c["start"]//60)}:{int(c["start"]%60):02d} {c["title"]}' for c in [{'start':0,'title':'Intro'}]+chapters)+'\n\nEvery chapter is a short we already published, explained with a simplified animated model.'
 return {'title':title,'description':desc,'chapters':chapters,'duration':round(total,1)}

def drawtext(lines,size_top=72):
 """ffmpeg drawtext chain for 1-3 centred lines; text is passed through a file-free, escaped form."""
 def esc(s):return str(s).replace('\\','\\\\').replace("'",'’').replace(':','\\:').replace('%','\\%').replace(',','\\,')
 parts=[]
 for k,(txt,size) in enumerate(lines):
  parts.append(f"drawtext=fontfile={FONT}:text='{esc(txt)}':fontcolor=white:fontsize={size}:x=(w-text_w)/2:y={H//2-90+k*110}")
 return ','.join(parts)

def run(cmd):
 subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

ENC=['-c:v','libx264','-preset','veryfast','-crf','26','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','128k','-ar','48000','-ac','2']

def card(path,lines,voice=None,seconds=CARD):
 """Title card; spoken line (if any) is padded to the card length."""
 vf=drawtext(lines)
 cmd=['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c={BACK}:s={W}x{H}:d={seconds}:r={FPS}']
 if voice:cmd+=['-i',str(voice),'-af',f'apad,atrim=0:{seconds}','-map','0:v','-map','1:a']
 else:cmd+=['-f','lavfi','-i',f'anullsrc=r=48000:cl=stereo','-t',str(seconds),'-map','0:v','-map','1:a']
 run(cmd+['-vf',vf]+ENC+['-t',str(seconds),str(path)]);return path

def _wrap(t,n=16,most=3):
 words,lines,cur=str(t).split(),[],''
 for w in words:
  if len(cur)+len(w)+1>n and cur:lines.append(cur);cur=w
  else:cur=(cur+' '+w).strip()
 return (lines+[cur])[:most]

def chapter_clip(path,src,chapter=None,total=None,title=''):
 def esc(x):return str(x).replace('\\','\\\\').replace("'",'’').replace(':','\\:').replace('%','\\%').replace(',','\\,')
 side=''
 if chapter:   # full-video style: the free sides carry the chapter, not empty blur
  side=f",drawtext=fontfile={FONT}:text='{esc('CHAPTER %d OF %d'%(chapter,total))}':fontcolor=0xffc24b:fontsize=40:x=90:y=330"
  for k,ln in enumerate(_wrap(title,15,4)):side+=f",drawtext=fontfile={FONT}:text='{esc(ln)}':fontcolor=white:fontsize=52:x=80:y={410+k*70}"
  side+=f",drawtext=fontfile={FONT}:text='How It Ticks':fontcolor=white@0.85:fontsize=46:x=w-text_w-90:y=h-130"
 fc=(f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:6,eq=brightness=-0.22[bg];'
     f'[0:v]scale=-2:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1{side}[v]')
 run(['ffmpeg','-v','error','-y','-i',str(src),'-filter_complex',fc,'-map','[v]','-map','0:a?','-af','aresample=48000,aformat=channel_layouts=stereo']+ENC+[str(path)]);return path

BELLA_FX=('asetrate=24000*1.03,aresample=24000,atempo=1/1.03,equalizer=f=3200:t=q:w=1.0:g=3.5,'
          'acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120:makeup=2')
CARD_MAX=6.0   # a spoken card may grow to this; a longer line leaves the card silent at CARD seconds

def speak_bella(lines,work):
 """2026-12-20 (owner 2026-12-19: Bella, faster and brighter, permanent for How It Ticks): the lead-ins in the same
 voice as the films, Kokoro af_bella at speed 0.90, pitch up 3%, presence lift, light compression."""
 import numpy as np,wave
 from studio_lib.cpu_voice import engine
 work=Path(work);model=engine(Path('.ce-cache/cpu-voice-models'));out={}
 for i,line in enumerate(lines):
  a,sr=model.create(line,voice='af_bella',speed=0.90,lang='en-us')
  raw=work/f'lead{i:02d}-raw.wav';wav=work/f'lead{i:02d}.wav'
  with wave.open(str(raw),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
  run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',BELLA_FX,str(wav)])
  if probe(wav)<=CARD_MAX-.4:out[i]=str(wav)
 return out

ANDREW_VOICES=('en-US-AndrewMultilingualNeural','en-US-AndrewNeural')

def speak_andrew(lines,work):
 """2026-12-21 (owner 2026-12-20 1:52 PM and 6:23 PM CT: How It Ticks is ALWAYS Andrew, full videos too): the lead-ins in
 the same voice as the films, Microsoft Andrew through free edge-tts at +0% rate and +2Hz pitch with the same brightness
 chain (BELLA_FX), exactly as shelfmade-dashboard tools/ht3d_voice.py voices the Shorts. Retries; raises if no audio."""
 import asyncio,time,edge_tts
 work=Path(work);out={}
 async def one(text,v):
  c=edge_tts.Communicate(text,v,rate='+0%',pitch='+2Hz');b=bytearray()
  async for ch in c.stream():
   if ch['type']=='audio':b+=ch['data']
  if not b:raise RuntimeError('no audio')
  return bytes(b)
 for i,line in enumerate(lines):
  mp3=work/f'lead{i:02d}.mp3';wav=work/f'lead{i:02d}.wav';last=None
  for a in range(4):
   for v in ANDREW_VOICES:
    try:mp3.write_bytes(asyncio.run(one(line,v)));last=None;break
    except Exception as e:last=e
   if last is None:break
   time.sleep(3+5*a)
  if last is not None:raise RuntimeError('Andrew lead-in failed: '+str(last)[:160])
  run(['ffmpeg','-v','error','-y','-i',str(mp3),'-ar','24000','-ac','1','-af',BELLA_FX,str(wav)])
  if probe(wav)<=CARD_MAX-.4:out[i]=str(wav)
 return out

def speak_lines(lines,work,speaker=None):
 """Spoken lead-ins in the channel voice (Andrew). Returns {index: wav path}. If Andrew fails the cards stay SILENT:
 never Bella or the old voice (owner 2026-12-20: always Andrew). speak_bella and the old-voice path below are PARKED."""
 if speaker is not None:
  try:return speaker(lines,work)
  except Exception:return {}
 try:return speak_andrew(lines,work)
 except Exception as e:print('Andrew lead-ins failed, cards stay silent (no Bella fallback):',str(e)[:160],flush=True);return {}
 # PARKED 2026-12-21 (kept to be picked back up): Bella, then the old voice.
 try:return speak_bella(lines,work)
 except Exception as e:print('Bella lead-ins failed, trying the old voice:',str(e)[:160],flush=True)
 try:
  work=Path(work);spec={'title':'compilation','beats':[{'say':t,'seconds':2.5} for t in lines]};req=work/'comp-voice-request.json';rep=work/'comp-voice-report.json'
  req.write_text(json.dumps(spec))
  subprocess.run(['python3','-m','studio_lib.cpu_voice','--spec',str(req),'--report',str(rep)],check=True,timeout=600)
  data=json.loads(rep.read_text());return {i:l['voice'] for i,l in enumerate(data['lines']) if Path(l['voice']).is_file() and probe(l['voice'])<=CARD-.3}
 except Exception:return {}

def build(pick,durations,sources,work,out,speaker=None,prior_titles=(),keep_title=None):
 """sources: tag->local file. Returns the plan dict; writes out (mp4) and chapters.txt next to it."""
 work=Path(work);work.mkdir(parents=True,exist_ok=True)
 names=[machine_name(r) for r in pick]
 title=re.sub(r'[^\x00-\x7f]+','',keep_title).strip() if keep_title else pick_title(names,prior_titles)
 p=plan(pick,durations,title=title)
 leads=bridge_lines(names)   # [intro, before chapter 1, before chapter 2 .. n, outro]
 voices=speak_lines(leads,work,speaker)
 def secs(i):
  try:return max(CARD,round(probe(voices[i])+.4,2)) if voices.get(i) else CARD
  except Exception:return CARD
 cards=[secs(i) for i in range(len(leads))];p=plan(pick,durations,cards,title=title)
 parts=[card(work/'c000.mp4',[(p['title'],64),('How It Ticks',44)],voices.get(0),cards[0])]
 for k,c in enumerate(p['chapters'],1):
  parts.append(card(work/f'c{k:03d}a.mp4',[(f'Chapter {c["n"]}',56),(c['title'][:44],56)],voices.get(k),cards[k]))
  parts.append(chapter_clip(work/f'c{k:03d}b.mp4',sources[c['tag']],c['n'],len(p['chapters']),c['title']))
 parts.append(card(work/'c999.mp4',[(f'{len(names)} machines, {len(names)} tricks',64),('More every week',44)],voices.get(len(leads)-1),cards[-1]))
 lst=work/'list.txt';lst.write_text(''.join(f"file '{x.resolve()}'\n" for x in parts))
 out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
 joined=work/'joined.mp4'
 run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-c','copy',str(joined)])
 # 2026-12-20 (owner 2026-12-19: Bella "too low", louder): -14 LUFS, the same target as the Shorts (tools/ht3d_mux.py
 # in shelfmade-dashboard). Was -16 LUFS with a -3 dB ceiling (studio_lib.audio_mastering). The level is measured below.
 run(['ffmpeg','-v','error','-y','-i',str(joined),'-c:v','copy','-ar','48000','-af','highpass=f=40,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:level=false','-c:a','aac','-b:a','160k','-ac','2','-movflags','+faststart',str(out)])
 real=probe(out);p['duration']=round(real,1)
 try:
  m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(out),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
  p['lufs']=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]);print('FULL VIDEO LOUDNESS %.1f LUFS (target -14)'%p['lufs'],flush=True)
  # 2026-12-20: one loudnorm pass landed at -12.9 LUFS on ce-long-20261220-1405 (1.1 too loud). If the measured level
  # is more than 0.5 off, correct it with one plain gain step (limiter with level=false, which does not re-raise it).
  if abs(p['lufs']+14)>0.5:
   fixed=out.with_name(out.stem+'.lvl.mp4')
   run(['ffmpeg','-v','error','-y','-i',str(out),'-c:v','copy','-af','volume=%.2fdB,alimiter=limit=0.84:level=false'%(-14-p['lufs']),'-c:a','aac','-b:a','160k','-movflags','+faststart',str(fixed)])
   fixed.replace(out)
   m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(out),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
   p['lufs']=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]);print('FULL VIDEO LOUDNESS AFTER CORRECTION %.1f LUFS'%p['lufs'],flush=True)
 except Exception:pass
 # chapter times MEASURED from the built parts (never estimated): each part's real length, added up
 try:
  t=probe(parts[0])
  for k,c in enumerate(p['chapters']):
   c['start']=round(t,1);t+=probe(parts[1+2*k])+probe(parts[2+2*k])
  p['description']=p['title']+'.\n\n'+'\n'.join(f'{int(c["start"]//60)}:{int(c["start"]%60):02d} {c["title"]}' for c in [{'start':0,'title':'Intro'}]+p['chapters'])+'\n\nEvery chapter is a short we already published, explained with a simplified animated model.'
 except Exception as e:print('chapter times kept from the plan:',str(e)[:120],flush=True)
 if os.environ.get('CE_FULL_RULES','1')=='1':
  from studio_lib.longform.contract import require_media
  wh=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(out)],text=True).strip().split(',')
  require_media(real,int(wh[0]),int(wh[1]))   # 16:9 and 120-300 s, the same gate as the original full video
 # thumbnail 1280x720 (YouTube custom thumbnail): the first chapter's own picture on the right, the title large on a clean left side
 try:
  c1=p['chapters'][0];src=sources[c1['tag']];at=min(6.,c1['duration']/2)
  def esc(x):return str(x).replace('\\','\\\\').replace("'",'’').replace(':','\\:').replace('%','\\%').replace(',','\\,')
  lines=_wrap(p['title'].replace(' Everyday',''),12,4)
  fc=('[0:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,boxblur=30:5,eq=brightness=-0.30[bg];'
      '[0:v]scale=-2:720[fg];[bg][fg]overlay=W-w-40:0'+''.join(f",drawtext=fontfile={FONT}:text='{esc(l)}':fontcolor=white:borderw=5:bordercolor=black:fontsize=86:x=50:y={150+k*110}" for k,l in enumerate(lines))+
      f",drawtext=fontfile={FONT}:text='HOW IT TICKS':fontcolor=0xffc24b:fontsize=44:x=50:y=60[v]")
  run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(src),'-filter_complex',fc,'-map','[v]','-frames:v','1','-q:v','3',str(out.parent/'thumbnail.jpg')])
  p['thumbnail']='thumbnail.jpg'
 except Exception as e:print('thumbnail skipped:',str(e)[:120],flush=True)
 (out.parent/'chapters.txt').write_text(p['description']+'\n');(out.parent/'compilation-plan.json').write_text(json.dumps(p,indent=1))
 return p

def make(videos,index_items,rank,work,out,fetch=fetch_url,speaker=None,probe_fn=probe,views=None):
 """Whole job: pick approved shorts (best YouTube views first), fetch them, check length, build."""
 work=Path(work);work.mkdir(parents=True,exist_ok=True)
 rows=candidates(videos,index_items,rank,views if views is not None else views_by_tag(videos));sources={};durations={}
 total=CARD*2;pick=[]
 for r in rows:
  try:
   f=work/(r['tag']+'.mp4');fetch(r['video'],f);d=probe_fn(f)
  except Exception:continue
  if not CLIP_MIN<=d<=CLIP_MAX:continue
  durations[r['tag']]=d;sources[r['tag']]=f
  if total+d+CARD<=MAX_TOTAL:pick.append(r);total+=d+CARD
  if len(pick)>=MAX_CLIPS or (len(pick)>=MIN_CLIPS and total>=MIN_TOTAL):break
 if total<MIN_TOTAL or len(pick)<MIN_CLIPS:raise ValueError(f'Only {len(pick)} Shorts / {total:.0f}s of owner-approved shorts could be fetched; a full video needs {MIN_CLIPS} Shorts and at least {MIN_TOTAL:.0f}s. Approve more shorts first.')
 keep=None;rep=os.environ.get('CE_REPLACES','').strip()
 prior=[v.get('title') for v in videos if isinstance(v,dict) and v.get('format')=='compilation' and v.get('tag')!=rep]
 if rep:keep=next((v.get('title') for v in videos if isinstance(v,dict) and v.get('tag')==rep),None)   # a remake keeps its approved title
 # 2026-12-21: ...unless that title breaks the variety rule (owner 2026-12-20, strict): ce-long-20261220-1405 was approved as
 # "How 5 Everyday Machines Really Work", the same title as the full video posted Dec 20 (FZ1s1BOUTcc). Then it gets a new one.
 if keep and not _title_ok(keep,prior):keep=None
 return build(pick,durations,sources,work/'build',out,speaker,prior_titles=prior,keep_title=keep)
