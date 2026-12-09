"""Planetary (epicyclic) gear set, front view: a steel sun gear in the middle, three brass planet gears around it,
an internal ring gear outside them, and an orange carrier that holds the planets.

Teeth: sun 18, planets 12, ring 42 (ring = sun + 2 x planet; (18+42)/3 is whole, so three equal planets assemble).
Every angle below obeys the Willis relation (sun - carrier) = -(ring - carrier) * 42/18, so the teeth stay meshed
in every frame. With the ring held, the carrier turns 18/60 as far as the sun: a 10 : 3 reduction (about 3.3 : 1). Teaching model."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
ZS,ZP,ZR=18,12,42
M=3.6/42                       # tooth size (module): pitch radius = M * teeth / 2
RS,RP,RR=M*ZS/2,M*ZP/2,M*ZR/2
ARM=RS+RP                   # carrier radius: sun centre to planet centre
Z=3.4;RATIO=ZS/(ZS+ZR)      # carrier turn per sun turn with the ring held
ADD,DED=.95*M,1.15*M            # tooth height outside / inside the pitch circle
SUN_C=(188,200,210);PLANET_C=hb.BRASS;RING_C=(104,118,130);CARRIER_C=(214,96,52)

def state(t,tl):
 """sun = input turn; carrier = output turn; ring held (it never moves in this video)."""
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 sun=3.4*e[2]+3.4*e[3]+3.4*e[5]-3.4*e[6]
 return dict(beat=i,cut=e[1]*(1-e[7]),sun=sun,carrier=sun*RATIO)

@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def at(r,a,y=0.):return (r*math.cos(a),y,Z+r*math.sin(a))

def planet_angle(sun,beta):
 """Planet spin that keeps a planet at direction beta meshed with the sun (half-pitch tooth/gap rule)."""
 ps=2*math.pi/ZS;pp=2*math.pi/ZP
 return beta+math.pi-(sun+.5*ps-beta)*ZS/ZP

def ring_angle(sun,carrier):
 """Ring position that meshes with the planets (Willis). With the ring held, sun and carrier keep this constant."""
 return carrier-(sun-carrier)*ZS/ZR+RING0

def _ring0():
 # Solve the ring's tooth phase once from planet 0 at rest: its outward tooth must sit in a ring gap.
 pp=2*math.pi/ZP;pr=2*math.pi/ZR;b=planet_angle(0.,0.)
 # planet tooth offset from the contact direction (0) in tooth-phase units must equal the ring gap offset
 return ((ZP*(b+.5*pp))%(2*math.pi))/ZR
RING0=_ring0()

def ring(s,r_out,angle,y0,y1):
 """Internal ring gear: teeth point inward. Lit front face, tooth flanks, outer wall and a machined outer band."""
 prof=[(a,2*RR-r) for a,r in P.tooth_profile(ZR,RR,angle,tip=DED/RR,root=ADD/RR)]   # reflect a spur outline about the pitch circle
 n=len(prof)
 for k in range(n):
  a0,r0=prof[k];a1,r1=prof[(k+1)%n];mid=(a0+a1)/2
  s.face([(r0*math.cos(a0),y0,Z+r0*math.sin(a0)),(r1*math.cos(a1),y0,Z+r1*math.sin(a1)),(r1*math.cos(a1),y1,Z+r1*math.sin(a1)),(r0*math.cos(a0),y1,Z+r0*math.sin(a0))],hb.sh(RING_C,.55+.35*(.5+.5*math.cos(mid+2.2))),bias=-.3)
  s.face([(r0*math.cos(a0),y0,Z+r0*math.sin(a0)),(r1*math.cos(a1),y0,Z+r1*math.sin(a1)),(r_out*math.cos(a1),y0,Z+r_out*math.sin(a1)),(r_out*math.cos(a0),y0,Z+r_out*math.sin(a0))],hb.sh(RING_C,1.0+.08*math.cos(mid-.8)))
 nb=60
 for k in range(nb):
  a=k*2*math.pi/nb;b=a+2*math.pi/nb;q=.06*math.cos(a-.9)
  s.face([at(r_out+.16,a,y0-.02),at(r_out+.16,b,y0-.02),at(r_out,b,y0-.02),at(r_out,a,y0-.02)],hb.sh(RING_C,1.22+q))
  s.face([at(r_out+.16,a,y0-.02),at(r_out+.16,b,y0-.02),at(r_out+.16,b,y1),at(r_out+.16,a,y1)],hb.sh(RING_C,.7+.25*math.cos(a-1.)))

def carrier(s,angle,y):
 """Orange three-arm carrier in front of the gears; a pin goes through each planet's hub."""
 for k in range(3):
  a=angle+k*2*math.pi/3;x,_,z=at(ARM,a)
  hb.bar(s,(0,Z),(x,z),.22,.1,y,CARRIER_C,eyes=False)
  P.tube(s,(x,y-.12,z),(x,y+.25,z),.085,hb.sh(hb.STEEL,1.1),n=14,chamfer=.02)
 P.tube(s,(0,y-.16,Z),(0,y+.1,Z),.34,hb.sh(CARRIER_C,1.05),n=28,chamfer=.05)
 P.rivets(s,[(.2*math.cos(angle+k*2*math.pi/3+math.pi/3),Z+.2*math.sin(angle+k*2*math.pi/3+math.pi/3)) for k in range(3)],.045,hb.BRASS,y=y-.18)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);sun=-p['sun'];car=-p['carrier'];cut=p['cut'];beat=p['beat']
 ra=ring_angle(sun,car)
 if 'housing' not in hidden:
  P.plate(s,(0,.75,Z),(5.6,.14,5.8),hb.PLATE,tiles=(8,8))
  hb.block(s,(0,.2,.45),(5.2,1.0,.5),hb.DARK,.07)
  for x in (-1.4,1.4):hb.block(s,(x,.2,1.0),(.62,.7,.8),hb.MID,.05)
  P.rivets(s,[(x,z) for x in (-2.45,2.45) for z in (1.1,5.7)],.08,hb.BRASS,y=.64)
 if 'ring' not in hidden:
  ring(s,RR+.42,ra,-.18,.3)
  P.rivets(s,[((RR+.5)*math.cos(a),Z+(RR+.5)*math.sin(a)) for a in (k*math.pi/4+.39 for k in range(8))],.06,hb.BRASS,y=-.23)
 if 'planets' not in hidden:
  for k in range(3):
   beta=car+k*2*math.pi/3;x,_,z=at(ARM,beta)
   P.gear(s,(x,0,z),RP,ZP,planet_angle(sun,beta),.36,PLANET_C,tip=ADD/RP,root=DED/RP,hub=.34,holes=3,hole_r=.13,mark=(k==0))
 if 'sun' not in hidden:
  P.gear(s,(0,0,Z),RS,ZS,sun,.4,SUN_C,tip=ADD/RS,root=DED/RS,hub=.36,holes=4,hole_r=.12)
 if 'carrier' not in hidden:carrier(s,car,-.42)
 if beat in (2,3,5,6):
  sg=1 if beat==6 else -1;r=2.75;a0=math.pi/2-sg*.32;pts=[at(r,a0+sg*.64*k/6,-.5) for k in range(7)]
  for u,v in zip(pts[:-2],pts[1:-1]):s.beam(u,v,.04,hb.ARROW)
  hb.arrow(s,pts[-2],pts[-1],hb.ARROW,.04)
 if 'cover' not in hidden and cut<.99:
  zc=Z+7.*cut;n=44;R=RR+.42
  for k in range(n):
   a0=k*2*math.pi/n;a1=a0+2*math.pi/n
   for lo,hi,m in ((.0,.45,1.1),(.45,R-.25,.95),(R-.25,R,1.06),(R,R+.12,1.25)):
    s.face([(r*math.cos(q),-.7,zc+r*math.sin(q)) for r,q in ((hi,a0),(hi,a1),(lo,a1),(lo,a0))],hb.sh(hb.COVER,m+.07*math.cos(a0-.9)),bias=1.)
  for k in range(8):
   x,z=(R-.12)*math.cos(k*math.pi/4+.2),zc+(R-.12)*math.sin(k*math.pi/4+.2)
   s.face([(x+.07*math.cos(j*math.pi/6),-.73,z+.07*math.sin(j*math.pi/6)) for j in range(12)],hb.STEEL,bias=1.1)
 return p
SHOTS=[((0,0,3.2),1.6,.28),((0,0,3.4),1.7,.2),((0,0,3.4),1.85,-.3),((0,0,3.4),2.0,.32),((0,0,3.4),1.9,.12),((0,0,3.4),1.95,-.35),((0,0,3.4),1.85,.3),((0,0,3.2),1.6,.28)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 4.
