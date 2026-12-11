"""Archimedes screw (side view, simplified): a tilted tube holds a helical blade wound round its shaft. Turning the crank
turns the screw; each turn moves the pockets of water trapped between the blade turns one step up the tube, until they
spill into the upper trough. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
A=(-2.5,1.75);B=(2.1,5.35);W=.42;PITCH=.62;WATER=(84,160,220);WOOD=(150,104,62)
L=math.hypot(B[0]-A[0],B[1]-A[1]);U=((B[0]-A[0])/L,(B[1]-A[1])/L);N=(-U[1],U[0])
def at(d,o):return (A[0]+U[0]*d+N[0]*o,A[1]+U[1]*d+N[1]*o)
def state(t,tl):
 i,e=beats(t,tl)
 turn=e[2]+e[3]+e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),screw=turn*2.0,crank=turn*2.0,pour=e[3])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);ph=(p['screw']*1.0)%1.0;beat=p['beat']
 frame(s,hidden)
 if 'pool' not in hidden:hb.block(s,(-2.2,-.4,1.45),(2.0,.8,.5),WATER,.04)
 if 'trough' not in hidden:
  hb.block(s,(2.55,-.4,5.0),(1.1,.8,.18),WOOD,.04)
  if p['pour']>.02:hb.block(s,(2.55,-.6,5.12+.1*p['pour']),(.9,.3,.06+.2*p['pour']),WATER,.02)
 if 'tube' not in hidden:
  for o in (-W,W):hb.bar(s,at(0,o),at(L,o),.1,.12,-.35,hb.sh(WOOD,1.1),eyes=False)
  hb.bar(s,at(0,0),at(L+.3,0),.12,.12,-.5,hb.sh(hb.STEEL,1.0),eyes=False)
 if 'blade' not in hidden:
  k=0
  while True:
   d=(k+ph)*PITCH
   if d>L-.1:break
   if d>.1:
    hb.bar(s,at(d-.16,-W+.05),at(d+.16,W-.05),.06,.05,-.7,hb.sh(hb.BRASS,1.1),eyes=False)
    if d+PITCH*.5<L:hb.block(s,(at(d+.3,-W*.45)[0],-.62,at(d+.3,-W*.45)[1]),(.26,.2,.2),WATER,.03)
   k+=1
 if 'crank' not in hidden:
  c=at(L+.3,0);a=p['crank']*2*math.pi;h=(c[0]+.45*math.cos(a),c[1]+.45*math.sin(a))
  hb.bar(s,c,h,.1,.08,-.85,hb.STEEL);s.beam((h[0],-.85,h[1]),(h[0],-1.2,h[1]),.06,(160,60,52))
 if beat==2:hb.arrow(s,(-.6,-1.2,4.0),(.6,-1.2,4.95),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
