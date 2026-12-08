"""Deep-groove ball bearing: eight steel balls roll between inner and outer races to carry load with minimal friction."""
import math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import cylinder, sphere, background as gradient

FLOOR = 0.30
GROUND = (210, 215, 220)
DARK = False

N_BALLS = 8
INNER_R  = 0.68   # inner race outer radius (raceway)
OUTER_R  = 1.42   # outer race inner radius (raceway)
PITCH_R  = (INNER_R + OUTER_R) / 2   # ball centre orbit radius = 1.05
BALL_R   = (OUTER_R - INNER_R) / 2   # ball radius = 0.37
WIDTH    = 0.72   # bearing width
Z        = 2.60   # centre height

SHOTS = [
    ((0.0, -1.6, Z), 1.55, 0.18),   # whole bearing from front-side
    ((0.0, -1.4, Z), 2.0,  0.14),   # reveal cross-section
    ((0.0, -1.2, Z), 2.8,  0.10),   # balls and races
    ((0.0, -1.0, Z), 3.6,  0.08),   # one ball rolling
    ((0.0, -1.0, Z), 4.2,  0.06),   # cage pockets
    ((0.0, -1.2, Z), 3.0,  0.10),   # balls under radial load
    ((0.0, -1.4, Z), 2.2,  0.14),   # outer ring seals
    ((0.0, -1.6, Z), 1.55, 0.18),   # payoff: whole bearing
]

def shot(i):
    return SHOTS[min(i, 7)]

def elevation(t, tl):
    return 5.0

def state(t, tl):
    beats = tl['beats']
    i = min(7, next((j for j, b in enumerate(beats) if t < b['end']), 7))
    # Ball orbit angle grows with time
    ball_phi = t * 1.6
    # Inner shaft angle
    shaft_phi = t * 4.0
    # Cutaway fraction
    cut = ease(progress(t, beats[1])) * (1 - ease(progress(t, beats[7])))
    # Load direction (radial) demonstrated at beat 5
    load = ease(progress(t, beats[5])) if i == 5 else (1.0 if i > 5 else 0.0)
    return dict(beat=i, ball_phi=ball_phi, shaft_phi=shaft_phi, cut=cut, load=load)

def background():
    return gradient((238, 242, 248), (200, 208, 218))

def _ring_half(s, inner_r, outer_r, z_lo, z_hi, color, front=True, n=36):
    """Draw one half (front or back) of an annular ring as a band of quads."""
    angles = np.linspace(0, math.pi, n // 2 + 1) if front else np.linspace(math.pi, 2 * math.pi, n // 2 + 1)
    for k in range(len(angles) - 1):
        a, b = angles[k], angles[k + 1]
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        # Outer face
        s.face([(outer_r * ca, sa * outer_r, z_lo),
                (outer_r * cb, sb * outer_r, z_lo),
                (outer_r * cb, sb * outer_r, z_hi),
                (outer_r * ca, sa * outer_r, z_hi)], color)
        # Inner face
        shade = tuple(int(c * 0.84) for c in color)
        s.face([(inner_r * ca, sa * inner_r, z_hi),
                (inner_r * cb, sb * inner_r, z_hi),
                (inner_r * cb, sb * inner_r, z_lo),
                (inner_r * ca, sa * inner_r, z_lo)], shade)

def draw(s, t, tl, hidden=()):
    p = state(t, tl)
    phi0 = p['ball_phi']
    cut  = p['cut']
    load = p['load']

    z_lo = Z - WIDTH / 2
    z_hi = Z + WIDTH / 2

    # Outer race — full ring, steel grey
    if 'outer_race' not in hidden:
        cylinder(s, (0, 0, Z), OUTER_R + 0.26, WIDTH, (162, 170, 178), 'z', n=48)
        cylinder(s, (0, 0, Z), OUTER_R,         WIDTH, (140, 148, 156), 'z', n=48)

    # Inner race — connected to shaft, rotates
    if 'inner_race' not in hidden:
        cylinder(s, (0, 0, Z), INNER_R,          WIDTH,       (148, 156, 166), 'z', n=48)
        cylinder(s, (0, 0, Z), INNER_R - 0.22,   WIDTH,       (128, 136, 146), 'z', n=48)

    # Shaft through the inner race
    if 'shaft' not in hidden:
        cylinder(s, (0, 0, Z), INNER_R - 0.24, WIDTH + 1.60, (100, 112, 124), 'z', n=28)

    # Cage — thin annular ring with pockets for balls
    if 'cage' not in hidden:
        CAGE_R = PITCH_R
        for k in range(N_BALLS):
            ang = phi0 + k * 2 * math.pi / N_BALLS
            cx = CAGE_R * math.cos(ang)
            cy = CAGE_R * math.sin(ang)
            # Ring segment between this and next ball
            ang2 = phi0 + (k + 0.5) * 2 * math.pi / N_BALLS
            mx = CAGE_R * math.cos(ang2)
            my = CAGE_R * math.sin(ang2)
            s.beam((mx, my, Z - WIDTH * 0.3), (mx, my, Z + WIDTH * 0.3), 0.05, (194, 182, 158))
        # Two cage rings
        cylinder(s, (0, 0, Z - WIDTH * 0.28), PITCH_R, 0.07, (188, 176, 152), 'z', n=N_BALLS * 4)
        cylinder(s, (0, 0, Z + WIDTH * 0.28), PITCH_R, 0.07, (188, 176, 152), 'z', n=N_BALLS * 4)

    # Eight steel balls
    if 'balls' not in hidden:
        for k in range(N_BALLS):
            ang = phi0 + k * 2 * math.pi / N_BALLS
            bx = PITCH_R * math.cos(ang)
            by = PITCH_R * math.sin(ang)
            # Colour varies slightly to make each ball distinct in shade
            base = 192 + (k % 3) * 6
            sphere(s, (bx, by, Z), BALL_R, (base, base + 4, base + 8), n=18, bands=9)

    # Radial load arrow at beat 5
    if load > 0.05 and 'load_arrow' not in hidden:
        for step in range(6):
            frac = step / 5
            ax = 0.0
            ay = -(OUTER_R + 0.60 + frac * 0.60)
            az = Z + (0.5 - frac) * 0.12
            s.beam((ax, ay, az), (ax, ay - 0.08, az), 0.04 * load, (220, 72, 52))

    # Cutaway reveals the cross-section by lifting the top-half cover
    if 'cover' not in hidden and cut < 0.98:
        lift = 4.5 * cut
        # Top-half outer cover
        _ring_half(s, OUTER_R, OUTER_R + 0.26, z_lo, z_hi,
                   (162, 170, 178), front=True, n=36)
        # Top-half inner cover plate (front face of outer ring)
        for radius, color in ((OUTER_R + 0.26, (145, 154, 164)),
                               (OUTER_R,        (130, 138, 148))):
            pass  # already drawn by cylinder above
    return p
