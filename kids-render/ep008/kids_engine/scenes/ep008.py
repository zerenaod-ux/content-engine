"""Geary Town ep008: Red Light, Green Light (stop and go). Runs inside Blender (bpy), driven by timeline.json.

2026-12-26, on the owner's word: about 8 minutes, a game the child plays along with. PUBLIC once sent to the render
(PRIVACY-RULES.md): no key, email, name or Mac path in here.
The course runs along Main Street from the START line (x -6.5) to the FINISH line (x 4.6); the traffic light stands
behind the walk at x 2.0 with Geary beside it. Bea drives the back lane, Dot the front lane, so both are seen at once.
Every move is read from the beat it belongs to (tables below), so the script (kids_engine/episodes/ep008.json) and
this file must use the same beat names. Shared parts (beats, movers, Dot, light, ducks, stars): geary_stage.py.
Before a full render: the 480 to 560 s length stop and a look check on the runner (frames input)."""
import bpy  # noqa: F401
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geary_common as G  # noqa: E402
import geary_stage as S  # noqa: E402
from geary_common import ss  # noqa: E402
from geary_stage import span_in  # noqa: E402

sc, tl = G.setup()
G.world(sc); G.town(); S.street()
S.hide(('trk2', 'lf2', 'trk3', 'lf3', 'pond') + tuple(f'reed{j}' for j in range(6)))
S.hide(['table', 'cake', 'icing', 'poleA', 'poleB', 'lamppole', 'lampglobe'] + [f'flag{j}' for j in range(9)])

BT = S.Beats(tl); T = BT.T
gear = G.Geary(); bea = G.Bea(); dot = S.Dot()
cam, tgt = G.camera(sc, fstop=11.)

LX, LY = 2.0, -.95                      # the traffic light
START_X, FINISH_X = -6.5, 4.6
BEA_Y, DOT_Y = -2.45, -3.75             # two lanes: Bea at the back, Dot in front, so neither hides the other
light = S.TrafficLight(LX, LY, h=2.2)

# start and finish lines on the road, a little flag post and a word behind each
WH = G.toy('linewhite', (1, 1, 1), .5, .1); NV = G.toy('linenavy', G.NAVY, .5, .1)
G.box('startline', (START_X, -3, .045), (.28, 2.6, .02), WH, .01, 0)
for r in range(2):
    for k in range(8):
        G.box(f'fin{r}{k}', (FINISH_X - .16 + r * .32, -4.14 + k * .325, .045), (.32, .325, .02), WH if (r + k) % 2 else NV, .005, 0)
for nm, x, col in (('start', START_X, G.SKY), ('finish', FINISH_X, (1., .25, .3))):
    G.cyl(f'{nm}_post', (x, -1.0, 1.0), .06, 2.0, G.toy(f'{nm}_postm', G.CREAM, .5))
    G.box(f'{nm}_flag', (x + .42, -1.0, 1.72), (.8, .05, .5), G.toy(f'{nm}_flagm', col, .4, .4), .03, 0)
W_START = S.Word('w_start', 'START', G.hexcol('#1E6FD9'), .42); W_FINISH = S.Word('w_finish', 'FINISH', (.7, .0, .06), .5)   # darker and bigger: the first look check (Dec 26) showed it washed out to pale pink
W_STOP = S.Word('w_stop', 'STOP', (.95, .08, .06), .8); W_GO = S.Word('w_go', 'GO', (.05, .7, .15), .8); W_SLOW = S.Word('w_slow', 'SLOW', (.95, .62, .02), .8)
NUM = [S.Word(f'w_n{k}', str(k + 1), (.03, .12, .55), .5) for k in range(5)]
DUCKS = [S.Duck(k, 1.5 if k == 0 else 1.0) for k in range(5)]
STARS = [S.Star(k) for k in range(4)]
conf = S.Confetti(90)

# ------------------------------------------------------------------ what happens on which beat
R, Y, GN = 'red', 'yellow', 'green'
LIGHT = BT.held({
    'open': 'off', 'light_show': 'show', 'red_is': R, 'green_is': GN, 'ask_red': R, 'go1': GN, 'stop1': R, 'go2': GN, 'stop2': R,
    'ask_green': GN, 'yellow_show': Y, 'three': 'cycle', 'dot_arrive': R, 'dgo1': GN, 'dstop1': R, 'dgo2': GN, 'dyellow': Y, 'dstop2': R,
    'ask_yellow': Y, 'dgo3': GN, 'freeze_rule': R, 'dance_rule': GN, 'dance1': GN, 'freeze1': R, 'dance2': GN, 'freeze2': R,
    'slowdance': Y, 'dance3': GN, 'freeze3': R, 'quack': GN, 'ans_ducks': R, 'green_again': GN, 'recap1': 'off', 'recap_red': R,
    'recap_yellow': Y, 'recap_green': GN, 'ask_last': R, 'fgo': GN, 'fstop': R, 'fgo2': GN, 'medals': 'all', 'song1': 'song1', 'song2': Y,
    'song3': 'cycle', 'party': 'fast', 'bye': 'all'}, 'off')

GH = (.9, -1.5)                         # Geary's home, left of the light
GEARY = S.Mover(BT, {'quack': (.0, -1.5), 'recap1': GH}, GH, pace=2.6)
FAR_L, OFF_R = -24., 17.
BEA = S.Mover(BT, {
    'bea_arrive': (-8.4, BEA_Y), 'go1': (-4.4, BEA_Y), 'go2': (-.4, BEA_Y), 'ans_green': ((7.0, BEA_Y), 3.0),
    'quack': ((-12.5, BEA_Y), .02), 'ask_ducks': ((-9.6, BEA_Y), 3.0), 'ans_ducks': ((-7.6, BEA_Y), 2.6), 'both_stop': ((-6.9, BEA_Y), 1.4),
    'green_again': ((OFF_R + 2, BEA_Y), 4.2), 'last_game': ((-8.4, BEA_Y), .02), 'fgo': (-3.2, BEA_Y), 'fgo2': ((7.0, BEA_Y), 3.2)},
    (FAR_L, BEA_Y), pace=3.4)
DOT = S.Mover(BT, {
    'dot_arrive': ((-7.6, DOT_Y), 2.6), 'dgo1': (-3.8, DOT_Y), 'oops': ((-1.2, DOT_Y), 2.6), 'its_ok': ((-7.6, DOT_Y), 2.6),
    'dgo2': (-4.6, DOT_Y), 'dyellow': ((-2.8, DOT_Y), 3.0), 'ans_yellow': ((-1.6, DOT_Y), 2.6), 'dgo3': ((5.4, DOT_Y), 3.0),
    'turn': ((3.5, -3.6), 1.6), 'quack': ((-11.5, DOT_Y), .02), 'ask_ducks': ((-8.6, DOT_Y), 3.0), 'ans_ducks': ((-6.4, DOT_Y), 2.6),
    'both_stop': ((-5.5, DOT_Y), 1.4), 'green_again': ((OFF_R, DOT_Y), 4.2), 'last_game': ((-7.6, DOT_Y), .02), 'fgo': (-2.6, DOT_Y),
    'fgo2': ((5.4, DOT_Y), 3.2)}, (FAR_L, DOT_Y), pace=3.0)

DANCE = ('dance1', 'dance2', 'dance3'); SLOWD = ('slowdance',)
FREEZE = ('freeze1', 'still', 'freeze2', 'statue', 'freeze3')
WAVE = ('open', 'red_do', 'green_do', 'ans_red', 'stand', 'clap', 'medals', 'star_you', 'party', 'bye', 'recap1')
G_HOPS = {'ans_red': 2, 'cheer_bea': 2, 'cheer_dot': 2, 'ans_last': 2, 'dot_did': 1, 'tie': 3, 'safe': 2}
D_HOPS = {'dot_did': 3, 'finish_dot': 2, 'cheer_dot': 2, 'tie': 3, 'song2': 3}
B_HOPS = {'finish_bea': 2, 'cheer_dot': 2, 'tie': 3, 'song1': 3}

# camera: one named shot per beat (held until the next named beat)
SHOT = BT.held({
    'open': 'geary', 'light_show': 'light', 'red_is': 'light', 'red_do': 'gl', 'green_is': 'light', 'green_do': 'gl', 'ask_red': 'light',
    'ans_red': 'gl', 'bea_arrive': 'down', 'bea_hi': 'bea', 'rules': 'wide', 'rules2': 'gl', 'ready': 'down', 'go1': 'wide', 'stop1': 'wide',
    'bea_stopped': 'bea', 'go2': 'down', 'stop2': 'wide', 'ask_green': 'light', 'ans_green': 'wide', 'finish_bea': 'finish', 'cheer_bea': 'gl',
    'yellow_show': 'light', 'yellow_do': 'gl', 'three': 'light', 'dot_arrive': 'down', 'dot_shy': 'dot', 'kind': 'gl', 'dready': 'down',
    'dgo1': 'wide', 'dstop1': 'light', 'oops': 'wide', 'dot_sorry': 'dot', 'its_ok': 'bea', 'breathe': 'gl', 'dgo2': 'wide', 'dyellow': 'wide',
    'dstop2': 'wide', 'dot_did': 'dot', 'ask_yellow': 'light', 'ans_yellow': 'wide', 'dgo3': 'wide', 'finish_dot': 'finish', 'cheer_dot': 'bea',
    'turn': 'geary', 'stand': 'dance', 'ducks_show': 'ducks', 'quack': 'ducks', 'ask_ducks': 'duckwide', 'ans_ducks': 'light',
    'both_stop': 'duckwide', 'walk': 'ducks', 'thanks': 'ducks', 'why': 'gl', 'green_again': 'duckwide', 'recap1': 'gl', 'recap_red': 'light',
    'ask_last': 'light', 'ans_last': 'gl', 'last_game': 'geary', 'fgo': 'wide', 'fboth': 'down', 'fgo2': 'wide', 'tie': 'finish',
    'medals': 'dance', 'star_you': 'dance', 'party': 'party'}, 'wide')


def light_state(a, t):
    s = LIGHT[a]; u = BT.u(t)
    if s == 'show': return (R, Y, GN)[int(u * 6) % 3] if u < .8 else 'all'
    if s == 'cycle': return (GN, Y, R)[min(5, int(u * 6)) % 3]
    if s == 'song1': return R if u < .5 else GN
    if s == 'fast': return (R, Y, GN)[int(t * 2.5) % 3]
    return s


def frozen_time(a, t):
    """During the freeze beats time stands still for the bodies (no bob, no spinning rim), so 'nobody moves' is true."""
    if a not in FREEZE: return t, False
    k = BT.order[a]
    while k > 0 and BT.list[k - 1]['action'] in FREEZE: k -= 1
    return BT.list[k]['start'] + .25 if t > BT.list[k]['start'] + .25 else t, t > BT.list[k]['start'] + .25


def duck_pose(k, t):
    """(position, walking 0..1, hop, shown 0..1) for duck k: comes to the curb, crosses when its number is said, leaves."""
    x = -3.5 + k * .6 + (0 if k else -.15)
    shown = ss(span_in(t, T('quack', .25) + k * .1, T('quack', .25) + k * .1 + .5))
    u_in = span_in(t, T('ducks_show', .0) + k * .15, T('ducks_show', .0) + k * .15 + 1.8)
    y = 1.1 + (-1.32 - 1.1) * ss(u_in); walking = math.sin(u_in * math.pi); hop = 0.
    b = BT.B['count5']; voice = b.get('voice_end', b['end']) - b['start']
    t0 = b['start'] + .1 + k * voice / 5.; u_x = span_in(t, t0, t0 + 1.7)
    if u_x > 0:
        y = -1.32 + (-4.85 + 1.32) * ss(u_x); walking = max(walking, math.sin(u_x * math.pi)); hop = .1 * abs(math.sin(u_x * math.pi * 3))
    if BT.at(t)['action'] == 'thanks': hop = S.hop_at(BT, t, {'thanks': 2}, .16)
    u_out = span_in(t, T('green_again', .1) + k * .12, T('green_again', .1) + k * .12 + 2.6)
    if u_out > 0: x -= 5.5 * ss(u_out); walking = max(walking, math.sin(u_out * math.pi))
    shown *= 1 - ss(span_in(t, T('recap1', .0), T('recap1', .4)))
    return Vector((x, y)), walking, hop, shown, u_out > 0, t0


def update(t):
    b = BT.at(t); a = b['action']; u = BT.u(t)
    pt, frozen = frozen_time(a, t)
    mouth_g = G.mouth_at(tl, 'geary', t); mouth_b = G.mouth_at(tl, 'bea', t); mouth_d = G.mouth_at(tl, 'dot', t)
    blink = 0. if frozen else G.blink_at(t, 1); blink_b = 0. if frozen else G.blink_at(t, 7); blink_d = 0. if frozen else G.blink_at(t, 3)
    dancing = a in DANCE; slow = a in SLOWD

    # ---- Geary
    gp, gdist, gmov, _ = GEARY.at(t)
    hop = S.hop_at(BT, t, G_HOPS, .2); spin = 0.
    if dancing: hop = .2 * abs(math.sin(t * 7)); spin = .7 * math.sin(t * 3.5)
    if slow: hop = .12 * abs(math.sin(t * 1.6)); spin = .5 * math.sin(t * .9)
    wave = .7 if a in WAVE else (.6 if dancing else 0.)
    gear.pose(pt, gp, .16 * math.sin(pt * .5), gdist, mouth_g, blink, wave=wave, hop=hop, spin=spin)

    # ---- Bea: faces along the road; turns to the camera for the dance and for the stars
    bp, bdist, bmov, _ = BEA.at(t)
    turn = ss(span_in(t, T('stand', .0), T('stand', .7))) * (1 - ss(span_in(t, T('clap', .7), T('clap', 1.))))
    turn = max(turn, ss(span_in(t, T('medals', .0), T('medals', .5))))
    bhop = S.hop_at(BT, t, B_HOPS, .14)
    if dancing: bhop = .14 * abs(math.sin(t * 6.3))
    if slow: bhop = .08 * abs(math.sin(t * 1.5))
    if a in ('stop1', 'stop2', 'fstop', 'both_stop'): bhop = -.06 * math.sin(span_in(t, b['start'] + .3, b['start'] + 1.0) * math.pi)   # a soft squash as she brakes
    bea.pose(pt, bp, math.radians(-72) * turn, bdist, mouth_b, blink_b, hop=bhop)

    # ---- Dot: looks at the camera when he stands, turns to where he rolls
    dp, ddist, dmov, dyaw = DOT.at(t)
    rest = math.radians(22)
    if dyaw is not None:
        go = dyaw + math.pi / 2
        while go > math.pi: go -= 2 * math.pi
        yaw = rest + (go - rest) * ss(min(1., dmov * 1.6))
    else: yaw = rest
    dhop = S.hop_at(BT, t, D_HOPS, .16)
    if dancing: dhop = .16 * abs(math.sin(t * 7.4 + 1.)); yaw += .5 * math.sin(t * 5)
    if slow: dhop = .09 * abs(math.sin(t * 1.7 + 1.)); yaw += .4 * math.sin(t * 1.1)
    if a == 'dot_shy': yaw += .25 * math.sin(t * 2.2)
    dot.pose(pt, dp, yaw, mouth_d, blink_d, hop=dhop, still=frozen)

    camp, look, lens = shot(SHOT[a], t, u, gp, bp, dp)

    # ---- the light and its word
    st = light_state(a, t); light.set(st, t)
    for w, name in ((W_STOP, R), (W_SLOW, Y), (W_GO, GN)):
        on = 1. if st == name else 0.
        if on: on = ss(span_in(t, b['start'], b['start'] + .25)) if LIGHT[a] == name else 1.
        w.show(on, (LX - 1.9, LY, light.z[name]), camp, .05 * math.sin(t * 6))   # left of the light, above Geary; the FINISH word is on the right
    W_START.show(1., (START_X + .4, -1.0, 2.35), camp); W_FINISH.show(1., (FINISH_X + .4, -1.0, 2.35), camp)

    # ---- the duck family
    for k, d in enumerate(DUCKS):
        p, walking, dh, shown, leaving, t0 = duck_pose(k, t)
        d.pose(t, p, math.radians(180) if leaving else math.radians(-90), walking, dh, shown)
        on = 1. if (t >= t0 and t < T('thanks', .0)) else 0.
        NUM[k].show(on * ss(span_in(t, t0, t0 + .25)), (p.x, p.y, .95 if k == 0 else .75), camp)

    # ---- gold stars over the friends, then one big star for the viewer
    tops = (Vector((gp.x, gp.y, 1.95)), Vector((bp.x, bp.y, 2.55)), Vector((dp.x, dp.y, 1.8)))
    for k in range(3):
        on = ss(span_in(t, T('medals', .1) + k * .3, T('medals', .1) + k * .3 + .5)); STARS[k].pose(t, tops[k], on, camp)
    d3 = (look - camp).normalized(); big = camp + d3 * 3.4 + Vector((0, 0, .25))
    on = ss(span_in(t, T('star_you', .1), T('star_you', .6))) * (1 - ss(span_in(t, T('song1', .0), T('song1', .3))))
    STARS[3].pose(t, big, on * 1.5, camp)

    conf.pose(t, T('party', .0), T('bye', .6), (2.5, -2.2))
    cam.location = camp; tgt.location = look; cam.data.lens = lens


def wide_shot(t, bp, dp):
    """The game shot follows the racer and keeps the light in the picture, as close as both allow (2026-12-26, after the first full film:
    the fixed wide shot stood 12 m back, the friends were small and a third of the picture was plain grass)."""
    k = BT.order[BT.at(t)['action']]
    if k < BT.order['dot_arrive']: lo = hi = bp.x; left = 2.8         # Bea's round (the bus is long)
    elif k < BT.order['last_game']: lo = hi = dp.x; left = 1.6        # Dot's round
    else: lo = min(bp.x, dp.x); hi = max(bp.x, dp.x); left = 2.8      # the last race: both
    lo = max(-9., min(lo, .2)) - left; hi = min(8., max(hi, 2.6)) + 2.0
    cx = (lo + hi) / 2; dist = max(7.5, (hi - lo) / 2 / .6)           # lens 30 on a 36 mm sensor: half the width is 0.6 of the distance
    return Vector((cx, -2.6 - dist, 1.7 + dist * .07)), Vector((cx, -2.4, 1.35)), 30


def shot(name, t, u, gp, bp, dp):
    push = ss(u)
    if name == 'geary': return Vector((gp.x + .8, -4.7 + .25 * push, 1.3)), Vector((gp.x, gp.y, .95)), 40
    if name == 'light': return Vector((LX - .9, -7.6 + .4 * push, 3.0)), Vector((LX - .75, LY, 2.75)), 40
    if name == 'gl': return Vector((1.9, -8.2 + .3 * push, 2.2)), Vector((1.75, -1.2, 2.0)), 30
    if name == 'wide': return wide_shot(t, bp, dp)
    if name == 'down': return Vector((-14.5 + .5 * push, -9.5, 2.6)), Vector((-1.5, -2.7, 1.45)), 30
    if name == 'bea': return Vector((bp.x + 3.9, -7.4, 1.75)), Vector((bp.x + .7, BEA_Y, 1.0)), 34
    if name == 'dot': return Vector((dp.x + .9, -7.9 + .3 * push, 1.35)), Vector((dp.x, dp.y, .72)), 42
    if name == 'finish': return Vector((8.4, -10.0, 2.3)), Vector((4.4, -2.9, 1.25)), 30
    if name == 'dance': return Vector((4.9, -10.2, 2.3)), Vector((4.9, -2.4, 1.4)), 30   # closer (was 12 m back, lens 28): the friends were small in the first film
    if name == 'ducks': return Vector((-1.7, -9.9 + .3 * push, 1.25)), Vector((-1.8, -2.6, .45)), 42   # Geary whole in the picture (was cut at the edge, look check Dec 26)
    if name == 'duckwide': return Vector((-3.3, -11.6, 2.4)), Vector((-3.3, -2.5, 1.3)), 28   # closer, same reason
    if name == 'party':
        ang = math.radians(-97 + 14 * u); c = Vector((4.5, -2.4, 0))
        return c + Vector((9.6 * math.cos(ang), 9.6 * math.sin(ang), 2.3)), c + Vector((0, 0, 1.5)), 28
    return wide_shot(t, bp, dp)


G.render(sc, tl, update)
