"""Salad spinner (seen from above, lid cut away): a crank turns a 36-tooth gear that turns a 12-tooth gear on the basket's axle, so the
slotted basket spins three times for each crank turn. Water on the leaves is flung outward through the basket's slots and lands on the
solid outer bowl, while the leaves stay inside. Chain of linked parts: crank -> big gear -> small gear -> basket -> water -> bowl wall.
Hand-built 2026-12-11. Teaching model: the outward fling is the water continuing straight once nothing holds it on the curve."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
C=(-.8,3.75);RBASK=1.55;RBOWL=2.0
NA=36;NB=12;RB=.42;RA=RB*NA/NB;G=(C[0]+RA+RB,C[1]+.0)
LEAF=[(.55,.3),(.9,1.4),(.7,2.6),(1.05,3.6),(.5,4.5),(.95,5.4),(.35,1.9),(1.1,.8)]
DROPS=[(.6+.05*(k%5),k*0.785+.3,(k%7)/7*.9) for k in range(16)]   # (start radius, angle, release order)

def _drop(d,water,spin):
 r0,a0,order=d;u=max(0.,min(1.,(water-order*.95)/.6))
 r=r0+(RBOWL-.12-r0)*u
 a=a0+spin if u<1 else a0+spin*0+order*3.1   # once on the wall the drop stays where it landed
 return r,a,u
def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 k=2*math.pi*(1.0*e[2]+1.0*e[3]+1.0*e[5])
 return dict(beat=i,cut=e[1]*(1-e[7]),crank=k,basket=-k*NA/NB,water=1.0*e[3]+1.0*e[5])
@functools.lru_cache(maxsize=1)
def background():return gradient((16,28,30),(44,70,70))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];k=p['crank'];ba=p['basket'];w=p['water'];cut=p['cut']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'bowl' not in hidden:
  P.annulus(s,(C[0],0,C[1]),RBOWL+.16,RBOWL,-.05,(84,150,170),n=60)
  P.annulus(s,(C[0],0,C[1]),RBOWL,RBASK+.12,.15,(36,62,72),n=60)
 if 'basket' not in hidden:
  P.annulus(s,(C[0],0,C[1]),RBASK+.1,RBASK-.05,-.12,hb.sh(hb.STEEL,1.1),n=60,angle=ba)
  for j in range(18):
   a=ba+j*2*math.pi/18;x=C[0]+(RBASK+.03)*math.cos(a);z=C[1]+(RBASK+.03)*math.sin(a)
   P.disc(s,(x,0,z),.05,-.16,(30,40,48),n=8)
  for r,a in LEAF:P.disc(s,(C[0]+r*math.cos(a+ba),0,C[1]+r*math.sin(a+ba)),.42,-.1,(104,176,84),n=18,angle=a+ba)
 if 'water' not in hidden:
  for d in DROPS:
   r,a,u=_drop(d,w,ba);P.disc(s,(C[0]+r*math.cos(a),0,C[1]+r*math.sin(a)),.09,-.3,(140,210,250),n=12)
 if 'gears' not in hidden:
  P.gear(s,(G[0],0,G[1]),RA,NA,k,.22,hb.BRASS,y=-.36,tip=.08,root=.1,hub=.22,holes=5,hole_r=.16,mark=True)
  P.gear(s,(C[0],0,C[1]),RB,NB,ba+math.pi/NB,.22,hb.sh(hb.STEEL,1.0),y=-.36,tip=.08,root=.09,hub=.14,holes=0,hole_r=.05,mark=True)
 if 'crank' not in hidden:
  ang=k+.4;tx=G[0]+.95*math.cos(ang);tz=G[1]+.95*math.sin(ang)
  hb.bar(s,G,(tx,tz),.26,.13,-.6,hb.RED)
  P.tube(s,(tx,-.55,tz),(tx,-1.0,tz),.16,hb.BRASS,n=12,chamfer=.03)
 if beat in (2,5):hb.arrow(s,(G[0]+.9,-1.1,G[1]-1.4),(G[0]+1.4,-1.1,G[1]-.3),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((0, 0, 3.6), 1.3, -0.45), ((-.6, 0, 3.7), 1.2, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((-.6, 0, 3.7), 1.25, -0.6), ((0, 0, 3.6), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
