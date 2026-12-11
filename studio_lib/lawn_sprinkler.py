"""Rotating lawn sprinkler (top view, simplified): water flows up the hub into two hollow arms whose bent tips point
sideways. Each jet pushes its arm backward, like a small rocket, so the arms spin and throw water all around. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
C=(0,3.6);ARM=1.9;WATER=(84,160,220);GRASS=(80,150,80)
def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,cut=e[1]*(1-e[7]),water=e[2],spin=e[3]*1.5+e[5]*1.5)
def draw(s,t,tl,hidden=()):
 p=state(t,tl);w=p['water'];a=p['spin']*2*math.pi;beat=p['beat']
 frame(s,hidden)
 if 'lawn' not in hidden:hb.block(s,(0,-.1,3.7),(6.6,.3,5.6),hb.sh(GRASS,.8),.04)
 if 'hose' not in hidden:
  s.beam((-3.2,-.4,1.4),(C[0],-.4,C[1]),.12,(60,140,80))
  P.disc(s,(C[0],0,C[1]),.38,-.6,hb.sh(hb.STEEL,1.0),n=24)
 for sg in (0,math.pi):
  b=a+sg;tip=(C[0]+ARM*math.cos(b),C[1]+ARM*math.sin(b));nz=(tip[0]+.35*math.cos(b+math.pi/2),tip[1]+.35*math.sin(b+math.pi/2))
  if 'arms' not in hidden:
   hb.bar(s,C,tip,.16,.12,-.75,hb.sh(hb.BRASS,1.05),eyes=False);hb.bar(s,tip,nz,.14,.1,-.78,hb.BRASS,eyes=False)
  if 'jets' not in hidden and w>.02:
   d=(math.cos(b+math.pi/2),math.sin(b+math.pi/2))
   for k in range(4):
    q=.3+.32*k*w;hb.block(s,(nz[0]+d[0]*q,-.85,nz[1]+d[1]*q),(.14,.1,.14),WATER,.04)
 if 'hub' not in hidden:P.disc(s,(C[0],0,C[1]),.22,-.9,(200,60,52),n=16)
 if beat in (3,5):hb.arrow(s,(2.6,-1.3,5.6),(1.6,-1.3,6.2),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
