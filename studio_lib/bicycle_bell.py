"""Rotary bicycle bell (seen from above, dome cut open): a thumb lever turns a 30-tooth gear on its pivot, which spins an 8-tooth pinion
carrying a rotor with two loose clappers. The spinning clappers strike the inside of the steel dome. A spring pulls the lever back,
the gears spin the rotor the other way, and the clappers strike again ("ding-ding"). Exact ratio 30/8: the rotor turns 3.75 times the lever angle.
Chain of linked parts: lever -> big gear -> pinion -> rotor -> clappers -> dome. Hand-built 2026-12-11. Teaching model, no sound drawn."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
D=(-.5,3.9);RD=1.95          # dome centre (rotor axle) and inner rim radius
NA=30;NB=8;RB=.34;RA=RB*NA/NB
SA=-.62;S=(D[0]+(RA+RB)*math.cos(SA),D[1]+(RA+RB)*math.sin(SA))   # lever pivot / big gear centre
SWING=.75                     # lever stroke (rad)
CL=1.7                        # clapper radius on the rotor

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 lever=SWING*(e[2]-e[3]+e[5]-e[6])       # pressed in drive, released in response, pressed in repeat, released in limit
 travel=SWING*(e[2]+e[3]+e[5]+e[6])      # total gear travel (both directions)
 rotor=-lever*NA/NB
 return dict(beat=i,cut=e[1]*(1-e[7]),lever=lever,rotor=rotor,strikes=travel)
@functools.lru_cache(maxsize=1)
def background():return gradient((18,26,36),(48,64,80))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];la=p['lever'];ra=p['rotor'];cut=p['cut']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  hb.block(s,(2.4,.1,1.5),(2.6,.5,.5),hb.sh(hb.DARK,.9),.05)   # handlebar clamp
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'dome' not in hidden:
  P.annulus(s,(D[0],0,D[1]),RD+.18,RD,-.16,hb.sh(hb.STEEL,1.18),n=56)
  P.annulus(s,(D[0],0,D[1]),RD+.05,RD-.06,-.17,hb.sh(hb.STEEL,.9),n=56)
 if 'gears' not in hidden:
  P.gear(s,(S[0],0,S[1]),RA,NA,la,.24,hb.BRASS,y=-.2,tip=.08,root=.1,hub=.24,holes=4,hole_r=.16,mark=True)
  P.gear(s,(D[0],0,D[1]),RB,NB,ra+math.pi/NB,.24,hb.STEEL,y=-.2,tip=.08,root=.09,hub=.12,holes=0,hole_r=.05,mark=False)
 if 'rotor' not in hidden:
  for k in (0,1):
   a=ra+k*math.pi;x=D[0]+CL*math.cos(a);z=D[1]+CL*math.sin(a)
   hb.bar(s,D,(x,z),.22,.08,-.42,hb.sh(hb.STEEL,1.05))
   P.disc(s,(x,0,z),.26,-.5,hb.WARM,n=22)
   P.disc(s,(x,0,z),.1,-.52,hb.sh(hb.WARM,.7),n=14)
  P.disc(s,(D[0],0,D[1]),.18,-.5,hb.BRASS,n=18)
 if 'lever' not in hidden:
  a=-.35+la;tip=(S[0]+2.3*math.cos(a),S[1]+2.3*math.sin(a))
  hb.bar(s,S,tip,.3,.14,-.6,hb.RED)
  hb.block(s,(tip[0],-.65,tip[1]),(.55,.2,.42),hb.sh(hb.RED,1.15),.06)
  P.tube(s,(S[0],-.55,S[1]),(S[0],-.8,S[1]),.16,hb.STEEL,n=12,chamfer=.03)
  P.spring(s,(S[0]+.9,-.3,S[1]-1.0),(S[0]+1.2*math.cos(a)+.2,-.3,S[1]+1.2*math.sin(a)-.25),6,.13,.03,(196,206,196))
 if beat in (2,5):hb.arrow(s,(S[0]+2.3,-1.1,S[1]-.2),(S[0]+2.3,-1.1,S[1]+1.0),hb.ARROW,.05)
 if beat in (3,6):hb.arrow(s,(S[0]+2.6,-1.1,S[1]+1.0),(S[0]+2.6,-1.1,S[1]-.2),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((0, 0, 3.6), 1.3, -0.45), ((-.3, 0, 3.7), 1.2, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((0, 0, 3.6), 1.3, -0.6), ((0, 0, 3.6), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
