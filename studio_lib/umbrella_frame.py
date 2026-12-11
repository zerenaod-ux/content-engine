"""Umbrella frame (side view, simplified): ribs hang from the top notch, and short stretchers join each rib to the
runner that slides on the shaft. Pushing the runner up makes the stretchers push the ribs out, so the canopy spreads.
A spring catch pops out under the runner and holds it. Pressing the catch lets the runner slide down and the ribs fold.
Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
TOP=6.0;D=1.3;S=1.5;L=2.9;CAN=(58,96,170)
def runner_z(th):return TOP-D*math.cos(th)-math.sqrt(max(S*S-(D*math.sin(th))**2,1e-6))
def state(t,tl):
 i,e=beats(t,tl)
 o=e[2]-e[5]
 th=math.radians(14+80*o)
 return dict(beat=i,cut=e[1]*(1-e[7]),runner=runner_z(th),ribs=th,catch=e[3]-e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);th=p['ribs'];rz=p['runner'];beat=p['beat']
 frame(s,hidden)
 if 'shaft' not in hidden:
  s.beam((0,-.6,1.3),(0,-.6,TOP+.15),.07,hb.sh(hb.STEEL,1.1))
  P.sweep(s,[(0,-.6,1.35),(.05,-.6,1.05),(.35,-.6,.95),(.55,-.6,1.15)],.09,(120,72,44))
  P.disc(s,(0,0,TOP),.14,-.72,hb.BRASS,n=14)
 if 'runner' not in hidden:hb.block(s,(0,-.6,rz),(.34,.3,.3),hb.BRASS,.05)
 if 'catch' not in hidden:
  cz=runner_z(math.radians(94))-.22;out=.12*p['catch']
  hb.block(s,(.07+out,-.75,cz),(.12,.1,.16),hb.sh(hb.STEEL,1.25),.02)
 for sg in (-1,1):
  tip=(sg*L*math.sin(th),TOP-L*math.cos(th));mid=(sg*D*math.sin(th),TOP-D*math.cos(th))
  if 'ribs' not in hidden:hb.bar(s,(0,TOP),tip,.08,.06,-.7,hb.sh(hb.STEEL,1.2),eyes=False)
  if 'stretchers' not in hidden:hb.bar(s,(0,rz),mid,.06,.05,-.8,hb.sh(hb.STEEL,.95),eyes=False)
  if 'canopy' not in hidden:hb.bar(s,(0,TOP+.08),(tip[0],tip[1]+.08),.24,.06,-.5,CAN,eyes=False)
 if beat==2:hb.arrow(s,(.7,-1.1,2.6),(.7,-1.1,4.2),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(.7,-1.1,4.6),(.7,-1.1,3.0),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
