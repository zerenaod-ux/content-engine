"""Geary Town scene compiler (2026-12-26): script timeline + stage words -> the 3D scene. Runs inside Blender.
PUBLIC once sent to the render: no key, email, name or computer path in here, ever.

An episode's own scene file is three lines:
    import geary_compile
    geary_compile.run(__file__)
run() reads timeline.json (TIMELINE) and <episode>.stage.json beside the scene file, lets geary_plan.Plan work out where
everyone is at every moment (plain Python, checked offline by tests/kids_dry_run.py), builds the town, the props of the
place and the friends, and renders. Everything is a function of time, so any frame range renders on its own.
The stage language is described at the top of geary_plan.py; the props and places are in geary_props.py."""
import bpy  # noqa: F401
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geary_common as G  # noqa: E402
import geary_stage as S  # noqa: E402
import geary_plan as Q  # noqa: E402


class Sign:
    """A chunky word with a white edge behind it, so it reads on any background. Pops up and faces the camera."""
    def __init__(self, name, text, col, size):
        self.f = G.text3d(name, text, G.toy(name + 'm', col, .3, .6), size=size, depth=.12)
        self.b = G.text3d(name + '_edge', text, G.mat(name + 'e', (1, 1, 1), .4, emit=.25), size=size, depth=.04)
        try: self.b.data.offset = .045 * size / .62
        except Exception: pass
        for o in (self.f, self.b):                           # a floating word throws no shadow (on the local preview of count2 the numbers
            try: o.visible_shadow = False                    # left a dark blob on the tree trunk behind them, 2026-12-26)
            except Exception: pass
        self.f.scale = self.b.scale = (0, 0, 0)

    def show(self, s, where, camp):
        d = Vector((where[0] - camp.x, where[1] - camp.y, 0.)); d = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
        for o, back in ((self.f, 0.), (self.b, .07)):
            o.location = (where[0] + d.x * back, where[1] + d.y * back, where[2]); o.scale = (s, s, s); S.face_cam(o, camp)


def _aim(pivot, d, length):
    """Turn an arm (it hangs straight down from its shoulder) to point along d, and stretch it to length (a robot arm can)."""
    n = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.; dx, dy, dz = d[0] / n, d[1] / n, d[2] / n
    pivot.rotation_euler = (math.acos(max(-1., min(1., -dz))), 0, math.atan2(-dx, dy)); k = length / .42; pivot.scale = (k, k, k)


class Scene:
    def __init__(self, tl, stage):
        self.tl = tl; self.plan = Q.Plan(tl, stage)
        if self.plan.problems: raise SystemExit('STAGE PROBLEMS:\n  ' + '\n  '.join(self.plan.problems))
        self.sc = None

    def build(self, sc):
        self.sc = sc; G.world(sc); G.town(); S.street(); S.hide(self.plan.place['hide'])
        for p in self.plan.props.values(): p.build(G)
        self.cast = {}
        for who in self.plan.tracks: self.cast[who] = {'geary': G.Geary, 'bea': G.Bea, 'dot': S.Dot}[who]()
        self.signs = {}
        for key, text, p, s, size in self.plan.word_states(0., {w: self.plan.actor(w, 0.) for w in self.plan.tracks}):
            col = Q.WORD_COLS[int(key[1:]) % len(Q.WORD_COLS)]; self.signs[key] = Sign(key, text, col, size)
        self.conf = S.Confetti(90) if self.plan.confetti is not None else None
        self.cam, self.tgt = G.camera(sc, fstop=11.)
        return self

    def update(self, t):
        st = self.plan.state(t); tl = self.tl; camp = Vector(st['cam'])
        for k, (who, o) in enumerate(self.cast.items()):
            a = st['actors'][who]; pt = self.plan.beat_at(t)['start'] if a['still'] else t
            mouth = G.mouth_at(tl, who, t); blink = max(a['eyes'], 0. if a['still'] else G.blink_at(t, 1 + 3 * k))
            pos = Vector((a['x'], a['y'])); up = a['z'] + a['hop']
            if who == 'geary':
                o.pose(pt, pos, a['yaw'], a['dist'], mouth, blink, wave=a['wave'], hop=up)
                for s, pv in zip((-1, 1), o.arms):
                    if a['eyes'] > .02:      # hands over the eyes: each arm reaches to just in front of its eye
                        e = Q.ss(a['eyes']); tgt = (s * .15 - s * .5, -.78 + .05, .86 - .72)
                        d = (tgt[0] * e, tgt[1] * e, tgt[2] * e - .42 * (1 - e)); _aim(pv, d, .42 + (math.sqrt(sum(v * v for v in tgt)) - .42) * e)
                    else: pv.scale = (1, 1, 1)
            elif who == 'dot':
                o.pose(pt, pos, a['yaw'], mouth, blink, hop=up, still=a['still'])
                o.blade.location.z += .72 * a['eyes']          # Dot covers his eyes with his blade
            else:
                o.pose(pt, pos, a['yaw'], a['dist'], mouth, blink, hop=up)
                o.root.location.z = up                         # Bea.pose keeps her on the ground; a hop or a lift goes here
            o.root.rotation_euler = (a['pitch'] if who != 'bea' else 0., 0., a['yaw'])
        for key, text, p, s, size in st['words']: self.signs[key].show(s, p, camp)
        for n, pa in st['props'].items():
            pr = self.plan.props[n]
            if hasattr(pr, 'pose'): pr.pose(t, pa['wiggle'], pa['show'])
        if self.conf:
            c0 = [self.plan.actor(w, st['confetti']) for w in self.plan.tracks]
            self.conf.pose(t, st['confetti'], self.tl['seconds'] + 1, (sum(a['x'] for a in c0) / len(c0), sum(a['y'] for a in c0) / len(c0)))
        self.cam.location = camp; self.tgt.location = Vector(st['look']); self.cam.data.lens = st['lens']


LAST = None


def run(scene_file):
    """Build and render the episode whose scene file calls this. The stage data is <episode>.stage.json beside it."""
    global LAST
    sc, tl = G.setup()
    stage = Q.load_stage(os.path.splitext(os.path.abspath(scene_file))[0] + '.stage.json')
    LAST = Scene(tl, stage).build(sc)
    G.render(sc, tl, LAST.update)
    return LAST
