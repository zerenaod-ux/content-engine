"""Compression water tap (side view cutaway, simplified): turning the handle turns the threaded spindle, which screws
upward and lifts the rubber washer off the valve seat, so water flows from the inlet through the seat and out of the
spout. Turning the handle back screws the washer down onto the seat and the flow stops. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
BODY=(196,200,210);WATER=(84,160,220);SEAT=3.2;SX=-.5
def state(t,tl):
 i,e=beats(t,tl)
 o=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),handle=o*1.5,spindle=o,flow=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);o=p['spindle'];fl=p['flow'];beat=p['beat']
 wz=SEAT+.08+.55*o
 frame(s,hidden)
 if 'body' not in hidden:
  hb.block(s,(-2.0,-.2,2.6),(2.6,.9,.3),BODY,.04)
  hb.block(s,(SX,-.2,SEAT-.1),(1.4,.9,.2),BODY,.03)
  for x in (SX-.85,SX+.85):hb.block(s,(x,-.2,4.2),(.3,.9,2.4),BODY,.04)
  hb.block(s,(1.5,-.2,3.7),(2.6,.9,.3),BODY,.04);hb.block(s,(2.7,-.2,3.2),(.3,.9,1.0),BODY,.04)
  hb.block(s,(SX,-.2,5.5),(2.0,.9,.25),BODY,.04)
 if 'water' not in hidden:
  hb.block(s,(-2.2,-.35,2.95),(2.2,.3,.4),WATER,.02)
  if fl>.02:
   hb.block(s,(SX,-.35,SEAT+.3),(1.2,.3,.45*fl+.05),WATER,.02)
   hb.block(s,(1.3,-.35,3.4),(2.2*fl,.3,.3),WATER,.02)
   hb.block(s,(2.7,-.45,2.6-.6*fl),(.18,.3,1.2*fl),WATER,.02)
 if 'spindle' not in hidden:
  hb.thread(s,wz+.4,6.1,SX,-.55,.16,o*4.0) if False else s.beam((SX,-.55,wz),(SX,-.55,6.2),.14,hb.sh(hb.STEEL,1.15))
  for k in range(8):
   z=4.4+.2*k+.0;s.beam((SX-.16,-.75,z+.06*math.sin(o*12+k)),(SX+.16,-.75,z),.025,hb.sh(hb.STEEL,.8))
  hb.block(s,(SX,-.55,wz-.02),(.7,.3,.14),(30,30,34),.04)
 if 'handle' not in hidden:
  a=p['handle']*2;hb.bar(s,(SX-1.0*math.cos(a),6.35),(SX+1.0*math.cos(a),6.35),.2,.14,-.6,(200,60,52))
  P.disc(s,(SX,0,6.35),.16,-.72,hb.BRASS,n=12)
 if beat==2:hb.arrow(s,(SX-1.4,-1.3,6.6),(SX+1.0,-1.3,6.6),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(SX+1.0,-1.3,6.6),(SX-1.4,-1.3,6.6),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
