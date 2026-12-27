"""Geary Town stage helpers (2026-12-26), shared by ep008 and later. PUBLIC once sent to the render (PRIVACY-RULES.md):
no key, email, name or Mac path in here, ever.

Why: until ep007 every episode carried its own copy of Dot, of the beat helpers and of the walk-to-a-spot code, about
330 lines an episode, all written by hand. The owner asked on 2026-12-26 for three 8 minute episodes at once, so the
parts every episode needs live here once: beat lookup, actors that travel from spot to spot by beat, hops, words that
pop up facing the camera, confetti, Dot the bulldozer, and small props (traffic light, ducks, stars).
Everything is still a function of time, so any frame range renders on its own (geary_common rule)."""
import bpy, math
from mathutils import Vector

import geary_common as G
from geary_common import ss


def span_in(t, a, b): return max(0., min(1., (t - a) / max(b - a, 1e-6)))


class Beats:
    """The timeline's beats by action name. T('go1', .5) = the middle of beat go1."""
    def __init__(self, tl):
        self.tl = tl; self.list = tl['beats']; self.B = {b['action']: b for b in self.list}
        self.order = {b['action']: i for i, b in enumerate(self.list)}

    def at(self, t):
        cur = self.list[0]
        for b in self.list:
            if b['start'] <= t: cur = b
            else: break
        return cur

    def T(self, a, f=0.): b = self.B[a]; return b['start'] + (b['end'] - b['start']) * f
    def u(self, t): b = self.at(t); return span_in(t, b['start'], b['end'])
    def has(self, a): return a in self.B
    def since(self, a, t): return t - self.B[a]['start'] if a in self.B else -1e9

    def held(self, cues, default=None):
        """cues {action: value}: the value of the latest cue at or before each beat (a cue holds until the next one)."""
        out = {}; cur = default
        for b in self.list:
            if b['action'] in cues: cur = cues[b['action']]
            out[b['action']] = cur
        return out


class Mover:
    """An actor that travels to a new spot when a cued beat starts, eased, and stands there until the next cue.
    spots {action: (x, y)} or {action: ((x, y), seconds)} to fix how long the trip takes."""
    def __init__(self, beats, spots, start, pace=3.2):
        self.start = Vector(start); self.keys = []; p = Vector(start)
        for b in beats.list:
            v = spots.get(b['action'])
            if v is None: continue
            dur = None
            if isinstance(v[0], (tuple, list, Vector)): v, dur = v
            q = Vector(v); d = (q - p).length
            if d < 1e-4: continue
            if dur is None: dur = min(max(.5, d / pace), max(.5, (b['end'] - b['start']) * .92))
            self.keys.append((b['start'] + .05, b['start'] + .05 + dur, p.copy(), q)); p = q

    def at(self, t):
        """(position, distance travelled so far, moving 0..1, heading or None)."""
        pos = self.start; dist = 0.; moving = 0.; yaw = None
        for t0, t1, p0, p1 in self.keys:
            d = (p1 - p0).length
            if t >= t1: pos = p1; dist += d; continue
            if t >= t0:
                u = (t - t0) / (t1 - t0); e = ss(u); pos = p0.lerp(p1, e); dist += d * e
                moving = math.sin(u * math.pi); dd = p1 - p0; yaw = math.atan2(dd.y, dd.x)
            break
        return pos, dist, moving, yaw


def hop_at(beats, t, cues, height=.2):
    """cues {action: n hops}: a row of hops over the spoken part of that beat."""
    b = beats.at(t); n = cues.get(b['action'])
    if not n: return 0.
    u = span_in(t, b['start'] + .05, b.get('voice_end', b['end']) + .5)
    return height * abs(math.sin(u * math.pi * n)) if 0 < u < 1 else 0.


def face_cam(o, camp):
    o.rotation_euler = (math.radians(90), 0, math.atan2(camp.y - o.location.y, camp.x - o.location.x) + math.pi / 2)


class Word:
    """A chunky 3D word that pops up (scale 0 to 1) and always faces the camera."""
    def __init__(self, name, text, col, size=.6):
        self.o = G.text3d(name, text, G.toy(name + 'm', col, .3, .6), size=size, depth=.12); self.o.scale = (0, 0, 0)

    def show(self, on, where, camp, wobble=0.):
        s = max(0., on) * (1 + wobble)
        self.o.location = where; self.o.scale = (s, s, s); face_cam(self.o, camp)


class Confetti:
    def __init__(self, n=80):
        cols = [G.ORANGE, G.SKY, G.SUN, G.GRASS, (1, .5, .7), (.7, .5, 1)]
        self.bits = [G.box(f'conf{k}', (0, 0, -5), (.12, .04, .12), G.toy(f'cf{k % 6}', cols[k % 6], .4), .01, 0) for k in range(n)]

    def pose(self, t, t0, t1, centre):
        for k, o in enumerate(self.bits):
            if t < t0 or t > t1: o.location = (0, 0, -5); continue
            u = t - t0; ang = k * 2.39996; rr = 1.0 + (k % 9) * .6
            o.location = (centre[0] + rr * math.cos(ang), centre[1] + rr * math.sin(ang) * .8, max(.03, 6.5 + (k % 5) * .6 - u * (1.1 + (k % 3) * .25)))
            o.rotation_euler = (u * (2 + k % 4), u * (3 + k % 3), k)


class Dot:
    """Small green bulldozer (same as ep007). His face is on the cab front (-y), so yaw 0 looks at the street camera."""
    def __init__(self):
        GR = G.toy('dotgreen', (.5, .88, .25), .32, .5); N = G.toy('dotnavy', G.NAVY, .4); W = G.mat('dotwhite', (1, 1, 1), .25, coat=.6)
        Y = G.toy('dotblade', G.SUN, .35, .5)
        self.root = bpy.data.objects.new('dot_root', None); bpy.context.scene.collection.objects.link(self.root)
        def add(o): G.parent_keep(o, self.root); return o
        for s in (-1, 1): add(G.box(f'dot_track{s}', (s * .38, 0, .17), (.18, .78, .3), N, .08, 2))
        add(G.box('dot_body', (0, .05, .5), (.62, .7, .4), GR, .1, 2))
        add(G.box('dot_cab', (0, .12, .9), (.52, .5, .5), GR, .12, 2))
        add(G.box('dot_roof', (0, .12, 1.18), (.58, .56, .06), N, .02, 0))
        self.blade = add(G.box('dot_blade', (0, -.5, .26), (.86, .08, .34), Y, .03, 1))
        for s in (-1, 1): add(G.box(f'dot_arm{s}', (s * .3, -.28, .3), (.06, .4, .06), N, .02, 0))
        self.lids = []
        for s in (-1, 1):
            e = add(G.ball(f'dot_eye{s}', W)); e.scale = (.09, .04, .1); e.location = (s * .12, -.14, .97)
            p = add(G.ball(f'dot_pupil{s}', N)); p.scale = (.045, .02, .052); p.location = (s * .12, -.178, .96)
            h = add(G.ball(f'dot_shine{s}', G.mat('dotshine', (1, 1, 1), .1, emit=2.))); h.scale = (.014, .008, .014); h.location = (s * .12 + .02, -.195, .99)
            c = add(G.ball(f'dot_cheek{s}', G.mat(f'dotcheek{s}', (1, .45, .55), .5, emit=.3))); c.scale = (.05, .02, .03); c.location = (s * .2, -.14, .82)
            l = add(G.ball(f'dot_lid{s}', GR)); l.scale = (.1, .045, .02); l.location = (s * .12, -.15, 1.06); self.lids.append(l)
        self.mouth = add(G.ball('dot_mouth', G.toy('dotmouth', (.3, .05, .1), .5, .1))); self.mouth.scale = (.045, .02, .01); self.mouth.location = (0, -.16, .8)
        self.smile = G.smile_curve('dot_smile', (0, -.168, .8), .06, N); G.parent_keep(self.smile, self.root)
        self.light = add(G.ball('dot_light', G.mat('dotlight', (1, .6, .2), .3, emit=1.2))); self.light.scale = (.06, .06, .06); self.light.location = (0, .12, 1.26)

    def pose(self, t, pos, yaw, mouth, blink, hop=0., still=False):
        self.root.location = (pos.x, pos.y, (0. if still else .015 * math.sin(t * 6)) + hop); self.root.rotation_euler = (0, 0, yaw)
        self.mouth.scale = (.04 + .03 * mouth, .02, .004 + .05 * mouth); self.mouth.hide_render = mouth < .04; self.smile.hide_render = mouth >= .04
        for l in self.lids: l.location.z = 1.02 - .05 * blink; l.scale.z = .02 + .08 * blink; l.hide_render = blink < .05
        self.blade.location.z = .26 + (0. if still else .03 * math.sin(t * 4))


class TrafficLight:
    """A tall toy traffic light: pole, dark box, three big lamps (red on top). set('red' | 'yellow' | 'green' | 'off' | 'all')."""
    COL = {'red': (1., .08, .06), 'yellow': (1., .78, .05), 'green': (.08, .9, .2)}

    def __init__(self, x, y, h=3.0):
        N = G.toy('tl_box', (.07, .08, .1), .45, .3); P = G.toy('tl_pole', G.CREAM, .5)
        self.x, self.y, self.h = x, y, h
        G.cyl('tl_pole', (x, y, h / 2 - .4), .11, h - .8, P); G.cyl('tl_foot', (x, y, .08), .42, .16, P)
        G.box('tl_body', (x, y, h + .45), (.86, .5, 2.3), N, .14, 2)
        self.lit, self.dim, self.z = {}, {}, {}
        for k, name in enumerate(('red', 'yellow', 'green')):
            c = self.COL[name]; z = h + 1.17 - k * .72; self.z[name] = z
            d = G.ball(f'tl_dim_{name}', G.toy(f'tl_dimm_{name}', tuple(v * .16 for v in c), .5, .2)); d.location = (x, y - .24, z); d.scale = (.29, .1, .29)
            l = G.ball(f'tl_lit_{name}', G.mat(f'tl_litm_{name}', c, .2, coat=.6, emit=3.2)); l.location = (x, y - .25, z); l.scale = (0, 0, 0)
            G.box(f'tl_hood_{name}', (x, y - .3, z + .3), (.66, .26, .05), N, .02, 0)
            self.lit[name], self.dim[name] = l, d

    def set(self, state, t=0.):
        for name in ('red', 'yellow', 'green'):
            on = state in (name, 'all'); pulse = 1 + .05 * math.sin(t * 6)
            self.lit[name].scale = (.31 * pulse, .12, .31 * pulse) if on else (0, 0, 0)

    def lamp(self, name): return Vector((self.x, self.y - .3, self.z[name]))


class Duck:
    """A tiny yellow duck: body, head, orange beak, two eyes. Waddles (rocks side to side) when it walks."""
    def __init__(self, k, size=1.):
        Y = G.toy('duck', (1., .86, .12), .4, .4); O = G.toy('duckbeak', (1., .5, .08), .4, .3); N = G.toy('duckeye', G.NAVY, .3, .3)
        self.root = bpy.data.objects.new(f'duck{k}', None); bpy.context.scene.collection.objects.link(self.root); self.size = size; self.k = k
        def add(o): G.parent_keep(o, self.root); return o
        b = add(G.ball(f'duck{k}_body', Y)); b.scale = (.2, .16, .15); b.location = (0, 0, .17)
        tl_ = add(G.ball(f'duck{k}_tail', Y)); tl_.scale = (.07, .06, .07); tl_.location = (-.19, 0, .25)
        h = add(G.ball(f'duck{k}_head', Y)); h.scale = (.12, .12, .12); h.location = (.14, 0, .36)
        bk = add(G.ball(f'duck{k}_beak', O)); bk.scale = (.07, .06, .03); bk.location = (.26, 0, .34)
        for s in (-1, 1):
            e = add(G.ball(f'duck{k}_eye{s}', N)); e.scale = (.022, .022, .026); e.location = (.2, s * .085, .4)
            f = add(G.ball(f'duck{k}_foot{s}', O)); f.scale = (.06, .04, .015); f.location = (.02, s * .07, .02)
        self.root.scale = (0, 0, 0)

    def pose(self, t, pos, yaw, walking, hop=0., show=1.):
        rock = .22 * math.sin(t * 11 + self.k * 1.7) * walking
        self.root.location = (pos.x, pos.y, hop); self.root.rotation_euler = (rock, 0, yaw)
        s = self.size * show; self.root.scale = (s, s, s)


class Star:
    """A fat gold star (two crossed, squashed cones would read as a blob, so it is a 5 point prism) that spins slowly."""
    def __init__(self, k):
        m = G.mat(f'star{k}', (1., .8, .1), .25, coat=.8, emit=.35)
        verts, faces = [], []
        for d, z in ((0, -.06), (1, .06)):
            for i in range(10):
                a = math.pi / 2 + i * math.pi / 5; r = .34 if i % 2 == 0 else .15
                verts.append((r * math.cos(a), z, r * math.sin(a)))
        faces.append(tuple(range(9, -1, -1))); faces.append(tuple(range(10, 20)))
        for i in range(10): j = (i + 1) % 10; faces.append((i, j, 10 + j, 10 + i))
        me = bpy.data.meshes.new(f'star{k}'); me.from_pydata(verts, [], faces); me.update()
        self.o = bpy.data.objects.new(f'star{k}', me); bpy.context.scene.collection.objects.link(self.o); self.o.data.materials.append(m)
        self.o.scale = (0, 0, 0)

    def pose(self, t, where, on, camp):
        s = max(0., on) * (1 + .08 * math.sin(t * 5)); self.o.location = where; self.o.scale = (s, s, s)
        self.o.rotation_euler = (0, 0, math.atan2(camp.y - where[1], camp.x - where[0]) + math.pi / 2 + .5 * math.sin(t * 1.5))


def street(extra=40):
    """Road and walk run far past the town both ways, so no world edge is ever in shot (ep005 onward)."""
    rm = bpy.data.objects['road'].data.materials[0]; lm = bpy.data.objects['dash0'].data.materials[0]; wm = bpy.data.objects['walk'].data.materials[0]
    for nm, x0 in (('w', -extra), ('e', extra)):
        G.box(f'road_{nm}', (x0, -3, .01), (40, 2.6, .04), rm, .01, 0); G.box(f'walk_{nm}', (x0, -1.45, .04), (40, .5, .08), wm, .02, 0)
    for x in list(range(-57, -19, 3)) + list(range(21, 60, 3)): G.box(f'dashx{x}', (x, -3, .035), (1.3, .14, .02), lm, .01, 0)


def hide(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o: o.hide_render = True
