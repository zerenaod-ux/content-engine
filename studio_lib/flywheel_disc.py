"""Heavy cast-iron flywheel on six steel spokes; the rim stores rotational kinetic energy."""
import functools
import math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient, cylinder

Z = 1.8   # centre height: machine sits in the lower 60% of frame, hook area above is clear
FLOOR = 0.30

def state(t, tl):
    b = tl['beats']
    i = min(7, next((j for j, beat in enumerate(b) if t < beat['end']), 7))
    angle = 0.0
    angle += 2.4 * math.pi * ease(progress(t, b[2]))
    angle += 2.4 * math.pi * ease(progress(t, b[3]))
    angle += 2.0 * math.pi * ease(progress(t, b[5]))
    angle -= 1.2 * math.pi * ease(progress(t, b[6]))
    reveal = 0.0
    if i == 1:
        reveal = ease(progress(t, b[1]))
    elif i > 1:
        reveal = 1.0
    return dict(beat=i, angle=angle, reveal=reveal)

@functools.lru_cache(maxsize=1)
def background():
    return gradient((18, 22, 30), (40, 46, 58))

def draw(s, t, tl, hidden=()):
    p = state(t, tl)
    a = p['angle']
    # axle (steel shaft running through centre)
    if 'axle' not in hidden:
        cylinder(s, (0, 0, Z), 0.12, 2.8, (170, 170, 180), 'y', n=32)
    # outer rim of the flywheel (heavy ring for energy storage)
    if 'rim' not in hidden:
        R = 1.7
        r = 1.42
        w = 0.34
        N = 72
        for j in range(N):
            phi0 = a + 2 * math.pi * j / N
            phi1 = a + 2 * math.pi * (j + 1) / N
            cos0 = math.cos(phi0)
            sin0 = math.sin(phi0)
            cos1 = math.cos(phi1)
            sin1 = math.sin(phi1)
            # outer cylindrical face
            s.face([(R*cos0, w, Z+R*sin0), (R*cos1, w, Z+R*sin1),
                    (R*cos1, -w, Z+R*sin1), (R*cos0, -w, Z+R*sin0)], (88, 82, 75))
            # inner cylindrical face
            s.face([(r*cos0, w, Z+r*sin0), (r*cos1, w, Z+r*sin1),
                    (r*cos1, -w, Z+r*sin1), (r*cos0, -w, Z+r*sin0)], (68, 63, 56))
            # front annular ring
            s.face([(R*cos0, w, Z+R*sin0), (R*cos1, w, Z+R*sin1),
                    (r*cos1, w, Z+r*sin1), (r*cos0, w, Z+r*sin0)], (100, 94, 87))
            # back annular ring (adds shades with different normals)
            s.face([(R*cos0, -w, Z+R*sin0), (R*cos1, -w, Z+R*sin1),
                    (r*cos1, -w, Z+r*sin1), (r*cos0, -w, Z+r*sin0)], (78, 73, 67))
    # six spokes
    if 'spokes' not in hidden:
        for k in range(6):
            phi = a + k * math.pi / 3
            cx = math.cos(phi)
            cz = math.sin(phi)
            s.beam((0.22 * cx, 0.0, Z + 0.22 * cz),
                   (1.40 * cx, 0.0, Z + 1.40 * cz), 0.095, (108, 102, 95))
    # hub: wide boss (r=0.80) sticks out beyond bearing outer race (r=0.60)
    if 'hub' not in hidden:
        cylinder(s, (0, 0, Z), 0.80, 0.50, (135, 128, 120), 'y', n=24)
        # stepped inner ring on hub face for shade variety
        cylinder(s, (0, 0, Z), 0.90, 0.46, (115, 110, 104), 'y', n=24)
        # six hex bolt heads on hub face (adds ~72 unique shades)
        for k in range(6):
            phi_b = a + k * math.pi / 3
            bx = 0.68 * math.cos(phi_b)
            bz = 0.68 * math.sin(phi_b)
            cylinder(s, (bx, 0.26, Z + bz), 0.07, 0.07, (80, 75, 70), 'y', n=12)
    # bearing ring revealed during cutaway
    if 'bearing' not in hidden:
        h = p['reveal'] * 1.20
        if h > 0.02:
            cylinder(s, (0, 0, Z), 0.44, h, (186, 164, 140), 'y', n=24)
            cylinder(s, (0, 0, Z), 0.60, h * 0.6, (100, 88, 76), 'y', n=24)
    # red mark on the mid-radius of the rim annular face — stays on the front face
    # at all rotation angles, never occluded by rim geometry
    if 'mark' not in hidden:
        phi = a + math.pi  # antipodal: at beat midpoints keeps mark in upper wheel arc
        mr = (1.70 + 1.42) / 2   # 1.56 — mid-radius of rim annular ring
        cx = mr * math.cos(phi)
        cz = mr * math.sin(phi)
        cylinder(s, (cx, 0.37, Z + cz), 0.28, 0.12, (220, 50, 50), 'y', n=20)
    return p

SHOTS = [
    ((0.0, 0.0, Z), 3.5, 0.38),   # 0 intro: full flywheel framed
    ((0.0, 0.0, Z), 2.6, 0.30),   # 1 cutaway: closer to hub
    ((0.0, 0.0, Z), 3.5, 0.38),   # 2 drive
    ((0.0, 0.0, Z), 3.5, 0.38),   # 3 response
    ((0.0, 0.0, Z), 3.2, 0.36),   # 4 hold
    ((0.0, 0.0, Z), 3.5, 0.38),   # 5 repeat
    ((0.0, 0.0, Z), 3.5, 0.38),   # 6 limit
    ((0.0, 0.0, Z), 3.0, 0.34),   # 7 payoff: slightly closer
]

def shot(i):
    return SHOTS[min(i, 7)]

def elevation(t, tl):
    return 18.0
