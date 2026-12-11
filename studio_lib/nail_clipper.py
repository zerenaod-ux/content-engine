"""Nail clipper (side view, simplified): pressing the top lever pushes down on a pin through the upper jaw. The lever is
a second lever on top of the springy jaws, so a light press closes the sharp jaw edges with a strong squeeze. Letting go,
the springy jaws open again. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
HEEL=(-2.7,3.2);PIN=(1.4,3.6);STEEL=(196,204,214)
def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,cut=e[1]*(1-e[7]),lever=e[2]-e[5],jaw=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];j=p['jaw'];lv=p['lever']
 frame(s,hidden)
 ua=.12-.1*j;up=(HEEL[0]+4.6*math.cos(ua),HEEL[1]+.25+4.6*math.sin(ua))
 if 'jaws' not in hidden:
  hb.bar(s,HEEL,(HEEL[0]+4.6,HEEL[1]-.25),.22,.16,-.4,STEEL,eyes=False)
  hb.bar(s,(HEEL[0],HEEL[1]+.25),up,.22,.16,-.5,hb.sh(STEEL,1.1),eyes=False)
  hb.block(s,(HEEL[0]-.1,-.45,HEEL[1]),(.3,.4,.7),hb.sh(STEEL,.8),.05)
 pz=HEEL[1]+.25+(PIN[0]-HEEL[0])*math.tan(ua)
 if 'pin' not in hidden:s.beam((PIN[0],-.65,pz),(PIN[0],-.65,pz+.6),.08,hb.BRASS)
 if 'lever' not in hidden:
  la=.32-.3*lv;tip=(PIN[0]-3.8*math.cos(la),pz+.6+3.8*math.sin(la))
  hb.bar(s,(PIN[0]+.2,pz+.6),tip,.3,.1,-.7,hb.sh(STEEL,1.2))
  P.disc(s,(PIN[0],0,pz+.6),.14,-.8,hb.BRASS,n=12)
 if beat==2:hb.arrow(s,(-1.6,-1.2,6.0),(-1.6,-1.2,5.0),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(-1.6,-1.2,5.0),(-1.6,-1.2,6.0),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
