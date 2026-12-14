"""Tower crane counterweight, told as a problem and its fix (side view, simplified). Hand-built 2026-12-13 for the owner's new
How It Ticks style: moving at frame 1, a problem you can see with the sound off, the fix built in front of the viewer, and an
ending that returns to the opening picture so the Short loops.

Beat 0: the crane starts lifting a heavy box and tips forward. Beat 1: rewind, it stands back up.
Beat 2: concrete blocks drop onto the short back arm. Beat 3: now the box lifts and the crane stays straight.
Beat 4: the trolley rolls the box out along the arm. Beat 5: the box is set down on the roof.
Beat 6: the empty hook rides back and up. Beat 7: the hook goes down to the next box, where the video began."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,elevation,beats
from studio_lib import parts_rich as P,hb
from studio_lib.solid_parts import sphere

PIV=(0.55,1.0)          # front foot: the crane tips over this point
MAST=0.0;JIB=5.3        # mast x and arm height
BACK=-1.6;FRONT=3.0     # ends of the arm
GROUND_Z=1.0
YEL=(240,190,40);CONC=(170,170,166);BOX=(222,120,50);BRICK=(176,84,60)
X0,X1=1.75,2.8           # trolley: over the box on the ground, then over the roof
ROOF=2.7
SHOTS=[((0.9,0,3.4),1.15,0.25),((0.7,0,3.5),1.0,0.25),((-0.3,0,4.4),1.05,0.3),((0.7,0,3.6),1.0,-0.2),
       ((0.7,0,3.8),1.0,0.25),((0.9,0,3.4),1.05,-0.25),((0.6,0,3.8),1.0,0.25),((0.9,0,3.4),1.15,0.25)]

THEME=((104,150,88),(132,186,232))  # grass ground, open sky: a real building site, not a studio box

def shot(i):return SHOTS[min(i,7)]

def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,tip=e[0]-e[1],cw=e[2],lift=e[3],reach=e[4]-e[6],drop=e[5],hook=e[6]-e[7])

def _rot(p,ang):
 def f(x,z):
  dx,dz=x-PIV[0],z-PIV[1];c,s_=math.cos(ang),math.sin(ang)
  return (PIV[0]+dx*c-dz*s_,PIV[1]+dx*s_+dz*c)
 return f

def _block(s,x0,x1,z0,z1,y0,y1,color,bevel=.02):
 if x1-x0<1e-3 or z1-z0<1e-3:return
 hb.block(s,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),color,bevel)

def _crate(s,x,zb,color=BOX):
 _block(s,x-.36,x+.36,zb,zb+.6,-.75,-.25,color,.04)
 for zz in (zb+.12,zb+.46):_block(s,x-.38,x+.38,zz,zz+.05,-.78,-.74,hb.sh(color,.7),.01)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat']
 ang=-.3*p["tip"];R=_rot(p,ang)
 if 'ground' not in hidden:
  _block(s,-3.6,3.6,.7,GROUND_Z,-1.0,.8,(110,170,80),.03)
  for k in range(6):   # building on the right, brick rows in slightly different tones
   _block(s,2.25,3.3,GROUND_Z+k*.28,GROUND_Z+(k+1)*.28,-.3,.6,hb.sh(BRICK,.85+.04*(k%4)),.01)
  for k in range(5):
   _block(s,-3.5+k*.6,-3.0+k*.6,GROUND_Z,GROUND_Z+.12,.2,.6,hb.sh((150,150,150),.8+.05*k),.01)
 # trolley and hook position along the (possibly tipping) arm
 tx=X0+(X1-X0)*max(0.,p['reach']) if beat<6 else X0+(X1-X0)*max(0.,p['reach'])
 box_z=GROUND_Z if beat==0 else GROUND_Z+(4.0-GROUND_Z)*p['lift']
 if beat>=5:box_z=4.0-(4.0-ROOF)*p['drop']
 if beat==0:box_z=GROUND_Z+.5*p['tip']
 hook_low=box_z+.62
 if beat>=6:hook_low=ROOF+.62+(JIB-.6-ROOF-.62)*max(0.,p['hook']) if beat==6 else GROUND_Z+.62+(JIB-.6-GROUND_Z-.62)*max(0.,p['hook'])
 if 'crane' not in hidden:
  for xx in (MAST-.3,MAST+.3):hb.bar(s,R(xx,GROUND_Z+.1),R(xx,JIB),.1,.1,-.4,YEL,eyes=False)
  for k in range(7):   # lattice braces
   z0=GROUND_Z+.1+k*.6;hb.bar(s,R(MAST-.3,z0),R(MAST+.3,z0+.6),.06,.06,-.42,hb.sh(YEL,.9),eyes=False)
  _block(s,*sorted([R(-0.7,GROUND_Z)[0],R(0.7,GROUND_Z)[0]]),GROUND_Z,GROUND_Z+.12,-.6,.2,(90,90,96),.02)
  for z0 in (JIB,JIB+.35):hb.bar(s,R(BACK,z0),R(FRONT,z0),.09,.09,-.4,YEL,eyes=False)
  for k in range(12):
   x0=BACK+k*(FRONT-BACK)/12;hb.bar(s,R(x0,JIB),R(x0+(FRONT-BACK)/12,JIB+.35),.05,.05,-.42,hb.sh(YEL,.9),eyes=False)
  c=R(.55,JIB-.35);hb.block(s,(c[0],-.55,c[1]),(.5,.4,.45),(220,226,232),.05)            # cab
  sphere(s,(c[0]+.05,-.8,c[1]+.02),.12,(240,196,160))                                      # operator
  w=.8+.7*math.sin(t*6) if beat in (3,7) else 1.5
  hb.bar(s,(c[0]+.12,c[1]-.05),(c[0]+.12+.3*math.cos(w),c[1]-.05+.3*math.sin(w)),.06,.05,-.85,(60,90,170),eyes=False)
  tr=R(tx,JIB);hb.block(s,(tr[0],-.6,tr[1]-.08),(.36,.3,.16),(70,70,76),.03)             # trolley
  hk=R(tx,hook_low)
  s.beam((tr[0],-.6,tr[1]-.15),(hk[0],-.6,hk[1]),.025,(50,50,54))                         # cable
  hb.block(s,(hk[0],-.6,hk[1]-.06),(.16,.12,.14),(60,60,66),.02)
 if 'counterweight' not in hidden and beat>=2:
  for k in range(3):
   zb=JIB+.4+k*.38+2.2*(1-p['cw'])*(1+.25*k)
   c=R(-1.15,zb);hb.block(s,(c[0],-.45,c[1]+.18),(.75,.5,.36),hb.sh(CONC,.9+.05*k),.03)
 if 'box' not in hidden:
  if beat==0:bx=R(X0,box_z)[0];_crate(s,bx,R(X0,box_z)[1]-(.0))
  elif beat<5:_crate(s,X0+(X1-X0)*max(0.,p['reach']),box_z)
  else:_crate(s,X1,box_z)
  if beat==7:_crate(s,X0,GROUND_Z,(90,150,210))                                              # the next box
 marks={0:((2.8,-1.2,6.3),(2.0,-1.2,5.3)),2:((-2.8,-1.2,6.6),(-1.4,-1.2,6.0)),3:((3.3,-1.2,2.4),(3.3,-1.2,3.6)),
        4:((1.2,-1.2,6.2),(2.8,-1.2,6.2))}
 if beat in marks:hb.arrow(s,*marks[beat],hb.ARROW,.05)
 return p
