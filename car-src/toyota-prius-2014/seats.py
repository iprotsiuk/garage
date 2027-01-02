# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the cabin of the 2014 Prius Two, all but the dashboard: seats, door panels, pillar covers, headliner, carpet, and the trim of the cargo area. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/seats.py OUT_FOLDER [--pictures]

It writes cabin.glb. The parts are solids given by a distance (`sculpt` in shapes.py). Those along the body keep a set depth below its skin (`field` in skin.py).
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
from types import SimpleNamespace
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import CORNER, V, block, box, grown, join, line, loft, moved, outline, pipe, prism, rear_wall, sculpt, seam, smax, smin, step, text
from shapes import curve as smooth_line
from opening import LINING_EDGE, lining, place
from opening import rows as edge_rows
from skin import curve, field, skin

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

cargo_carpet = m.material('cargo_carpet', (.25, .244, .234), 0, 1)
cloth, insert = m.material('seat_cloth', (.082, .083, .087), 0, .95), m.material('seat_insert', (.062, .063, .067), 0, .98)
panel, black = m.material('interior_panel', (.04, .041, .045), 0, .65), m.material('black_plastic', (.012, .012, .013), 0, .6)
red = m.material('switch_red', (.5, .02, .015), 0, .4)
soft, satin = m.material('interior_cloth', (.15, .152, .16), 0, .9), m.material('satin', (.56, .57, .59), .45, .1)
light, carpet = m.material('headliner', (.52, .52, .5), 0, .95), m.material('carpet_liner', (.05, .05, .052), 0, 1)
steel, chrome, mirror = m.material('steel', (.45, .45, .46), .9, .18), m.material('chrome', (.78, .79, .81), 1, .12), m.material('mirror', (.7, .72, .74), 1, .04)
dots = m.material('seat_dots', (.2, .2, .205), 0, 1)
thread, stitch = m.material('seat_seam', (.03, .03, .032), 0, 1), m.material('seat_stitch', (.12, .121, .127), 0, 1)

line_at = lambda d, w=.1, deep=.045: deep * np.exp(-(d / w) ** 2)                  # a seam pulls the cloth in along a line


def leaning(y, z, deg):
    """Turns a backrest: from across, up along the back, and out of its front, to a point on the car."""
    a = math.radians(deg)
    u, n = np.array((0, math.cos(a), -math.sin(a))), np.array((0, math.sin(a), math.cos(a)))
    return lambda p: p[:, :1] * [1, 0, 0] + p[:, 1:2] * u + p[:, 2:] * n + (0, y, z)


soften = lambda l: [tuple(q[:2]) for q in np.array(smooth_line([(x, y, 0) for x, y in l.points], .1))]


# ---- front seat, built at the middle of the car
SEAT_X = 3.62
SAG = curve((-9.2, 5.12), (-9.6, 5.38), (-10.4, 5.46), (-11.6, 5.32), (-13, 5.12), (-14.6, 5.0))
FRONT_SEAM = line([(-1.66, -10.95), (-1.2, -11.25), (-.6, -11.45), (0, -11.5), (.6, -11.45), (1.2, -11.25), (1.66, -10.95)])
SIDE_SEAM = line([(1.98, -9.1), (1.84, -10.0), (1.66, -10.95), (1.48, -12.4), (1.38, -14.6)])


def cushion(x, y, z):
    a = np.abs(x)
    up = SAG(z) - .05 + .34 * step(a, 1.35, 2.05) * step(-z, 9.6, 11.2) - .05 * (np.minimum(a, 1.4) / 1.4) ** 2 + .05 - .12 * step(a, 2.1, 2.7)
    side = a - 2.52 + .12 * step(-z, 9.2, 9.9) * -1 + .12
    o = smax(smax((y - up) * .95, side, .55), z + 9.3 + .22 * np.clip(5.2 - y, 0, 1.2) + .06 * a * a, .7)
    o = smax(smax(o, 4.0 - y, .25), -14.75 - z, .2)
    return o + line_at(FRONT_SEAM(x, z), .09, .05) * (y > 4.9) + line_at(SIDE_SEAM(a, z), .09, .055) * (y > 4.7)


HALF = curve((-.4, 2.25), (.6, 2.42), (1.8, 2.62), (2.8, 2.62), (3.8, 2.46), (4.8, 2.3), (5.5, 2.08), (6.0, 1.7))
PLUMP = curve((-.4, .5), (.6, .72), (1.6, .82), (3, .66), (4.4, .48), (5.6, .34), (6.1, .2))
REAR = curve((-.4, .72), (1, .74), (3, .62), (5, .46), (6.1, .3))
CHEST = line([(-1.72, 3.9), (-1.2, 3.5), (-.6, 3.24), (0, 3.16), (.6, 3.24), (1.2, 3.5), (1.72, 3.9)])
WING = line([(1.22, -.4), (1.3, 1.0), (1.45, 2.4), (1.62, 3.4), (1.72, 3.9)])
SHOULDER = [line([(1.72, 3.9), (1.98, 4.3), (2.3, 4.7)]), line([(1.72, 3.9), (1.74, 4.6), (1.62, 5.3), (1.5, 5.9)])]            # from there one seam runs out to the side, and one up over the top


def rest(x, b, c):
    a = np.abs(x)
    front = PLUMP(b) + .36 * step(a, 1.3, 2.05) * (1 - step(b, 3.2, 4.8)) - .16 * step(a, 2.1, 2.6)
    o = smax(smax(c - front, a - HALF(b), .5), -REAR(b) - c, .55)
    o = smax(smax(o, b - 6.02 + .05 * a * a, .55), -.35 - b, .3)
    f = c > -.1
    return o + (line_at(CHEST(x, b)) + line_at(WING(a, b)) + sum(line_at(e(a, b), .08, .03) for e in SHOULDER) * (1 - step(a, 1.9, 2.25))) * f + line_at(b - 2.75, .05, .03) * (c < -.2) * (a < 1.8)


HEAD = curve((6.3, 1.24), (6.8, 1.38), (7.6, 1.38), (8.2, 1.26), (8.7, .95))
head = lambda x, b, c: smax(smax(smax(np.abs(x) - HEAD(b), np.abs(c - .1 - .1 * (b - 7.3) + .16 * np.maximum(b - 7.9, 0) ** 2) - .52 + .1 * (b - 6.6) / 2 + .08 * (np.abs(x) / 1.2) ** 2, .45), b - 8.78 + .12 * x * x, .6), 6.6 - b + .12 * np.abs(c), .4)
back = leaning(5.05, -14.05, 21)
side_c, side_b = [p for p in soften(SIDE_SEAM) if p[1] < -10.95], [p for p in soften(WING) if p[1] < 3.9]
region_c = side_c[::-1] + soften(FRONT_SEAM)[::-1] + [(-x, z) for x, z in side_c]              # the middle of the seat, up to its seams
region_b = side_b + [p for p in soften(CHEST)[::-1] if abs(p[0]) < 1.6] + [(-x, b) for x, b in side_b[::-1]]
twin = lambda pts: [pts, [(-x, y) for x, y in pts]]
seat = [sculpt('v', cushion, (-2.7, 2.7), (3.9, 6), (-14.9, -9.1), cloth, .05, .22, None, [(region_c, 'y', 4.7, 7, insert)]),
        sculpt('v', rest, (-2.7, 2.7), (-.5, 6.2), (-1, 1.3), cloth, .05, .22, back, [(region_b, 'z', .2, 2, insert)]),
        sculpt('v', head, (-1.5, 1.5), (6.2, 8.9), (-.7, 1.0), cloth, .05, .2, back)]
seat += [seam(cushion, p, 'y', 6.5, 4, thread) for p in (soften(FRONT_SEAM), *twin(soften(SIDE_SEAM)))] + [seam(rest, p, 'z', 2, 0, thread, place=back) for p in (soften(CHEST), *twin(soften(WING)), *[p for e in SHOULDER for p in twin(soften(e))])]
seat += [seam(rest, p, 'z', -2, 0, thread, place=back) for p in ([(x, 2.85) for x in (-1.85, 0, 1.85)], [(x, 2.6) for x in (-1.85, 0, 1.85)], *twin([(1.85, .1), (1.86, 2.8), (1.72, 5.0)]), [(-2.2, .15), (2.2, .15)])]     # the back, with its pocket
seat += [seam(head, [(b, -.12) for b in np.linspace(6.75, 8.5, 14)], 'x', s * 2, 0, thread, place=back) for s in (1, -1)]
seat += [seam(rest, [(b, .12) for b in np.linspace(.1, 5.3, 40)], 'x', s * 3, 0, thread, place=back) for s in (1, -1)]
beside = lambda pts, d: [(x + (d if x > 0 else -d), y) for x, y in pts]                             # a row of stitches runs next to each seam
seat += [seam(cushion, p, 'y', 6.5, 4, stitch, .007) for p in ([(x, z - .07) for x, z in soften(FRONT_SEAM)], *twin(beside(soften(SIDE_SEAM), .07)))] + [seam(rest, p, 'z', 2, 0, stitch, .007, back) for p in ([(x, b + .07) for x, b in soften(CHEST)], *twin(beside(soften(WING), .07)))]


def dotted(f, region, axis, lo, hi, place=None, pitch=.12, r=.0085):
    """The pattern of the cloth: rows of small flat dots on the surface of f, inside an outline in two directions."""
    p = np.array(region)
    u, v = np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max(), pitch), np.arange(p[:, 1].min(), p[:, 1].max(), pitch / 2), indexing='ij')
    u = u + pitch / 2 * (np.arange(u.shape[1]) % 2)
    p = np.stack([u, v], -1)[outline(region, 0)(u, v) < -.07]
    k, h, e = 'xyz'.index(axis), np.linspace(lo, hi, 500), np.eye(3) * .01
    q = np.insert(np.repeat(p, len(h), 0), k, np.tile(h, len(p)), 1)
    inside = np.asarray(f(*q.T)).reshape(len(p), len(h)) < 0
    c = np.insert(p, k, h[inside.argmax(1)], 1)[inside.any(1)]
    n = np.stack([f(*(c + d).T) - f(*(c - d).T) for d in e], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    a = np.cross(n, np.roll(np.eye(3)[k], 1))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(n, a)
    corners = np.stack([c + n * .008 + (a * s + b * t) * r for s, t in ((1, 0), (0, 1), (-1, 0), (0, -1))], 1).reshape(-1, 3)
    return m.add('v', [m.at(*w) for w in (place(corners) if place else corners)], [tuple(range(i, i + 4)) for i in range(0, len(corners), 4)], dots)


front_c = soften(FRONT_SEAM) + [(1.72, -10.3), (1.86, -9.65), (-1.86, -9.65), (-1.72, -10.3)]        # the part ahead of the seam across
seat += [dotted(cushion, q, 'y', 6.5, 4) for q in (region_c, front_c)] + [dotted(rest, region_b, 'z', 2, 0, back)]
at_back = lambda *p: tuple(back(np.array([p], float))[0])
seat += [pipe([at_back(s * .55, 5.6, -.1), at_back(s * .55, 6.8, .0)], .06, chrome, 14) for s in (1, -1)] + [pipe([at_back(s * .55, 5.93, -.08), at_back(s * .55, 6.1, -.08)], .15, panel, 16) for s in (1, -1)]


def seat_base(x, y, z):
    """The plastic sides of the seat with its frame. The levers are on the side of the door, here the left one."""
    top = 4.5 + .85 * step(-z, 12.6, 14.3) - .2 * step(-z, 14.3, 15.0)
    low = 3.5 + .25 * step(z, -11, -9.6) - .15 * step(-z, 13, 14.5)
    side = np.abs(x) - 2.52 - .1 * np.exp(-((y - 4.0) / .5) ** 2)
    o = smax(smax(smax(side, 2.24 - np.abs(x), .06), np.maximum(low - y, y - top), .12), smax(z + 9.65, -15.05 - z, .4), .12)
    dent = smax(box((-14.6, -12.9), (4.42, 5.05), .25)(z, y), 2.5 - x, .05)                      # the levers lie in hollows
    o = smax(o, -smax(dent, x - 2.8, .02), .06)
    return smin(o, smax(smax(np.abs(x) - 2.3, np.abs(y - 3.9) - .2, .08), smax(z + 9.8, -14.6 - z, .1), .1), .05)


def lever(z0, z1, y, rise):
    """A long flat lever on the seat's side, thick at its hinge in the rear."""
    k = lambda z: (z0 - z) / (z0 - z1)
    return sculpt('v', lambda x, h, z: smax(smax(np.abs(x - 2.66) - .07, np.abs(h - y - rise * np.clip(k(z), 0, 1) ** 2) - .09 - .06 * np.clip(k(z), 0, 1), .06), np.abs(z - (z0 + z1) / 2) - (z0 - z1) / 2, .12), (2.55, 2.78), (y - .2, y + abs(rise) + .25), (z1 - .02, z0 + .02), panel, .032, .25)


seat += [sculpt('v', seat_base, (-2.75, 2.75), (3.2, 5.6), (-15.1, -9.6), panel, .06, .2), lever(-11.1, -13.2, 4.05, -.12), lever(-12.9, -14.5, 4.68, .12)]
seat += [block((s * 1.95 - .13, s * 1.95 + .13), (2.45, 2.75), (-14.9, -9.6), steel, .04) for s in (1, -1)] + [block((s * 1.95 - .07, s * 1.95 + .07), (2.7, 3.8), (z - .3, z + .3), steel, .03) for s in (1, -1) for z in (-10.2, -14.0)]
seat += [pipe([(-1.95, 2.75, -9.7), (-1.95, 2.85, -9.3), (-1.7, 2.85, -9.2), (1.7, 2.85, -9.2), (1.95, 2.85, -9.3), (1.95, 2.75, -9.7)], .05, steel, 8)]
one = join('v', seat)
moved(one, (SEAT_X, 0, 0), 'front_seat')
moved(one, (-SEAT_X, 0, 0), 'front_seat_r', True)
bpy.data.objects.remove(one)

# ---- rear seat: the bench, and the backrest in two parts, split beside the armrest
BENCH = curve((-18.2, 5.0), (-18.7, 5.22), (-19.6, 5.3), (-21, 5.12), (-23.8, 4.85))
R_SEAM = line([(1.75, -19.4), (2.1, -20.05), (2.8, -20.42), (3.6, -20.5), (4.4, -20.4), (5.1, -20.0), (5.45, -19.4)])
R_EDGE = [line([(1.42, -18), (1.5, -20), (1.35, -24)]), line([(5.62, -18), (5.6, -20), (5.4, -24)])]


def bench(x, y, z):
    a = np.abs(x)
    up = BENCH(z) - .12 * np.exp(-((a - 3.55) / 1.25) ** 2) + .12 * step(a, 5.2, 5.9) + .06 * np.exp(-(a / 1.0) ** 2) - .15 * step(a, 6.0, 6.6)
    o = smax(smax(y - up, a - 6.4 + .5 * step(-z, 22.4, 23.8), .5), z + 18.35 + .25 * np.clip(5.2 - y, 0, 2) - .1 * np.exp(-((a - 3.55) / 1.6) ** 2), .6)
    low = 3.05 + .5 * step(-z, 19.2, 19.7) + .75 * step(-z, 19.85, 20.25) * (1 - step(np.abs(x), 5.5, 5.8))      # room for the floor above the fuel tank
    o = smax(smax(o, low - y, .2), -23.72 - z, .2)
    return o + (line_at(R_SEAM(a, z)) + sum(line_at(e(a, z)) for e in R_EDGE)) * (y > 4.4)


R_BACK = leaning(5.0, -23.35, 25)
SMILE = line([(1.66, 4.65), (2.2, 4.15), (2.9, 3.86), (3.6, 3.78), (4.3, 3.86), (5.0, 4.15), (5.65, 4.65)])
R_WING = [line([(1.66, -.4), (1.6, 2), (1.66, 4.7)]), line([(5.5, -.4), (5.62, 2), (5.6, 4.6)])]
R_HALF = curve((-.4, 6.2), (2, 6.3), (4, 6.15), (5.2, 5.75), (5.9, 5.1))


def rear_back(x, b, c):
    a = np.abs(x)
    front = .62 - .1 * np.exp(-((a - 3.55) / 1.2) ** 2) + .1 * step(a, 5.2, 5.9) - .3 * step(a, 5.9, 6.5) - .04 * b + .1 * np.exp(-((b - 1.4) / 1.2) ** 2)
    o = smax(smax(smax(c - front, a - R_HALF(b), .4), b - 5.75, .4), smax(-.45 - c, -.4 - b, .15), .2)
    f = c > 0
    return o + (line_at(SMILE(a, b)) + sum(line_at(e(a, b)) for e in R_WING)) * f


ARMREST = box((-1.04, 1.04), (.55, 5.55), .12)
split = lambda x, b, c, s, at: smax(rear_back(x, b, c), s * (at - x) + .012, .05)
hollow = lambda f: lambda x, b, c: smax(f(x, b, c), -smax(ARMREST(x, b) - .02, .1 - c, .05), .05)
sides = {'rear_seat_back': lambda x, b, c: split(x, b, c, 1, 1.3), 'rear_seat_back_r': hollow(lambda x, b, c: split(x, b, c, -1, 1.3))}      # the wide part holds the armrest and is on the right
rh = lambda x0: lambda x, b, c: smax(smax(smax(np.abs(x - x0) - 1.28 + .07 * (b - 6.7) ** 2, np.abs(c - .1 - .07 * (b - 6.6) + .12 * np.maximum(b - 7.1, 0) ** 2) - .5 + .08 * (b - 6) + .08 * ((x - x0) / 1.1) ** 2, .42), b - 7.95 + .14 * (x - x0) ** 2, .55), 5.92 - b, .3)
middle_rest = lambda x, b, c: smax(smax(np.abs(np.hypot(b - 6.55, (c + .1) * 1.0) - .55) - .24, 6.62 - b, .25), np.abs(x) - 1.28 + .1 * (b - 7) ** 2, .3)      # low, and rolled over the edge of the backrest
for n, f in sides.items():
    x = (1.3, 6.5) if n == 'rear_seat_back' else (-6.5, 1.3)
    bits = [sculpt('v', f, x, (-.5, 5.9), (-.6, 1.0), cloth, .06, .15, R_BACK, [([(x[0] - 1, -1), (x[1] + 1, -1), (x[1] + 1, 5.45), (x[0] - 1, 5.45)], 'z', -2, -.33, carpet)])]
    e = 1 if n == 'rear_seat_back' else -1
    bits += [seam(rear_back, [(e * p, q) for p, q in soften(l)], 'z', 2, 0, thread, place=R_BACK) for l in (SMILE, *R_WING)]
    for x0 in (3.6,) if e > 0 else (-3.6, 0):
        bits.append(sculpt('v', rh(x0) if x0 else middle_rest, (x0 - 1.4, x0 + 1.4), (5.7, 8.1), (-.95, .9), cloth, .05, .15, R_BACK))
        bits += [pipe([tuple(R_BACK(np.array([(x0 + s * .5, b, .02)]))[0]) for b in (5.3, 6.75)], .06, chrome, 12) for s in (1, -1)] + [pipe([tuple(R_BACK(np.array([(x0 + s * .5, b, .02)]))[0]) for b in (5.68, 5.84)], .15, panel, 16) for s in (1, -1)]
    for x0 in (3.6,) if e > 0 else (-3.6, 0):                                             # covers of the anchors for child seats, on the back
        bits.append(loft('v', [[tuple(R_BACK(np.array([(x0 + p, b, c)]))[0]) for p, b in ((-.28, 4.1), (.28, 4.1), (.28, 4.75), (-.28, 4.75))] for c in (-.42, -.485)], panel))
    if e < 0:
        bits.append(sculpt('v', lambda x, b, c: smax(smax(ARMREST(x, b) + .01, c - .62 + .04 * b + .05 * x * x, .14), .05 - c, .05), (-1.15, 1.15), (.5, 5.6), (0, .8), insert, .06, .1, R_BACK))
    join(n, bits)
join('rear_seat', [sculpt('v', bench, (-6.6, 6.6), (3, 5.6), (-24.1, -18.0), cloth, .07, .1)] + [seam(bench, p, 'y', 6.5, 4, thread) for l in (R_SEAM, *R_EDGE) for p in twin(soften(l))] +
     [seam(bench, [(x, 4.75) for x in np.linspace(-5.9, 5.9, 40)], 'z', -17, -20, thread)] + [block((-5.3, 5.3), (4.33, 4.6), (-23.6, -20.5), black, .1)])


# ---- door panels. How far in they reach is a map over the door: a band below the window, the cloth, the armrest that grows out of it, and the hollow of the pocket
SILL = curve((-4, 9.42), (-5.6, 9.52), (-10, 9.92), (-16, 10.4), (-21, 10.77), (-25.5, 11.1))
key, white, mark = m.material('switch_key', (.02, .02, .022), 0, .35), m.material('switch_mark', (.7, .71, .72), 0, .6), m.material('switch_lamp', (.16, .17, .17), 0, .4)
bezel, paint = m.material('handle_bezel', (.24, .245, .26), .2, .45), m.material('paint', (.82, .83, .83), 0, .22)
dense = lambda p, n=8: np.array([q for i, j in zip(p, np.roll(p, -1, 0)) for q in i + (j - i) * np.linspace(0, 1, n, endpoint=False)[:, None]])


def door(name, edge, cloth_edge, arm, handle, mound, scoop, slot, switches, zs):
    """All outlines are in z and y. `arm` is the armrest: a nearly level plate with the switches and a cup behind them, and a silver edge that runs up to the front and turns in to the door.
    `mound`: the speaker, `scoop`: the hollow beside it, with the `slot` of the pocket if it has one. `switches`: what is on the plate of the left and of the right door."""
    a = arm
    WALL = 7.1

    behind_arm = lambda z, more=0: step(-z, -a.start - .12 + more, -a.start + more)

    def reach(y, z):
        """How far in the door is, without the armrest."""
        up, k = np.maximum(y - a.cloth, 0), behind_arm(z)
        shelf = a.out + (7.16 - a.out) * (1 - np.exp(-up / .3)) + .3 * step(up, .8, 3.4)      # behind the armrest the cloth forms a soft ledge
        fade = step(-z, -a.end - .9, -a.end)
        top = shelf + (7.4 - shelf) * np.maximum(fade, 1 - k)
        under_it = a.out + .05 * np.minimum(((y - a.cloth + .3) / .3) ** 2, 1) + 1.0 * (1 - k) + np.maximum(a.low(z) - y, 0) * 2.2
        sill = -.07 * step(y - SILL(z), -1.35, -1.05) + .16 * step(y - SILL(z), -.3, .1) ** 2
        base = WALL + a.deep * (1 - step(-z, -a.start - .3, -a.start + .5)) * step(y, 6.2, 7) * (1 - step(y, 8.3, 9.3)) + .12 * step(a.low(z) - y, 0, .5) - .16 * step(-mound(z, y), -.35, .1) + .26 * step(-scoop(z, y), -.1, .3) + sill
        return smin(base, smax(top, under_it, .16), .17)

    def f(x, y, z):
        d = field(x, y, z)
        rest = smax((y - a.plate(z) - TAN * (x - a.mid)) * COS_, (a.outer(z) + .07 + np.maximum(a.low(z) - y, 0) * 2.2 - x) * .6, .05) + 2 * behind_arm(z, .13)
        o = smin((reach(y, z) - x) * .8, rest, .1)
        o = smax(smin(o, -d - .4, .1), d + .21, .05)                                   # never thinner than 19 mm, also where the door leans in below the window
        o = smax(smax(o, edge(z, y), .12), y - SILL(z) - .1, .1)
        return smax(o, x - reach(y, z) - .5, .03)

    turn = lambda e: [(y, z) for z, y in e.points]
    at = lambda z, y: float(reach(np.float64(y), np.float64(z)))
    far = lambda z: at(z, float(a.plate(z)) + .2) - .03                             # where the plate meets the door
    pz, cz = np.linspace(a.tip - .1, a.rear, 30), np.linspace(a.rear - .05, a.start + .12, 14)
    plate_edge = [(far(z) - .2 * max(0, 1 - (z - a.rear) / .22) ** 2, z) for z in pz]
    plate = [(float(a.inner(z)) - .06, z) for z in pz[::-1]] + plate_edge
    cup = [(float(a.inner(z)) + .02, z) for z in cz[::-1]] + [(far(z) - .03 - (far(z) - float(a.inner(z)) - .1) * ((a.rear - z) / (a.rear - a.start)) ** 4, z) for z in cz]
    hz, hy = handle                                                                 # the handle's lower rear corner. Its outlines are the same on all doors
    shape = lambda p: [(hz + z, hy + y) for z, y in p]
    frame = outline(shape([(2.08, .53), (1.95, .64), (1.0, .83), (0, .95), (-.03, .5), (0, .01), (1.2, -.16), (1.42, -.15)]), 4, .12)
    hole = outline(shape([(1.8, .48), (.9, .66), (.15, .74), (.15, .11), (1.3, -.04), (1.47, .02)]), 4, .14)

    def spot(z, n, h=0):
        """A point on the plate: at z along the car, `n` up its slope from the middle, and `h` above it."""
        return a.mid + n * COS_ - h * SIN_, float(a.plate(z)) + n * SIN_ + h * COS_, z

    def controls(layout, side):
        """The holes for the window switches, and the keys. `side`: 1 on the left door, -1 on the right one, where the letters run the other way."""
        holes, keys = [], []
        for kind, z0, *more in layout:
            on = lambda t, n, h=0: spot(z0 - t, n, h)
            if kind == 'well':                                                      # a hollow with one switch, or two side by side
                w, middles = (.2, (-.1, .1)) if more[0] == 2 else (.125, (0,))
                holes.append(([on(p, n)[::2] for p, n in ((-.255, -w), (.255, -w), (.255, w), (-.255, w))], 'y', on(.255, -w)[1] - .15, 8.6, None))
                keys.append(loft('v', [[on(p, n, h) for p, n in ((-.29, -w - .02), (.29, -w - .02), (.29, w + .02), (-.29, w + .02))] for h in (-.17, -.12)], black))
                for n in middles:                                                   # the switch fills the rear of the hollow, and its front edge stands up a little
                    rows = ((-.06, -.13), (-.06, .012), (-.03, .025), (.05, .012), (.15, -.004), (.245, .0), (.245, -.13))
                    keys.append(loft('v', [[on(p, n + e * .09, h) for p, h in rows] for e in (-1, 1)], key))
                    keys.append(loft('v', [[on(p, n + q, h) for p, q in ((.0, -.022), (.016, -.022), (.016, .022), (.0, .022))] for h in (.012, .026)], mark))
                if more[0] == 1:
                    keys.append(text('AUTO', .055, lambda a, b, h: on(.15 - b, side * -a, .001 + h), white, .003))
            elif kind == 'button':
                ring = lambda g, h: [on(p * (.075 - g), .07 + n * (.16 - g), h) for p, n in ((-1, -.8), (-1, .8), (-.6, 1), (.6, 1), (1, .8), (1, -.8), (.6, -1), (-.6, -1))]
                keys += [loft('v', [ring(-.012, -.03), ring(-.012, .004)], black), loft('v', [ring(0, -.03), ring(0, .014), ring(.018, .026)], key)]
                p = lambda c: lambda a, b, h: on(-b, .07 + side * -(c + a), .027 + h)
                if more[0] == 'locks':
                    for c, open_ in ((-.08, 1), (.08, 0)):                          # an open and a closed padlock
                        q = p(c)
                        keys.append(loft('v', [[q(u, v, h) for u, v in ((-.024, -.03), (.024, -.03), (.024, .008), (-.024, .008))] for h in (0, .003)], white))
                        keys.append(pipe([q(.017 * math.cos(t) + .017 * open_, .008 + .024 * math.sin(t), .001) for t in np.linspace(.5 if open_ else 0, math.pi, 9)], .004, white, 5))
                else:                                                               # a window, crossed out
                    q = p(0)
                    keys += [pipe([q(u, v, .001) for u, v in l], .004, white, 5) for l in (((-.04, -.026), (.04, -.026), (.04, .026), (-.018, .026), (-.04, 0), (-.04, -.026)), ((-.05, .038), (.05, -.038)), ((-.05, -.038), (.05, .038)))]
            else:
                keys.append(text(more[0], .07, lambda a, b, h: on(-b, side * -a, .002 + h), white, .003))
        return holes, keys

    def build(holes):
        cuts = [*holes, (turn(hole), 'x', 5, 7.75, None), (cup, 'y', float(a.plate(a.start)) - .45, 8.6, None), (turn(frame), 'x', 5, 7.45, bezel), (plate, 'y', float(a.plate(a.rear)) - .3, 8.4, black), (turn(cloth_edge), 'x', 5, 7.45, soft),
                (turn(mound), 'x', 5, 7.6, black)] + ([(turn(slot), 'x', 5, 7.9, black)] if slot else [])
        parts = [sculpt('v', f, (6.0, 8.7), (3.1, 11.1), zs, panel, .05, .3, None, cuts)]
        def along_edge(line, z0, z1):
            z = np.linspace(z0, z1, 400)
            p = np.stack([line(z), a.top(z), z], 1)
            way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, ::2], axis=0), axis=1))])
            return np.stack([np.interp(np.linspace(0, way[-1], 56), way, p[:, i]) for i in range(3)], 1)

        rows = []                                                                   # the silver edge: its flat upper side, its face, and back below it. In front it turns in to the door
        for i, o in zip(along_edge(a.inner, a.start + .012, a.tip - .06), along_edge(a.outer, a.start + .012, a.tip + .04)):
            way, low = i - o, min(float(a.low(o[2])), o[1] - .2)
            inward = way / np.linalg.norm(way)
            bevel = .2 * float(step(o[2], a.start + .5, a.start + 2.4))              # the lower edge is slanted in front
            turned_in = lambda d, y: (o[0] + inward[0] * d, y, o[2] + inward[2] * d)
            rows.append([(i[0], i[1] - .15, i[2]), (i[0], i[1] - .01, i[2]), tuple(i - way * .1 + (0, .012, 0)), tuple(o + way * .3 + (0, .002, 0)), tuple(o + way * .12 - (0, .02, 0)), turned_in(.012, o[1] - .05), (o[0], o[1] - .1, o[2]), turned_in(.0, (o[1] - .1) * .5 + (low + bevel) * .5), (o[0], low + bevel + .05, o[2]), turned_in(.01, low + bevel), turned_in(.06 + .25 * bevel, low), turned_in(.3, low + .03)])
        parts.append(loft('v', rows, satin, 75))
        parts.append(pipe([(x - .004, float(a.plate(z)) + TAN * (x - a.mid) + .003, z) for x, z in plate_edge[:-1]] + [(x, float(a.plate(a.rear)) + TAN * (x - a.mid) + .003, a.rear) for x in np.linspace(plate_edge[-1][0], float(a.inner(a.rear)), 5)], .011, black, 6))
        for e in (cloth_edge, frame):
            ring = dense(np.array(e.points))
            free = frame(*ring.T) > .012 if e is cloth_edge else np.full(len(ring), True)      # the handle covers the rest of the seam
            first = int(np.argmax(~free)) if not free.all() else 0
            ring, free = np.roll(ring, -first, 0), np.roll(free, -first)
            for run in np.split(np.arange(len(ring)), np.nonzero(np.diff(free.astype(int)))[0] + 1):
                if free[run[0]] and len(run) > 3 and np.linalg.norm(np.diff(ring[run], axis=0), axis=1).sum() > .2:
                    kept = [ring[run[0]]]
                    for q in ring[run[1:]] if not free.all() else np.vstack([ring[run[1:]], ring[:1]]):
                        if np.linalg.norm(q - kept[-1]) > .045:
                            kept.append(q)
                    parts.append(pipe([(at(z, y) - .007, y, z) for z, y in kept], .012, black, 6))
        q = np.array(hole.points)
        (z0, y0), (z1, y1) = q.min(0), q.max(0)
        X = at(hz + 1, hy + .4) - 7.1                                                # how much deeper the door is here
        parts.append(block((7.55 + X, 7.72 + X), (y0 - .1, y1 + .1), (z0 - .1, z1 + .1), black, .03))                         # the bowl behind the handle
        top, foot = curve((.17, .49), (.5, .48), (.64, .41), (.78, .3), (1.0, .21), (1.25, .15), (1.5, .11)), curve((.17, .11), (1.5, -.03))
        rows = []                                                                   # the lever: wide and leaning back at its hinge, and thin at its tip
        for u in 1.5 - 1.33 * np.linspace(0, 1, 30) ** 1.15:
            lo, hi, back_ = float(foot(u)), float(top(u)), .05 + .28 * float(step(-u, -1.1, -.3))
            if u > 1.44:
                lo, hi = lo + .03, hi - .03
            rows.append([(7.1 + X + x, hy + y, hz + u) for x, y in ((.05, lo), (-.015, lo + .04), (.22 * back_, lo + .6 * (hi - lo)), (back_, hi), (back_ + .08, hi - .03), (.14, lo + .04))])
        parts.append(loft('v', rows, satin, 60))
        parts.append(block((7.1 + X, 7.5 + X), (hy + .5, hy + .73), (hz + .17, hz + .58), black, .05))                        # the lock, red while it is open
        parts.append(block((7.092 + X, 7.3 + X), (hy + .52, hy + .71), (hz + .5, hz + .565), red, .01))
        lo, hi = np.array(mound.points).min(0), np.array(mound.points).max(0)
        for y in np.arange(lo[1] + .07, hi[1] - .04, .062):
            row = [z for z in np.linspace(lo[0], hi[0], 80) if mound(np.float64(z), np.float64(y)) < -.05]
            if row:
                parts.append(seam(f, [(y, row[0]), (y, row[-1])], 'x', 5.5, 8.2, panel, .01))
        return parts

    holes, keys = controls(switches[0], 1)
    join(name, build(holes) + keys)
    holes, keys = controls(switches[1], -1)
    right = join('v', build(holes) + keys)
    moved(right, (0, 0, 0), name + '_r', True)
    bpy.data.objects.remove(right)


def arm(top, low, outer, inner, mid, **more):
    """An armrest: the height of its silver edge, the lower end of that, and how far in it reaches, on its outer and inner side, all along the car. `mid`: the middle of the plate across the car."""
    top, low, outer, inner = (curve(*q) for q in (top, low, outer, inner))
    return SimpleNamespace(top=top, low=low, outer=outer, inner=inner, mid=mid, plate=lambda z: top(z) - TAN * (inner(z) - mid) - .035, **more)


TAN, COS_, SIN_ = .3, .958, .287                                                    # how the plates lean
FRONT_ARM = arm(((-9.95, 6.73), (-9.41, 6.88), (-8.75, 7.08), (-8.2, 7.28), (-7.62, 7.5), (-7.18, 7.65), (-6.9, 7.74), (-6.5, 7.8)),
                ((-9.95, 6.22), (-8.95, 6.36), (-8.35, 6.62), (-7.57, 6.88), (-6.95, 7.06), (-6.65, 7.18), (-6.5, 7.28)),
                ((-9.95, 6.47), (-9.17, 6.5), (-8.3, 6.58), (-7.46, 6.68), (-7.0, 6.85), (-6.74, 7.05), (-6.53, 7.33), (-6.3, 7.9)),
                ((-9.95, 6.7), (-9.77, 6.78), (-8.95, 6.8), (-8.65, 6.7), (-8.05, 6.72), (-7.45, 6.82), (-7.0, 7.02), (-6.82, 7.12), (-6.62, 7.27)), 7.0, deep=.15, out=6.47, cloth=6.66, tip=-6.56, rear=-8.86, start=-9.93, end=-13.7)
REAR_ARM = arm(((-19.45, 6.53), (-18.84, 6.64), (-18.3, 6.84), (-17.62, 7.06), (-17.01, 7.27), (-16.59, 7.45), (-16.32, 7.56), (-16.05, 7.6)),
               ((-19.45, 5.85), (-18.59, 5.93), (-17.85, 6.2), (-16.95, 6.53), (-16.4, 6.74), (-16.2, 6.86), (-16.05, 6.98)),
               ((-19.45, 6.3), (-18.82, 6.32), (-17.9, 6.41), (-17.25, 6.5), (-16.75, 6.63), (-16.41, 6.83), (-16.15, 7.2), (-15.9, 7.8)),
               ((-19.45, 6.55), (-19.25, 6.66), (-18.35, 6.69), (-18.05, 6.6), (-17.33, 6.66), (-16.64, 6.83), (-16.4, 6.97), (-16.22, 7.13)), 6.87, deep=.06, out=6.3, cloth=6.42, tip=-16.18, rear=-18.25, start=-19.4, end=-23.1)
door('front_door_panel', outline([(-4.75, 9.9), (-4.68, 5.2), (-4.85, 4.2), (-5.35, 3.8), (-9.4, 3.42), (-11.5, 3.3), (-12.2, 3.5), (-12.95, 4.5), (-13.75, 5.9), (-14.55, 7.9), (-15.12, 9.6), (-15.12, 11.6)], 2),
     outline([(-9.86, 8.87), (-14.1, 9.27), (-14.3, 9.1), (-14.05, 8.5), (-13.6, 7.5), (-13.3, 6.95), (-13.28, 6.6), (-12.85, 6.18), (-9.94, 6.2), (-9.94, 6.8), (-9.7, 7.1), (-9.25, 7.4), (-8.55, 7.86), (-9.8, 7.95)], 5, .07),
     FRONT_ARM, (-9.9, 7.95), outline([(-5.12, 5.0), (-5.4, 5.25), (-6.0, 5.3), (-6.5, 4.95), (-6.95, 4.35), (-7.15, 3.85), (-6.95, 3.72), (-5.5, 3.95), (-5.15, 4.2)], 2), outline([(-6.9, 6.6), (-8.2, 6.2), (-9.1, 5.9), (-9.45, 5.3), (-9.1, 4.6), (-8.7, 4.2), (-7.4, 4.05), (-7.0, 4.7)], 3),
     outline([(-7.3, 4.16), (-7.55, 4.72), (-7.9, 4.8), (-8.6, 4.74), (-8.8, 4.5), (-8.6, 4.24), (-8.2, 4.16)], 2),
     ([('button', -7.27, 'window'), ('button', -7.48, 'locks'), ('well', -7.85, 2), ('well', -8.38, 2), ('text', -8.7, 'ALL AUTO')], [('button', -7.45, 'locks'), ('well', -8.1, 1)]), (-15.2, -4.6))
door('rear_door_panel', outline([(-15.75, 11.9), (-15.72, 4.0), (-15.85, 3.4), (-16.2, 3.15), (-18.7, 3.12), (-20.6, 3.25), (-21.7, 3.7), (-22.35, 4.5), (-23.07, 5.87), (-23.3, 6.58), (-24.08, 7.75), (-24.66, 9.08), (-24.95, 10.47), (-24.97, 12.1)], 2),
     outline([(-19.24, 9.45), (-24.2, 10.12), (-24.38, 9.95), (-24.02, 8.7), (-23.58, 7.88), (-22.78, 6.85), (-22.72, 6.5), (-22.2, 5.81), (-19.41, 5.83), (-19.41, 6.5), (-19.2, 6.85), (-18.6, 7.52), (-17.93, 8.3), (-19.2, 8.5)], 5, .07),
     REAR_ARM, (-19.28, 8.5), outline([(-15.93, 4.4), (-16.15, 4.62), (-16.75, 4.6), (-17.3, 4.2), (-17.42, 3.95), (-16.85, 3.45), (-16.2, 3.27), (-15.95, 3.4)], 2), outline([(-16.0, 6.6), (-17.6, 5.9), (-18.5, 5.6), (-18.95, 5.2), (-18.8, 4.7), (-17.8, 4.5), (-17.3, 4.9), (-16.0, 5.0)], 3),
     None, ([('well', -17.39, 1)],) * 2, (-24.95, -15.65))
# the painted inner side of the doors, which shows beside the panels
for name, edge, zs in (('front_door_frame', [(-4.95, 8.6), (-4.85, 3.4), (-5.4, 2.95), (-14.6, 2.95), (-15.15, 3.4), (-15.2, 9.0), (-12, 8.7)], (-15.3, -4.8)), ('rear_door_frame', [(-15.75, 9.0), (-15.7, 3.4), (-16.2, 2.95), (-20.8, 2.95), (-21.9, 3.3), (-22.5, 4.3), (-23.3, 5.8), (-24.2, 7.4), (-24.6, 8.6), (-24.6, 9.1)], (-24.9, -15.6))):
    e = outline(edge, 2)
    one = sculpt(name, lambda x, y, z: smax(smax(np.abs(field(x, y, z) + .42) - .05, e(z, y), .05), 6.0 - x, .02), (6.6, 8.7), (2.85, 10.8), zs, paint, .09, .15)
    lip = seam(lambda x, y, z: -.32 - field(x, y, z), [(y, z) for z, y in e.points[::2]], 'x', 6.2, 9, paint, .14, closed=True, sink=.5)
    one = join(name, [one, lip])
    moved(one, (0, 0, 0), name + '_r', True)

# ---- headliner and the covers of the pillars: one shell inside the body, open at the windows
WIN = outline([(-1.0, 9.0), (-4.7, 9.3), (-10, 9.8), (-16, 10.3), (-21, 10.7), (-24.6, 10.95), (-25.9, 11.25), (-27.0, 12.05), (-27.1, 12.35), (-26.6, 12.6), (-24.7, 13.22), (-21.6, 13.8), (-18, 14.02), (-15, 13.95), (-12.2, 13.6), (-10.3, 13.08), (-7.1, 11.95), (-4.6, 10.8), (-2.2, 9.75)], 2, .16)
both = lambda p: p + [(-x, y) for x, y in p[::-1] if x > 0]
PANE = outline(both([(0, -.3), (5.4, -.8), (6.9, -1.4), (6.95, -3.7), (6.62, -5.5), (6.2, -7.5), (5.8, -9.4), (5.2, -9.6), (3, -9.2), (0, -9.0)]), 1)
HATCH = outline(LINING_EDGE, 0)
def between(p, lo, hi):
    """The part of an outline between two places along the car."""
    for at, k in ((lo, 1), (hi, -1)):
        q = []
        for (z0, y0), (z1, y1) in zip(p, np.roll(p, -1, 0)):
            if k * (z0 - at) >= 0:
                q.append((z0, y0))
            if (z0 - at) * (z1 - at) < 0:
                q.append((at, y0 + (y1 - y0) * (at - z0) / (z1 - z0)))
        p = np.array(q)
    return [(y, z) for z, y in p]


HOLLOW = box((.98, 5.02), (-11.5, -8.4), .25)                                      # where the sun visors lie in the headliner, on both sides


def roof_depth(x, y, z):
    """How far below the skin the headliner's visible side is. At the corners of the liftgate it runs on into the covers of the rear pillars."""
    usual = .66 - .16 * step(-HOLLOW(np.abs(x), z), -.06, .14) + lining(x, y, z)
    k = step(np.abs(x), 3.9, 5.0) * step(-z, 22.0, 23.4)
    return usual * (1 - k) + (.4 + .42 * step(-z, 23.5, 25.0)) * k


def liner(x, y, z):
    d, inner = field(x, y, z), roof_depth(x, y, z)
    outer = np.minimum(.2 + lining(x, y, z), inner - .15)
    low = np.where(np.abs(z + 15.42) < .55, 9.4, np.where(z < -24.0, 12.5, SILL(z) + .1))
    return smax(smax(np.maximum(d + outer, -d - inner) * .9, low - y, .05), np.maximum(z + 2.1, -25.5 - z), .05)


REAR_HOLE = [(y, z) for y, z in between(WIN.points, -27.2, -15.9) if y < 13 or z < -16.8] + [(13.97, -16.75), (13.85, -16.45), (13.6, -16.36)]
REAR_HOLE = [REAR_HOLE[i] for i in np.argsort([-math.atan2(y - 12.2, z + 20) for y, z in REAR_HOLE])]      # the pillar between the doors leans back
holes = [(PANE, 'y', 9, 16, None), (HATCH, 'y', 9, 16, None)] + [(between(WIN.points, a, b), 'x', -9, 9, None) for a, b in ((-14.95, -4.95), (-4.55, -.9))] + [(REAR_HOLE, 'x', -9, 9, None)]


roof = [sculpt('v', liner, (-8.3, 8.3), (9.3, 14.9), (-33.2, -2.1), light, .1, .07, None, holes)]
for i, (a, b) in enumerate(((-14.93, -5.0), (-22.65, -16.8))):                         # the seals of the doors run on along the edge of the headliner
    top = np.array(between(WIN.points, a, b))
    top = top[top[:, 0] > SILL(top[:, 1]) + .12]
    top = top[np.argsort(top[:, 1])]
    top = np.vstack([top, [(13.97, -16.75), (13.85, -16.47)], [(h, -15.92 - .46 * (h - 10.3) / 3.3) for h in np.linspace(13.6, 10.55, 14)]] if i else [[(h, a) for h in np.linspace(10.6, top[0, 0], 14)[:-1]], top])
    line_ = np.array([(next(x for x in np.arange(8.4, 3, -.01) if field(x, y - .03, z) < -.27), y - .03, z) for y, z in top])
    roof += [pipe([(s * x, y, z) for x, y, z in line_], .07, black, 8) for s in (1, -1)]
join('headliner', roof)
FOOT = curve((2.6, -12.3), (3.5, -12.5), (4.5, -13.15), (5.9, -13.95), (7.9, -14.75), (9.0, -15.05), (10.2, -15.12))      # the front edge of the cover between the doors: below it widens along the front door
for s, e in ((1, ''), (-1, '_r')):
    sculpt('pillar_cover' + e, lambda x, y, z: smax(smax(np.maximum(field(x, y, z) + .2, 7.1 + .1 * step(-y, -10, -4) - .12 * step(y, 9, 11) - s * x), np.maximum(-15.72 - .25 * step(-y, -10.2, -9.0) - z, (z - FOOT(y)) * .88), .1), smax(2.6 - y, y - 11, .05), .08), tuple(sorted((s * 6.9, s * 8.4))), (2.55, 10.8), (-16.1, -12.2), panel, .06, .08, None, [([(9.72, -16.3), (9.35, -14.6), (11.2, -14.6), (11.2, -16.3)], 'x', *((0, 9) if s > 0 else (-9, 0)), light)])      # its upper part is light
DOWN = np.arange(15, 8, -.01)
CEIL = lambda x, z: float(DOWN[np.argmax(field(x, DOWN, z) < -.45)])
# each handle lies folded against the roof, above the edge of the window: a flat grip, and at both ends the cap that it turns in
WIN_TOP = curve((-24.7, 13.22), (-21.6, 13.8), (-18, 14.02), (-15, 13.95), (-12.2, 13.6), (-10.3, 13.08))
RAIL = lambda z: next(x for x in np.arange(7.5, 3, -.02) if CEIL(x, z) > WIN_TOP(z) + .06)


def folded(s, a):
    def on(inward, z, h):
        x = RAIL(z) - inward
        return s * x, CEIL(x, z) - h, z
    grip = pipe(smooth_line([on(.12, a - .06, .04), on(.22, a - .08, .05), on(.4, a - .22, .05), on(.45, a - .75, .05), on(.4, a - 1.28, .05), on(.22, a - 1.42, .05), on(.12, a - 1.44, .04)], .08), .065, light, 12)
    caps = [pipe([on(.1, z - .13, .03), on(.1, z + .13, .03)], .085, light, 12) for z in (a - .06, a - 1.44)]
    return [grip, *caps]


join('grab_handles', [q for s in (1, -1) for a in (-12.6, -19.6) for q in folded(s, a)])

# ---- carpet, with the slope for the feet in front, and the floor and the sides of the cargo area
def ground(x, z, foam=.24):
    a = np.abs(x)
    return 2.44 + foam * step(z, -7.8, -6.9) * step(a, 1.0, 1.6) + .85 * (1 - step(a, .75, 1.5)) + 2.6 * step(z, -5.7, -4.05) ** 1.3 + .55 * step(a, 6.75, 7.15) * (z < -4) + 1.0 * step(-z, 18.6, 19.4)


LOOSE = box((-5.3, -1.62), (-6.7, -3.9), .1)                                       # the part of the carpet that folds back, beside the console on the right
floor_mat = lambda x, y, z: smax(smax(np.maximum((y - ground(x, z)) * .55, np.maximum(ground(x, z) - .16 - .9 * step(z, -6.2, -5) * step(np.abs(x), .95, 1.4), 2.27) - y), np.abs(x) - 7.35, .04), smax(z + 4.12, -19.5 - z, .02), .04)
join('carpet', [sculpt('v', floor_mat, (-7.4, 7.4), (2.2, 6.0), (-19.6, -4.05), carpet, .08, .12, None, [([(x, z) for x, z in LOOSE.points], 'y', 1, 7, None)]), block((-7.2, 7.2), (5.0, 7.6), (-4.28, -4.1), carpet, .05)])
sculpt('carpet_corner', lambda x, y, z: smax(smax(floor_mat(x, y, z), (ground(x, z) - .1 - .16 * step(z, -6.3, -5.4) - y) * .5, .02), LOOSE(x, z) + .012, .04), (-5.35, -1.6), (2.2, 5.3), (-6.75, -4.0), carpet, .04, .04)
# below it: felt on the slope, a block of white foam on the floor, and the hose that lets the water out of the air conditioner
under = lambda x, z: np.maximum(ground(x, z - .45, 0) - .16, 2.4)
felt, foam = m.material('felt_seat', (.11, .108, .115), 0, 1), m.material('floor_foam', (.78, .78, .77), 0, .8)
HOLE = (-3.5, -4.72)


def metal(x, z):
    """The body's floor there, as in chassis.py, without its ribs: lower in the part below the feet."""
    low = step(x, -5.75, -5.6) * (1 - step(x, -3.0, -2.85))
    return 2.25 - .25 * low + np.maximum(2.6 * step(z, -5.7, -4.05) ** 1.3 - .9 * step(z, -6.2, -5), 0) * (1 - low) + 2.2 * low * step(z, -4.9, -4.05) ** 1.6


felt_top = lambda x, z: np.maximum(under(x, z), metal(x, z) + .12 + .2 * step(z, -5.6, -5.0))
hy = float(under(np.float64(HOLE[0]), np.float64(HOLE[1]))) - .1
slant = np.array((0, .72, -.69))
hub = np.array((HOLE[0], hy, HOLE[1]))
FOAM = outline([(-2.55, -5.05), (-2.95, -4.98), (-3.05, -4.76), (-3.28, -4.72), (-3.36, -4.92), (-3.5, -4.98), (-3.66, -4.9), (-3.72, -4.6), (-4.6, -4.62), (-5.2, -5.1), (-5.2, -6.5), (-2.35, -6.5)], 1, .08)
round_hole = [(HOLE[0] + .27 * math.cos(t), HOLE[1] + .2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
sculpt('floor_insulation', lambda x, y, z: smax(smax((y - felt_top(x, z)) * .5, np.maximum(LOOSE(x, z) - .1, z + 4.08), .03), np.maximum(felt_top(x, z) - .3, metal(x, z) + .05) - y, .02), (-5.45, -1.5), (2.0, 5.2), (-6.8, -4.0), felt, .06, .06, None, [(round_hole, 'y', 1, 7, None)])
plug = (-3.98, -4.86)
top_foam = lambda x, z: under(x, z) + .1
sculpt('floor_foam', lambda x, y, z: smax((y - top_foam(x, z)) * .5, under(x, z) - .08 - y, .02), (-5.4, -2.2), (2.2, 4.4), (-6.65, -4.4), foam, .05, .1, None, [([(x, z) for x, z in FOAM.points], 'y', 1, 7, 'only')])
sheet = sculpt('v', lambda x, y, z: smax(smax((y - under(x, z) + .1) * .5, np.hypot(x - HOLE[0], z - HOLE[1]) - .45, .03), under(x, z) - .4 - y, .02), (-4.0, -3.0), (2.0, 4.8), (-5.25, -4.2), paint, .05, .15)
cap = np.array((plug[0], float(top_foam(np.float64(plug[0]), np.float64(plug[1]))), plug[1]))
join('floor_patch', [sheet, pipe([cap + slant * h for h in (-.1, .02, .035)], [.21, .21, .17], foam, 24), pipe([cap + slant * h for h in (-.1, .03, .042)], [.14, .14, .12], black, 24), pipe([cap + slant * h for h in (.02, .055)], [.03, .025], m.material('plug_yellow', (.7, .7, .03), 0, .5), 12)])
join('drain_grommet', [pipe([hub + slant * h for h in (-.1, .02, .06, .1)], [.2, .2, .17, .13], black, 28)])
hose = smooth_line([hub + slant * -.06, hub + slant * .12, hub + slant * .3 + (.04, .05, 0), hub + slant * .42 + (.22, .16, .02), (-2.98, hy + .78, -4.58), (-2.6, hy + .98, -4.48), (-2.25, 4.4, -4.5), (-2.0, 4.6, -4.62)], .08)
join('drain_hose', [pipe(hose, .1, black, 16)])
# the plastic panels at the sides of the console, by the feet: each runs forward from an upright seam, curves down to a point, and stands on the carpet
SIDE_PANEL = outline([(-6.6, 2.55), (-6.6, 5.5), (-6.1, 5.38), (-5.72, 5.0), (-5.42, 4.4), (-5.0, 4.05), (-4.72, 3.65), (-4.8, 3.3), (-5.3, 2.85), (-5.9, 2.6)], 2, .1)
bend_in = lambda z: .12 * step(z, -5.8, -4.7)
one = sculpt('v', lambda x, y, z: smax(smax(SIDE_PANEL(z, y), (ground(1.7, z) - y) * .5, .02), np.abs(x + 1.42 - bend_in(z)) - .13, .04), (-1.6, -1.1), (2.5, 5.6), (-6.65, -4.6), panel, .035, .2)
clips = [block((-1.47, -1.36), (y - .09, y + .09), (-6.62, -6.5), black, .02) for y in (3.1, 4.1, 5.0)]
one = join('console_side_panel_r', [one, *clips])
moved(one, (0, 0, 0), 'console_side_panel', True)

kick = lambda x, y, z: smax(smax(smax(outline([(2.4, -4.0), (2.4, -5.5), (3.4, -5.3), (4.5, -4.98), (6.5, -4.78), (9.0, -4.75), (9.0, -4.0)], 1)(y, z), 7.2 - x, .08), x - 8.3, .05), field(x, y, z) + .26, .05)
one = sculpt('kick_panel', kick, (7.1, 8.35), (2.35, 9.05), (-5.55, -3.95), panel, .07, .12)
moved(one, (0, 0, 0), 'kick_panel_r', True)


join('sill_covers', [block(tuple(sorted((s * 7.2, s * 8.05))), (2.3, 3.05), z, panel, .08) for s in (1, -1) for z in ((-14.95, -4.6), (-22.0, -15.8))])


BORDER = curve((-24, 9.4), (-26.4, 9.42), (-27.3, 9.46), (-27.9, 9.64), (-28.5, 9.9), (-29.1, 10.0), (-30.1, 9.97), (-31.4, 9.83), (-33, 9.68), (-35, 9.6))                      # carpet below, plastic above


POCKET = box((7.13, 7.7), (-26.4, -25.82), .08)                                     # the hollow with the ring that holds the cargo down


def wall(y, z):
    """How far out the side of the cargo area is."""
    low = .66 * step(-z, 24.7, 26.9) * (1 - step(y, 7.5, 9.0))                       # it bulges in over the wheel, most of all at the floor
    return 5.3 - low + .28 * np.clip(y - 7, 0, 3) ** 1.5 * .55 + (1.0 - .12 * np.clip(y - 7, 0, 3)) * step(-z - .9 * (1 - step(y, 7.1, 8.3)), 28.7, 31.0) * (1 - .7 * step(y, 9.1, 9.75)) + .1 * step(y - BORDER(z), -.5, -.1) + .17 * step(-POCKET(y, z), -.03, .1)


CORNER_R = [(4.6, -28.5), (5.18, -28.9), (5.43, -29.25), (5.84, -30.05), (6.2, -30.5), (6.46, -30.84), (6.89, -31.16), (7.02, -31.38), (7.0, -32.2), (6.74, -32.58), (5.7, -33.15), (5.35, -33.35), (4.6, -33.35)]      # the edge of the lid above the 12-volt battery, as CORNER in shapes.py: in front it swings around the wheel housing


def along(corner, ahead):
    """How far out the trim is where it follows the edge of a lid behind the wheel, and less so higher up. It gets there from `ahead` on."""
    x, far = np.array(corner[::-1]).T
    from scipy.ndimage import gaussian_filter1d
    zs = np.linspace(-35, -27.5, 301)
    far_out = np.interp(zs, far, x)
    calm = gaussian_filter1d(np.where(zs < -33, np.maximum(far_out, 5.7), far_out), 10)                            # no corners in it
    def edge(y, z):
        k = step(-z, ahead, ahead + 1.2) * (1 - .9 * step(y, 9.1, 9.75))
        return wall(y, z) + (np.interp(z, zs, calm) + .1 - wall(7.0, z)) * k
    return edge


wall_left, wall_right = along(CORNER, 29.0), along(CORNER_R, 28.0)



def cargo(x, y, z, wall=wall):
    """The side of the cargo area: it bulges over the wheel, and is wide open behind it."""
    a = np.abs(x)
    body = skin(x, y, z)
    room = smax(a - wall(y, z), body + .5 - 3 * step(-a, -6.9, -6.55) * step(-z, 31.2, 31.8), .15)      # below 0 in the cargo area. It ends short of the body, so that the trim is never thinner than 12 mm, but beside the liftgate the post does that
    o = smax(body + .24 + .14 * step(-z, 30, 31), -room, .1)                        # behind the wheel it leaves room for the taillight
    return smax(smax(o, smax(6.72 - y, y - 11.1, .1), .1), smax((z + 24.95 + .42 * (y - 7)) * .92, -34.0 - z, .1), .12)


low_part = [(6, -24), *[(float(BORDER(z)), z) for z in np.linspace(-23, -35, 30)], (6, -35)]
low_part[0] = (6, -23)
ON_REAR = lambda p: [(6.27 + .797 * u, 8.2 + v) for u, v in p]                         # a place on the flat wall, in x and y: how far outward and up from the middle of the cover for the bulbs
PANEL = ON_REAR([(-.62, -1.32), (-.64, -.85), (-.58, -.62), (-.45, -.47), (-.25, -.4), (.1, -.37), (.27, -.43), (.39, -.57), (.45, -.8), (.47, -1.32)])      # the plastic panel low in the right corner
FILLER = np.array([(8.6, 9.0, -29.0), (7.5, 8.55, -29.1), (6.72, 8.1, -29.2), (6.4, 7.5, -29.45), (6.35, 6.3, -30.1)])      # the fuel filler pipe, as in fuel.py


OPENING = [(6.08, 8.35), (6.46, 8.35), (6.5, 8.9), (6.4, 9.29), (6.12, 9.29), (6.04, 8.9)]      # the hole in the flat wall, which leads to the bulbs of the taillight


def behind(x, y, z, wall):
    """One side of the cargo area, with its post beside the liftgate."""
    x, body = np.abs(x), skin(x, y, z)
    post = smax(smax(smax(body + .34, -body - .5 - .38 * step(y, 7.2, 8.1), .12), smax(5.76 - x, z + 32.2, .1), .1), smax(smax(6.72 - y, y - 11.1, .1), -34.0 - z, .1), .1)      # the trim stays this thick where the body turns in to the rear
    flat = smax(smax(body + .38 + .06 * step(-x, -5.85, -5.7), z - rear_wall(x, y), .06), smax(5.72 - .36 * np.maximum(rear_wall(5.72, y) - z, 0) - x, smax(6.72 - y, y - 9.85, .05), .05), .1)
    front = rear_wall(x, y) + .1 * step(y - BORDER(z), -.1, .1) + 2 * np.maximum(y - 10, 0)      # near the border the post lies in line with the flat wall
    post = smin(smax(smax(post, smax(9.55 - y, y - 9.73, .03), .03), z - front, .05), flat, .04)
    bulbs = np.minimum(*(np.sqrt((x - a) ** 2 + (y - b) ** 2 + np.maximum(z - c, 0) ** 2) for a, b, c in ((6.27, 8.4, -32.84), (6.2, 9.17, -32.76))))      # room for the two bulbs of the taillight
    side = smax(cargo(x, y, z, wall), smin(rear_wall(x, y) - z, y - 9.75, .05), .05)          # the side ends at the flat wall
    low = smin(y - BORDER(z) - .05, -25.05 - z, .03)                                 # the molded panel takes over above the border
    return smax(smax(smax(smin(side, post, .1 + .25 * step(y, 7.7, 8.4)), .2 - bulbs, .04), low, .03), rear_wall(x, y) - .3 - z, .05)      # nothing of it shows behind the seal


# room below the trim for the outer end of the battery clamp, behind the wall and below the lid of the battery
CLAMP_ROOM = [([(-7.45, 6.5), (-6.4, 6.5), (-6.4, 6.94), (-7.45, 6.94)], 'z', -33.15, -31.45, None)]


def left_side(x, y, z):
    """The left side, with room behind it for the filler pipe."""
    near = 1e9
    for a, b in zip(FILLER, FILLER[1:]):
        t = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1] + (z - a[2]) * (b - a)[2]) / ((b - a) @ (b - a)), 0, 1)
        near = np.minimum(near, np.sqrt((x - a[0] - t * (b - a)[0]) ** 2 + (y - a[1] - t * (b - a)[1]) ** 2 + (z - a[2] - t * (b - a)[2]) ** 2))
    return smax(behind(x, y, z, wall_left), .56 - near, .05)


right_side = lambda x, y, z: behind(x, y, z, wall_right)


# ---- the molded panel between the border, the quarter window, and the seal of the liftgate: one smooth surface, given by how far out it is
SEAL = [place(p, p.wide + .03, p.flange + .06) for p in edge_rows() if p.x > 0]
SEAL = [q for q in SEAL if q[2] < -25.2 and q[1] > BORDER(q[2]) - .15]
LINE = lambda z: 10.35 + .1 * step(z, -30, -28) + .27 * step(z, -28.1, -27.0)       # the upper edge of the straight ledge, which rises over the opening for the seat belt


DOOR_END = curve((2.6, -20.5), (3.45, -20.85), (3.8, -21.7), (4.5, -22.3), (5.87, -23.02), (6.58, -23.26), (7.75, -24.03), (9.08, -24.6), (10.3, -24.86), (10.9, -24.8), (11.5, -24.1), (12.0, -23.75), (12.5, -23.42), (12.9, -23.15), (13.2, -22.9), (13.45, -22.55), (13.62, -22.15), (13.75, -21.6), (13.9, -20.9))      # the rear end of the rear door's panel and window, by height
QUARTER = outline([(-25.85, 11.4), (-25.45, 11.45), (-24.72, 12.45), (-24.74, 12.88), (-25.15, 12.95), (-26.5, 12.52), (-26.98, 12.32), (-26.85, 12.05)], 4, .2)      # the opening of the trim at the small window behind the door
TRIM = lambda y: DOOR_END(y) - .2                                                   # where the trim behind the door begins


def reach(y, z, depth):
    """How far out a point that deep below the skin is."""
    x = np.arange(8.6, 4, -.01)
    inner = field(x, np.full(len(x), y), np.full(len(x), z)) < -depth
    return float(x[inner.argmax()]) if inner.any() else 4.0


POCKET_AT, SLOT = (10.0, -32.0), [(-25.6, 10.3), (-27.05, 10.3), (-26.95, 10.5), (-25.6, 10.58)]      # the hollow with the screw, and the one that the belt comes out of
_low = np.array([q for q in SEAL if q[1] < 11])                                      # the lower end of the seal, from below


def ledge_x(y, z):
    """How far out the ledge above the carpet is: straight along the car, and in to the seal at its rear end."""
    y, z = np.broadcast_arrays(np.atleast_1d(np.asarray(y, float)), np.atleast_1d(np.asarray(z, float)))
    far = np.array([reach(a, b, .34) for a, b in zip(y, z)])
    ahead = -smax(-(5.4 + .154 * (y - 7) ** 1.5), -far, .1)
    end, end_x = np.interp(y, _low[:, 1], _low[:, 2]), np.interp(y, _low[:, 1], _low[:, 0])
    t = np.clip((-z - 29) / (-end - 29), 0, 1)
    x = ahead * (1 - t ** 1.7) + end_x * t ** 1.7 - .015
    x = x + (smin(7.12, far, .1) - x) * step(z, -25.9, TRIM(y))                     # in front it turns out to the door
    x = x + .15 * step(-np.hypot(y - POCKET_AT[0], (z - POCKET_AT[1]) / 1.15), -.3, -.17)
    return x + .13 * step(-outline(SLOT, 2, .15)(z, y), -.1, .06)


def ledge_rows(stations=190, n=36):
    """The ledge in lines from the carpet up to its edge, and over the edge outward."""
    rows = []
    for t in np.linspace(0, 1, stations):
        line = []
        for v in np.linspace(0, 1, n):
            z = -25.0
            for _ in range(4):                                                     # the rear end of each line is on the seal
                y = (BORDER(z) - .02 + .55 * step(z, -25.8, -24.9)) * (1 - v) + LINE(z) * v      # at the door it ends behind the padded trim
                z = float(TRIM(y)) * (1 - t) + float(np.interp(y, _low[:, 1], _low[:, 2])) * t
            line.append((y, z))
        line = np.array(line)
        x = ledge_x(line[:, 0], line[:, 1])
        rows.append([(a, b, c) for a, (b, c) in zip(x, line)] + [(x[-1] + .02, line[-1, 0] + .018, line[-1, 1]), (x[-1] + .14, line[-1, 0] + .018, line[-1, 1])])
    return np.concatenate([folded_edge(rows[0]), rows])


def folded_edge(row):
    """Two lines that take the front edge of the trim round and outward, to the body."""
    return [[(x + .05 + (max(0, min(.19, reach(y, z, .2) - x - .05)) if k else 0), y, z + .05) for x, y, z in row] for k in (1, 0)]


def upper_rows(stations=150, n=40, m_=10):
    """The flat panel above the ledge: straight up to a crease that runs beside the seal, and from there flat to the seal. Around the window it lies against the glass."""
    def cross(p):
        return place(p, p.wide + .03, p.flange + .06), place(p, .6 * p.wide, p.deep + .18)
    rim_ = [cross(p) for p in edge_rows() if p.x > 0]
    rim_ = [q for q in rim_ if q[0][2] < -25.2 and q[0][1] > LINE(q[0][2]) + .03][::-1]
    S, K = (np.array([q[i] for q in rim_]) for i in (0, 1))
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    t = np.linspace(0, 1, stations)
    S, K = (np.stack([np.interp(t * way[-1], way, q[:, i]) for i in range(3)], 1) for q in (S, K))
    zs = -25.25 * (1 - t) + S[-1, 2] * t
    L = np.stack([ledge_x(LINE(zs), zs) + .05, LINE(zs), zs], 1)
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    K = K + (gaussian_filter1d(K, 7, axis=0, mode='nearest') - K) * step(t, 0, .15)[:, None]                             # no fold where the opening turns its front corner
    K = K * (1 - t[:, None] ** 40) + (L + S) / 2 * t[:, None] ** 40                # at its rear end all three meet
    a, b = np.linspace(0, 1, n)[None, :, None], np.linspace(0, 1, m_)[None, 1:, None]
    P = np.concatenate([L[:, None] * (1 - a) + K[:, None] * a, K[:, None] * (1 - b) + S[:, None] * b], 1)
    v = np.concatenate([a.ravel(), 1 + b.ravel()])
    x, y, z = np.moveaxis(P, -1, 0)
    near = (1 - step(WIN(z, y), .0, 1.5)) * (1 - step(v, .7, 1.0))[None] * step(v, 0, .3)[None] * step(z, -29.2, -27.4)
    glass = np.array([reach(p, q, .34) for p, q in zip(y.ravel(), z.ravel())]).reshape(y.shape)
    glass = gaussian_filter(glass, 2.5, mode='nearest')
    x = smin(x * (1 - near) + glass * near, glass + .1 * (1 - near), .4)
    P = np.stack([x, y, z], -1)
    for _ in range(3):                                                             # the crease is a little round
        P[:, n - 3:n + 2] = (P[:, n - 4:n + 1] + 2 * P[:, n - 3:n + 2] + P[:, n - 2:n + 3]) / 4
    # from there forward to the door: the cover of the pillar between its window and the quarter window
    first, low, ahead = P[0], 1 - step(v, 0, .3), []
    deep = lambda x, y, z: field(x, y, z) + .34 + (roof_depth(x, y, z) - .38) * (1 - step(x, 5.3, 6.1))      # 0 where it should lie: against the window, and just above the headliner
    above, off = first[:, 0] - ledge_x(first[:, 1], first[:, 2]), deep(*first.T)
    x, y = first[:, 0].copy(), first[:, 1].copy()
    for u in np.linspace(0, 1, 25)[1:]:
        z = first[:, 2] * (1 - u) + TRIM(y) * u
        for _ in range(6):                                                         # straight to that surface, across the car
            miss = deep(x, y, z) - off * (1 - u) ** 2
            gx, gy = (deep(x + .01, y, z) - deep(x - .01, y, z)) / .02, (deep(x, y + .01, z) - deep(x, y - .01, z)) / .02
            g = miss / np.maximum(gx * gx + gy * gy, .3)
            x, y = x - np.clip(g * gx, -.1, .1), y - np.clip(g * gy, -.1, .1) * step(v, .1, .3)
        ahead.append(np.stack([low * (ledge_x(first[:, 1], z) + above * (1 - u) ** 2) + (1 - low) * x, low * first[:, 1] + (1 - low) * y, z], 1))
    ahead = ahead[::-1]
    return np.concatenate([folded_edge(ahead[0]), ahead, P])


LEDGE, UPPER = ledge_rows(), upper_rows()


from scipy.interpolate import LinearNDInterpolator
_p = UPPER[2:26, 8:30].reshape(-1, 3)
PILLAR_X = LinearNDInterpolator(_p[:, 1:], _p[:, 0], 6.3)


def panel_x(y, z):
    """How far out the panel above the ledge is."""
    from scipy.interpolate import griddata
    p = UPPER[2:, :40].reshape(-1, 3)
    return griddata(p[:, 1:], p[:, 0], np.stack([np.atleast_1d(y), np.atleast_1d(z)], 1), 'nearest' if np.size(y) == 1 else 'linear', fill_value=float(np.median(p[:, 0])))


def outward(o):
    """Turns all faces of a closed solid to its outside."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


for s, e in ((1, ''), (-1, '_r')):
    f = left_side if s > 0 else right_side
    lid = [(7.87 - (b - 1098) * .003, -27.35 + (a - 1800) * .0031) for a, b in ((1718, 930), (1760, 925), (1890, 925), (1932, 945), (1955, 1000), (1980, 1185), (1972, 1240), (1930, 1268), (1800, 1274), (1680, 1270), (1634, 1250), (1620, 1200), (1634, 1090), (1658, 990), (1680, 950))]      # the plastic lid in front of the wheel, from a picture
    side = (0, 9) if s > 0 else (-9, 0)
    bits = [sculpt('v', f, tuple(sorted((s * 4.5, s * 8.3))), (6.65, 11.2), (-34.1, -22.4), light, .08, .2, None, ([([(-x, y) for x, y in ON_REAR([(-.52, -1.25), (-.52, -.7), (-.3, -.52), (.2, -.5), (.34, -.7), (.34, -1.25)])], 'z', -34, -31.5, None), *CLAMP_ROOM] if s < 0 else []) + [([(s * x, y) for x, y in OPENING], 'z', -33.6, -31.5, None), (outline(lid, 1), 'x', *((0, 6.4) if s > 0 else (-6.4, 0)), light), (low_part, 'x', *side, cargo_carpet)])]
    shell, band = (outward(loft('v', [[(s * x, y, z) for x, y, z in r] + [(s * (x + .07), y, z) for x, y, z in r[::-1]] for r in rows], light, 40)) for rows in (UPPER, LEDGE))
    pane = prism(QUARTER.points[:, ::-1], 'x', *((3, 9) if s > 0 else (-9, -3)))
    c = shell.modifiers.new('b', 'BOOLEAN')
    c.object, c.operation, c.solver, c.use_self = pane, 'DIFFERENCE', 'EXACT', True      # the shell folds where it meets the seal, which the fast solver can't cut
    with bpy.context.temp_override(active_object=shell, object=shell, selected_objects=[shell]):
        bpy.ops.object.modifier_apply(modifier=c.name)
    bpy.data.objects.remove(pane)
    lay = lambda y, z, d=0: [(s * (a - d), b, c) for a, b, c in zip(ledge_x(y, z), np.broadcast_to(y, np.shape(z)), z)]
    foot_z = np.linspace(-25.0, float(np.interp(9.7, _low[:, 1], _low[:, 2])) + .05, 70)
    bits += [shell, band, pipe(lay(BORDER(foot_z) - .02, foot_z, -.02), .03, light, 8)]
    bits += [pipe([(s * (x + .06), y + .02, z) for x, y, z in LEDGE[2:, 35] if z < -25.6], .016, black, 6)]                          # the dark joint behind its edge
    bits += [pipe(lay(np.linspace(10.08 + .065 * k, 10.1 + .065 * k, 8), np.linspace(-31.2 - .06 * k, -31.72, 8)), .018, light, 6) for k in range(4)]
    strip = [[tuple(place(p, p.wide + .02, p.flange + .03))] for p in edge_rows() if p.x > 0 and p.s > 33]      # the narrow side of the post, from the seal to the edge of the flat wall
    foot, up = V(strip[0][0]), V(strip[6][0])
    strip = [[tuple(foot + (foot - up) * (foot[1] - 6.96) / (up[1] - foot[1]))]] + strip                         # straight on down to the floor
    strip = [[q, *[(q[0] + (5.74 - q[0]) * k, q[1], q[2] + (rear_wall(5.74, q[1]) + .03 - q[2]) * k + .11 * math.sin(math.pi * k)) for k in (.2, .4, .6, .8)], (5.74, q[1], rear_wall(5.74, q[1]) + .03), (5.95, q[1], rear_wall(5.95, q[1]) + .012)] for (q,) in strip if 6.9 < q[1] < BORDER(q[2]) + .02]
    bits += [outward(loft('v', [[(s * x, y, z) for x, y, z in q] + [(s * x, y, z - .05) for x, y, z in q[::-1]] for q in strip], cargo_carpet, 60))]      # the carpet runs on to the seal
    bits += [pipe([(s * x, y, z) for x, y, z in SEAL], .035, light, 8)]
    rim = QUARTER.points[::2]                                                      # the sides of the opening at the quarter window, and its black edge
    rim = [(float(a), float(y), float(z), reach(y, z, .16)) for a, (z, y) in zip(panel_x(rim[:, 1], rim[:, 0]), rim)]
    wide = [(float(a) + .01, float(y), float(z)) for a, (z, y) in zip(panel_x(*grown(QUARTER, .03)[::2, ::-1].T), grown(QUARTER, .03)[::2])]
    bits += [outward(loft('v', [[(s * a, y, z) for a, y, z, _ in rim], [(s * max(a + .01, o), y, z) for a, y, z, o in rim], [(s * max(a + .01, o), y, z) for (_, _, _, o), (a, y, z) in zip(rim, wide)], [(s * a, y, z) for a, y, z in wide]], light, 40, closed=True))]
    bits += [pipe([(s * max(a + .01, o), y, z) for a, y, z, o in rim + rim[:1]], .045, black, 8)]
    for k, words in enumerate(('SRS', 'CURTAIN', 'AIRBAG')):
        bits.append(text(words, .12, lambda a, b, h, k=k: (lambda y, z: (s * (float(PILLAR_X(y, z)) - .03 - h), y, z))(12.45 - .14 * k + b + .2 * s * a, -24.28 + s * a), light, .01))
    spot = V((s * float(ledge_x(*POCKET_AT)[0]), *POCKET_AT))
    bits += [pipe([spot + (s * .05, 0, 0), spot - (s * .03, 0, 0)], .075, soft, 16), pipe([spot, spot - (s * .05, 0, 0)], .045, black, 8)]
    bits += [seam(f, [(float(BORDER(z)), z) for z in np.linspace(-24.6, -32.2, 40)], 'x', s * 4.5, s * 8, stitch, .009), seam(f, outline(lid, 1).points, 'x', s * 4.5, s * 8, stitch, .007, closed=True)]
    x0 = float(wall(7.42, -26.11))                                                   # the ring in its hollow: a plate with a screw, and the ring that turns on its lower edge
    ring = [(.0, 7.245, .17), (-.01, 7.36, .17), *[(-.02, 7.38 + .17 * math.sin(t), .17 * math.cos(t)) for t in np.linspace(.15, math.pi - .15, 13)], (-.01, 7.36, -.17), (.0, 7.245, -.17)]
    bits += [block(tuple(sorted((s * (x0 - .02), s * (x0 + .05)))), (7.22, 7.52), (-26.24, -25.98), chrome, .02), pipe([(s * (x0 + .02), 7.4, -26.11), (s * (x0 - .05), 7.4, -26.11)], .055, steel, 6)]
    bits += [pipe([(s * (x0 - .06 + a), y, -26.11 + b) for a, y, b in ring], .027, chrome, 10), pipe([(s * (x0 - .055), 7.245, -26.11 + b) for b in (-.19, .19)], .045, chrome, 12)]
    # the rear one lies in the sill plate: a black frame, and a bar across it
    bits += [block(tuple(sorted((s * 5.0, s * 5.42))), (7.05, 7.16), (-33.86, -33.58), black, .03), pipe([(s * a, y, -33.72) for a, y in ((5.06, 7.13), (5.09, 7.2), (5.33, 7.21), (5.36, 7.15))], .03, chrome, 10)]
    join('cargo_side' + e, bits)
# the plastic panel low in the right corner, flat on the wall behind the 12-volt battery
lid = outline(PANEL, 2, .2)
mid = lid.points.mean(0)
join('battery_side_panel', [loft('v', [[(-x, y, rear_wall(x, y) + h) for x, y in mid + (lid.points - mid) * k] for h, k in ((-.05, 1), (.022, 1), (.036, .99), (.042, .97))], light), *[block((-x - .07, -x + .07), (7.62, 7.7), (rear_wall(x, 7.66) - .16, rear_wall(x, 7.66) - .05), black, .02) for x in (5.95, 6.42)],
                            loft('v', [[(-x, y, rear_wall(x, 6.89) + c) for y, c in ((6.95, .0), (6.95, .035), (6.875, w), (6.8, w), (6.8, w - .03), (6.845, w - .03), (6.845, .0))] for x, w in ((5.86, .07), (5.94, .13), (6.1, .18), (6.3, .18), (6.47, .12), (6.55, .06))], light), *[block((-x - .05, -x + .05), (6.74, 6.83), (rear_wall(x, 6.89) - .03, rear_wall(x, 6.89) + .04), light, .015) for x in (5.89, 6.52)]])
# the lids in the corners behind the wheels: carpet in a plastic frame, which is widest along the large floor board. The left one has a strap to pull it up
def corner_lid(name, corner, s, more=()):
    p = outline(corner, 2, .1).points
    way = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    inward = np.stack([way[:, 1], -way[:, 0]], 1) / np.linalg.norm(way, axis=1)[:, None]
    inward *= np.sign(((np.mean(p, 0) - p) * inward).sum())
    q = p + inward * .01
    rings = [[(s * (x + a * u), y, z + b * u) for u, y in ((0, 6.93), (0, 7.055), (.012, 7.07), (.038, 7.07), (.05, 7.055), (.05, 6.93))] for (x, z), (a, b) in zip(q, inward)]
    inner = [(s * x, z) for x, z in p + inward * .045]
    ends = corner[0][1] - .12, corner[-1][1] + .1
    join(name, [loft('v', rings, light, 40, closed=True), flat_plate(inner, 6.94, 7.055, cargo_carpet), block(tuple(sorted((s * 4.615, s * 4.71))), (6.93, 7.07), (ends[1], ends[0]), light, .012), *more])


def flat_plate(points, lo, hi, mat):
    o = prism(points, 'y', lo, hi)
    o.data.materials.clear()
    o.data.materials.append(mat)
    return o


strap = [(5.72, 7.06, -30.44), (5.71, 7.1, -30.48), (5.69, 7.105, -30.58), (5.66, 7.085, -30.74), (5.64, 7.064, -30.81)]
corner_lid('side_floor_board', CORNER, 1, [loft('v', [[(x + a, y + b, z + c) for a, b, c in ((-.05, 0, .042), (.05, 0, -.042), (.05, .014, -.042), (-.05, .014, .042))] for x, y, z in strap], soft)])
corner_lid('battery_floor_board', CORNER_R, -1)

# the molded tray between the lid and the 12-volt battery. Its places are read off a picture from above and one from its inner side: in pixels of a picture 2212 wide
T0, T1, V0, V1, TOP = -33.24, -28.75, 4.64, 6.97, 6.87
flat = lambda pts, r=.12: outline([(V0 + (b - 580) / 1010 * (V1 - V0), np.interp(a, (285, 1425, 2085), (T0, -30.31, T1))) for a, b in pts], 2, r)
plan = flat([(300, 580), (425, 740), (440, 790), (560, 880), (600, 950), (612, 1260), (720, 1530), (850, 1590), (1000, 1550), (1130, 1385), (1245, 1375), (1440, 1190), (1500, 1110), (1690, 935), (1900, 790), (2020, 690), (2080, 580)])
edge_r = outline(CORNER_R, 2, .1)
notch = flat([(560, 1110), (690, 1115), (690, 1180), (560, 1185)])
hole, hollow = flat([(745, 690), (1400, 690), (1400, 1060), (1350, 1090), (1120, 1090), (960, 1055), (750, 1040)]), flat([(725, 655), (1425, 655), (1425, 985), (1190, 1100), (1070, 1115), (950, 1500), (755, 1500)])
end_hole = flat([(800, 1375), (918, 1375), (918, 1455), (800, 1455)])
small, small_hole = flat([(1470, 660), (1760, 650), (1760, 800), (1500, 960), (1470, 950)]), flat([(1525, 735), (1665, 733), (1665, 785), (1540, 860), (1525, 850)])
pads, slots = [flat(q, .1) for q in ([(425, 585), (575, 585), (575, 700), (425, 700)], [(1815, 575), (1950, 575), (1950, 690), (1815, 690)])], [flat(q, .05) for q in ([(463, 620), (528, 620), (528, 652), (463, 652)], [(1845, 612), (1920, 612), (1920, 645), (1845, 645)])]


def tray_top(x, y, z):
    x = -x
    f = y - TOP
    for q, low in ((hollow, .28 - .14 * step(x, 6.0, 6.2)), (small, .24)):                                     # two hollows with leaning walls
        f = smax(f, -smax(q(x, z) + .22 * (TOP - y), TOP - low - y, .03), .03)
    for q in pads:
        f = smin(f, smax(q(x, z) + .5 * (y - TOP), y - TOP - .035, .01), .02)
    return smax(f, -f - .05, .01)


# its inner side: ribs that the storage bin lies on, legs down to the floor, and a bulge over the foot of the battery clamp
along_side = lambda px: np.interp(px, (250, 872, 1950), (T1, -30.31, T0))
upright = lambda pts, r=.1: outline([(along_side(a), TOP - (b - 715) / 690 * 2.12) for a, b in pts], 2, r)
face = upright([(1985, 715), (1985, 740), (1797, 765), (1797, 1270), (1700, 1290), (1280, 1290), (1255, 1385), (1180, 1385), (1040, 1385), (870, 1385), (510, 1385), (400, 1385), (245, 990), (215, 840), (215, 715)], .05)
gaps = [upright(q) for q in ([(548, 835), (838, 830), (925, 1500), (540, 1500)], [(1040, 1105), (1230, 1105), (1290, 1500), (1040, 1500)])]
rails = [upright(q, .06) for q in ([(200, 790), (370, 790), (480, 1400), (200, 1400)], [(525, 770), (865, 765), (915, 1400), (500, 1400)], [(990, 755), (1220, 750), (1290, 1400), (1020, 1400)], [(1645, 728), (1820, 728), (1880, 1400), (1690, 1400)])]
bulge = upright([(1225, 840), (1640, 840), (1700, 1500), (1290, 1500)], .05)


def tray_side(x, y, z):
    x = -x
    f = V0 + .03 - x
    for q in rails:
        f = smin(f, smax(q(z, y) + .1 * (V0 - x), V0 - .25 - x, .03), .03)
    f = smin(f, smax(bulge(z, y), V0 - np.interp(y, (4.85, 5.05, 5.7, 6.2, 6.45), (.56, .52, .3, .2, 0)) - x, .04), .04)
    return smax(smax(f, -f - .05, .01), y - TOP, .015)


right = lambda p: [(-a, b) for a, b in p]
upright_cut = lambda q: [(y, z) for z, y in q.points]
join('battery_cover', [sculpt('v', tray_top, (-7.2, -4.5), (6.4, 6.95), (T0 - .2, T1 + .2), light, .035, .16, None, [(right(plan.points), 'y', 6, 7.2, 'only'), (right(grown(edge_r, -.03)), 'y', 5.9, 7.3, 'only')] + [(right(q.points), 'y', 6, 7.2, None) for q in (notch, hole, end_hole, small_hole, *slots)]),
                       sculpt('v', tray_side, (-4.75, -3.9), (4.6, 6.9), (T0 - .25, T1 + .2), light, .035, .16, None, [(upright_cut(face), 'x', -5, -3.8, 'only')] + [(upright_cut(q), 'x', -5, -3.8, None) for q in gaps])])
# the large floor board, and the fixed one in front of it above the hybrid battery. `wide`: half its width
slab_at = lambda z0, z1, wide=lambda x, z: 5.5: lambda x, y, z: smax(smax(np.abs(x) - wide(x, z), np.abs(y - 6.98) - .09, .04), smax(z - z0, z1 - z, .05), .05)
deck = slab_at(-27.03, -33.39, lambda x, z: 4.57)      # it lifts out between the side trims
join('cargo_front_board', [sculpt('v', slab_at(-24.7, -27.0, lambda x, z: 5.5 - .7 * step(-z, 24.7, 26.9)), (-5.6, 5.6), (6.8, 7.1), (-27.1, -24.6), cargo_carpet, .07, .15), block((-4.8, 4.8), (6.78, 6.92), (-27.02, -26.94), black, .02)])
grips = []
for x in (3.3, -3.3):                                                               # the two round locks that turn to free the large board
    cup = lambda r, h: [(x + r * math.cos(t), 7.07 + h, -32.5 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    grips += [loft('v', [cup(.36, -.02), cup(.36, .02), cup(.33, .03), cup(.27, .02)], light), loft('v', [cup(.27, .0), cup(.27, .024)], black), block((x - .27, x + .27), (7.08, 7.12), (-32.55, -32.45), light, .015)]
join('cargo_floor', [sculpt('v', deck, (-5.6, 5.6), (6.8, 7.1), (-33.5, -27.0), cargo_carpet, .07, .15), seam(deck, [(-4.52, -29.65), (4.52, -29.65)], 'y', 8, 6.5, black, .016), block((-.1, .1), (7.05, 7.085), (-33.2, -32.85), black, .01)])
join('cargo_floor_locks', grips)
plate = lambda x, y, z: smax(smax(smax(y - 7.12 + .5 * step(-z, 34.1, 34.55), 6.85 - y - .45 * step(-z, 34.0, 34.5), .04), np.abs(x) - 5.7, .1), smax(z + 33.42, field(x, y, z) + .24, .04), .04)
ribs = [seam(plate, [(x, -33.55), (x, -34.15)], 'y', 8, 6, panel, .03) for x in np.linspace(-5.3, 5.3, 23) if abs(x) > .4]
join('cargo_sill', [sculpt('v', plate, (-5.8, 5.8), (6.2, 7.2), (-34.9, -33.4), panel, .05, .15), *ribs, block((-.1, .1), (6.9, 7.14), (-34.2, -33.75), black, .02)])
# where the battery takes in its cooling air: beside the rear seat, on the right
SEAT_FRONT = lambda y: -22.72 - .4663 * (y - 5.3)                                    # the front of the backrest at its outer edge, by height
pad_front = lambda x, y: SEAT_FRONT(y) + (TRIM(y) + .05 - SEAT_FRONT(y)) * np.clip((x - 6.3) / 1.05, 0, 1)      # from there the padded trim runs forward to the door
SIN, COS = math.sin(math.radians(25)), math.cos(math.radians(25))


def bolster(x, y, z):
    b, c = (y - 5) * COS - (z + 23.35) * SIN, (y - 5) * SIN + (z + 23.35) * COS     # up along the backrest, and out of its front
    inner = 6.25 - .5 * step(b, 4.2, 5.6) + .2 * (1 - step(y, 5.1, 5.5))
    rear = smax(smax(field(x, y, z) + .2, 6.25 - .5 * step(b, 4.2, 5.6) - x, .1), smax(c - .34, -.5 - c, .1), .2)
    pad = smax(smax(smax((z - pad_front(x, y)) * .8, x - 7.42, .2), inner - x, .15), smax(-.1 - c, 3.1 - y, .1), .1)
    return smax(smin(rear, pad, .05), smax(b - 5.3, 2.65 - y, .1), .2)


side = sculpt('v', bolster, (5.6, 8.5), (2.6, 10.2), (-26.2, -19.3), cloth, .07, .08, None, [([(2, -27), (2, -19), (4.45, -19), (4.45, -27)], 'x', 5, 9, panel)])      # below the seat it is plastic
heights = np.linspace(3.15, 13.6, 70)
thick = np.interp(heights, (10.1, 11.1), (.14, .07))
rubber = pipe([(min(7.3, reach(y, float(DOOR_END(y)) - r, .3 - .05 * step(y, 10.3, 11.1))), y, float(DOOR_END(y)) - .005 - r * (1 + .9 * step(y, 10.3, 11.1))) for y, r in zip(heights, thick)], list(thick), black, 8)      # the seal around the door
side = join('rear_side_trim', [side, rubber])
moved(side, (0, 0, 0), 'rear_side_trim_r', True)


def on_pad(x, b, h):
    """A point `h` above the padded trim on the right."""
    y = 5.29 + b * COS
    return x, y + .42 * h, float(pad_front(-x, y)) + .9 * h


rim = [(-6.5, .3), (-7.05, .3), (-7.1, 2.4), (-6.55, 2.4)]
join('battery_vent', [loft('v', [[on_pad(x + s * k, b + (k if b < 1 else -k), h) for (x, b), s in zip(rim, (-1, 1, 1, -1))] for k, h in ((0, -.04), (0, .04), (.04, .06))], black)] +
     [loft('v', [[on_pad(x, b + q, h) for q, h in ((-.03, .04), (.03, .04), (.02, .1), (-.02, .1))] for x in (-7.04, -6.57)], panel) for b in np.linspace(.45, 2.25, 13)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
        if o.name[0] == 'v' and o.name[1:2] in ('', '.'):
            raise SystemExit(f'STOPPED: {o.name} belongs to no part')
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/cabin.glb')
if '--pictures' in sys.argv:
    hide = [o for o in bpy.context.scene.objects if o.name.split('.')[0].removesuffix('_r') in ('headliner', 'grab_handles')]
    m.picture(f'{out}/roof.png', eye=(0, 9.5, -24), look=(0, 11.5, -8), size=(1000, 640))
    for o in hide:
        bpy.data.objects.remove(o)
    for n, eye, look in (('seats', (14, 17, -4), (0, 6, -16)), ('seats_b', (0, 13, -8), (0, 6.5, -20)), ('door', (0, 9, -12), (7, 7.2, -11))):
        m.picture(f'{out}/{n}.png', eye=eye, look=look, size=(1100, 700))
