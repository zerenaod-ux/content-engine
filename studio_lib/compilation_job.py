"""CI entry: build the long compilation from owner-approved shorts, archive it and open one review card.
Exits quietly (no failure email) when there are not enough approved shorts yet or one was made in the last 14 days."""
import datetime,json,os,re,sys
from pathlib import Path
from studio_lib import compilation,winners
from studio_lib.delivery_archive import release_or_record
from studio_lib.review_cards import find_by_marker
os.environ.setdefault('SOURCE_RUN',os.environ.get('GITHUB_RUN_ID','0'))
from studio_lib.cinema.deliver import api,get,put_file,REPO,RUN,TOKEN
import urllib.request


def voice_mark_of(mp4,duration):
 """('andrew', hz) when the file's median voice pitch was measured at or under the Andrew line, else (None, hz or None)."""
 try:
  import sys as _s;_s.path.insert(0,str(Path(__file__).resolve().parents[1]/'publish'))
  import ht3d_voice_gate as g
  hz=g.median_pitch(mp4,[(0,float(duration))])
 except Exception as e:
  print('VOICE MARK: pitch not measured:',str(e)[:120],flush=True);return None,None
 return ('andrew',round(hz,1)) if hz and hz<=g.ANDREW_MAX_HZ else (None,round(hz,1) if hz else None)

def _read(p,d):
 try:return json.loads(Path(p).read_text())
 except Exception:return d

import shutil,subprocess,tempfile

def push_pages(files):
 """Put big files on gh-pages with git (the contents API answered 502 for a ~40 MB full video, 2026-12-16).
 files: {path_in_pages: bytes}. Returns the commit sha."""
 d=Path(tempfile.mkdtemp());url='https://x-access-token:'+TOKEN+'@github.com/'+REPO+'.git'
 def g(*a,**k):return subprocess.run(['git',*a],cwd=k.get('cwd',d),check=True,capture_output=True,text=True).stdout.strip()
 subprocess.run(['git','clone','-q','--depth','1','--branch','gh-pages','--filter=blob:none','--no-checkout',url,str(d/'p')],check=True,capture_output=True)
 w=d/'p';g('sparse-checkout','set','--no-cone','/videos/README*',cwd=w);g('checkout','-q','gh-pages',cwd=w)
 g('config','user.name','ce-compilation',cwd=w);g('config','user.email','bot@users.noreply.github.com',cwd=w)
 for path,data in files.items():
  f=w/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data);g('add','--sparse',path,cwd=w)
 g('commit','-qm','full video '+RUN,cwd=w)
 for k in range(4):
  r=subprocess.run(['git','push','-q','origin','HEAD:gh-pages'],cwd=w,capture_output=True,text=True)
  if r.returncode==0:break
  subprocess.run(['git','pull','-q','--rebase','origin','gh-pages'],cwd=w,capture_output=True)
 else:raise RuntimeError('could not push the full video to gh-pages')
 sha=g('rev-parse','HEAD',cwd=w);shutil.rmtree(d,ignore_errors=True);return sha

GAP_DAYS=2   # owner 2026-12-16: a full video every 2 days, built from 5 to 6 approved 3D Shorts

def main():
 print('CE_STAGE=compilation',flush=True)
 videos=_read('data/scenes/videos.json',[]);idx=_read('data/scenes/review/index.json',{}).get('items',[])
 now=datetime.datetime.utcnow()
 for v in videos:
  if isinstance(v,dict) and v.get('format')=='compilation':
   try:age=(now-datetime.datetime.fromisoformat(str(v['date'])[:10])).days
   except Exception:continue
   if age<GAP_DAYS and not os.environ.get('CE_FORCE'):print('A compilation was made',age,'days ago; skipping');return
 try:w=winners.report().get('weights',{});rank=sorted(w,key=lambda m:-w[m])
 except Exception:rank=[]
 out=Path('long-output')/'video.mp4'
 try:plan=compilation.make(videos,idx,rank,Path('long-work'),out)
 except ValueError as e:
  print('Not ready:',e);Path('long-output').mkdir(exist_ok=True);Path('long-output/not-ready.txt').write_text(str(e));return
 if os.environ.get('CE_DRY')=='1':
  # 2026-12-20 B3: a dry run builds the whole video (title, bridges, measured chapters, loudness) and stops here:
  # nothing goes to gh-pages, no card, no videos.json entry. Used while the voice switch to Andrew is under way.
  print('DRY RUN title:',plan['title'],flush=True);print('DRY RUN duration %.1f s, lufs %s'%(plan['duration'],plan.get('lufs')),flush=True)
  print(plan['description'],flush=True);print('CE_STAGE=dry-run',flush=True);return
 run=api('GET','actions/runs/'+RUN);stamp=run['created_at'].replace('-','').replace(':','');tag='ce-long-'+stamp[:8]+'-'+stamp[9:13]
 replaces=os.environ.get('CE_REPLACES','').strip()
 if replaces:
  # 2026-12-20: remake of a full video the owner already approved (same chapters; since 2026-12-21 Andrew voice). The new file
  # goes over videos/<old tag>.mp4, the entry keeps every earlier file in video_history, and NO new card is opened.
  # Nothing is uploaded to YouTube here: the swap there is a separate step (old upload parked, never deleted).
  if not any(isinstance(v,dict) and v.get('tag')==replaces for v in videos):raise ValueError('CE_REPLACES names no known full video: '+replaces)
  size=out.stat().st_size
  if not 100000<size<90000000:raise ValueError('Compilation size outside supported range: %d'%size)
  pages={'videos/'+replaces+'.mp4':out.read_bytes()}
  if (out.parent/'thumbnail.jpg').is_file():pages['videos/'+replaces+'.jpg']=(out.parent/'thumbnail.jpg').read_bytes()
  sha=push_pages(pages)
  def swap(rows):
   for v in rows:
    if isinstance(v,dict) and v.get('tag')==replaces:
     v.setdefault('video_history',[]).append({'media_commit':v.get('media_commit'),'source_run':v.get('source_run'),'duration':v.get('duration'),'voice':v.get('voice','af_heart (old voice)'),'until':run['created_at'][:10]})
     v.update({'duration':plan['duration'],'chapters':[c['tag'] for c in plan['chapters']],'description':plan['description'],'source_run':RUN,'media_commit':sha,'voice':'andrew','lufs':plan.get('lufs'),'remade':run['created_at'][:10]})
     # 2026-12-21: a remake whose approved title broke the variety rule gets the new title (old one kept in title_history)
     nt=plan['title']+' \u2699\ufe0f'
     if re.sub(r'[^\x00-\x7f]+','',str(v.get('title',''))).strip()!=plan['title'].strip():
      v.setdefault('title_history',[]).append({'title':v.get('title'),'until':run['created_at'][:10],'why':'repeated an earlier full video title (variety rule)'});v['title']=nt
   return rows
  put_file('data/scenes/videos.json',b'','main',swap)
  print('REMADE',replaces,'duration',plan['duration'],'lufs',plan.get('lufs'),'pages commit',sha,flush=True);print(plan['description'],flush=True);print('CE_STAGE=delivered',flush=True);return
 title=plan['title']+' ⚙️';size=out.stat().st_size
 if not 100000<size<90000000:raise ValueError('Compilation size outside supported range: %d'%size)
 pages={'videos/'+tag+'.mp4':out.read_bytes()}
 if (out.parent/'thumbnail.jpg').is_file():pages['videos/'+tag+'.jpg']=(out.parent/'thumbnail.jpg').read_bytes()
 sha=push_pages(pages)
 existing=get('releases/tags/'+tag)
 if not existing:existing=release_or_record(api,get,'releases/tags/'+tag,{'tag_name':tag,'target_commitish':run['head_sha'],'name':'How It Ticks compilation: '+title,'body':'Compilation of owner-approved shorts. Owner review required; not approved or published. Source run: '+run['html_url'],'prerelease':True},Path('long-output/archive-warning.json'))
 name=tag+'.mp4'
 if existing and not any(x['name']==name for x in existing.get('assets',[])):
  req=urllib.request.Request('https://uploads.github.com/repos/'+REPO+'/releases/'+str(existing['id'])+'/assets?name='+name,data=out.read_bytes(),method='POST',headers={'Authorization':'Bearer '+TOKEN,'Content-Type':'video/mp4','Accept':'application/vnd.github+json'})
  with urllib.request.urlopen(req,timeout=300) as r:json.load(r)
 url='https://zerenaod-ux.github.io/content-engine/videos/'+name
 thumb=None
 if (out.parent/'thumbnail.jpg').is_file():
  thumb='https://zerenaod-ux.github.io/content-engine/videos/'+tag+'.jpg'
 # 2026-12-28: a NEW full video never got its voice mark, so the YouTube booker (shelfmade-dashboard tools/yt_ht.py, "HOLD FULL ...
 # voice is unmarked") held every one since Dec 23: 3 approved full videos sat unbooked although their files measure 121.2, 119.4
 # and 118.5 Hz (metric: median voice pitch of the whole file; Andrew is at or under 160). Marked only when really measured.
 _vm=voice_mark_of(out,plan.get('duration') or 0)
 print('VOICE MARK full video:',_vm,flush=True)
 def merge(rows):
  if not any(v.get('tag')==tag for v in rows):rows.append({'date':run['created_at'][:10],'tag':tag,'title':title,'topic':'compilation','mechanism':'compilation','video':url,'kind':'long','format':'compilation','duration':plan['duration'],'chapters':[c['tag'] for c in plan['chapters']],'description':plan['description'],'thumbnail':thumb,'source_run':RUN,'media_commit':sha,'owner_approved':False})
  for v in rows:
   if v.get('tag')==tag and _vm[0] and not v.get('voice'):v.update(voice=_vm[0],voice_hz=_vm[1])
  return rows
 put_file('data/scenes/videos.json',b'','main',merge)
 marker='compilation-source-run: '+RUN
 for label in ('scene-review','checks-ok','long-video'):
  if not get('labels/'+label):api('POST','labels',{'name':label,'color':'1f6feb'})
 if not find_by_marker(api,'long-video',marker):
  api('POST','issues',{'title':'How It Ticks: '+title,'labels':['scene-review','checks-ok','long-video'],'body':'Full How It Ticks video: %d approved 3D Shorts in full-video style (1920x1080, chapters, -14 LUFS, Andrew voice, thumbnail). Passed the full-video rules. Approve and it is scheduled on YouTube as a normal video (not a Short).\n\nWatch: %s\n\nDuration: %d seconds.\n\nChapters:\n%s\n\nApprove or Skip in Studio. Nothing is published without your approval.\n\n%s'%(len(plan['chapters']),url,round(plan['duration']),plan['description'],marker)})
 print('CE_STAGE=delivered',flush=True)
if __name__=='__main__':main()
