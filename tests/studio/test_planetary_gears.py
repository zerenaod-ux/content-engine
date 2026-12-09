"""The planetary gear set must stay meshed in every frame: no tooth of a planet may pass through the sun or the ring."""
import math,unittest
import numpy as np
from PIL import Image,ImageDraw
from studio_lib import planetary_gears as g, parts_rich as P
from studio_lib.machine_writer import fixture_tl

S=300;C=S*3
def poly(prof,cx,cz):return [(C/2+S*(cx+r*math.cos(a)),C/2+S*(cz+r*math.sin(a))) for a,r in prof]
def mask(pts):
    im=Image.new('L',(C,C),0);ImageDraw.Draw(im).polygon(pts,fill=1);return np.array(im,bool)
def overlaps(t,shift=0.):
    p=g.state(t,fixture_tl());sun=-p['sun'];car=-p['carrier'];ra=g.ring_angle(sun,car)
    sunm=mask(poly(P.tooth_profile(g.ZS,g.RS,sun,tip=g.ADD/g.RS,root=g.DED/g.RS),0,0))
    free=mask(poly([(a,2*g.RR-r) for a,r in P.tooth_profile(g.ZR,g.RR,ra,tip=g.DED/g.RR,root=g.ADD/g.RR)],0,0))
    out=[]
    for k in range(3):
        beta=car+k*2*math.pi/3;x,z=g.ARM*math.cos(beta),g.ARM*math.sin(beta)
        pm=mask(poly(P.tooth_profile(g.ZP,g.RP,g.planet_angle(sun,beta)+shift,tip=g.ADD/g.RP,root=g.DED/g.RP),x,z))
        out.append((int((pm&sunm).sum()),int((pm&~free).sum())))
    return out

class PlanetaryMeshTests(unittest.TestCase):
    def test_teeth_never_collide(self):
        for t in np.linspace(0,47.9,25):
            for sun,ring in overlaps(t):
                self.assertLess(sun,60,t);self.assertLess(ring,60,t)

    def test_wrong_phase_would_be_caught(self):
        self.assertGreater(max(s for s,_ in overlaps(20.,math.pi/g.ZP)),500)

    def test_ring_is_held_and_carrier_is_slower(self):
        tl=fixture_tl()
        for t in (5.,20.,40.):
            p=g.state(t,tl);self.assertAlmostEqual(g.ring_angle(-p['sun'],-p['carrier']),g.RING0,places=9)
        p=g.state(20.,tl);self.assertAlmostEqual(p['carrier']/p['sun'],18/60)

if __name__=='__main__':unittest.main()
