"""Geary Town ep007: Ten Bouncy Balls (counting 1 to 10). Runs inside Blender (bpy), driven by timeline.json.

2026-12-20, planned by the Geary helper. NOT RENDERED YET: no look check has run on it. Built from ep006 (same town,
same Geary, Bea and Dot, same low street-side camera and the same present box), so the parts ep005/ep006's look
checks proved are reused, not redrawn. Everything below the Dot class is new for this episode:
  - three boxes on the walk (red, blue, yellow) hold 1, 2 and 3 balls; Dot drives in carrying a green box with 4;
  - after each box the balls are counted FROM ONE (1; 1-3; 1-6; then 7-10): each ball hops as its number is said,
    and the running total stands in big blue numbers beside it;
  - the ten balls fly into a 4-3-2-1 tower for the build beats.
Before a full render: a look check on the runner (frames input) and the 180-240 s length stop.
"""
import bpy  # noqa: F401
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geary_common as G  # noqa: E402
from geary_common import ss  # noqa: E402

sc, tl = G.setup()
G.world(sc); G.town()
# foreground clutter (ep003 lesson): these stand between a street-side camera and the characters
for n in ('trk2', 'lf2', 'trk3', 'lf3', 'pond') + tuple(f'reed{j}' for j in range(6)):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = True
# road and walk run far past the town both ways, so no world edge is ever in shot
_rm = bpy.data.objects['road'].data.materials[0]; _lm = bpy.data.objects['dash0'].data.materials[0]; _wm = bpy.data.objects['walk'].data.materials[0]
for nm, x0 in (('w', -40), ('e', 40)):
    G.box(f'road_{nm}', (x0, -3, .01), (40, 2.6, .04), _rm, .01, 0); G.box(f'walk_{nm}', (x0, -1.45, .04), (40, .5, .08), _wm, .02, 0)
for _x in list(range(-57, -19, 3)) + list(range(21, 60, 3)): G.box(f'dashx{_x}', (_x, -3, .035), (1.3, .14, .02), _lm, .01, 0)

B = {b['action']: b for b in tl['beats']}
def T(a, f=0.): b = B[a]; return b['start'] + (b['end'] - b['start']) * f

gear = G.Geary(); bea = G.Bea()
cam, tgt = G.camera(sc, fstop=11.)

# the party table, cake and bunting stand where the shape picture is built; hide them so it reads against grass and sky
for n in ['table', 'cake', 'icing', 'poleA', 'poleB', 'lamppole', 'lampglobe'] + [f'flag{j}' for j in range(9)]:
    o = bpy.data.objects.get(n)
    if o: o.hide_render = True


ITEM_Y = -.55
PX = [-1.6, 0.4, 2.4, 4.4]                 # four box spots; box 4 arrives with Dot
PCOL = [(.92, .22, .20), (.18, .42, .95), (1.0, .82, .12), (.25, .78, .28)]
NB = [1, 2, 3, 4]                          # balls in each box: 1 + 2 + 3 + 4 = 10
BEA_STOP = -5.3
GEARY_HOME = Vector((-2.4, -1.5))
DOT_STOP = 6.45                            # local look check 2026-12-20: at 5.75 the big '10' sat on Dot's face
R_BALL = .19


def text_word(name, s, col, size):
    w = G.text3d(name, s, G.toy(name + 'm', col, .3, .6), size=size, depth=.12); w.scale = (0, 0, 0); return w


def face_cam(o, camp): o.rotation_euler = (math.radians(90), 0, math.atan2(camp.y - o.location.y, camp.x - o.location.x) + math.pi / 2)


def span_in(t, a, b): return max(0., min(1., (t - a) / max(b - a, 1e-6)))


class Box:
    """ep006's present (box, lid, ribbon, bow); inside: NB[i] balls of the box's color in a row."""
    def __init__(self, i):
        x, col = PX[i], PCOL[i]; self.x = x; self.i = i
        m = G.toy(f'bxm{i}', col, .3, .6); W = G.toy(f'bxw{i}', (1, 1, 1), .3, .6)
        self.base = G.box(f'bx{i}_base', (x, ITEM_Y, .36), (.72, .72, .62), m, .04, 1)
        self.lid = G.box(f'bx{i}_lid', (x, ITEM_Y, .73), (.82, .82, .16), m, .03, 1)
        self.rib = [G.box(f'bx{i}_rib0', (x, ITEM_Y, .36), (.14, .745, .63), W, .01, 0), G.box(f'bx{i}_rib1', (x, ITEM_Y, .36), (.745, .14, .63), W, .01, 0)]
        self.bow = []
        for s in (-1, 1):
            b = G.ball(f'bx{i}_bow{s}', W); b.scale = (.15, .09, .11); b.location = (x + s * .13, ITEM_Y, .90); self.bow.append(b)
        vivid = tuple(min(1., c * 1.12 + .04) for c in col)
        bm = G.toy(f'bxb{i}', vivid, .18, .9)
        self.balls = []
        for k in range(NB[i]):
            o = G.ball(f'bx{i}_ball{k}', bm); o.scale = (0, 0, 0); o.location = (x, ITEM_Y, -5); self.balls.append(o)

    def slot(self, k):
        """Where ball k of this box rests after the reveal: a row above the open box, facing the street."""
        n = NB[self.i]; dx = (k - (n - 1) / 2) * (R_BALL * 2.25)
        return Vector((self.x + dx, ITEM_Y - .1, 1.15))

    def pose(self, t, x, open_u, show, gone=0.):
        parts = [self.base, self.lid] + self.rib + self.bow
        if not show:
            for o in parts: o.location.z = -5
            for b in self.balls: b.location = (x, ITEM_Y, -5)
            return
        self.x = x; u = ss(max(0., min(1., open_u)))
        self.base.location = (x, ITEM_Y, .36 - u * .12); self.base.scale = (1, 1, 1 - u * .38)
        for r in self.rib: r.location = (x, ITEM_Y, .36 - u * .12); r.scale = (1, 1, 1 - u * .38)
        k = max(0., 1. - u * 1.4)
        lp = Vector((x + u * .62, ITEM_Y + u * .35, .73 + math.sin(u * math.pi) * .35 - u * .55))
        self.lid.location = lp; self.lid.rotation_euler = (u * 2.2, 0, u * .4); self.lid.scale = (k, k, k)
        for s, b in zip((-1, 1), self.bow):
            b.location = (lp.x + s * .13 * k, lp.y, lp.z + .17 * k); b.scale = (.15 * k, .09 * k, .11 * k)
        if gone > 0:                        # build beats: the empty boxes shrink away so the tower's bottom row is seen
            g = 1. - ss(gone)
            for o in parts: o.scale = (o.scale[0] * g, o.scale[1] * g, o.scale[2] * g)
        for j, b in enumerate(self.balls):
            uj = span_in(u, .15 + j * .12, .55 + j * .12)          # the balls pop out one after another
            if uj <= 0: b.scale = (0, 0, 0); b.location = (x, ITEM_Y, .4); continue
            end = self.slot(j); start = Vector((x, ITEM_Y, .5))
            q = start.lerp(end, ss(uj)); q.z += math.sin(uj * math.pi) * .45
            s = R_BALL * ss(uj); b.location = q; b.scale = (s, s, s)


BOXES = [Box(i) for i in range(4)]
# ---- Dot: small green bulldozer (face on the cab front, -y; turns to face the camera)
class Dot:
    def __init__(self):
        GR = G.toy('dotgreen', (.5, .88, .25), .32, .5); N = G.toy('dotnavy', G.NAVY, .4); W = G.mat('dotwhite', (1, 1, 1), .25, coat=.6)
        Y = G.toy('dotblade', G.SUN, .35, .5)
        self.root = bpy.data.objects.new('dot_root', None); bpy.context.scene.collection.objects.link(self.root)
        def add(o): G.parent_keep(o, self.root); return o
        for s in (-1, 1):
            add(G.box(f'dot_track{s}', (s * .38, 0, .17), (.18, .78, .3), N, .08, 2))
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

    def pose(self, t, pos, yaw, mouth, blink, hop=0.):
        self.root.location = (pos.x, pos.y, .015 * math.sin(t * 6) + hop); self.root.rotation_euler = (0, 0, yaw)
        self.mouth.scale = (.04 + .03 * mouth, .02, .004 + .05 * mouth); self.mouth.hide_render = mouth < .04; self.smile.hide_render = mouth >= .04
        for l in self.lids: l.location.z = 1.02 - .05 * blink; l.scale.z = .02 + .08 * blink; l.hide_render = blink < .05
        self.blade.location.z = .26 + .03 * math.sin(t * 4)


dot = Dot()


# the running total: one big blue number per count beat (1, 3, 6, 10); the color word over each box
NUMS = {n: text_word(f'num{n}', str(n), (.03, .12, .55), .95) for n in range(1, 11)}
CWORD = [text_word(f'cw{i}', w, PCOL[i], .42) for i, w in enumerate(['RED', 'BLUE', 'YELLOW', 'GREEN'])]
CONF = []
for k in range(70):
    o = G.box(f'conf{k}', (0, 0, -5), (.12, .04, .12), G.toy(f'cf{k % 6}', [G.ORANGE, G.SKY, G.SUN, G.GRASS, (1, .5, .7), (.7, .5, 1)][k % 6], .4), .01, 0)
    CONF.append(o)


P_OF = {}
for i in range(4):
    for a in (f'chant{i+1}', f'ask{i+1}', f'say{i+1}', f'open{i+1}', f'count{i+1}'):
        if a in B: P_OF[a] = i
BUILD = ('build1', 'build2', 'build3', 'build4', 'build5', 'song', 'party', 'bye')
# ball order 1..10: box 1's ball, then box 2's two, box 3's three, box 4's four
ORDER = [(i, k) for i in range(4) for k in range(NB[i])]
# the 4-3-2-1 tower, in front of the town where ep006 built its house; index = ball number - 1
TOWER = []
for row, n in enumerate((4, 3, 2, 1)):
    for k in range(n):
        TOWER.append(Vector((1.6 + (k - (n - 1) / 2) * R_BALL * 2.0 * 1.9, .6, R_BALL * 1.9 + row * R_BALL * 2.0 * 1.75)))
T_AT = {'build2': range(0, 4), 'build3': range(4, 9), 'build4': range(9, 10)}   # bottom row, then three and two, then the top


def beat(t):
    b = tl['beats'][0]
    for x in tl['beats']:
        if x['start'] <= t: b = x
    return b


# which ball numbers each counting beat says, and from which ball it starts
COUNTS = {'count1': (1, 1), 'count2': (1, 3), 'count3': (1, 6), 'count4': (7, 10), 'jump2': (1, 10)}


def counted(t):
    """(ball number being said now, total so far shown) during a counting beat, else None. The words are spread
    evenly over the spoken part of the beat (voice_end), which is how the earlier side count lined up."""
    a = beat(t)['action']
    if a not in COUNTS or a not in B: return None
    lo, hi = COUNTS[a]; b = B[a]; n = hi - lo + 1
    u = span_in(t, b['start'] + .1, b.get('voice_end', b['end']) + .2)
    k = min(n - 1, int(u * n)); return lo + k, lo + k


def box_x(i, t):
    if i < 3: return PX[i]
    # box 4 rides in on Dot's blade and is set down at its spot
    d_in = span_in(t, T('dot_arrive', .05), T('dot_arrive', .8)); dx = 17. - (17. - DOT_STOP) * ss(d_in)
    return max(dx - 2.05, PX[3])   # local look check 2026-12-20: min() left the box waiting before Dot came


def geary_spot(t):
    a = beat(t)['action']
    if a in ('open', 'bea_arrive', 'bea_hi', 'plan', 'hopup'): return GEARY_HOME
    if a in P_OF: return Vector((PX[P_OF[a]] - 1.15, -1.5))
    if a in ('half', 'do1', 'do2'): return Vector((PX[2] - 1.15, -1.5))
    if a in ('dot_arrive', 'dot_ask', 'give', 'ten1', 'dot_thanks'): return Vector((PX[3] - 1.25, -1.5))
    if a in BUILD: return Vector((-1.1, -1.7))
    return Vector((PX[1] + .2, -1.5))


def smooth_spot(t):
    b = beat(t); a = b['action']; u = span_in(t, b['start'], b['start'] + .55)
    prev = None
    for x in tl['beats']:
        if x['action'] == a: break
        prev = x
    p0 = geary_spot(prev['start'] + .01) if prev else geary_spot(t)
    p1 = geary_spot(b['start'] + .01)
    return p0.lerp(p1, ss(u)), (p1 - p0).length * (1 - u) * 2.2


def open_u(i, t):
    a = f'open{i+1}'
    return span_in(t, T(a, .05), T(a, .70))


def update(t):
    mouth_g = G.mouth_at(tl, 'geary', t); mouth_b = G.mouth_at(tl, 'bea', t); mouth_d = G.mouth_at(tl, 'dot', t)
    blink = G.blink_at(t, 1); blink_b = G.blink_at(t, 7); blink_d = G.blink_at(t, 3)
    b = beat(t); a = b['action']
    camp, look, lens = shot(t)

    gp, gspeed = smooth_spot(t)
    hop = .22 * math.sin(span_in(t, T('hopup', .0), T('hopup', .6)) * math.pi) if a == 'hopup' else 0.
    if a == 'jump': hop = .2 * abs(math.sin(span_in(t, b['start'], b['end']) * math.pi * 3))
    wave = .7 if a in ('open', 'bye', 'party', 'do1', 'do2', 'ten1') else 0.
    gear.pose(t, gp, .18 * math.sin(t * .5), gspeed, mouth_g, blink, wave=wave, hop=hop, spin=0.)

    bx = -22. + (BEA_STOP + 22.) * ss(span_in(t, T('bea_arrive', .0), T('bea_arrive', .75)))
    bspeed = (1 - span_in(t, T('bea_arrive', .0), T('bea_arrive', .75))) * 6
    bea.pose(t, Vector((bx, -2.3)), 0., bspeed, mouth_b, blink_b, hop=.12 * abs(math.sin(t * 9)) if a == 'jump' else 0.)

    shown = t >= T('bea_hi', .15)
    for i, bx_ in enumerate(BOXES):
        show = shown if i < 3 else t >= T('dot_arrive', .0)
        bx_.pose(t, box_x(i, t), open_u(i, t), show, span_in(t, T('build1', .1), T('build1', .6)))

    d_in = span_in(t, T('dot_arrive', .05), T('dot_arrive', .8))
    dx = 17. - (17. - DOT_STOP) * ss(d_in)
    dhop = .16 * abs(math.sin(span_in(t, T('chant4', .05), T('chant4', .7)) * math.pi * 3)) if a == 'chant4' else 0.
    if a == 'jump': dhop = .14 * abs(math.sin(t * 8))
    dot.pose(t, Vector((dx, -1.5)), math.radians(-30), mouth_d, blink_d, hop=dhop)

    # the ball being counted hops; the running total stands beside the box it was counted at
    c = counted(t); cur = c[0] if c else None
    for n, (i, k) in enumerate(ORDER, start=1):
        o = BOXES[i].balls[k]
        if o.scale[0] <= 0: continue
        if cur == n:
            bb = B[a]; nn = COUNTS[a][1] - COUNTS[a][0] + 1
            f = (span_in(t, bb['start'] + .1, bb.get('voice_end', bb['end']) + .2) * nn) % 1.
            o.location.z += math.sin(min(1., f * 1.6) * math.pi) * .28
    for n, w in NUMS.items():
        on = 0.; where = None
        if c and c[1] == n:
            on = 1.; i = ORDER[n - 1][0]; where = (box_x(i, t) + (1.0 if i == 3 else 1.3), ITEM_Y + .2, 1.25)   # local look check: at z 1.75 it ran into the color word
        if where: w.location = where
        w.scale = (on, on, on); face_cam(w, camp)
    for i, w in enumerate(CWORD):
        on = 0.
        if f'open{i+1}' in B:
            last = f'count{i+1}' if f'count{i+1}' in B else f'open{i+1}'
            on = span_in(t, T(f'open{i+1}', .45), T(f'open{i+1}', .6)) * (1 - span_in(t, T(last, .9), T(last, 1.)))
        if a in ('recap', 'recap2'): on = .6
        w.location = (box_x(i, t), ITEM_Y + .25, 1.95); w.scale = (on, on, on); face_cam(w, camp)

    # the tower: each ball leaves its row and flies to its place, bottom row first
    for key, idx in T_AT.items():
        if key not in B: continue
        for m, n0 in enumerate(idx):
            t0 = T(key, .05 + .1 * (m % 4))
            if t < t0: continue
            i, k = ORDER[n0]; o = BOXES[i].balls[k]
            u = ss(span_in(t, t0, t0 + 1.2)); start = BOXES[i].slot(k); end = TOWER[n0]
            q = start.lerp(end, u); q.z += math.sin(u * math.pi) * .6
            s = R_BALL * (1 + .9 * u); o.location = q; o.scale = (s, s, s)

    c0 = T('party', .0)
    for k, o in enumerate(CONF):
        if t < c0 or t > T('bye', .5): o.location = (0, 0, -5); continue
        u = t - c0; ang = k * 2.39996; rr = 1.0 + (k % 9) * .55
        o.location = (PX[1] + rr * math.cos(ang), ITEM_Y + 1 + rr * math.sin(ang) * .8,
                      max(.03, 6.5 + (k % 5) * .6 - u * (1.1 + (k % 3) * .25)))
        o.rotation_euler = (u * (2 + k % 4), u * (3 + k % 3), k)

    cam.location = camp; tgt.location = look; cam.data.lens = lens


def box_shot(i, u, push=0.):
    x = PX[i]
    c = Vector((x + .55, -5.7, 1.80)).lerp(Vector((x + .45, -5.2, 1.75)), ss(u) * push)
    return c, Vector((x - .30, -1.2, 1.15)), 32


def shot(t):
    b = beat(t); a = b['action']; u = max(0., (t - b['start']) / max(b['end'] - b['start'], 1e-6))
    gp = geary_spot(t); g = Vector((gp.x, gp.y, 0))
    if a == 'open':
        return g + Vector((.8, -3.1, 1.25)), g + Vector((0, 0, .95)), 40
    if a == 'bea_arrive':
        return Vector((-.6, -7.8, 1.9)), Vector((-3.6, -2.1, 1.15)), 30
    if a in ('bea_hi', 'plan'):
        return Vector((-1.3, -7.6, 1.95)), Vector((-3.3, -2.0, 1.2)), 34
    if a in ('hopup', 'half', 'jump', 'jump2', 'recap', 'recap2'):   # every box and ball in view
        return Vector((PX[1] + .9, -8.8, 2.5)), Vector((PX[1] + .9, -1.4, 1.15)), 27
    if a in ('do1', 'do2'):
        return Vector((g.x + 1.0, -4.8, 1.9)), Vector((g.x + .35, -1.4, 1.15)), 32
    if a in ('dot_arrive', 'dot_ask', 'give', 'chant4', 'open4', 'count4', 'ten1', 'dot_thanks', 'ask4'):
        return Vector((PX[3] + .6, -6.9, 1.95)), Vector((PX[3] + .35, -1.4, 1.15)), 30
    if a in BUILD and a not in ('party', 'bye'):
        return Vector((1.7, -8.6, 1.6)), Vector((1.7, -.2, 1.25)), 28
    if a in ('party', 'bye'):
        ang = math.radians(-96 + 14 * u); c = Vector((1.7, -.6, 0))
        return c + Vector((8.8 * math.cos(ang), 8.8 * math.sin(ang), 1.9)), c + Vector((0, 0, 1.6)), 27
    if a in P_OF:
        return box_shot(P_OF[a], u, .5 if a.startswith('chant') else 0.)
    return Vector((PX[1] + .9, -8.8, 2.5)), Vector((PX[1] + .9, -1.4, 1.15)), 26


G.render(sc, tl, update)
