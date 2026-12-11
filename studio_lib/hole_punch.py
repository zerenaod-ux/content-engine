"""Paper hole punch (side view, simplified): pressing the long handle turns it about its hinge, and the handle pushes the
round punch pin straight down through the guide. The pin shears a paper circle against the die hole, and the circle
drops into the tray. A spring lifts the handle and the pin when the hand lets go. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
HV=(-2.6,4.1);PX=.4;PAPER=(236,236,228)
def state(t,tl):
 i,e=beats(t,tl)
 press=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),press=press,pin=press,chad=e[3])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);pr=p['press'];ch=p['chad'];beat=p['beat']
 frame(s,hidden)
 ang=.16-.2*pr;tip=(HV[0]+5.4*math.cos(ang),HV[1]+5.4*math.sin(ang))
 if 'base' not in hidden:
  hb.block(s,(-.2,-.2,1.6),(6.0,.9,.5),(60,66,78),.06)
  hb.block(s,(-.2,-.2,2.35),(6.0,.9,.4),(84,92,108),.06)
  hb.block(s,(HV[0],-.2,3.2),(.5,.9,1.8),(84,92,108),.06)
  hb.block(s,(PX,-.2,3.25),(.9,.9,.9),hb.sh(hb.STEEL,.95),.05)
 if 'paper' not in hidden:hb.block(s,(-.6,-.75,2.6),(4.4,.5,.05),PAPER,.01)
 if 'handle' not in hidden:
  hb.bar(s,HV,tip,.3,.14,-.75,(200,60,52))
  P.disc(s,(HV[0],0,HV[1]),.16,-.86,hb.BRASS,n=14)
 if 'pin' not in hidden:
  zt=HV[1]+(PX-HV[0])*math.tan(ang)
  s.beam((PX,-.75,zt-.1),(PX,-.75,zt-1.55),.16,hb.sh(hb.STEEL,1.25))
  P.spring(s,(PX,-.75,3.75),(PX,-.75,zt-.15),4,.24,.03,hb.sh(hb.STEEL,1.1))
 if 'chad' not in hidden:
  hb.block(s,(PX,-.75,2.6-1.0*ch),(.32,.32,.05),PAPER,.01)
 if beat==2:hb.arrow(s,(2.4,-1.2,5.4),(2.4,-1.2,4.4),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(2.4,-1.2,4.4),(2.4,-1.2,5.4),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
