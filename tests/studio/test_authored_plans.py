"""2026-12-11: hand-written plans skip the AI, so they must pass the same narration rules the AI's plans pass."""
import unittest
from studio_lib import machine_spec as ms,authored
from studio_lib.director import COMPONENTS,validate
from studio_lib import short_format as SF

class AuthoredPlans(unittest.TestCase):
 def test_every_authored_plan_passes_the_narration_rules(self):
  ms.load_all(COMPONENTS)
  rows=authored.load();self.assertTrue(rows)
  for r in rows:
   with self.subTest(mechanism=r['mechanism']):
    SF.use(r.get('format','legacy'))   # 2026-12-13: a "long" plan uses the one-minute rules
    try:self.assertEqual(validate(authored.plan(r)),[])
    finally:SF.use('short')
 def test_one_plan_per_machine_and_topic(self):
  rows=authored.load()
  self.assertEqual(len({r['mechanism'] for r in rows}),len(rows))
  self.assertEqual(len({r['topic'] for r in rows}),len(rows))
 def test_pick_takes_only_unused_machines(self):
  rows=[{'mechanism':'a','topic':'t a','plan':{}},{'mechanism':'b','topic':'t b','plan':{}}]
  self.assertEqual(authored.pick([('b',None)],rows)['mechanism'],'b')
  self.assertIsNone(authored.pick([('c',None)],rows))
  self.assertIsNone(authored.pick([('a','some-story')],rows))   # a story re-use is not an unused machine
 def test_audit_file_marks_the_hand_check(self):
  import tempfile,json
  from pathlib import Path
  with tempfile.TemporaryDirectory() as d:
   authored.write_audit(d);data=json.loads((Path(d)/'narration-critique.json').read_text())
   self.assertEqual(data['errors'],[]);self.assertIn('no AI call',data['auditor'])
