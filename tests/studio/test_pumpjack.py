"""The pumpjack linkage must close exactly, the rod must move straight up and down, and the carrier never hits the well head."""
import math,unittest
import numpy as np
from studio_lib import pumpjack as p
from studio_lib.machine_writer import fixture_tl

class PumpjackTests(unittest.TestCase):
    def test_pitman_arm_keeps_its_length_at_every_crank_angle(self):
        for f in np.linspace(0,2*math.pi,90):
            self.assertLess(abs(math.dist(p.tail_point(p.beam_angle(f)),p.crank_pin(f))-p.PIT),1e-9)

    def test_beam_swing_and_rod_stroke_are_sensible(self):
        th=[p.beam_angle(f) for f in np.linspace(0,2*math.pi,180)]
        self.assertLess(max(abs(x) for x in th),math.radians(25))
        self.assertGreater(p.HEAD*(max(th)-min(th)),1.0)
        self.assertGreater(2.8-p.HEAD*max(th),1.7)   # carrier bar stays above the stuffing box

    def test_one_stroke_per_crank_turn(self):
        tl=fixture_tl();a=p.state(tl['beats'][5]['start'],tl);b=p.state(tl['beats'][5]['end']-1e-9,tl)
        self.assertAlmostEqual(b['crank']-a['crank'],2*math.pi,places=6);self.assertAlmostEqual(b['rod'],a['rod'],places=6)

if __name__=='__main__':unittest.main()
