"""Flyball governor: two balls on hinged arms swing out as the spindle turns faster, pull a collar up, and a lever lowers a gate into a pipe.
Exact linkage: arm joint and lower link have the same length D, so the collar sits 2*D*cos(angle) below the top hinge. Teaching model."""
import functools,math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient,sphere
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
SX=-.75;TOP=5.9;ARM=2.05;D=1.2;BALL=.36;A0=math.radians(24)
FX=.95;GX=2.05   # lever pivot and gate positions

def collar(angle):return TOP-2*D*math.cos(angle)
Z0=collar(A0);FZ=Z0+.35
def angle_for(lift):return math.acos((TOP-Z0-lift)/(2*D))
def lift_at(t,b):
 e=[ease(progress(t,b[k])) for k in range(8)]
 return .26*e[2]+.24*e[3]+.22*e[5]-.42*e[6]
def spin_at(t,b):
 """Spindle angle: still until the drive beat, then always turning, faster when the balls are further out."""
 start=b[2].get('motion_window',(b[2]['start'],))[0]
 if t<=start:return 0.
 x=np.linspace(start,t,160);w=np.array([min(1.,(v-start)/.8)*(1.5+2.2*lift_at(v,b)) for v in x])
 return float(np.sum((w[1:]+w[:-1])*np.diff(x))/2)
def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7));lift=lift_at(t,b);zc=Z0+lift
 tilt=(zc-FZ)/(FX-SX)                                  # lever slope; its other end moves the opposite way
 gate=FZ-tilt*(GX-FX)
 return dict(beat=i,cut=ease(progress(t,b[1]))*(1-ease(progress(t,b[7]))),lift=lift,spin=spin_at(t,b),collar_z=zc,gate_z=gate,opening=gate-(FZ-(Z0-FZ)/(FX-SX)*(GX-FX)))
@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);zc=p['collar_z'];cut=p['cut'];beat=p['beat'];phi=p['spin']+.25;ang=angle_for(p['lift'])
 if 'frame' not in hidden:
  P.plate(s,(.4,1.95,3.6),(6.0,.14,6.0),hb.PLATE,tiles=(8,9))
  hb.block(s,(.4,.2,.5),(5.8,1.6,.4),hb.DARK,.07)
  hb.block(s,(SX,0,.95),(1.0,.9,.5),hb.MID,.06)
  hb.block(s,(FX,.12,(FZ+.7)/2),(.22,.2,FZ-.7),hb.MID,.04)
  P.rivets(s,[(x,.5) for x in (-2.2,-1.5,.2,2.9)],.07,hb.BRASS,y=-.64)
 if 'spindle' not in hidden:
  P.tube(s,(SX,0,1.1),(SX,0,TOP+.3),.1,hb.STEEL,n=16,chamfer=.03)
  P.tube(s,(SX,0,TOP-.14),(SX,0,TOP+.14),.24,hb.BRASS,n=20,chamfer=.05)
  P.tube(s,(SX,0,1.25),(SX,0,1.45),.5,hb.sh(hb.BRASS,.9),n=28,chamfer=.05)
  for k in range(6):
   a=phi+k*math.pi/3;P.tube(s,(SX+.5*math.cos(a),.5*math.sin(a),1.26),(SX+.5*math.cos(a),.5*math.sin(a),1.44),.05,hb.RED if k==0 else hb.DARK,n=8)
 for k in (0,1):
  a=phi+k*math.pi;c,d=math.cos(a),math.sin(a)
  def q(r,z):return (SX+r*c,r*d,z)
  joint=q(D*math.sin(ang),TOP-D*math.cos(ang));ball=q(ARM*math.sin(ang),TOP-ARM*math.cos(ang))
  if 'arms' not in hidden:
   P.tube(s,q(0.,TOP),ball,.06,hb.STEEL,n=10);P.tube(s,joint,q(0.,zc),.05,hb.sh(hb.STEEL,.85),n=10);sphere(s,joint,.1,hb.BRASS,n=10,bands=6)
  if 'balls' not in hidden:sphere(s,ball,BALL,hb.WARM if k==0 else (226,176,92),n=18,bands=10)
 if 'collar' not in hidden:
  for lo,hi,r in ((-.2,-.08,.34),(-.08,.08,.24),(.08,.2,.34)):P.tube(s,(SX,0,zc+lo),(SX,0,zc+hi),r,hb.RED,n=24,chamfer=.03)
 if 'lever' not in hidden:
  hb.bar(s,(SX+.2,zc-(zc-FZ)/(FX-SX)*.2),(GX,p['gate_z']),.16,.12,-.38,hb.STEEL);hb.pin(s,FX,FZ,-.3,.11,hb.BRASS,.5)
 # Pipe with a window: the gate drops into it as the collar rises.
 pz=1.75
 if 'pipe' not in hidden:
  for z in (pz-.62,pz+.62):hb.block(s,(GX,0,z),(1.7,.8,.14),hb.MID,.04)
  hb.block(s,(GX,.42,pz),(1.7,.08,1.1),(38,74,98),.02)
  for x in (GX-.85,GX+.85):hb.block(s,(x,0,pz+.62),(.14,.95,.3),hb.DARK,.03);hb.block(s,(x,0,pz-.62),(.14,.95,.3),hb.DARK,.03)
 bottom=pz+.48+(p['opening'])*1.0
 if 'gate' not in hidden:
  P.tube(s,(GX,-.1,bottom+.5),(GX,-.1,p['gate_z']),.05,hb.STEEL,n=10)
  hb.block(s,(GX,-.1,bottom+.35),(.22,.62,.9),hb.BRASS,.03)
 if beat in (2,3,5,6):
  sg=1 if beat==6 else -1;hb.arrow(s,(GX+.5,-.6,3.05-.3*sg),(GX+.5,-.6,3.05+.3*sg),hb.ARROW,.04)   # shows which way the gate goes
 if 'cover' not in hidden and cut<.99:
  z=pz+7.*cut;hb.block(s,(GX,-.62,z),(1.6,.1,1.2),hb.COVER,.05);P.rivets(s,[(GX+x,z+y) for x in (-.65,.65) for y in (-.45,.45)],.05,hb.STEEL,y=-.69)
 return p
SHOTS=[((.2,0,3.5),1.5,.2),((.4,0,3.2),1.6,.25),((-.1,0,3.7),1.65,-.2),((.3,0,3.4),1.65,.15),((.3,0,3.4),1.6,.28),((.2,0,3.5),1.65,-.15),((.4,0,3.3),1.6,.2),((.2,0,3.5),1.5,.2)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 4.
