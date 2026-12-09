import math,os,unittest
from unittest.mock import patch
import numpy as np
from studio_lib import cinematic as c,director,parts_rich as P,hb
from studio_lib.mesh import Scene
@unittest.skipUnless(c.AVAILABLE,'renderer packages not installed')
class Cinematic(unittest.TestCase):
 def scene(self):return Scene(0,2.,(0,0,2.4),.2,elevation=5,lighting=True)
 def shot(self,build,**k):
  s=self.scene();build(s);return np.asarray(c.render(s,.3,(24,31,42),(26,44,72),.5,**k)).astype(int)
 def test_nearer_part_hides_the_farther_one_whatever_the_draw_order(self):
  red=lambda s:s.box((0,-1,2.4),(1,.2,1),(202,60,40));steel=lambda s:s.box((0,1,2.4),(1.6,.2,1.6),(186,198,206))
  a=self.shot(lambda s:(red(s),steel(s)));b=self.shot(lambda s:(steel(s),red(s)));self.assertLess(np.abs(a-b).mean(),.5)
  r,g,_=a[a.shape[0]*740//1280,a.shape[1]//2];self.assertGreater(r,g*1.5)
 def test_round_bar_is_shaded_smoothly_and_a_box_edge_stays_crisp(self):
  s=self.scene();P.tube(s,(-1,0,2.4),(1,0,2.4),.5,(186,198,206),n=16,cap=False);_,N,_,_,_=c.triangles(s.solids);flat=np.abs(N[:,0]-N[:,1]).max(1);self.assertGreater((flat>.05).mean(),.4)
  s=self.scene();s.box((0,0,2.4),(1,1,1),(186,198,206));_,N,_,_,_=c.triangles(s.solids);self.assertLess(np.abs(N[:,0]-N[:,1]).max(),1e-6)
 def test_clear_cover_shows_the_machine_behind_it(self):
  ball=lambda s:s.box((0,0,2.4),(1,1,1),(202,60,40));pane=[(np.array([(-1,-1,1.4),(1,-1,1.4),(1,-1,3.4),(-1,-1,3.4)],float),(94,110,122),0.)]
  img=self.shot(ball,clear=pane);r,g,_=img[img.shape[0]*740//1280,img.shape[1]//2];self.assertGreater(r,g*1.3)
 def test_same_input_gives_the_same_frame(self):
  f=lambda s:P.gear(s,(0,0,2.4),1.,14,.3,.4,(222,176,84));self.assertEqual(np.abs(self.shot(f)-self.shot(f)).max(),0)
 def test_screw_ridge_moves_one_pitch_per_turn(self):
  def ridge(phase):
   s=self.scene();hb.thread(s,-1,1,2.,0,.3,phase,.28);return np.concatenate([p for p,_,_ in s.solids])
  self.assertLess(np.abs(ridge(0.)-ridge(.28)).max(),1e-6);self.assertGreater(np.abs(ridge(0.)-ridge(.14)).max(),.1)
 def test_factory_refuses_to_fall_back_to_the_plain_look(self):
  with patch.object(c,'AVAILABLE',False),patch.dict(os.environ,{'CE_REQUIRE_LOOK':'1','CE_LOOK':''}):
   with self.assertRaises(RuntimeError):director.cinematic_look()
 def test_neighbouring_machines_do_not_all_share_one_room(self):self.assertGreater(len({c.theme(k) for k in ('ball_bearing','centrifugal_governor','worm_gear','wiper_linkage','egg_beater')}),2)
