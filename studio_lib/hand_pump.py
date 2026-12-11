"""Lever hand pump (side view, simplified): pushing the handle down lifts the piston in the cylinder through the rod.
The piston's flap valve stays shut on the way up, so it lifts the water above it and out of the spout, while the foot
valve at the bottom opens and new water fills the cylinder below. Lifting the handle lowers the piston; its flap opens
so water passes through it. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
CX=.4;Z0=1.4;Z1=5.0;PV=(-1.6,5.7);WATER=(84,160,220);IRON=(70,96,84)
def state(t,tl):
 i,e=beats(t,tl)
 lift=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),handle=-lift,piston=lift,flow=e[3])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);lf=p['piston'];fl=p['flow'];beat=p['beat']
 frame(s,hidden)
 ang=-.25+.5*lf;nz=PV[1]+(CX-PV[0])*math.tan(ang);pz=nz-3.0
 if 'cylinder' not in hidden:
  for x in (CX-.62,CX+.62):hb.block(s,(x,-.4,(Z0+Z1)/2),(.14,.9,Z1-Z0),IRON,.03)
  hb.block(s,(CX,-.4,Z0-.05),(1.4,.9,.14),IRON,.03)
  hb.block(s,(CX+1.15,-.4,4.55),(1.0,.5,.22),IRON,.04)
 if 'water' not in hidden:
  hb.block(s,(CX,-.25,(Z0+pz)/2),(1.0,.2,pz-Z0),WATER,.02)
  hb.block(s,(CX,-.25,(pz+4.6)/2),(1.0,.2,4.6-pz),hb.sh(WATER,1.15),.02)
  if fl>.02:hb.block(s,(CX+1.6,-.45,4.4-.9*fl),(.18,.3,1.8*fl),WATER,.02)
 if 'piston' not in hidden:
  hb.block(s,(CX,-.6,pz),(1.06,.4,.22),hb.sh(hb.STEEL,1.15),.04)
  hb.block(s,(CX,-.82,pz+.13),(.5,.06,.05),(160,60,52),.01)
  s.beam((CX,-.6,pz),(CX,-.6,nz),.06,hb.STEEL)
 if 'handle' not in hidden:
  far=(PV[0]-1.6*math.cos(ang),PV[1]-1.6*math.sin(ang))
  hb.bar(s,far,(CX,nz),.18,.12,-.7,(110,80,52))
  P.disc(s,(PV[0],0,PV[1]),.13,-.82,hb.BRASS,n=12)
 if beat==2:hb.arrow(s,(-2.9,-1.2,6.0),(-2.9,-1.2,5.0),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(-2.9,-1.2,5.0),(-2.9,-1.2,6.0),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
