"""Hand-cranked clothes wringer (front view, simplified): the crank turns the top roller, and a pair of gears turns the
bottom roller the other way. The rollers grip the wet cloth and pull it through the narrow gap, squeezing the water out,
which drips into the tub. A spring presses the rollers together. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
TOP=(0,4.15);BOT=(0,3.25);R=.44;RUB=(226,222,214);CLOTH=(90,150,210);WATER=(84,160,220)
def state(t,tl):
 i,e=beats(t,tl)
 turn=e[2]+e[3]+e[5]
 return dict(beat=i,cut=e[1]*(1-e[7]),crank=turn*2.0,top=turn*2.0,bottom=-turn*2.0,cloth=.5*e[3]+.5*e[5],drip=.5*e[3]+.5*e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);c=p['cloth'];beat=p['beat']
 frame(s,hidden)
 if 'stand' not in hidden:
  for x in (-1.2,1.2):hb.block(s,(x,-.3,3.7),(.2,.8,2.0),(70,96,84),.04)
  P.spring(s,(0,-.3,5.6),(0,-.3,TOP[1]+R+.05),4,.22,.04,hb.sh(hb.STEEL,1.1))
  hb.block(s,(0,-.3,5.7),(2.6,.8,.2),(70,96,84),.04)
 if 'tub' not in hidden:
  hb.block(s,(.9,-.2,1.5),(4.6,.9,.2),(150,150,160),.04)
  for x in (-1.4,3.2):hb.block(s,(x,-.2,1.9),(.14,.9,.8),(150,150,160),.04)
 if 'rollers' not in hidden:
  for C,a in ((TOP,p['top']),(BOT,p['bottom'])):
   hb.wheel_spokes(s,C,R,.12,-.55,a*2*math.pi,3,RUB,thick=.3,spoke_w=.1)
  P.gear(s,(1.0,-.95,TOP[1]),.42,12,p['top']*2*math.pi,.14,hb.BRASS,y=0,holes=0)
  P.gear(s,(1.0,-.95,BOT[1]-.05),.42,12,p['bottom']*2*math.pi+.26,.14,hb.sh(hb.BRASS,.85),y=0,holes=0)
 if 'crank' not in hidden:
  a=p['crank']*2*math.pi;h=(-1.6+.6*math.cos(a),TOP[1]+.6*math.sin(a))
  s.beam((-1.6,-.6,TOP[1]),(0,-.6,TOP[1]),.06,hb.STEEL);hb.bar(s,(-1.6,TOP[1]),h,.1,.08,-1.0,hb.STEEL)
  s.beam((h[0],-1.0,h[1]),(h[0],-1.35,h[1]),.06,(120,72,44))
 if 'cloth' not in hidden:
  xe=-.1+3.0*c
  hb.block(s,((-3.2+xe)/2,-.6,3.7),(xe+3.2,.2,.34),CLOTH,.08)
  if c>.02:hb.block(s,((xe+.1)/2+.05,-.6,3.7),(xe-.1,.2,.08),hb.sh(CLOTH,.85),.02)
 if 'water' not in hidden and p['drip']>.02:
  for k in range(3):hb.block(s,(.25+.35*k,-.65,3.2-1.1*((p['drip']*3+k*.33)%1)),(.08,.08,.16),WATER,.02)
 if beat==2:hb.arrow(s,(-2.8,-1.3,5.4),(-1.9,-1.3,5.0),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
