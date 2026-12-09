"""Heartbeat: a reliable clock for the factory (2026-12-09).

GitHub's own timers barely fire on this repo: over three days the 15-minute recovery job ran 9 times out of about 288,
and the three daily video slots ran 5 times out of 9. So the system was often never woken up.

The heartbeat job runs for about 5 h 40 min. Every TICK seconds it starts a due video slot (factory_slots.watch, which
already limits itself to the daily target and six bounded catch-ups) and keeps the machine foundry going while the stock
is low. At the end it starts the next heartbeat. Any other timer that does fire calls `ensure`, which restarts the
heartbeat if none is queued or running. Nothing here approves or publishes anything.
"""
import argparse,datetime,json,sys,time
TICK=600
ROUNDS=34
WORKFLOW='heartbeat.yml'
ACTIVE=('queued','in_progress','waiting','requested','pending')

def _github(path,method='GET',body=None):
 from studio_lib.service_queue import github
 return github(path,method,body)

def running(exclude=None):
 runs=_github('actions/workflows/%s/runs?per_page=10'%WORKFLOW).get('workflow_runs',[])
 return [r for r in runs if r.get('status') in ACTIVE and str(r.get('id'))!=str(exclude or '')]

def ensure(exclude=None):
 """Start a heartbeat unless one is already queued or running. Never raises."""
 try:
  if running(exclude):print('heartbeat already running',flush=True);return False
  _github('actions/workflows/%s/dispatches'%WORKFLOW,'POST',{'ref':'main'})
  print('started a heartbeat',flush=True);return True
 except Exception as e:
  print('could not check or start the heartbeat:',str(e)[:200],flush=True);return False

def tick():
 """One beat: start a due video slot, and keep the foundry going while the machine stock is low."""
 report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
 try:
  from studio_lib import factory_slots
  r=factory_slots.watch();report['factory']={k:r.get(k) for k in ('should_build','reason','unused_visuals','dispatches')}
 except Exception as e:report['factory_error']=str(e)[:200]
 try:
  from studio_lib import machine_foundry
  n=len(machine_foundry.ready_machines());report['ready_machines']=n
  # one foundry run a day at most: writing machines uses a lot of the free AI quota the video builds also need
  if n<machine_foundry.TARGET:report['foundry_started']=machine_foundry.kick(min_gap=20*3600)
 except Exception as e:report['foundry_error']=str(e)[:200]
 print(json.dumps(report),flush=True)
 return report

def run(rounds=ROUNDS,sleep=time.sleep):
 for i in range(rounds):
  tick()
  if i<rounds-1:sleep(TICK)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['run','tick','ensure']);p.add_argument('--rounds',type=int,default=ROUNDS);p.add_argument('--exclude')
 a=p.parse_args()
 if a.action=='run':run(a.rounds)
 elif a.action=='tick':tick()
 else:ensure(a.exclude)
