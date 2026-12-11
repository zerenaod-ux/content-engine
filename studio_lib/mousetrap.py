"""Spring mousetrap (side view, simplified): a wound coil spring tries to swing the steel hammer over its pivot. When set, the hammer is held
back flat on the left by the hold-down bar, whose tip is caught under the catch on the trigger pedal. A small nudge tips the pedal, the catch
lets go of the bar, and the spring swings the hammer half a turn to slam flat on the right. Resetting pulls the hammer back and re-hooks the bar.
Chain of linked parts: pedal -> catch -> hold-down bar -> hammer <- spring. Hand-built 2026-12-11. Teaching model; no animal or bait shown."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
BASE_Z=2.0;PV=(-.5,2.32);ARM=1.75;STAPLE=(-2.55,2.3);PEDAL=(1.35,2.3)
WOOD=(176,132,84)

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 snap=min(1.,e[3]*1.6)                                  # the hammer flies over quickly
 hammer=snap-e[5]                                       # 0 set (flat left), 1 sprung (flat right)
 latch=min(1.,e[3]*3)-e[5]                              # the hold-down bar flips up the moment it is free
 return dict(beat=i,cut=e[1]*(1-e[7]),trigger=e[2]-e[5],latch=latch,hammer=hammer)
@functools.lru_cache(maxsize=1)
def background():return gradient((22,24,30),(60,62,72))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];h=p['hammer'];la=p['latch'];tr=p['trigger'];cut=p['cut']
 a=math.pi*(1-h)                                        # hammer direction: pi = flat to the left, 0 = flat to the right
 tip=(PV[0]+ARM*math.cos(a),PV[1]+ARM*math.sin(a))
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'base' not in hidden:
  hb.block(s,(-.35,0,BASE_Z),(5.4,.9,.5),WOOD,.06)
  for x in (-2.6,-.5,1.4):P.rivets(s,[(x,BASE_Z)],.05,hb.sh(WOOD,.6),y=-.46)
 if 'spring' not in hidden:
  P.spring(s,(PV[0],-.2,PV[1]),(PV[0],-.75,PV[1]),6,.2,.045,hb.sh(hb.STEEL,1.15))
  ang=a*.15+math.pi*.42;s.beam((PV[0],-.48,PV[1]),(PV[0]+.55*math.cos(ang),-.48,PV[1]+.55*math.sin(ang)),.04,hb.sh(hb.STEEL,1.1))   # spring leg pressing the hammer
 if 'hammer' not in hidden:
  hb.bar(s,PV,tip,.2,.12,-.55,hb.sh(hb.STEEL,1.2))
  P.disc(s,(tip[0],0,tip[1]),.15,-.66,hb.sh(hb.STEEL,1.05),n=16)   # far bar of the U-shaped hammer, seen end-on
  P.disc(s,(PV[0],0,PV[1]),.12,-.64,hb.BRASS,n=14)
 if 'holdbar' not in hidden:
  b0=math.atan2(2.52-STAPLE[1],PEDAL[0]-.25-STAPLE[0]);ba=b0+1.35*max(0.,la)
  L=math.hypot(PEDAL[0]-.25-STAPLE[0],2.52-STAPLE[1])
  end=(STAPLE[0]+L*math.cos(ba),STAPLE[1]+L*math.sin(ba))
  hb.bar(s,STAPLE,end,.1,.07,-.8,hb.sh(hb.BRASS,1.15))
  P.disc(s,(STAPLE[0],0,STAPLE[1]),.12,-.86,hb.sh(hb.STEEL,.9),n=12)
 if 'pedal' not in hidden:
  ta=-.28*tr
  far=(PEDAL[0]+1.05*math.cos(ta),PEDAL[1]+.18+1.05*math.sin(ta))
  hb.bar(s,(PEDAL[0],PEDAL[1]+.18),far,.34,.12,-.5,(214,196,92))
  catch=(PEDAL[0]-.25*math.cos(ta),PEDAL[1]+.18-.25*math.sin(ta)+.16)
  hb.bar(s,(PEDAL[0],PEDAL[1]+.18),catch,.14,.1,-.62,hb.sh(hb.STEEL,1.0),eyes=False)
  P.disc(s,(PEDAL[0],0,PEDAL[1]+.18),.1,-.66,hb.STEEL,n=12)
 if beat==2:hb.arrow(s,(PEDAL[0]+1.6,-1.1,3.3),(PEDAL[0]+.9,-1.1,2.75),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(PV[0]+1.2,-1.1,4.6),(PV[0]-1.3,-1.1,4.6),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.2), 1.55, 0.3), ((0, 0, 3.6), 1.5, 0.3), ((.6, 0, 2.8), 1.15, -0.45), ((-.3, 0, 3.0), 1.3, 0.6), ((-.4, 0, 2.8), 1.2, 0.2), ((-.4, 0, 3.0), 1.3, -0.6), ((-.4, 0, 2.8), 1.2, 0.4), ((0, 0, 3.2), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
