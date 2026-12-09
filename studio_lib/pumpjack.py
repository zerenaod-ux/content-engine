"""Oil pumpjack, side view: a crank on the gearbox turns with a heavy counterweight; a pitman arm pulls the tail of the
walking beam down and up, so the beam rocks on the samson post. The curved horse head at the front is an arc around the
beam's pivot, so the wire hanging from it stays vertical and lifts the polished rod straight up and down through the well.
Exact four-bar linkage: for every crank angle the beam angle is solved so the pitman arm keeps its length. No oil, pump
barrel, valves or ground below the well head are drawn."""
import functools,math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
OB=(0.,4.25)             # walking-beam pivot on the samson post
TAIL=1.75                # pivot to the tail bearing
HEAD=2.45                # radius of the horse-head arc around the pivot
OC=(1.95,1.65)           # crank (gearbox output) centre, under the tail so the pitman arm hangs nearly straight
CR=.5                    # crank radius
PIT=None                 # pitman arm length: set from the rest pose below
WELL_X=-HEAD             # the wire leaves the horse head here and hangs straight down
YEL=(226,176,48);DARKP=(58,66,76);RODC=(214,220,226)

def crank_pin(phi):return (OC[0]+CR*math.cos(phi),OC[1]+CR*math.sin(phi))
def tail_point(th):return (OB[0]+TAIL*math.cos(th),OB[1]+TAIL*math.sin(th))
PIT=math.dist(tail_point(0.),crank_pin(0.))   # beam level when the crank pin is at mid height

def beam_angle(phi):
 """Beam angle (radians, + = tail up) that keeps the pitman arm at its length; solved by bisection on the near branch."""
 c=crank_pin(phi);lo,hi=-.6,.6
 f=lambda th:math.dist(tail_point(th),c)-PIT
 flo=f(lo)
 for _ in range(60):
  mid=(lo+hi)/2;fm=f(mid)
  if (fm>0)==(flo>0):lo,flo=mid,fm
  else:hi=mid
 return (lo+hi)/2

def state(t,tl):
 """crank = gearbox crank angle (radians, + = counter-clockwise on screen); beam = beam tilt; rod = polished-rod height."""
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 crank=-math.pi/2+2*math.pi*(.75*e[2]+.75*e[3]+1.0*e[5]-.5*e[6])
 th=beam_angle(crank)
 return dict(beat=i,cut=e[1]*(1-e[7]),crank=crank,beam=th,rod=-HEAD*th)

@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def X(x,z,y=0.):return (x,y,z)
def rot(p,th,o=OB):
 x,z=p[0]-o[0],p[1]-o[1];c,s_=math.cos(th),math.sin(th);return (o[0]+c*x-s_*z,o[1]+s_*x+c*z)

def beam(s,th,hidden):
 if 'beam' in hidden:return
 # I-beam: web plus top and bottom flanges, from the tail to the horse head
 x0,x1=-HEAD+.35,TAIL+.25
 for z0,z1,y0,y1,k in ((-.22,.22,-.04,.04,1.0),(.18,.26,-.2,.2,1.18),(-.26,-.18,-.2,.2,.8)):
  pts=[rot((x0,OB[1]+z0),th),rot((x1,OB[1]+z0),th),rot((x1,OB[1]+z1),th),rot((x0,OB[1]+z1),th)]
  s.face([X(px,pz,y0) for px,pz in pts],hb.sh(YEL,k))
  s.face([X(pts[2][0],pts[2][1],y0),X(pts[3][0],pts[3][1],y0),X(pts[3][0],pts[3][1],y1),X(pts[2][0],pts[2][1],y1)],hb.sh(YEL,k*1.12))
 for k in range(7):   # rivets along the web
  px,pz=rot((x0+.3+k*(x1-x0-.6)/6,OB[1]),th);P.rivets(s,[(px,pz)],.035,hb.BRASS,y=-.06)
 # horse head: a thick plate shaped as an arc around the pivot, so the wire leaves it vertically
 n=16;a0,a1=math.pi-.42,math.pi+.36
 inner=[rot((OB[0]+(HEAD-.55)*math.cos(a0+(a1-a0)*k/n),OB[1]+(HEAD-.55)*math.sin(a0+(a1-a0)*k/n)),th) for k in range(n+1)]
 outer=[rot((OB[0]+HEAD*math.cos(a0+(a1-a0)*k/n),OB[1]+HEAD*math.sin(a0+(a1-a0)*k/n)),th) for k in range(n+1)]
 for k in range(n):
  s.face([X(*outer[k],-.24),X(*outer[k+1],-.24),X(*inner[k+1],-.24),X(*inner[k],-.24)],hb.sh(YEL,1.02+.06*math.cos(k*.4)))
  s.face([X(*outer[k],-.24),X(*outer[k+1],-.24),X(*outer[k+1],.24),X(*outer[k],.24)],hb.sh((150,154,160),.8+.3*math.sin(k*.4)))   # grooved steel face the wire wraps on
 hb.bar(s,rot((-HEAD+.55,OB[1]),th),rot((-HEAD+.25,OB[1]),th),.5,.3,0.,YEL,eyes=False)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);th=p['beam'];phi=p['crank'];cut=p['cut'];beat=p['beat']
 if 'base' not in hidden:
  hb.block(s,(.2,0,.55),(6.6,1.2,.32),DARKP,.06)                       # skid
  P.plate(s,(.1,.9,3.2),(7.0,.14,6.2),hb.PLATE,tiles=(8,8))
  hb.block(s,(WELL_X,0,.82),(.7,.7,.22),hb.MID,.05)                     # well-head base
  P.tube(s,(WELL_X,0,.9),(WELL_X,0,1.65),.2,hb.sh(hb.MID,1.1),n=20,chamfer=.03)   # stuffing box
  hb.hexhead(s,WELL_X,1.7,-.24,.24,0,hb.STEEL,depth=.12)
 if 'post' not in hidden:   # samson post: an A-frame of two legs and a cross brace
  for dx in (-1.05,1.05):hb.bar(s,(dx,.75),(OB[0],OB[1]-.15),.24,.24,.08,DARKP,eyes=False)
  hb.bar(s,(-.62,2.0),(.62,2.0),.16,.16,.0,DARKP,eyes=False)
  hb.block(s,(OB[0],.05,OB[1]-.05),(.5,.6,.36),hb.MID,.05);hb.pin(s,OB[0],OB[1],-.2,.13,hb.STEEL,length=.7)
 if 'gearbox' not in hidden:
  hb.block(s,(OC[0]+.15,.15,OC[1]-.3),(1.3,.8,1.25),hb.sh(DARKP,1.15),.08)
  hb.block(s,(OC[0]+1.25,.15,1.0),(.9,.7,.6),DARKP,.05)   # motor
  P.gear(s,(OC[0],0,OC[1]),.55,22,phi,.12,hb.sh(hb.STEEL,.95),y=-.3,tip=.1,root=.12,hub=.3,holes=4,mark=False)
 if 'crank' not in hidden:   # crank arm with a big counterweight block opposite the pin
  c=crank_pin(phi);w=(OC[0]-.82*math.cos(phi),OC[1]-.82*math.sin(phi))
  hb.bar(s,OC,c,.32,.18,-.5,hb.RED,eyes=True)
  hb.bar(s,OC,w,.56,.26,-.48,hb.sh(DARKP,1.25),eyes=False)
  P.rivets(s,[((OC[0]+w[0]*2)/3,(OC[1]+w[1]*2)/3)],.07,hb.BRASS,y=-.63)
  hb.pin(s,OC[0],OC[1],-.62,.12,hb.STEEL,length=.3)
 if 'pitman' not in hidden:
  c=crank_pin(phi);tp=tail_point(th)
  hb.bar(s,c,tp,.15,.12,-.72,hb.sh(hb.STEEL,1.05),eyes=True)
  hb.pin(s,c[0],c[1],-.8,.08,hb.BRASS,length=.28)
 beam(s,th,hidden)
 if 'post' not in hidden:hb.pin(s,*tail_point(th),-.36,.09,hb.BRASS,length=.5)
 if 'rod' not in hidden:
  # the head is an arc around the pivot, so the wire always leaves it at (WELL_X, pivot height) and hangs straight down;
  # when the head dips by angle th the wire unwinds HEAD*th: the rod moves straight up and down by exactly that
  hanger_z=2.8+p['rod']   # lowest point stays above the stuffing box
  for dy in (-.08,.08):s.beam(X(WELL_X,OB[1],dy),X(WELL_X,hanger_z+.12,dy),.034,hb.sh(RODC,.85))
  hb.block(s,(WELL_X,-.1,hanger_z),(.5,.28,.14),hb.STEEL,.03)          # carrier bar
  P.tube(s,(WELL_X,-.1,1.62),(WELL_X,-.1,hanger_z),.06,hb.sh(RODC,1.15),n=12)   # polished rod
 if beat in (2,3,5,6):   # turning arrow around the crank
  sg=-1 if beat==6 else 1;r=1.15;a0=-math.pi/2-sg*.55;pts=[(OC[0]+r*math.cos(a0+sg*1.1*k/6),-.9,OC[1]+r*math.sin(a0+sg*1.1*k/6)) for k in range(7)]
  for u,v in zip(pts[:-2],pts[1:-1]):s.beam(u,v,.04,hb.ARROW)
  hb.arrow(s,pts[-2],pts[-1],hb.ARROW,.04)
 if 'cover' not in hidden and cut<.99:   # sheet-metal guard over the crank and gearbox
  zc=7.*cut
  for k in range(6):
   x0=OC[0]-1.05+k*2.3/6;x1=x0+2.3/6
   s.face([X(x0,OC[1]-1.0+zc,-1.05),X(x1,OC[1]-1.0+zc,-1.05),X(x1,OC[1]+1.0+zc,-1.05),X(x0,OC[1]+1.0+zc,-1.05)],hb.sh(YEL,.92+.06*(k%2)),bias=1.)
  for z in (-.8,.8):s.face([X(OC[0]-1.05,OC[1]+z+zc,-1.08),X(OC[0]+1.25,OC[1]+z+zc,-1.08),X(OC[0]+1.25,OC[1]+z+.12+zc,-1.08),X(OC[0]-1.05,OC[1]+z+.12+zc,-1.08)],hb.sh(DARKP,1.1),bias=1.1)
 return p
# the director zooms middle shots in by 25% and then as far as most of the drawing fits, so a wide machine starts wider
SHOTS=[((.35,0,2.9),1.12,.28),((.4,0,2.85),.9,.2),((.35,0,2.9),.9,-.22),((1.1,0,2.6),1.15,.3),((.35,0,2.9),.9,.12),((-1.2,0,2.8),1.12,-.3),((.35,0,2.9),.9,.28),((.35,0,2.9),1.12,.28)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 4.
