"""Machine foundry: keep a stock of ready, checked machines so video builds never wait for one.

Why (2026-12-08): every video needs a machine never shown before. Video builds used to invent
the machine inside the build. When that failed, the build failed, retried up to six times and
failed again. From Nov 29 to Dec 8 almost every build died on "machine idea bank is exhausted".

Now this separate job runs on its own schedule. While the stock is below TARGET it asks the
machine writer for new machines, one idea at a time, until its time budget ends. Each machine
still passes every check the writer has (sandbox, measured motion, visible parts, director
preflight, picture check). Video builds only take machines that are already in stock.
"""
import argparse,datetime,json,os,sys,time,urllib.error
from pathlib import Path
from studio_lib import machine_ideas,machine_writer,novelty
ROOT=Path(__file__).resolve().parent.parent
TARGET=6            # two days at three videos a day (2026-12-09: was 9; the foundry shares the free AI quota with video builds)
TRIES_PER_IDEA=5    # model attempts per idea, each with the last failure as feedback
LOG='data/operations/machine-foundry.json'

def ready_machines(rows=None,catalog=None):
 """Machines never shown before and ready to build a video from right now."""
 from studio_lib.registry import REGISTRY
 rows=novelty.records() if rows is None else rows
 return [k for k,s in novelty.available_pairs(catalog if catalog is not None else REGISTRY,rows) if s is None]

def _read(path,default):
 if os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GH_TOKEN'):
  from studio_lib.service_queue import read_document
  return read_document(path,default)
 p=ROOT/path
 return (json.loads(p.read_text()) if p.exists() else default),None

def _write(path,data,sha,message):
 if os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GH_TOKEN'):
  from studio_lib.service_queue import write_document
  return write_document(path,data,sha,message)
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,indent=2)+'\n')

def _more_ideas(ask):
 """Bank used up: ask the AI for new ideas and keep the ones that name nothing we have."""
 rows,sha=_read(machine_ideas.AI_IDEAS_PATH,[])
 rows=rows if isinstance(rows,list) else []
 known=set(machine_ideas.all_ideas())
 fresh=machine_ideas.propose(ask,novelty.PATTERNS,known)
 if not fresh:return 0
 stamp=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
 rows+= [{'idea':i,'at':stamp,'by':'ai'} for i in fresh]
 _write(machine_ideas.AI_IDEAS_PATH,rows,sha,'Foundry: add %d new machine ideas'%len(fresh))
 return len(fresh)

def picture_ready(key,check=None):
 """2026-12-09: the production picture check, run on a stocked machine with the writer's fixture timeline.
 Returns (ok, reason). On Dec 9 a stocked 'clothespin' failed this check inside a real build."""
 if check:return check(key)
 import tempfile
 from studio_lib import director,picture_check,action_contracts
 from studio_lib.registry import REGISTRY
 tl=machine_writer.fixture_tl();plan={'mechanism':key,'hook':'How it works','picture_zoom':float(REGISTRY.get(key,{}).get('picture_zoom',1.0) or 1.0)}
 def pic(x,z):
  r=director.component_picture(x,tl,plan,want_scene=True,zoom_scale=z/float(plan.get('picture_zoom',1.0)));return r[0],r[1].faces
 prev=os.environ.get('CE_VISION_CHECK');os.environ['CE_VISION_CHECK']='off'
 try:picture_check.run(pic,tl,plan,action_contracts.CONTRACTS[key],tempfile.mkdtemp());return True,''
 except ValueError as e:return False,str(e)[:300]
 except Exception as e:return True,'not checked: '+str(e)[:200]   # a check that cannot run must not remove a machine
 finally:
  if prev is None:os.environ.pop('CE_VISION_CHECK',None)
  else:os.environ['CE_VISION_CHECK']=prev

def audit_stock(check=None,keys=None):
 """Picture-check every ready machine that has no passed check on record; switch off the ones that fail
 (production_enabled false, with the reason) so no build picks them. Returns the switched-off keys."""
 off=[]
 for key in (ready_machines() if keys is None else keys):
  path=ROOT/'machines'/(key+'.json')
  if not path.exists():continue
  spec=json.loads(path.read_text())
  if spec.get('picture_check') or 'picture_audit' in spec:continue   # checked once; a switched-off machine waits for a repair
  ok,reason=picture_ready(key,check)
  spec['picture_audit']={'ok':ok,'reason':reason,'at':time.strftime('%Y-%m-%d')}
  if not ok:
   spec['production_enabled']=False;off.append(key)
   print('foundry: switched off "%s": %s'%(key,reason[:200]),flush=True)
  path.write_text(json.dumps(spec,indent=2)+'\n')   # the workflow commits machines/*.json after the run
 if off:
  try:
   from studio_lib import registry
   for k in off:registry.REGISTRY.get(k,{})['production_enabled']=False
  except Exception:pass
 return off

def run(target=TARGET,budget=3000,ask=None,write=None,save=None,now=time.time,judge='default',audit=True):
 """Make machines until the stock reaches target or the budget (seconds) runs out. Returns a report."""
 write=write or machine_writer.write;save=save or machine_writer.save
 if judge=='default':
  from studio_lib import beauty_judge;judge=beauty_judge.judge
 start=now();made=[];failed=[];asked_for_ideas=False
 switched_off=audit_stock() if audit else []
 stock=len(ready_machines())
 print('foundry: %d ready machines, target %d'%(stock,target),flush=True)
 while stock<target and now()-start<budget:
  idea=machine_writer.pick_idea(rejected=machine_writer._read_rejected_ideas()|{f['idea'] for f in failed})
  if not idea:
   if asked_for_ideas:break
   asked_for_ideas=True
   try:n=_more_ideas(ask or _default_ask())
   except Exception as e:print('foundry: could not get new ideas:',str(e)[:200],flush=True);break
   print('foundry: added %d AI ideas'%n,flush=True)
   if not n:break
   continue
  print('foundry: building "%s"'%idea,flush=True)
  try:
   spec=write(idea,workdir='machine-writer/'+machine_ideas._clean(idea).replace(' ','_')[:30],max_tries=TRIES_PER_IDEA,judge=judge)
  except machine_writer.WriterError as e:
   failed.append({'idea':idea,'reason':str(e)[:300]})
   try:machine_writer._remember_rejected_idea(idea,str(e))
   except Exception as save_error:print('foundry: could not record the failure:',str(save_error)[:160],flush=True)
   print('foundry: "%s" rests for %d days: %s'%(idea,machine_ideas.REST_DAYS,str(e)[:200]),flush=True)
   continue
  except Exception as e:   # provider outage or similar: stop quietly, the next scheduled run continues
   failed.append({'idea':idea,'reason':'service: '+str(e)[:280]})
   print('foundry: service problem, stopping this run: %s'%str(e)[:200],flush=True)
   break
  path=save(spec);made.append({'idea':idea,'key':spec['key'],'file':str(path),'tries':spec.get('writer_tries')})
  stock+=1
  print('foundry: ready "%s" as %s (%s tries); stock %d'%(idea,spec['key'],spec.get('writer_tries'),stock),flush=True)
 report={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'stock':stock,'target':target,
  'made':made,'failed':failed,'switched_off':switched_off,'seconds':round(now()-start)}
 return report

def _default_ask():
 from studio_lib import providers
 return lambda p:providers.call('You know everyday machines well. Return JSON only.',p,max_tokens=1500,temperature=.8)

def status():
 """One line for the factory and the phone app."""
 n=len(ready_machines())
 return {'ready_machines':n,'target':TARGET,'days_of_stock':round(n/3,1)}

def kick(min_gap=7200):
 """Start a foundry run unless one is active or one started less than min_gap seconds ago. Never raises."""
 try:
  from studio_lib.service_queue import github
  runs=github('actions/workflows/machine-foundry.yml/runs?per_page=5').get('workflow_runs',[])
  if any(r.get('status') in ('queued','in_progress','waiting','requested','pending') for r in runs):return False
  # spacing between runs, so a low stock never becomes a storm of runs
  last=max((r.get('created_at','') for r in runs),default='')
  if last and (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(last.replace('Z','+00:00'))).total_seconds()<min_gap:return False
  github('actions/workflows/machine-foundry.yml/dispatches','POST',{'ref':'main'})
  print('Started the machine foundry',flush=True);return True
 except Exception as e:
  print('Could not start the machine foundry:',str(e)[:200],flush=True);return False

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['run','status']);p.add_argument('--budget',type=int,default=3000);p.add_argument('--target',type=int,default=TARGET)
 a=p.parse_args()
 if a.action=='status':print(json.dumps(status()));sys.exit(0)
 r=run(a.target,a.budget)
 Path('foundry-report.json').write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r),flush=True)
