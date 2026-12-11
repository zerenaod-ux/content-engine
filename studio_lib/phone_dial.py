"""Telephone dial (front view, simplified): pulling a finger hole round to the finger stop winds a return spring. Let go, the spring turns
the dial back, and a 40-tooth ring on the dial turns a 10-tooth pinion with a three-lobe cam. Each lobe opens the electrical contacts once:
one opening (pulse) for every 30 degrees of return, so dialling 3 sends three pulses. A one-way clutch lets the pinion stand still while
the dial is wound. Chain of linked parts: finger hole -> dial -> spring -> ring gear -> pinion -> cam -> contacts. Hand-built 2026-12-11. Teaching model."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
D=(-.75,3.95);RD=1.75;RH=1.28;NA=40;NB=10;RB=RD*NB/NA*1.0+.0
PIN=(D[0]+RD+RB+.04,D[1]-.0);STOP=math.radians(-35)
STEP=math.radians(30)
DIG1,DIG2=3,2                 # first number dialled, second number dialled

def hole_angle(n):return STOP+STEP*(n+1)          # finger hole of digit n (1..9, 10 for 0), measured with the dial at rest
def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 w1=(DIG1+1)*STEP;w2=(DIG2+1)*STEP
 dial=-w1*e[2]+w1*e[3]-w2*e[5]+w2*e[6]               # clockwise wind (negative), spring return (positive)
 ret=w1*e[3]+w2*e[6]                                 # angle returned so far
 cam=ret*NA/NB
 pulses=DIG1*min(1.,e[3]*(DIG1+1)/DIG1)+DIG2*min(1.,e[6]*(DIG2+1)/DIG2)
 return dict(beat=i,cut=e[1]*(1-e[7]),dial=dial,cam=cam,pulses=pulses)
@functools.lru_cache(maxsize=1)
def background():return gradient((16,22,34),(52,58,72))

def _lobe(cam):
 """How far the nearest of the three cam lobes pushes the contact arm (0..1)."""
 d=min(abs(((cam+k*2*math.pi/3)-0+math.pi)%(2*math.pi)-math.pi) for k in range(3))
 return max(0.,1-d/.45)
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];da=p['dial'];ca=p['cam'];cut=p['cut']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'ring' not in hidden:
  P.gear(s,(D[0],0,D[1]),RD,NA,da,.14,hb.BRASS,y=.05,tip=.07,root=.08,hub=.2,holes=0,hole_r=.1,mark=False)
 if 'dial' not in hidden:
  P.annulus(s,(D[0],0,D[1]),RD-.1,.55,-.34,(40,44,52),n=60,angle=da)
  for n in range(1,11):
   a=hole_angle(n)+da;P.disc(s,(D[0]+RH*math.cos(a),0,D[1]+RH*math.sin(a)),.21,-.5,hb.sh(hb.STEEL,1.12),n=18)
  P.disc(s,(D[0],0,D[1]),.56,-.5,hb.sh(hb.STEEL,.95),n=30)
  hb.bar(s,(D[0]+(RD-.1)*math.cos(STOP),D[1]+(RD-.1)*math.sin(STOP)),(D[0]+(RD+.35)*math.cos(STOP),D[1]+(RD+.35)*math.sin(STOP)),.18,.12,-.62,hb.sh(hb.STEEL,1.2),eyes=False)
 if 'spring' not in hidden:
  pin=(D[0]+.95*math.cos(math.radians(200)+da),D[1]+.95*math.sin(math.radians(200)+da))
  P.spring(s,(D[0]-2.45,-.3,D[1]-1.9),(pin[0],-.3,pin[1]),7,.12,.03,(196,206,196))
 if 'cam' not in hidden:
  P.gear(s,(PIN[0],0,PIN[1]),RB,NB,-ca,.2,hb.STEEL,y=-.05,tip=.07,root=.08,hub=.12,holes=0,hole_r=.05,mark=True)
  for k in range(3):
   a=-ca+k*2*math.pi/3;P.disc(s,(PIN[0]+.32*math.cos(a),0,PIN[1]+.32*math.sin(a)),.14,-.24,hb.WARM,n=14)
 if 'contacts' not in hidden:
  lift=_lobe(-ca)
  base=(PIN[0]+.95,PIN[1]-.7)
  hb.bar(s,base,(PIN[0]+.55,PIN[1]+.05+.18*lift),.14,.07,-.3,hb.sh(hb.STEEL,1.05),eyes=False)
  hb.bar(s,(base[0]+.25,base[1]),(PIN[0]+.9,PIN[1]+.45),.14,.07,-.32,hb.sh(hb.STEEL,.95),eyes=False)
  for q,c in (((PIN[0]+.6,PIN[1]+.1+.18*lift),hb.BRASS),((PIN[0]+.85,PIN[1]+.38),hb.BRASS)):P.disc(s,(q[0],0,q[1]),.07,-.36,c,n=12)
  hb.block(s,(base[0]+.1,-.2,base[1]-.15),(.6,.3,.3),hb.sh(hb.DARK,1.2),.04)
 if beat in (2,5):hb.arrow(s,(D[0]-.3,-1.1,D[1]+RD+.45),(D[0]+1.0,-1.1,D[1]+RD+.1),hb.ARROW,.05)
 if beat in (3,6):hb.arrow(s,(D[0]+1.0,-1.1,D[1]+RD+.1),(D[0]-.3,-1.1,D[1]+RD+.45),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((0, 0, 3.8), 1.3, -0.45), ((.8, 0, 3.9), 1.15, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((0, 0, 3.8), 1.3, -0.6), ((.8, 0, 3.9), 1.2, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
