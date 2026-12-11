"""Gumball machine (front view, simplified): a glass globe of gumballs sits over a turning feed wheel with four pockets.
Turning the red handle a quarter turn carries the gumball in the top pocket round to the exit, where it drops down the chute to the door.
Chain of linked parts: handle -> wheel -> pocket -> gumball -> chute -> door. Exact: one pocket per quarter turn, so one gumball per quarter turn.
Between pockets the solid wheel rim closes the globe opening, so no extra gumball falls. Hand-built 2026-12-11. Teaching model."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
W=(-.6,3.0);RW=1.15;RP=.72;BR=.27          # feed wheel centre, radius, pocket radius on wheel, gumball radius
G=(-.6,5.45);RG=1.25                        # globe centre and radius
EXIT=(W[0]+RW+.15,W[1]);DOOR=(2.55,1.45)    # chute top and door
COLS=[(214,64,58),(240,196,64),(84,170,96),(80,142,214),(236,132,52),(196,96,196)]
BALLS=[(-.55,-.55),(.0,-.75),(.55,-.55),(-.85,-.05),(-.3,-.15),(.3,-.15),(.85,-.05),(-.6,.45),(0,.35),(.6,.45),(-.25,.85),(.3,.85)]

def _ball_xy(b):
 """b in 0..1: carried in the pocket from the top (90 deg) to the exit (0 deg); 1..2: down the chute to the door."""
 if b<=1:a=math.pi/2*(1-b);return (W[0]+RP*math.cos(a),W[1]+RP*math.sin(a))
 u=min(1.,b-1);x0,z0=W[0]+RP,W[1];
 if u<.25:v=u/.25;return (x0+(EXIT[0]-x0)*v,z0)
 v=(u-.25)/.75;return (EXIT[0]+(DOOR[0]-EXIT[0])*v,EXIT[1]+(DOOR[1]-EXIT[1])*v)

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 q=e[2]+e[5]                                 # quarter turns made
 return dict(beat=i,cut=e[1]*(1-e[7]),handle=q*math.pi/2,wheel=-q*math.pi/2,ball=e[2]+e[3]+e[5])
@functools.lru_cache(maxsize=1)
def background():return gradient((20,22,40),(58,52,80))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];wa=p['wheel'];cut=p['cut'];bp=p['ball']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  hb.block(s,(W[0],.3,W[1]),(2.9,.4,2.7),hb.sh(hb.RED,.55),.08)    # red cabinet behind the wheel
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'globe' not in hidden:
  P.disc(s,(G[0],0,G[1]),RG,.05,(52,74,104),n=48)
  for j,(dx,dz) in enumerate(BALLS):P.disc(s,(G[0]+dx,0,G[1]+dz),BR,-.05,COLS[j%len(COLS)],n=20)
  P.annulus(s,(G[0],0,G[1]),RG+.08,RG-.06,-.12,hb.sh(hb.STEEL,1.15),n=48)
  hb.block(s,(G[0],-.05,G[1]-RG-.05),(.7,.3,.4),hb.sh(hb.STEEL,.8),.04)   # opening down to the wheel
 if 'wheel' not in hidden:
  P.disc(s,(W[0],0,W[1]),RW,-.15,hb.STEEL,n=48,angle=wa)
  P.annulus(s,(W[0],0,W[1]),RW,RW-.1,-.17,hb.sh(hb.STEEL,.7),n=48)
  for k in range(4):
   a=math.pi/2+wa+k*math.pi/2;P.disc(s,(W[0]+RP*math.cos(a),0,W[1]+RP*math.sin(a)),BR+.05,-.18,hb.sh(hb.DARK,.7),n=20)
  P.disc(s,(W[0],0,W[1]),.22,-.2,hb.BRASS,n=20)
 if 'chute' not in hidden:
  hb.bar(s,(EXIT[0]-.05,EXIT[1]-.32),(DOOR[0]+.2,DOOR[1]-.32),.16,.1,-.1,hb.sh(hb.STEEL,.9),eyes=False)
  hb.block(s,(DOOR[0]+.05,-.05,DOOR[1]-.05),(.8,.4,.75),hb.sh(hb.BRASS,.8),.05)
 if 'ball' not in hidden:
  done=bp>=2.999
  first=_ball_xy(min(bp,2.));second=_ball_xy(max(0.,bp-2.))
  P.disc(s,(first[0],0,first[1]),BR,-.3,COLS[0],n=20)
  if bp>1.95:P.disc(s,(second[0],0,second[1]),BR,-.3 if not done else -.32,COLS[3],n=20)   # next pocket was filled from the globe
 if 'handle' not in hidden:
  ha=p['handle']+.3;tx=W[0]+.85*math.cos(-ha);tz=W[1]+.85*math.sin(-ha)
  hb.bar(s,W,(tx,tz),.26,.13,-.5,hb.RED)
  P.tube(s,(tx,-.45,tz),(tx,-.9,tz),.16,hb.BRASS,n=12,chamfer=.03)
 if beat in (2,5):hb.arrow(s,(W[0]-1.0,-1.1,W[1]+1.3),(W[0]+.4,-1.1,W[1]+1.6),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.0*cut;hb.block(s,(0,-1.1,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.2)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((0, 0, 3.4), 1.3, -0.45), ((.6, 0, 2.6), 1.15, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((0, 0, 3.4), 1.3, -0.6), ((0, 0, 3.8), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
