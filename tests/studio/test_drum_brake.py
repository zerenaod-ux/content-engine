"""The drum brake must be physically honest: linings never inside the iron, touching only when pushed, drum still while held."""
import unittest
import numpy as np
from studio_lib import drum_brake as d
from studio_lib.machine_writer import fixture_tl

class DrumBrakeTests(unittest.TestCase):
    def test_linings_touch_only_at_full_push(self):
        self.assertAlmostEqual(d.lining_gap(0.),d.LIN[0],places=6)
        self.assertGreaterEqual(d.lining_gap(1.),0.)
        self.assertLess(d.lining_gap(1.),.01)
        for p in np.linspace(0,1,11):self.assertGreaterEqual(d.lining_gap(p),0.)

    def test_drum_is_still_whenever_the_shoes_are_pressed_and_speed_is_continuous(self):
        tl=fixture_tl();ts=np.linspace(0,47.99,2400);st=[d.state(t,tl) for t in ts]
        speed=np.diff([s['drum'] for s in st])/np.diff(ts)
        self.assertLess(np.max(np.abs(np.diff(speed))),.05)   # no sudden jumps in speed
        dt=ts[1]-ts[0]
        # once stopped by the shoes, the drum stays still for as long as the linings touch it
        still=[abs(v) for t,s,v in zip(ts,st,speed) if t>=tl['beats'][3]['end'] and s['push']>.05 and t+dt<tl['beats'][6]['start']]
        self.assertTrue(still and max(still)<1e-6)

    def test_pistons_reach_the_shoe_tips(self):
        self.assertAlmostEqual(d.Z+d.TOP,d.shoe_top(1,0.)[1],places=6)

if __name__=='__main__':unittest.main()
