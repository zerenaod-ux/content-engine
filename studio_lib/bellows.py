"""Fireplace bellows (side view, simplified): two wooden boards are hinged at the nozzle end with leather sides. Squeezing
the boards together shrinks the space inside and pushes the air out of the nozzle in a strong puff, while the flap on the
bottom board stays shut. Opening the boards lets the flap swing up so fresh air rushes in. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
H=(1.4,3.6);LEN=3.6;WOOD=(150,104,62);LEATHER=(120,72,44);AIR=(200,230,250)
def state(t,tl):
 i,e=beats(t,tl)
 sq=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),squeeze=sq,puff=e[3]*(1-e[5]),flap=e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];op=.42*(1-p['squeeze'])+.05
 top=(H[0]-LEN*math.cos(op),H[1]+LEN*math.sin(op));bot=(H[0]-LEN*math.cos(op),H[1]-LEN*math.sin(op))
 frame(s,hidden)
 if 'boards' not in hidden:
  hb.bar(s,H,top,.2,.3,-.45,WOOD,eyes=False);hb.bar(s,H,bot,.2,.3,-.45,WOOD,eyes=False)
  for B in (top,bot):hb.bar(s,B,(B[0]-.9,B[1]),.16,.2,-.5,hb.sh(WOOD,.85),eyes=False)
 if 'leather' not in hidden:
  for k in range(1,6):
   f=k/6;a=(H[0]+(top[0]-H[0])*f,H[1]+(top[1]-H[1])*f);b=(H[0]+(bot[0]-H[0])*f,H[1]+(bot[1]-H[1])*f)
   s.beam((a[0]-.05*k,-.2,a[1]),(b[0]-.05*k,-.2,b[1]),.05,LEATHER)
 if 'nozzle' not in hidden:hb.bar(s,(H[0]-.2,H[1]),(H[0]+1.4,H[1]),.24,.2,-.45,hb.BRASS,eyes=False)
 if 'flap' not in hidden:
  m=(H[0]+(bot[0]-H[0])*.55,H[1]+(bot[1]-H[1])*.55);fa=-op+1.0*p['flap']*(1-p['squeeze'])
  hb.bar(s,m,(m[0]-.6*math.cos(fa),m[1]-.6*math.sin(fa)),.12,.06,-.75,(200,60,52),eyes=False)
 if 'air' not in hidden and p['puff']>.02:
  for k in range(4):hb.block(s,(H[0]+1.7+.35*k*p['puff'],-.6,H[1]+.12*math.sin(k*2.1)),(.2,.1,.2),AIR,.08)
 if beat==2:hb.arrow(s,(-2.2,-1.2,6.2),(-2.2,-1.2,5.0),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(-2.2,-1.2,5.0),(-2.2,-1.2,6.2),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
