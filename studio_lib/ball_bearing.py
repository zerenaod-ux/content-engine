"""Deep-groove ball bearing, front view: the outer ring is fixed, the shaft turns the inner ring, and eight balls roll between them in a brass cage.
Exact rolling without slip: with inner contact radius RI and outer contact radius RO, the cage turns RI/(RI+RO) as far as the shaft. Teaching model."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient,sphere
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
N=8;RI=.95;RO=1.75;BALL=(RO-RI)/2;PITCH=(RO+RI)/2;Z=3.4;CAGE=RI/(RI+RO)

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 shaft=2.4*e[2]+2.2*e[3]+2.4*e[5]-2.0*e[6]
 return dict(beat=i,cut=e[1]*(1-e[7]),shaft=shaft,cage=shaft*CAGE)
@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def at(r,a,y=0.):return (r*math.cos(a),y,Z+r*math.sin(a))
def ring(s,r_out,r_in,y0,y1,color,angle=0.,n=48):
 """Hollow ring along y: lit front face with machined edge strips, outer wall and inner wall."""
 P.annulus(s,(0,0,Z),r_out,r_in,y1,hb.sh(color,.6),n=n,angle=angle)
 for k in range(n):
  a=angle+k*2*math.pi/n;b=a+2*math.pi/n;k1=.75+.3*math.cos(a-1.);k2=.6+.25*math.cos(a+2.1)
  s.face([at(r_out,a,y0),at(r_out,b,y0),at(r_out,b,y1),at(r_out,a,y1)],hb.sh(color,k1))
  s.face([at(r_in,a,y0),at(r_in,b,y0),at(r_in,b,y1),at(r_in,a,y1)],hb.sh(color,k2))
  for lo,hi,m in ((r_in,r_in+.05,1.2),(r_in+.05,r_out-.05,.98),(r_out-.05,r_out,1.16)):
   s.face([at(hi,a,y0),at(hi,b,y0),at(lo,b,y0),at(lo,a,y0)],hb.sh(color,m+.06*math.cos(a-.8)))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);shaft=-p['shaft'];cage=-p['cage'];cut=p['cut'];beat=p['beat']
 if 'housing' not in hidden:
  P.plate(s,(0,.75,3.4),(5.4,.14,5.6),hb.PLATE,tiles=(8,8))
  hb.block(s,(0,.2,.55),(5.0,1.0,.5),hb.DARK,.07)
  for x in (-1.3,1.3):hb.block(s,(x,.2,1.1),(.6,.7,.8),hb.MID,.05)
  P.rivets(s,[(x,z) for x in (-2.35,2.35) for z in (1.2,5.6)],.08,hb.BRASS,y=.64)
 if 'outer' not in hidden:
  ring(s,RO+.45,RO,-.32,.4,hb.MID)
  P.rivets(s,[((RO+.23)*math.cos(a),Z+(RO+.23)*math.sin(a)) for a in (k*math.pi/4+.39 for k in range(8))],.06,hb.BRASS,y=-.35)
 if 'cage' not in hidden:
  for k in range(N):
   a=cage+(k+.5)*2*math.pi/N
   for j in (-1,0,1):
    a0=a+j*.09-.045;a1=a0+.09
    f=[at(PITCH+.13,a0,-.12),at(PITCH+.13,a1,-.12),at(PITCH-.13,a1,-.12),at(PITCH-.13,a0,-.12)]
    s.face([(x,.12,z) for x,_,z in f],hb.sh(hb.BRASS,.6));s.face(f,hb.sh(hb.BRASS,1.02+.05*j))
    s.face([f[0],f[1],(f[1][0],.12,f[1][2]),(f[0][0],.12,f[0][2])],hb.sh(hb.BRASS,.8))
 if 'balls' not in hidden:
  for k in range(N):
   x,_,z=at(PITCH,cage+k*2*math.pi/N)
   sphere(s,(x,0,z),BALL*.985,hb.WARM if k==0 else (200,211,219),n=16,bands=8)   # one warm ball lets the eye follow the slow orbit
 if 'inner' not in hidden:
  ring(s,RI,.55,-.32,.4,hb.STEEL,angle=shaft)
  for k in range(3):
   q=at(.76,shaft+k*2*math.pi/3);P.disc(s,q,.07,-.35,hb.sh(hb.STEEL,.55),n=14)
 if 'shaft' not in hidden:
  P.tube(s,(0,-.75,Z),(0,.7,Z),.54,hb.sh(hb.STEEL,.85),n=28,chamfer=.07)
  c,d=math.cos(shaft),math.sin(shaft)
  hb.bar(s,(0,Z),(.36*c,Z+.36*d),.15,.06,-.80,hb.RED,eyes=False)
 if beat in (2,3,5,6):
  sg=1 if beat==6 else -1;r=2.65;a0=math.pi/2-sg*.32;pts=[at(r,a0+sg*.64*k/6,-.5) for k in range(7)]
  for u,v in zip(pts[:-2],pts[1:-1]):s.beam(u,v,.04,hb.ARROW)
  hb.arrow(s,pts[-2],pts[-1],hb.ARROW,.04)
 if 'cover' not in hidden and cut<.99:
  zc=Z+7.*cut;n=40
  # One shield in front of every ball: the bias keeps the painter's sort from letting balls show through it.
  for k in range(n):
   a0=k*2*math.pi/n;a1=a0+2*math.pi/n
   for lo,hi,m in ((.6,.7,1.2),(.7,1.25,.95),(1.25,RO,1.05),(RO,RO+.1,1.25)):
    s.face([(r*math.cos(q),-.42,zc+r*math.sin(q)) for r,q in ((hi,a0),(hi,a1),(lo,a1),(lo,a0))],hb.sh(hb.COVER,m+.07*math.cos(a0-.9)),bias=1.)
  for k in range(6):
   x,z=1.5*math.cos(k*math.pi/3),zc+1.5*math.sin(k*math.pi/3)
   s.face([(x+.07*math.cos(j*math.pi/6),-.45,z+.07*math.sin(j*math.pi/6)) for j in range(12)],hb.STEEL,bias=1.1)
 return p
SHOTS=[((0,0,3.2),1.75,.28),((0,0,3.4),1.85,.2),((0,0,3.4),2.0,-.3),((0,0,3.4),2.15,.32),((0,0,3.4),2.05,.12),((0,0,3.4),2.1,-.35),((0,0,3.4),1.95,.3),((0,0,3.2),1.75,.28)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 4.
