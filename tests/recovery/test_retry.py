import unittest
from studio_lib.recovery import classify_failure
class RetryTests(unittest.TestCase):
 def test_temporary_failures_get_a_wait_and_bounded_resume(self):
  for message in ('NoAudioReceived','ServiceUnavailable HTTP 429','ServiceBusy'):
   r=classify_failure(message,1);self.assertTrue(r['retryable']);self.assertIsNotNone(r['next_retry_at'])
   self.assertFalse(classify_failure(message,4)['retryable'])
 def test_invalid_content_and_oversized_requests_are_not_blindly_retried(self):
  for message in ('ServiceUnavailable HTTP 413 request too large','unsupported topic','script failed bounded validation'):
   self.assertFalse(classify_failure(message,1)['retryable'])
 def test_no_repeat_hold_is_not_retried_as_a_service_outage(self):
  result=classify_failure('Permanent no-repeat policy: visual setup already used; HTTP 429 earlier in the log',1)
  self.assertFalse(result['retryable']);self.assertEqual(result['state'],'held_for_novelty')

class WatcherTests(unittest.TestCase):
 def test_only_due_failed_authorized_jobs_are_resumed(self):
  import time
  from unittest.mock import patch
  from studio_lib.recovery import watch
  record={'retryable':True,'next_retry_at':time.time()-1,'run_id':'123','kind':'short'}
  for branch,name,status,result,expected in [('studio-cinematic-proof','Cinematic system comparison (not posted)','completed','failure',False),('main','how-it-ticks-factory','completed','failure',True),('main','how-it-ticks-publisher','completed','failure',False),('main','how-it-ticks-factory','completed','success',False),('unknown','how-it-ticks-factory','completed','failure',False)]:
   calls=[]
   def api(path,method='GET',body=None):
    calls.append((path,method))
    if path.startswith('contents/studio_lib/novelty.py'):return {'sha':'policy'}
    if path.startswith('contents/'):return [{'type':'file','path':'data/operations/jobs/123.json'}]
    if method=='POST':return {}
    return {'id':123,'head_branch':branch,'name':name,'status':status,'conclusion':result,'run_attempt':1,'head_sha':'policy-source'}
   with patch('studio_lib.recovery.retry_candidates',return_value=['data/operations/jobs/123.json']),patch('studio_lib.recovery.github',side_effect=api),patch('studio_lib.recovery.read_document',return_value=(dict(record),'sha')),patch('studio_lib.recovery.write_document'):watch()
   self.assertEqual(any(method=='POST' for _,method in calls),expected)

class RequestBudgetTests(unittest.TestCase):
 def test_hundreds_of_finished_jobs_cost_no_requests(self):
  import datetime,json,tempfile,time
  from pathlib import Path
  from unittest.mock import patch
  from studio_lib import recovery
  now=time.time();stamp=lambda hours:datetime.datetime.fromtimestamp(now-hours*3600,datetime.timezone.utc).isoformat()
  due={'retryable':True,'next_retry_at':now-60,'updated_at':stamp(1)}
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder)
   for i in range(300):(root/f'{i}.json').write_text(json.dumps({'retryable':False,'next_retry_at':None,'updated_at':stamp(1)}))
   (root/'old.json').write_text(json.dumps({**due,'updated_at':stamp(72)}))
   (root/'later.json').write_text(json.dumps({**due,'next_retry_at':now+600}))
   (root/'broken.json').write_text('{')
   self.assertEqual(recovery.retry_candidates(root,now),[])
   with patch('studio_lib.recovery.retry_candidates',return_value=recovery.retry_candidates(root,now)),patch('studio_lib.recovery.github') as api,patch('studio_lib.recovery.read_document') as read:recovery.watch()
   api.assert_not_called();read.assert_not_called()
   (root/'due.json').write_text(json.dumps(due))
   self.assertEqual(recovery.retry_candidates(root,now),[(root/'due.json').as_posix()])
 def test_a_record_fixed_since_checkout_is_not_retried(self):
  from unittest.mock import patch
  from studio_lib import recovery
  with patch('studio_lib.recovery.retry_candidates',return_value=['data/operations/jobs/123.json']),patch('studio_lib.recovery.read_document',return_value=({'retryable':False},'sha')),patch('studio_lib.recovery.github') as api:recovery.watch()
  api.assert_not_called()
 def test_cancelled_factory_runs_do_not_start_recovery(self):
  from pathlib import Path
  text=(Path(__file__).resolve().parents[2]/'.github/workflows/ce-recovery.yml').read_text()
  self.assertIn("github.event.workflow_run.conclusion != 'cancelled'",text)

class LimitTests(unittest.TestCase):
 def test_request_limit_waits_instead_of_failing(self):
  import urllib.error
  from unittest.mock import patch
  from studio_lib import recovery
  err=urllib.error.HTTPError('u',403,'Forbidden',{},None)
  with patch('studio_lib.recovery.retry_candidates',return_value=['data/operations/jobs/1.json']),patch('studio_lib.recovery.read_document',side_effect=err),patch('studio_lib.recovery.github') as api:recovery.watch()
  api.assert_not_called()

class ProgressLabelTests(unittest.TestCase):
 def test_a_lost_progress_write_does_not_stop_production(self):
  import sys,urllib.error
  from unittest.mock import patch
  from studio_lib import recovery
  calls=[]
  def record(kind,stage,**extra):
   calls.append(stage)
   if stage=='planning':raise urllib.error.HTTPError('u',409,'Conflict',{},None)
  with patch('studio_lib.recovery.record',side_effect=record):
   status=recovery.execute('daily-short',[sys.executable,'-c',"print('CE_STAGE=planning');print('CE_STAGE=voice')"])
  self.assertEqual(status,0);self.assertEqual(calls,['selection','planning','voice','ready'])
 def test_other_write_errors_still_stop_the_record(self):
  import urllib.error
  from unittest.mock import patch
  from studio_lib import recovery
  with patch.dict('os.environ',{'GH_TOKEN':'x','GITHUB_RUN_ID':'1'}),patch('studio_lib.recovery.read_document',return_value=({},'sha')),patch('studio_lib.recovery.write_document',side_effect=urllib.error.HTTPError('u',500,'err',{},None)):
   with self.assertRaises(urllib.error.HTTPError):recovery.record('daily-short','planning')
