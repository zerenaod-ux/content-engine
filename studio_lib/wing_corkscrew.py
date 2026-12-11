"""Wing corkscrew (front view, simplified): the bell rests on the bottle mouth. Turning the top handle screws the steel worm down into the cork;
the shaft above the worm is a toothed rack, so as it slides down it turns the two toothed wing hubs and the wings rise.
Pushing the wings down turns the hubs back, the rack slides up and pulls the worm and cork up and out. Rack and pinion: pinion radius 0.35,
rack travel 0.9, so each wing turns about 147 degrees. Chain of linked parts: handle -> worm -> rack -> wing gears -> wings; wings -> gears -> rack -> worm -> cork.
Hand-built 2026-12-11. Teaching model; no hands or wine shown."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
X=-.4;NECK=2.4;TRAVEL=.9;RP=.35;NP=10
GLASS=(54,98,84);CORK=(176,132,84)

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 shaft=-TRAVEL*e[2]+TRAVEL*.5*e[3]+TRAVEL*.5*e[5]     # 0 at rest, -0.9 screwed in, back to 0 when the cork is out
 return dict(beat=i,cut=e[1]*(1-e[7]),handle=2*math.pi*2.2*e[2],shaft=shaft,wings=-shaft/RP,cork=TRAVEL*.5*(e[3]+e[5]))
@functools.lru_cache(maxsize=1)
def background():return gradient((26,18,24),(70,52,60))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];sh=p['shaft'];wa=p['wings'];cut=p['cut'];ck=p['cork'];ha=p['handle']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'bottle' not in hidden:
  for dx in (-.55,.55):hb.block(s,(X+dx,.0,1.7),(.16,.5,1.4),GLASS,.04)
  hb.block(s,(X,.1,1.05),(1.6,.4,.2),hb.sh(GLASS,.8),.04)
 if 'cork' not in hidden:
  hb.block(s,(X,-.12,2.05+ck),(.9,.3,.7),CORK,.04)
 if 'bell' not in hidden:
  for dx in (-.6,.6):hb.block(s,(X+dx,-.2,2.95),(.14,.3,1.1),hb.sh(hb.STEEL,.95),.04)
  hb.block(s,(X,-.2,3.55),(1.34,.3,.18),hb.sh(hb.STEEL,1.05),.04)
 if 'worm' not in hidden:
  top=3.45+sh;bot=2.5+sh;n=28;pts=[]
  for k in range(n+1):
   z=top-(top-bot)*k/n;a=ha*0+k*1.7+ha;pts.append((X+.22*math.cos(a),-.35+.1*math.sin(a),z))
  for a,b in zip(pts,pts[1:]):s.beam(a,b,.035,hb.sh(hb.STEEL,1.1))
 if 'rack' not in hidden:
  z0=3.55+sh;z1=5.1+sh
  hb.block(s,(X,-.35,(z0+z1)/2),(.3,.2,z1-z0),hb.sh(hb.STEEL,.85),.03)
  pitch=2*math.pi*RP/NP;k=0
  while 3.7+sh+k*pitch<z1-.1:
   z=3.7+sh+k*pitch
   for dx in (-.19,.19):s.box((X+dx,-.36,z),(.1,.18,pitch*.45),hb.sh(hb.STEEL,1.1))
   k+=1
  hb.bar(s,(X-.8,z1+.15),(X+.8,z1+.15),.24,.14,-.45,hb.RED)             # turning handle
  P.tube(s,(X,-.4,z1),(X,-.6,z1+.15),.12,hb.STEEL,n=10)
 if 'wings' not in hidden:
  for side in (-1,1):
   c=(X+side*(.15+RP+.05),3.95)
   P.gear(s,(c[0],0,c[1]),RP,NP,side*wa,.18,hb.BRASS,y=-.38,tip=.07,root=.08,hub=.1,holes=0,hole_r=.05,mark=False)
   a=math.radians(-62)+wa                                  # right wing: down and out at rest, turns up with its gear
   if side<0:a=math.pi-a                                   # left wing mirrors it
   tip=(c[0]+1.5*math.cos(a),c[1]+1.5*math.sin(a))
   hb.bar(s,c,tip,.26,.12,-.5,hb.sh(hb.STEEL,1.15))
   P.disc(s,(tip[0],0,tip[1]),.16,-.58,hb.RED,n=14)
 if beat==2:hb.arrow(s,(X+1.2,-1.1,5.7),(X-.3,-1.1,5.9),hb.ARROW,.05)
 if beat in (3,5):
  for side in (-1,1):hb.arrow(s,(X+side*2.0,-1.1,4.6),(X+side*2.0,-1.1,3.4),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((-.4, 0, 3.6), 1.3, -0.45), ((-.4, 0, 3.4), 1.2, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((-.4, 0, 3.4), 1.25, -0.6), ((0, 0, 3.6), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
