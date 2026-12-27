"""Geary Town prop library (2026-12-26): hiding places and set pieces the scene compiler (geary_compile.py) builds from.
PUBLIC once sent to the render: no key, email, name or computer path in here, ever.

Every prop is two things in one class:
  * its MEASURES, plain numbers with no Blender in them: where it stands, its footprint (what nobody may drive through),
    its solids (what hides things from the camera), the box the camera frames, where its word floats, and the hiding spot
    worked out from the size of whoever hides there (hide()). The planner (geary_plan.py) and the offline dry run use
    only these, so a scene can be checked without Blender.
  * build(G): the Blender objects, made from the same numbers, so the picture and the checks cannot drift apart.

Hiding: prop.hide(how, actor, toward_x) returns a dict
  spot (x, y)     where the hider's middle is while hidden          yaw     which way the hider turns (None = to the viewer)
  fits True/False can this friend really hide here (a bus behind a tiny bush cannot)
  entry [(x, y)]  points to roll through on the way in              jump    True = the last step is a hop over a wall
  peek (dx, dy, lift)   how far the hider leans out to show a bit more
  out (x, y)      where the hider stands once found                 exit [(x, y)]  points to roll through on the way out
Measures are metres; x runs left to right, y runs away from the viewer, z is up."""
import math

PEEK_SHARE = .42      # a hidden friend shows about four tenths of its width past the edge, seen from straight in front: for Dot that is the end of
                      # his blade, one track and ONE EYE (at 0.3 only the blade end and a track showed, too little for a toddler; local preview
                      # Dec 26). Less shows when the camera stands
                      # nearer the middle of the stage: the planner lets the hider peek out on the side AWAY from the middle), so a child can find it


class Prop:
    kind = 'prop'; hows = ()

    def __init__(self, name, x, y): self.name, self.x, self.y = name, float(x), float(y)
    hw = hd = top = 1.            # half width (x), half depth (y), height
    round = False                 # round footprint (radius hw) or a rectangle

    def foot(self):
        return ('circle', self.x, self.y, self.hw) if self.round else ('rect', self.x - self.hw, self.y - self.hd, self.x + self.hw, self.y + self.hd)

    def solids(self): return [('box', (self.x - self.hw, self.y - self.hd, 0.), (self.x + self.hw, self.y + self.hd, self.top))]
    def focus(self): return (self.x - self.hw, self.y - self.hd, 0., self.x + self.hw, self.y + self.hd, self.top)
    def word_at(self): return (self.x, self.y - self.hd, self.top + .6)
    def height(self, x, y): return 0.
    def look_spot(self, actor, side): return (self.x - side * (self.hw + actor['r'] + .55), self.y - self.hd - actor['r'] - .25)
    def front(self, actor): return (self.x, self.y - self.hd - actor['r'] - .45)

    def hide(self, how, actor, toward_x=0.):
        if how not in self.hows: raise ValueError('nobody can hide %s the %s (it offers: %s)' % (how.replace('_', ' '), self.name, ', '.join(self.hows) or 'nothing'))
        return getattr(self, '_' + how)(actor, toward_x)

    def _behind(self, a, toward_x):
        side = 1. if toward_x >= self.x else -1.
        if a.get('long'):                                   # a long friend (the bus)
            if a['hw'] <= self.hw + .1 and a['h'] <= self.top + .2:   # side on, nose just past the edge nearest the middle of the stage
                peek = 1.0; x = self.x + side * (self.hw + peek - a['hw']); y = self.y + self.hd + a['hd'] + .3
                return dict(spot=(x, y), yaw=0. if side > 0 else math.pi, fits=True, entry=[(x - side * (a['hw'] + 1.), y)], jump=False,
                            peek=(side * 1.1, 0., 0.), out=(x + side * 2.4, y), exit=[(x + side * 2.4, y)])
            y = self.y + self.hd + .2 + a['hw']             # too big: nose to the viewer, the prop only hides the grille
            return dict(spot=(self.x, y), yaw=-math.pi / 2, fits=False, entry=[(self.x, y + 1.5)], jump=False, peek=(0., 0., 0.), out=(self.x, y + .8),
                        exit=[(self.x, y + 1.5)])
        fits = a['hw'] <= self.hw + .1 and a['h'] <= self.top + .2
        peek = PEEK_SHARE * 2 * a['hw']; x = self.x + side * (self.hw + peek - a['hw']) if fits else self.x; y = self.y + self.hd + a['hd'] + .12
        beside = (self.x + side * (self.hw + a['r'] + .35), y)
        return dict(spot=(x, y), yaw=None, fits=fits, entry=[beside], jump=False, peek=(side * .5 * 2 * a['hw'] * .9, 0., 0.),
                    out=(self.x + side * (self.hw + a['r'] + .3), self.y - .1), exit=[beside])


class Tree(Prop):
    """A tree with a fat trunk, wide enough for a small friend to hide behind."""
    kind = 'tree'; hows = ('behind',); round = True; hw = hd = .55; top = 2.3
    CROWN = ((0., 0., 3.3, 1.55), (1.0, .2, 2.85, 1.05), (-1.0, .1, 2.85, 1.05), (0., -.5, 4.0, 1.0))

    def solids(self):
        return [('cyl', (self.x, self.y), self.hw, 0., self.top)] + [('ell', (self.x + dx, self.y + dy, z), (r, r, r * .9)) for dx, dy, z, r in self.CROWN]
    def focus(self): return (self.x - 1.5, self.y - .6, 0., self.x + 1.5, self.y + .6, 2.9)
    def word_at(self): return (self.x, self.y - 1.7, 3.35)

    def build(self, G):
        n = self.name; TR = G.toy(n + '_trunk', (.5, .32, .18), .7, 0); LF = G.toy(n + '_leaf', (.2, .62, .24), .6, .1)
        G.cyl(n + '_trunk', (self.x, self.y, self.top / 2), self.hw, self.top, TR)
        for j, (dx, dy, z, r) in enumerate(self.CROWN):
            b = G.ball(f'{n}_leaf{j}', LF); b.location = (self.x + dx, self.y + dy, z); b.scale = (r, r, r * .9)


class Bush(Prop):
    """A tiny round bush: far too small for a bus."""
    kind = 'bush'; hows = ('behind',); round = True; hw = hd = .55; top = .75
    BALLS = ((0., 0., .36, .5), (.3, .05, .3, .36), (-.3, .05, .3, .36))

    def solids(self): return [('ell', (self.x + dx, self.y + dy, z), (r, r, r * .85)) for dx, dy, z, r in self.BALLS]

    def build(self, G):
        m = G.toy(self.name + '_m', (.16, .56, .2), .6, .1); f = G.toy(self.name + '_f', (1., .45, .6), .5, .2)
        for j, (dx, dy, z, r) in enumerate(self.BALLS):
            b = G.ball(f'{self.name}_b{j}', m); b.location = (self.x + dx, self.y + dy, z); b.scale = (r, r, r * .85)
        for j, (dx, dz) in enumerate(((-.28, .5), (.05, .72), (.33, .47))):
            b = G.ball(f'{self.name}_fl{j}', f); b.location = (self.x + dx, self.y - .36, dz); b.scale = (.07, .07, .07)


class Barn(Prop):
    """A big red barn with a white door: big enough for the bus to hide behind."""
    kind = 'barn'; hows = ('behind',); hw = 2.3; hd = 1.4; top = 2.7; ridge = 3.9

    def solids(self):
        s = Prop.solids(self)
        for k in range(4):                                  # the roof as four steps
            f = (k + .5) / 4; s.append(('box', (self.x - self.hw * (1 - f), self.y - self.hd, self.top + (self.ridge - self.top) * k / 4),
                                        (self.x + self.hw * (1 - f), self.y + self.hd, self.top + (self.ridge - self.top) * (k + 1) / 4)))
        return s
    def focus(self): return (self.x - self.hw - .2, self.y - self.hd, 0., self.x + self.hw + .2, self.y + self.hd, self.ridge)
    def word_at(self): return (self.x, self.y - self.hd - .2, self.ridge + .55)

    def build(self, G):
        import bpy
        n = self.name; R = G.toy(n + '_red', (.78, .1, .08), .45, .3); W = G.toy(n + '_white', (1., .97, .92), .5, .2); RF = G.toy(n + '_roof', G.NAVY, .45, .3)
        G.box(n + '_walls', (self.x, self.y, self.top / 2), (2 * self.hw, 2 * self.hd, self.top), R, .05, 0)
        x0, x1, y0, y1, z0, z1 = self.x - self.hw, self.x + self.hw, self.y - self.hd, self.y + self.hd, self.top, self.ridge
        me = bpy.data.meshes.new(n + '_gable')              # the two triangle ends
        me.from_pydata([(x0, y0, z0), (x1, y0, z0), (self.x, y0, z1), (x0, y1, z0), (x1, y1, z0), (self.x, y1, z1)], [], [(0, 1, 2), (4, 3, 5)]); me.update()
        o = bpy.data.objects.new(n + '_gable', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(R)
        e = .25; me = bpy.data.meshes.new(n + '_roof')      # two roof boards with a small overhang
        k = (z1 - z0) / self.hw; v = []
        for sx in (-1, 1):
            for yy in (y0 - e, y1 + e):
                v += [(self.x + sx * (self.hw + e), yy, z0 - e * k + .06), (self.x, yy, z1 + .06)]
        me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5)]); me.update()
        o = bpy.data.objects.new(n + '_roof', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(RF)
        s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .12
        G.box(n + '_door', (self.x, y0 - .03, 1.0), (1.5, .08, 2.0), W, .03, 0)
        for a in (1, -1):
            G.box(f'{n}_x{a}', (self.x, y0 - .08, 1.0), (.1, .05, 2.3), R, .01, 0, (0, a * math.atan2(1.5, 2.0), 0))
        G.box(n + '_loft', (self.x, y0 - .03, 3.0), (.6, .08, .5), W, .03, 0)
        for sx in (-1, 1): G.box(f'{n}_trim{sx}', (self.x + sx * (self.hw - .06), y0 - .03, self.top / 2), (.12, .08, self.top), W, .02, 0)


class Bridge(Prop):
    """A little arched foot bridge, seen from the side, with room for a small friend under it."""
    kind = 'bridge'; hows = ('under', 'behind'); hw = 2.2; hd = .85; top = 1.62
    AW = .95; AH = 1.42           # the arch: half width and height
    PIER = 1.3                    # the deck is level between -PIER and +PIER, then slopes to the ground

    def z_top(self, dx):
        a = abs(dx)
        return self.top if a <= self.PIER else max(0., self.top * (self.hw - a) / (self.hw - self.PIER))
    def z_bot(self, dx): return self.AH * math.sqrt(max(0., 1 - (dx / self.AW) ** 2)) if abs(dx) < self.AW else 0.

    def foot(self): return ('rect', self.x - self.hw, self.y - self.hd, self.x + self.hw, self.y + self.hd)
    def piers(self):
        return [('rect', self.x + s * (self.AW + self.hw) / 2 - (self.hw - self.AW) / 2, self.y - self.hd, self.x + s * (self.AW + self.hw) / 2 + (self.hw - self.AW) / 2,
                 self.y + self.hd) for s in (-1, 1)]

    def solids(self):
        s = []; n = 22
        for i in range(n):                                  # thin upright slices of the side view
            a = -self.hw + 2 * self.hw * i / n; b = a + 2 * self.hw / n; m = (a + b) / 2
            lo, hi = self.z_bot(m), self.z_top(m)
            if hi - lo > .02: s.append(('box', (self.x + a, self.y - self.hd, lo), (self.x + b, self.y + self.hd, hi)))
        for sy in (-1, 1): s.append(('box', (self.x - self.PIER, self.y + sy * self.hd - .05, self.top + .28), (self.x + self.PIER, self.y + sy * self.hd + .05, self.top + .4)))
        return s
    def focus(self): return (self.x - self.hw, self.y - self.hd, 0., self.x + self.hw, self.y + self.hd, self.top + .4)
    def word_at(self): return (self.x, self.y - self.hd, self.top + 1.05)
    def look_spot(self, actor, side): return (self.x - side * (self.AW + actor['r'] + .75), self.y - self.hd - actor['r'] - .5)

    def _under(self, a, toward_x):
        fits = a['hw'] <= self.AW - .3 and a['h'] <= self.AH - .08 and not a.get('long')
        front = (self.x, self.y - self.hd - a['r'] - .4)
        return dict(spot=(self.x, self.y + .3), yaw=None, fits=fits, entry=[front], jump=False, peek=(0., -.65, 0.), out=front, exit=[front])

    def build(self, G):
        import bpy
        n = self.name; ST = G.toy(n + '_stone', (.8, .47, .26), .6, .15); RL = G.toy(n + '_rail', (.9, .16, .2), .4, .4); DK = G.toy(n + '_dark', (.5, .33, .2), .7, 0)
        N = 48; xs = [-self.hw + 2 * self.hw * i / N for i in range(N + 1)]; v = []; f = []
        for dx in xs:
            for yy in (self.y - self.hd, self.y + self.hd): v += [(self.x + dx, yy, self.z_bot(dx)), (self.x + dx, yy, self.z_top(dx))]
        for i in range(N):
            a = 4 * i; b = a + 4       # per slice: front low/high (0, 1), back low/high (2, 3)
            f += [(a, b, b + 1, a + 1), (b + 2, a + 2, a + 3, b + 3), (a + 1, b + 1, b + 3, a + 3), (a + 2, b + 2, b, a)]
        me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.update()
        o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(ST)
        for sy in (-1, 1):
            yy = self.y + sy * self.hd
            G.box(f'{n}_rail{sy}', (self.x, yy, self.top + .34), (2 * self.PIER + .1, .1, .12), RL, .03, 0)
            for k in range(5):
                px = self.x - self.PIER + k * self.PIER / 2; G.box(f'{n}_post{sy}{k}', (px, yy, self.top + .17), (.1, .1, .34), RL, .02, 0)
        G.box(n + '_path', (self.x, self.y, .012), (2 * self.AW, 2 * self.hd + 1.6, .02), DK, .005, 0)


class Box(Prop):
    """A big blue box, open at the top. A small friend hops in over the front wall and is inside."""
    kind = 'box'; hows = ('inside', 'behind'); hw = 1.0; hd = .9; top = 1.25; wall = .1

    def solids(self):
        x0, x1, y0, y1, w = self.x - self.hw, self.x + self.hw, self.y - self.hd, self.y + self.hd, self.wall
        return [('box', (x0, y0, 0.), (x1, y0 + w, self.top)), ('box', (x0, y1 - w, 0.), (x1, y1, self.top)),
                ('box', (x0, y0, 0.), (x0 + w, y1, self.top)), ('box', (x1 - w, y0, 0.), (x1, y1, self.top))]
    def focus(self): return (self.x - self.hw, self.y - self.hd, 0., self.x + self.hw, self.y + self.hd, self.top + 1.0)
    def word_at(self): return (self.x, self.y - self.hd, self.top + 1.75)
    def look_spot(self, actor, side): return (self.x - side * (self.hw + actor['r'] + .7), self.y - self.hd - actor['r'] - .2)

    def _inside(self, a, toward_x):
        fits = a['hw'] <= self.hw - self.wall - .2 and not a.get('long')
        front = (self.x, self.y - self.hd - a['r'] - .4)
        return dict(spot=(self.x, self.y), yaw=None, fits=fits, entry=[front], jump=True, apex=self.top + .5, peek=(0., 0., .3), pop=.72, out=None, exit=[front])

    def build(self, G):
        import bpy
        n = self.name; B = G.toy(n + '_blue', (.06, .3, .9), .35, .5); L = G.toy(n + '_rim', (.3, .62, 1.), .35, .5); S = G.toy(n + '_star', G.SUN, .35, .5)
        self.root = bpy.data.objects.new(n + '_root', None); bpy.context.scene.collection.objects.link(self.root); self.root.location = (self.x, self.y, 0)
        for k, ((x0, y0, z0), (x1, y1, z1)) in enumerate(s[1:] for s in self.solids()):
            o = G.box(f'{n}_wall{k}', ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), B, .03, 0); G.parent_keep(o, self.root)
            r = G.box(f'{n}_rim{k}', ((x0 + x1) / 2, (y0 + y1) / 2, z1), (x1 - x0 + .06, y1 - y0 + .06, .1), L, .03, 0); G.parent_keep(r, self.root)
        st = G.cyl(n + '_dot', (self.x, self.y - self.hd - .02, self.top * .5), .3, .05, S, (math.radians(90), 0, 0)); G.parent_keep(st, self.root)

    def pose(self, t, wiggle=0., show=0.):
        """wiggle 0..1: the box rocks and turns a little, as if someone giggles inside. show 0..1: one happy bounce."""
        self.root.rotation_euler = (0, wiggle * math.radians(4.5) * math.sin(t * 13), wiggle * math.radians(5) * math.sin(t * 9))
        s = 1 + .1 * show * abs(math.sin(t * 6)); self.root.scale = (1, 1, s)


class Hill(Prop):
    """A round green hill, part of a big ball. A small friend rolls up and is on top."""
    kind = 'hill'; hows = ('on_top', 'behind'); round = True; hw = hd = 2.4; top = 1.5

    @property
    def R(self): return (self.hw ** 2 + self.top ** 2) / (2 * self.top)
    def height(self, x, y):
        d2 = (x - self.x) ** 2 + (y - self.y) ** 2
        return max(0., math.sqrt(max(0., self.R ** 2 - d2)) - (self.R - self.top)) if d2 < self.hw ** 2 else 0.
    def solids(self): return [('ell', (self.x, self.y, self.top - self.R), (self.R, self.R, self.R))]
    def focus(self): return (self.x - self.hw, self.y - self.hd * .5, 0., self.x + self.hw, self.y + self.hd * .5, self.top + 1.45)
    def word_at(self): return (self.x, self.y, self.top + 2.2)
    def look_spot(self, actor, side): return (self.x - side * 1.9, self.y - self.hd - actor['r'] - .2)

    def _on_top(self, a, toward_x):
        foot = (self.x, self.y - self.hd - a['r'] * .5)
        return dict(spot=(self.x, self.y), yaw=None, fits=not a.get('long') and a['hw'] <= .8, entry=[foot], jump=False, peek=(0., 0., 0.), out=None, exit=[foot], on=True)

    def build(self, G):
        n = self.name; m = G.toy(n + '_m', (.3, .68, .26), .85, 0)
        b = G.ball(n, m, segs=64); b.location = (self.x, self.y, self.top - self.R); b.scale = (self.R, self.R, self.R)
        cols = [(1., .45, .6), G.SUN, (.75, .5, 1.), (1., 1., 1.)]
        for j in range(12):                                 # little flowers on the sides, clear of the path up the front
            ang = math.radians(35 + (j % 6) * 22) * (1 if j < 6 else -1) + math.pi / 2; d = 1.25 + (j % 3) * .4
            x, y = self.x + d * math.cos(ang), self.y + d * math.sin(ang) * (1 if j % 2 else -1)
            f = G.ball(f'{n}_fl{j}', G.toy(f'{n}_flm{j % 4}', cols[j % 4], .5)); f.location = (x, y, self.height(x, y) + .05); f.scale = (.11, .11, .09)


KINDS = {c.kind: c for c in (Tree, Bush, Barn, Bridge, Box, Hill)}

# ---------------------------------------------------------------- places: where the props and the named spots are
PLACES = {
    'park': {
        'about': 'Main Street park: the grass between the walk and the houses, seen from the street. Six hiding places in a row. off_back is out of sight behind the barn.',
        'props': {'tree': ('tree', -8.2, 3.0), 'bridge': ('bridge', -3.2, 2.9), 'box': ('box', 1.7, 2.7), 'hill': ('hill', 5.6, 3.6),
                  'bush': ('bush', 11.0, .5), 'barn': ('barn', 14.6, 5.7)},
        'spots': {'home': (-1.0, -.3), 'home2': (-2.6, -.2), 'left': (-4.6, -.3), 'far_left': (-10.6, -.3), 'middle': (2.6, -.7), 'middle2': (4.1, -.5), 'right': (9.3, -.5),
                  'right2': (7.9, -.4), 'bus_stop': (11.0, 4.0), 'far_right': (12.9, .3), 'off_left': (-17., -.3), 'off_right': (22., -.3), 'off_back': (15.9, 8.1)},
        'centre_x': 0.,
        'yaw': {'off_back': math.pi},     # how a long friend stands at a spot where it cannot stand nose to the viewer (side on, nose to the left)
        # town parts that would stand inside a prop or between the camera and the stage (same idea as ep008)
        'hide': ['trunk', 'leaf0', 'leaf1', 'leaf2', 'leaf3', 'trk1', 'lf1', 'trk2', 'lf2', 'trk3', 'lf3', 'pond', 'table', 'cake', 'icing', 'poleA', 'poleB',
                 'lamppole', 'lampglobe', 'house4', 'roof4', 'door4', 'win4-0.75', 'win40.75', 'house5', 'roof5', 'door5', 'win5-0.75', 'win50.75']
                + [f'reed{j}' for j in range(6)] + [f'flag{j}' for j in range(9)] + [f'flower{j}' for j in range(14)],
    },
}


def make_props(place, overrides=None):
    """{name: Prop} for a place; overrides {name: [x, y]} or {name: [kind, x, y]} moves or adds a prop."""
    spec = dict(PLACES[place]['props'])
    for n, v in (overrides or {}).items():
        spec[n] = (spec[n][0], v[0], v[1]) if len(v) == 2 else tuple(v)
    out = {}
    for n, (kind, x, y) in spec.items():
        if kind not in KINDS: raise ValueError('unknown prop kind %s (there are: %s)' % (kind, ', '.join(sorted(KINDS))))
        out[n] = KINDS[kind](n, x, y)
    return out
