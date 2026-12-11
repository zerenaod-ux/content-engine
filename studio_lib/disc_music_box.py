"""Disc music box (hand-cranked): a crank turns a 12-tooth pinion that drives a 36-tooth pinned disc. Each pin plucks one steel comb tooth as it passes.
Chain of linked parts: crank -> pinion -> pinned disc -> pins -> comb teeth. Exact: ratio 36/12 (the disc turns once for every three crank turns, opposite way).
Teeth of different lengths sound different notes (longer tooth = lower note). Hand-built 2026-12-11. Teaching model, no spring motor."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
NA=36;NB=12;RA=2.0;RB=RA*NB/NA;C=(-.5,4.0);PIN=(C[0]+RA+RB,C[1])
COMB_X=-3.35   # comb base (left)
ROWS=[(-.75,1.0),(-.35,1.25),(.05,1.5),(.45,1.7)]   # (z offset from disc centre, pin radius) per tooth: inner ring = longest tooth
PINS=[[.4,2.2,4.1],[1.1,3.0,5.0],[1.8,3.7,5.6],[2.6,4.4,.1]]   # pin angles (rad) on each radius
def tip_x(dz,r):return C[0]-math.sqrt(r*r-dz*dz)
def pluck(disc):
 """Lift of each tooth tip (0..1): high while a pin crosses the tooth, then a short ring-down."""
 out=[]
 for (dz,r),angs in zip(ROWS,PINS):
  hit=math.atan2(dz,tip_x(dz,r)-C[0]);best=0.
  for a in angs:
   d=((a+disc)-hit+math.pi)%(2*math.pi)-math.pi   # pin angle past the tooth
   if -.18<d<0:best=max(best,1+d/.18)
   elif 0<=d<.9:best=max(best,math.exp(-4*d)*abs(math.cos(14*d)))
  out.append(best)
 return out

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 k=2*math.pi*(.9*e[2]+.6*e[3]+.9*e[5])
 disc=-k*NB/NA
 return dict(beat=i,cut=e[1]*(1-e[7]),crank=k,disc=disc,pluck=sum(pluck(disc)))
@functools.lru_cache(maxsize=1)
def background():return gradient((16,24,40),(44,56,78))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);k=p['crank'];dk=p['disc'];cut=p['cut'];beat=p['beat']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.8,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.75,3.75):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.8,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'disc' not in hidden:
  P.gear(s,(C[0],0,C[1]),RA,NA,math.pi/NA+dk,.22,hb.BRASS,y=-.2,tip=.09,root=.1,hub=.28,holes=0,hole_r=.1,mark=True)
  P.disc(s,(C[0],0,C[1]),RA*.86,-.33,hb.sh(hb.BRASS,.82),n=48,angle=dk)
  P.disc(s,(C[0],0,C[1]),.3,-.36,hb.STEEL,n=20)
 if 'pins' not in hidden:
  for (dz,r),angs in zip(ROWS,PINS):
   for a in angs:
    x=C[0]+r*math.cos(a+dk);z=C[1]+r*math.sin(a+dk)
    P.tube(s,(x,-.34,z),(x,-.62,z),.075,hb.STEEL,n=10,chamfer=.02)
 if 'comb' not in hidden:
  lift=pluck(dk)
  hb.block(s,(COMB_X,-.45,C[1]-.15),(.6,.5,1.9),hb.sh(hb.STEEL,.75),.05)
  for (dz,r),l in zip(ROWS,lift):
   z=C[1]+dz;x1=tip_x(dz,r)+.05
   hb.bar(s,(COMB_X+.25,z),(x1,z+.14*l),.2,.07,-.7,hb.sh(hb.STEEL,1.08+.12*l),eyes=False)
  P.rivets(s,[(COMB_X,C[1]-.95),(COMB_X,C[1]+.65)],.07,hb.BRASS,y=-.75)
 if 'pinion' not in hidden:
  P.gear(s,(PIN[0],0,PIN[1]),RB,NB,k,.26,hb.sh(hb.STEEL,1.0),y=-.22,tip=.1,root=.12,hub=.26,holes=0,hole_r=.1,mark=True)
 if 'crank' not in hidden:
  ang=k+.6;tx=PIN[0]+.85*math.cos(ang);tz=PIN[1]+.85*math.sin(ang)
  hb.bar(s,PIN,(tx,tz),.28,.13,-.5,hb.RED)
  P.tube(s,(tx,-.45,tz),(tx,-.95,tz),.16,hb.BRASS,n=12,chamfer=.03)
  P.tube(s,(PIN[0],-.4,PIN[1]),(PIN[0],-.7,PIN[1]),.14,hb.STEEL,n=12,chamfer=.03)
 if beat in (2,3,5):hb.arrow(s,(PIN[0]-.2,-1.1,PIN[1]-1.6),(PIN[0]+.9,-1.1,PIN[1]-1.1),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.6+7.0*cut;hb.block(s,(0,-1.1,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.2)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.2), 1.5, 0.3), ((0, 0, 3.6), 1.3, -0.45), ((-1.2, 0, 3.8), 1.2, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((-.6, 0, 3.8), 1.25, -0.6), ((0, 0, 3.6), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
