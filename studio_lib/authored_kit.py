"""Shared pieces for the hand-built machines added 2026-12-11 (owner asked for 20 more authored videos).
Every machine sits in the same steel display frame and has the same sliding cover, so the cutaway and payoff
beats look alike across the series. Machine modules keep their own parts and motion."""
import functools
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient
from studio_lib import parts_rich as P,hb

FLOOR=.30;GROUND=(34,47,59);DARK=True
SHOTS=[((0,0,3.2),1.55,0.3),((0,0,3.6),1.5,0.3),((.3,0,3.2),1.2,-0.45),((0,0,3.2),1.3,0.5),((0,0,3.2),1.25,0.2),((0,0,3.2),1.3,-0.5),((0,0,3.2),1.25,0.4),((0,0,3.2),1.55,0.3)]

def beats(t,tl):
 """Index of the current beat and the eased progress (0..1) of each of the eight beats."""
 b=tl['beats'];i=min(7,next((j for j,x in enumerate(b) if t<x['end']),7))
 return i,[ease(progress(t,b[k])) for k in range(8)]

@functools.lru_cache(maxsize=1)
def background():return gradient((22,24,30),(60,62,72))

def frame(s,hidden):
 if 'frame' in hidden:return
 hb.block(s,(0,.25,.8),(7.6,.95,.5),hb.DARK,.07)
 P.plate(s,(0,.8,3.8),(7.0,.14,6.2),hb.PLATE,tiles=(10,10))
 # 2026-12-11: brushed back panels, each a slightly different tone, so the display case reads as real metal
 # (the picture check switched off 9 machines for too few shades: 127 to 167, needs 170).
 for i in range(8):
  for j in range(6):
   hb.block(s,(-3.06+i*.875,.66,1.25+j*1.02),(.8,.06,.94),hb.sh(hb.PLATE,.86+.012*((i*5+j*3)%11)),.03)
 for sx in (-3.65,3.65):hb.block(s,(sx,.3,3.9),(.4,.8,5.8),hb.sh(hb.DARK,1.1),.05)
 hb.block(s,(0,.3,6.95),(7.6,.8,.44),hb.sh(hb.DARK,1.15),.06)
 P.rivets(s,[(x,.9) for x in (-3.2,-1.6,0,1.6,3.2)],.06,hb.BRASS,y=-.2)

def cover(s,hidden,cut):
 if 'cover' in hidden or cut>=.99:return
 zc=3.4+7.2*cut;hb.block(s,(0,-1.2,zc),(6.8,.14,1.4),hb.COVER,.06)
 P.rivets(s,[(-2.9,zc),(2.9,zc)],.06,hb.sh(hb.STEEL,.8),y=-1.3)

def shot(i):return SHOTS[min(i,7)]
def elevation(t,tl):return 6.
