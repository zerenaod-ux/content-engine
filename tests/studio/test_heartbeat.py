import unittest
from unittest.mock import patch
from studio_lib import heartbeat, machine_foundry

class HeartbeatTests(unittest.TestCase):
    def test_ensure_does_not_start_a_second_heartbeat(self):
        with patch.object(heartbeat,'_github',side_effect=lambda p,m='GET',b=None:{'workflow_runs':[{'id':1,'status':'in_progress'}]}) as g:
            self.assertFalse(heartbeat.ensure())
        self.assertEqual(g.call_count,1)

    def test_ensure_starts_one_when_none_runs(self):
        calls=[]
        def gh(p,m='GET',b=None):
            calls.append((p,m));return {'workflow_runs':[{'id':5,'status':'in_progress'}]} if m=='GET' else {}
        with patch.object(heartbeat,'_github',side_effect=gh):
            self.assertTrue(heartbeat.ensure(exclude=5))
        self.assertEqual(calls[-1],('actions/workflows/heartbeat.yml/dispatches','POST'))

    def test_tick_survives_errors_and_only_kicks_foundry_when_low(self):
        with patch('studio_lib.factory_slots.watch',side_effect=RuntimeError('boom')), patch.object(machine_foundry,'ready_machines',return_value=['a']*20), patch.object(machine_foundry,'kick') as kick:
            r=heartbeat.tick()
        self.assertIn('factory_error',r);kick.assert_not_called()
        with patch('studio_lib.factory_slots.watch',return_value={}), patch.object(machine_foundry,'ready_machines',return_value=[]), patch.object(machine_foundry,'kick',return_value=True) as kick:
            heartbeat.tick()
        kick.assert_called_once_with(min_gap=20*3600)

    def test_run_sleeps_between_ticks(self):
        naps=[]
        with patch.object(heartbeat,'tick'):heartbeat.run(3,sleep=naps.append)
        self.assertEqual(naps,[heartbeat.TICK]*2)

if __name__=='__main__':unittest.main()
