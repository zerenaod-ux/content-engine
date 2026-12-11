"""Coin sorter (front view, simplified): coins roll down a sloped rail past a row of holes that get bigger along the rail.
Each coin rolls over the holes that are too small for it and drops through the first hole wide enough, into its own
tube, so small, medium and large coins end up apart. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
X0=-2.9;Z0=5.2;SLOPE=.22;HOLES=[(-1.2,.24),(.3,.32),(1.8,.40)];COIN=[(.20,(196,200,210)),(.28,(196,120,70)),(.36,(214,190,110))]
def rail_z(x):return Z0-SLOPE*(x-X0)
def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,cut=e[1]*(1-e[7]),gate=e[2],roll=e[3]+e[5])
def _u(rl,w,k):return (rl-w)*1.25-k*.12
def coin_pos(k,u):
 hx=HOLES[k][0];r=COIN[k][0];path=hx-X0;x=X0+min(u,1.)*path
 if u<=1:return x,rail_z(x)+r+.06
 fall=min(1.,(u-1)*2.2);return hx,rail_z(hx)+r+.06-fall*(rail_z(hx)-1.9)
def draw(s,t,tl,hidden=()):
 p=state(t,tl);rl=p['roll'];beat=p['beat']
 frame(s,hidden)
 if 'rail' not in hidden:
  hb.bar(s,(X0-.2,rail_z(X0-.2)),(2.9,rail_z(2.9)),.12,.3,-.3,hb.sh(hb.STEEL,1.05),eyes=False)
  for hx,hr in HOLES:
   P.disc(s,(hx,0,rail_z(hx)-.0),hr,-.5,(20,22,28),n=20)
 if 'tubes' not in hidden:
  for (hx,hr),(r,col) in zip(HOLES,COIN):
   for x in (hx-r-.1,hx+r+.1):hb.block(s,(x,-.3,(1.5+rail_z(hx)-.4)/2),(.06,.6,rail_z(hx)-1.9),hb.sh(hb.STEEL,.85),.01)
   hb.block(s,(hx,-.3,1.5),(2*r+.4,.6,.12),hb.sh(hb.STEEL,.85),.02)
   k=HOLES.index((hx,hr))
   for j in range(sum(1 for w in (0,1) if _u(rl,w,k)>1.45)):P.disc(s,(hx,0,1.65+.1*j),r,-.55,hb.sh(col,.9),n=20)
 if 'gate' not in hidden:
  ga=-1.2*p['gate'];hb.bar(s,(X0+.4,rail_z(X0+.4)+.1),(X0+.4+.7*math.sin(-ga),rail_z(X0+.4)+.1+.7*math.cos(ga)),.08,.06,-.7,(200,60,52),eyes=False)
 if 'coins' not in hidden:
  for w in (0,1):
   for k,(r,col) in enumerate(COIN):
    u=_u(rl,w,k)
    if u>1.45 or (w==1 and rl<.4):continue
    x,z=(X0-.1-.55*k,rail_z(X0)+r+.06+.55*k*SLOPE) if u<=0 else coin_pos(k,u)
    P.disc(s,(x,0,z),r,-.7-.05*k,col,n=22)
 if beat==3:hb.arrow(s,(-2.0,-1.3,6.0),(1.0,-1.3,5.4),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
