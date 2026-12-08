"""Watt centrifugal governor: spinning fly-balls on hinged arms lift a collar that throttles the engine."""
import math
import numpy as np
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import cylinder, sphere, background as gradient

FLOOR = 0.30
GROUND = (216, 206, 192)
DARK = False

# Geometry constants
SHAFT_Z_BOT = 0.55
SHAFT_Z_TOP = 5.0
PIVOT_Z = 4.0        # hinge point on shaft
SHAFT_X = 0.0
ARM_LENGTH = 1.80    # from pivot to ball centre
LINK_LENGTH = 1.50   # lower link length
BALL_R = 0.32
COLLAR_Z0 = 2.80     # collar resting z
MAX_ANGLE = math.radians(68)  # max arm spread angle from vertical

def arm_state(speed):
    """Arm angle from vertical as a function of normalised speed 0-1."""
    return MAX_ANGLE * ease(speed)

def collar_z(angle):
    """Collar z rises as arms spread."""
    return COLLAR_Z0 + 0.85 * math.sin(angle)

def ball_pos(phi, angle):
    """3D position of one ball given orbit angle phi and arm spread angle."""
    r_flat = ARM_LENGTH * math.sin(angle)
    z_ball = PIVOT_Z - ARM_LENGTH * math.cos(angle)
    return (r_flat * math.cos(phi), r_flat * math.sin(phi), z_ball)

def link_mid(phi, angle):
    """Midpoint of lower link for drawing."""
    bx, by, bz = ball_pos(phi, angle)
    cz = collar_z(angle)
    return (bx * 0.5, by * 0.5, (bz + cz) * 0.5)

def state(t, tl):
    beats = tl['beats']
    i = min(7, next((j for j, b in enumerate(beats) if t < b['end']), 7))
    if i < 2:
        speed = 0.0
    elif i == 2:
        speed = 0.55 * ease(progress(t, beats[2]))
    elif i == 3:
        speed = 0.55 + 0.45 * ease(progress(t, beats[3]))
    elif i < 5:
        speed = 1.0
    elif i == 5:
        speed = 1.0 - 0.5 * ease(progress(t, beats[5]))
    elif i == 6:
        speed = 0.5 + 0.5 * ease(progress(t, beats[6]))
    else:
        speed = 1.0
    angle = arm_state(speed)
    cz = collar_z(angle)
    phi = t * 2.8    # orbit angle (continuous rotation)
    cut = ease(progress(t, beats[1])) * (1 - ease(progress(t, beats[7])))
    return dict(beat=i, speed=speed, angle=angle, phi=phi, collar_z=cz, cut=cut)

def background():
    return gradient((246, 237, 221), (218, 208, 192))

def draw(s, t, tl, hidden=()):
    p = state(t, tl)
    angle = p['angle']
    phi = p['phi']
    cz = p['collar_z']
    cut = p['cut']

    # Base and housing
    s.box((0, 0, 0.42), (3.4, 3.0, 0.28), (120, 112, 102))
    s.box((0, 0, 0.60), (1.6, 1.4, 0.40), (138, 128, 116))
    cylinder(s, (0, 0, 0.75), 0.52, 0.30, (108, 100, 92), 'z', n=20)

    # Central shaft
    if 'shaft' not in hidden:
        cylinder(s, (0, 0, (SHAFT_Z_BOT + SHAFT_Z_TOP) / 2), 0.09,
                 SHAFT_Z_TOP - SHAFT_Z_BOT, (162, 174, 182), 'z', n=28)
        # Drive bevel gear at base
        s.gear((0, 0, 0.90), 0.44, 16, phi * 0.5, (196, 148, 72))

    # Pivot collar on shaft
    cylinder(s, (0, 0, PIVOT_Z), 0.22, 0.25, (178, 165, 148), 'z', n=20)

    # Two fly-arms, balls and lower links (symmetric at phi and phi+pi)
    for k, arm_phi in enumerate((phi, phi + math.pi)):
        cp, sp = math.cos(arm_phi), math.sin(arm_phi)
        # Hinge block on shaft
        hinge = (0.09 * cp, 0.09 * sp, PIVOT_Z)
        # Ball position
        bx, by, bz = ball_pos(arm_phi, angle)
        # Arm beam from pivot to ball
        if 'arms' not in hidden:
            s.beam(hinge, (bx, by, bz), 0.055, (148, 138, 124))
        # Fly-ball
        if 'balls' not in hidden:
            sphere(s, (bx, by, bz), BALL_R,
                   (88, 102, 112) if k == 0 else (96, 108, 118), n=20, bands=10)
        # Lower link from ball down to collar point
        collar_pt = (0.14 * cp, 0.14 * sp, cz)
        if 'links' not in hidden:
            # Rough midpoint handle — beam from ball to collar
            s.beam((bx * 0.55, by * 0.55, bz * 0.72 + cz * 0.28),
                   collar_pt, 0.045, (165, 155, 140))
            s.beam((bx, by, bz), (bx * 0.55, by * 0.55, bz * 0.72 + cz * 0.28),
                   0.045, (165, 155, 140))

    # Sliding collar on shaft
    if 'collar' not in hidden:
        cylinder(s, (0, 0, cz), 0.28, 0.32, (194, 182, 162), 'z', n=28)
        # Collar flange
        cylinder(s, (0, 0, cz + 0.18), 0.44, 0.08, (178, 168, 150), 'z', n=28)

    # Throttle valve lever connected to collar
    if 'valve' not in hidden:
        valve_z = cz - 0.08
        s.beam((-0.44, 0, valve_z), (-1.55, 0, valve_z + 0.12 - 0.28 * math.sin(angle)), 0.05, (142, 132, 122))
        # Valve disc
        cylinder(s, (-1.80, 0, valve_z + 0.18 - 0.28 * math.sin(angle)),
                 0.38, 0.08, (104, 118, 128), 'x', n=20)
        # Pipe sections
        cylinder(s, (-2.30, 0, valve_z + 0.20 - 0.28 * math.sin(angle)),
                 0.42, 0.90, (120, 132, 140), 'x', n=20)
        cylinder(s, (-1.30, 0, valve_z + 0.16 - 0.28 * math.sin(angle)),
                 0.42, 0.90, (120, 132, 140), 'x', n=20)

    # Speed indicator label disc
    if cut > 0.05 and 'gauge' not in hidden:
        cylinder(s, (1.60, 0, 2.60), 0.55, 0.06, (232, 220, 198), 'x', n=24)
        angle_shown = angle
        cylinder(s, (1.57, 0.46 * math.sin(angle_shown), 2.60 + 0.46 * math.cos(angle_shown)),
                 0.06, 0.12, (196, 72, 52), 'x', n=12)

    return p

SHOTS = [
    ((0.2, -0.5, 3.0), 1.4, 0.35),   # whole governor from side
    ((0.0, -0.6, 3.5), 1.8, 0.28),   # flyball arms and collar
    ((0.0, -0.5, 3.4), 2.2, 0.32),   # balls rising
    ((0.0, -0.4, 3.6), 2.8, 0.30),   # full speed, arms out
    ((0.0, -0.3, 2.8), 3.2, 0.26),   # collar high, valve restricted
    ((0.0, -0.5, 3.4), 2.4, 0.30),   # slowing, collar dropping
    ((-1.6, -0.4, 2.9), 2.6, 0.55),  # valve opening
    ((0.2, -0.5, 3.0), 1.4, 0.35),   # payoff: whole machine
]

def shot(i):
    return SHOTS[min(i, 7)]

def elevation(t, tl):
    return 7.0
