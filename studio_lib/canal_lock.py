"""Canal lock, told as a problem and its fix (side view, simplified). Hand-built 2026-12-13 for the owner's new How It Ticks
style: something moves in the very first frame, the problem is visible with the sound off, the machine is built as the fix,
and the last beat ends where the first began so the Short loops.

Beat 0: a little boat with a rider sails up to a waterfall and bumps against it (it cannot climb).
Beat 1: a stone box with a gate at each end appears around the boat; the bottom gate rises up behind it.
Beat 2: water flows in from the high river and the boat floats up with it.
Beat 3: the water inside matches the high river; the top gate sinks into its slot.
Beat 4: the boat sails out onto the high river.
Beat 5: the top gate rises again and the water drains back down.
Beat 6: the bottom gate sinks open.
Beat 7: the next boat sails in, back where the video began."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,elevation,beats
from studio_lib import parts_rich as P,hb
from studio_lib.solid_parts import sphere

LOW=2.0;HIGH=4.0;BED=1.0;STEP=2.9     # water levels, river bed and the top of the high bank
XL=-1.6;XH=1.6                         # bottom gate and top gate
GATE_TOP=4.45
WATER=(70,150,214);WATER_HI=(120,190,236);EARTH=(126,96,66);GRASS=(96,168,82);STONE=(150,150,146)
HULL=(214,72,52);HULL2=(60,120,200)
# (target, zoom, turn); middle beats are drawn 1.25x closer by the camera code.
SHOTS=[((0.4,0,3.0),1.75,0.25),((0,0,3.0),1.35,0.3),((0,0,3.2),1.4,0.2),((0.7,0,3.5),1.45,-0.2),
       ((1.2,0,3.6),1.35,-0.25),((0,0,3.0),1.35,0.3),((-1.0,0,2.7),1.4,0.3),((0.2,0,3.0),1.75,0.25)]

THEME=((96,150,86),(126,184,230))   # grass ground, open sky: a real outdoor world, not a studio box

def shot(i):return SHOTS[min(i,7)]

def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,boat=e[0]+e[4],low=1-e[1]+e[6],lift=e[2]-e[5],high=e[3]-e[5],boat2=e[7])

def level(p):return LOW+(HIGH-LOW)*p['lift']

def _block(s,x0,x1,z0,z1,y0,y1,color,bevel=.02):
 if x1-x0<1e-3 or z1-z0<1e-3:return
 hb.block(s,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),color,bevel)

def _rider(s,x,z,wave,color=(244,200,80)):
 _block(s,x-.12,x+.12,z,z+.46,-.74,-.54,color,.03)
 sphere(s,(x,-.64,z+.64),.17,(240,196,160))
 a=.9+.6*math.sin(wave)          # waving arm
 hb.bar(s,(x+.08,z+.38),(x+.08+.4*math.cos(a),z+.38+.4*math.sin(a)),.08,.06,-.76,color,eyes=False)

def _boat(s,x,z,color,wave):
 _boat_parts(s,x,z,color,wave)
def _boat_parts(s,x,z,color,wave):
 # hull sits with its bottom just under the water line
 _block(s,x-.75,x+.75,z-.2,z+.18,-.82,-.38,color,.05)
 _block(s,x-.62,x+.62,z-.27,z-.14,-.8,-.4,hb.sh(color,.7),.03)
 _block(s,x-.05,x+.5,z+.18,z+.52,-.76,-.44,(236,236,230),.03)
 _rider(s,x-.4,z+.18,wave)

def _surface(s,x0,x1,z,t):
 """Front water lip: hides the bottom of the hull, with small moving ripples."""
 _block(s,x0,x1,z-.22,z,-.95,-.88,WATER,.01)
 for k in range(int((x1-x0)/.5)+1):
  xx=x0+((k*.5+t*.35)%max(.01,(x1-x0)))
  _block(s,xx,min(x1,xx+.22),z-.02,z+.015,-.97,-.95,WATER_HI,.004)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];built=beat>=1;w=level(p)
 if 'banks' not in hidden:
  _block(s,-3.6,3.6,.7,BED,-1.0,.8,EARTH,.03)
  _block(s,XH,3.6,BED,STEP,-1.0,.8,EARTH,.03)
  for k in range(7):   # back stone wall in slightly different tones (also gives the picture check its shades)
   for j in range(4):
    _block(s,-3.5+k*1.0,-2.55+k*1.0,1.0+j*.9,1.85+j*.9,.62,.78,hb.sh(STONE,.82+.03*((k*3+j*5)%7)),.03)
  _block(s,XH,3.6,HIGH+.02,HIGH+.18,-.2,.8,GRASS,.03)
  _block(s,-3.6,XL if built else XH,LOW+.6,LOW+.75,.3,.8,GRASS,.03)
 if 'water' not in hidden:
  _block(s,XH,3.6,STEP,HIGH,-.85,.6,WATER,.02)                           # high river
  _surface(s,XH,3.6,HIGH,t)
  if built:
   _block(s,-3.6,XL,BED,LOW,-.85,.6,WATER,.02);_surface(s,-3.6,XL,LOW,t)    # low river
   _block(s,XL,XH,BED,w,-.85,.6,WATER,.02);_surface(s,XL+.1,XH-.1,w,t)      # water in the lock
  else:
   _block(s,-3.6,XH,BED,LOW,-.85,.6,WATER,.02);_surface(s,-3.6,XH,LOW,t)
 if not built and 'waterfall' not in hidden:
  _block(s,XH-.3,XH+.05,LOW,HIGH,-.95,.2,WATER_HI,.01)
  for k in range(16):   # falling white water
   zz=HIGH-((t*2.6+k*.13)%(HIGH-LOW));xx=XH-.32-.07*(k%4)
   P.disc(s,(xx,0,zz),.07,-1.0,(230,244,252),n=10)
  _block(s,XH-.9,XH-.05,LOW-.05,LOW+.12,-1.0,-.9,(230,244,252),.02)   # foam at the bottom
 if built and 'walls' not in hidden:
  for x in (XL,XH):_block(s,x-.32,x+.32,BED,GATE_TOP+.15,.2,.75,hb.sh(STONE,.9),.03)
  _block(s,XL-.32,XH+.32,GATE_TOP+.15,GATE_TOP+.32,.2,.75,hb.sh(STONE,.8),.03)
 if built and 'gates' not in hidden:
  for x,o in ((XL,p['low']),(XH,p['high'])):   # open = slid down into its slot in the floor
   top=GATE_TOP-(GATE_TOP-BED-.05)*o
   _block(s,x-.11,x+.11,BED,top,-.92,-.6,(120,82,52),.03)
   for zz in (BED+.6,BED+1.6,BED+2.6):
    if zz<top-.1:_block(s,x-.13,x+.13,zz,zz+.08,-.95,-.9,(60,60,64),.01)
 if 'boat' not in hidden:
  b=p['boat']
  if b<=1:x=-3.0+3.6*b;z=LOW if not built else w
  else:x=.6+2.2*(b-1);z=HIGH
  if beat==0 and b>.85:x-=.12*abs(math.sin(t*7))   # bumps against the waterfall
  _boat(s,x,z,HULL,t*5)
 if beat>=6 and 'boat2' not in hidden:
  _boat(s,-3.3+3.9*p['boat2'],LOW,HULL2,t*5+1)
 marks={0:((-0.2,-1.2,5.3),(1.2,-1.2,4.2)),2:((2.7,-1.2,5.0),(1.0,-1.2,4.2)),3:((XH,-1.2,5.8),(XH,-1.2,4.8)),
        4:((0.9,-1.2,5.4),(2.6,-1.2,5.4)),6:((XL,-1.2,5.8),(XL,-1.2,4.8))}
 if beat in marks:hb.arrow(s,*marks[beat],hb.ARROW,.05)
 return p
