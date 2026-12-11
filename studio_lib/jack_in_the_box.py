"""Jack-in-the-box (side view, simplified): turning the crank turns a shaft with a cam. Near the end of the turn the cam
pushes the latch back off the lid's hook, and the compressed spring pushes the lid open and springs up. Pushing the
spring down and closing the lid re-hooks the latch. Hand-built 2026-12-11. A plain ball stands in for the figure."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
BOX=(214,72,64);HX=(-2.0,3.8)
def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,cut=e[1]*(1-e[7]),crank=e[2]*2.0,cam=e[2]*2.0,latch=e[3]-e[5],pop=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);po=p['pop'];beat=p['beat']
 frame(s,hidden)
 if 'box' not in hidden:
  hb.block(s,(.4,-.2,1.5),(3.4,.9,.2),BOX,.04)
  for x in (-1.25,2.05):hb.block(s,(x,-.2,2.75),(.18,.9,2.5),BOX,.04)
 if 'lid' not in hidden:
  a=1.9*po;hg=(-1.25,4.05);end=(hg[0]+3.3*math.cos(a),hg[1]+3.3*math.sin(a))
  hb.bar(s,hg,end,.16,.14,-.45,hb.sh(BOX,1.15),eyes=False)
  P.disc(s,(hg[0],0,hg[1]),.1,-.6,hb.BRASS,n=10)
 if 'spring' not in hidden:
  top=3.6+2.2*po
  P.spring(s,(.4,-.6,1.65),(.4,-.6,top),8,.45,.05,hb.sh(hb.STEEL,1.15))
  P.disc(s,(.4,0,top+.35),.38,-.7,(250,206,70),n=24)
 if 'crank' not in hidden:
  a=p['crank']*2*math.pi;c=(HX[0]-.6,HX[1]-1.2);h=(c[0]+.5*math.cos(a),c[1]+.5*math.sin(a))
  hb.bar(s,c,h,.1,.08,-.85,hb.STEEL);s.beam((h[0],-.85,h[1]),(h[0],-1.2,h[1]),.06,(120,72,44))
  P.disc(s,(c[0]+1.25,0,c[1]),.28,-.8,hb.BRASS,n=12)
  ca=p['cam']*2*math.pi;P.disc(s,(c[0]+1.25+.22*math.cos(ca),0,c[1]+.22*math.sin(ca)),.16,-.9,(180,180,190),n=10)
 if 'latch' not in hidden:
  hb.block(s,(2.25+.3*p['latch'],-.75,3.95),(.5,.2,.14),hb.sh(hb.STEEL,1.2),.03)
 if beat==2:hb.arrow(s,(-3.0,-1.2,1.6),(-1.8,-1.2,1.6),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(.4,-1.3,6.4),(.4,-1.3,5.2),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
