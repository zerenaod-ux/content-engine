"""Drum brake, front view with the drum's face removed: a cast-iron drum ring turns with the wheel; inside it two curved
steel shoes with brown friction linings pivot on an anchor pin at the bottom. A wheel cylinder at the top pushes the
shoes' upper ends apart, the linings press on the inside of the drum and friction stops it; red return springs pull the
shoes back when the push ends. Teaching model: geometry is to scale, the stopping time is shortened."""
import functools,math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
Z=3.4
RD=1.78                  # drum braking surface radius
LIN=(.10,.26)            # lining: gap to drum at rest .. thickness
ANCHOR=(0.,Z-1.42)       # both shoes pivot here
TOP=None                 # wheel cylinder height: set below to the shoe tips, so the pistons push right on them
TILT=.07                 # replaced below: the swing at which the linings just touch the drum
IRON=(96,101,108);LINING=(122,82,58);SPRING=(196,58,46);SHOE=(178,190,198)

def _u(t,beat):return max(0.,min(1.,progress(t,beat)))
def state(t,tl):
 """drum = wheel turn (radians); push = shoe push 0..1 (1 = linings on the drum)."""
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 u2,u3,u5,u6=_u(t,b[2]),_u(t,b[3]),_u(t,b[5]),_u(t,b[6])
 spin_up=lambda u:u*u/2          # distance while speeding up from rest to unit speed over the beat
 slow=lambda u:u-u*u/2           # distance while slowing from unit speed to rest
 run=lambda u:u                  # steady unit speed
 # beat 2: wheel speeds up and turns freely; beat 3: shoes press and the drum slows to a stop; beat 5: shoes let go, wheel speeds up;
 # beat 6: shoes press again and stop it. Speed is continuous at every joint.
 free=max(0.,(u5-.45)/.55)       # beat 5: the drum may only speed up once the springs have pulled the shoes off
 drum=4.0*(spin_up(u2)+slow(u3)+.55*spin_up(free)+slow(u6))   # speed matches at every beat joint
 push=ease(min(1.,u3/.35))*(1-ease(min(1.,u5/.45)))+ease(min(1.,u6/.35))
 push=min(1.,push)
 return dict(beat=i,cut=ease(progress(t,b[1]))*(1-ease(progress(t,b[7]))),drum=drum,push=push)

@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def at(r,a,y=0.):return (r*math.cos(a),y,Z+r*math.sin(a))

def _rot(p,ang):
 """Turn a point (x,z) about the anchor pin."""
 x,z=p[0]-ANCHOR[0],p[1]-ANCHOR[1];c,s_=math.cos(ang),math.sin(ang)
 return (ANCHOR[0]+c*x-s_*z,ANCHOR[1]+s_*x+c*z)

def _band(s,side,ang,r0,r1,y0,y1,color,a0,a1,n=18,edge=True):
 """Curved band (lining or shoe rim) for one shoe, turned about the anchor by ang."""
 pts=[]
 for k in range(n+1):
  a=a0+(a1-a0)*k/n
  pts.append((_rot((r0*math.cos(a),Z+r0*math.sin(a)),ang),_rot((r1*math.cos(a),Z+r1*math.sin(a)),ang),a))
 for (i0,o0,a),(i1,o1,b) in zip(pts,pts[1:]):
  m=(a+b)/2
  s.face([(o0[0],y0,o0[1]),(o1[0],y0,o1[1]),(i1[0],y0,i1[1]),(i0[0],y0,i0[1])],hb.sh(color,1.0+.08*math.cos(m-1.)))
  if edge:
   s.face([(o0[0],y0,o0[1]),(o1[0],y0,o1[1]),(o1[0],y1,o1[1]),(o0[0],y1,o0[1])],hb.sh(color,.6+.3*(.5+.5*math.cos(m-1.))))
   s.face([(i0[0],y0,i0[1]),(i1[0],y0,i1[1]),(i1[0],y1,i1[1]),(i0[0],y1,i0[1])],hb.sh(color,.5+.25*(.5+.5*math.cos(m+2.))))

ARC=(math.radians(28),math.radians(150))   # each shoe spans this much of the drum, measured from the bottom
def shoe_arc(side):
 """Angles (a0,a1) the shoe covers; side -1 = left shoe, +1 = right shoe."""
 lo,hi=ARC
 if side<0:return (math.pi*1.5-hi,math.pi*1.5-lo)
 return (-math.pi/2+lo,-math.pi/2+hi)

def shoe_angle(side,push):
 """Left shoe turns clockwise about the anchor (its top goes left), right shoe the other way."""
 return -side*TILT*push

def shoe_top(side,push):
 a0,a1=shoe_arc(side);a=a1 if side>0 else a0;r=RD-LIN[0]-LIN[1]-.06
 return _rot((r*math.cos(a),Z+r*math.sin(a)),shoe_angle(side,push))

def lining_gap(push):
 """Smallest gap between a lining and the drum (negative would mean the lining is inside the iron)."""
 g=[]
 for side in (-1,1):
  a0,a1=shoe_arc(side)
  for k in range(41):
   a=a0+(a1-a0)*k/40;x,z=_rot(((RD-LIN[0])*math.cos(a),Z+(RD-LIN[0])*math.sin(a)),shoe_angle(side,push))
   g.append(RD-math.hypot(x,z-Z))
 return min(g)

def _touch_tilt(contact=.004):
 global TILT
 lo,hi=0.,.2
 for _ in range(40):
  TILT=(lo+hi)/2
  if lining_gap(1.)>contact:lo=TILT
  else:hi=TILT
 return TILT
TILT=_touch_tilt()   # full push = linings pressed on the drum, never inside the iron
TOP=shoe_top(1,0.)[1]-Z

def drum(s,angle,y0,y1):
 """Cast-iron drum ring: machined braking surface inside, cooling fins and a painted mark outside so the turn is visible."""
 n=64;ro=RD+.34
 for k in range(n):
  a=angle+k*2*math.pi/n;b=a+2*math.pi/n;m=(a+b)/2;q=.06*math.cos(m-.9)
  s.face([at(ro,a,y0),at(ro,b,y0),at(RD+.05,b,y0),at(RD+.05,a,y0)],hb.sh(IRON,1.0+q))
  s.face([at(RD+.05,a,y0-.01),at(RD+.05,b,y0-.01),at(RD,b,y0-.01),at(RD,a,y0-.01)],hb.sh(IRON,1.3+q))
  s.face([at(RD,a,y0),at(RD,b,y0),at(RD,b,y1),at(RD,a,y1)],hb.sh((168,172,176),.55+.3*(.5+.5*math.cos(m+2.2))),bias=-.3)
 for k in range(48):   # thin cooling ribs cast on the outside
  a=angle+k*2*math.pi/48;c,d=math.cos(a),math.sin(a);w=.022
  pts=[(ro*c-w*d,Z+ro*d+w*c),(ro*c+w*d,Z+ro*d-w*c),((ro+.08)*c+w*d,Z+(ro+.08)*d-w*c),((ro+.08)*c-w*d,Z+(ro+.08)*d+w*c)]
  s.face([(x,y0+.02,z) for x,z in pts],hb.sh(IRON,1.12+.08*math.cos(a-1.)))
  s.face([(pts[1][0],y0+.02,pts[1][1]),(pts[2][0],y0+.02,pts[2][1]),(pts[2][0],y1-.1,pts[2][1]),(pts[1][0],y1-.1,pts[1][1])],hb.sh(IRON,.7))
 a=angle+.3;w=.07   # white paint mark
 s.face([at(RD+.08,a-w,y0-.02),at(RD+.08,a+w,y0-.02),at(ro-.03,a+w*.8,y0-.02),at(ro-.03,a-w*.8,y0-.02)],(244,238,214),bias=.2)
 P.rivets(s,[((RD+.2)*math.cos(angle+k*2*math.pi/5+.9),Z+(RD+.2)*math.sin(angle+k*2*math.pi/5+.9)) for k in range(5)],.05,hb.STEEL,y=y0-.02)

def shoe(s,side,push,parts):
 a0,a1=shoe_arc(side);ang=shoe_angle(side,push)
 r_lin=RD-LIN[0];r_rim=r_lin-LIN[1]
 if 'linings' not in parts:_band(s,side,ang,r_rim,r_lin,-.2,.2,LINING,a0+.06,a1-.06)
 if 'shoes' not in parts:
  _band(s,side,ang,r_rim-.1,r_rim,-.25,.25,SHOE,a0,a1)
  _band(s,side,ang,r_rim-.42,r_rim-.1,-.03,.05,hb.sh(SHOE,.92),a0+.05,a1-.04,edge=False)   # web
  for k in range(5):   # rivets holding the lining
   a=a0+(a1-a0)*(k+.5)/5;x,z=_rot(((r_rim-.05)*math.cos(a),Z+(r_rim-.05)*math.sin(a)),ang)
   P.rivets(s,[(x,z)],.035,hb.BRASS,y=-.27)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);ang=-p['drum'];push=p['push'];cut=p['cut'];beat=p['beat']
 if 'housing' not in hidden:
  P.plate(s,(0,.75,Z),(5.7,.14,5.9),hb.PLATE,tiles=(8,8))
  hb.block(s,(0,.2,.4),(5.3,1.0,.5),hb.DARK,.07)
  for x in (-1.45,1.45):hb.block(s,(x,.2,.95),(.62,.7,.8),hb.MID,.05)
  P.rivets(s,[(x,z) for x in (-2.5,2.5) for z in (1.05,5.75)],.08,hb.BRASS,y=.64)
 if 'backing' not in hidden:
  P.disc(s,(0,0,Z),RD-.02,.42,hb.sh(hb.DARK,1.05),n=60)
  P.annulus(s,(0,0,Z),.62,.0,.4,hb.sh(hb.MID,1.1),n=30)
  for k in range(5):   # wheel studs on the axle flange (fixed to the axle, not the drum, in this model)
   x,_,z=at(.42,k*2*math.pi/5+.3);hb.hexhead(s,x,z,.32,.07,.2,hb.STEEL,depth=.12)
 if 'anchor' not in hidden:
  hb.block(s,(ANCHOR[0],.05,ANCHOR[1]-.02),(.5,.5,.3),hb.MID,.05);hb.pin(s,ANCHOR[0],ANCHOR[1],-.12,.11,hb.STEEL,length=.5)
 shoe(s,-1,push,hidden);shoe(s,1,push,hidden)
 if 'springs' not in hidden:
  l,r=shoe_top(-1,push),shoe_top(1,push)
  P.spring(s,(l[0]+.12,-.32,l[1]-.32),(r[0]-.12,-.32,r[1]-.32),9,.07,.022,SPRING)
  P.spring(s,(-.5,-.32,ANCHOR[1]+.38),(.5,-.32,ANCHOR[1]+.38),6,.06,.02,SPRING)
 if 'cylinder' not in hidden:
  l,r=shoe_top(-1,push),shoe_top(1,push);zc=Z+TOP
  hb.block(s,(0,-.05,zc),(1.0,.42,.34),(150,40,36),.06)
  P.tube(s,(-.55,-.05,zc),(.55,-.05,zc),.15,hb.sh((150,40,36),1.1),n=18,chamfer=.02)
  for side,q in ((-1,l),(1,r)):   # pistons reach out to the shoe tops
   x0=side*.5;x1=q[0]-side*.02
   P.tube(s,(x0,-.05,zc),(x1,-.05,zc),.11,hb.sh(hb.STEEL,1.15),n=16,chamfer=.02)
  hb.hexhead(s,0,zc+.2,-.32,.07,0,hb.BRASS,depth=.1)   # bleed screw
 if 'drum' not in hidden:drum(s,ang,-.35,.4)
 if beat in (2,5):
  r=2.7;a0=math.pi/2+.32;pts=[at(r,a0-.64*k/6,-.5) for k in range(7)]
  for u,v in zip(pts[:-2],pts[1:-1]):s.beam(u,v,.04,hb.ARROW)
  hb.arrow(s,pts[-2],pts[-1],hb.ARROW,.04)
 if beat in (3,6) and push>.05:
  for side in (-1,1):
   q=shoe_top(side,push);hb.arrow(s,(q[0]-side*.05,-.6,q[1]-.6),(q[0]+side*.28,-.6,q[1]-.6),hb.ARROW,.03)
 if 'cover' not in hidden and cut<.99:
  zc=Z+7.*cut;n=48;R=RD+.36
  for k in range(n):
   a0=k*2*math.pi/n;a1=a0+2*math.pi/n
   for lo,hi,m in ((.0,.6,1.12),(.6,R-.3,.96),(R-.3,R,1.06),(R,R+.12,1.26)):
    s.face([(rr*math.cos(q),-.75,zc+rr*math.sin(q)) for rr,q in ((hi,a0),(hi,a1),(lo,a1),(lo,a0))],hb.sh(IRON,m+.07*math.cos(a0-.9)),bias=1.)
  for k in range(5):
   x,z=.42*math.cos(k*2*math.pi/5+.3),zc+.42*math.sin(k*2*math.pi/5+.3)
   s.face([(x+.09*math.cos(j*math.pi/6),-.78,z+.09*math.sin(j*math.pi/6)) for j in range(12)],hb.STEEL,bias=1.1)
 return p
SHOTS=[((0,0,3.2),1.6,.28),((0,0,3.4),1.7,.2),((0,0,3.4),1.85,-.3),((0,0,3.5),2.0,.3),((0,0,3.4),1.9,.12),((0,0,3.4),1.95,-.35),((0,0,3.5),1.9,.3),((0,0,3.2),1.6,.28)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 4.
