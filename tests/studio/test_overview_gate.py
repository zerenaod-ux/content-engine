import json,tempfile,unittest
from pathlib import Path
from studio_lib import director


class OverviewGateTests(unittest.TestCase):
    def test_gate_accepts_exactly_what_verify_overview_writes(self):
        from studio_lib.registry import REGISTRY
        key='stapler'
        tl={'beats':[{'start':i*6,'end':(i+1)*6,'action':a,'camera':'wide' if i in (0,7) else 'mechanism','say':'x'} for i,a in enumerate(REGISTRY[key]['actions'])],'duration':48,'motion_policy':'fixture'}
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(director.verify_overview({'mechanism':key},tl,Path(d)),[])
            samples=json.loads((Path(d)/'overview-checks.json').read_text())['samples']
        self.assertEqual(len(samples),len(director.OVERVIEW_SAMPLES))

    def test_gate_uses_the_shared_sample_count(self):
        text=(Path(director.__file__).parent/'quality_gate.py').read_text()
        self.assertIn('len(OVERVIEW_SAMPLES)',text)
        self.assertNotIn('len(samples)!=4',text)


if __name__=='__main__':
    unittest.main()
