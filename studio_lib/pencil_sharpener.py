"""Crank pencil sharpener (top view cutaway, simplified): the pencil is held still in the middle. Turning the crank turns
a carrier that carries two spiral cutters round the pencil; a ring gear makes each cutter also spin on its own axis, so
their edges shave the wood into a sharp cone and the shavings fall into the drawer. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
C=(0,3.8);WOOD=(222,184,124);YEL=(238,200,60)
def state(t,tl):
 i,e=beats(t,tl)
 turn=e[2]+e[3]
 return dict(beat=i,cut=e[1]*(1-e[7]),crank=turn*2,carrier=turn*2,cutters=turn*6,sharp=e[3],out=e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];a=p['carrier']*2*math.pi
 frame(s,hidden)
 if 'housing' not in hidden:
  P.annulus(s,(C[0],0,C[1]),2.0,1.75,-.3,hb.sh((120,128,140),1.0),n=40)
  hb.block(s,(0,-.2,1.45),(4.6,.6,.5),(90,96,108),.05)
 if 'pencil' not in hidden:
  px=C[0]+.9*p['out'];tipL=.55+.3*p['sharp']
  hb.block(s,(px+1.1,-.5,C[1]),(2.0,.4,.4),YEL,.06)
  hb.bar(s,(px+.1,C[1]),(px+.1-tipL,C[1]),.4-.25*p['sharp'],.3,-.5,WOOD,eyes=False)
  P.disc(s,(px+.1-tipL,0,C[1]),.06+.04*(1-p['sharp']),-.6,(50,50,50),n=10)
 if 'cutters' not in hidden:
  for sg in (0,math.pi):
   b=a+sg;cc=(C[0]+1.05*math.cos(b),C[1]+1.05*math.sin(b))
   P.gear(s,(cc[0],-.7,cc[1]),.5,14,p['cutters']*2*math.pi,.12,hb.sh(hb.STEEL,1.2),y=0,holes=0)
 if 'crank' not in hidden:
  h=(C[0]+1.3*math.cos(a),C[1]+1.3*math.sin(a))
  hb.bar(s,C,h,.12,.1,-.95,(200,60,52));P.disc(s,(h[0],0,h[1]),.16,-1.05,(120,72,44),n=12)
 if 'shavings' not in hidden and p['sharp']>.05:
  for k in range(int(6*p['sharp'])):hb.block(s,(-1.4+.5*k,-.5,1.75),(.3,.2,.08),WOOD,.03)
 if beat in (2,3):hb.arrow(s,(2.2,-1.3,6.0),(1.0,-1.3,6.4),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
