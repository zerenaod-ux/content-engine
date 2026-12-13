"""Bicycle drive, built up part by part (side view, simplified). Hand-built 2026-12-13 for the owner's new How It Ticks style:
start from the smallest part and add one part per beat until the whole machine works, so each part is on screen while it
is explained.

Beat 0 shows the whole bike still. Beats 1 to 5 strip it back and add parts in order: pedal and crank arm, chainring,
chain and rear cog, then the back wheel. Beat 6 adds the frame and front wheel and the bike rides; beat 7 keeps it riding.
The chainring has about three times the teeth of the rear cog (44 and 15 on a real bike), so one pedal turn spins the cog and
the back wheel about three times."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,elevation,beats
from studio_lib import parts_rich as P,hb

B=(-0.15,2.45)      # bottom bracket: the crank axle
R=(-1.9,2.6)        # rear hub, with the small cog
F=(1.95,2.6)        # front hub
WR=1.1              # wheel radius
RING=.62;COG=.21    # chainring and rear cog radius (ratio about 3, like 44 and 15 teeth)
RATIO=RING/COG
ARM=.78             # crank arm length
PAINT=(206,64,52);TYRE=(36,36,40);CHAIN=(70,74,82);LINK=(196,204,212)
# (target, zoom, turn): a larger zoom is closer; the camera code makes middle beats 1.25x closer (at most 3.3).
SHOTS=[((0,0,3.3),1.55,0.3),((-0.15,0,2.45),2.6,0.3),((-0.15,0,2.45),2.3,0.35),((-0.95,0,2.5),1.8,0.3),
       ((-0.95,0,2.5),1.8,-0.3),((-1.3,0,2.8),1.15,0.25),((0,0,3.3),0.98,0.3),((0,0,3.3),1.55,-0.2)]
# The part each beat adds (it stays from then on). Beat 0 and beats 6-7 show the whole bike.
SHOWN={1:{'pedal','crank'},2:{'pedal','crank','chainring'},3:{'pedal','crank','chainring','chain','cog'},
       4:{'pedal','crank','chainring','chain','cog'},5:{'pedal','crank','chainring','chain','cog','rear_wheel','road'}}
ALL={'pedal','crank','chainring','chain','cog','rear_wheel','road','bikeframe','front_wheel'}

def shot(i):return SHOTS[min(i,7)]

def state(t,tl):
 i,e=beats(t,tl)
 crank=e[1]+e[2]+e[3]+e[4]+e[5]+2*e[6]+1.5*e[7]     # pedal turns so far
 ride=2*e[6]+1.5*e[7]                               # pedal turns while the bike rolls
 cog=crank*RATIO
 return dict(beat=i,crank=crank,cog=cog,wheel=cog,road=ride*RATIO*2*math.pi*WR)

def _tangents():
 """Outer tangent points of the chainring and the cog: (angle of the top run, angle of the bottom run)."""
 dx,dz=R[0]-B[0],R[1]-B[1];D=math.hypot(dx,dz);phi=math.atan2(dz,dx);a=math.acos((RING-COG)/D)
 return phi-a,phi+a

def chain_path(n_arc=40):
 """The closed chain loop in clockwise order: top run toward the chainring, round its front, bottom run back, round the cog."""
 top,bot=_tangents();r1=RING+.04;r2=COG+.04
 pts=[]
 for k in range(n_arc+1):   # chainring arc, clockwise from the top tangent to the bottom tangent
  a=top-(top-(bot-2*math.pi))*k/n_arc;pts.append((B[0]+r1*math.cos(a),B[1]+r1*math.sin(a)))
 for k in range(n_arc+1):   # cog arc, clockwise from the bottom tangent to the top tangent
  a=bot-(bot-top)*k/n_arc;pts.append((R[0]+r2*math.cos(a),R[1]+r2*math.sin(a)))
 return pts

def _along(pts,s):
 """Point at distance s along the closed loop."""
 seg=[math.dist(pts[k],pts[(k+1)%len(pts)]) for k in range(len(pts))];L=sum(seg);s%=L
 for k,d in enumerate(seg):
  if s<=d:
   f=s/d if d else 0;a=pts[k];b=pts[(k+1)%len(pts)];return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
  s-=d
 return pts[0]

def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat']
 show=SHOWN.get(beat,ALL)-set(hidden)
 frame(s,hidden)
 ca=math.pi/2-p['crank']*2*math.pi        # crank arm angle; pedaling turns it clockwise
 wa=-p['wheel']*2*math.pi
 if 'road' in show:
  hb.block(s,(0,-.2,1.32),(7.0,1.2,.22),(88,94,106),.03)
  off=p['road']%1.0
  for k in range(-4,5):   # road marks slide back as the bike rolls forward
   x=k*1.0-off
   if -3.3<x<3.3:hb.block(s,(x,-.82,1.44),(.45,.05,.03),(236,226,170),.01)
 if 'rear_wheel' in show:
  hb.wheel_spokes(s,R,WR,.14,-.3,wa,9,(150,156,166),thick=.08,spoke_w=.05)
  P.sweep(s,[(R[0]+WR*math.cos(k*math.pi/30),-.3,R[1]+WR*math.sin(k*math.pi/30)) for k in range(60)],.1,TYRE,n=10,closed=True)
 if 'front_wheel' in show:
  hb.wheel_spokes(s,F,WR,.14,-.3,wa,9,(150,156,166),thick=.08,spoke_w=.05)
  P.sweep(s,[(F[0]+WR*math.cos(k*math.pi/30),-.3,F[1]+WR*math.sin(k*math.pi/30)) for k in range(60)],.1,TYRE,n=10,closed=True)
 if 'bikeframe' in show:
  S=(-0.55,4.3);H=(1.4,4.25);HL=(1.52,3.85)
  for a,b in ((B,S),(S,H),(B,HL),(B,R),(S,R),(HL,F),(H,HL)):hb.bar(s,a,b,.13,.12,-.45,PAINT,eyes=False)
  hb.block(s,(-0.68,-.45,4.52),(.8,.22,.16),(44,44,50),.06)       # saddle
  hb.bar(s,H,(1.3,4.75),.1,.1,-.45,(60,64,72),eyes=False)
  hb.block(s,(1.2,-.45,4.78),(.42,.5,.09),(44,44,50),.03)          # handlebar
 if 'cog' in show:
  P.gear(s,(R[0],0,R[1]),COG,15,-p['cog']*2*math.pi,.1,hb.sh(hb.STEEL,1.15),y=-.72,holes=0,tip=.18,root=.2,hub=.4)
 if 'chainring' in show:
  P.gear(s,(B[0],0,B[1]),RING,44,ca,.1,hb.sh(hb.STEEL,1.05),y=-.75,holes=5,hole_r=.07,tip=.06,root=.07,hub=.22)
 if 'chain' in show:
  pts=chain_path()
  P.sweep(s,[(x,-.82,z) for x,z in pts],.03,CHAIN,n=8,closed=True)
  L=sum(math.dist(pts[k],pts[(k+1)%len(pts)]) for k in range(len(pts)));pitch=L/48
  shift=p['crank']*2*math.pi*(RING+.04)    # chain speed = chainring rim speed
  for k in range(48):
   x,z=_along(pts,k*pitch+shift);P.disc(s,(x,0,z),.035,-.86,LINK,n=10)
 if 'crank' in show:
  q=(B[0]+ARM*math.cos(ca),B[1]+ARM*math.sin(ca))
  hb.bar(s,B,q,.18,.1,-.92,(200,206,214))
  P.tube(s,(B[0],-1.0,B[1]),(B[0],-.3,B[1]),.11,hb.sh(hb.STEEL,1.2),n=16,chamfer=.03)
 if 'pedal' in show:
  q=(B[0]+ARM*math.cos(ca),B[1]+ARM*math.sin(ca))
  hb.block(s,(q[0],-1.1,q[1]),(.46,.22,.12),(222,176,84),.04)
 # Arrow at the part being explained
 marks={1:((-1.6,-1.2,4.0),(-0.35,-1.2,3.25)),2:((1.4,-1.2,3.9),(0.35,-1.2,2.95)),3:((-1.0,-1.2,4.2),(-1.0,-1.2,3.15)),
        4:((-3.0,-1.2,4.1),(-2.1,-1.2,2.95)),5:((-3.3,-1.2,4.5),(-2.7,-1.2,3.55))}
 if beat in marks:hb.arrow(s,*marks[beat],hb.ARROW,.05)
 return p
