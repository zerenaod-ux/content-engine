"""Kitchen dial scale (side cutaway, simplified): a weight on the pan pushes the plunger down against a spring. A rack on
the plunger turns a small pinion, and the pinion turns the pointer across the dial. A heavier load squeezes the spring
further, so the pointer turns further. Removing the load lets the spring push everything back. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
PX=-1.0;PN=(-.38,3.5);DIAL=(1.7,3.6)
def state(t,tl):
 i,e=beats(t,tl)
 ld=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),load=ld,press=e[3]-e[5],needle=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];d=.7*p['press']
 frame(s,hidden)
 if 'body' not in hidden:
  hb.block(s,(0,-.2,1.5),(6.0,.9,.3),(220,224,230),.05)
  for x in (PX-.8,PX+.8):hb.block(s,(x,-.2,3.0),(.14,.9,2.8),(220,224,230),.03)
 if 'spring' not in hidden:P.spring(s,(PX,-.4,1.65),(PX,-.4,2.9-d),6,.42,.05,hb.sh(hb.STEEL,1.15))
 if 'plunger' not in hidden:
  s.beam((PX,-.5,2.9-d),(PX,-.5,5.3-d),.1,hb.sh(hb.STEEL,1.0))
  hb.block(s,(PX,-.4,5.4-d),(2.6,.8,.14),hb.sh(hb.STEEL,1.25),.04)
  hb.rack(s,3.1-d,4.7-d,PX+.14,.2,0,-.6,.12) if False else None
  for k in range(9):hb.block(s,(PX+.2,-.6,3.1-d+.2*k),(.14,.14,.1),hb.BRASS,.01)
 if 'pinion' not in hidden:
  P.gear(s,(PN[0],-.6,PN[1]),.28,8,-d/.28,.14,hb.sh(hb.STEEL,1.1),y=0,holes=0)
  s.beam((PN[0],-.75,PN[1]),(DIAL[0],-.75,DIAL[1]),.03,hb.sh(hb.STEEL,.8))
 if 'dial' not in hidden:
  P.disc(s,(DIAL[0],0,DIAL[1]),1.1,-.6,(244,242,236),n=36)
  for k in range(9):
   a=math.pi*.75-k*math.pi*1.5/8;s.beam((DIAL[0]+.85*math.cos(a),-.66,DIAL[1]+.85*math.sin(a)),(DIAL[0]+1.0*math.cos(a),-.66,DIAL[1]+1.0*math.sin(a)),.025,(40,40,40))
  a=math.pi*.75-p['needle']*math.pi*1.1;s.beam((DIAL[0],-.72,DIAL[1]),(DIAL[0]+.9*math.cos(a),-.72,DIAL[1]+.9*math.sin(a)),.04,(200,60,52))
 if 'weight' not in hidden and p['load']>.01:
  hb.block(s,(PX,-.4,5.85-d+.6*(1-p['load'])),(.8,.6,.7),(70,74,84),.08)
 if beat==2:hb.arrow(s,(PX+1.6,-1.2,6.6),(PX+1.6,-1.2,5.8),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
