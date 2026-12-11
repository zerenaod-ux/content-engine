"""Tape measure (side view, simplified): pulling the steel blade out of the round case turns the drum inside and winds its
flat coil spring tighter. The lock button presses a shoe on the blade so it stays out. Releasing the lock lets the
wound spring turn the drum back and pull the blade home. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
C=(-1.3,3.6);R=1.55;YEL=(222,186,52);CASE=(196,58,52)
def state(t,tl):
 i,e=beats(t,tl)
 blade=e[2]-e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),blade=blade,drum=blade,lock=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);bl=p['blade'];lk=p['lock'];beat=p['beat']
 frame(s,hidden)
 if 'case' not in hidden:
  P.annulus(s,(C[0],0,C[1]),R,R-.28,-.3,CASE,n=40)
  hb.block(s,(C[0]+.9,-.3,C[1]-R+.25),(1.2,.5,.5),hb.sh(CASE,.85),.05)
 if 'drum' not in hidden:
  a=-bl*5.5
  hb.wheel_spokes(s,(C[0],C[1]),.7,.18,-.45,a,4,hb.sh(hb.STEEL,1.1))
  pts=[(C[0]+(.75+.08*k/6)*math.cos(a+k*.9),C[1]+(.75+.08*k/6)*math.sin(a+k*.9)) for k in range(0,40)]
  pts=[(C[0]+(.25+.0115*k)*math.cos(a+k*.42),C[1]+(.25+.0115*k)*math.sin(a+k*.42)) for k in range(0,52)]
  P.sweep(s,[(x,-.5,z) for x,z in pts],.03,hb.sh(hb.STEEL,1.3))
 if 'blade' not in hidden:
  x0=C[0]+.4;x1=C[0]+1.3+3.2*bl;z=C[1]-R+.12
  hb.block(s,((x0+x1)/2,-.55,z),(x1-x0,.3,.08),YEL,.02)
  for k in range(int((x1-x0)/.3)):s.beam((x0+.15+k*.3,-.71,z),(x0+.15+k*.3,-.71,z+.05),.012,(40,40,40))
  hb.block(s,(x1+.03,-.55,z-.12),(.08,.3,.3),hb.STEEL,.02)
 if 'lock' not in hidden:
  zl=C[1]-R+.55-.25*lk
  hb.block(s,(C[0]+1.05,-.62,zl+.35),(.32,.2,.5),(70,70,78),.05)
  hb.block(s,(C[0]+1.05,-.62,zl),(.18,.12,.3),hb.STEEL,.03)
 if beat==2:hb.arrow(s,(.8,-1.1,1.75),(2.4,-1.1,1.75),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(2.0,-1.1,1.75),(.4,-1.1,1.75),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
