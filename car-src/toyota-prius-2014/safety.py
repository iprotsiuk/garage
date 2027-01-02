# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds what protects the people in the 2014 Prius Two in a crash: the passenger's airbag, the side and curtain airbags, the airbag control unit, the crash sensors and the metal that they are bolted to, the sensors of the front seats, and the beams behind both bumper covers with their foam and brackets. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/safety.py OUT_FOLDER

It writes safety.glb. The airbags in the steering wheel and below the steering column are in dash.py. All shapes and places are estimates after drawings and pictures.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
from airbags import black, can, inflator, label, plug, put, raised, sack, sensor, white, yellow, zinc
from shapes import V, block, bolt, both, curve, cut, join, lathe, loft, moved, pipe, sculpt, smax, smin, step, text
from skin import curve as along, field

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
alloy, steel = m.material('beam_alloy', (.56, .57, .58), .8, .36), m.material('bracket_steel', (.04, .042, .045), .3, .45)
foam, sheet = m.material('bumper_foam', (.7, .7, .68), 0, .95), m.material('body_sheet', (.55, .56, .56), .1, .5)
tape = m.material('airbag_tape', (.16, .16, .17), 0, .8)


def on_skin(y, z, deep):
    """How far out a point is that lies `deep` inside the skin."""
    x = np.arange(2, 8.6, .004)
    d = np.asarray(field(x, np.full_like(x, y), np.full_like(x, z)))
    return float(x[d < -deep].max() if (d < -deep).any() else x[d.argmin()])      # a pillar may be thinner than that


def inward(p):
    """The direction from the skin into the cabin."""
    e = np.eye(3) * .04
    g = np.array([float(field(*(V(p) + d)) - field(*(V(p) - d))) for d in e])
    return -g / np.linalg.norm(g)


# ---- the beams behind the bumper covers: pressed from aluminum, hollow, with a web in the middle
def beam(line, half, y, deep, way, holes):
    """A hollow beam across the car. `line` is its outer face, `way` points out of the car. The outer face is open where the fasteners go in."""
    xs, t = np.linspace(-half, half, 41), .035
    wall = lambda v0, v1, d0, d1: loft('w', [[(x, v, line(x) - way * d) for v, d in ((v0, d0), (v1, d0), (v1, d1), (v0, d1))] for x in xs], alloy, 30)
    face = wall(y[0], y[1], 0, t)
    for x, v, r in holes:
        cut(face, pipe([(x, v, line(x) - .2), (x, v, line(x) + .2)], r, alloy, 24))
    mid = (y[0] + y[1]) / 2
    return [face, wall(y[0], y[1], deep - t, deep), wall(y[0], y[0] + t, t * .9, deep - t * .9), wall(y[1] - t, y[1], t * .9, deep - t * .9), wall(mid - t / 2, mid + t / 2, t * .9, deep - t * .9)]


FRONT = lambda x: 8.3 - .046 * x * x
FY, FD = (4.5, 5.52), .4
FRONT_RAILS = {1: 4.225, -1: -4.895}                                               # middle of each frame rail, as in bay.py
RAIL_END = 6.1
front_bolts = lambda s: [(FRONT_RAILS[s] + dx, v) for dx, v in ((-.15, 5.27), (.15, 5.27), (0, 4.74))]
spots = front_bolts(1) + front_bolts(-1)
join('front_bumper_beam', beam(FRONT, 5.2, FY, FD, 1, [(x, v, .125) for x, v in spots]) + [block((s * 3.2 - .2, s * 3.2 + .2), (5.5, 5.62), (FRONT(3.2) - .3, FRONT(3.2) - .22), steel, .02) for s in (1, -1)])
back_of = lambda x: FRONT(x) - FD
join('front_bumper_beam_bolts', [bolt((x, v, back_of(x) + .04), .1, zinc, (0, 0, 1)) for x, v in spots])

for s, e in ((1, ''), (-1, '_r')):
    c = FRONT_RAILS[s]
    tip = lambda x: back_of(x) - .005
    wide = .275
    plate = block((c - .36, c + .36), (4.0, 5.42), (RAIL_END, RAIL_END + .05), steel, .02)
    sides = []
    for x in (c - wide, c + wide - .04):
        w = loft('w', [[(x, v, RAIL_END + .04), (x + .04, v, RAIL_END + .04), (x + .04, v, tip(x + .04)), (x, v, tip(x))] for v in (4.56, 5.46)], steel)
        for v in (4.8, 5.2):
            for z in (6.4, 6.68):
                cut(w, pipe([(x - .1, v, z), (x + .14, v, z)], .075, steel, 16))
        sides.append(w)
    for v in (4.54, 5.43):
        sides.append(loft('w', [[(x, v, RAIL_END + .04), (x, v + .035, RAIL_END + .04), (x, v + .035, tip(x)), (x, v, tip(x))] for x in (c - wide, c + wide)], steel))
    front = loft('w', [[(x, v, tip(x) - d) for v, d in ((4.52, 0), (5.48, 0), (5.48, .04), (4.52, .04))] for x in np.linspace(c - .34, c + .34, 7)], steel)
    join('front_bumper_bracket' + e, [plate, *sides, front])
    join('front_bumper_bracket_bolts' + e, [bolt((c + dx, v, RAIL_END + .05), .1, zinc, (0, 0, 1)) for dx, v in ((-.2, 4.14), (.2, 4.14), (-.17, 4.72), (.17, 4.72))])


def front_foam(x, y, z):
    """The block between the beam and the cover: a thick middle with four pockets, a low lip along its foot, and a block at each end that reaches around the beam."""
    a = np.abs(x)
    room = np.maximum(field(x, y, z) + .37, FRONT(x) + .025 - z)
    groove = sum(.04 * np.exp(-((a - q) / .03) ** 2) for q in (.35, 1.45, 1.95, 2.95, 3.4, 3.8))
    middle = smax(smax(smax(a - 4.2, np.maximum(4.74 - y, y - 5.46), .08), z - FRONT(x) - .46 + .2 * step(a, 3.0, 4.3), .1) + groove, room, .03)
    for q in (1.0, 2.45):
        middle = smax(middle, -smax(smax(np.abs(a - q) - .2, y - 5.02, .05), FRONT(x) + .16 - z, .04), .05)
    lip = smax(smax(smax(a - 4.6, np.maximum(4.53 - y, y - 4.78), .03), z - FRONT(x) - .2, .04), room, .02)
    end = smax(smax(smax(np.abs(a - 4.95) - .36, np.maximum(4.56 - y, y - 5.62), .1), FRONT(x) + .008 - .28 * (a > 5.22) - z, .03), np.maximum(field(x, y, z) + .33, z - FRONT(x) - .42), .05)
    neck = smax(smax(smax(a - 4.8, np.maximum(4.7 - y, y - 5.08), .05), z - FRONT(x) - .16, .04), room, .02)
    return smin(smin(middle, lip, .04), smin(end, neck, .05), .04)


sculpt('front_bumper_absorber', front_foam, (-5.4, 5.4), (4.45, 5.7), (6.5, 8.95), foam, .045, .3)

REAR = lambda x: -34.83 + .024 * x * x
RY, RD = (4.55, 5.72), .36
rear_nuts = [(s * x, v) for s in (1, -1) for x, v in ((3.9, 5.43), (3.9, 4.85))]
join('rear_bumper_beam', beam(REAR, 5.25, RY, RD, -1, [(x, v, .14) for x, v in rear_nuts]))
join('rear_bumper_beam_nuts', [bolt((x, v, REAR(x) + RD - .04), .1, zinc, (0, 0, -1)) for x, v in rear_nuts])
for s, e in ((1, ''), (-1, '_r')):
    c, body = s * 3.9, -32.97
    tip = lambda x: REAR(x) + RD + .005
    arm = [block((c - .5, c + .5), (4.5, 5.78), (body - .05, body), steel, .02)]
    arm += [loft('w', [[(x, v, body - .04), (x + .04, v, body - .04), (x + .04, v, tip(x + .04)), (x, v, tip(x))] for v in (4.68, 5.6)], steel) for x in (c - .33, c + .29)]
    arm += [loft('w', [[(x, v, body - .04), (x, v + .035, body - .04), (x, v + .035, tip(x)), (x, v, tip(x))] for x in (c - .33, c + .33)], steel) for v in (4.66, 5.58)]
    arm += [loft('w', [[(x, v, tip(x) + d) for v, d in ((4.62, 0), (5.66, 0), (5.66, .04), (4.62, .04))] for x in np.linspace(c - .38, c + .38, 7)], steel)]
    join('rear_bumper_arm' + e, arm + [bolt((c + a, v, body - .05), .085, zinc, (0, 0, -1)) for a in (-.42, .42) for v in (4.72, 5.56)])


def rear_foam(x, y, z):
    """The block behind the rear beam: upright ribs, higher in the middle and near the ends."""
    a = np.abs(x)
    top = 5.62 + .2 * np.maximum(1 - step(a, .62, .68), step(a, 3.5, 3.56) * (1 - step(a, 4.2, 4.26)))
    room = np.maximum(field(x, y, z) + .37, z - REAR(x) + .025)
    rib = .05 * (np.cos(a * 2 * math.pi / .72) < -.55)
    return smax(smax(smax(a - 5.15, np.maximum(4.62 - y, y - top), .05), REAR(x) - .36 - z + rib + .1 * step(a, 4.2, 5.1), .04), room, .02)


sculpt('rear_bumper_absorber', rear_foam, (-5.2, 5.2), (4.55, 5.9), (-35.4, -34.0), foam, .045, .3)

# ---- the passenger's airbag, below the top of the dash. Its lid is a part of the dash
PX, PZ = -3.95, -4.78
roof = lambda x, z: 9.47 + .135 * (z + 5.5) - .015 * np.abs(x + 3.9)
bag = sculpt('v', lambda x, y, z: smax(smax(smax(np.abs(x - PX) - 1.28, np.abs(z - PZ) - .6, .2), y - roof(x, z), .16), 9.1 - y, .02) + .008 * np.cos(z * 26), (PX - 1.35, PX + 1.35), (9.05, 9.85), (PZ - .66, PZ + .66), sack, .05, .25)
tub = [block((PX - 1.34, PX + 1.34), (8.98, 9.03), (PZ - .66, PZ + .66), can, .02)]
tub += [block((PX - 1.34, PX + 1.34), (9.0, 9.3), (z - .015, z + .015), can, .008) for z in (PZ - .645, PZ + .645)] + [block((x - .015, x + .015), (9.0, 9.3), (PZ - .66, PZ + .66), can, .008) for x in (PX - 1.325, PX + 1.325)]
tub += [block((PX + d - .17, PX + d + .17), (9.2, 9.25), (z - .06, z + .06), can, .015) for d in (-.85, 0, .85) for z in (PZ - .69, PZ + .69)]      # the three hooks on each side
tub += [block((PX + s * 1.33 - .02, PX + s * 1.33 + .02) if k else tuple(sorted((PX + s * 1.33, PX + s * 1.62))), (9.02, 9.25) if k else (9.22, 9.25), (PZ - .1, PZ + .1), can, .008) for s in (1, -1) for k in (0, 1)]
drum = put(inflator(.42, .28), (PX, 8.98, PZ + .13), (1, 0, 0), (0, 0, -1))
feet = []
for x in (PX - .42, PX + .42):
    path = [(8.98, PZ - .4), (8.96, PZ - .72), (8.82, PZ - 1.0), (8.5, PZ - 1.08)]
    feet.append(loft('f', [[(x + s * w, y + a, z + b) for s, a, b in ((-1, 0, 0), (1, 0, 0), (1, .015, .04), (-1, .015, .04))] for (y, z), w in zip(path, (.17, .15, .11, .12))], can))
join('passenger_airbag', [bag, *tub, *drum, *feet])
join('passenger_airbag_bolts', [bolt((x, 8.6, PZ - 1.055), .1, zinc, (0, .25, -1)) for x in (PX - .42, PX + .42)])
lead = [(PX + .13, 8.63, PZ + .13), (PX + .35, 8.56, PZ + .05), (PX + .95, 8.6, PZ - .1), (PX + 1.25, 8.66, PZ - .12), (PX + 1.3, 8.8, PZ - .27)]
join('passenger_airbag_wire', [pipe(curve(lead), .04, yellow, 10), pipe(curve([(PX - .13, 8.63, PZ + .13), (PX + .1, 8.53, PZ + .0), *[tuple(V(q) + (0, -.07, -.05)) for q in lead[2:4]]]), .035, yellow, 10),
                               *put(plug(), (PX + 1.3, 8.99, PZ - .3), (0, 0, 1), (0, 1, 0)), block((PX + .03, PX + .23), (8.6, 8.67), (PZ + .05, PZ + .21), yellow, .02), block((PX - .23, PX - .03), (8.6, 8.67), (PZ + .05, PZ + .21), black, .02)])

# ---- side airbags, in the outer side of each front backrest. Places are across, up the backrest, and out of its front
SEAT_X = 3.62
lean = math.radians(21)
at_seat = lambda x, b, c: (SEAT_X + x, 5.05 + b * math.cos(lean) + c * math.sin(lean), -14.05 - b * math.sin(lean) + c * math.cos(lean))
seat_up, seat_out = V(at_seat(0, 1, 0)) - at_seat(0, 0, 0), V(at_seat(0, 0, 1)) - at_seat(0, 0, 0)
pack = raised([(-.28, -1.18), (-.24, -1.24), (.24, -1.24), (.28, -1.18), (.28, 1.1), (.2, 1.24), (-.2, 1.24), (-.28, 1.1)], 0, .3, sack, .08)
side = [pack, raised([(-.34, -1.0), (.3, -1.0), (.3, .7), (.1, .95), (-.34, .95)], -.05, .002, can, .01), pipe([(-.1, -.8, -.1), (-.1, -.76, -.1), (-.1, .5, -.1), (-.1, .56, -.1)], [.06, .085, .085, .05], can, 20), raised([(-.16, -.42), (.16, -.42), (.16, .18), (-.16, .18)], .295, .306, label, .002)]
side += [bolt((.1, b, -.05), .075, zinc, (0, 0, -1)) for b in (-.45, .32)]
side += put(plug([(.02, -.5, 0), (.08, -1.0, .05)], .08, .2), (-.1, -.82, -.1))
frame = [at_seat(x, b, .12 + d) for b, x in ((.0, 2.2), (.7, 2.1), (1.4, 1.95), (3.9, 1.92)) for d in (-.14, .14)]      # the side of the backrest's frame, which carries it
frame = [(frame[i], frame[i + 1], tuple(V(frame[i + 1]) + (.035, 0, 0)), tuple(V(frame[i]) + (.035, 0, 0))) for i in range(0, 8, 2)]
o = join('side_airbag', [loft('f', frame, can), *put(side, at_seat(1.99, 2.75, .05), tuple(-seat_out), tuple(seat_up))])
words = lambda k: put([text('SRS AIRBAG', .085, lambda a, b, h: (-b, a - .12, .306 + h), tape, .002)], V(at_seat(1.99, 2.75, .05)) * (k, 1, 1), tuple(-k * seat_out), tuple(seat_up))      # the same way round on both sides
right = moved(o, (0, 0, 0), 'side_airbag_r', True)
join('side_airbag', [o, *words(1)])
join('side_airbag_r', [right, *words(-1)])

# ---- curtain airbags: each is rolled up along the edge of the roof, between the body and the headliner
EDGE = np.array([(-3.3, 10.25), (-4.6, 10.8), (-7.1, 11.95), (-8.8, 12.58), (-10.3, 13.08), (-12.2, 13.6), (-15, 13.95), (-18, 14.02), (-21.6, 13.8), (-24.7, 13.22), (-26.4, 12.68)])      # the upper edge of the side windows
slope = np.gradient(EDGE, axis=0)
slope /= np.linalg.norm(slope, axis=1, keepdims=True)
EDGE = EDGE + np.stack([slope[:, 1], -slope[:, 0]], 1) * (.19 - .07 * step(EDGE[:, :1], -10, -8))      # lower in the slim windshield pillar
rail_y = along(*[tuple(q) for q in EDGE])
DEEP = lambda z: .335 - .045 * float(step(np.float64(z), -10, -8))


def rail(z, up=0):
    """A point between the body and the headliner: on the line of the roll, or `up` from it along the curve of the roof."""
    y = float(rail_y(z))
    p = V((on_skin(y, z, DEEP(z)), y, z))
    for _ in range(round(abs(up) / .02)):
        n = inward(p)
        way = V((n[1], -n[0], 0)) / math.hypot(n[0], n[1])
        p = p + way * .02 * (1 if up > 0 else -1) * (-1 if way[0] > 0 else 1)
        p = p + inward(p) * (float(field(*p)) + DEEP(z))
    return p


zs = np.linspace(-3.9, -24.3, 90)                                                      # it ends ahead of the liftgate's channel
roll = [tuple(rail(z)) for z in zs]
curtain = [pipe(roll, [(.11 - .05 * float(step(np.float64(z), -10.5, -8.5))) * min(1, .8 + (89 - i) / 20) for i, z in enumerate(zs)], sack, 14)]
curtain += [pipe([tuple(rail(z + d)) for d in (.1, 0, -.1)], .117 - .05 * float(step(np.float64(z), -10.5, -8.5)), tape, 14) for z in np.arange(-5.4, -24.2, -1.55)]
gas = [tuple(rail(z, .235)) for z in np.linspace(-16.9, -19.7, 9)]
curtain += [pipe(gas, [.06, .1, *[.108] * 5, .1, .06], can, 22), pipe([tuple(rail(-19.5, .2)), tuple(rail(-19.95, .1)), tuple(rail(-20.3, .02))], .06, can, 14)]


def tab(z, high, low=-.02, wide=.13, mat=can):
    """A bracket on the roof rail: a plate that lies flat against the body, from the roll up to its fastener."""
    a, b = rail(z, low), rail(z, high)
    n, side_way = inward((a + b) / 2), V((0, 0, 1))
    return [loft('t', [[tuple(p + side_way * s * w - n * d) for s, d in ((-1, .07), (1, .07), (1, .095), (-1, .095))] for p, w in ((a, wide), (b, wide), (b + (b - a) * .25, wide * .6))], mat)]


CURTAIN_BOLTS = [(-16.75, .22), (-18.3, .4), (-20.2, .24), (-23.1, .2), (-24.1, .2)]
CURTAIN_CLIPS = [-4.2, -7.1, -12.2, -22.3]
slim = lambda z: .5 if z > -9 else 1                                               # smaller where the pillar is slim
clip_at = lambda z: .17 * slim(z) ** 1.5
curtain += [q for z, h in CURTAIN_BOLTS for q in tab(z, h)] + [q for z in CURTAIN_CLIPS for q in tab(z, clip_at(z), wide=.13 * slim(z))]
curtain += put(plug([(.0, -.34, 0), (.02, -.5, .02)], .07, .17), tuple(rail(-16.83, .235)), (1, 0, 0), (0, -.1, -1))
both('curtain_airbag', curtain)
both('curtain_airbag_bolts', [bolt(tuple(rail(z, h) - inward(rail(z, h)) * .07), .075, zinc, tuple(inward(rail(z, h)))) for z, h in CURTAIN_BOLTS])
both('curtain_airbag_clips', [q for z in CURTAIN_CLIPS for k, p in [(slim(z), rail(z, clip_at(z)))] for q in (lathe(tuple(p - inward(p) * .09), tuple(inward(p)), [(0, .03 * k), (.05 * k, .085 * k), (.1 * k, .09 * k), (.13 * k, .07 * k)], white, 20), lathe(tuple(p + inward(p) * (.13 * k - .095)), tuple(inward(p)), [(0, .05 * k), (.03 * k, .05 * k), (.035 * k, .04 * k)], black, 16))])

# ---- the control unit on the tunnel, ahead of the floor console
UZ = -5.92
unit = [raised([(-.62, -.3), (.62, -.3), (.64, -.2), (.64, .26), (.56, .34), (-.56, .34), (-.64, .26), (-.64, -.2)], .05, .33, can, .05), raised([(-.52, -.2), (.52, -.2), (.52, .24), (-.52, .24)], .32, .345, can, .015), raised([(-.3, -.1), (.28, -.1), (.28, .16), (-.3, .16)], .344, .348, label, .001)]
unit += [block((-.6, .6), (-.42, -.26), (.07, .31), black, .02), raised([(-.78, -.34), (.78, -.34), (.78, .2), (.7, .42), (.5, .44), (.4, .36), (-.4, .36), (-.5, .44), (-.7, .42), (-.78, .2)], 0, .05, can, .01)]
unit += [text('AIR BAG', .09, lambda a, b, h: (a, .06 + b, .348 + h), black, .001)]
on_tunnel = lambda parts: put(parts, (0, 3.36, UZ), (-1, 0, 0), (0, 0, 1))
legs = [lathe((x, y, 0), (0, 0, -1), [(0, .1), (.27, .1), (.3, .12)], sheet, 20) for x, y in ((.7, .26), (-.7, .26), (-.7, -.24))]
join('airbag_control_unit', on_tunnel(unit))
join('airbag_control_unit_mounts', on_tunnel(legs))
join('airbag_control_unit_bolts', on_tunnel([bolt((x, y, .05), .09, zinc, (0, 0, 1)) for x, y in ((.7, .26), (-.7, .26), (-.7, -.24))]))
plugs = []
for x, w, mat in ((-.38, .17, yellow), (.0, .16, yellow), (.38, .17, yellow)):
    plugs += [block((x - w, x + w), (-.58, -.4), (.1, .29), mat, .02), block((x - w * .6, x + w * .6), (-.54, -.44), (.285, .315), white, .01)]
    plugs += [pipe(curve([(x + d, -.56, .18), (x + d, -.63, .13), (x + d * 1.4 + .1 * np.sign(x - .01), -.64, -.0), (x * 1.5 + d, -.5, -.03)]), .032, yellow, 8) for d in (-.07, .07)]
join('airbag_control_unit_plugs', on_tunnel(plugs))

# ---- crash sensors, each on the metal of the body, with the connector at its end
def crash(name, at, right, up, panel, wire, nut=False):
    both(name, put(sensor(), at, right, up))
    both(name + ('_nut' if nut else '_bolt'), put([bolt((0, 0, .18), .08, zinc, (0, 0, 1))], at, right, up))
    both(name + '_plug', put(put(plug(wire, .1, .22), (0, -.6, .095)), at, right, up))
    both(name + '_panel', put(panel, at, right, up))


hole = lambda o, x, y, r: cut(o, pipe([(x, y, -.2), (x, y, .2)], r, sheet, 20))
front_panel = raised([(-.2, -.5), (.22, -.5), (.22, .33), (-.2, .33)], -.045, -.004, sheet, .006)
crash('front_airbag_sensor', (4.85, 5.72, 6.26), (0, -1, 0), (1, 0, 0), [front_panel], [(0, -.26, 0), (.02, -.31, -.06), (.02, -.31, -.3)])
pillar = raised([(-.34, -2.95), (.34, -2.95), (.3, .3), (.2, .42), (-.2, .42), (-.3, .3)], -.05, -.004, sheet, .006)
hole(pillar, .15, .27, .05)
crash('side_airbag_sensor', (7.95, 5.75, -15.42), (0, 0, 1), (0, 1, 0), [pillar, block((-.28, .28), (-2.95, -2.88), (-.36, -.01), sheet, .01)], [(.0, -.3, .0), (-.12, -.36, .02), (-.3, -.38, .0)])
quarter = raised([(-.34, -.75), (.3, -.75), (.36, .3), (.1, .42), (-.34, .36)], -.05, -.004, sheet, .006)
hole(quarter, -.2, .22, .07)
crash('rear_airbag_sensor', (7.6, 6.5, -23.95), (0, -.15, 1), (0, 1, .25), [quarter], [(.0, -.34, .0), (-.03, -.55, .03), (-.1, -.7, .05)], True)

# ---- under the front seats: where the driver's seat stands on its rail, and the scale below the passenger
rail_x = SEAT_X + 1.95 + .135
join('seat_position_sensor', put([block((-.16, .16), (-.07, .09), (0, .09), black, .02), block((-.3, -.14), (-.05, .05), (.02, .08), black, .015), block((.16, .26), (-.03, .05), (0, .05), black, .01), *put(plug([(0, -.3, 0), (.1, -.45, 0)], .05, .13), (-.3, 0, .05), (0, 0, 1), (1, 0, 0))], (rail_x, 2.66, -12.3), (0, 0, -1), (0, 1, 0)))
join('seat_position_sensor_screw', put([bolt((.03, .02, .09), .06, zinc, (0, 0, 1))], (rail_x, 2.66, -12.3), (0, 0, -1), (0, 1, 0)))
ecu = [block((-.5, .5), (-.3, .3), (0, .2), black, .03), block((-.3, .3), (-.38, -.28), (.03, .17), white, .02), raised([(-.34, -.14), (.3, -.14), (.3, .16), (-.34, .16)], .198, .203, label, .001)]
ecu += [block((s * .56 - .1, s * .56 + .1), (-.1, .1), (-.03, .01), can, .01) for s in (1, -1)] + [bolt((s * .58, 0, .01), .06, zinc, (0, 0, 1)) for s in (1, -1)] + [block((s * .62 - .03, s * .62 + .03), (-.08, .08), (-.2, 0), can, .01) for s in (1, -1)]
join('occupant_ecu', put(ecu, (-SEAT_X, 3.5, -11.9), (1, 0, 0), (0, 0, 1)))
for o in m.bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
m.export(f'{out}/safety.glb')
