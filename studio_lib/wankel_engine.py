"""Wankel rotary engine, front view with the front cover off: a three-tipped rotor turns inside a two-lobed housing.
Exact kinematics: the housing is the epitrochoid x = E cos 3t + R cos t, z = E sin 3t + R sin t. The rotor's centre rides on
the eccentric shaft at distance E, and an internal gear in the rotor (30 teeth) rolls on a fixed gear (20 teeth), so the
rotor turns one third as far as the shaft and every tip stays on the housing wall. Teaching model: no fuel, spark or
gas flow is drawn."""
import functools,math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb
FLOOR=.30;GROUND=(34,47,59);DARK=True
Z=3.4
E=.26;R=1.62               # eccentricity and rotor tip radius (R/E about 6.2, like real engines)
ZF,ZI=20,30                # fixed gear and rotor internal gear teeth (2 : 3)
MOD=2*E/(ZI-ZF)            # tooth size so the gears' pitch radii differ by exactly E
RF,RI=MOD*ZF/2,MOD*ZI/2
BULGE=.14                  # how far each rotor flank bows out past the straight line between tips
HOUSING_C=(104,116,128);ROTOR_C=(196,206,214);GEAR_C=hb.BRASS;SHAFT_C=(214,96,52)

def state(t,tl):
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 e=[ease(progress(t,b[k])) for k in range(8)]
 shaft=2*math.pi*(1.5*e[2]+1.5*e[3]+1.5*e[5]-1.5*e[6])   # whole shaft turns: 4.5 forward, 1.5 back
 return dict(beat=i,cut=e[1]*(1-e[7]),shaft=shaft,rotor=shaft/3)

@functools.lru_cache(maxsize=1)
def background():return gradient((15,27,39),(41,60,74))

def housing_point(a):return (E*math.cos(3*a)+R*math.cos(a),E*math.sin(3*a)+R*math.sin(a))

def rotor_center(shaft):return (E*math.cos(shaft),E*math.sin(shaft))

def rotor_outline(shaft,n=24):
 """Rotor outline (x,z relative to engine centre): three tips joined by flanks that bow outward by BULGE."""
 cx,cz=rotor_center(shaft);psi=shaft/3;tips=[(cx+R*math.cos(psi+2*math.pi*k/3),cz+R*math.sin(psi+2*math.pi*k/3)) for k in range(3)]
 out=[]
 for k in range(3):
  (x0,z0),(x1,z1)=tips[k],tips[(k+1)%3];mx,mz=(x0+x1)/2,(z0+z1)/2;nx,nz=mx-cx,mz-cz;L=math.hypot(nx,nz);nx,nz=nx/L,nz/L
  for j in range(n):
   u=j/n;out.append((x0+(x1-x0)*u+nx*BULGE*math.sin(math.pi*u),z0+(z1-z0)*u+nz*BULGE*math.sin(math.pi*u)))
 return out,tips

def at(x,z,y):return (x,y,Z+z)

def housing(s,y0,y1):
 n=120;pts=[housing_point(k*2*math.pi/n) for k in range(n)];ro=R+E+.55
 for k in range(n):
  (x0,z0),(x1,z1)=pts[k],pts[(k+1)%n];a0,a1=k*2*math.pi/n,(k+1)*2*math.pi/n
  q0=(ro*math.cos(a0),ro*.8*math.sin(a0));q1=(ro*math.cos(a1),ro*.8*math.sin(a1))   # outer block outline: a rounded oval
  m=(a0+a1)/2
  s.face([at(x0,z0,y0),at(x1,z1,y0),at(*q1,y0),at(*q0,y0)],hb.sh(HOUSING_C,1.0+.07*math.cos(m-.9)))
  s.face([at(x0,z0,y0),at(x1,z1,y0),at(x1,z1,y1),at(x0,z0,y1)],hb.sh((176,182,188),.55+.35*(.5+.5*math.cos(m+2.2))),bias=-.3)   # chromed working surface
  s.face([at(*q0,y0),at(*q1,y0),at(*q1,y1),at(*q0,y1)],hb.sh(HOUSING_C,.65+.25*math.cos(m-1.)))
 for k in range(14):   # bolts around the housing
  a=k*2*math.pi/14+.1;P.rivets(s,[(ro*.9*math.cos(a),Z+ro*.8*.9*math.sin(a))],.07,hb.STEEL,y=y0-.01)
 # two spark plugs on the short side (right) and two ports on the long side (left): fixed housing features
 for dz in (-.35,.35):
  x=housing_point(0.)[0]+.05;P.tube(s,(x,y0-.1,Z+dz),(x+.55,y0-.1,Z+dz),.09,hb.sh((230,226,214),1.05),n=14,chamfer=.02)
  hb.hexhead(s,x+.62,Z+dz,y0-.18,.1,0,hb.STEEL,depth=.1)
 for dz,c in ((.55,(70,120,190)),(-.55,(60,62,66))):
  x=housing_point(math.pi)[0]-.02
  s.face([at(x-.55,dz-.16,y0-.02),at(x,dz-.16,y0-.02),at(x,dz+.16,y0-.02),at(x-.55,dz+.16,y0-.02)],c,bias=.2)

def rotor(s,shaft,y0,y1):
 out,tips=rotor_outline(shaft);cx,cz=rotor_center(shaft);n=len(out)
 for k in range(n):   # front face as a fan from the centre, side wall all round
  (x0,z0),(x1,z1)=out[k],out[(k+1)%n];m=math.atan2((z0+z1)/2-cz,(x0+x1)/2-cx)
  r0=(RI+.17)/max(1e-6,math.hypot(x0-cx,z0-cz));r1=(RI+.17)/max(1e-6,math.hypot(x1-cx,z1-cz))   # inner edge meets the gear ring
  s.face([at(cx+(x0-cx)*.98,cz+(z0-cz)*.98,y0),at(cx+(x1-cx)*.98,cz+(z1-cz)*.98,y0),at(cx+(x1-cx)*r1,cz+(z1-cz)*r1,y0),at(cx+(x0-cx)*r0,cz+(z0-cz)*r0,y0)],hb.sh(ROTOR_C,.98+.08*math.cos(m-.8)))
  s.face([at(x0,z0,y0+.01),at(x1,z1,y0+.01),at(cx+(x1-cx)*.98,cz+(z1-cz)*.98,y0-.01),at(cx+(x0-cx)*.98,cz+(z0-cz)*.98,y0-.01)],hb.sh(ROTOR_C,1.25))
  s.face([at(x0,z0,y0),at(x1,z1,y0),at(x1,z1,y1),at(x0,z0,y1)],hb.sh(ROTOR_C,.55+.3*(.5+.5*math.cos(m+2.))))
 for k,(x,z) in enumerate(tips):   # apex seals: small bright blocks at each tip, one painted
  P.disc(s,(x,0,Z+z),.07,y0-.03,(240,170,80) if k==0 else hb.sh(hb.STEEL,1.2),n=12)
 for k in range(3):   # recessed combustion pockets on each flank
  a=shaft/3+2*math.pi*k/3+math.pi/3;px,pz=cx+.78*math.cos(a),cz+.78*math.sin(a);c,d=math.cos(a+math.pi/2),math.sin(a+math.pi/2)
  s.face([at(px+c*.3-d*.07,pz+d*.3+c*.07,y0-.005),at(px-c*.3-d*.07,pz-d*.3+c*.07,y0-.005),at(px-c*.3+d*.07,pz-d*.3-c*.07,y0-.005),at(px+c*.3+d*.07,pz+d*.3-c*.07,y0-.005)],hb.sh(ROTOR_C,.62),bias=.05)

def internal_gear(s,shaft,y):
 """The rotor's internal gear: teeth point inward, carried by the rotor."""
 cx,cz=rotor_center(shaft);ang=shaft/3
 prof=[(a,2*RI-r) for a,r in P.tooth_profile(ZI,RI,ang,tip=1.15*MOD/RI,root=.95*MOD/RI)]
 ro=RI+.2;n=len(prof)
 for k in range(n):
  a0,r0=prof[k];a1,r1=prof[(k+1)%n]
  s.face([at(cx+r0*math.cos(a0),cz+r0*math.sin(a0),y),at(cx+r1*math.cos(a1),cz+r1*math.sin(a1),y),at(cx+ro*math.cos(a1),cz+ro*math.sin(a1),y),at(cx+ro*math.cos(a0),cz+ro*math.sin(a0),y)],hb.sh(GEAR_C,.95+.1*math.cos(a0-.8)),bias=.03)

def fixed_gear_angle(shaft):
 """The fixed gear never turns; its phase is chosen so its teeth sit in the rotor gear's gaps at the contact point."""
 return FIXED0
def _fixed0():
 # contact is in the direction of the rotor centre (shaft angle 0 -> direction 0). Rotor gear gap at 0: its profile
 # angle is 0 there (gap centred at angle 0 + k pitch); the fixed gear's tooth must point at 0: tooth centre = angle + half pitch.
 return -.5*2*math.pi/ZF
FIXED0=_fixed0()

def draw(s,t,tl,hidden=()):
 p=state(t,tl);shaft=-p['shaft'];cut=p['cut'];beat=p['beat'];cx,cz=rotor_center(shaft)
 if 'stand' not in hidden:
  P.plate(s,(0,.75,Z),(6.0,.14,5.4),hb.PLATE,tiles=(8,8))
  hb.block(s,(0,.2,.55),(5.4,1.0,.5),hb.DARK,.07)
  for x in (-1.5,1.5):hb.block(s,(x,.2,1.1),(.62,.7,.8),hb.MID,.05)
 if 'housing' not in hidden:housing(s,-.25,.35)
 if 'rotor' not in hidden:rotor(s,shaft,-.2,.3)
 if 'gears' not in hidden:
  internal_gear(s,shaft,-.24)
  P.gear(s,(0,0,Z),RF,ZF,fixed_gear_angle(shaft),.3,hb.sh(hb.STEEL,.95),y=-.12,tip=.95*MOD/RF,root=1.15*MOD/RF,hub=.62,holes=0,mark=False)
 if 'shaft' not in hidden:
  hb.bar(s,(0,Z),(cx,Z+cz),.26,.1,-.42,SHAFT_C,eyes=True)    # eccentric throw: shaft centre to rotor centre
  P.tube(s,(0,-.6,Z),(0,-.2,Z),.2,hb.sh(hb.STEEL,1.1),n=20,chamfer=.03)
  c,d=math.cos(shaft),math.sin(shaft);hb.bar(s,(0,Z),(.17*c,Z+.17*d),.1,.04,-.62,hb.RED,eyes=False)
 if beat in (2,3,5,6):
  sg=1 if beat==6 else -1;r=2.6;a0=math.pi/2-sg*.32;pts=[(r*math.cos(a0+sg*.64*k/6),-.5,Z+r*math.sin(a0+sg*.64*k/6)) for k in range(7)]
  for u,v in zip(pts[:-2],pts[1:-1]):s.beam(u,v,.04,hb.ARROW)
  hb.arrow(s,pts[-2],pts[-1],hb.ARROW,.04)
 if 'cover' not in hidden and cut<.99:
  zc=7.*cut;n=60;ro=R+E+.55
  for k in range(n):
   a0,a1=k*2*math.pi/n,(k+1)*2*math.pi/n
   for lo,hi,m in ((0.,.3,1.12),(.3,.86,.96),(.86,.94,1.25),(.94,1.,1.05)):
    s.face([at(ro*f*math.cos(q),zc+ro*.8*f*math.sin(q),-.78) for f,q in ((hi,a0),(hi,a1),(lo,a1),(lo,a0))],hb.sh(HOUSING_C,m+.07*math.cos(a0-.9)),bias=1.)
 return p
SHOTS=[((0,0,3.3),1.55,.28),((0,0,3.4),1.65,.2),((0,0,3.4),1.85,-.3),((0,0,3.4),2.0,.32),((0,0,3.4),1.9,.12),((0,0,3.4),1.95,-.35),((0,0,3.4),1.85,.3),((0,0,3.3),1.55,.28)]
def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 4.
