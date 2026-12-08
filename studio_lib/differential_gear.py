"""Automotive open differential: ring gear drives a carrier with pinion gears that allow axle shafts to turn at different speeds through a corner."""
import math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import cylinder, sphere, background as gradient

FLOOR = 0.30
GROUND = (206, 196, 184)
DARK = False

RING_R    = 1.90   # ring gear pitch radius
SIDE_R    = 0.72   # side (sun) gear pitch radius
PIN_R     = 0.52   # pinion gear pitch radius
SIDE_Z    = 0.00   # side gear centre z
PIN_Y     = 0.0    # pinion on y-axis
HOUSING_R = 2.10
SHAFT_L   = 2.80

SHOTS = [
    ((0.0, -1.0, 0.1), 1.3, 0.38),    # full differential from front-side
    ((0.0, -0.8, 0.1), 1.8, 0.28),    # ring gear & carrier
    ((0.0, -0.7, 0.2), 2.6, 0.22),    # pinion gears meshing
    ((0.0, -0.6, 0.3), 3.2, 0.18),    # side gears
    ((0.0, -0.5, 0.0), 2.8, 0.20),    # axle shafts
    ((0.0, -0.6, 0.2), 2.4, 0.22),    # speed difference in a turn
    ((0.0, -0.8, 0.1), 1.8, 0.28),    # carrier & housing
    ((0.0, -1.0, 0.1), 1.3, 0.38),    # payoff: full diff
]

def shot(i):
    return SHOTS[min(i, 7)]

def elevation(t, tl):
    return 2.0

def state(t, tl):
    beats = tl['beats']
    i = min(7, next((j for j, b in enumerate(beats) if t < b['end']), 7))
    # Carrier (ring gear) rotation — always spinning
    carrier_phi = t * 1.1
    # Straight-line: both axles same, pinions don't rotate on their axes
    if i < 4:
        diff = 0.0
        p_straight = ease(progress(t, beats[2])) if i == 2 else (1.0 if i > 2 else 0.0)
    else:
        p_straight = 1.0
    # In a corner at beat 5: outer axle faster, inner slower, pinions spin
    if i == 5:
        diff = ease(progress(t, beats[5]))
    elif i > 5:
        diff = 1.0
    else:
        diff = 0.0
    # Axle angle based on carrier + differential
    axle_L = carrier_phi * (RING_R / SIDE_R) * (1.0 - diff * 0.4)
    axle_R = carrier_phi * (RING_R / SIDE_R) * (1.0 + diff * 0.4)
    pinion_spin = carrier_phi * (RING_R / PIN_R) * diff * 0.5
    cut = ease(progress(t, beats[1])) * (1 - ease(progress(t, beats[7])))
    return dict(beat=i, carrier_phi=carrier_phi, axle_L=axle_L, axle_R=axle_R,
                pinion_spin=pinion_spin, diff=diff, cut=cut)

def background():
    return gradient((236, 224, 206), (208, 196, 178))

def draw(s, t, tl, hidden=()):
    p = state(t, tl)
    cphi = p['carrier_phi']
    aL   = p['axle_L']
    aR   = p['axle_R']
    pspin = p['pinion_spin']
    cut  = p['cut']

    # Housing half-shells
    if 'housing' not in hidden:
        cylinder(s, (0, 0, 0), HOUSING_R, 0.60, (138, 128, 118), 'x', n=36)
        cylinder(s, (0, 0, 0), HOUSING_R - 0.14, 0.62, (118, 110, 100), 'x', n=36)

    # Ring gear (bevel, sits on carrier)
    if 'ring_gear' not in hidden:
        s.gear((0, 0, 0), RING_R, 32, cphi, (88, 100, 114))
        # Ring gear body
        cylinder(s, (0, 0, -0.22), RING_R + 0.08, 0.44, (74, 86, 100), 'x', n=48)

    # Carrier body rotates with ring gear
    if 'carrier' not in hidden:
        cylinder(s, (0, 0, 0), 0.80, 0.52, (158, 148, 136), 'x', n=20)
        # Carrier arms to pinion positions
        for arm_phi in (cphi, cphi + math.pi):
            ax = 0.0
            ay = PIN_Y
            az_arm = (SIDE_R + PIN_R) * math.sin(arm_phi)
            ay_arm = (SIDE_R + PIN_R) * math.cos(arm_phi)
            s.beam((0, 0, 0), (0, ay_arm, az_arm), 0.08, (146, 136, 124))

    # Two pinion gears on carrier cross-shaft
    if 'pinions' not in hidden:
        for arm_phi in (cphi, cphi + math.pi):
            py = (SIDE_R + PIN_R) * math.cos(arm_phi)
            pz = (SIDE_R + PIN_R) * math.sin(arm_phi)
            # Pinion in its own plane
            s.gear((0, py, pz), PIN_R, 12, pspin + arm_phi, (108, 118, 132))

    # Left axle shaft and side gear
    if 'left_axle' not in hidden:
        cylinder(s, (-SHAFT_L / 2, 0, 0), 0.18, SHAFT_L, (172, 162, 152), 'x', n=20)
        s.gear((0, 0, 0), SIDE_R, 16, aL, (128, 140, 158))

    # Right axle shaft and side gear (opposite direction)
    if 'right_axle' not in hidden:
        cylinder(s, (SHAFT_L / 2, 0, 0), 0.18, SHAFT_L, (172, 162, 152), 'x', n=20)
        s.gear((0, 0, 0), SIDE_R, 16, -aR, (140, 128, 118))

    # Wheel hubs at axle ends
    if 'hubs' not in hidden:
        for side, color in ((-1, (100, 110, 124)), (1, (110, 100, 112))):
            cx = side * (SHAFT_L / 2 + 0.05)
            cylinder(s, (cx, 0, 0), 0.42, 0.26, color, 'x', n=24)
            # Lug bolts
            for lug in range(5):
                la = aL if side < 0 else aR
                lug_phi = la + lug * 2 * math.pi / 5
                lx = cx + side * 0.14
                lz = 0.30 * math.cos(lug_phi)
                ly = 0.30 * math.sin(lug_phi)
                cylinder(s, (lx, ly, lz), 0.05, 0.14, (80, 80, 88), 'x', n=10)

    # Speed indicators (coloured discs at axle ends during corner beat)
    if p['diff'] > 0.05 and 'speed_discs' not in hidden:
        d = p['diff']
        fast_c = tuple(int(52 + 148 * min(1, aR / (aL + 0.01))) for _ in range(3))
        slow_c = tuple(int(52 + 148 * min(1, aL / (aR + 0.01))) for _ in range(3))
        cylinder(s, (-SHAFT_L / 2 - 0.40, 0, 0), 0.48 * d, 0.04, (52, 196, 92), 'x', n=20)
        cylinder(s, ( SHAFT_L / 2 + 0.40, 0, 0), 0.48 * d, 0.04, (220, 148, 52), 'x', n=20)

    return p
