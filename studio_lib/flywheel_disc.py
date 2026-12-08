"""Heavy cast-iron flywheel on six steel spokes; the rim stores rotational kinetic energy."""
import functools
import math
from studio_lib.mesh import ease
from studio_lib.narration_timing import progress
from studio_lib.solid_parts import background as gradient, cylinder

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
        cylinder(s, (0, 0, 0), 0.14, 4.0, (170, 170, 180), 'y', n=24)
    # outer rim of the flywheel
    if 'rim' not in hidden:
        R = 2.5
        r = 2.1
        w = 0.40
        N = 60
        for j in range(N):
            phi0 = a + 2 * math.pi * j / N
            phi1 = a + 2 * math.pi * (j + 1) / N
            cos0 = math.cos(phi0)
            sin0 = math.sin(phi0)
            cos1 = math.cos(phi1)
            sin1 = math.sin(phi1)
            s.face([(R*cos0, w, R*sin0), (R*cos1, w, R*sin1),
                    (R*cos1, -w, R*sin1), (R*cos0, -w, R*sin0)], (88, 82, 75))
            s.face([(r*cos0, w, r*sin0), (r*cos1, w, r*sin1),
                    (r*cos1, -w, r*sin1), (r*cos0, -w, r*sin0)], (68, 63, 56))
            s.face([(R*cos0, w, R*sin0), (R*cos1, w, R*sin1),
                    (r*cos1, w, r*sin1), (r*cos0, w, r*sin0)], (100, 94, 87))
    # six spokes
    if 'spokes' not in hidden:
        for k in range(6):
            phi = a + k * math.pi / 3
            cx = math.cos(phi)
            cz = math.sin(phi)
            s.beam((0.20 * cx, 0.0, 0.20 * cz), (2.08 * cx, 0.0, 2.08 * cz),
                   0.095, (108, 102, 95))
    # hub at the centre
    if 'hub' not in hidden:
        cylinder(s, (0, 0, 0), 0.32, 0.82, (135, 128, 120), 'y', n=20)
    # bearing revealed during cutaway
    if 'bearing' not in hidden:
        h = p['reveal'] * 0.44
        if h > 0.01:
            cylinder(s, (0, 0, 0), 0.22, h, (160, 148, 136), 'y', n=16)
    # red reference mark on rim showing rotation
    if 'mark' not in hidden:
        phi = a
        cx = 2.52 * math.cos(phi)
        cz = 2.52 * math.sin(phi)
        cylinder(s, (cx, 0.42, cz), 0.075, 0.06, (220, 55, 55), 'y', n=16)
    return p

SHOTS = [
    ((0.0, 0.0, 0.0), 4.8, 0.44),
    ((0.0, 0.0, 0.0), 3.5, 0.36),
    ((0.0, 0.0, 0.0), 4.8, 0.44),
    ((0.0, 0.0, 0.0), 4.8, 0.44),
    ((0.0, 0.0, 0.0), 4.4, 0.42),
    ((0.0, 0.0, 0.0), 4.8, 0.44),
    ((0.0, 0.0, 0.0), 4.8, 0.44),
    ((0.0, 0.0, 0.0), 4.0, 0.38),
]

def shot(i):
    return SHOTS[min(i, 7)]

def elevation(t, tl):
    return 18.0
