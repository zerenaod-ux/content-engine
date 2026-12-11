"""Piano key action (side view, simplified): pressing the front of the key tips it on its balance pivot, so the back end
rises. That lifts the damper off the string and throws the felt hammer up to strike the string, which rings. Releasing
the key lets the hammer fall back and the damper drop onto the string, which stops the sound. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
BAL=(-.4,2.3);HP=(2.3,3.3);SZ=5.3;WOOD=(178,140,96);FELT=(236,226,206)
def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,cut=e[1]*(1-e[7]),key=e[2]-e[5],damper=e[2]-e[5],hammer=e[3]-e[5],ring=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);k=p['key'];beat=p['beat']
 frame(s,hidden)
 ka=.1*k
 front=(BAL[0]-2.6*math.cos(ka),BAL[1]-2.6*math.sin(ka));back=(BAL[0]+2.9*math.cos(ka),BAL[1]+2.9*math.sin(ka))
 if 'key' not in hidden:
  hb.bar(s,front,back,.3,.2,-.5,WOOD,eyes=False)
  hb.block(s,(front[0]+.45,-.5,front[1]+.2),(.9,.4,.12),(244,242,236),.03)
  hb.block(s,(BAL[0],-.5,BAL[1]-.35),(.3,.5,.4),hb.sh(hb.STEEL,.8),.05)
 if 'string' not in hidden:
  amp=.06*p['ring']*math.sin(t*40)
  pts=[(x,-.6,SZ+amp*math.sin((x+3)/6*math.pi)) for x in [-3.2+.4*i for i in range(17)]]
  P.sweep(s,pts,.03,hb.sh(hb.STEEL,1.3))
 if 'hammer' not in hidden:
  ha=math.pi-.05-.78*p['hammer'];head=(HP[0]+2.1*math.cos(ha),HP[1]+2.1*math.sin(ha))
  hb.bar(s,HP,head,.08,.07,-.7,WOOD,eyes=False);P.disc(s,(HP[0],0,HP[1]),.1,-.8,hb.BRASS,n=10)
  hb.block(s,(head[0],-.7,head[1]+.15),(.34,.3,.5),FELT,.1)
  s.beam((back[0]-.4,-.62,back[1]+.1),(back[0]-.4,-.62,HP[1]+(back[0]-.4-HP[0])*math.tan(ha)-.05),.05,hb.sh(WOOD,.8))
 if 'damper' not in hidden:
  dz=SZ+.25+.4*p['damper']
  hb.block(s,(-1.9,-.62,dz),(.5,.3,.3),(70,70,80),.05);hb.block(s,(-1.9,-.62,dz-.12),(.46,.28,.08),FELT,.02)
 if beat==2:hb.arrow(s,(-3.0,-1.2,3.6),(-3.0,-1.2,2.6),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(-3.0,-1.2,2.6),(-3.0,-1.2,3.6),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
