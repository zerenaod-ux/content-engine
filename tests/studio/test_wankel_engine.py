"""The Wankel rotor must stay inside its housing with all three tips on the wall, turning one third as far as the shaft,
and its internal gear must mesh with the fixed gear (a half-tooth error would be caught)."""
import math,unittest
import numpy as np
from PIL import Image,ImageDraw
from studio_lib import wankel_engine as w, parts_rich as P
from studio_lib.machine_writer import fixture_tl
S=220;C=S*5
def mask(pts):
    im=Image.new('L',(C,C),0);ImageDraw.Draw(im).polygon([(C/2+S*x,C/2+S*z) for x,z in pts],fill=1);return np.array(im,bool)
def gear_clash(shaft,shift=0.):
    cx,cz=w.rotor_center(shaft)
    free=mask([(cx+r*math.cos(a),cz+r*math.sin(a)) for a,r in [(a,2*w.RI-r) for a,r in P.tooth_profile(w.ZI,w.RI,shaft/3,tip=1.15*w.MOD/w.RI,root=.95*w.MOD/w.RI)]])
    fx=mask([(r*math.cos(a),r*math.sin(a)) for a,r in P.tooth_profile(w.ZF,w.RF,w.FIXED0+shift,tip=.95*w.MOD/w.RF,root=1.15*w.MOD/w.RF)])
    return int((fx&~free).sum())

class WankelTests(unittest.TestCase):
    def test_rotor_stays_inside_and_tips_ride_the_wall(self):
        hous=mask([w.housing_point(k*2*math.pi/720) for k in range(720)])
        wall=[w.housing_point(k*2*math.pi/3000) for k in range(3000)]
        for sh in np.linspace(0,6*math.pi,40):
            out,tips=w.rotor_outline(sh,30);self.assertLess(int((mask(out)&~hous).sum()),20)
            for x,z in tips:self.assertLess(min(math.hypot(x-a,z-b) for a,b in wall),.005)

    def test_gears_mesh_and_a_wrong_phase_is_caught(self):
        for sh in np.linspace(0,6*math.pi,25):self.assertLess(gear_clash(sh),30)
        self.assertGreater(gear_clash(0.,math.pi/w.ZF),500)

    def test_rotor_turns_a_third_of_the_shaft(self):
        p=w.state(20.,fixture_tl());self.assertAlmostEqual(p['rotor']*3,p['shaft'])
        self.assertEqual(w.ZI*2,w.ZF*3)

if __name__=='__main__':unittest.main()
