"""Belt conveyor (side view, simplified): a motor gear turns the drive drum, which pulls the rubber belt round the two
drums. A box dropped on the top run is carried along by friction and tips off the far end into a bin. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
L=(-2.0,3.6);R=(2.0,3.6);DR=.45;BELT=(52,52,60);BOX=(196,150,96)
def state(t,tl):
 i,e=beats(t,tl)
 run=e[3]+e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),load=e[2],drum=run*2.5,belt=run,box=run)
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];a=-p['drum']*2*math.pi;off=(p['belt']*4.0)%.6
 frame(s,hidden)
 if 'stand' not in hidden:
  for x in (L[0],R[0]):hb.block(s,(x,-.2,2.3),(.24,.8,2.2),(70,96,84),.04)
  hb.block(s,(2.6,-.2,1.5),(.9,.9,.6),(150,150,160),.04)
 if 'drums' not in hidden:
  for C in (L,R):hb.wheel_spokes(s,C,DR,.1,-.45,a,4,hb.sh(hb.STEEL,1.15),thick=.24,spoke_w=.08)
  P.gear(s,(L[0],-.85,L[1]),.36,10,a,.14,hb.BRASS,y=0,holes=0)
  P.gear(s,(L[0]-.66,-.85,L[1]-.36),.3,8,-a*1.2+.3,.14,hb.sh(hb.STEEL,.9),y=0,holes=0)
  hb.block(s,(L[0]-.66,-.4,L[1]-.36),(.7,.6,.6),(60,80,140),.05)
 if 'belt' not in hidden:
  for z in (L[1]+DR+.04,L[1]-DR-.04):hb.block(s,(0,-.45,z),(4.0,.34,.08),BELT,.02)
  for k in range(7):
   x=L[0]+off+k*.6
   if x<R[0]:hb.block(s,(x,-.65,L[1]+DR+.1),(.06,.06,.05),(90,90,100),.01)
 if 'box' not in hidden:
  u=p['box'];lz=L[1]+DR+.4
  if u<.85:x=-1.4+3.4*u/.85;z=lz+1.2*(1-p['load']);tilt=0
  else:f=min(1.,(u-.85)/.15);x=2.0+.6*f;z=lz-1.8*f*f;tilt=f
  hb.block(s,(x,-.6,z),(.7,.5,.62),BOX,.06)
 if beat==3:hb.arrow(s,(-1.4,-1.2,5.4),(1.4,-1.2,5.4),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
