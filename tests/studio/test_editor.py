import copy,json,tempfile,unittest
from pathlib import Path
from studio_lib import editor
FACTS=['f%d'%i for i in range(8)]
PLAN={'title':'Why a thing works well','hook':'Lift heavy loads easily','beats':[{'action':a,'say':'old line %d'%i} for i,a in enumerate(['intro','cutaway','drive','response','hold','repeat','limit','payoff'])]}
NEW={'title':'Why One Small Pull Lifts Double','hook':'One finger, one engine?','lines':['new rope line %d goes here'%i for i in range(8)]}
class Editor(unittest.TestCase):
 def run_it(self,answers,validate=lambda p:[]):
  answers=list(answers)
  def call(*a,**k):
   r=answers.pop(0)
   if isinstance(r,Exception):raise r
   return r
  with tempfile.TemporaryDirectory() as d:
   plan=editor.improve(copy.deepcopy(PLAN),FACTS,validate,call,d,transitions={'cutaway'},anchors={'cutaway':'rope'});return plan,json.loads((Path(d)/'script-editor.json').read_text())
 def judge(self,n):return {'curiosity':n,'clarity':n,'payoff':n,'weak':[],'hook_problem':''}
 def test_better_valid_script_replaces_a_dull_one_and_gets_a_spoken_cue(self):
  plan,_=self.run_it([self.judge(5),NEW,self.judge(9)]);self.assertEqual(plan['hook'],NEW['hook']);cue=plan['beats'][1]['motion_cue'];self.assertIn('rope',cue);self.assertIn(cue,plan['beats'][1]['say']);self.assertNotIn('motion_cue',plan['beats'][2])
  self.assertEqual([b['action'] for b in plan['beats']],[b['action'] for b in PLAN['beats']])
 def test_worse_or_invalid_rewrite_never_replaces_the_accepted_script(self):
  self.assertEqual(self.run_it([self.judge(6),NEW,self.judge(4),NEW,self.judge(6)])[0],PLAN)
  self.assertEqual(self.run_it([self.judge(5),NEW,NEW],validate=lambda p:['bad'])[0],PLAN)
  self.assertEqual(self.run_it([self.judge(5),{'lines':[]},{'lines':None}])[0],PLAN)
 def test_busy_ai_keeps_the_accepted_script(self):
  plan,log=self.run_it([RuntimeError('HTTP 429')]);self.assertEqual(plan,PLAN);self.assertIn('stopped',log)
 def test_a_dull_hook_is_rewritten_even_when_the_judge_is_generous(self):
  self.assertEqual(self.run_it([self.judge(9),NEW,self.judge(10)])[0]['hook'],NEW['hook'])
