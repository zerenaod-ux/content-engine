"""Hand-crank music box, seen from the front and above: a brass cylinder studded with steel pins lies across the box;
a steel comb's teeth rest their tips against the cylinder's front. Turning the crank turns the cylinder, each pin lifts
one tooth and slips past it, and the freed tooth springs back and rings. Longer teeth (left) ring lower notes.
The pins spell the first line of the traditional tune "Twinkle, Twinkle, Little Star". Teaching model: no sound is drawn."""
import functools,math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
AXIS_Y,AXIS_Z,RC=.45,2.55,.62           # cylinder axis (along x), radius
X0,X1=-1.95,1.35                         # cylinder ends
NT=12;TX0,TW,TG=-1.72,.205,.05           # comb: teeth count, first tooth x, width, gap
TIP_Y=AXIS_Y-RC-.03                      # tooth tips rest just in front of the cylinder surface
PIN=.15                                  # pin height above the cylinder surface
TUNE=[0,0,7,7,9,9,7,5,5,4,4,2,2,0]       # tooth per note (C=0 D=2 E=4 F=5 G=7 A=9): C C G G A A G F F E E D D C
SPACING=2*math.pi/16                     # one note every sixteenth of a turn
BRASS=hb.BRASS;WOOD=(116,70,40);WOOD_D=(78,46,26);COMB=(168,178,190)

def tooth_x(k):return TX0+k*(TW+TG)+TW/2
def tooth_len(k):return 1.5-.62*k/(NT-1)          # longer teeth on the left ring lower

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 drum=2*math.pi*(.3*e[2]+.3*e[3]+.3*e[5]-.22*e[6])
 return dict(beat=i,cut=e[1]*(1-e[7]),drum=drum,crank=drum)

@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def pins(drum):
 """(tooth, angle) of every pin; angle 0 points straight at the comb (towards the viewer, -y). The cylinder turns so the
 front of it moves upward: a pin reaches a tooth from below, lifts it and slips past."""
 return [(k,-.6-j*SPACING+drum) for j,k in enumerate(TUNE)]   # note j reaches the comb after j sixteenths of a turn

def lift(k,drum):
 """How far tooth k's tip is lifted (scene units): pushed up while a pin passes under it, then a fading ring."""
 out=0.
 for kk,a in pins(drum):
  if kk!=k:continue
  d=(a+math.pi)%(2*math.pi)-math.pi   # pin angle relative to the comb direction
  if -.28<=d<=0:out=max(out,.1*(1+d/.28)) if False else max(out,.1*(.28+d)/.28)
  elif 0<d<1.2:out+=.07*math.exp(-d/.32)*math.cos(d*26)
 return out

def X(x,y,z):return (x,y,z)

def cylinder(s,drum,hidden):
 if 'cylinder' not in hidden:
  P.tube(s,(X0,AXIS_Y,AXIS_Z),(X1,AXIS_Y,AXIS_Z),RC,BRASS,n=40,chamfer=.04)
  for x in (X0-.02,X1+.02):   # end flanges with a painted mark so the turn is visible
   P.tube(s,(x-.04,AXIS_Y,AXIS_Z),(x+.04,AXIS_Y,AXIS_Z),RC+.07,hb.sh(BRASS,.85),n=40,chamfer=.02)
  a=drum+1.1-math.pi/2;c,d=math.cos(a),math.sin(a)
  s.face([X(X1+.07,AXIS_Y+(RC-.05)*d-.05*c,AXIS_Z+(RC-.05)*c+.05*d),X(X1+.07,AXIS_Y+(RC-.05)*d+.05*c,AXIS_Z+(RC-.05)*c-.05*d),X(X1+.07,AXIS_Y+.2*d+.05*c,AXIS_Z+.2*c-.05*d),X(X1+.07,AXIS_Y+.2*d-.05*c,AXIS_Z+.2*c+.05*d)],hb.RED,bias=.3)
 if 'pins' not in hidden:
  for k,a in pins(drum):
   # angle 0 = towards -y (the comb); positive angles go upward over the top
   dy,dz=-math.cos(a),math.sin(a)
   if dy>.75:continue   # pins at the back of the cylinder are hidden by it
   x=tooth_x(k);p0=(x,AXIS_Y+RC*.95*dy,AXIS_Z+RC*.95*dz);p1=(x,AXIS_Y+(RC+PIN)*dy,AXIS_Z+(RC+PIN)*dz)
   P.tube(s,p0,p1,.045,hb.sh(hb.STEEL,1.25),n=10,chamfer=.01)

def comb(s,drum,hidden):
 if 'comb' not in hidden:
  for k in range(NT):
   x0=tooth_x(k)-TW/2;x1=x0+TW;L=tooth_len(k);root=TIP_Y-L;lf=lift(k,drum);z=AXIS_Z-.02
   # tooth: flat root half, then the free half bends up towards the tip
   ym=root+L*.45;segs=[(root,ym,0.,0.),(ym,TIP_Y,0.,lf)]
   for ya,yb,za,zb in segs:
    s.face([X(x0,ya,z+za),X(x1,ya,z+za),X(x1,yb,z+zb),X(x0,yb,z+zb)],hb.sh(COMB,1.05+.05*math.cos(k*.6)))
    s.face([X(x1,ya,z+za),X(x1,yb,z+zb),X(x1,yb,z+zb-.06),X(x1,ya,z+za-.06)],hb.sh(COMB,.66))
   s.face([X(x0,TIP_Y,z+lf),X(x1,TIP_Y,z+lf),X(x1,TIP_Y,z+lf-.06),X(x0,TIP_Y,z+lf-.06)],hb.sh(COMB,1.3),bias=.05)   # bright tip edge
  # comb root block: one solid piece, stepped to each tooth's root, screwed to the bedplate
  ys=[TIP_Y-tooth_len(k) for k in range(NT)]
  hb.block(s,(tooth_x(0)+(tooth_x(NT-1)-tooth_x(0))/2,min(ys)-.35,AXIS_Z-.12),(NT*(TW+TG)+.15,.7,.36),hb.sh(hb.MID,1.05),.05)
  for k in range(NT):
   y=ys[k];hb.block(s,(tooth_x(k),(min(ys)+y)/2-.02,AXIS_Z-.08),(TW+TG+.01,y-min(ys)+.08,.2),hb.sh(hb.MID,.95+.05*(k%2)),.02)
  for x in (tooth_x(1),tooth_x(5),tooth_x(9)):hb.hexhead(s,x,AXIS_Z+.07,min(ys)-.35,.07,0,hb.STEEL,depth=.06)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);drum=p['drum'];cut=p['cut'];beat=p['beat']
 if 'box' not in hidden:   # wooden box with a brass bedplate
  hb.block(s,(-.3,-.1,1.65),(4.9,3.4,1.2),WOOD,.08)
  P.plate(s,(-.3,-.15,AXIS_Z-.32),(4.5,3.0,.08),hb.sh(BRASS,.7),tiles=(6,4))
  for x,y in ((-2.35,-1.4),(1.75,-1.4),(-2.35,1.35),(1.75,1.35)):P.rivets(s,[(x,AXIS_Z-.26)],.05,hb.BRASS,y=y)
 if 'posts' not in hidden:
  for x in (X0-.28,X1+.28):
   hb.block(s,(x,AXIS_Y,AXIS_Z-.42),(.22,.5,.6),hb.sh(BRASS,.9),.04)
   P.tube(s,(x-.14,AXIS_Y,AXIS_Z),(x+.14,AXIS_Y,AXIS_Z),.11,hb.STEEL,n=14,chamfer=.02)
 cylinder(s,drum,hidden)
 comb(s,drum,hidden)
 if 'crank' not in hidden:   # crank on the right end of the cylinder's axle
  a=drum;cx=X1+.62;arm=(cx,AXIS_Y-.62*math.cos(a+.6),AXIS_Z+.62*math.sin(a+.6))
  P.tube(s,(X1+.3,AXIS_Y,AXIS_Z),(cx+.05,AXIS_Y,AXIS_Z),.07,hb.STEEL,n=12)
  s.beam((cx,AXIS_Y,AXIS_Z),arm,.06,hb.sh(BRASS,1.05))
  P.tube(s,arm,(arm[0]+.42,arm[1],arm[2]),.09,(64,40,26),n=14,chamfer=.03)   # wooden knob
 if beat in (2,3,5,6):   # rotation arrow over the right end
  sg=-1 if beat==6 else 1;r=RC+.42;pts=[(X1+.45,AXIS_Y-r*math.cos(.2+sg*.9*k/6),AXIS_Z+r*math.sin(.2+sg*.9*k/6)) for k in range(7)]
  for u,v in zip(pts[:-2],pts[1:-1]):s.beam(u,v,.035,hb.ARROW)
  hb.arrow(s,pts[-2],pts[-1],hb.ARROW,.035)
 if 'cover' not in hidden and cut<.99:   # the box lid lifts away
  zc=AXIS_Z+1.05+6.5*cut
  P.plate(s,(-.3,-.1,zc),(5.0,3.5,.18),WOOD,tiles=(6,4))
  for k in range(5):
   x=-2.3+k*1.0;s.face([X(x,-1.9,zc-.1),X(x+.5,-1.9,zc-.1),X(x+.5,-1.9,zc+.1),X(x,-1.9,zc+.1)],hb.sh(WOOD_D,1.1),bias=1.)
  P.rivets(s,[(-.3,zc)],.12,hb.BRASS,y=-1.92)
 return p
SHOTS=[((-.2,-.4,2.2),1.45,.3),((-.3,-.4,2.3),1.5,.22),((-.3,-.5,2.4),1.5,-.25),((-.5,-.3,2.5),2.3,.3),((-.3,-.5,2.4),1.55,.1),((.2,-.3,2.5),2.0,-.3),((-.3,-.5,2.4),1.5,.28),((-.2,-.4,2.2),1.45,.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 17.   # steep: the comb's depth fills the tall frame
