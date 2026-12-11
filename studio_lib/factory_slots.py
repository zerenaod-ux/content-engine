"""Reconcile three Chicago-time daily outputs; never approve or publish media."""
import argparse,datetime,json,os,re,time
from zoneinfo import ZoneInfo
from studio_lib.service_queue import github,read_document,write_document
from studio_lib.registry import REGISTRY
from studio_lib import novelty
TZ=ZoneInfo('America/Chicago')
SLOTS=((3,5),(11,5),(19,5))
STATE='data/operations/factory-control.json'

def closed_tags(issues):
 """Tags of videos whose review card is closed (approved or skipped) even when the app index has not recorded them (2026-11-26: 3 decided videos still counted as waiting and froze the factory)."""
 out=set()
 for i in issues if isinstance(issues,list) else []:
  if isinstance(i,dict) and i.get('state')=='closed' and not i.get('pull_request'):out.update(re.findall(r'release (ce-\d{8}-\d{4})',str(i.get('body') or '')))
 return out

def pending_review(videos,index_items,now=None,days=14,closed=()):
 """Recent generated videos the owner has not decided yet (not in the review index and no closed review card)."""
 now=now or datetime.datetime.now(datetime.timezone.utc);decided={i.get('tag') for i in index_items if isinstance(i,dict)}|set(closed);n=0
 for row in videos:
  m=re.fullmatch(r'ce-(\d{8})-(\d{4})',str(row.get('tag','')))
  if not m or row['tag'] in decided:continue
  stamped=datetime.datetime.strptime(''.join(m.groups()),'%Y%m%d%H%M').replace(tzinfo=datetime.timezone.utc)
  if (now-stamped).days<=days:n+=1
 return n

def decision(now,videos,available,active=False,pending=0,cap=None):
 now=now.astimezone(TZ);due=sum((now.hour,now.minute)>=(h,m) for h,m in SLOTS)
 today=[]
 for row in videos:
  match=re.fullmatch(r'ce-(\d{8})-(\d{4})',str(row.get('tag','')))
  if not match:continue
  stamped=datetime.datetime.strptime(''.join(match.groups()),'%Y%m%d%H%M').replace(tzinfo=datetime.timezone.utc).astimezone(TZ)
  if stamped.date()==now.date():today.append(row['tag'])
 ready=len(set(today));remaining=max(0,due-ready)
 held=cap is not None and pending>=cap
 if active:reason='A generation run is already active'
 elif held and remaining:reason=f'Waiting for owner review of {pending} videos before making more'
 elif remaining and not available:reason='No unused supported visuals remain'
 elif due==0:reason='Waiting for the next scheduled slot'
 elif ready>=3:reason='Daily target reached'
 elif not remaining:reason='All currently due slots have output'
 else:reason='A due generation slot needs a fresh video'
 return {'business_day':now.date().isoformat(),'timezone':'America/Chicago','slots':['03:05','11:05','19:05'],'due_slots':due,'ready_today':ready,'daily_target':3,'unused_visuals':len(available),'should_build':bool(remaining and available and not active and not held),'reason':reason,'pending_review':pending}

def available_visuals(catalog,rows,owner=None):
 """Machines already in stock and never shown. 2026-12-08: an untried idea is no longer counted as
 available; that made every build start, fail to invent a machine and retry. The machine foundry
 (studio_lib/machine_foundry.py) fills the stock on its own schedule."""
 return novelty.available_pairs(catalog,rows,owner)

def snapshot(exclude_run=None):
 now=datetime.datetime.now(datetime.timezone.utc)
 videos,_=read_document('data/scenes/videos.json',None)
 if not isinstance(videos,list):raise ValueError('Daily output history unavailable; refusing to guess quota')
 runs=github('actions/runs?per_page=60')['workflow_runs']
 active=any(r.get('name')=='how-it-ticks-factory' and str(r.get('id'))!=str(exclude_run) and r.get('status') in (('in_progress',) if exclude_run else ('queued','in_progress','waiting','requested','pending')) for r in runs)
 # 2026-11-23 owner: kit-recipe fallback PAUSED; hand-built machines now give many stories each (machines/meta/stories.json)
 available=available_visuals(REGISTRY,novelty.records())
 from studio_lib import stories
 index,_=read_document('data/scenes/review/index.json',{});items=index.get('items',[]) if isinstance(index,dict) else []
 cap=int(stories._data().get('max_review_backlog',3)) if stories.enabled() else None
 try:closed=closed_tags(github('issues?state=closed&labels=scene-review&per_page=100'))
 except Exception:closed=set()   # fail soft: fall back to the index alone
 return decision(now,videos,available,active,pending_review(videos,items,now,closed=closed),cap)

def admit():
 scheduled=os.environ.get('GITHUB_EVENT_NAME')=='schedule' or os.environ.get('CE_AUTOMATIC_SLOT')=='true'
 result=snapshot(os.environ.get('GITHUB_RUN_ID')) if scheduled else {'should_build':True,'reason':'Explicitly requested system-generated sample or unfinished recovery'}
 if scheduled and not result.get('should_build') and result.get('reason','').startswith(('Daily target reached','All currently due slots','Waiting for the next scheduled slot','Waiting for owner review')):
  # 2026-12-11: the owner asked for 30 hand-written videos in one day. The daily target (3) stopped the chain after a
  # failed run's retry came back as an automatic slot. While an unused machine still has an authored plan, keep building.
  try:
   from studio_lib import authored
   from studio_lib.registry import REGISTRY as _R
   if authored.pick(novelty.available_pairs(_R,novelty.records())):
    result=dict(result,should_build=True,reason='Owner-requested authored plans remain; the daily target does not apply to them')
  except Exception as e:print('authored check skipped:',e,flush=True)
 from studio_lib import machine_spec
 machine_spec.ensure_loaded()
 if machine_spec._STATE.get('problems'):print('machine files that did not load:',json.dumps(machine_spec._STATE['problems'])[:600],flush=True)
 no_machine=not available_visuals(REGISTRY,novelty.records(),os.environ.get('GITHUB_RUN_ID'))
 if no_machine and result['should_build']:
  result=dict(result,should_build=False,reason='Waiting for the machine foundry: no unused machine is ready')
 output=os.environ.get('GITHUB_OUTPUT')
 if output:
  with open(output,'a') as f:f.write('should_build='+str(result['should_build']).lower()+'\n')
 if no_machine:
  from studio_lib import machine_foundry
  machine_foundry.kick()
 if not result['should_build']:
  from studio_lib.recovery import record
  state='waiting_for_machine' if no_machine else ('held_for_novelty' if not result.get('unused_visuals',1) else 'idle')
  try:record('daily-short',result['reason'],state=state,reason=result['reason'],retryable=False)
  except Exception as e:print('could not record the hold:',str(e)[:160],flush=True)
 print(json.dumps(result),flush=True)
 return result

def watch():
 policy,_=read_document('publish/factory-policy.json',{})
 if not isinstance(policy,dict) or policy.get('enabled') is not True:
  print('Daily catch-up is staged; regular scheduled generation is unchanged',flush=True);return {'enabled':False}
 result=snapshot();old,sha=read_document(STATE,{})
 if not result.get('unused_visuals'):
  from studio_lib import machine_foundry
  machine_foundry.kick()
 if not isinstance(old,dict):raise ValueError('Factory reconciliation record is malformed')
 day=result['business_day'];attempts=int(old.get('dispatches',0)) if old.get('business_day')==day else 0
 pending=old.get('requested_at',0) if old.get('business_day')==day else 0
 if result['should_build'] and pending and time.time()-float(pending)<600:result.update(should_build=False,reason='A catch-up dispatch was just requested')
 if result['should_build'] and attempts>=6:result.update(should_build=False,reason='Daily bounded catch-up attempts exhausted; inspect the visible failures')
 # Wait for known temporary recovery instead of wasting another fresh subject.
 latest,_=read_document('data/operations/latest.json',{})
 job=latest.get('jobs',{}).get('daily-short',{}) if isinstance(latest,dict) else {}
 if result['should_build'] and job.get('state')=='waiting_to_resume' and job.get('retryable'):result.update(should_build=False,reason='The system is retaining an unfinished temporary-failure recovery')
 report=dict(result,dispatches=attempts,requested_at=pending,checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
 if result['should_build']:
  report.update(dispatches=attempts+1,requested_at=time.time())
  write_document(STATE,report,sha,'Reserve one bounded missing daily factory dispatch')
  github('actions/workflows/how-it-ticks-factory.yml/dispatches','POST',{'ref':'main','inputs':{'topic':'auto','automatic_slot':'true'}})
  print('Requested one missing automatic generation slot; no approval or publishing action',flush=True)
 else:write_document(STATE,report,sha,'Record daily generation capacity and next required work')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['admit','watch']);a=p.parse_args();admit() if a.action=='admit' else watch()
