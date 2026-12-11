"""Counterweight trebuchet (side view): a long throwing arm pivots on an axle on top of an A-frame. A heavy box hangs from the short end,
a sling with a stone hangs from the long end. Released, the falling box swings the long end up and over; the sling whips round and lets the stone fly.
Exact lever ratio: long arm 2.7, short arm 0.675, so the sling end moves four times as far and four times as fast as the box end.
Chain of linked parts: counterweight -> short arm -> axle -> long arm -> sling -> stone. A winch pulls the arm back down. Hand-built 2026-12-11. Teaching model."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
PV=(-.4,3.9);LONG=2.7;SHORT=.675
A0=math.radians(205);A1=math.radians(70)      # long-arm direction cocked / after the throw (clockwise swing)
SWING=A0-A1
STONE=(150,140,124);WOOD=(150,104,62)

def arm_angle(arm):return A0-arm*SWING
def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 arm=e[2]-e[5]                 # 0 cocked, 1 thrown; the winch pulls it back in repeat
 return dict(beat=i,cut=e[1]*(1-e[7]),arm=arm,stone=e[3])
@functools.lru_cache(maxsize=1)
def background():return gradient((22,30,44),(70,84,104))

def _tip(a):return (PV[0]+LONG*math.cos(a),PV[1]+LONG*math.sin(a))
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];a=arm_angle(p['arm']);cut=p['cut'];st=p['stone']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'tower' not in hidden:
  hb.block(s,(PV[0],-.05,1.25),(4.2,.4,.3),WOOD,.04)                   # base beam on the ground
  for dx in (-1.5,1.5):hb.bar(s,(PV[0]+dx,1.3),PV,.32,.22,-.1,hb.sh(WOOD,.9),eyes=False)
  hb.bar(s,(PV[0]-.7,2.5),(PV[0]+.7,2.5),.2,.2,-.12,hb.sh(WOOD,.8),eyes=False)
 if 'arm' not in hidden:
  tip=_tip(a);tail=(PV[0]-SHORT*math.cos(a),PV[1]-SHORT*math.sin(a))
  hb.bar(s,tail,tip,.26,.18,-.35,hb.sh(WOOD,1.15))
  P.tube(s,(PV[0],-.2,PV[1]),(PV[0],-.6,PV[1]),.15,hb.STEEL,n=12,chamfer=.03)
 if 'counterweight' not in hidden:
  tail=(PV[0]-SHORT*math.cos(a),PV[1]-SHORT*math.sin(a))
  s.beam((tail[0],-.45,tail[1]),(tail[0],-.45,tail[1]-.45),.05,hb.STEEL)
  hb.block(s,(tail[0],-.45,tail[1]-.85),(.95,.55,.8),hb.sh(hb.DARK,1.3),.06)
  P.rivets(s,[(tail[0]-.3,tail[1]-.85),(tail[0]+.3,tail[1]-.85)],.06,hb.BRASS,y=-.75)
 tip=_tip(a)
 if st<=0:
  g=math.atan2(-1,0)*.4+(a-math.pi/2)*.6 if p['arm']>0 else -math.pi/2   # sling trails the tip while the arm swings
  stone=(tip[0]+.55*math.cos(g),tip[1]+.55*math.sin(g))
 else:
  r=_tip(A1);g=-math.pi/2*.4+(A1-math.pi/2)*.6;r=(r[0]+.55*math.cos(g),r[1]+.55*math.sin(g))
  stone=(r[0]+(2.9-r[0])*st,r[1]+(5.6-r[1])*st+.9*math.sin(math.pi*st))
 if 'sling' not in hidden:
  end=stone if st<=0 else (tip[0]+.6*math.cos(a+1.6),tip[1]+.6*math.sin(a+1.6))
  s.beam((tip[0],-.5,tip[1]),(end[0],-.5,end[1]),.04,hb.sh(hb.BRASS,.9))
 if 'stone' not in hidden:P.disc(s,(stone[0],0,stone[1]),.24,-.6,STONE,n=22)
 if 'winch' not in hidden:
  P.gear(s,(-3.05,0,1.55),.3,9,-p['arm']*4.0*(1 if beat>=5 else 0),.2,hb.STEEL,y=-.2,tip=.08,root=.09,hub=.12,holes=0,hole_r=.05,mark=True)
  if beat>=5 and p['arm']<1:
   s.beam((-3.05,-.4,1.55),(tip[0],-.4,tip[1]),.03,hb.sh(hb.STEEL,1.1))
 if beat==2:hb.arrow(s,(PV[0]+.9,-1.1,PV[1]+.6),(PV[0]+.9,-1.1,PV[1]-.8),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(PV[0]-1.0,-1.1,PV[1]+1.3),(PV[0]-1.8,-1.1,PV[1]+.3),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((0, 0, 3.8), 1.35, -0.45), ((.6, 0, 4.2), 1.3, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((0, 0, 3.6), 1.3, -0.6), ((0, 0, 3.6), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
