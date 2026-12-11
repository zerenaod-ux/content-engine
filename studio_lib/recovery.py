"""Persist readable job stages and retry only known temporary failures."""
import argparse,datetime,json,os,random,subprocess,sys,time,urllib.error
from pathlib import Path
from studio_lib.service_queue import read_document,write_document,github
LABELS={'selection':'Selecting a new topic','planning':'Writing and checking narration','voice':'Generating narration','render':'Rendering animation','audio':'Checking finished audio','delivery':'Sending to Studio','ready':'Rendered; Studio delivery pending','delivered':'In Studio; owner review required','queued':'Waiting for shared services'}

def classify_failure(text,attempt):
 lower=text.lower()
 if any(x in lower for x in ('no-repeat policy','no unused supported visual','no unused machine is ready','visual setup already used','completed-video regeneration','completed-video replacement','no uncovered full-format','no uncovered supported component','unregistered visual family')):
  return {'retryable':False,'next_retry_at':None,'reason':'No-repeat hold: a genuinely new idea and unused visual setup are required','state':'held_for_novelty'}
 transient=any(x in lower for x in ('noaudioreceived','serviceunavailable','servicebusy','cooldown active','timed out','timeout','http error 429','http 429','http error 503','connection reset','free request/time budget exhausted'))
 permanent=any(x in lower for x in ('http 413','request too large','unsupported','script failed bounded validation','outside required duration','essential parts leave the frame','complete-output gate rejected'))   # a gate verdict is not a busy service (2026-12-08)
 retry=transient and not permanent and attempt<4
 return {'retryable':retry,'next_retry_at':time.time()+(2700 if '429' in lower else 900) if retry else None,'reason':'Temporary service or capacity failure' if transient and not permanent else 'Needs a code, content or configuration correction','state':'waiting_to_resume' if retry else 'needs_attention'}

def record(kind,stage,**extra):
 if not os.environ.get('GH_TOKEN'):return
 run=str(os.environ.get('CE_OPERATION_RUN',os.environ['GITHUB_RUN_ID']))
 if not run.isdigit():raise ValueError('Invalid production run reference')
 data={'run_id':run,'attempt':int(os.environ.get('CE_OPERATION_ATTEMPT',os.environ.get('GITHUB_RUN_ATTEMPT','1'))),'kind':kind,'stage':stage,'label':LABELS.get(stage,stage),'updated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_branch':os.environ.get('CE_OPERATION_BRANCH',os.environ.get('GITHUB_REF_NAME')),'owner_approved':False,**extra}
 for path,merge in [('data/operations/jobs/'+run+'.json',False),('data/operations/latest.json',True)]:
  for retry in range(5):
   old,sha=read_document(path,{})
   if merge:
    old.setdefault('jobs',{})[kind]=data;payload=old
   else:payload=data
   try:write_document(path,payload,sha,'Update '+kind+' production stage');break
   except urllib.error.HTTPError as e:
    if e.code not in (409,422) or retry==4:raise
    time.sleep(1+retry*2+random.random()*2)   # 2026-12-11: busy main branch gave 5 conflicts in 5 s and killed run 48696788459

def execute(kind,command,success_stage='ready'):
 record(kind,'selection',state='running');process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
 tail=[];last_stage=None
 for line in process.stdout:
  print(line,end='',flush=True);tail=(tail+[line])[-100:]
  if line.startswith('CE_STAGE='):
   last_stage=line.strip().split('=',1)[1]
   # A progress label is informational; losing a write race must not kill the production it describes (2026-12-11).
   try:record(kind,last_stage,state='running')
   except urllib.error.HTTPError as e:print('Progress label not saved (HTTP %s); production continues'%e.code,flush=True)
 status=process.wait()
 if status:
  info=classify_failure(''.join(tail),int(os.environ.get('GITHUB_RUN_ATTEMPT','1')))
  if kind=='self-test' and os.environ.get('CE_RECOVERY_TEST')=='1' and info['retryable']:info['next_retry_at']=time.time()
  record(kind,'No-repeat hold' if info.get('state')=='held_for_novelty' else 'Stopped',**info)
 else:record(kind,'delivered' if last_stage=='delivered' else success_stage,state='awaiting_review' if last_stage=='delivered' else 'rendered' if success_stage=='ready' else 'running')
 return status

RETRY_WINDOW_HOURS=48

def retry_candidates(root='data/operations/jobs',now=None):
 """Shortlist due retries from this job's own checkout, using no GitHub requests.

 Reading every saved job through the API cost one request per file (303 files on 2026-12-08), so a burst of recovery
 runs can spend the hourly allowance that builds also need. The caller re-reads each shortlisted record before acting.
 Delays are at most 45 minutes and attempts stop at 4, so a record untouched for 48 hours is history, not a pending retry."""
 now=time.time() if now is None else now;out=[]
 for path in sorted(Path(root).glob('*.json')):
  try:
   data=json.loads(path.read_text())
   if not isinstance(data,dict) or data.get('retryable') is not True or (data.get('next_retry_at') or float('inf'))>now:continue
   updated=datetime.datetime.fromisoformat(data['updated_at']).timestamp()
  except (ValueError,KeyError,TypeError,OSError) as e:print('Skipped unreadable job record '+path.name+': '+str(e)[:120],flush=True);continue
  if now-updated<=RETRY_WINDOW_HOURS*3600:out.append(path.as_posix())
 return out

def watch():
 # One coordinator workflow is serialized; a successful rerun removes eligibility
 # by overwriting its record. Never repeats a successful publishing operation.
 for path in retry_candidates():
  item={'path':path}
  try:record_data,record_sha=read_document(path,{})
  except urllib.error.HTTPError as e:
   if e.code not in (403,429):raise
   print('GitHub request limit reached; retries wait for the next check',flush=True);return
  if not record_data.get('retryable') or (record_data.get('next_retry_at') or float('inf'))>time.time():continue
  run=github('actions/runs/'+str(record_data['run_id']))
  if run['status']!='completed' or run['conclusion']!='failure':continue
  if (run['head_branch'],run['name']) not in [('studio-cinematic-proof','Cinematic system comparison (not posted)'),('studio-cinematic-proof','Original How It Ticks full video'),('main','Original How It Ticks full video'),('main','how-it-ticks-factory'),('main','Recovery self-test')]:continue
  if run['name']!='Recovery self-test':
   compatible=run['head_branch']=='main' and bool(run.get('head_sha'))
   if compatible:
    try:compatible=isinstance(github('contents/studio_lib/novelty.py?ref='+run['head_sha']),dict)
    except urllib.error.HTTPError as e:
     if e.code!=404:raise
     compatible=False
   if not compatible:
    record_data.update(retryable=False,next_retry_at=None,state='held_for_novelty',reason='Legacy media retry retired by the permanent no-repeat policy')
    write_document(item['path'],record_data,record_sha,'Hold legacy retry instead of regenerating prior visuals')
    continue
  if int(run.get('run_attempt',1))>=4:continue
  github('actions/runs/'+str(run['id'])+'/rerun-failed-jobs','POST',{})
  print('Requested bounded recovery of '+record_data['kind']+' from its saved stages',flush=True)

def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
 run=sub.add_parser('run');run.add_argument('--kind',required=True);run.add_argument('--success-stage',default='ready');run.add_argument('command',nargs=argparse.REMAINDER)
 sub.add_parser('watch')
 stage=sub.add_parser('stage');stage.add_argument('--kind',required=True);stage.add_argument('--stage',required=True)
 a=p.parse_args()
 if a.action=='watch':watch();return
 if a.action=='stage':record(a.kind,a.stage,state='awaiting_review' if a.stage=='delivered' else 'running');return
 command=a.command[1:] if a.command and a.command[0]=='--' else a.command
 if not command:raise ValueError('Missing production command')
 raise SystemExit(execute(a.kind,command,a.success_stage))
if __name__=='__main__':main()
