"""Wind-up toy car (side cutaway, simplified): turning the key winds a coiled spring tight. When released, the spring
unwinds and turns a chain of gears, which turn the back wheels faster than the spring turns, so the car rolls along.
Winding again stores energy in the spring for the next run. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
BODY=(214,72,64)
def state(t,tl):
 i,e=beats(t,tl)
 wind=e[2]-e[3]+e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),key=(e[2]+e[5])*1.5,spring=wind,wheels=e[3]*3.0,car=e[3])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];x0=-1.2+1.8*p['car'];wa=-p['wheels']*2*math.pi
 frame(s,hidden)
 if 'road' not in hidden:hb.block(s,(0,-.2,1.5),(6.4,.9,.16),(90,96,108),.03)
 if 'car' not in hidden:
  hb.block(s,(x0,-.25,3.1),(3.0,.7,1.3),BODY,.18);hb.block(s,(x0-.2,-.25,4.05),(1.6,.7,.7),hb.sh(BODY,1.1),.18)
 if 'wheels' not in hidden:
  for dx in (-1.0,1.0):hb.wheel_spokes(s,(x0+dx,2.05),.5,.12,-.75,wa,5,(40,40,46),thick=.24,spoke_w=.08)
 if 'spring' not in hidden:
  c=(x0-.45,3.2);wd=p['spring']
  pts=[(c[0]+(.08+.012*k*(1.25-.35*wd))*math.cos(k*.45+wd*4),-.75,c[1]+(.08+.012*k*(1.25-.35*wd))*math.sin(k*.45+wd*4)) for k in range(40)]
  P.sweep(s,pts,.025,hb.sh(hb.STEEL,1.3))
 if 'gears' not in hidden:
  P.gear(s,(x0+.45,-1.0,2.75),.55,14,-p['wheels']*2.4,.14,hb.BRASS,y=-1.0,holes=0)
  P.gear(s,(x0+1.0,-1.0,2.05),.3,8,p['wheels']*2*math.pi+.2,.14,hb.sh(hb.STEEL,1.1),y=-1.05,holes=0)
 if 'key' not in hidden:
  a=p['key']*2*math.pi;k0=(x0-1.6,3.4);hb.bar(s,(x0-1.5,3.2),k0,.08,.06,-.6,hb.BRASS,eyes=False)
  hb.bar(s,(k0[0]-.4*math.cos(a)*.6,k0[1]+.4),(k0[0]+.4*math.cos(a)*.6,k0[1]+.4),.3,.06,-.6,hb.BRASS,eyes=False) if abs(math.cos(a))>.05 else None
 if beat==2:hb.arrow(s,(x0-2.2,-1.2,4.8),(x0-1.4,-1.2,4.8),hb.ARROW,.05)
 if beat==3:hb.arrow(s,(-1.0,-1.2,5.6),(1.6,-1.2,5.6),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
