"""Seatbelt locking retractor, told as a secret reveal (side view, simplified). Hand-built 2026-12-13 for the owner's "secret"
series: moving at frame 1, the everyday object first, then an x-ray sweep turns the car side see-through and the camera dives
into the tiny hidden part (a steel ball in a cup) that decides when the belt locks. Tick, the channel's little robot, rides
along. The last beat ends driving again, like the first, so the Short loops.

Beats: 0 Tick pulls the belt out slowly while the car drives; 1 x-ray sweep shows the spool behind the seat; 2 Tick leans,
the spool turns and lets belt out; 3 the secret: a steel ball in a cup under a lever; 4 the car brakes hard, the ball rolls
forward and lifts the lever; 5 the lever hooks the spool's teeth and the belt locks; 6 the car settles, ball back, lever
down, the spring winds the belt in; 7 driving again."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,elevation,beats
from studio_lib import parts_rich as P,hb
from studio_lib.solid_parts import sphere

THEME=((96,104,112),(140,190,236))     # grey road, open sky: a real street, not a studio box
CAR=(206,58,52);GLASS=(170,214,240);BELT=(60,64,74);STEEL=(200,206,214);TICK=(240,200,60)
SP=(-1.1,2.6);SPR=.30                # spool centre and radius (drawn big so its parts read on a phone)
CUP=(-1.62,2.02)                        # the sensor cup with its steel ball
PIV=(-1.86,2.22)                         # the lever's pivot
SHOTS=[((0,0,3.2),1.35,0.25),((-0.4,0,3.0),1.0,0.25),((-0.7,0,2.9),1.5,0.3),((-1.4,0,2.3),2.4,0.3),
       ((-1.4,0,2.3),2.4,-0.2),((-1.3,0,2.4),2.3,0.25),((-0.9,0,2.7),1.6,0.3),((0,0,3.2),1.35,0.25)]

def shot(i):return SHOTS[min(i,7)]

def state(t,tl):
 i,e=beats(t,tl)
 return dict(beat=i,road=e[0]+e[1]+e[2]+e[3]+.35*math.sin(e[4]*math.pi/2)+e[7],xray=e[1],out=e[2]-e[6],
             ball=e[4]-e[6],pawl=.45*e[4]+.55*e[5]-e[6],lean=.55*e[2]+.45*e[4]-e[6])

def _block(s,x0,x1,z0,z1,y0,y1,color,bevel=.02):
 if x1-x0<1e-3 or z1-z0<1e-3:return
 hb.block(s,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),color,bevel)

def _tick(s,x,z,lean,t,happy):
 """Tick, the little robot: square head with big eyes, antenna, waving arm."""
 hx=x+.55*lean
 _block(s,x-.28,x+.28,z,z+.7,-.5,-.1,TICK,.08)                                   # body
 _block(s,hx-.3,hx+.3,z+.78,z+1.32,-.52,-.08,hb.sh(TICK,1.08),.1)                # head
 for ex in (hx-.12,hx+.13):P.disc(s,(ex,0,z+1.08),.085,-.55,(250,250,250),n=16);P.disc(s,(ex+.02,0,z+1.07),.045,-.58,(30,30,36),n=12)
 hb.bar(s,(hx,z+1.32),(hx+.05,z+1.55),.04,.04,-.3,(90,90,96),eyes=False);sphere(s,(hx+.05,-.3,z+1.6),.06,(230,70,60))
 a=(.9+.6*math.sin(t*6)) if happy else -.4
 hb.bar(s,(x+.2,z+.55),(x+.2+.42*math.cos(a),z+.55+.42*math.sin(a)),.09,.07,-.56,hb.sh(TICK,.9),eyes=False)

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];xr=p['xray'] if beat>=1 else 0.;bx=CUP[0]
 if 'road' not in hidden:
  _block(s,-3.4,3.4,.75,1.05,-1.0,.8,(84,88,96),.02)
  off=(p['road']*2.2)%1.2
  for k in range(-3,4):
   x=k*1.2-off
   if -3.2<x<3.0:_block(s,x,x+.55,1.05,1.08,-1.02,-.96,(236,226,170),.01)
  for k in range(6):   # roadside trees slide past too
   x=-3.6+((k*1.3-p['road']*1.6)%7.2)
   if -3.3<x<3.3:P.tube(s,(x,.6,1.05),(x,.6,2.0),.07,(110,80,50),n=8);sphere(s,(x,.6,2.35),.42,(90,160,80))
 if 'car' not in hidden:
  _block(s,-3.0,3.0,1.55,2.95,-.2,.7,CAR,.12)                                        # body (back half, behind the cabin)
  _block(s,-1.9,1.9,2.95,4.6,-.2,.7,hb.sh(CAR,.95),.12)                               # roof and pillars
  _block(s,-1.65,1.65,3.05,4.4,-.25,-.18,GLASS,.04)                                   # windows behind Tick
  for wx in (-2.55,2.4):
   hb.wheel_spokes(s,(wx,1.6),.55,.18,-.4,-p['road']*9,5,(170,170,176),thick=.06,spoke_w=.05)
   P.sweep(s,[(wx+.55*math.cos(k*math.pi/16),-.4,1.6+.55*math.sin(k*math.pi/16)) for k in range(32)],.12,(34,34,38),n=8,closed=True)
  _block(s,.15,1.25,1.95,2.35,-.75,-.2,(70,72,86),.06);_block(s,.95,1.3,2.3,3.9,-.75,-.2,(70,72,86),.06)   # seat
 if 'tick' not in hidden:
  _tick(s,.55,2.35,p['lean'],t,beat in (0,7))
 if 'belt' not in hidden:
  sx=SP[0];top=(sx,4.15);tz=2.35+1.0;chest=(.55+.55*p['lean']-.1,tz)
  hb.bar(s,(sx,SP[1]+SPR+.02),top,.12,.05,-.66,BELT,eyes=False)
  hb.bar(s,top,chest,.13,.05,-.66,BELT,eyes=False);hb.bar(s,chest,(1.15,2.25),.13,.05,-.66,BELT,eyes=False)
  hb.block(s,(1.15,-.66,2.25),(.18,.1,.14),STEEL,.02)
 if 'retractor' not in hidden and beat>=1:
  ang=-p['out']*7.0
  if beat==6:ang=-p['out']*7.0                                                        # spring winds it back
  _block(s,-2.1,-.55,1.68,3.12,-.62,-.56,(60,64,70),.02)                                 # housing back plate
  P.gear(s,(SP[0],0,SP[1]),SPR+.12,14,ang,.08,hb.sh(STEEL,1.0),y=-.72,holes=0,tip=.09,root=.09,hub=.25)
  P.disc(s,(SP[0],0,SP[1]),SPR-.04+.05*(1-p['out']),-.8,BELT,n=28)                      # wound belt: thinner as it lets out
  sp=[(SP[0]+(.05+.012*k)*math.cos(k*.5+ang*.2),-.84,SP[1]+(.05+.012*k)*math.sin(k*.5+ang*.2)) for k in range(18)]
  P.sweep(s,sp,.012,(220,180,80),n=6)                                                 # the return spring
  # sensor: cup, steel ball, lever
  P.sweep(s,[(CUP[0]+.2*math.cos(a),-.8,CUP[1]+.2*math.sin(a)) for a in [math.pi+k*math.pi/10 for k in range(11)]],.03,(150,150,156),n=8)
  bx=CUP[0]+.15*p['ball'];bz=CUP[1]-.08+.12*p['ball']**2
  sphere(s,(bx,-.88,bz),.13,(236,240,246))
  la=.05+.5*max(0.,min(1.,p['pawl']))
  tip=(PIV[0]+.78*math.cos(la),PIV[1]+.78*math.sin(la))
  hb.bar(s,PIV,tip,.07,.06,-.9,(220,90,60),eyes=False);P.disc(s,(PIV[0],0,PIV[1]),.05,-.95,STEEL,n=12)
 if 'door' not in hidden and xr<1:
  # x-ray sweep: the side panel is wiped away from the top down, a bright scan line in front of it
  # only the lower door: Tick and the belt stay visible through the window from the first frame
  zt=3.2-(3.2-1.55)*xr
  _block(s,-3.0,3.0,1.55,zt,-1.08,-1.0,hb.sh(CAR,1.05),.05)
  if 0<xr<1:_block(s,-3.1,3.1,zt-.03,zt+.03,-1.14,-1.1,(150,240,255),.01)
 marks={1:((-2.9,-1.25,3.9),(-1.35,-1.25,2.95)),3:((-3.0,-1.25,3.2),(bx-.12 if beat==3 else CUP[0],-1.25,CUP[1]+.05)),
        5:((.3,-1.25,1.6),(SP[0]+.2,-1.25,SP[1]-.3))}
 if beat in marks:hb.arrow(s,*marks[beat],hb.ARROW,.04)
 return p
