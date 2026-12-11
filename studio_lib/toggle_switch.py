"""Toggle light switch (side cutaway, simplified): the handle pivots on an axle. A spring-loaded plunger in the handle presses on a rocking
contact bar below. While the handle moves, the plunger slides along the rocker; once it passes over the rocker's pivot (over-centre),
the squeezed spring snaps the rocker to the other side in an instant, so the contacts close or open quickly, never half-way.
Closed contacts complete the lamp circuit. Chain of linked parts: handle -> plunger and spring -> rocker -> contacts -> lamp. Hand-built 2026-12-11. Teaching model."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
L=(-.9,4.75);R=(-.9,2.35);TILT=math.radians(16);HTRAVEL=math.radians(30)
LAMP=(2.1,4.4)

def _rocker(lever):
 """lever -1 (off) .. +1 (on); the rocker snaps only once the plunger has passed the centre."""
 return math.tanh(9*lever)/math.tanh(9.)
def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 lever=-1+2*e[2]-2*e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),lever=lever,rocker=_rocker(lever),light=e[3]-e[6])
@functools.lru_cache(maxsize=1)
def background():return gradient((16,20,32),(46,52,70))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];lv=p['lever'];rk=p['rocker'];lt=max(0.,min(1.,p['light']));cut=p['cut']
 ha=math.pi/2-HTRAVEL*lv                        # handle direction (up, tilted right when on)
 pa=ha+math.pi                                  # plunger points the other way, down towards the rocker
 ra=-TILT*rk                                    # rocker tilt: right end down when on
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'housing' not in hidden:
  hb.block(s,(L[0],.05,L[1]-.05),(2.6,.3,.4),(226,222,210),.06)        # wall plate the handle pokes through
  hb.block(s,(L[0]-1.45,.05,3.55),(.25,.3,2.7),hb.sh(hb.DARK,1.35),.04)
  hb.block(s,(L[0]+1.45,.05,3.55),(.25,.3,2.7),hb.sh(hb.DARK,1.35),.04)
  hb.block(s,(L[0],.05,2.05),(3.1,.3,.25),hb.sh(hb.DARK,1.35),.04)
 if 'handle' not in hidden:
  tip=(L[0]+1.55*math.cos(ha),L[1]+1.55*math.sin(ha))
  hb.bar(s,L,tip,.34,.2,-.4,(236,232,222))
  P.tube(s,(L[0],-.3,L[1]),(L[0],-.62,L[1]),.15,hb.STEEL,n=12,chamfer=.03)
 if 'plunger' not in hidden:
  a=(L[0]+.25*math.cos(pa),L[1]+.25*math.sin(pa));b=(L[0]+1.5*math.cos(pa),L[1]+1.5*math.sin(pa))
  P.spring(s,(a[0],-.35,a[1]),(b[0],-.35,b[1]),7,.14,.035,(196,206,196))
  head=(L[0]+2.2*math.cos(pa),L[1]+2.2*math.sin(pa))   # plunger head pressing on the rocker
  hb.bar(s,b,head,.18,.12,-.36,hb.sh(hb.STEEL,1.05),eyes=False)
  P.disc(s,(head[0],0,head[1]),.13,-.42,hb.BRASS,n=16)
 if 'rocker' not in hidden:
  l=(R[0]-1.05*math.cos(ra),R[1]-1.05*math.sin(ra));r=(R[0]+1.05*math.cos(ra),R[1]+1.05*math.sin(ra))
  hb.bar(s,l,r,.24,.14,-.3,hb.sh(hb.BRASS,.95))
  P.tube(s,(R[0],-.2,R[1]),(R[0],-.5,R[1]),.12,hb.STEEL,n=12,chamfer=.03)
  for q in (l,r):P.disc(s,(q[0],0,q[1]-.12),.11,-.4,hb.sh(hb.BRASS,1.2),n=14)
 if 'contacts' not in hidden:
  for dx,col in ((-1.05,hb.sh(hb.STEEL,.8)),(1.05,hb.sh(hb.BRASS,1.15))):
   z=R[1]-1.05*math.sin(TILT)-.3
   hb.block(s,(R[0]+dx,-.25,z),(.34,.22,.16),col,.03)
 if 'lamp' not in hidden:
  glow=tuple(int(a+(b-a)*lt) for a,b in zip((70,74,80),(255,226,140)))
  if lt>.05:P.disc(s,(LAMP[0],0,LAMP[1]),.62+.25*lt,-.05,tuple(int(c*.55) for c in glow),n=36)
  P.disc(s,(LAMP[0],0,LAMP[1]),.55,-.25,glow,n=36)
  hb.block(s,(LAMP[0],-.2,LAMP[1]-.75),(.45,.3,.35),hb.sh(hb.STEEL,.9),.04)
  z=R[1]-1.05*math.sin(TILT)-.3
  s.beam((R[0]+1.25,-.2,z),(LAMP[0]-.1,-.2,LAMP[1]-.9),.035,(214,132,60))
  s.beam((R[0],-.2,R[1]-.35),(LAMP[0]+.15,-.2,R[1]-.35),.035,(214,132,60))
  s.beam((LAMP[0]+.15,-.2,R[1]-.35),(LAMP[0]+.15,-.2,LAMP[1]-.9),.035,(214,132,60))
 if beat==2:hb.arrow(s,(L[0]-.6,-1.1,L[1]+1.9),(L[0]+.7,-1.1,L[1]+1.9),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(L[0]+.7,-1.1,L[1]+1.9),(L[0]-.6,-1.1,L[1]+1.9),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.8), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((-.6, 0, 3.6), 1.25, -0.45), ((.4, 0, 3.6), 1.3, 0.6), ((-.6, 0, 3.6), 1.3, 0.2), ((-.6, 0, 3.6), 1.25, -0.6), ((.4, 0, 3.8), 1.3, 0.4), ((0, 0, 3.8), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
