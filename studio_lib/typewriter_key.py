"""Typewriter key and typebar (side view, simplified): pressing the key tips the key lever about its pivot, and a wire
link pulls the typebar so it swings up out of the basket and strikes the ribbon against the paper on the roller,
printing a letter. A spring pulls the key and typebar back. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
KP=(-2.8,2.4);TP=(.9,3.0);ROLL=(.9,4.95)
def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,cut=e[1]*(1-e[7]),key=e[2]-e[5],bar=e[3]-e[5],mark=e[3])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);k=p['key'];b=p['bar'];beat=p['beat']
 frame(s,hidden)
 if 'body' not in hidden:hb.block(s,(0,-.2,1.5),(6.2,.9,.3),(40,44,52),.05)
 ka=.12-.22*k;kend=(KP[0]+3.0*math.cos(ka),KP[1]+3.0*math.sin(ka))
 if 'key' not in hidden:
  hb.bar(s,KP,kend,.14,.1,-.6,hb.sh(hb.STEEL,1.0))
  P.disc(s,(KP[0],0,KP[1]),.12,-.7,hb.BRASS,n=12)
  hb.block(s,(kend[0],-.6,kend[1]+.25),(.55,.4,.25),(236,232,220),.08)
 ta=math.pi-.25-(math.pi/2-.25)*b;tip=(TP[0]+2.0*math.cos(ta),TP[1]+2.0*math.sin(ta))
 if 'link' not in hidden:
  mid=(KP[0]+1.9*math.cos(ka),KP[1]+1.9*math.sin(ka));arm=(TP[0]+.5*math.cos(ta+1.1),TP[1]+.5*math.sin(ta+1.1))
  s.beam((mid[0],-.8,mid[1]),(arm[0],-.8,arm[1]),.03,(200,200,200))
 if 'typebar' not in hidden:
  hb.bar(s,TP,tip,.12,.08,-.7,hb.sh(hb.STEEL,1.25))
  P.disc(s,(TP[0],0,TP[1]),.12,-.8,hb.BRASS,n=12);hb.block(s,(tip[0],-.7,tip[1]),(.2,.2,.2),(60,60,60),.03)
 if 'roller' not in hidden:
  P.disc(s,(ROLL[0],0,ROLL[1]+.8),.62,-.5,(96,98,110),n=30);P.disc(s,(ROLL[0],0,ROLL[1]+.8),.2,-.56,hb.sh(hb.STEEL,1.2),n=16)
  hb.block(s,(ROLL[0]-.7,-.55,ROLL[1]+1.3),(.06,.3,1.3),(240,240,232),.01)
  if p['mark']>.5:hb.block(s,(ROLL[0],-.85,ROLL[1]+.16),(.16,.04,.06),(20,20,20),.005)
 if beat==2:hb.arrow(s,(.3,-1.2,4.0),(.3,-1.2,3.0),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(.3,-1.2,3.0),(.3,-1.2,4.0),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
