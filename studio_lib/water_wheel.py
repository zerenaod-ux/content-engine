"""Overshot water wheel (side view, simplified): a trough pours water into the buckets at the top of the wheel. The weight
of the full buckets on one side turns the wheel, and a gear on its axle turns a small pinion that would drive a mill.
Buckets empty at the bottom and come round again. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
C=(-.8,3.4);R=2.0;WOOD=(150,104,62);WATER=(84,160,220)
def state(t,tl):
 i,e=beats(t,tl)
 turn=e[3]+e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),water=e[2],wheel=-turn*2.2,pinion=turn*4.4)
def draw(s,t,tl,hidden=()):
 p=state(t,tl);w=p['water'];a=p['wheel'];beat=p['beat']
 frame(s,hidden)
 if 'trough' not in hidden:hb.block(s,(-1.9,-.6,5.75),(2.4,.6,.3),WOOD,.05)
 if 'water' not in hidden and w>.02:
  hb.block(s,(-.62,-.6,5.75-.45*w),(.22,.3,.9*w),WATER,.02)
 if 'wheel' not in hidden:
  hb.wheel_spokes(s,(C[0],C[1]),R,.22,-.4,a,8,WOOD,thick=.2,spoke_w=.14)
  for k in range(10):
   b=a+k*2*math.pi/10;bx=C[0]+(R+.1)*math.cos(b);bz=C[1]+(R+.1)*math.sin(b)
   full=WATER if math.sin(b)>.2 and math.cos(b)>-.6 and w>.3 else hb.sh(WOOD,.8)
   hb.block(s,(bx,-.65,bz),(.36,.3,.3),full,.04)
 if 'gears' not in hidden:
  P.gear(s,(C[0],-.95,C[1]),.9,18,a,.18,hb.BRASS,y=0)
  P.gear(s,(C[0]+1.36,-.95,C[1]),.46,9,p['pinion']+.17,.18,hb.sh(hb.STEEL,1.1),y=0,holes=0)
 if beat in (3,5):hb.arrow(s,(1.6,-1.3,5.3),(1.6,-1.3,4.0),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
