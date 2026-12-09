"""A resumed plan must be audited before voice and render, never for the first time after them."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from studio_lib import director

class Stop(Exception):pass
class ResumedAudit(unittest.TestCase):
 def resume(self,evidence,critique_result):
  order=[];plan={'mechanism':'stapler','title':'t','beats':[]}
  class Cp:
   key='k'
   def __init__(self,*a,**k):pass
   def load(self):return {'stage':'rendered','scene':plan,'contract_version':'v','timeline':{'kept':True}}
   def save(self,stage,scene,**f):order.append('save:'+stage);return {'stage':stage,'scene':scene,**f}
  def critique(p,out):order.append('critique');return critique_result.pop(0)
  def story(p):order.append('story');raise Stop
  with tempfile.TemporaryDirectory() as folder:
   if evidence is not None:(Path(folder)/'narration-critique.json').write_text(json.dumps(evidence))
   with patch.object(director,'require_supported'),patch.object(director.novelty,'reserve_new',return_value='f'),patch.object(director.novelty,'identity',return_value='f'),patch.object(director,'Checkpoint',Cp),patch.object(director,'validate',return_value=[]),patch.object(director,'scene_contract_version',return_value='v'),patch.object(director.narration_timing,'normalize_cues',side_effect=lambda p:p),patch.object(director,'STORY_VERSION',None),patch.object(director,'critique',side_effect=critique),patch.object(director,'plan_topic',side_effect=lambda *a,**k:order.append('repair') or plan),patch.object(director,'story_errors',side_effect=story):
    try:director.run('topic',folder)
    except Stop:pass
  return order
 def test_missing_audit_runs_before_voice_and_render(self):
  order=self.resume(None,[[]]);self.assertLess(order.index('critique'),order.index('story'))
 def test_rejected_narration_is_repaired_instead_of_discarding_a_video(self):
  order=self.resume(None,[['wrong'],[]]);self.assertEqual(order.count('critique'),2);self.assertLess(order.index('repair'),order.index('story'))
 def test_clean_audit_is_not_repeated(self):
  self.assertNotIn('critique',self.resume({'errors':[]},[]))
if __name__=='__main__':unittest.main()
