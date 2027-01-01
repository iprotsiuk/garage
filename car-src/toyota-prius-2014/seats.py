# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the cabin of the 2014 Prius Two, all but the dashboard: seats and belts, door panels, pillar covers, headliner, carpet, and the trim of the cargo area. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/seats.py OUT_FOLDER [--pictures]

It writes cabin.glb. The parts are solids given by a distance (`sculpt` in shapes.py). Those along the body keep a set depth below its skin (`field` in skin.py).
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import block, box, join, line, loft, moved, outline, pipe, sculpt, seam, smax, smin, step, text
from shapes import curve as smooth_line
from skin import curve, field, skin

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

cloth, insert = m.material('seat_cloth', (.082, .083, .087), 0, .95), m.material('seat_insert', (.062, .063, .067), 0, .98)
panel, black = m.material('interior_panel', (.04, .041, .045), 0, .65), m.material('black_plastic', (.012, .012, .013), 0, .6)
soft, satin = m.material('interior_cloth', (.15, .152, .16), 0, .9), m.material('satin', (.56, .57, .59), .45, .1)
light, carpet = m.material('headliner', (.52, .52, .5), 0, .95), m.material('carpet_liner', (.05, .05, .052), 0, 1)
belt, red = m.material('belt', (.13, .132, .14), 0, .8), m.material('buckle_red', (.5, .02, .015), 0, .4)
steel, chrome, mirror = m.material('steel', (.45, .45, .46), .9, .18), m.material('chrome', (.78, .79, .81), 1, .12), m.material('mirror', (.7, .72, .74), 1, .04)
dots = m.material('seat_dots', (.2, .2, .205), 0, 1)
thread, stitch = m.material('seat_seam', (.03, .03, .032), 0, 1), m.material('seat_stitch', (.12, .121, .127), 0, 1)
lens = m.material('lamp_lens', (.75, .76, .74), 0, .3)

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
BUCKLE, LEAN = np.array((-2.535, 5.0, -13.75)), np.array((0, math.cos(.45), math.sin(.45)))      # beside the cushion, leaning forward
ACROSS = np.array((0, -LEAN[2], LEAN[1]))
at_buckle = lambda x, u, v: tuple(BUCKLE + (x, 0, 0) + u * ACROSS + v * LEAN)
shape = lambda g, v, w=1: [at_buckle(x, u, v) for x, u in box((-.105 + g, .105 - g), (-.21 * w + g, .21 * w - g), .06).points]
buckle = [pipe([(-2.535, 3.9, -14.3), at_buckle(0, 0, -.1)], .075, black, 12), loft('v', [shape(.03, -.2, .7), shape(0, .0, .85), shape(0, .45), shape(.008, .5), shape(.022, .52)], m.material('buckle_gray', (.09, .09, .095), 0, .5)), loft('v', [shape(.034, v) for v in (.3, .525)] + [shape(.045, .535)], red)]
one = join('v', seat + buckle)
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
    o = smax(smax(o, 3.05 - y, .2), -24.0 - z, .2)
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
     [seam(bench, [(x, 4.75) for x in np.linspace(-5.9, 5.9, 40)], 'z', -17, -20, thread)] +
     [b for x in (1.3, 1.62, -1.45) for b in (block((x - .1, x + .1), (5.0, 5.45), (-22.95, -22.6), black, .04), block((x - .07, x + .07), (5.42, 5.5), (-22.88, -22.67), red, .02))] + [block((-6.0, 6.0), (2.4, 3.2), (-23.6, -19.4), black, .1)])


# ---- belts
def strap(points, side=(1, 0, 0), w=.23):
    p, rows = np.array(points, float), []
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        a = np.array(side, float)
        a -= d * (a @ d) / (d @ d)
        a /= np.linalg.norm(a)
        n = np.cross(d, a) / np.linalg.norm(np.cross(d, a)) * .012
        rows.append([p[i] + a * w - n, p[i] + a * w + n, p[i] - a * w + n, p[i] - a * w - n])
    return loft('v', rows, belt)


on_back = lambda x, b, h=.05: tuple(R_BACK(np.array([(x, b, .62 - .04 * b - .3 * float(step(np.float64(abs(x)), 5.9, 6.5)) + .1 * float(step(np.float64(abs(x)), 5.2, 5.9)) + .1 * math.exp(-((b - 1.4) / 1.2) ** 2) + h)]))[0])
rear_belts = []
spot = lambda *p: tuple(R_BACK(np.array([p], float))[0])
def tongue(at, d, side):
    """The plate that clicks into the buckle: a dark grip around the strap, and the metal tongue."""
    p, d, a = np.array(at, float), np.array(d, float), np.array(side, float)
    d, n = d / np.linalg.norm(d), np.cross(d, a) / np.linalg.norm(np.cross(d, a))
    slab = lambda u, w0, w1, h, mat: loft('v', [[tuple(p + d * q + a * k * w + n * t) for k, t in ((-1, -h), (1, -h), (1, h), (-1, h))] for q, w in zip(u, (w0, w0 * 1.1, w1))], mat)
    return [slab((-.12, 0, .12), .29, .27, .05, black), slab((.1, .25, .42), .12, .1, .018, chrome)]


for x0, x1, k in ((5.35, 5.75, 1), (-5.35, -5.75, 1), (-1.75, -1.5, 0)):
    path = [spot(x0, 6.0, -.35), spot(x0, 5.9, .1), *[on_back(x0 + (x1 - x0) * q / 6, 5.45 - q * .85, .055) for q in range(7)]]
    rear_belts += [strap(path)] + tongue(np.array(path[6]) + (0, .03, .03), np.array(path[7]) - path[6], (1, 0, 0))
    ring = [spot(x0 + .3 * math.cos(t), 5.79, .03 + .2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20)]
    rear_belts.append(pipe(ring, .05, panel, 8))
join('rear_belts', rear_belts)
for s, e in ((1, ''), (-1, '_r')):
    line_b = [(s * 6.62, 11.7, -15.62), (s * 6.75, 10.5, -15.56), (s * 6.93, 8.5, -15.5), (s * 7.03, 6.5, -15.45), (s * 7.0, 4.6, -15.35), (s * 7.0, 3.1, -15.2)]
    join('front_belt' + e, [strap(line_b, (0, 0, 1)), block(tuple(sorted((s * 6.5, s * 6.82))), (11.55, 11.95), (-15.95, -15.3), light, .06), block(tuple(sorted((s * 6.86, s * 7.35))), (5.3, 5.7), (-15.75, -15.2), black, .04), block(tuple(sorted((s * 6.9, s * 7.4))), (2.9, 3.2), (-15.5, -14.95), black, .05), *tongue((s * 6.96, 8.0, -15.48), (0, -1, 0), (0, 0, 1))])

# ---- door panels. How far in they reach is a map over the door: a band below the window, the cloth, the armrest that grows out of it, and the hollow of the pocket
SILL = curve((-4, 9.42), (-5.6, 9.52), (-10, 9.92), (-16, 10.4), (-21, 10.77), (-25.5, 11.1))
key, white, mark = m.material('switch_key', (.02, .02, .022), 0, .35), m.material('switch_mark', (.7, .71, .72), 0, .6), m.material('switch_lamp', (.16, .17, .17), 0, .4)
bezel, paint = m.material('handle_bezel', (.24, .245, .26), .2, .45), m.material('paint', (.82, .83, .83), 0, .22)
dense = lambda p, n=8: np.array([q for i, j in zip(p, np.roll(p, -1, 0)) for q in i + (j - i) * np.linspace(0, 1, n, endpoint=False)[:, None]])


def door(name, edge, cloth_edge, arm, handle, mound, scoop, slot, tweeter, switches, lamp, zs):
    """All outlines are in z and y. `arm` is the armrest: a flat plate that leans toward the window, with the switches on it, and a silver edge that curves back to the door in front.
    `mound`: the speaker, `scoop`: the hollow beside it, with the `slot` of the pocket. `switches`: what is on the plate of the left and of the right door."""
    level, side, low, tip, plate_end, start, end = arm                              # height of the plate's line, how far in the silver face is, its lower edge, and where the parts begin, rearward
    plane = lambda y, z: 6.5 + (y - level(z)) * .95                                 # the flat plate
    crest = lambda z: level(z) + (side(z) - 6.5) / .95                              # where the plate meets the silver face
    WALL = 7.1

    def reach(y, z):
        up = np.maximum(y - level(z), 0)
        shelf = 6.44 + .72 * (1 - np.exp(-up / .3))                                 # behind the plate the cloth forms a soft ledge
        cloth = step(-z, -start - .06, -start + .06)
        top = np.maximum(plane(y, z) * (1 - cloth) + shelf * cloth, side(z))
        fade = step(-z, -end - .9, -end)
        top = top + (7.4 - top) * fade
        under_it = side(z) + np.maximum(low(z) - y, 0) * 2.2
        ledge = smax(top, under_it, .06 + .1 * cloth)
        sill = -.07 * step(y - SILL(z), -1.35, -1.05) + .85 * step(y - SILL(z), -.42, .04) ** 1.5
        base = WALL + .12 * step(low(z) - y, 0, .5) - .16 * step(-mound(z, y), -.35, .1) + .26 * step(-scoop(z, y), -.1, .3) + sill
        return smin(base, ledge, .05 + .12 * cloth)

    def f(x, y, z):
        o = smax((reach(y, z) - x) * .8, field(x, y, z) + .21, .05)
        o = smax(smax(o, edge(z, y), .12), y - SILL(z) - .04, .1)
        return smax(o, x - reach(y, z) - .5, .03)

    turn = lambda e: [(y, z) for z, y in e.points]
    at = lambda z, y: float(reach(np.float64(y), np.float64(z)))
    zz = np.linspace(tip, start, 40)
    inner = lambda z: float(level(z)) + (WALL - 6.5) / .95                          # where the plate meets the door
    band = [(z, max(float(crest(z)) + .1, float(low(z)) + .05)) for z in zz]
    crescent = outline(band + [(z, float(low(z)) - .02) for z in zz[::-1]], 0)
    pz = np.linspace(tip - .12, plate_end, 24)
    plate = outline([(z, float(crest(z)) + .11) for z in pz] + [(z, max(inner(z) - .07 - .1 * max(0, (z - plate_end) * -1 + .12) ** 2, float(crest(z)) + .13)) for z in pz[::-1]], 1, .12)
    cz = np.linspace(plate_end - .05, start + .07, 8)
    cup = outline([(z, float(crest(z)) + .11) for z in cz] + [(z, float(crest(z)) + .11 + (inner(z) - .1 - float(crest(z)) - .11) * max(1 - ((plate_end - z) / (plate_end - start)) ** 4, .1)) for z in cz[::-1]], 1, .12)
    hz, hy = handle                                                                 # the handle's lower rear corner. Its outlines are the same on all doors
    shape = lambda p: [(hz + z, hy + y) for z, y in p]
    frame = outline(shape([(2.5, .52), (2.36, .66), (1.2, .93), (0, 1.06), (-.03, .5), (0, .02), (1.3, -.1), (1.6, -.04)]), 2, .1)
    hole = outline(shape([(2.12, .5), (1.05, .74), (.17, .82), (.17, .14), (1.45, .04), (1.66, .12)]), 2, .1)

    def spot(z, n, h=0):
        """A point on the plate: at z along the car, `n` up its slope from the middle, and `h` above it."""
        y = float(level(z)) + .3 + n * .725
        return 6.5 + (y - float(level(z))) * .95 - h * .72, y + h * .69, z

    def controls(layout, side):
        """The holes for the window switches, and the keys. `side`: 1 on the left door, -1 on the right one, where the letters run the other way."""
        holes, keys = [], []
        for kind, z0, *more in layout:
            on = lambda t, n, h=0: spot(z0 - t, n, h)
            if kind == 'well':                                                      # a hollow with one switch, or two side by side
                w, middles = (.225, (-.112, .112)) if more[0] == 2 else (.125, (0,))
                holes.append(([on(p, n)[1:] for p, n in ((-.255, -w), (.255, -w), (.255, w), (-.255, w))], 'x', 5, 6.99, None))
                keys.append(loft('v', [[on(p, n, h) for p, n in ((-.29, -w - .02), (.29, -w - .02), (.29, w + .02), (-.29, w + .02))] for h in (-.17, -.12)], black))
                for n in middles:                                                   # the switch fills the rear of the hollow, and its front edge stands up a little
                    rows = ((-.06, -.13), (-.06, .012), (-.03, .025), (.05, .012), (.15, -.004), (.245, .0), (.245, -.13))
                    keys.append(loft('v', [[on(p, n + e * .1, h) for p, h in rows] for e in (-1, 1)], key))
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
        cuts = [*holes, (turn(hole), 'x', 5, 7.75, None), (turn(cup), 'x', 5, 7.45, None), (turn(frame), 'x', 5, 7.4, bezel), (turn(plate), 'x', 5, 7.4, black), (turn(cloth_edge), 'x', 5, 7.45, soft),
                (turn(slot), 'x', 5, 7.9, black), (turn(mound), 'x', 5, 7.6, black)] + ([(turn(tweeter), 'x', 5, 7.5, black)] if tweeter else [])
        parts = [sculpt('v', f, (6.0, 8.7), (3.1, 11.1), zs, panel, .05, .3, None, cuts)]
        rows = []                                                                   # the silver edge: over the plate's rim, down its face, and back below it
        for z in np.linspace(tip + .04, start + .012, 60):
            c, e, w = float(crest(z)), float(side(z)), float(low(z))
            w = min(w, c - .06)
            lip = float(plane(c + .11, z))
            rows.append([(lip + .16, c + .1, z), (lip - .012, c + .11, z), (float(plane(c + .05, z)) - .024, c + .055, z), (e - .012, c + .02, z), (e - .024, c - .03, z), (e - .026, (c + w) / 2, z), (e - .02, w + .06, z), (e + .02, w - .01, z), (e + .12, w - .005, z), (e + .3, w + .05, z)])
        parts.append(loft('v', rows, satin, 28))
        for e in (cloth_edge, frame, plate):
            ring = dense(np.array(e.points))
            others = [q for q in (crescent, plate, cup) + ((frame,) if e is cloth_edge else ()) if q is not e]
            free = np.min([q(*ring.T) for q in others], 0) > .012                   # the armrest and the handle cover the rest of the seam
            first = int(np.argmax(~free)) if not free.all() else 0
            ring, free = np.roll(ring, -first, 0), np.roll(free, -first)
            for run in np.split(np.arange(len(ring)), np.nonzero(np.diff(free.astype(int)))[0] + 1):
                if free[run[0]] and len(run) > 3:
                    parts.append(seam(f, [(y, z) for z, y in ring[run]], 'x', 5.5, 8, black, .012, closed=bool(free.all())))
        q = np.array(hole.points)
        (z0, y0), (z1, y1) = q.min(0), q.max(0)
        parts.append(block((7.55, 7.72), (y0 - .1, y1 + .1), (z0 - .1, z1 + .1), black, .03))                         # the bowl behind the handle
        c = np.array(cup.points)
        parts.append(block((7.2, 7.4), (c[:, 1].min() - .5, c[:, 1].max() + .15), (c[:, 0].min() - .15, c[:, 0].max() + .15), black, .03))
        lever = outline(shape([(1.72, .19), (1.62, .07), (.24, .13), (.22, .5), (.68, .48), (.84, .38), (1.2, .24)]), 2, .12)
        parts.append(loft('v', [[(x, *((np.array(p) + (np.array((hz + .75, hy + .25)) - p) * g))[::-1]) for p in lever.points] for x, g in ((7.4, 0), (7.12, 0), (7.09, .03), (7.08, .08))], satin))
        parts.append(block((7.1, 7.5), (hy + .54, hy + .78), (hz + .22, hz + .66), black, .05))                        # the lock, red while it is open
        parts.append(block((7.092, 7.3), (hy + .56, hy + .76), (hz + .58, hz + .645), red, .01))
        lo, hi = np.array(mound.points).min(0), np.array(mound.points).max(0)
        for y in np.arange(lo[1] + .07, hi[1] - .04, .062):
            row = [z for z in np.linspace(lo[0], hi[0], 80) if mound(np.float64(z), np.float64(y)) < -.05]
            if row:
                parts.append(seam(f, [(y, row[0]), (y, row[-1])], 'x', 5.5, 8.2, panel, .01))
        if tweeter:
            ring = dense(np.array(tweeter.points), 3)
            parts.append(seam(f, [(y, z) for z, y in ring], 'x', 5.5, 8.2, panel, .035, closed=True))
        parts.append(block((at(*lamp) - .02, at(*lamp) + .1), (lamp[1] - .05, lamp[1] + .06), (lamp[0] - .32, lamp[0] + .32), lens, .02))
        return parts

    holes, keys = controls(switches[0], 1)
    join(name, build(holes) + keys)
    holes, keys = controls(switches[1], -1)
    right = join('v', build(holes) + keys)
    moved(right, (0, 0, 0), name + '_r', True)
    bpy.data.objects.remove(right)


disc = lambda z, y, r, k=1: outline([(z + r * k * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0)
FRONT_ARM = (curve((-14, 5.98), (-9.8, 6.02), (-6, 6.8)), curve((-15, 6.44), (-7.9, 6.44), (-7.3, 6.5), (-6.8, 6.63), (-6.45, 6.8), (-6.2, 7.0), (-6.05, 7.2), (-5.5, 7.6)),
             curve((-14, 5.48), (-9.8, 5.56), (-8.9, 5.66), (-8.0, 5.88), (-7.2, 6.24), (-6.6, 6.68), (-6.25, 7.08), (-6.05, 7.42), (-5.5, 8.0)), -6.1, -8.62, -9.78, -14.1)
REAR_ARM = (curve((-24, 6.0), (-18.8, 6.05), (-15.8, 6.75)), curve((-25, 6.44), (-17.5, 6.44), (-17.0, 6.52), (-16.6, 6.66), (-16.3, 6.84), (-16.1, 7.04), (-15.98, 7.22), (-15.5, 7.6)),
            curve((-24, 5.45), (-18.8, 5.58), (-18.0, 5.78), (-17.2, 6.16), (-16.6, 6.6), (-16.25, 7.04), (-16.0, 7.44), (-15.5, 8.0)), -16.04, -17.85, -18.78, -22.3)
door('front_door_panel', outline([(-4.75, 9.9), (-4.68, 5.2), (-4.85, 4.2), (-5.35, 3.8), (-9.4, 3.42), (-11.5, 3.3), (-12.2, 3.5), (-12.95, 4.5), (-13.75, 5.9), (-14.55, 7.9), (-15.12, 9.6), (-15.12, 10.6)], 2),
     outline([(-9.9, 8.78), (-14.75, 9.2), (-14.85, 9.0), (-14.3, 7.6), (-13.55, 6.1), (-13.25, 5.5), (-9.79, 5.54), (-9.79, 6.3), (-9.55, 6.72), (-9.1, 7.1), (-8.2, 7.66), (-9.8, 7.72)], 3, .07),
     FRONT_ARM, (-9.85, 7.7), outline([(-5.12, 5.0), (-5.4, 5.25), (-6.0, 5.3), (-6.5, 4.95), (-6.95, 4.35), (-7.15, 3.85), (-6.95, 3.72), (-5.5, 3.95), (-5.15, 4.2)], 2), outline([(-7.1, 5.3), (-8.5, 5.3), (-9.0, 4.8), (-8.7, 4.2), (-7.4, 4.05), (-7.1, 4.5)], 3),
     outline([(-7.3, 4.16), (-7.55, 4.72), (-7.9, 4.8), (-8.6, 4.74), (-8.8, 4.5), (-8.6, 4.24), (-8.2, 4.16)], 2), None,
     ([('button', -6.97, 'window'), ('button', -7.17, 'locks'), ('well', -7.56, 2), ('well', -8.11, 2), ('text', -8.46, 'ALL AUTO')], [('button', -7.05, 'locks'), ('well', -7.75, 1)]), (-10.0, 3.47), (-15.2, -4.6))
door('rear_door_panel', outline([(-15.75, 10.9), (-15.72, 4.7), (-15.95, 4.3), (-17.2, 3.85), (-18.7, 3.45), (-19.6, 3.45), (-20.3, 3.8), (-21.2, 4.7), (-22.0, 5.9), (-23.2, 7.7), (-24.5, 9.5), (-24.75, 11.2)], 2),
     outline([(-19.0, 9.5), (-24.1, 9.92), (-24.25, 9.7), (-23.6, 8.8), (-22.0, 6.35), (-21.6, 5.5), (-18.79, 5.56), (-18.79, 6.35), (-18.5, 6.85), (-18.1, 7.35), (-17.4, 8.36), (-18.9, 8.42)], 3, .07),
     REAR_ARM, (-18.95, 8.4), outline([(-15.95, 5.3), (-16.5, 5.45), (-17.05, 5.1), (-17.3, 4.5), (-17.2, 4.15), (-16.4, 4.4), (-15.95, 4.7)], 2), outline([(-17.2, 5.3), (-18.0, 5.2), (-18.4, 4.9), (-18.1, 4.5), (-17.4, 4.4)], 3),
     outline([(-17.45, 4.55), (-17.6, 4.85), (-18.1, 4.88), (-18.2, 4.7), (-17.95, 4.52)], 2), disc(-16.42, 9.42, .48), ([('well', -17.05, 1)],) * 2, (-19.2, 3.6), (-24.9, -15.65))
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
HATCH = outline(both([(0, -26.3), (3, -26.25), (5.0, -26.15), (5.5, -27.1), (5.95, -30), (6.1, -32.1), (6.1, -37), (0, -37)]), 1)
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


def liner(x, y, z):
    d = field(x, y, z)
    low = np.where(np.abs(z + 15.42) < .55, 9.4, np.where(z < -25.0, 10.9, SILL(z) + .1))
    return smax(smax(np.maximum(d + .2, -d - .46) * .9, low - y, .05), z + 2.1, .05)


holes = [(PANE, 'y', 9, 16, None), (HATCH, 'y', 9, 16, None)] + [(between(WIN.points, a, b), 'x', -9, 9, None) for a, b in ((-14.95, -4.95), (-24.35, -15.9), (-4.55, -.9), (-27.2, -25.05))]
sculpt('headliner', liner, (-8.3, 8.3), (9.3, 14.9), (-33.2, -2.1), light, .1, .05, None, holes)
for s, e in ((1, ''), (-1, '_r')):
    sculpt('pillar_cover' + e, lambda x, y, z: smax(smax(np.maximum(field(x, y, z) + .2, 7.1 + .1 * step(-y, -10, -4) - .12 * step(y, 9, 11) - s * x), np.abs(z + 15.42) - .3 - .25 * step(-y, -10.2, -9.0), .1), smax(2.6 - y, y - 11, .05), .08), tuple(sorted((s * 6.9, s * 8.4))), (2.55, 10.8), (-16.1, -14.75), panel, .06, .1)
CEIL = lambda x, z: float(next(y for y in np.arange(15, 8, -.01) if field(np.float64(x), np.float64(y), np.float64(z)) < -.45))
visor = lambda s: sculpt('v', lambda x, y, z: smax(smax(box(tuple(sorted((s * .95, s * 5.0))), (-10.35, -8.75), .3)(x, z), np.abs(y - 13.3 - .33 * (-z - 9.0) - (.0 - .012 * x * x)) - .07, .08), 0 * x - 1, .01), tuple(sorted((s * .9, s * 5.05))), (12.6, 14.2), (-10.4, -8.7), light, .05, .1)
join('sun_visors', [visor(1), visor(-1)] + [pipe([(s * 4.4, 13.75, -10.2), (s * 4.4, CEIL(4.4, -10.2) + .1, -10.2)], .08, light, 10) for s in (1, -1)])
c0 = CEIL(0, -10.8)
join('overhead_console', [sculpt('v', lambda x, y, z: smax(smax(box((-.85, .85), (-11.9, -9.6), .25)(x, z), np.abs(y - (c0 + .12 * (-z - 10.8)) - .02) - .27 + .06 * x * x, .15), 0 * y - 1, .01), (-.9, .9), (13, 14.8), (-12, -9.5), light, .05, .1)] +
     [block((s * .5 - .22, s * .5 + .22), (c0 - .3, c0 - .1), (-10.9, -10.35), lens, .04) for s in (1, -1)] + [pipe([(0, c0 - .3, -11.35), (0, c0 - .05, -11.35)], [.2, .24], black, 24)])
ry, rz = 12.75, -8.6
glass = lambda k, d0, d1, mat, w=1.28, h=.33: sculpt('v', lambda x, y, z: smax(smax(np.hypot(np.maximum(np.abs(x) - w + .28, 0) / 1.0, (y - ry) * .85) - .28 - k, z - rz - d1, .05), rz + d0 - z, .02), (-1.5, 1.5), (ry - .6, ry + .6), (rz - .3, rz + .4), mat, .045, .15)
join('inside_mirror', [glass(.02, -.03, .22, black), glass(-.035, -.045, 0, mirror), pipe([(0, ry + .05, rz + .15), (0, 12.88, -8.2), (0, 12.87, -7.7), (0, 12.74, -7.2)], [.09, .1, .12, .14], black, 14)])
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
floor_mat = lambda x, y, z: smax(smax(np.maximum((y - ground(x, z)) * .55, ground(x, z) - .16 - .9 * step(z, -6.2, -5) - .3 * step(np.abs(x), 6.4, 6.8) - y), np.abs(x) - 7.35, .04), smax(z + 4.12, -23.8 - z, .02), .04)
join('carpet', [sculpt('v', floor_mat, (-7.4, 7.4), (2.2, 6.0), (-23.85, -4.05), carpet, .08, .12, None, [([(x, z) for x, z in LOOSE.points], 'y', 1, 7, None)]), block((-7.2, 7.2), (5.0, 7.6), (-4.28, -4.1), carpet, .05)])
sculpt('carpet_corner', lambda x, y, z: smax(smax(floor_mat(x, y, z), (ground(x, z) - .1 - .16 * step(z, -6.3, -5.4) - y) * .5, .02), LOOSE(x, z) + .012, .04), (-5.35, -1.6), (2.2, 5.3), (-6.75, -4.0), carpet, .04, .04)
# below it: felt on the slope, a block of white foam on the floor, and the hose that lets the water out of the air conditioner
under = lambda x, z: np.maximum(ground(x, z - .45, 0) - .16, 2.4)
felt, foam = m.material('felt_seat', (.11, .108, .115), 0, 1), m.material('floor_foam', (.78, .78, .77), 0, .8)
HOLE = (-3.5, -4.72)
hy = float(under(np.float64(HOLE[0]), np.float64(HOLE[1]))) - .1
slant = np.array((0, .72, -.69))
hub = np.array((HOLE[0], hy, HOLE[1]))
FOAM = outline([(-2.55, -5.05), (-2.95, -4.98), (-3.05, -4.76), (-3.28, -4.72), (-3.36, -4.92), (-3.5, -4.98), (-3.66, -4.9), (-3.72, -4.6), (-4.6, -4.62), (-5.2, -5.1), (-5.2, -6.5), (-2.35, -6.5)], 1, .08)
round_hole = [(HOLE[0] + .27 * math.cos(t), HOLE[1] + .2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
sculpt('floor_insulation', lambda x, y, z: smax(smax((y - under(x, z)) * .5, LOOSE(x, z) - .1, .03), under(x, z) - .3 - y, .02), (-5.45, -1.5), (2.0, 5.2), (-6.8, -4.0), felt, .06, .06, None, [(round_hole, 'y', 1, 7, None)])
plug = (-3.98, -4.86)
top_foam = lambda x, z: under(x, z) + .1
sculpt('floor_foam', lambda x, y, z: smax((y - top_foam(x, z)) * .5, under(x, z) - .08 - y, .02), (-5.4, -2.2), (2.2, 4.4), (-6.65, -4.4), foam, .05, .1, None, [([(x, z) for x, z in FOAM.points], 'y', 1, 7, 'only')])
sheet = sculpt('v', lambda x, y, z: smax(smax((y - under(x, z) + .1) * .5, np.hypot(x - HOLE[0], z - HOLE[1]) - .45, .03), under(x, z) - .4 - y, .02), (-4.0, -3.0), (2.0, 4.8), (-5.25, -4.2), paint, .05, .15)
cap = np.array((plug[0], float(top_foam(np.float64(plug[0]), np.float64(plug[1]))), plug[1]))
join('floor_patch', [sheet, pipe([cap + slant * h for h in (-.1, .02, .035)], [.21, .21, .17], foam, 24), pipe([cap + slant * h for h in (-.1, .03, .042)], [.14, .14, .12], black, 24), pipe([cap + slant * h for h in (.02, .055)], [.03, .025], m.material('plug_yellow', (.7, .7, .03), 0, .5), 12)])
join('drain_grommet', [pipe([hub + slant * h for h in (-.1, .02, .06, .1)], [.2, .2, .17, .13], black, 28)])
hose = smooth_line([hub + slant * -.06, hub + slant * .12, hub + slant * .3 + (.04, .05, 0), hub + slant * .42 + (.22, .16, .02), (-2.98, hy + .78, -4.58), (-2.6, hy + .98, -4.48), (-2.25, 4.4, -4.5), (-2.0, 4.6, -4.62)], .08)
join('drain_hose', [pipe(hose, .1, black, 16)])
# the plastic panels at the sides of the console, by the feet: each runs forward from an upright seam and curves down to a point
SIDE_PANEL = outline([(-6.6, 2.55), (-6.6, 5.5), (-6.1, 5.38), (-5.72, 5.0), (-5.42, 4.4), (-5.0, 4.05), (-4.72, 3.65), (-4.8, 3.3), (-5.3, 2.85), (-5.9, 2.6)], 2, .1)
bend_in = lambda z: .12 * step(z, -5.8, -4.7)
one = sculpt('v', lambda x, y, z: smax(SIDE_PANEL(z, y), np.abs(x + 1.42 - bend_in(z)) - .13, .04), (-1.6, -1.1), (2.5, 5.6), (-6.65, -4.6), panel, .035, .2)
clips = [block((-1.47, -1.36), (y - .09, y + .09), (-6.62, -6.5), black, .02) for y in (3.1, 4.1, 5.0)]
one = join('console_side_panel_r', [one, *clips])
moved(one, (0, 0, 0), 'console_side_panel', True)

kick = lambda x, y, z: smax(smax(smax(outline([(2.4, -4.0), (2.4, -5.5), (3.4, -5.3), (4.5, -4.98), (6.5, -4.78), (9.0, -4.75), (9.0, -4.0)], 1)(y, z), 7.2 - x, .08), x - 8.3, .05), field(x, y, z) + .26, .05)
one = sculpt('kick_panel', kick, (7.1, 8.35), (2.35, 9.05), (-5.55, -3.95), panel, .07, .12)
moved(one, (0, 0, 0), 'kick_panel_r', True)


join('sill_covers', [block(tuple(sorted((s * 7.2, s * 8.05))), (2.3, 3.05), z, panel, .08) for s in (1, -1) for z in ((-14.95, -4.6), (-22.0, -15.8))])


BORDER = curve((-24, 9.5), (-26, 9.15), (-29, 9.0), (-32, 9.05), (-34, 9.3))                      # carpet below, plastic above


def cargo(x, y, z):
    """The side of the cargo area: it bulges over the wheel, and is wide open behind it."""
    a = np.abs(x)
    wheel_side = 5.3 + .28 * np.clip(y - 7, 0, 3) ** 1.5 * .55
    wall = wheel_side + (1.0 - .12 * np.clip(y - 7, 0, 3)) * step(-z, 29.2, 31.6) + .16 * step(y - BORDER(z), -.14, .14)
    o = smax(skin(x, y, z) + .24, wall - a, .3)
    return smax(smax(o, smax(6.72 - y, y - 11.1, .1), .1), smax((z + 24.7 - .45 * (y - 7)) * .92, -34.0 - z, .1), .12)


low_part = [(6, -24), *[(float(BORDER(z)), z) for z in np.linspace(-23, -35, 30)], (6, -35)]
low_part[0] = (6, -23)
for s, e in ((1, ''), (-1, '_r')):
    f = lambda x, y, z: cargo(x, y, z)
    lid = [(7.95, -27.6), (7.5, -27.95), (7.3, -27.55), (7.3, -26.95), (7.75, -26.75), (7.98, -27.0)]
    bits = [sculpt('v', f, tuple(sorted((s * 5.2, s * 8.3))), (6.65, 11.2), (-34.1, -22.4), panel, .08, .2, None, [(outline(lid, 2), 'x', *((0, 6.4) if s > 0 else (-6.4, 0)), soft), (low_part, 'x', *((0, 9) if s > 0 else (-9, 0)), carpet)])]
    bits += [seam(f, [(float(BORDER(z)), z) for z in np.linspace(-24.6, -33.8, 40)], 'x', s * 4.5, s * 8, black, .014), seam(f, outline(lid, 2).points, 'x', s * 4.5, s * 8, black, .012, closed=True)]
    bits += [seam(f, [(7.75, -30.9), (7.6, -32.2), (7.75, -33.8)], 'x', s * 4.5, s * 8, soft, .02)]            # the lid of the side box, behind the wheel
    hook = np.array((s * 5.28, 7.3, -25.9))
    bits += [pipe([hook, hook + (-s * .12, 0, 0)], .06, chrome, 12), pipe([hook + (-s * .1, -.14 + .13 * math.sin(t), .13 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 18)], .025, chrome, 8)]
    join('cargo_side' + e, bits)
deck = lambda x, y, z: smax(smax(np.abs(x) - 5.55 - 1.0 * step(-z, 29.2, 31.6), np.abs(y - 6.98) - .09, .04), smax(z + 24.7, -33.45 - z, .05), .05)
lines = [seam(deck, [(-5.4, z), (5.4, z)], 'y', 8, 6.5, black, .012) for z in (-27.4, -30.2)] + [seam(deck, [(s * 5.45, -28.6), (s * 5.5, -33.4)], 'y', 8, 6.5, soft, .03) for s in (1, -1)]
grips = []
for x in (3.3, -3.3):                                                               # the two round handles that lift the floor
    cup = lambda r, h: [(x + r * math.cos(t), 7.07 + h, -32.3 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    grips += [loft('v', [cup(.36, -.02), cup(.36, .02), cup(.33, .03), cup(.27, .02)], panel), loft('v', [cup(.27, .0), cup(.27, .024)], black), block((x - .27, x + .27), (7.08, 7.12), (-32.35, -32.25), panel, .015)]
join('cargo_floor', [sculpt('v', deck, (-6.7, 6.7), (6.8, 7.1), (-33.5, -24.6), carpet, .07, .15), *lines, *grips])
plate = lambda x, y, z: smax(smax(smax(y - 7.12 + .5 * step(-z, 34.1, 34.55), 6.85 - y - .45 * step(-z, 34.0, 34.5), .04), np.abs(x) - 5.7, .1), smax(z + 33.42, field(x, y, z) + .24, .04), .04)
ribs = [seam(plate, [(x, -33.55), (x, -34.15)], 'y', 8, 6, panel, .03) for x in np.linspace(-5.3, 5.3, 23) if abs(x) > .4]
join('cargo_sill', [sculpt('v', plate, (-5.8, 5.8), (6.2, 7.2), (-34.9, -33.4), panel, .05, .15), *ribs, block((-.1, .1), (6.9, 7.14), (-34.2, -33.75), black, .02)])
# where the battery takes in its cooling air: beside the rear seat, on the right
lean = lambda *p: tuple(R_BACK(np.array([p], float))[0])
bolster = lambda x, b, c: smax(smax(smax(field(x, 5.0 + b * math.cos(math.radians(25)) + c * math.sin(math.radians(25)), -23.35 - b * math.sin(math.radians(25)) + c * math.cos(math.radians(25))) + .2, 6.25 - .5 * step(b, 4.2, 5.6) - x, .1), smax(c - .34, -.5 - c, .1), .2), smax(b - 5.3, -2.6 - b, .1), .15)
side = sculpt('rear_side_trim', bolster, (5.6, 8.4), (-2.65, 6.35), (-.55, .4), panel, .07, .08, R_BACK)
moved(side, (0, 0, 0), 'rear_side_trim_r', True)
rim = [(-6.4, .3), (-6.95, .3), (-7.05, 2.4), (-6.45, 2.4)]
join('battery_vent', [loft('v', [[lean(x + s * k, b + (k if b < 1 else -k), c) for (x, b), s in zip(rim, (-1, 1, 1, -1))] for k, c in ((0, .3), (0, .38), (.04, .4))], black)] +
     [loft('v', [[lean(x, b + q, c) for q, c in ((-.03, .38), (.03, .38), (.02, .44), (-.02, .44))] for x in (-6.97, -6.47)], panel) for b in np.linspace(.45, 2.25, 13)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
        if o.name[0] == 'v' and o.name[1:2] in ('', '.'):
            raise SystemExit(f'STOPPED: {o.name} belongs to no part')
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/cabin.glb')
if '--pictures' in sys.argv:
    hide = [o for o in bpy.context.scene.objects if o.name.split('.')[0].removesuffix('_r') in ('headliner', 'sun_visors', 'overhead_console', 'inside_mirror', 'grab_handles')]
    m.picture(f'{out}/roof.png', eye=(0, 9.5, -24), look=(0, 11.5, -8), size=(1000, 640))
    for o in hide:
        bpy.data.objects.remove(o)
    for n, eye, look in (('seats', (14, 17, -4), (0, 6, -16)), ('seats_b', (0, 13, -8), (0, 6.5, -20)), ('door', (0, 9, -12), (7, 7.2, -11))):
        m.picture(f'{out}/{n}.png', eye=eye, look=look, size=(1100, 700))
