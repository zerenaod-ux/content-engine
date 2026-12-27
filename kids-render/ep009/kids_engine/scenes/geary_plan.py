"""Geary Town stage language and planner (2026-12-26). Plain Python, no Blender: it turns a script's timeline plus a few
stage words per beat into where everyone is, what they do, which words show and where the camera stands, at any time t.
geary_compile.py puts that into Blender; the offline dry run (tests/kids_dry_run.py) checks it without Blender.
PUBLIC once sent to the render: no key, email, name or computer path in here, ever.

THE STAGE LANGUAGE (one small JSON file per episode: kids_engine/scenes/<episode>.stage.json)
  {"place": "park",                       a place from geary_props.PLACES (its props and named spots come with it)
   "start": {"geary": "home", "dot": "off_left", "bea": "off_back"},      where each friend is before the first beat
   "props": {"box": [1.4, 2.7]},          optional: move a prop
   "spots": {"watch": [8.3, -0.5]},       optional: more named spots for this episode (x, y in metres)
   "beats": {"<beat action>": {"do": ["<cue>", ...], "shot": "<shot>"}, ...}}    beats with nothing to say are left out

  A cue is a short sentence: WHO, WHAT, and sometimes WHERE.
    geary go home                  roll to a named spot (a spot of the place, or tree.front / tree.look); the path goes round the props
                                   and round friends who stand still. go, hide and seek may end with: after 1.5 (start that many seconds later)
    dot hide behind tree           hide: behind, under, inside, on_top + a prop. The hiding spot comes from the prop's size and
                                   the friend's size, with a little bit left showing so a child can find it
    bea hide behind bush too_big   a friend that cannot fit must say too_big (that is the joke); the checker refuses it otherwise
    dot peek                       show a bit more from the hiding place       dot pop_up     come out: found!
    dot peek little                lean out part of the way: for the beat that asks "can you see Dot?" (a hider behind a prop shows
                                   only a sliver from where the camera stands; the dry run asks for this cue when too little shows)
    geary seek tree                the seeker rolls to the prop and looks at it
    geary cover_eyes / open_eyes   eyes covered until open_eyes (a friend with covered eyes cannot go anywhere)
    geary count 5                  numbers 1 to 5 pop up over the friend, each as its word is said
    geary wave | hop 2 | cheer | dance | spin | shy | freeze | face dot | face viewer
    box wiggle | box show          a prop giggles, or does one happy bounce when it is named
    word BEHIND at tree            a big word floats over a prop or a friend for this beat
    confetti                       from this beat to the end
  A shot is a list of who and what must be in the picture: "geary", "dot tree", "cast" (all friends), with an optional
  first word: close (nearer), wide (more air), pov (the speaker may be out of the picture: we see what they look at).
  No shot given = the rule: the speaker, everyone and everything named in the beat's cues; on a question to the viewer
  also every prop someone is hiding at (the answer must be in the picture). A hidden friend is never framed, its prop is.
  Whatever the shot, every word and number showing is inside the picture, and so is the speaker (unless pov). A friend who
  would be cut in half by the frame edge joins the shot for that beat, so no head pokes in from the side.

Everything is a function of time, so any frame range renders on its own. Measures are metres; yaw 0 = facing the viewer
for the small friends; the bus faces +x at yaw 0."""
import heapq, json, math

import geary_props as P

ACTORS = {   # hw, hd: half extents in the friend's own x and y; h: height; r: radius used for paths; axis: where the face points at yaw 0
    'geary': dict(hw=.62, hd=.5, h=1.48, r=.66, pace=3.2, axis=-math.pi / 2, hop=.2),
    'dot': dict(hw=.47, hd=.5, h=1.3, r=.62, pace=3.0, axis=-math.pi / 2, hop=.16),
    'bea': dict(hw=1.7, hd=.7, h=1.82, r=.95, pace=3.4, axis=0., hop=.12, long=True),
}
HOWS = ('behind', 'under', 'inside', 'on_top')
VERBS = ('go', 'hide', 'peek', 'pop_up', 'seek', 'cover_eyes', 'open_eyes', 'count', 'wave', 'hop', 'cheer', 'dance', 'spin', 'shy', 'freeze', 'face')
ADV = {'A': .632, 'B': .534, 'C': .561, 'D': .582, 'E': .527, 'F': .526, 'G': .59, 'H': .578, 'I': .213, 'J': .454, 'K': .528, 'L': .485, 'M': .719,
       'N': .595, 'O': .641, 'P': .522, 'Q': .686, 'R': .522, 'S': .482, 'T': .604, 'U': .6, 'V': .647, 'W': .826, 'X': .613, 'Y': .567, 'Z': .532,
       '0': .502, '1': .336, '2': .503, '3': .502, '4': .489, '5': .438, '6': .463, '7': .464, '8': .481, '9': .463, '!': .221, '?': .423, ' ': .22}
# letter widths of the channel font at size 1, measured in Blender on 2026-12-26 (BEHIND = 3.02 wide, 0.66 high)
WORD_H = .68
WORD_COLS = [(.03, .15, .65), (.75, .03, .05), (.42, .06, .6), (.75, .03, .35), (.9, .32, 0.), (.03, .45, .1)]
SENSOR = 36.; ASPECT = 9 / 16
PEEK_LITTLE = .55   # how much of a full peek "peek little" is
LOW = .9      # a wide row of friends leaves room above and below: they stand this low in the allowed height (1 = on its bottom line), so the
              # spare is sky and houses, not road (2026-12-26: with the row in the middle, the bottom 35% of the last shot was plain road)


def ss(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def span(t, a, b): return max(0., min(1., (t - a) / max(b - a, 1e-6)))
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi
def word_size(text, size): return sum(ADV.get(c, .6) for c in text.upper()) * size, WORD_H * size


# ---------------------------------------------------------------- geometry: paths round the props
def seg_hits_rect(a, b, r):
    x0, y0, x1, y1 = r; t0, t1 = 0., 1.; d = (b[0] - a[0], b[1] - a[1])
    for p, q in ((-d[0], a[0] - x0), (d[0], x1 - a[0]), (-d[1], a[1] - y0), (d[1], y1 - a[1])):
        if abs(p) < 1e-12:
            if q < 0: return False
        else:
            u = q / p
            if p < 0: t0 = max(t0, u)
            else: t1 = min(t1, u)
            if t0 > t1: return False
    return t1 - t0 > 1e-9


def seg_point_dist(a, b, c):
    d = (b[0] - a[0], b[1] - a[1]); L = d[0] ** 2 + d[1] ** 2
    u = 0. if L < 1e-12 else max(0., min(1., ((c[0] - a[0]) * d[0] + (c[1] - a[1]) * d[1]) / L))
    return math.hypot(a[0] + d[0] * u - c[0], a[1] + d[1] * u - c[1])


def _inflate(o, r): return ('rect', o[1] - r, o[2] - r, o[3] + r, o[4] + r) if o[0] == 'rect' else ('circle', o[1], o[2], o[3] + r)
def _inside(o, p): return (o[1] < p[0] < o[3] and o[2] < p[1] < o[4]) if o[0] == 'rect' else math.hypot(p[0] - o[1], p[1] - o[2]) < o[3]
def _blocks(o, a, b): return seg_hits_rect(a, b, o[1:]) if o[0] == 'rect' else seg_point_dist(a, b, (o[1], o[2])) < o[3] - 1e-9


def route(a, b, obstacles, r, clear=.14):
    """Shortest path from a to b that keeps a friend of radius r out of every obstacle. Returns the corner points, a and b included."""
    infl = []
    for o in obstacles:
        k = r + clear
        while k > 0 and (_inside(_inflate(o, k), a) or _inside(_inflate(o, k), b)): k -= .1   # standing right beside a prop: let it start there
        if k > 0 or not (_inside(o, a) or _inside(o, b)): infl.append(_inflate(o, max(k, 0.)))
    nodes = [tuple(a), tuple(b)]
    for o in infl:
        if o[0] == 'rect': nodes += [(o[1] - .06, o[2] - .06), (o[3] + .06, o[2] - .06), (o[3] + .06, o[4] + .06), (o[1] - .06, o[4] + .06)]
        else: nodes += [(o[1] + o[3] * 1.1 * math.cos(k * math.pi / 4), o[2] + o[3] * 1.1 * math.sin(k * math.pi / 4)) for k in range(8)]
    ok = lambda p, q: not any(_blocks(o, p, q) for o in infl)
    dist = {0: 0.}; prev = {}; heap = [(0., 0)]; done = set()
    while heap:
        d, i = heapq.heappop(heap)
        if i in done: continue
        done.add(i)
        if i == 1: break
        for j in range(len(nodes)):
            if j in done or not ok(nodes[i], nodes[j]): continue
            nd = d + math.hypot(nodes[i][0] - nodes[j][0], nodes[i][1] - nodes[j][1])
            if nd < dist.get(j, 1e18): dist[j] = nd; prev[j] = i; heapq.heappush(heap, (nd, j))
    if 1 not in dist: return [tuple(a), tuple(b)], False
    path = [1]
    while path[-1] != 0: path.append(prev[path[-1]])
    return [nodes[i] for i in reversed(path)], True


def soften(pts, cut=.45):
    """Round the corners of a path a little, so nobody turns on the spot."""
    if len(pts) < 3: return list(pts)
    out = [pts[0]]
    for p, c, n in zip(pts, pts[1:], pts[2:]):
        a = math.hypot(c[0] - p[0], c[1] - p[1]); b = math.hypot(n[0] - c[0], n[1] - c[1]); k = min(cut, a / 3, b / 3)
        if k < .05: out.append(c); continue
        s = (c[0] + (p[0] - c[0]) * k / a, c[1] + (p[1] - c[1]) * k / a); e = (c[0] + (n[0] - c[0]) * k / b, c[1] + (n[1] - c[1]) * k / b)
        for i in range(5):
            u = i / 4; out.append(((1 - u) ** 2 * s[0] + 2 * u * (1 - u) * c[0] + u * u * e[0], (1 - u) ** 2 * s[1] + 2 * u * (1 - u) * c[1] + u * u * e[1]))
    out.append(pts[-1]); return out


class Leg:
    """One trip: a path, when it starts and ends, and how (rolling, backing up, or a hop over a wall)."""
    def __init__(self, t0, t1, pts, reverse=False, apex=0.):
        self.t0, self.t1, self.pts, self.reverse, self.apex = t0, t1, pts, reverse, apex
        self.cum = [0.]
        for p, q in zip(pts, pts[1:]): self.cum.append(self.cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        self.len = self.cum[-1]

    def point(self, s):
        s = max(0., min(self.len, s))
        for i in range(1, len(self.pts)):
            if s <= self.cum[i] or i == len(self.pts) - 1:
                L = self.cum[i] - self.cum[i - 1]; u = 0. if L < 1e-9 else (s - self.cum[i - 1]) / L; p, q = self.pts[i - 1], self.pts[i]
                return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
        return self.pts[-1]

    def heading(self, s):
        a = self.point(s - .3); b = self.point(s + .3)
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-6: a, b = self.pts[0], self.pts[-1]
        return math.atan2(b[1] - a[1], b[0] - a[0])


# ---------------------------------------------------------------- the camera
def cam_basis(az, el):
    f = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el))
    r = (f[1], -f[0], 0.); n = math.hypot(r[0], r[1]); r = (r[0] / n, r[1] / n, 0.)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    return f, r, u


def fit(points, lens, az=0., el=math.radians(7), mh=.84, mv=.8, dmin=4.2, ymax=-3.4):
    """Camera position and look point that keep every point inside the middle (mh x mv) of the picture, as near as dmin allows."""
    f, r, u = cam_basis(az, el); th = SENSOR / 2 / lens; tv = th * ASPECT
    dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    L = [sum(p[i] for p in points) / len(points) for i in range(3)]; d = dmin
    for _ in range(8):
        q = [(dot((p[0] - L[0], p[1] - L[1], p[2] - L[2]), r), dot((p[0] - L[0], p[1] - L[1], p[2] - L[2]), u), dot((p[0] - L[0], p[1] - L[1], p[2] - L[2]), f)) for p in points]
        d = max([dmin] + [abs(a) / (mh * th) - c for a, b, c in q] + [abs(b) / (mv * tv) - c for a, b, c in q])
        sx = [a / (d + c) for a, b, c in q]; sy = [b / (d + c) for a, b, c in q]
        ca = (max(sx) + min(sx)) / 2 * d; cb = (max(sy) + min(sy)) / 2 * d
        cb = max(cb, (min(sy) + LOW * mv * tv) * d)          # room to spare up and down: the feet go near the bottom, the spare goes to the sky
        L = [L[i] + r[i] * ca + u[i] * cb for i in range(3)]
    q = [(dot((p[0] - L[0], p[1] - L[1], p[2] - L[2]), r), dot((p[0] - L[0], p[1] - L[1], p[2] - L[2]), u), dot((p[0] - L[0], p[1] - L[1], p[2] - L[2]), f)) for p in points]
    d = max([dmin] + [abs(a) / (mh * th) - c for a, b, c in q] + [abs(b) / (mv * tv) - c for a, b, c in q])   # the last word: far enough for the look point just chosen
    if L[1] - f[1] * d > ymax: d = (L[1] - ymax) / f[1]      # the camera stays on the street side of the walk, never among the props
    cam = [L[i] - f[i] * d for i in range(3)]
    if cam[2] < .7: cam[2] = .7
    return tuple(cam), tuple(L)


def project(cam, look, lens, p):
    """Where point p lands in the picture: (x, y) from -1 to 1 (the frame edges), and its distance in front of the camera."""
    f = [look[i] - cam[i] for i in range(3)]; n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = (f[1], -f[0], 0.); n = math.hypot(r[0], r[1]) or 1.; r = (r[0] / n, r[1] / n, 0.)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    q = [p[i] - cam[i] for i in range(3)]; z = sum(q[i] * f[i] for i in range(3))
    if z < 1e-6: return (9., 9., z)
    th = SENSOR / 2 / lens
    return (sum(q[i] * r[i] for i in range(3)) / z / th, sum(q[i] * u[i] for i in range(3)) / z / (th * ASPECT), z)


# ---------------------------------------------------------------- what hides what (for the dry run)
def seg_hits_solid(s, a, b):
    """Does the straight line from a to b pass through solid s? Solids: ('box', lo, hi), ('cyl', (x, y), r, z0, z1), ('ell', centre, radii)."""
    d = [b[i] - a[i] for i in range(3)]
    if s[0] == 'box':
        t0, t1 = 0., 1.
        for i in range(3):
            if abs(d[i]) < 1e-12:
                if not s[1][i] <= a[i] <= s[2][i]: return False
            else:
                u0, u1 = (s[1][i] - a[i]) / d[i], (s[2][i] - a[i]) / d[i]
                t0 = max(t0, min(u0, u1)); t1 = min(t1, max(u0, u1))
                if t0 > t1: return False
        return True
    if s[0] == 'ell':
        c, rr = s[1], s[2]; o = [(a[i] - c[i]) / rr[i] for i in range(3)]; e = [d[i] / rr[i] for i in range(3)]
    else:
        (cx, cy), rad, z0, z1 = s[1], s[2], s[3], s[4]; o = [(a[0] - cx) / rad, (a[1] - cy) / rad, 0.]; e = [d[0] / rad, d[1] / rad, 0.]
    A = sum(v * v for v in e); B = 2 * sum(o[i] * e[i] for i in range(3)); C = sum(v * v for v in o) - 1
    if A < 1e-12: return C < 0 and (s[0] == 'ell' or z0 <= a[2] <= z1)
    disc = B * B - 4 * A * C
    if disc <= 0: return False
    q = math.sqrt(disc); u0, u1 = max(0., (-B - q) / (2 * A)), min(1., (-B + q) / (2 * A))
    if u0 >= u1: return False
    if s[0] == 'ell': return True
    za, zb = a[2] + d[2] * u0, a[2] + d[2] * u1
    return max(za, zb) >= z0 and min(za, zb) <= z1


def actor_points(spec, st, n=(5, 3, 5)):
    """Sample points through a friend's body (a box of its size, turned by its yaw)."""
    c, s = math.cos(st['yaw']), math.sin(st['yaw']); out = []
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                lx = spec['hw'] * .9 * (2 * i / (n[0] - 1) - 1); ly = spec['hd'] * .9 * (2 * j / (n[1] - 1) - 1)
                out.append((st['x'] + lx * c - ly * s, st['y'] + lx * s + ly * c, st['z'] + spec['h'] * (.08 + .88 * k / (n[2] - 1))))
    return out


def actor_solid(spec, st):
    k = max(spec['hw'], spec['hd']) if not spec.get('long') else None
    if k: return ('cyl', (st['x'], st['y']), min(spec['hw'], spec['hd']), st['z'], st['z'] + spec['h'] * .95)
    c, s = abs(math.cos(st['yaw'])), abs(math.sin(st['yaw'])); ex, ey = spec['hw'] * c + spec['hd'] * s, spec['hw'] * s + spec['hd'] * c
    return ('box', (st['x'] - ex * .9, st['y'] - ey * .9, st['z']), (st['x'] + ex * .9, st['y'] + ey * .9, st['z'] + spec['h'] * .95))


def seen_share(points, cam, look, lens, solids):
    """The share of the points that are inside the picture and not behind a solid."""
    n = 0
    for p in points:
        x, y, z = project(cam, look, lens, p)
        if abs(x) <= 1 and abs(y) <= 1 and z > 0 and not any(seg_hits_solid(s, cam, p) for s in solids): n += 1
    return n / len(points)


# ---------------------------------------------------------------- the language
def parse_cue(cue):
    w = cue.split()
    if not w: raise ValueError('empty cue')
    return w


def count_onsets(beat, n, fps=24):
    """When each of the last n spoken words of a counting beat starts, read from the mouth curve (the voice dips between the numbers).
    Falls back to equal steps over the spoken part when fewer than n words are found."""
    m = beat.get('mouth') or []; on = []
    for i in range(len(m) - 1):                              # a valley in the loudness, then a rise of 0.15 or more within 3 frames = a new word
        if (i == 0 or m[i] <= m[i - 1]) and m[i] <= m[i + 1]:
            for j in range(i + 1, min(i + 4, len(m))):
                if m[j] - m[i] >= .15:
                    if not on or j - on[-1] >= 5: on.append(j)
                    break
    on = [beat['start'] + j / fps for j in on]
    if len(on) >= n: return on[-n:]
    v = beat.get('voice_end', beat['end']) - beat['start']
    return [beat['start'] + .1 + k * v / n for k in range(n)]


class Track:
    """One friend through the whole film."""
    def __init__(self, name, start):
        self.name = name; self.spec = ACTORS[name]; self.start = tuple(start); self.legs = []; self.pos = tuple(start)
        self.lift = [(-1e9, 0.)]; self.rest = [(-1e9, ('viewer',))]; self.eyes = [(-1e9, 0.)]; self.anchor = None; self.covered = False
        self.flags = {}; self.hide_log = []; self.busy_until = -1e9

    def at(self, t):
        """(x, y), jump height, moving 0..1, heading or None, distance rolled, backing up."""
        pos = self.start; jump = 0.; moving = 0.; head = None; dist = 0.; rev = False
        for L in self.legs:
            if t >= L.t1: pos = L.pts[-1]; dist += L.len; continue
            if t >= L.t0:
                u = (t - L.t0) / (L.t1 - L.t0); e = ss(u); pos = L.point(L.len * e); dist += L.len * e
                moving = math.sin(u * math.pi); head = L.heading(L.len * e); rev = L.reverse; jump = 4 * L.apex * u * (1 - u)
            break
        return pos, jump, moving, head, dist, rev

    @staticmethod
    def keyed(keys, t, ease=.3):
        cur = keys[0]; prv = keys[0]
        for k in keys:
            if k[0] <= t: prv = cur; cur = k
            else: break
        return prv[1], cur[1], ss((t - cur[0]) / ease)


class Plan:
    """Compiles timeline + stage data. problems = what the stage data gets wrong (empty = fine). state(t) = everything at time t."""

    def __init__(self, tl, stage):
        self.tl = tl; self.stage = stage; self.beats = tl['beats']; self.problems = []; self.end = tl['seconds']
        self.B = {b['action']: b for b in self.beats}
        place = stage.get('place', 'park')
        if place not in P.PLACES: raise ValueError('unknown place %s (there are: %s)' % (place, ', '.join(P.PLACES)))
        self.place = P.PLACES[place]; self.props = P.make_props(place, stage.get('props')); self.spots = dict(self.place['spots'])
        self.spots.update({k: tuple(v) for k, v in (stage.get('spots') or {}).items()})
        self.tracks = {}
        for who, spot in (stage.get('start') or {}).items():
            if who not in ACTORS: self.problems.append('start: unknown friend %s' % who); continue
            if spot not in self.spots: self.problems.append('start: unknown spot %s for %s' % (spot, who)); continue
            self.tracks[who] = Track(who, self.spots[spot])
            if ACTORS[who].get('long') and spot in self.place.get('yaw', {}): self.tracks[who].rest = [(-1e9, ('abs', self.place['yaw'][spot]))]
        self.words = {}; self.word_runs = []; self.counts = []; self.prop_anim = {n: [] for n in self.props}; self.confetti = None
        self.shots = []; sb = stage.get('beats') or {}
        for a in sb:
            if a not in self.B: self.problems.append('stage beat %s is not in the script' % a)
        for i, b in enumerate(self.beats):
            e = sb.get(b['action']) or b.get('stage') or {}
            if isinstance(e, str): e = {'do': [e]}
            if isinstance(e, list): e = {'do': e}
            named = []
            for cue in e.get('do') or []:
                try: named += self._cue(i, b, cue)
                except ValueError as err: self.problems.append('%s: "%s": %s' % (b['action'], cue, err))
            self.shots.append(self._shot(i, b, e.get('shot'), named))
        self._uncut(); self._runs(); self._check_speakers()

    # ------------------------------------------------------------ cues
    def _spot(self, name, tr):
        if name in self.spots: return self.spots[name]
        if '.' in name:
            p, k = name.split('.', 1)
            if p in self.props and k in ('front', 'look'):
                pr = self.props[p]; return pr.front(tr.spec) if k == 'front' else self._look(pr, tr)
        raise ValueError('unknown spot %s (spots: %s; or <prop>.front, <prop>.look)' % (name, ', '.join(sorted(self.spots))))

    def _obstacles(self, tr, skip=()):
        obs = [p.foot() for n, p in self.props.items() if n not in skip]
        for o in self.tracks.values():                       # friends standing in the way are gone round too (where they are when this cue is read)
            if o is tr or (o.anchor and o.anchor.get('state') in ('hidden', 'peek')): continue
            if o.spec.get('long'): obs.append(('rect', o.pos[0] - o.spec['hd'] - .1, o.pos[1] - o.spec['hw'], o.pos[0] + o.spec['hd'] + .1, o.pos[1] + o.spec['hw']))
            else: obs.append(('circle', o.pos[0], o.pos[1], o.spec['r']))
        return obs

    def _look(self, pr, tr, nearest=False):
        """Where a seeker stands to look at a prop: on the side nearer the middle of the stage (a hider peeks out on the other side), unless something is there."""
        side = -1. if self.place['centre_x'] >= pr.x else 1.; best = None
        if nearest: side = -1. if tr.pos[0] > pr.x else 1.      # nobody hides behind it: stand on the side the seeker comes from, not across the front
        for sd in (side, -side):
            q = pr.look_spot(tr.spec, sd)
            if best is None: best = q
            if not any(_inside(_inflate(o.foot(), tr.spec['r'] + .1), q) for o in self.props.values()): return q
        return best

    def _travel(self, i, b, tr, goal, via_in=(), jump_in=None, reverse=None, skip=(), final_yaw=None, slow=1., delay=0.):
        """Add the legs that take a friend from where it is to goal: out of its hiding place, round the props, in through via_in."""
        if tr.covered: raise ValueError('%s still has covered eyes: add "%s open_eyes" first' % (tr.name, tr.name))
        t = max(b['start'] + .05, tr.busy_until) + delay; pts = [tr.pos]; legs = []; an = tr.anchor; tr.lift.append((t, 0.))
        if an and an.get('jump'):
            out = an['exit'][0]; legs.append(('jump', [tr.pos, out], an['apex'])); pts = [out]
        elif an:
            pts += list(an['exit'])
        mid_from = pts[-1]; target = via_in[0] if via_in else goal
        way, ok = route(mid_from, target, self._obstacles(tr, skip), tr.spec['r'])
        if not ok: raise ValueError('no way from %s to %s without driving through a prop' % (tuple(round(v, 1) for v in mid_from), tuple(round(v, 1) for v in target)))
        pts += way[1:] + list(via_in[1:]) + ([] if jump_in or not via_in else [goal])
        pts = [p for k, p in enumerate(pts) if k == 0 or math.hypot(p[0] - pts[k - 1][0], p[1] - pts[k - 1][1]) > 1e-3]
        if not jump_in and not via_in: pts = pts if pts[-1] == tuple(goal) or math.hypot(pts[-1][0] - goal[0], pts[-1][1] - goal[1]) < 1e-3 else pts + [goal]
        k = 1
        while k < len(pts) - 1:                              # a point that only makes the friend go forth and straight back is left out
            a = math.atan2(pts[k][1] - pts[k - 1][1], pts[k][0] - pts[k - 1][0]); c = math.atan2(pts[k + 1][1] - pts[k][1], pts[k + 1][0] - pts[k][0])
            if abs(wrap(c - a)) > math.radians(150): del pts[k]
            else: k += 1
        if reverse is None and final_yaw is None and tr.spec.get('long') and len(pts) > 1:
            L0 = Leg(0, 1, pts); now = self._rest_yaw(tr, tr.rest[-1][1], tr.pos[0], tr.pos[1], t)
            reverse = L0.len < 3.5 and abs(wrap(L0.heading(0.) - tr.spec['axis'] - now)) > math.radians(100)
        room = max(.6, b['end'] - t - .15)
        if len(pts) > 1: legs.append(('roll', soften(pts), 0.))
        if jump_in: legs.append(('jump', [pts[-1], goal], jump_in))
        total = sum(Leg(0, 1, p).len for _, p, _ in legs); jumps = sum(.75 for k, _, _ in legs if k == 'jump')
        want = total / (tr.spec['pace'] * slow) + jumps; dur = min(max(want, .5), room)
        roll_len = sum(Leg(0, 1, p).len for k, p, _ in legs if k == 'roll')
        if roll_len / max(dur - jumps, .2) > tr.spec['pace'] * 1.5:
            raise ValueError('%s cannot get there in this beat (%.1f m in %.1f s): give the beat more hold or start the trip a beat earlier' % (tr.name, roll_len, dur))
        for kind, p, apex in legs:
            d = .75 if kind == 'jump' else max(.3, dur - jumps) if roll_len else .3
            L = Leg(t, t + d, p, apex=apex)
            if kind == 'roll':
                fy = final_yaw
                if reverse is None and fy is not None and tr.spec.get('long'):
                    L.reverse = abs(wrap(L.heading(L.len) - tr.spec['axis'] - fy)) > math.pi / 2
                elif reverse: L.reverse = True
            tr.legs.append(L); t += d
        tr.pos = tuple(goal); tr.busy_until = t; tr.anchor = None
        return t, (tr.legs[-1].t0 + tr.legs[-1].t1) / 2 if legs else t

    def _cue(self, i, b, cue):
        w = parse_cue(cue); t0 = b['start']; named = []
        if w[0] == 'confetti': self.confetti = t0; return named
        if w[0] == 'word':
            if 'at' not in w or len(w) < 4: raise ValueError('write: word TEXT at <prop or friend>')
            k = w.index('at'); text = ' '.join(w[1:k]).upper(); target = w[k + 1]
            if target not in self.props and target not in self.tracks: raise ValueError('unknown prop or friend %s' % target)
            wd, _ = word_size(text, .62)
            if wd > 4.2: raise ValueError('the word is too long to read (%.1f m wide)' % wd)
            self.words.setdefault(text, len(self.words))
            if self.word_runs and self.word_runs[-1][0] == text and self.word_runs[-1][1] == target and abs(self.word_runs[-1][3] - t0) < 1e-6: self.word_runs[-1][3] = b['end']
            else: self.word_runs.append([text, target, t0, b['end']])
            return [target]
        if w[0] in self.props:
            if len(w) != 2 or w[1] not in ('wiggle', 'show'): raise ValueError('a prop can: wiggle, show')
            if w[1] == 'wiggle' and not hasattr(self.props[w[0]], 'pose'): raise ValueError('the %s cannot wiggle' % w[0])
            self.prop_anim[w[0]].append((w[1], t0, b['end'])); return [w[0]]
        if w[0] not in ACTORS: raise ValueError('unknown friend or prop %s' % w[0])
        if w[0] not in self.tracks: raise ValueError('%s has no start spot' % w[0])
        if len(w) < 2 or w[1] not in VERBS: raise ValueError('unknown action (actions: %s)' % ', '.join(VERBS))
        tr = self.tracks[w[0]]; v = w[1]; named.append(w[0]); fl = tr.flags.setdefault(b['action'], {}); delay = 0.
        if 'after' in w:                                     # "... after 1.5": start this trip a little later, so two friends do not bump
            k = w.index('after')
            try: delay = float(w[k + 1])
            except (IndexError, ValueError): raise ValueError('write: after <seconds>')
            if v not in ('go', 'hide', 'seek') or not 0 <= delay <= 6: raise ValueError('after <0 to 6 seconds> goes with go, hide and seek')
            w = w[:k] + w[k + 2:]
        if v == 'go':
            if len(w) != 3: raise ValueError('write: %s go <spot>' % w[0])
            _, mid = self._travel(i, b, tr, self._spot(w[2], tr), delay=delay); tr.rest.append((mid, ('viewer',)))
            if tr.hide_log and tr.hide_log[-1][1] is None: tr.hide_log[-1][1] = b['start']
        elif v == 'hide':
            if len(w) < 4 or w[2] not in HOWS or w[3] not in self.props: raise ValueError('write: %s hide <%s> <prop>' % (w[0], '|'.join(HOWS)))
            pr = self.props[w[3]]; big = 'too_big' in w[4:]
            h = pr.hide(w[2], tr.spec, self.place['centre_x'] if tr.spec.get('long') else 2 * pr.x - self.place['centre_x'])   # a small friend peeks out on the side away from the middle
            if not h['fits'] and not big: raise ValueError('%s does not fit %s the %s. If that is the joke, add too_big' % (w[0], w[2].replace('_', ' '), w[3]))
            if h['fits'] and big: raise ValueError('%s fits %s the %s, so too_big is not true' % (w[0], w[2].replace('_', ' '), w[3]))
            if tr.hide_log and tr.hide_log[-1][1] is None: tr.hide_log[-1][1] = b['start']
            t1, mid = self._travel(i, b, tr, h['spot'], via_in=h['entry'], jump_in=h.get('apex') if h['jump'] else None, final_yaw=h['yaw'], delay=delay)
            tr.rest.append((mid, ('viewer',) if h['yaw'] is None else ('abs', h['yaw'])))
            tr.anchor = dict(h, prop=w[3], how=w[2], state='hidden'); tr.hide_log.append([t1, None, w[3], w[2], h['fits'], [(t1, 'hidden')]]); named.append(w[3])
        elif v in ('peek', 'pop_up'):
            an = tr.anchor
            if not an: raise ValueError('%s is not hiding anywhere' % w[0])
            named.append(an['prop']); log = tr.hide_log[-1]; sp = an['spot']
            if v == 'peek':
                k = PEEK_LITTLE if 'little' in w[2:] else 1.   # "dot peek little": lean out part of the way (for the question "can you see Dot?")
                goal = (sp[0] + an['peek'][0] * k, sp[1] + an['peek'][1] * k); lift = an['peek'][2] * k
            else:
                goal = an['out'] or sp; lift = an.get('pop', 0.); fl['hop'] = max(fl.get('hop', 0), 2)
            t1 = b['start'] + .3; an.setdefault('_exit', (an['exit'], an['jump']))
            if math.hypot(goal[0] - tr.pos[0], goal[1] - tr.pos[1]) > 1e-3:
                away = math.hypot(tr.pos[0] - sp[0], tr.pos[1] - sp[1]) > 1.3      # already out in the open: come back in through the way in
                if v == 'peek' and not away: tr.anchor = None; t1, _ = self._travel(i, b, tr, goal, reverse=False)
                elif v == 'peek': tr.anchor = dict(an, exit=[], jump=False); t1, _ = self._travel(i, b, tr, goal, via_in=an['entry'], final_yaw=an['yaw'])
                else: tr.anchor = dict(an, exit=an['_exit'][0], jump=False); t1, _ = self._travel(i, b, tr, goal, reverse=False)
                tr.anchor = an
            an['exit'], an['jump'] = ([], False) if (v == 'pop_up' and an['out']) else an['_exit']
            tr.lift.append((b['start'] + .05, lift)); an['state'] = 'peek' if v == 'peek' else 'found'; log[5].append((b['start'] + .05, an['state'])); log[5].append((t1, an['state'] + '!'))
        elif v == 'seek':
            if len(w) != 3 or w[2] not in self.props: raise ValueError('write: %s seek <prop>' % w[0])
            pr = self.props[w[2]]
            behind = any(o.anchor and o.anchor.get('prop') == w[2] and o.anchor.get('how') == 'behind' for o in self.tracks.values())
            _, mid = self._travel(i, b, tr, self._look(pr, tr, nearest=not behind), delay=delay); tr.rest.append((mid, ('seek', w[2]))); named.append(w[2])
        elif v == 'cover_eyes': tr.covered = True; tr.eyes.append((b['start'] + .1, 1.))
        elif v == 'open_eyes': tr.covered = False; tr.eyes.append((b['start'] + .05, 0.))
        elif v == 'count':
            n = int(w[2]) if len(w) == 3 and w[2].isdigit() else 0
            if not 1 <= n <= 9: raise ValueError('write: %s count <1 to 9>' % w[0])
            self.counts.append((w[0], n, count_onsets(b, n), b['end']))
        elif v == 'face':
            if len(w) != 3 or (w[2] != 'viewer' and w[2] not in self.tracks and w[2] not in self.props): raise ValueError('write: %s face <friend, prop or viewer>' % w[0])
            tr.rest.append((b['start'] + .05, ('viewer',) if w[2] == 'viewer' else ('at', w[2])))
            if w[2] != 'viewer': named.append(w[2])
        elif v == 'hop': fl['hop'] = int(w[2]) if len(w) > 2 and w[2].isdigit() else 2
        elif v == 'cheer': fl['hop'] = 3; fl['wave'] = 1
        else: fl[v] = 1
        if tr.covered and v in ('dance', 'spin'): raise ValueError('%s has covered eyes' % w[0])
        return named

    # ------------------------------------------------------------ shots
    def _shot(self, i, b, shot, named):
        style = 'auto'; names = []; pov = False
        if shot:
            w = shot.split()
            if w[0] in ('close', 'wide', 'pov'): style = w[0]; w = w[1:]
            pov = style == 'pov'
            for n in w:
                if n == 'cast': names += list(self.tracks)
                elif n in self.tracks or n in self.props: names.append(n)
                else: self.problems.append('%s: shot names %s, which is no friend and no prop' % (b['action'], n))
        else:
            names = [n for n in named]
            if b.get('ask'): names += [tr.anchor['prop'] for tr in self.tracks.values() if tr.anchor and tr.anchor.get('state') in ('hidden', 'peek')]
            if not names and b['speaker'] not in self.tracks and self.shots: return dict(self.shots[-1], t0=b['start'], t1=b['end'], action=b['action'])
        if b['speaker'] in self.tracks and not pov: names.insert(0, b['speaker'])
        seen = []; [seen.append(n) for n in names if n not in seen]
        if not seen: seen = list(self.tracks)
        return dict(style=style, names=seen, pov=pov, t0=b['start'], t1=b['end'], action=b['action'])

    def in_picture(self, who, st):
        """The share of a friend's body that is inside the picture (0 = out, 1 = all in), whatever stands in front of it."""
        pts = actor_points(ACTORS[who], st['actors'][who], n=(3, 3, 3)); k = 0
        for q in pts:
            x, y, z = project(st['cam'], st['look'], st['lens'], q); k += abs(x) <= 1 and abs(y) <= 1 and z > 0
        return k / len(pts)

    def _uncut(self):
        """A friend who is not named in a shot but would be cut in half by the frame edge joins the shot for that whole beat
        (decided once per beat, so the picture never jumps inside a beat). Nobody's head pokes into the picture from below."""
        for i, (b, s) in enumerate(zip(self.beats, self.shots)):
            for _ in range(len(self.tracks)):
                cuts = {}
                for k in range(6):
                    t = b['start'] + (b['end'] - b['start']) * (k + .5) / 6; st = self.state(t)
                    for who in self.tracks:
                        hs = self.hide_state(who, t)
                        if who in s['names'] or (hs and hs[3] in ('hidden', 'peek', 'peek!') and hs[1] != 'on_top'): continue   # on top of a prop = in plain sight
                        if .08 < self.in_picture(who, st) < .9: cuts[who] = cuts.get(who, 0) + 1
                worst = max(cuts, key=cuts.get) if cuts and max(cuts.values()) >= 2 else None      # cut for a third of the beat or more
                if worst is None: break
                self.shots[i] = s = dict(s, names=s['names'] + [worst], joined=s.get('joined', []) + [worst])

    def _runs(self):
        k = 0
        for i, s in enumerate(self.shots):
            if i and (s['names'], s['style']) == (self.shots[i - 1]['names'], self.shots[i - 1]['style']): s['run0'] = self.shots[i - 1]['run0']
            else: s['run0'] = s['t0']
        for i in range(len(self.shots) - 1, -1, -1):
            s = self.shots[i]; s['run1'] = self.shots[i + 1]['run1'] if i + 1 < len(self.shots) and self.shots[i + 1]['run0'] == s['run0'] else s['t1']

    def _check_speakers(self):
        for b in self.beats:
            tr = self.tracks.get(b['speaker'])
            if tr is None and b['speaker'] != 'narrator': self.problems.append('%s: %s speaks but has no start spot' % (b['action'], b['speaker']))

    # ------------------------------------------------------------ everything at time t
    def beat_at(self, t):
        cur = self.beats[0]
        for b in self.beats:
            if b['start'] <= t: cur = b
            else: break
        return cur

    def ground(self, x, y): return max([p.height(x, y) for p in self.props.values()] + [0.])

    def hide_state(self, who, t):
        """(prop, how, fits, state) while a friend is at a hiding place, else None. state: going, hidden, peek, found ('!' = arrived)."""
        for t0, t1, prop, how, fits, marks in self.tracks[who].hide_log:
            if t0 <= t and (t1 is None or t < t1):
                st = 'hidden'
                for tm, s in marks:
                    if tm <= t: st = s
                return prop, how, fits, st
        return None

    def _rest_yaw(self, tr, spec, x, y, t):
        if spec[0] == 'abs': return spec[1]
        if spec[0] == 'viewer':
            if tr.spec.get('long'): return -math.pi / 2 - math.radians(22) * max(-1., min(1., (x - self.place['centre_x']) / 6.))
            return math.atan2(-11. - y, x * .5 - x) - tr.spec['axis']
        if spec[0] == 'at':
            if spec[1] in self.tracks: tx, ty = self.tracks[spec[1]].at(t)[0]
            else: tx, ty = self.props[spec[1]].x, self.props[spec[1]].y
            to = math.atan2(ty - y, tx - x) - tr.spec['axis']
            if tr.spec.get('long'): return to
            base = self._rest_yaw(tr, ('viewer',), x, y, t); return base + max(-1., min(1., wrap(to - base)))   # turned toward it, never the back to the viewer
        pr = self.props[spec[1]]; base = self._rest_yaw(tr, ('viewer',), x, y, t); to = math.atan2(pr.y - y, pr.x - x) - tr.spec['axis']
        return base + max(-.6, min(.6, wrap(to - base) * .5)) + .14 * math.sin(t * 1.7)   # a look toward the prop, face still to the viewer

    def actor(self, who, t):
        tr = self.tracks[who]; sp = tr.spec; (x, y), jump, moving, head, dist, rev = tr.at(t)
        a, c, u = Track.keyed(tr.rest, t, .45); ya = self._rest_yaw(tr, a, x, y, t); yc = self._rest_yaw(tr, c, x, y, t); yaw = ya + wrap(yc - ya) * u
        if head is not None:
            go = head - sp['axis'] + (math.pi if rev else 0.); yaw = yaw + wrap(go - yaw) * ss(min(1., moving * 1.6))
        a, c, u = Track.keyed(tr.lift, t, .3); lift = a + (c - a) * u
        a, c, u = Track.keyed(tr.eyes, t, .25); eyes = a + (c - a) * u
        if eyes > 0 and not sp.get('long'): yaw = yaw + wrap(self._rest_yaw(tr, ('viewer',), x, y, t) - yaw) * ss(eyes)   # eyes covered: turned to the viewer, so the hands are seen
        g = self.ground(x, y); pitch = 0.
        if g > 0 or self.ground(x, y + .3) > 0 or self.ground(x, y - .3) > 0:
            fx, fy = math.cos(yaw + sp['axis']), math.sin(yaw + sp['axis']); pitch = -math.atan2(self.ground(x + fx * .3, y + fy * .3) - self.ground(x - fx * .3, y - fy * .3), .6)
        b = self.beat_at(t); fl = tr.flags.get(b['action'], {}); hop = 0.; spin = 0.; hs = self.hide_state(who, t)
        if fl.get('hop'):
            uu = span(t, b['start'] + .05, b.get('voice_end', b['end']) + .5)
            hop = sp['hop'] * abs(math.sin(uu * math.pi * fl['hop'])) if 0 < uu < 1 else 0.
        if fl.get('dance'): hop = sp['hop'] * abs(math.sin(t * 7 + len(who))); spin = (.7 if not sp.get('long') else .12) * math.sin(t * 3.5 + len(who))
        if fl.get('spin'): spin += 2 * math.pi * ss(span(t, b['start'] + .1, b['start'] + 1.2))
        if fl.get('shy'): spin += .25 * math.sin(t * 2.2)
        still = bool(fl.get('freeze')) or bool(hs and hs[3] == 'hidden' and moving == 0.)
        return dict(x=x, y=y, z=g + lift + jump, yaw=yaw + spin, pitch=pitch, hop=hop, dist=dist * (-1 if rev else 1), moving=moving, eyes=eyes,
                    wave=.7 if fl.get('wave') else (.6 if fl.get('dance') else 0.), still=still, lift=lift + jump, base=g)

    def word_states(self, t, actors):
        """[(key, text, (x, y, z), scale, size)] for every word and number; scale 0 = not showing."""
        out = []
        on = {}
        for text, target, t0, t1 in self.word_runs:
            if t0 <= t < t1:
                if target in self.props: p = self.props[target].word_at()
                else: a = actors[target]; p = (a['x'], a['y'], a['base'] + a['lift'] + ACTORS[target]['h'] + .7)
                on[text] = (p, ss(span(t, t0, t0 + .25)) * (1 - ss(span(t, t1 - .15, t1))) * (1 + .04 * math.sin(t * 6)))
        for text, k in self.words.items():
            p, s = on.get(text, ((0., 0., -5.), 0.)); out.append(('w%d' % k, text, p, s, .62))
        nums = {}
        for who, n, onsets, t1 in self.counts:
            if onsets[0] - .05 <= t < t1:
                a = actors[who]
                for k in range(n):
                    s = ss(span(t, onsets[k], onsets[k] + .2)) * (1 - ss(span(t, t1 - .15, t1)))
                    nums[k] = ((a['x'] + (k - (n - 1) / 2) * .64, a['y'], a['base'] + ACTORS[who]['h'] + .78), s * (1 + .05 * math.sin(t * 6 + k)))
        for k in range(max([c[1] for c in self.counts] + [0])):
            p, s = nums.get(k, ((0., 0., -5.), 0.)); out.append(('n%d' % k, str(k + 1), p, s, .6))
        return out

    def subject_points(self, shot, t, actors, words):
        pts = []; names = list(shot['names'])
        for w in self.tracks:                                # a friend who peeks out of a hiding place the shot shows is in the picture, whole
            hs = self.hide_state(w, t)                       # (2026-12-26: the bus peeking past the barn was cut by the frame edge)
            if hs and hs[3] in ('peek', 'peek!') and (hs[0] in names or w in names): names += [hs[0], '+' + w]
        for n in names:
            if n in self.tracks:
                hs = self.hide_state(n, t)
                if hs and hs[3] in ('hidden', 'peek', 'peek!') and hs[0] not in names: n = hs[0]
                elif hs and hs[3] in ('hidden', 'peek', 'peek!') and hs[1] != 'on_top': continue
            n = n.lstrip('+')
            if n in self.tracks:
                a = actors[n]; sp = ACTORS[n]
                if sp.get('long'):
                    c, s = abs(math.cos(a['yaw'])), abs(math.sin(a['yaw'])); ex, ey = sp['hw'] * c + sp['hd'] * s + .1, sp['hw'] * s + sp['hd'] * c + .1
                else: ex = ey = sp['r'] + .08
                box = (a['x'] - ex, a['y'] - ey, a['base'], a['x'] + ex, a['y'] + ey, a['base'] + a['lift'] + sp['h'] + .12)
            else: box = self.props[n].focus()
            pts += [(box[i], box[j], box[k]) for i in (0, 3) for j in (1, 4) for k in (2, 5)]
        for key, text, p, s, size in words:
            if s > 0:
                w, h = word_size(text, size * 1.06); pts += [(p[0] + sx * (w / 2 + .1), p[1], p[2] + sz * (h / 2 + .1)) for sx in (-1, 1) for sz in (-1, 1)]
        return pts

    def camera(self, t, actors, words):
        b = self.beat_at(t); s = self.shots[self.beats.index(b)]; s.setdefault('run0', s['t0']); s.setdefault('run1', s['t1'])
        pts = self.subject_points(s, t, actors, words)
        if not pts: pts = self.subject_points(dict(s, names=list(self.tracks)), t, actors, words)
        lens, dmin, mh, mv = {'close': (40., 4.0, .86, .82), 'wide': (30., 6., .72, .7)}.get(s['style'], (32., 4.6, .84, .8))
        cam, look = fit(pts, lens, mh=mh, mv=mv, dmin=dmin)
        push = .045 * ss(span(t, s['run0'], s['run1']))
        cam = tuple(look[i] + (cam[i] - look[i]) * (1 - push) for i in range(3))
        return cam, look, lens

    def state(self, t):
        actors = {w: self.actor(w, t) for w in self.tracks}; words = self.word_states(t, actors); cam, look, lens = self.camera(t, actors, words)
        for w, a in actors.items():                          # eyes covered: turned to the camera, so the hands are seen over the eyes
            if a['eyes'] > 0 and not ACTORS[w].get('long'):
                a['yaw'] += wrap(math.atan2(cam[1] - a['y'], cam[0] - a['x']) - ACTORS[w]['axis'] - a['yaw']) * ss(a['eyes'])
        props = {}
        for n, anims in self.prop_anim.items():
            wg = sh = 0.
            for kind, t0, t1 in anims:
                e = ss(span(t, t0, t0 + .3)) * (1 - ss(span(t, t1 - .3, t1)))
                if kind == 'wiggle': wg = max(wg, e)
                else: sh = max(sh, ss(span(t, t0 + .1, t0 + .4)) * (1 - ss(span(t, t0 + 1.5, t0 + 1.9))))
            props[n] = dict(wiggle=wg, show=sh)
        return dict(t=t, beat=self.beat_at(t)['action'], actors=actors, words=words, cam=cam, look=look, lens=lens, props=props,
                    confetti=self.confetti)


def load_stage(path): return json.load(open(path))
