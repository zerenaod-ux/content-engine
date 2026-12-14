"""Submarine ballast tanks, told as a problem and its fix (side view, simplified). Hand-built 2026-12-13 for the owner's new
How It Ticks style: moving at frame 1, a problem you can see with the sound off, the fix built in front of the viewer, and an
ending that returns to the opening picture so the Short loops.

Beat 0: a yellow submarine floats on the waves above a treasure chest; it cannot go down.
Beat 1: its two ballast tanks are shown, full of air; the vents on top open.
Beat 2: sea water rushes into the tanks and the submarine sinks.
Beat 3: it glides along the sea floor to the treasure.
Beat 4: air from a strong bottle blows the water back out of the tanks.
Beat 5: lighter again, it floats back up to the top.
Beat 6: the hatch opens and the captain waves.
Beat 7: it sails back to where the video began."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,elevation,beats
from studio_lib import parts_rich as P,hb
from studio_lib.solid_parts import sphere

SURF=5.0;SEA=1.3                      # sea surface and sea floor
TOP=SURF-.2;DEEP=2.15                  # hull centre when floating and when down on the bottom
R=.62;L=1.55                           # hull radius and half length
YEL=(240,196,52);SEA_C=(44,118,176);SAND=(222,196,140);WATER_IN=(60,140,210);AIR=(220,236,246)
SHOTS=[((0,0,3.6),1.7,0.25),((0,0,4.2),1.45,0.3),((0,0,3.4),1.35,0.25),((0.6,0,2.6),1.4,-0.2),
       ((0.6,0,2.7),1.45,0.25),((0.2,0,3.6),1.35,0.3),((0,0,4.4),1.45,-0.2),((0,0,3.6),1.7,0.25)]

THEME=((176,156,112),(30,92,150))    # sand floor, deep sea all around: a real underwater world, not a studio box

def shot(i):return SHOTS[min(i,7)]

def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,drift=e[0],vents=e[1],fill=e[2]-e[4],sink=e[2]-e[5],glide=e[3]-e[7],hatch=e[6])

def _block(s,x0,x1,z0,z1,y0,y1,color,bevel=.02):
 if x1-x0<1e-3 or z1-z0<1e-3:return
 hb.block(s,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),color,bevel)

def where(p):
 x=-1.3+.25*p['drift']+1.8*p['glide']
 z=TOP-(TOP-DEEP)*p['sink']
 return x,z

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];x,z=where(p)
 if beat==0 or beat==7:z+=.06*math.sin(t*3.2)          # bobbing on the waves
 if 'sea' not in hidden:
  for k in range(8):   # sea in bands, darker with depth (also gives the picture its shades)
   z0=SEA+k*(SURF-SEA)/8;z1=z0+(SURF-SEA)/8
   _block(s,-3.1,3.1,z0,z1,.25,.8,hb.sh(SEA_C,.72+.05*k),.01)
  _block(s,-3.1,3.1,.7,SEA,-1.0,.8,SAND,.03)
  for k in range(9):   # waves on top
   xx=-3.0+((k*.8+t*.5)%5.5)
   _block(s,xx,xx+.5,SURF-.04,SURF+.06,-1.0,-.9,(170,214,240),.02)
  for k,(fx,fz) in enumerate(((-2.6,2.2),(2.4,3.4),(-0.4,1.7))):   # three small fish swimming
   xx=-2.7+((fx+2.7+t*.4*(1+k*.3))%5.2)
   P.disc(s,(xx,0,fz),.13,-.2,(250,140,60) if k%2 else (120,220,160),n=16)
   _block(s,xx-.24,xx-.12,fz-.08,fz+.08,-.24,-.16,(250,140,60) if k%2 else (120,220,160),.02)
 if 'treasure' not in hidden:
  _block(s,1.45,2.25,SEA,SEA+.45,-.8,-.3,(120,74,40),.04)
  _block(s,1.45,2.25,SEA+.45,SEA+.62,-.82,-.28,(150,94,50),.05)
  _block(s,1.75,1.95,SEA+.3,SEA+.52,-.85,-.8,(244,204,60),.02)
  for k in range(3):sphere(s,(1.6+.25*k,-.5,SEA+.68),.09,(250,214,70))
 if 'hull' not in hidden:
  P.tube(s,(x-L,0,z),(x+L,0,z),R,YEL,n=28,chamfer=.35)
  _block(s,x-.45,x+.35,z+R-.1,z+R+.55,-.32,.32,hb.sh(YEL,.95),.06)                    # tower
  P.tube(s,(x+.1,0,z+R+.55),(x+.1,0,z+R+1.0),.05,(90,90,96),n=10)                     # periscope
  hb.block(s,(x+.2,0,z+R+1.0),(.22,.1,.1),(90,90,96),.02)
  for k in range(3):P.disc(s,(x-.9+k*.6,0,z+.05),.13,-R-.02,(160,210,240),n=18)       # windows
  a=t*9   # propeller
  for k in range(3):
   q=a+k*2*math.pi/3;hb.bar(s,(x-L-.15,z),(x-L-.15,z+.38*math.cos(q)),.12,.05,-.05+.2*math.sin(q),(150,150,156),eyes=False)
 if beat>=1 and 'tanks' not in hidden:
  for cx in (x-.95,x+.95):   # ballast tank cut open: water fills from the bottom, air above
   x0,x1=cx-.42,cx+.42;z0,z1=z-.45,z+.4
   _block(s,x0,x1,z0,z1,-.86,-.66,AIR,.04)
   _block(s,x0+.04,x1-.04,z0+.04,z0+.04+(z1-z0-.08)*p['fill'],-.92,-.88,WATER_IN,.02)
   _block(s,cx-.08,cx+.08,z1,z1+.1+.12*p['vents'],-.9,-.7,(200,60,50),.02)         # vent on top
  if beat in (2,):
   for k in range(6):   # water rushing in
    zz=z-.6+((t*2+k*.2)%.5);P.disc(s,(x-.95+.38*(k%2)*(1 if k<3 else -1)*2,0,zz),.05,-.95,(200,230,250),n=8)
  if beat==4:
   _block(s,x-.2,x+.2,z-.3,z+.2,-.95,-.82,(170,170,176),.05)                       # air bottle
   for k in range(10):   # bubbles going up
    zz=z+.5+((t*1.4+k*.3)%3.0)
    if zz<SURF:P.disc(s,(x-1.0+.2*(k%5),0,zz),.06+.02*(k%3),-1.0,(230,244,252),n=10)
 if 'hatch' not in hidden:
  ang=p['hatch']*1.9
  hb.bar(s,(x-.25,z+R+.55),(x-.25+.5*math.cos(ang),z+R+.55+.5*math.sin(ang)),.1,.1,-.36,(200,60,50),eyes=False)
  if p['hatch']>.3:   # captain pops out and waves
   sphere(s,(x,-.1,z+R+.78),.16,(240,196,160))
   w=.9+.7*math.sin(t*6);hb.bar(s,(x+.08,z+R+.72),(x+.08+.38*math.cos(w),z+R+.72+.38*math.sin(w)),.07,.06,-.2,(60,90,170),eyes=False)
 marks={0:((0.4,-1.2,4.4),(1.85,-1.2,2.2)),1:((-2.6,-1.2,TOP+1.2),(x-1.0,-1.2,TOP+.45)),2:((x+2.0,-1.2,z+1.0),(x+1.0,-1.2,z+.4)),
        4:((x+2.0,-1.2,z+1.4),(x+.3,-1.2,z+.2)),5:((x+2.2,-1.2,z-.5),(x+2.2,-1.2,z+.6))}
 if beat in marks:hb.arrow(s,*marks[beat],hb.ARROW,.05)
 return p
