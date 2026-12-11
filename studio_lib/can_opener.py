"""Hand can opener (seen from above, on a can): squeezing the handles presses a sharp cutting wheel down through the lid just inside the rim.
Turning the key spins a toothed feed wheel on the outside of the rim; its teeth grip the rim and walk the whole can round, so the fixed
cutting wheel slices a groove all the way around the lid until the lid comes free. Chain of linked parts: handles -> cutting wheel -> lid;
key -> feed wheel -> rim -> can -> groove. Hand-built 2026-12-11. Teaching model, no hands or food shown."""
import functools,math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
C=(-1.0,3.8);RL=1.85;RF=.32;NF=12
CUT=(C[0]+RL-.15,C[1]);FEED=(C[0]+RL+RF+.06,C[1]+.0)
def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 can=math.pi*(e[3]+e[5])                 # half a turn of the can per beat: a full circle in two beats
 key=can*(RL+.06)/RF                     # feed wheel rolling on the rim
 return dict(beat=i,cut=e[1]*(1-e[7]),squeeze=e[2],key=key,can=can,groove=can,lid=e[6])
@functools.lru_cache(maxsize=1)
def background():return gradient((20,26,34),(56,66,80))

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];ca=p['can'];ka=p['key'];sq=p['squeeze'];lid=p['lid'];cut=p['cut']
 if 'frame' not in hidden:
  hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
  P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
  for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
  hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
  P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)
 if 'can' not in hidden:
  P.annulus(s,(C[0],0,C[1]),RL+.16,RL-.02,-.05,hb.sh(hb.STEEL,1.15),n=64,angle=ca)
  for k in range(16):
   a=ca+k*2*math.pi/16;x=C[0]+(RL+.08)*math.cos(a);z=C[1]+(RL+.08)*math.sin(a)
   P.disc(s,(x,0,z),.035,-.08,hb.sh(hb.STEEL,.7),n=6)      # rim marks show the can turning
 if 'lid' not in hidden:
  dz=.35*lid
  P.disc(s,(C[0],0,C[1]+dz),RL-.05,-.1-.4*lid,hb.sh(hb.STEEL,.92+.1*lid),n=56,angle=ca)
  for r in (.55,1.05,1.45):P.annulus(s,(C[0],0,C[1]+dz),r+.04,r,-.12-.4*lid,hb.sh(hb.STEEL,.78),n=48,angle=ca)
  a0=ca;P.disc(s,(C[0]+.9*math.cos(a0+2.2),0,C[1]+dz+.9*math.sin(a0+2.2)),.16,-.14-.4*lid,hb.RED,n=14)
 if 'groove' not in hidden and p['groove']>0:
  n=max(2,int(40*p['groove']/math.pi))
  pts=[(C[0]+(RL-.15)*math.cos(p['groove']*k/n),C[1]+(RL-.15)*math.sin(p['groove']*k/n)) for k in range(n+1)]
  for a,b in zip(pts,pts[1:]):s.beam((a[0],-.16,a[1]),(b[0],-.16,b[1]),.05,(30,34,40))
 if 'wheels' not in hidden:
  yc=-.2-.15*(1-sq)
  P.disc(s,(CUT[0],0,CUT[1]),.34,yc-.12,hb.sh(hb.STEEL,1.25),n=28)
  P.disc(s,(CUT[0],0,CUT[1]),.1,yc-.15,hb.BRASS,n=12)
  P.gear(s,(FEED[0],0,FEED[1]),RF,NF,-ka,.2,hb.BRASS,y=-.3,tip=.07,root=.08,hub=.1,holes=0,hole_r=.05,mark=True)
 if 'handles' not in hidden:
  gap=.55*(1-sq)
  for side in (-1,1):
   hb.bar(s,(FEED[0]+.2,FEED[1]+side*(.25+gap*.3)),(FEED[0]+1.9,FEED[1]-1.6+side*(.15+gap)),.28,.14,-.5,hb.sh(hb.RED,1.0 if side>0 else .85))
  hb.block(s,(FEED[0]+.45,-.45,FEED[1]-.45),(.5,.2,.5),hb.sh(hb.STEEL,.9),.05)
 if 'key' not in hidden:
  a=-ka;tip=(FEED[0]+.75*math.cos(a),FEED[1]+.75*math.sin(a));tail=(FEED[0]-.25*math.cos(a),FEED[1]-.25*math.sin(a))
  hb.bar(s,tail,tip,.16,.1,-.7,hb.sh(hb.BRASS,1.1))
  P.disc(s,(tip[0],0,tip[1]),.17,-.76,hb.sh(hb.BRASS,1.2),n=16)
  P.disc(s,(FEED[0],0,FEED[1]),.14,-.8,hb.STEEL,n=14)
 if beat==2:hb.arrow(s,(FEED[0]+2.4,-1.1,FEED[1]-.4),(FEED[0]+2.4,-1.1,FEED[1]-1.4),hb.ARROW,.05)
 if beat in (3,5):hb.arrow(s,(C[0]-.6,-1.1,C[1]-RL-.35),(C[0]+.9,-1.1,C[1]-RL-.2),hb.ARROW,.05)
 if 'cover' not in hidden and cut<.99:
  zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
  P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)
 return p
SHOTS=[((0, 0, 3.6), 1.55, 0.3), ((0, 0, 4.0), 1.5, 0.3), ((.4, 0, 3.6), 1.25, -0.45), ((-.4, 0, 3.7), 1.25, 0.6), ((0, 0, 3.6), 1.4, 0.2), ((-.4, 0, 3.7), 1.3, -0.6), ((-.6, 0, 3.8), 1.3, 0.4), ((0, 0, 3.6), 1.55, 0.3)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
