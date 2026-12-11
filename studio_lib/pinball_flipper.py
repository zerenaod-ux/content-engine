"""Pinball flipper (top view, simplified): pressing the button closes the switch, so the coil becomes a magnet and pulls
its plunger in. The plunger pulls a short crank link, which swings the flipper up to hit the ball. Releasing the button
switches the coil off and a spring pulls the flipper back down. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
PV=(-1.4,2.6);COIL=(1.2,2.2);PLAY=(30,60,110)
def state(t,tl):
 i,e=beats(t,tl)
 on=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),button=on,plunger=on,flip=e[3]-e[5],ball=e[3])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat']
 frame(s,hidden)
 if 'table' not in hidden:hb.block(s,(0,-.1,3.8),(6.6,.3,5.6),PLAY,.04)
 fa=-.45+.85*p['flip'];tip=(PV[0]+2.2*math.cos(fa),PV[1]+2.2*math.sin(fa))
 if 'flipper' not in hidden:
  hb.bar(s,PV,tip,.34,.16,-.5,(236,232,220));P.disc(s,(PV[0],0,PV[1]),.18,-.62,(200,60,52),n=14)
 cr=(PV[0]+.55*math.cos(fa-1.9),PV[1]+.55*math.sin(fa-1.9))
 px=COIL[0]-.9-.5*p['plunger']
 if 'link' not in hidden:
  hb.bar(s,PV,cr,.1,.08,-.68,hb.sh(hb.STEEL,1.1));hb.bar(s,cr,(px,COIL[1]),.08,.06,-.72,hb.sh(hb.STEEL,.95))
 if 'coil' not in hidden:
  hb.block(s,(COIL[0],-.5,COIL[1]),(1.2,.5,.7),(196,120,60),.08)
  for k in range(6):hb.block(s,(COIL[0]-.45+.18*k,-.78,COIL[1]),(.06,.06,.74),(150,80,40),.01)
  s.beam((px,-.65,COIL[1]),(px+1.0,-.65,COIL[1]),.12,hb.sh(hb.STEEL,1.2))
  P.spring(s,(PV[0]-.2,-.6,PV[1]-.9),(cr[0],-.6,cr[1]),4,.12,.03,hb.sh(hb.STEEL,1.1))
 if 'button' not in hidden:
  hb.block(s,(3.1-.12*p['button'],-.6,2.2),(.3,.4,.4),(200,60,52),.06)
  s.beam((2.95,-.62,2.2),(COIL[0]+.6,-.62,COIL[1]),.03,(220,200,80))
 if 'ball' not in hidden:
  b=p['ball'];bx=-.2-1.4*b;bz=3.0+2.6*b
  P.disc(s,(bx,0,bz),.26,-.8,hb.sh(hb.STEEL,1.35),n=20)
 if beat==2:hb.arrow(s,(3.3,-1.2,3.2),(3.3,-1.2,2.5),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
