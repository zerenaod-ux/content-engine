"""Fishing reel (side view, simplified): turning the handle turns a big drive gear, which turns the small spool pinion
several times per turn, so the spool winds the line in fast and lifts the weight. Pressing the free-spool button
disengages the gears, and the weight pulls line back off the turning spool. Hand-built 2026-12-11."""
import math
from studio_lib.authored_kit import FLOOR,GROUND,DARK,background,frame,cover,shot,elevation,SHOTS,beats
from studio_lib import parts_rich as P,hb
G=(-1.6,3.4);SP=(-.1,3.4);LINE=(230,236,240)
def state(t,tl):
 i,e=beats(t,tl)
 wind=e[2]+e[3]
 return dict(beat=i,cut=e[1]*(1-e[7]),handle=wind*1.5,spool=wind*4.5-e[5]*4.5,lift=e[3]-e[5],button=e[5])
def draw(s,t,tl,hidden=()):
 p=state(t,tl);beat=p['beat'];lift=max(0.,min(1.,p['lift']))
 frame(s,hidden)
 if 'body' not in hidden:
  hb.block(s,(-.9,-.1,1.6),(4.0,.7,.3),(60,66,78),.06)
  s.beam((2.6,-.4,1.8),(2.6,-.4,6.2),.08,hb.sh(hb.STEEL,.9));P.annulus(s,(2.6,0,6.1),.22,.12,-.5,hb.BRASS,n=14)
 if 'gears' not in hidden:
  P.gear(s,(G[0],-.6,G[1]),1.05,24,p['handle']*2*math.pi,.18,hb.BRASS,y=0)
  P.gear(s,(G[0]+1.38,-.6,G[1]),.35,8,-p['spool']*2*math.pi+.2,.18,hb.sh(hb.STEEL,1.1),y=0,holes=0)
 if 'spool' not in hidden:
  P.annulus(s,SP,.95,.5,-.35,hb.sh((70,110,170),1.0),n=36,angle=-p['spool']*2*math.pi) if False else None
  P.disc(s,(SP[0],0,SP[1]),.95,-.3,(70,110,170),n=36)
  P.annulus(s,(SP[0],0,SP[1]),.62+.22*lift,.36,-.36,LINE,n=30)
  a=-p['spool']*2*math.pi;s.beam((SP[0],-.42,SP[1]),(SP[0]+.8*math.cos(a),-.42,SP[1]+.8*math.sin(a)),.05,(250,206,70))
 if 'handle' not in hidden:
  a=p['handle']*2*math.pi;h=(G[0]+.85*math.cos(a),G[1]+.85*math.sin(a))
  hb.bar(s,G,h,.12,.08,-.85,hb.STEEL);s.beam((h[0],-.85,h[1]),(h[0],-1.2,h[1]),.07,(120,72,44))
 if 'line' not in hidden:
  wz=2.0+2.4*lift
  s.beam((SP[0],-.45,SP[1]+.62),(2.6,-.45,6.1),.02,LINE);s.beam((2.6,-.45,6.1),(2.6,-.45,wz+.3),.02,LINE)
  P.disc(s,(2.6,0,wz),.26,-.5,(70,74,84),n=16)
 if 'button' not in hidden:hb.block(s,(.4,-.7,4.65-.12*p['button']),(.4,.2,.22),(200,60,52),.04)
 if beat==2:hb.arrow(s,(-3.1,-1.3,5.1),(-2.4,-1.3,5.5),hb.ARROW,.05)
 if beat==5:hb.arrow(s,(3.1,-1.2,4.4),(3.1,-1.2,3.2),hb.ARROW,.05)
 cover(s,hidden,p['cut'])
 return p
