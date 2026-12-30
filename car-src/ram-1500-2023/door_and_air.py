"""Builds what is inside the doors and around the heater and A/C box of the 2023 Ram 1500 crew cab.
Which parts there are, how many fasteners hold them and how they sit to each other is read off the manual's drawings.
Sizes and places without a number in the manual are estimates: read off those drawings in proportion, then fitted to the doors and the dash of this model.
Run from the repo's folder: python3 car-src/ram-1500-2023/door_and_air.py OUT_FOLDER
It writes door_inside.glb (front doors), door_inside_rear.glb and cabin_air.glb."""
import functools
import json
import struct

import shapes
from shapes import *  # noqa: F403

cut = functools.partial(shapes.cut, first='MANIFOLD')
OUT = sys.argv[1]
plastic = m.material('dash_lower', (.055, .055, .06), 0, .7)
carrier_mat = m.material('carrier', (.028, .028, .03), 0, .62)
light = m.material('plastic_light', (.5, .5, .48), 0, .6)
white = m.material('marks', (.8, .82, .85), 0, .5)
orange = m.material('high_voltage', (.8, .25, .02), 0, .5)
cone = m.material('speaker_cone', (.05, .05, .055), 0, .9)
foam = m.material('foam', (.07, .07, .072), 0, 1)
alone = lambda name, *a: put(name, *a, twin=False)
unit = lambda d: V(*d) / np.linalg.norm(V(*d))
IN, OUTB = (-1, 0, 0), (1, 0, 0)                             # toward the cab, away from it


def plate(outline, axis, lo, hi, mat, holes=()):
    """An outline with holes in it."""
    o = prism(outline, axis, lo, hi, mat)
    for h in holes:
        cut(o, prism(h, axis, lo - .1, hi + .1, mat))
    return o


def frame(outline, w, axis, lo, hi, mat):
    """Only the edge of an outline, w wide."""
    return plate(outline, axis, lo, hi, mat, [inset(outline, w)])


def oval(a, b, ra, rb, n=22):
    return [(a + ra * math.cos(t), b + rb * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def rect(a0, a1, b0, b1, r=.05, steps=2):
    return round_off([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], r, steps)


def bar(a, b, w, axis, lo, hi, mat):
    """A rib from one point of a plane to another, w wide."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a) * w / 2
    n = np.array([-d[1], d[0]])
    return prism([tuple(a + n), tuple(a - n), tuple(b - n), tuple(b + n)], axis, lo, hi, mat)


def spaced(points, n, first=0):
    """n points, evenly along a closed outline."""
    P = [np.array(p, float) for p in points]
    P.append(P[0])
    s = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P, P[1:])])
    return [(float(np.interp(q, s, [p[0] for p in P])), float(np.interp(q, s, [p[1] for p in P]))) for q in (np.arange(n) + first) * s[-1] / n]


def bent(points, n):
    """n points along a smooth curve through the given ones."""
    P = [V(*p) for p in points]
    Q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        Q += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, 13)[:-1]]
    Q.append(P[-1])
    s = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(Q, Q[1:])])
    return [V(*(np.interp(q, s, [p[k] for p in Q]) for k in range(3))) for q in np.linspace(0, s[-1], n)]


def bellows(points, r, folds, mat, deep=.8, sides=10):
    """A corrugated boot along a path."""
    return tube('tool', bent(points, folds * 2 + 1), [r * (1 if i % 2 else deep) for i in range(folds * 2 + 1)], mat, sides=sides, bend=False)


def wire(points, r, mat, sides=8):
    n = max(2, int(len(points) * (2.5 if r > .045 else 1.8))) if len(points) > 2 else 2
    return tube('tool', bent(points, n), r, mat, sides=sides, bend=False)


def rod(a, b, r, mat, sides=None):
    """As in shapes.py, with fewer sides on thin ones."""
    return shapes.rod(a, b, r, mat, sides or int(np.clip(5 + r * 55, 8, 20)))


def head(p, out, size, long, mat=zinc):
    """A bolt with a flange under its head."""
    p, d = V(*p), unit(out)
    return [rod(p, p + d * size * .3, size * 1.55, mat, 8), tube('tool', [p + d * size * .2, p + d * size * 1.25], size, mat, sides=6), rod(p - d * long, p, size * .55, mat, 6)]


def nut(p, out, size, thick, stud):
    """A flange nut on its stud."""
    p, d = V(*p), unit(out)
    return [rod(p, p + d * thick * .3, size * 1.5, zinc, 8), tube('tool', [p + d * thick * .2, p + d * thick], size * 1.1, zinc, sides=6), rod(p - d * .06, p + d * (thick + stud), size * .6, zinc, 8)]


def flat_screw(p, out, size, long):
    """A six-lobe screw whose head sinks into its plate."""
    p, d = V(*p), unit(out)
    return [tube('tool', [p - d * long, p - d * size * .8, p + d * size * .1, p + d * size * .25], [size * .5, size * .5, size, size * .8], zinc, sides=10, bend=False), rod(p, p + d * size * .28, size * .35, dark, 6)]


# ================================================================ the doors
SKIN = [(5.4, 9.58), (6.6, 9.65), (6.9, 9.66), (7.1, 9.76), (7.8, 9.82), (9.4, 9.87), (10.2, 9.86), (11, 9.78), (11.8, 9.61), (12.6, 9.44), (13, 9.29)]  # inside of the outer skin: (height, x)
SHEET = 8.915                                                # just outside the inner sheet of the door
PAN = 9.24                                                   # the deep middle of the carrier plate
skin = lambda y: float(np.interp(y, *zip(*SKIN)))
rail_x = lambda y: float(np.interp(y, (7, 11.7, 12.1, 12.5, 12.95), (9.35, 9.35, 9.32, 9.26, 9.18)))

# rails: (z, lower end, how far beside the rail its glass bolt is). look: the height at which the glass bolts show in their holes in the carrier plate, behind the plugs
DOORS = {
    'front': dict(pillar=-5.90, wall=-6.36, end=-16.92, jamb=-17.08, speaker=(-9.9, 9.2), rails=((-10.55, 7.3, .7), (-13.5, 7.3, -.72)), look=7.6, motor=(-12.42, 9.72), barrel=(-.72, -.69), bolts=12, first=.35, latch=9.72, handle=(-13.75, -16.15), release=-11.3,
                  glass=(-7.95, -16.0), beam=((6.35, -6.45), (7.1, -16.85)),
                  outline=DOOR_OPENING['front'],
                  pan=[(-8.55, 11.5), (-14.9, 11.5), (-15.1, 11.2), (-15.1, 9.2), (-14.75, 7.35), (-14.5, 7.1), (-9.75, 7.1), (-9, 7.55), (-8.35, 8.5), (-8.25, 9.9), (-8.6, 10.9)], turn=(45, 32), ribs=((-13.8, -12.95, 7.15, 7.95), (-10.15, -10.85, 7.15, 7.8))),
    'rear': dict(pillar=-17.36, wall=-17.8, end=-27.22, jamb=-27.46, speaker=(-19.25, 9.2), rails=((-21.3, 7.95, 0), (-22.7, 7.95, 0)), look=8.4, motor=(-23.4, 9.6), barrel=(1, .12), bolts=13, first=.95, latch=9.95, handle=(-24.05, -26.45), release=-20.5,
                 glass=(-18.35, -25.85), beam=((6.45, -17.85), (7.75, -27.15)),
                 outline=DOOR_OPENING['rear'],
                 pan=[(-18.6, 11.5), (-25.2, 11.5), (-25.4, 11.2), (-25.35, 9.9), (-24.75, 8.45), (-23.85, 7), (-20.3, 7), (-19.2, 7.35), (-18.45, 7.75), (-18.35, 9.9), (-18.6, 10.9)], turn=(0, 0), ribs=((-23.05, -23.85, 7.35, 8.2), (-18.75, -19.45, 10.62, 11.3))),
}


def looks(D):
    """Where the round holes for the glass bolts are: straight below the bolts, both at one height."""
    return [(z + side, D['look']) for z, _, side in D['rails']]


def carrier(name, D):
    """The ribbed plastic plate that closes the door: a flat rim, a deep middle, the ring for the speaker."""
    out, pan, (sz, sy) = inset(round_off(D['outline'], .35, 3), -.15), round_off(D['pan'], .3, 3), D['speaker']     # it reaches 2 cm past the edge of the opening, so that its bolts go into the sheet
    hole = oval(sz, sy, .7, 1.08)
    z0, z1 = max(p[0] for p in D['pan']), min(p[0] for p in D['pan'])
    fields = list(zip(np.linspace(z0 - .3, z1 + .3, 5), (.5, .9, .9, .9, .5)))       # shallow pockets along the top edge
    rim = plate(out, 'x', SHEET, SHEET + .04, carrier_mat, [inset(pan, .04), hole] + [rect(z - w / 2 + .04, z + w / 2 - .04, 11.79, 12.31, .07) for z, w in fields])
    tub = cut(prism(pan, 'x', SHEET + .01, PAN + .04, carrier_mat), prism(inset(pan, .045), 'x', SHEET - .1, PAN, carrier_mat))
    cut(tub, prism(hole, 'x', 8, 10, carrier_mat))
    for z, y in looks(D):
        cut(tub, prism(circle(z, y, .19, 16), 'x', 8, 10, carrier_mat))
    ring = plate(oval(sz, sy, .86, 1.25), 'x', SHEET + .06, PAN + .03, carrier_mat, [hole])
    bead = frame(inset(out, .035), .035, 'x', SHEET + .035, SHEET + .075, foam)
    P = [rim, tub, ring, bead]
    free = lambda a, b: all(min(math.hypot(a[0] + (b[0] - a[0]) * t - z, a[1] + (b[1] - a[1]) * t - y) for t in np.linspace(0, 1, 9)) > .27 for z, y in looks(D))
    clear_of = lambda z, y: ((z - sz) / .86) ** 2 + ((y - sy) / 1.25) ** 2 > 1.05
    for u0, u1, y0, y1 in D['ribs']:                         # the crossed ribs that stiffen the low corners
        n = 4
        for i in range(1, n):
            a, b, a_, b_ = u0 + (u1 - u0) * i / (n - 1), y0 + (y1 - y0) * i / (n - 1), u0 + (u1 - u0) * (i - 1) / (n - 1), y1 - (y1 - y0) * (i - 1) / (n - 1)
            for k, (p, q) in enumerate((((a, y0), (u0, b)), ((a, y1), (u1, b)), ((a_, y0), (u1, b_)))):
                P += [bar(p, q, .035, 'x', PAN - .12 - .005 * k, PAN + .01, carrier_mat)] if p != q and math.dist(p, q) > .1 and free(p, q) else []
    top = 11.32
    for k in np.linspace(.2, .9, 6):                        # upright ribs along the top of the middle
        z = z0 + (z1 - z0) * k
        P += [bar((z, top - .75), (z, top + .1), .04, 'x', PAN - .14, PAN + .01, carrier_mat)] if clear_of(z, top - .75) else []
    P += [bar((sz - .95, top - .85), (z1 + .4, top - .85), .05, 'x', PAN - .16, PAN + .01, carrier_mat), bar((sz - 1.0, top - 1.0), (sz - .75, sy + 1.05), .05, 'x', PAN - .2, PAN + .01, carrier_mat)]
    for z, w in fields:
        P.append(prism(rect(z - w / 2, z + w / 2, 11.75, 12.35, .08), 'x', SHEET + .035, SHEET + .085, carrier_mat))
    mz, my = D['motor']                                      # the raised arms between the ring, the motor and the rear edge
    P.append(prism(round_off([(sz - .72, sy + 1.12), (sz - 1.05, sy + .75), (mz + .75, my + .62), (mz - .2, my + .75), (z1 + .06, my + .95), (z1 + .06, my + 1.12), (mz, my + .95), (mz + .7, my + .85)], .06, 3), 'x', PAN - .07, PAN + .01, carrier_mat))
    low = min(p[1] for p in D['pan'])
    P.append(prism(round_off([(sz - .5, low + .06), (max(mz - .55, z1 + 1.65), low + .06), (max(mz - .6, z1 + 1.5), low + .95), (mz + .4, low + 1.05), (sz - 1.02, low + .3)], .08, 3), 'x', PAN - .05, PAN + .01, carrier_mat))
    for i in range(10):                                      # short ribs around the ring
        a = 2 * math.pi * i / 10 + .1
        P.append(bar((sz + .84 * math.cos(a), sy + 1.23 * math.sin(a)), (sz + .97 * math.cos(a), sy + 1.38 * math.sin(a)), .04, 'x', PAN - .13, PAN + .01, carrier_mat))
    put(f'door_carrier_{name}', P)
    put(f'door_carrier_bolts_{name}', [head((SHEET, y, z), IN, .06, .12) for z, y in spaced(inset(out, .12), D['bolts'], D['first'])])
    caps = []
    for (z, y), turn in zip(looks(D), D['turn']):            # round covers on their strap: behind them are the bolts of the glass
        t = math.radians(turn)
        q = lambda a, b: (z + a * math.cos(t) - b * math.sin(t), y + a * math.sin(t) + b * math.cos(t))
        caps += [prism([q(*p) for p in round_off([(-.1, -.42), (.1, -.42), (.24, .02), (-.24, .02)], .08, 3)], 'x', PAN - .035, PAN + .005, light), rod((PAN - .08, y, z), (PAN + .02, y, z), .23, light, 18), rod((PAN - .11, y, z), (PAN - .07, y, z), .15, light, 14),
                 bar(q(-.13, 0), q(.13, 0), .035, 'x', PAN - .15, PAN - .1, light), bar(q(0, -.13), q(0, .13), .035, 'x', PAN - .15, PAN - .1, light), rod((PAN - .07, *q(0, -.33)[::-1]), (PAN + .02, *q(0, -.33)[::-1]), .05, light, 8)]
    put(f'door_plugs_{name}', caps)


def motor(name, D):
    """The window motor: a round gear case with three ears, and a round motor beside it."""
    z, y = D['motor']
    d = unit((0, D['barrel'][1], D['barrel'][0]))
    side = np.cross(d, V(1, 0, 0))
    c = V(9.1, y, z)
    P = [rod((9.0, y, z), (PAN, y, z), .34, cast, 26), rod((8.96, y, z), (9.01, y, z), .27, cast, 26), rod((8.945, y, z), (8.97, y, z), .11, cast, 16), rod((9.2, y, z), (9.33, y, z), .13, steel, 14)]
    P += [bar((z, y), (z + .3 * math.cos(a), y + .3 * math.sin(a)), .035, 'x', 8.975, 9.01, cast) for a in np.arange(6) * math.pi / 3 + .3]
    P += [brick(c + d * .2, d, (1, 0, 0), .34, .22, .36, cast), rod(c + d * .5 - V(.01, 0, 0), c + d * 1.22 - V(.01, 0, 0), .15, steel, 22), rod(c + d * .48 - V(.01, 0, 0), c + d * .6 - V(.01, 0, 0), .165, plastic, 22), rod(c + d * 1.21 - V(.01, 0, 0), c + d * 1.27 - V(.01, 0, 0), .07, steel, 14)]
    s = 1 if name == 'front' else -1
    P += [brick(c + d * .42 + side * s * .1, side * s, (1, 0, 0), .3, .17, .28, plastic)] + plug(c + d * .42 + side * s * .36, side * s, (1, 0, 0), .22, .13, .2)
    ears = [math.atan2(d[1], d[2]) + math.radians(a) for a in (100, 180, 260)]
    spots = [(z + .42 * math.cos(a), y + .42 * math.sin(a)) for a in ears]
    P += [rod((9.12, b, a), (PAN, b, a), .085, cast, 14) for a, b in spots] + [bar((z + .25 * math.cos(a), y + .25 * math.sin(a)), q, .13, 'x', 9.13, PAN, cast) for a, q in zip(ears, spots)]
    put(f'window_motor_{name}', P)
    put(f'window_motor_screws_{name}', [head((9.12, b, a), IN, .045, .16) for a, b in spots])


def regulator(name, D):
    """Two rails behind the carrier plate, the blocks that lift the glass, and the cable that pulls them."""
    P, grey, bolts, (mz, my) = [], [], [], D['motor']
    drum = V(9.37, my, mz)
    P += [rod((PAN + .045, my, mz), (9.42, my, mz), .3, plastic, 20), rod((9.41, my, mz), (9.44, my, mz), .2, plastic, 20)]
    for z, low, side in D['rails']:
        ys = [low, 11.7, 12.1, 12.5, 12.86]
        sec = [(-.15, -.035), (.15, -.035), (.15, .035), (.11, .035), (.11, -.005), (-.11, -.005), (-.11, .035), (-.15, .035)]
        P.append(loft('tool', [[(rail_x(y) + b, y, z + a) for a, b in sec] for y in ys], zinc))
        for y in (low + .02, 12.72):                         # pulleys at both ends
            x = rail_x(y) + .05
            P += [rod((x, y, z), (x + .06, y, z), .15, light, 16), rod((x - .03, y, z), (x + .08, y, z), .05, zinc, 10), brick((x - .06, y, z), (0, 1 if y > 10 else -1, 0), (1, 0, 0), .3, .05, .2, zinc)]
        P += [rod((PAN + .03, y, z), (rail_x(y) - .02, y, z), .09, carrier_mat, 12) for y in (D['look'] + .5, 11.2)]
        q = lambda y, k=0: V(rail_x(y) + .085, y, z + k)
        P.append(wire([q(low + .02, .12), q(11.7, .12), q(12.2, .12), q(12.7, .12)], .014, steel, 4))
        s = 1 if z > mz else -1
        P.append(wire([q(low - .12, s * -.05), V(9.42, low + .5, z - s * .28), drum + V(.03, -.2, s * .2)], .032, white))
        P.append(wire([q(12.84, s * -.05), V(9.28, 12.7, z - s * .5), V(9.4, 11.6, (z * .4 + mz * .6)), drum + V(.03, .21, s * .18)], .032, white))
        x = rail_x(12.62)                                    # the block that holds the glass
        b = z + side                                         # the glass bolt: beside the rail in the front doors
        lo, hi = min(z, b) - .26, max(z, b) + .26
        grey += [prism(rect(lo, hi, 12.42, 12.84, .07), 'x', x - .1, x - .04, light), prism(rect(z - .2, z + .2, 12.46, 12.8, .05), 'x', x + .04, x + .1, light), box((x - .1, 12.46, z + .16), (x + .1, 12.8, z + .24), light), box((x - .1, 12.46, z - .24), (x + .1, 12.8, z - .16), light),
                 rod((x - .15, 12.72, b), (x - .08, 12.72, b), .085, light, 14)]
        grey += [box((x - .05, v, min(z, b)), (x + .02, v + .035, max(z, b) + .2), light) for v in (12.47, 12.62, 12.77)] if side else []
        bolts += head((x - .16, 12.72, b), IN, .055, .26)
    put(f'window_regulator_{name}', P)
    put(f'window_lift_plates_{name}', grey)
    put(f'door_glass_bolts_{name}', bolts)
    # the edge of the glass that is always inside the door, with a tab at each block
    z0, z1 = D['glass']
    sec = [(8.965, 13.82), (9.025, 13.82), (9.075, 13.3), (9.095, 13.0), (9.035, 13.0), (9.015, 13.3)]
    P = [prism(sec, 'z', z1, z0, glass if name == 'front' else privacy)]
    for z, _ in looks(D):
        P.append(loft('tool', [[(x + a, y, z + s * w) for a, s in ((-.025, 1), (.025, 1), (.025, -1), (-.025, -1))] for x, y, w in ((9.066, 13.05, .55), (9.09, 12.86, .28), (rail_x(12.62) - .13, 12.6, .22))], glass if name == 'front' else privacy))
    put(f'door_glass_lower_{name}', P)


def speaker(name, D):
    """A 6 x 9 speaker: flange with four ears, paper cone, open basket and magnet."""
    z, y = D['speaker']
    x = SHEET + .005
    ring = lambda ra, rb, x_, n=24: [(x_, b, a) for a, b in oval(z, y, ra, rb, n)]
    P = [cut(prism(oval(z, y, .78, 1.17), 'x', x, x + .05, plastic), prism(oval(z, y, .66, 1.05), 'x', 8, 10, plastic))]
    ears = [(z + a * .6, y + b * .98) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    P += [prism(circle(a, b, .1, 12), 'x', x, x + .05, plastic) for a, b in ears]
    P.append(loft('tool', [ring(.12, .12, x + .27), ring(.56, .93, x + .07), ring(.6, .98, x + .025), ring(.64, 1.03, x + .02), ring(.66, 1.05, x + .06), ring(.57, .94, x + .09), ring(.13, .13, x + .3)], cone))
    P.append(loft('tool', [ring(r, r, x + .27 - h, 20) for r, h in ((.2, 0), (.17, .05), (.1, .085), (.03, .095))], plastic))
    for a in np.arange(8) * math.pi / 4 + .39:               # arms of the basket
        c, s = math.cos(a), math.sin(a)
        P.append(tube('tool', [(x + .03, y + 1.1 * s, z + .71 * c), (x + .42, y + .4 * s, z + .36 * c)], .055, plastic, .03, 4, False))
    P += [rod((x + .38, y, z), (x + .43, y, z), .42, plastic, 20), rod((x + .43, y, z), (x + .6, y, z), .36, steel, 20), rod((x + .6, y, z), (x + .63, y, z), .3, zinc, 18), rod((x + .63, y, z), (x + .65, y, z), .12, plastic, 14)]
    P += [brick((x + .16, y - 1.0, z + .12), (0, -.35, 0), (1, 0, 0), .24, .12, .1, plastic)]
    put(f'door_speaker_{name}', P)
    put(f'door_speaker_screws_{name}', [head((x, b, a), IN, .038, .2) for a, b in ears])


def latch(name, D):
    """The latch at the end of the door, its cover, the rod up to the outer handle, and the striker on the body."""
    z, y, body = D['end'], D['latch'], D['jamb']
    case = [(9.0, y + .75), (9.52, y + .75), (9.56, y + .62), (9.56, y - .45), (9.42, y - .68), (9.0, y - .68), (9.0, y - .12), (9.34, y - .12), (9.38, y - .05), (9.38, y + .08), (9.34, y + .13), (9.0, y + .13)]
    P = [prism(round_off(case, .05, 3), 'z', z + .01, z + .3, plastic), prism([(9.02, y + .7), (9.5, y + .7), (9.5, y + .2), (9.02, y + .2)], 'z', z + .28, z + .4, plastic)]
    P += [prism([(9.12, y - .12), (9.3, y - .16), (9.3, y - .5), (9.12, y - .5)], 'z', z + .28, z + .36, plastic)]
    P += [rod((a, y + b, z + .28), (a, y + b, z + .43), .05, zinc, 10) for a, b in ((9.45, .4), (9.42, -.35))]
    P += [tube('tool', [(9.22 + .16 * math.cos(a), y + .0 + .16 * math.sin(a), z + .12) for a in np.radians((-110, -60, 0, 60, 110))], .035, steel, .05, 8)]         # the claw that takes the striker
    inner = [(z + .3, y + .78), (z + .95, y + .78), (z + 1.02, y + .6), (z + 1.0, y - .15), (z + .7, y - .75), (z + .3, y - .75)]
    P.append(prism(round_off(inner, .08, 3), 'x', 9.06, 9.2, plastic))
    P += [prism([(z + a, y + b), (z + a + .1, y + b), (z + a + .1, y + b + .5), (z + a, y + b + .5)], 'x', 9.18, 9.24, plastic) for a, b in ((.45, -.6), (.65, -.3), (.8, .1))]
    P += plug((9.13, y + .77, z + .72), (0, 1, 0), (1, 0, 0), .3, .13, .22)
    put(f'door_latch_{name}', P)
    cover = [(z + .34, y + .7), (z + .98, y + .7), (z + .98, y + .05), (z + .86, y - .6), (z + .8, y - 1.55), (z + .5, y - 1.55), (z + .42, y - .6), (z + .34, y - .5)]
    put(f'door_latch_cover_{name}', prism(round_off(cover, .07, 3), 'x', 9.01, 9.055, light), [prism(rect(z + a, z + a + .1, y + b, y + b + .12, .03), 'x', 8.985, 9.015, light) for a, b in ((.4, .5), (.82, .5), (.6, -.55), (.6, -1.35))], bar((z + .66, y + .55), (z + .66, y - 1.4), .04, 'x', 8.99, 9.02, light))
    wall_z = z - .04
    put(f'door_latch_bolts_{name}', [flat_screw((a, y + b, wall_z), (0, 0, -1), .065, .3) for a, b in ((9.14, .42), (9.42, .42), (9.3, -.42))])
    # striker
    w, h = .24, .36
    pl = [(9.2 - w, y - h + .12), (9.2 - w + .1, y - h), (9.2 + w - .1, y - h), (9.2 + w, y - h + .12), (9.2 + w, y + h - .12), (9.2 + w - .1, y + h), (9.2 - w + .1, y + h), (9.2 - w, y + h - .12)]
    zz = body + .045
    put(f'door_striker_{name}', prism(pl, 'z', body, zz, zinc), tube('tool', [(9.09, y, zz - .02), (9.09, y, zz + .12), (9.1, y, zz + .24), (9.14, y, zz + .29), (9.24, y, zz + .29), (9.29, y, zz + .24), (9.3, y, zz + .12), (9.3, y, zz - .02)], .045, zinc, sides=8, bend=False),
        [rod((x, y, zz - .01), (x, y, zz + .03), .075, zinc, 14) for x in (9.09, 9.3)])
    put(f'door_striker_bolts_{name}', [flat_screw((9.2, y + s * .24, zz), (0, 0, 1), .075, .25) for s in (1, -1)])
    # the bracket behind the outer handle, the rod to it and the support that holds both
    a, b = D['handle']
    hy, x = 12.02, 9.385
    P = [prism(round_off([(a, hy - .1), (a, hy + .1), (a - .5, hy + .2), (b + .55, hy + .2), (b + .1, hy + .12), (b, hy), (b + .1, hy - .2), (b + .7, hy - .26), (a - .5, hy - .16)], .07, 3), 'x', x - .025, x + .02, plastic)]
    P += [bar((a - .15, hy + s * .1), (b + .2, hy + s * .1), .04, 'x', x - .06, x - .02, plastic) for s in (1, -1)] + [bar((k, hy - .13), (k, hy + .13), .03, 'x', x - .055, x - .02, plastic) for k in np.linspace(a - .35, b + .75, 6)]
    P += [rod((x - .1, hy, b + .42), (x + .01, hy, b + .42), .1, plastic, 16), wire([(x - .055 + .045 * math.cos(q * 2.1), hy - .13 + q * .02, b + .62 + .045 * math.sin(q * 2.1)) for q in range(14)], .013, zinc, 4)]
    P += [tube('tool', [(x - .09, hy, b + .42), (x - .09, hy - .12, b + .28), (x - .09, hy - .24, b + .2)], .045, light, .025, 8)]
    put(f'door_handle_bracket_{name}', P)
    put(f'door_handle_rod_{name}', wire([(x - .1, hy - .24, b + .2), (x - .16, hy - .4, b + .2), (9.27, y + 1.3, z + .62), (9.27, y + .95, z + .55), (9.25, y + .55, z + .5)], .026, orange), rod((x - .15, hy - .24, b + .2), (x - .04, hy - .24, b + .2), .05, orange, 10), rod((9.18, y + .55, z + .5), (9.32, y + .55, z + .5), .05, orange, 10))
    top = hy - .27
    P = [loft('tool', [[(x_ + s * .015, yy, z + zc + k * wd) for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x_, yy, zc, wd in ((9.4, y + .6, .2, .1), (9.42, y + .95, .22, .1), (9.38, top - .15, .34, .12), (9.35, top + .1, .4, .14), (9.345, top + .3, .4, .14))], zinc)]
    put(f'door_latch_bracket_{name}', P, head((9.33, top + .16, z + .4), IN, .045, .06), head((9.39, y + .68, z + .2), IN, .045, .06))
    # cables: from the latch to the inside handle and to the lock of the outer handle
    rz = D['release']
    p0 = V(9.13, y + .5, z + 1.0)
    mid = min(p[0] for p in D['pan'])
    P = [wire([p0, p0 + V(0, .1, .2), V(9.11, 10.7, mid + .1), V(9.1, 10.85, mid + .5), V(9.12, 11.25, mid + .95), V(9.2, 11.75, mid + 1.35), V(9.12, 12.25, mid + 2.2), V(9.04, 12.42, rz - .35), V(8.97, 12.45, rz)], .032, white), rod((8.93, 12.45, rz), (9.02, 12.45, rz), .075, plastic, 14), rod(p0 - V(0, .02, .03), p0 + V(0, .06, .16), .05, plastic, 10)]
    q0 = V(9.2, y + .28, z + 1.0)
    P += [wire([q0, q0 + V(.02, .06, .2), V(9.27, 11.2, z + 1.35), V(9.3, 11.75, z + 1.2), V(x - .05, hy - .12, b + .75)], .028, black), rod(q0 - V(0, .01, .03), q0 + V(0, .03, .12), .045, plastic, 10)]
    put(f'door_cables_{name}', P)


def front_edge(name, D):
    """What joins the door to the pillar: two hinges, the check strap and the rubber boot of the wires. Also the metal ends of the door that these and the latch sit on."""
    z0, z1, end, y = D['pillar'], D['wall'], D['end'], D['latch']
    ys = [6.4, 6.88, 7.2, 7.8, 9.4, 10.2, 11, 11.8, 12.6, 12.95]
    face, back = ([(8.91, low)] + [(skin(v) - (.1 if v == 7.2 else .03), v) for v in ys if v > low] + [(8.91, 12.95)] for low in (6.3, 6.3 if name == 'front' else 7.5))
    hy, cy, ly = (11.75, 7.55), 9.65, 10.65
    cx = 9.42
    front = plate(face, 'z', z1 - .04, z1, paint, [rect(cx - .06, cx + .06, cy - .13, cy + .13, .03), oval(9.22, ly, .16, .24, 20)])
    rear = plate(back, 'z', end - .04, end, paint, [[(8.8, y + .16), (9.36, y + .16), (9.41, y + .09), (9.41, y - .08), (9.36, y - .15), (8.8, y - .15)]])
    lip = [prism([(8.91, k[2]), (8.95, k[2]), (8.95, 12.95), (8.91, 12.95)], 'z', *k[:2], paint) for k in ((z1 - .06, z1 - .03, 6.3), (end - .01, end + .03, back[0][1]))]
    put(f'door_ends_{name}', front, rear, lip)
    leaves, still, bolts, nuts = [], [], [], []           # the halves on the door, and those on the pillar
    zm, bx = (z0 + z1) / 2, 9.45
    for v in hy:
        body = round_off([(8.98, v - .34), (9.22, v - .34), (9.3, v - .14), (9.3, v + .14), (9.22, v + .34), (8.98, v + .34)], .07, 3)
        still += [prism(body, 'z', z0 - .055, z0, frame_black), loft('tool', [[(x_, v + k * .12, zc + s * .03) for k, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x_, zc in ((9.24, z0 - .03), (9.34, z0 - .06), (bx, zm + .02))], frame_black)]
        d = round_off([(9.06, v - .3), (9.36, v - .3), (9.4, v - .1), (9.4, v + .1), (9.36, v + .3), (9.06, v + .3)], .06, 3)
        leaves += [prism(d, 'z', z1, z1 + .05, frame_black)] + [loft('tool', [[(x_, v + s0 * .19 + k * .06, zc + s * .03) for k, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x_, zc in ((9.35, z1 + .03), (9.4, z1 + .05), (bx, zm))], frame_black) for s0 in (1, -1)]
        still += [rod((bx, v - .13, zm), (bx, v + .13, zm), .075, frame_black, 12)]
        leaves += [rod((bx, v + s * .135, zm), (bx, v + s * .26, zm), .075, frame_black, 12) for s in (1, -1)] + [rod((bx, v - .3, zm), (bx, v + .3, zm), .035, zinc, 8), rod((bx, v + .29, zm), (bx, v + .32, zm), .055, zinc, 8)]
        bolts += [head((9.09, v + s * .2, z0 - .055), (0, 0, -1), .062, .3) for s in (1, -1)]
        nuts += [nut((9.24, v + s * .17, z1 + .05), (0, 0, 1), .055, .075, .03) for s in (1, -1)]
    put(f'door_hinges_{name}', leaves)
    put(f'door_hinges_pillar_{name}', still)
    put(f'door_hinge_bolts_{name}', bolts)
    put(f'door_hinge_nuts_{name}', nuts)
    # check strap
    P = [prism(rect(cx - .2, cx + .1, cy - .14, cy + .14, .04), 'z', z0 - .04, z0, steel)] + [box((cx - .07, cy + s * .1 - .02, z0 - .22), (cx + .07, cy + s * .1 + .02, z0 - .02), steel) for s in (1, -1)]
    P += [loft('tool', [[(cx + s * t, cy + k * h, z) for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, t, h in ((z0 - .1, .03, .06), (z0 - .22, .03, .07), (z1 - .1, .028, .09), (z1 - .45, .035, .09), (z1 - .7, .022, .09), (z1 - .95, .04, .09), (z1 - 1.05, .028, .09))], frame_black), rod((cx, cy - .07, z0 - .14), (cx, cy + .07, z0 - .14), .065, frame_black, 14)]
    P += [prism(rect(cx - .13, cx + .13, cy - .17, cy + .17, .03), 'z', z1 - .3, z1 - .045, plastic), prism(rect(cx - .1, cx + .1, cy - .3, cy + .3, .05), 'z', z1 - .07, z1 - .042, zinc), prism(rect(cx - .1, cx + .1, cy - .12, cy + .12, .04), 'z', z1 - 1.12, z1 - 1.04, rubber)]
    put(f'door_check_{name}', P)
    put(f'door_check_bolt_{name}', rod((cx, cy - .17, z0 - .14), (cx, cy + .12, z0 - .14), .035, zinc, 12), rod((cx, cy + .12, z0 - .14), (cx, cy + .17, z0 - .14), .075, zinc, 18), tube('tool', [(cx, cy + .165, z0 - .14), (cx, cy + .2, z0 - .14)], .04, zinc, sides=6))
    put(f'door_check_nuts_{name}', [nut((cx, cy + s * .235, z1), (0, 0, 1), .05, .07, .04) for s in (1, -1)])
    # wires
    lx, zc = 9.2, z0 - .05
    put(f'door_loom_plug_{name}', prism(rect(lx - .13, lx + .13, ly - .2, ly + .26, .06), 'z', z0 - .09, z0, plug_black), prism(rect(lx - .09, lx + .09, ly - .15, ly + .21, .03), 'z', z0 - .13, z0 - .08, plug_grey))
    put(f'door_loom_boot_{name}', bellows([(lx, ly, z0 - .1), (lx + .03, ly - .01, z0 - .17), (lx + .06, ly - .02, zm), (lx + .04, ly, z1 + .08), (lx + .02, ly, z1 - .01)], .115, 6, rubber))
    P = [prism(oval(9.22, ly, .19, .27, 20), 'z', z1, z1 + .035, rubber), prism(oval(9.22, ly, .15, .23, 20), 'z', z1 - .08, z1 + .01, rubber)]
    sz, sy = D['speaker']
    mz, my = D['motor']
    a, y0 = z1 - .05, 11.72
    P += [wire([(9.2, ly, a), (9.16, ly + .3, a - .35), (9.12, y0 - .15, a - .8), (9.1, y0, a - 1.3), (9.1, y0, (a + end) / 2), (9.1, y0 + .02, end + 2.2), (9.13, y0 - .15, end + 1.15), (9.13, y + 1.28, end + .72), (9.13, y + 1.04, end + .72)], .05, black),
          wire([(9.1, y0, mz + 1.75), (9.04, y0 - .35, mz + 1.7), (9.02, 10.3, mz + 1.68), (9.04, my - .1, mz + 1.55), (9.09, my - .6, mz + 1.0), (9.1, my - .58, mz + .55), (9.1, my - .44, mz + .44)] if name == 'rear' else [(9.1, y0, sz - 1.1), (9.04, y0 - .35, sz - 1.12), (9.02, 10.3, sz - 1.14), (9.08, 9.42, sz - 1.13)], .035, black)]
    P += [wire([(9.1, 8.75, -11.6), (9.08, 8.72, -11.85), (9.08, 8.85, -12.3), (9.1, 9.12, -12.5)], .035, black)] if name == 'front' else []      # from the door module to the motor
    P += [box((SHEET + .03, y0 - .065, q - .03), (9.16, y0 + .065, q + .03), light) for q in np.linspace(a - 1.6, end + 2.4, 5)]
    put(f'door_loom_{name}', P)
    (ya, za), (yb, zb) = D['beam']                           # the bar against a side impact, low in the door
    xa = 9.45
    P = [rod((xa, ya, za + (-.35)), (xa, yb, zb + .35), .13, steel, 18)]
    for yy, zz, s in ((ya, za, -1), (yb, zb, 1)):
        P.append(loft('tool', [[(x_, yy + k * h, zz + s * q) for x_, k in ((xa - t, -1), (xa + t, -1), (xa + t, 1), (xa - t, 1))] for q, t, h in ((.0, .03, .3), (.3, .04, .28), (.55, .12, .15), (.75, .13, .12))], steel))
    put(f'door_beam_{name}', P)


for name, D in DOORS.items():
    start('door_inside' if name == 'front' else 'door_inside_rear')
    carrier(name, D)
    motor(name, D)
    regulator(name, D)
    speaker(name, D)
    latch(name, D)
    front_edge(name, D)

# only the front doors have these two
now[0] = 'door_inside'
z0, z1, y0, y1 = -10.92, -11.58, 7.95, 9.4
P = [prism(rect(z1, z0, y0, y1, .05), 'x', 9.0, 9.2, light), prism(rect(z1 + .06, z0 - .06, y0 + .06, y1 - .06, .05), 'x', 8.975, 9.01, light)]
P += [plate([((z0 + z1) / 2 - .15, y), ((z0 + z1) / 2 + .15, y), ((z0 + z1) / 2 + .07, y + s * .24), ((z0 + z1) / 2 - .07, y + s * .24)], 'x', 9.18, PAN, light) for y, s in ((y0 + .02, -1), (y1 - .02, 1))]
P += [box((9.03, y, z - .06), (9.17, y + .25, z + .06), plug_black) for z in (z0, z1) for y in np.linspace(y0 + .12, y1 - .37, 4)] + [bar((z1 + .12, y), (z0 - .12, y), .03, 'x', 8.955, 8.98, light) for y in np.linspace(y0 + .2, y1 - .2, 6)]
put('door_module', P)
put('door_module_fasteners', [head((9.18, y, (z0 + z1) / 2), IN, .04, .12) for y in (y0 - .13, y1 + .13)])
z, y = -12.55, 7.75
put('door_impact_sensor', rod((9.05, y, z), (PAN, y, z), .2, plastic, 24), rod((9.02, y, z), (9.06, y, z), .13, plastic, 18), prism(rect(z - .32, z + .32, y - .07, y + .07, .05), 'x', 9.17, PAN, plastic), [rod((9.12, y, z + s * .28), (PAN, y, z + s * .28), .07, plastic, 12) for s in (1, -1)], plug((9.12, y - .17, z), (0, -1, 0), (1, 0, 0), .18, .11, .2))
put('door_impact_sensor_screws', [head((9.12, y, z + s * .28), IN, .042, .14) for s in (1, -1)])
# the pillars that the doors hang on and lock to
P = [prism([(8.8, 7.0), (9.58, 7.0), (9.6, 9), (9.58, 11), (9.45, 12), (9.3, 12.9), (8.8, 12.9)], 'z', -5.9, -5.68, paint)]
face = [(8.88, 6.6), (9.55, 6.6), (9.6, 9), (9.58, 11), (9.45, 12), (9.3, 12.8), (9.2, 13.1), (8.88, 13.1)]
P += [cut(prism(face, 'z', -17.36, -17.08, paint), prism(rect(9.05, 9.4, 6.9, 7.1, .05), 'z', -18, -17, paint)), cut(prism([(8.64, 6.9), (8.89, 6.6), (8.89, 13.1), (8.64, 13.1)], 'z', -17.34, -16.88, paint), box((8.5, 7.2, -17.3), (8.87, 8.05, -16.93), paint))]
put('door_pillars', P)



# ================================================================ heater, A/C and airbags
start('cabin_air')
case_mat, side_mat = carrier_mat, m.material('hvac_case', (.05, .05, .054), 0, .65)
fins = m.material('fins', (.55, .56, .58), .6, .5)
pleats = m.material('filter_paper', (.62, .62, .58), 0, .95)
airbag_plug = m.material('airbag_plug', (.75, .6, .05), 0, .5)
bag = m.material('airbag_cloth', (.36, .36, .35), 0, .9)
FRONT, REAR = -4.74, -6.36                                   # the case between the bulkhead and the beam of the dash
Q = (0, 0, -1)                                               # toward the seats


def across(outline, y):
    """From where to where an outline (x, y) reaches at a height."""
    xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(outline, outline[1:] + outline[:1]) if (a[1] - y) * (b[1] - y) < 0]
    return min(xs), max(xs)


def ribs(outline, ys, faces, mat, skip=()):
    """Level ribs on the front and rear face of a case."""
    return [box((max(a, lo) + .01, y, z - .035), (min(b, hi) - .01, y + .028, z + .035), mat) for y in ys for a, b in [across(outline, y)] for z in faces for lo, hi in [next(((l, h) for l, h, y0, y1, zz in skip if y0 < y < y1 and zz == z), (-99, 99))]]


def clip(p, out, up=(0, 1, 0)):
    """A clip that holds two halves of a case together."""
    return [brick(p, out, up, .14, .2, .045, plastic), brick(V(*p) + V(*out) * .04, out, up, .07, .12, .035, light)]


def actuator(p, out, up, mat=plastic, third=False):
    """A door motor: a flat box with the hub at one end, two or three ears and a plug."""
    d, u = unit(out), unit(up)
    s, p = np.cross(d, u), V(*p)
    P = [brick(p, d, u, .52, .74, .2, mat), brick(p + d * .19, d, u, .46, .66, .05, mat, .94), rod(p + u * .17 - d * .06, p + u * .17 + d * .28, .15, mat, 18), rod(p + u * .17 + d * .27, p + u * .17 + d * .31, .07, light, 12), rod(p - u * .15 - s * .16 + d * .25, p - u * .15 + s * .16 + d * .25, .1, mat, 14)]
    ears = [u * .39 + s * .24, u * -.39 - s * .24] + ([u * .39 - s * .24] if third else [])
    P += [rod(p + q, p + q + d * .1, .075, mat, 12) for q in ears]
    P += plug(p + s * .26 - u * .2 + d * .1, s, d, .2, .13, .17)
    return P, [head(p + q + d * .1, d, .04, .2) for q in ears]


def hollow(outline, lo, hi, w, mat):
    """A case with walls, closed at both ends."""
    return cut(prism(outline, 'z', lo, hi, mat), prism(inset(outline, w), 'z', lo + w, hi - w, mat))


def core(x0, x1, y0, y1, z0, z1, tank, mat, rows=9):
    """A core of tubes and fins: tubes that stand out a little, a tank at each end."""
    P = [box((x0 + .03, y0 + tank, z1), (x1 - .03, y1 - tank, z0), mat)]
    P += [box((x0, y0 + tank - .02, z), (x1, y1 - tank + .02, z + .05), fins) for z in np.linspace(z1 + .04, z0 - .09, rows)]
    n = 7
    P += [box((x0 + .01, y, z1 + .01), (x1 - .01, y + .02, z0 - .01), fins) for y in np.linspace(y0 + tank + .15, y1 - tank - .15, n)]
    return P + [prism(round_off([(z1 - .02, a), (z0 + .02, a), (z0 + .02, b), (z1 - .02, b)], .07, 3), 'x', x0 - .03, x1 + .03, fins) for a, b in ((y0, y0 + tank), (y1 - tank, y1))]


# ---- the case: air distribution in the middle, evaporator and heater core beside it, blower and air inlet at the right
MIX = round_off([(-1.3, 12.6), (2.15, 12.6), (2.2, 11.5), (2.08, 10.85), (1.72, 10.2), (1.2, 9.72), (.65, 9.45), (-1.3, 9.45)], .12, 3)
AIR = round_off([(-5.55, 11.7), (-5.2, 12.2), (-1.75, 12.2), (-1.36, 11.8), (-1.36, 9.22), (-5.3, 9.22), (-5.55, 9.6)], .12, 3)
P = [cut(cut(hollow(MIX, REAR, FRONT, .06, case_mat), box((-1.4, 9.75, -6.2), (-1.2, 11.6, -4.86), case_mat)), box((-1.1, 12.4, -6.2), (1.95, 12.8, -4.86), case_mat))]
P[0] = cut(P[0], prism(rect(.95, 2.0, 10.82, 11.28, .06), 'z', REAR - .1, REAR + .1, case_mat))
P += [plate(rect(-1.22, 2.07, REAR + .02, FRONT - .02, .1), 'y', 12.56, 12.84, case_mat, [rect(-1.05, .35, -5.42, -4.9, .06), rect(.5, 1.9, -5.42, -4.9, .06), rect(-1.05, .35, -6.17, -5.55, .06), rect(.5, 1.9, -6.17, -5.55, .06)])]
P += [plate(rect(-1.25, 2.1, REAR, FRONT, .1), 'y', 12.84, 12.89, foam, [rect(-1.08, 1.93, -6.2, -4.86, .06)])]
P += ribs(MIX, np.arange(9.62, 12.45, .29), (FRONT, REAR), case_mat, ((-1.3, .84, 10.7, 11.4, REAR),))
P += [plate(rect(.85, 2.1, 10.72, 11.38, .08), 'z', REAR - .07, REAR + .02, case_mat, [rect(.95, 2.0, 10.82, 11.28, .06)])]
P += [box((.5, 9.5, z - .05), (.58, 12.55, z + .05), case_mat) for z in (FRONT, REAR)]                     # the seam of its two halves
P += [clip((.54, y, z), (0, 0, d), (1, 0, 0)) for y in (9.9, 12.1) for z, d in ((FRONT + .03, 1), (REAR - .03, -1))]
for y in np.linspace(9.9, 12.3, 6):                          # ribs on the curved side
    x = across(MIX, y)[1]
    P.append(box((x - .02, y, REAR + .05), (x + .045, y + .028, FRONT - .05), case_mat))
P += [rod((2.14, 11.95, -5.45), (2.3, 11.95, -5.45), .5, case_mat, 26), rod((2.28, 11.95, -5.45), (2.34, 11.95, -5.45), .42, case_mat, 24)] + [brick((2.2, 11.95 + .47 * math.sin(a), -5.45 + .47 * math.cos(a)), (0, math.sin(a), math.cos(a)), (1, 0, 0), .035, .15, .07, case_mat) for a in np.arange(10) * math.pi / 5]
# its lower end: two openings that face the rear, and one at each side for the feet
FOOT = [(-4.95, 9.5), (-6.2, 9.5), (-6.45, 9.42), (-6.98, 9.36), (-6.98, 8.84), (-6.0, 8.84), (-5.2, 9.05)]
P += [cut(prism(FOOT, 'x', -.85, .85, case_mat), prism([(-5.1, 9.6), (-6.2, 9.44), (-7.2, 9.29), (-7.2, 8.91), (-6.0, 8.91), (-5.25, 9.12)], 'x', -.79, .79, case_mat)), box((-.03, 8.9, -6.97), (.03, 9.32, -5.9), case_mat), plate(rect(-.92, .92, 8.79, 9.41, .07), 'z', -7.03, -6.96, case_mat, [rect(-.78, -.04, 8.91, 9.29, .05), rect(.04, .78, 8.91, 9.29, .05)])]
P += [bar((-5.3, 9.42), (-5.3, 9.12), .028, 'x', s * .87 - .03, s * .87 + .03, case_mat) for s in (1, -1)] + [bar((z, 9.4), (z, 8.88), .028, 'x', s * .87 - .03, s * .87 + .03, case_mat) for s in (1, -1) for z in (-5.7, -6.1, -6.5)]
# evaporator and heater core
top = cut(hollow(AIR, REAR, FRONT, .06, side_mat), box((-1.5, 9.75, -6.2), (-1.3, 11.6, -4.86), side_mat))
cut(top, box((-5.7, 9.75, -6.15), (-5.4, 11.4, -4.86), side_mat))
P += [top] + ribs(AIR, np.arange(9.62, 12.05, .29), (REAR,), side_mat) + ribs(AIR, (11.2, 11.49, 11.78, 12.05), (FRONT,), side_mat)
P += [box((x, 9.24, FRONT - .03), (x + .028, 10.85, FRONT + .035), side_mat) for x in np.arange(-5.2, -1.4, .3)] + [box((x, 9.25, REAR - .028), (x + .028, 10.85, REAR + .03), side_mat) for x in np.arange(-5.05, -1.4, .3)]
P += [box((-5.58, 10.84, z - .06), (-1.38, 10.93, z + .06), side_mat) for z in (FRONT, REAR)] + [box((-5.6, 10.84, REAR), (-5.52, 10.93, FRONT), side_mat)]
P += [clip((x, 10.88, z), (0, 0, d)) for x in (-4.9, -3.4, -2.0) for z, d in ((FRONT + .05, 1), (REAR - .05, -1))]
P += [plate(circle(-2.2, 12.36, .2, 20), 'z', -5.3, -5.22, side_mat, [circle(-2.2, 12.36, .12, 16)]), box((-2.38, 12.15, -5.3), (-2.02, 12.26, -5.22), side_mat)]                         # the eye for the bolt to the dash
P += [box((x, 12.16, -6.1), (x + .03, 12.235, -4.9), side_mat) for x in np.arange(-5.0, -3.6, .22)]
leg = [(-1.75, 9.26), (-2.35, 9.26), (-2.3, 8.86), (-2.35, 8.755), (-1.9, 8.755), (-1.9, 8.86)]
P += [prism(leg, 'z', -4.97, -4.87, side_mat), box((-2.36, 8.755, -5.2), (-1.92, 8.81, -4.85), side_mat), prism([(-4.97, 9.24), (-5.2, 9.24), (-4.97, 8.8)], 'x', -2.1, -2.04, side_mat), box((-2.3, 8.8, -5.06), (-2.24, 9.24, -4.85), side_mat)]
# blower and air inlet
bx, bz = -6.55, -5.62
drum = lambda ra, y0, y1, mat=side_mat, n=40: prism([(x, z) for x, z in circle(bx, bz, ra, n)], 'y', y0, y1, mat)
sc = [(bx + (.82 + .1 * t / (2 * math.pi)) * math.cos(-t + 2.6), bz + (.82 + .1 * t / (2 * math.pi)) * math.sin(-t + 2.6)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
scroll = cut(prism(sc, 'y', 9.38, 10.5, side_mat), prism(inset(sc, .055), 'y', 9.44, 10.44, side_mat))
cut(scroll, drum(.6, 9.2, 9.6))
cut(scroll, drum(.5, 10.3, 10.6))
P.append(scroll)
for t in np.linspace(0, 2 * math.pi, 16, endpoint=False):    # upright ribs around the blower
    q = V(math.cos(t), 0, math.sin(t))
    k = .82 + .1 * ((2.6 - t) % (2 * math.pi)) / (2 * math.pi)
    P.append(brick(V(bx, 9.94, bz) + q * (k - .02), q, (0, 1, 0), .03, 1.06, .055, side_mat))
P += [cut(prism(inset(sc, -.05), 'y', 9.9, 9.97, side_mat), prism(inset(sc, .02), 'y', 9.8, 10.1, side_mat))]
P += [box((-5.78, 9.5, -6.2), (-5.5, 10.42, -5.1), side_mat)]                                                # the neck to the evaporator
body = prism([(FRONT, 10.5), (REAR + .02, 10.5), (REAR + .02, 12.62), (-5.6, 12.84), (FRONT, 12.35)], 'x', -7.35, -5.78, case_mat)
cut(body, prism([(FRONT - .06, 10.4), (REAR + .08, 10.4), (REAR + .08, 12.58), (-5.6, 12.95), (-5.3, 13), (FRONT - .06, 12.45)], 'x', -7.29, -5.84, case_mat))
cut(body, box((-7.25, 11.42, REAR - .1), (-5.88, 12.2, REAR + .2), case_mat))
cut(body, box((-7.25, 10.62, REAR - .1), (-5.88, 11.0, REAR + .2), case_mat))
P.append(body)
slope = lambda x, t, h: (x, 12.28 + .47 * t + .92 * h, FRONT + .01 - .98 * t + .4 * h)
fr = [(-7.45, -.08), (-5.68, -.08), (-5.68, 1.1), (-7.45, 1.1)]
rim = lambda k, h0, h1, mat: loft('tool', [[slope(x, t, h) for x, t in round_off(inset(fr, k), .22, 4)] for h in (h0, h1)], mat)
P += [cut(rim(0, .02, .1, case_mat), rim(.13, -.1, .3, case_mat)), cut(rim(-.02, .1, .17, foam), rim(.13, 0, .3, foam))] + [loft('tool', [[slope(x + a, t, h) for a, h in ((-.02, .02), (.02, .02), (.02, .09), (-.02, .09))] for t in (0, 1.02)], case_mat) for x in (-6.75, -6.55)]
hexes = []                                                   # the honeycomb where cabin air comes in
hr = .158
for i in range(5):
    for j in range(3):
        cx, cy = -7.13 + i * hr * 1.5, 11.52 + (j + (i % 2) / 2) * hr * 1.732
        for k in range(3):
            a, b = math.pi / 3 * k, math.pi / 3 * (k + 1)
            p, q = (cx + hr * math.cos(a), cy + hr * math.sin(a)), (cx + hr * math.cos(b), cy + hr * math.sin(b))
            if max(p[1], q[1]) < 12.22:
                hexes.append(bar(p, q, .024, 'z', REAR + .025, REAR + .07, case_mat))
P += hexes + [frame(rect(-7.29, -5.84, 11.38, 12.24, .14), .055, 'z', REAR - .01, REAR + .09, case_mat), box((-6.6, 11.42, REAR + .0), (-6.54, 12.2, REAR + .08), case_mat)]
P += [clip((x, 10.5, z), (0, 0, d)) for x in (-7.0, -6.1) for z, d in ((REAR - .0, -1), (FRONT + .0, 1))]
# where the pipes and the studs go through the bulkhead
WALL = -4.56
P += [plate(oval(-5.17, 11.0, .3, .44, 24), 'z', FRONT - .04, WALL - .03, side_mat, [oval(-5.17, 11.0, .24, .38, 24)]), plate(oval(-5.17, 11.0, .31, .45, 24), 'z', WALL - .035, WALL - .002, foam, [oval(-5.17, 11.0, .24, .38, 24)])]
P += [plate(oval(-4.06, 9.52, .3, .36, 24), 'z', WALL - .05, WALL - .002, foam, [circle(-3.92, 9.33, .1, 14), circle(-4.2, 9.72, .1, 14)])]
STUDS = [(-4.62, 11.72), (-4.62, 10.35), (1.25, 11.45), (-6.95, 11.75)]
for x, y in STUDS:
    P += [rod((x, y, FRONT - .02), (x, y, WALL - .02), .14, side_mat, 16), prism(circle(x, y, .19, 6), 'z', WALL - .025, WALL - .002, foam), rod((x, y, WALL - .05), (x, y, -4.0), .035, zinc, 8)] + [bar((x + .1 * math.cos(a), y + .1 * math.sin(a)), (x + .3 * math.cos(a), y + .3 * math.sin(a)), .03, 'z', FRONT - .01, FRONT + .08, side_mat) for a in np.arange(6) * math.pi / 3]
P += [tube('tool', [(-3.5, 9.3, -4.9), (-3.5, 9.12, -4.8), (-3.5, 9.05, -4.58)], .07, side_mat, sides=10)]              # the drain
alone('hvac_case', P)
alone('hvac_case_nuts', [nut((x, y, -4.18), (0, 0, 1), .06, .1, .05) for x, y in STUDS])
alone('hvac_floor_bolt', head((-2.14, 8.81, -5.06), (0, 1, 0), .07, .3))

# ---- cabin air filter and its door
fy = 10.8
P = [frame([(-7.24, -4.84), (-5.9, -4.84), (-5.9, REAR + .12), (-7.24, REAR + .12)], .06, 'y', fy - .12, fy + .12, plastic)]
n = 22
zs = np.linspace(-4.9, REAR + .18, n)
P.append(prism([(z, fy + (.1 if i % 2 else -.05)) for i, z in enumerate(zs)] + [(z, fy + (.05 if i % 2 else -.1)) for i, z in reversed(list(enumerate(zs)))], 'x', -7.2, -5.94, pleats))
P += [prism([(-6.66, fy - .02), (-6.48, fy - .02), (-6.48, fy - .06), (-6.4, fy - .06), (-6.57, fy - .11), (-6.74, fy - .06), (-6.66, fy - .06)], 'z', REAR + .105, REAR + .125, white)]       # the arrow: air goes down
alone('cabin_filter', P)
P = [prism(rect(-7.3, -5.83, 10.57, 11.05, .06), 'z', REAR - .06, REAR - .005, plastic), prism(rect(-7.2, -5.93, 10.67, 10.95, .05), 'z', REAR - .085, REAR - .055, plastic)]
P += [box((x - .05, 10.68, REAR - .13), (x + .05, 10.94, REAR - .01), plastic) for x in (-7.33, -5.79)] + [box((x - .06, 10.74, REAR - .16), (x + .06, 10.88, REAR - .12), light) for x in (-7.33, -5.79)] + [box((-6.8, y, REAR - .1), (-6.35, y + .025, REAR - .08), plastic) for y in (10.74, 10.81, 10.88)]
alone('cabin_filter_door', P)

# ---- blower
up3 = np.radians((40, 160, 280))
P = [drum(.66, 9.3, 9.37, plastic, 28), drum(.56, 9.18, 9.31, plastic, 24), drum(.36, 9.36, 9.85, steel, 22), drum(.05, 9.84, 10.0, steel, 8)]
P += [prism([(bx + .6 * math.cos(a - .2), bz + .6 * math.sin(a - .2)), (bx + .82 * math.cos(a), bz + .82 * math.sin(a)), (bx + .6 * math.cos(a + .2), bz + .6 * math.sin(a + .2))], 'y', 9.292, 9.362, plastic) for a in up3]
P += [brick((bx + .3 * math.cos(a), 9.18, bz + .3 * math.sin(a)), (math.cos(a), 0, math.sin(a)), (0, 1, 0), .03, .08, .33, plastic) for a in np.arange(8) * math.pi / 4 + .2]
wheel = []                                                   # the fan: many small blades between two rings
for a in np.linspace(0, 2 * math.pi, 26, endpoint=False):
    c, e = V(math.cos(a), 0, math.sin(a)), V(math.cos(a + .1), 0, math.sin(a + .1))
    wheel.append(loft('tool', [[tuple(V(bx, y, bz) + v) for v in (c * .44, e * .53, e * .53 + V(-e[2], 0, e[0]) * .015, c * .44 + V(-c[2], 0, c[0]) * .015)] for y in (9.72, 10.33)], plastic))
wheel += [cut(drum(.55, y, y + .05, plastic, 28), drum(.43, y - .1, y + .2, plastic, 28)) for y in (10.3,)] + [cut(drum(.55, 9.86, 9.92, plastic, 28), drum(.37, 9.8, 10, plastic, 22)), drum(.45, 9.9, 9.95, plastic, 24)]
alone('blower_motor', P, wheel, plug((bx + .56, 9.24, bz - .2), (1, 0, -.3), (0, 1, 0), .18, .1, .16))
alone('blower_motor_screws', [head((bx + .72 * math.cos(a), 9.3, bz + .72 * math.sin(a)), (0, -1, 0), .042, .14) for a in up3])
P = [prism(round_off([(bx - .34, bz - .3), (bx + .3, bz - .34), (bx + .36, bz + .12), (bx + .1, bz + .36), (bx - .3, bz + .3)], .1, 3), 'y', 9.04, 9.19, plastic), rod((bx, 9.0, bz), (bx, 9.05, bz), .06, light, 12)] + [rod((bx + a, 9.02, bz + b), (bx + a, 9.05, bz + b), .035, zinc, 8) for a, b in ((-.24, -.2), (.22, -.24), (.02, .24))]
P += plug((bx - .34, 9.12, bz), (-1, 0, 0), (0, 1, 0), .26, .09, .2) + [brick((bx + .3, 9.12, bz + .1 * k), (1, 0, .1), (0, 1, 0), .02, .1, .13, fins) for k in (-2, -1, 0, 1)]
alone('blower_module', P)
P = [box((-7.42, 9.06, -5.05), (-6.62, 9.24, -4.65), plastic), box((-7.36, 9.03, -5.01), (-6.68, 9.07, -4.69), plastic)] + [rod((x, 9.05, -4.85), (x, 9.27, -4.85), .07, plastic, 12) for x in (-7.47, -6.57)] + [box((x, 9.09, -5.14), (x + .27, 9.21, -5.04), plug_black) for x in (-7.36, -6.98)]
P += [box((-7.3, 9.23, -4.89), (-6.75, 9.42, -4.79), side_mat)]
alone('hvac_module', P)

# ---- evaporator, heater core
ez0, ez1 = FRONT - .14, REAR + .14
P = core(-4.95, -4.4, 9.55, 12.05, ez0, ez1, .2, fins, 10)
P += [plate(rect(ez1 - .03, ez0 + .03, 9.5, 12.1, .05), 'x', -4.99, -4.9, foam, [rect(ez1 + .1, ez0 - .1, 9.72, 11.88, .05)])]
for dy, y1, rr in ((.17, 11.45, .085), (-.17, 10.5, .06)):   # suction pipe above, liquid pipe below
    P.append(tube('tool', bent([(-4.9, y1, -5.05), (-5.05, y1 - dy * .2, -5.03), (-5.16, 11.0 + dy * 1.4, -4.9), (-5.17, 11.0 + dy, -4.76), (-5.17, 11.0 + dy, -4.175)], 11), rr, fins, sides=10, bend=False))
P += [prism(round_off([(-5.35, 10.66), (-4.99, 10.66), (-4.99, 11.34), (-5.35, 11.34)], .12, 4), 'z', WALL - .08, WALL - .012, cast)] + [rod((-5.17, 11 + k, WALL - .1), (-5.17, 11 + k, WALL - .06), .05, zinc, 8) for k in (0,)]
alone('evaporator', P)
P = core(-3.35, -3.05, 9.55, 11.95, ez0, ez1, .17, fins, 12)
P += [box((-3.37, 11.94, ez1), (-3.03, 12.0, ez0), foam)]
for px, py, y1 in ((-3.92, 9.33, 9.6), (-4.2, 9.72, 9.8)):
    P.append(tube('tool', bent([(-3.3, y1, -5.1 - .25 * (y1 - 9.6)), (px + .3, y1, -5.08), (px + .05, y1 - .02, -4.93), (px, (py + y1) / 2 + .06, -4.74), (px, py, -4.54), (px, py, -4.12)], 12), .07, cast, sides=10, bend=False))
alone('heater_core', P)
P = [prism(oval(-4.35, -5.0, .2, .11, 20), 'y', 12.2, 12.25, plastic), box((-4.42, 12.24, -5.07), (-4.28, 12.42, -4.93), plastic), rod((-4.35, 11.98, -5.0), (-4.35, 12.21, -5.0), .04, plastic, 8)] + plug((-4.28, 12.36, -5.0), (1, 0, 0), (0, 1, 0), .13, .1, .15, light)
alone('evaporator_sensor', P)

# ---- the motors of the air doors
blend = [actuator((-3.05, 12.2, -5.75), (0, 1, 0), (1, 0, 0)), actuator((-3.0, 9.23, -5.12), (0, -1, 0), (1, 0, 0), third=True)]       # the lower one is the driver's side
mode = [actuator((2.34, 11.78, -5.45), (1, 0, 0), (0, 1, 0)), actuator((.88, 9.2, -5.76), (1, 0, 0), (0, -.1, -1))]
air = [actuator((-7.35, 11.75, -5.35), (-1, 0, 0), (0, 1, 0))]
alone('blend_door_actuators', [a for a, _ in blend])
alone('mode_door_actuators', [a for a, _ in mode])
alone('recirculation_actuator', [a for a, _ in air])
alone('hvac_actuator_screws', [b for _, b in blend + mode + air])


# ---- air ducts
def duct(path, w, h, mat=plastic, up=(0, 1, 0), wall=0, r=.3):
    """A flat duct along a path. w: across, h: along `up`; both may change on the way. Its corners are round and it is open at the ends when it has a wall."""
    P, W_, H_ = [V(*p) for p in path], w if np.ndim(w) else [w] * len(path), h if np.ndim(h) else [h] * len(path)
    if len(P) > 3:                                           # soft bends
        old = np.arange(len(P))
        new = np.linspace(0, len(P) - 1, len(P) * 2 + 1)
        f = lambda i, k: P[int(np.clip(i, 0, len(P) - 1))][k]
        curve_ = lambda t, k: (lambda i, u: .5 * (2 * f(i, k) + (f(i + 1, k) - f(i - 1, k)) * u + (2 * f(i - 1, k) - 5 * f(i, k) + 4 * f(i + 1, k) - f(i + 2, k)) * u * u + (3 * f(i, k) - f(i - 1, k) - 3 * f(i + 1, k) + f(i + 2, k)) * u ** 3))(int(t), t - int(t))
        P, W_, H_ = [V(*(curve_(t, k) for k in range(3))) for t in new], np.interp(new, old, W_), np.interp(new, old, H_)

    def rings(k, ends=0):
        out = []
        for i, p in enumerate(P):
            t = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
            u = V(*up) - t * (V(*up) @ t)
            u = unit(u)
            s = np.cross(t, u)
            a, b = W_[i] / 2 - k, H_[i] / 2 - k
            q = p + t * (ends if i == len(P) - 1 else -ends if i == 0 else 0)
            out.append([tuple(q + s * x + u * y) for x, y in round_off([(-a, -b), (a, -b), (a, b), (-a, b)], r * min(a, b) * 2, 3)])
        return out
    o = loft('tool', rings(0), mat)
    return cut(o, loft('tool', rings(wall, .05), mat)) if wall else o


P = [duct([(-7.55, 12.55, -6.68), (0, 12.55, -6.68), (7.55, 12.55, -6.68)], .33, .62, up=(0, 1, 0))]
P += [box((x, 12.22, -6.87), (x + .06, 12.88, -6.49), plastic) for x in (-7.2, -4.4, -2.0, 2.4, 4.6, 7.1)]
P += [duct([(s * 7.55, 12.6, -6.7), (s * 7.6, 12.65, -7.2), (s * 7.65, 12.7, -8.12)], (.42, .5, .6), (.6, .62, .7), wall=.035) for s in (1, -1)]
P += [duct([(s * 1.35, 12.55, -6.75), (s * 1.35, 12.58, -7.6), (s * 1.35, 12.6, -8.62)], (.6, .46, .4), (.6, .8, 1.05), wall=.03) for s in (1, -1)]
P += [loft('tool', [[(x, y, z) for x in (a, b) for y, z in (((y0, z0), (y1, z1)) if x == a else ((y1, z1), (y0, z0)))] for a, b, y0, z0, y1, z1 in ((-1.1, 1.95, 12.8, -6.08, 12.8, -6.3), (-1.05, 1.9, 12.97, -6.16, 12.86, -6.33), (-.9, 1.75, 12.84, -6.55, 12.55, -6.55))], plastic)]
alone('air_duct_vents', P)
z0, z1 = -6.12, -5.95
fan = [(-1.0, 12.92), (1.85, 12.92), (3.2, 13.12), (6.15, 13.34), (6.2, 13.47), (-6.2, 13.47), (-6.15, 13.34), (-2.6, 13.12)]
fan_ = plate(fan, 'z', z0, z1, plastic)
P = [cut(fan_, box((-4.75, 13.0, -6.05), (-4.45, 13.6, -5), plastic)), box((-1.05, 12.89, -6.0), (1.9, 12.96, -4.85), plastic)]
cut(P[0], box((4.45, 13.0, -6.05), (4.75, 13.6, -5), plastic))
P += [bar((x, 12.98), (x * 3.1 - .3, 13.42), .035, 'z', z0 - .025, z1 + .02, plastic) for x in (-.6, -.1, .5, 1.0, 1.5)] + [box((-6.0, 13.3, z0 - .02), (-4.8, 13.33, z1 + .02), plastic), box((4.8, 13.3, z0 - .02), (6.0, 13.33, z1 + .02), plastic)]
alone('air_duct_defrost', P)
P = [duct([(1.3, 9.42, -5.14), (1.75, 9.3, -5.2), (2.15, 9.08, -5.4), (2.35, 8.95, -5.7)], (.48, .52, .6, .7), (.3, .32, .32, .26), up=(0, 1, 0), wall=.03), duct([(1.32, 9.75, -5.14), (1.3, 9.35, -5.14)], (.6, .5), (.5, .4), up=(0, 0, 1))]
P += [duct([(-.86, 9.12, -5.65), (-1.6, 9.03, -5.7), (-2.7, 8.98, -5.74), (-3.9, 8.96, -5.8), (-4.6, 8.92, -5.8)], (.55, .58, .62, .75, .85), (.36, .34, .32, .3, .28), up=(0, 1, 0), wall=.03), box((-4.0, 8.76, -6.1), (-3.0, 8.86, -5.5), plastic)]
P += [box((x, 8.79, -6.1), (x + .04, 9.17, -5.4), plastic) for x in (-2.5, -3.6)]
alone('air_ducts_front_floor', P)
# The rear ones: from the box over the hump of the floor and down its side, then flat along the floor, all inside the padding of the carpet. Only the outlet under the seat comes through it.
ACROSS = [(.87, 9.12, 0, 1, .36, -6.28, .28), (1.15, 9.11, 0, 1, .33, -6.28, .28), (1.6, 9.0, .25, 1, .25, -6.29, .3), (1.98, 8.8, .45, 1, .16, -6.37, .46), (2.25, 8.68, .2, 1, .1, -6.45, .58), (2.45, 8.655, 0, 1, .1, -6.49, .62), (2.605, 8.655, 1, 1, .141, -6.52, .64),
          (2.605, 8.3, 1, 0, .1, -6.6, .66), (2.605, 7.0, 1, 0, .1, -6.87, .7), (2.605, 6.655, 1, 1, .141, -6.94, .7), (2.85, 6.655, 0, 1, .1, -6.97, .7)]       # x, y, its normal (x, y), thickness, middle and width along the truck
FLAT = [(2.7, -6.62), (3.05, -6.62), (3.42, -6.78), (3.6, -7.15), (3.62, -7.6), (3.62, -11.2), (3.75, -12.2), (4.3, -13.0), (4.75, -13.6), (4.85, -14.0), (4.85, -14.3), (3.35, -14.3), (3.35, -14.0), (3.2, -13.4), (2.87, -12.5), (2.78, -11.7), (2.78, -7.7), (2.7, -7.32)]
P = []
for s in (1, -1):
    rings = []
    for x, y, a, b, thick, zc, w in ACROSS:
        k = math.hypot(a, b)
        rings.append([(s * (x + a / k * v), y + b / k * v, zc + u) for u, v in round_off([(-w / 2, -thick / 2), (w / 2, -thick / 2), (w / 2, thick / 2), (-w / 2, thick / 2)], .035, 2)])
    P.append(cut(loft('tool', rings, plastic), prism(rect(-6.39, -6.17, 8.97, 9.27, .05), 'x', *sorted((s * .8, s * 1.1)), plastic)))
    P.append(prism(round_off([(s * x, z) for x, z in FLAT], .12, 3), 'y', 6.605, 6.705, plastic))
    P += [prism([(s * a, z0), (s * (a + .05), z0), (s * (b + .05), z1), (s * b, z1)], 'y', 6.7, 6.714, plastic) for a, b, z0, z1 in ((3.0, 3.0, -7.4, -11.9), (3.18, 3.18, -7.3, -11.9), (3.36, 3.36, -7.2, -11.9), (3.02, 3.6, -12.0, -13.8), (3.2, 4.05, -12.0, -13.8), (3.38, 4.5, -12.0, -13.8))]
    P += [rod((s * x, 6.545, z), (s * x, 6.62, z), .07, plastic, 12) for x, z in ((3.2, -8.2), (3.2, -10.9), (4.1, -13.6))]       # its feet on the metal
    x0, x1 = sorted((s * 3.35, s * 4.85))
    P.append(cut(prism(round_off([(-13.95, 6.605), (-13.95, 6.7), (-14.25, 6.98), (-14.75, 6.98), (-14.75, 6.605)], .04, 2), 'x', x0, x1, plastic), prism([(-14.2, 6.76), (-14.32, 6.94), (-14.9, 6.94), (-14.9, 6.76)], 'x', x0 + .04, x1 - .04, plastic)))
    P += [box((s * 4.1 + x - .015, 6.75, -14.73), (s * 4.1 + x + .015, 6.95, -14.35), plastic) for x in (-.45, -.15, .15, .45)]
alone('air_ducts_rear_floor', P)

# ---- airbags at the sides, and the sensors that set them off
roll = [(6.6, 18.5, -13.4), (6.74, 18.62, -14.1), (6.78, 18.75, -15), (6.84, 18.78, -16.5), (6.84, 18.78, -20), (6.82, 18.78, -24), (6.9, 18.68, -25.2), (6.95, 18.45, -26.3), (7.0, 18.12, -27.1)]
P = [tube('tool', roll, (.04, .06, .13, .155, .155, .155, .155, .155, .12), bag, sides=12)]
wraps = [(6.84, 18.78, z) for z in np.arange(-16.2, -24.4, -1.15)]
P += [tube('tool', [(x, y, z - .05), (x, y, z + .05)], .163, plastic, sides=12) for x, y, z in wraps]
tabs = [(6.8, 18.75, -15.4), (6.84, 18.78, -17), (6.84, 18.78, -18.7), (6.84, 18.78, -20.2), (6.83, 18.78, -21.7), (6.82, 18.78, -23.3), (6.88, 18.72, -24.8), (6.93, 18.52, -26.1)]
P += [loft('tool', [[(x + a, y + b, z + s * .11) for a, b, s in ((k, j, -1), (k, j, 1), (k + .02, j + .035, 1), (k + .02, j + .035, -1))] for k, j in ((-.42, .1), (-.02, .11))], zinc) for x, y, z in tabs]
P += [tube('tool', [(7.0, 18.12, -27.1), (7.12, 17.75, -27.3), (7.24, 17.35, -27.42)], .06, bag, .015, 8, False), rod((7.24, 17.35, -27.38), (7.24, 17.35, -27.48), .07, plastic, 12)]
P += [rod((6.22, 18.88, -21.1), (6.22, 18.88, -23.1), .15, steel, 20), rod((6.22, 18.88, -21.15), (6.22, 18.88, -20.9), .1, steel, 14), rod((6.22, 18.88, -23.08), (6.22, 18.88, -23.22), .11, plug_grey, 14), tube('tool', [(6.22, 18.88, -20.95), (6.25, 18.88, -20.7), (6.5, 18.84, -20.6), (6.8, 18.79, -20.6)], .045, steel, sides=8), [rod((6.22, 18.88, z - .04), (6.22, 18.88, z + .04), .165, zinc, 20) for z in (-21.5, -22.7)]]
put('curtain_airbag', P)
put('curtain_airbag_screws', [head((x - .33, y + .135, z), (0, 1, 0), .04, .1) for x, y, z in tabs])
lean = math.radians(20)
S_ = lambda x, l, f=0: V(x, 9.35 + l * math.cos(lean) + f * math.sin(lean), -17.0 - l * math.sin(lean) + f * math.cos(lean))
cushion = lambda x0, x1, l0, l1, f0, f1, mat, r_=.1: loft('tool', [[tuple(S_(x, l, f)) for l, f in round_off([(l0, f0), (l1, f0), (l1, f1), (l0, f1)], r_, 3)] for x in (x0, x1)], mat)
P = [cushion(5.98, 6.28, 2.55, 4.05, -.17, .2, bag), cushion(6.27, 6.3, 2.7, 3.7, -.09, .12, white, .03), cushion(5.95, 6.0, 2.45, 4.15, -.2, .1, zinc), cushion(6.02, 6.22, 4.0, 4.2, -.1, .1, plastic, .04)]
P += [rod(S_(6.0, l, -.05), S_(5.8, l, -.05), .035, zinc, 8) for l in (2.85, 3.75)] + plug(S_(6.12, 4.18), S_(0, 1) - S_(0, 0), (1, 0, 0), .16, .12, .16, airbag_plug)
put('seat_airbag', P)
put('seat_airbag_nuts', [nut(S_(5.95, l, -.05), IN, .055, .08, .03) for l in (2.85, 3.75)])


def sensor(p, out, up):
    """A crash sensor: a small potted block with one ear, a pin that sets its place, and a plug."""
    d, u, p = unit(out), unit(up), V(*p)
    return [brick(p, d, u, .24, .26, .1, plastic), brick(p + d * .09, d, u, .19, .2, .025, plastic, .9), rod(p + u * .2, p + u * .2 + d * .07, .075, plastic, 14), rod(p + u * .2 + d * .065, p + u * .2 + d * .08, .055, zinc, 12), brick(p + u * .1, d, u, .11, .2, .06, plastic)] + plug(p - u * .13 + d * .055, -u, d, .13, .085, .14, airbag_plug)


p, q = V(8.88, 7.66, -17.17), V(8.84, 9.6, -27.95)
put('side_impact_sensor_b', sensor(p, IN, (0, 1, 0)))
put('side_impact_sensor_b_bolt', head(p + V(-.08, .2, 0), IN, .045, .15))
put('side_impact_sensor_c', sensor(q + V(.16, 0, 0), IN, (0, 1, 0)))
put('side_impact_sensor_c_bolt', head(q + V(.08, .2, 0), IN, .045, .15))



def save(path, group):
    """As finish() in shapes.py, but round things with only 8 sides get soft normals too: thin rods stay small and still look round."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(46))
        for mod in list(o.modifiers):
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=mod.name)
        o.select_set(True)
    lift(group)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_apply=True)


def pack(path):
    """The same file at half the size: points in steps of 1/32767 of the part's size, normals in steps of 1/127. The app and Blender read that by themselves."""
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[12:16])[0]
    doc, raw = json.loads(data[20:20 + n]), data[28 + n:]
    out, done, kinds = {34962.8: b'', 34962.4: b'', 34963: b''}, {}, {5121: ('u1', 1), 5123: ('<u2', 1), 5125: ('<u4', 1), 5126: ('<f4', 3)}

    def read(i):
        a = doc['accessors'][i]
        kind, wide = kinds[a['componentType']]
        v = doc['bufferViews'][a['bufferView']]
        return np.frombuffer(raw, kind, a['count'] * wide, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, wide)

    old = [read(i) for i in range(len(doc['accessors']))]

    def write(i, rows, kind, heap, **more):
        if i in done:                                        # two parts may share one list
            return
        done[i], a = 1, doc['accessors'][i]
        for k in ('min', 'max'):
            a.pop(k, None)
        out[heap] += b'\0' * (-len(out[heap]) % 4)
        a.update(bufferView=list(out).index(heap), componentType=kind, byteOffset=len(out[heap]), **more)
        out[heap] += rows.tobytes()

    for node in doc['nodes']:
        parts = doc['meshes'][node['mesh']]['primitives']
        points = [old[p['attributes']['POSITION']] for p in parts]
        lo, hi = np.min([p.min(0) for p in points], 0), np.max([p.max(0) for p in points], 0)
        mid, half = (lo + hi) / 2, float((hi - lo).max() / 2)
        node.update(translation=[round(float(q), 5) for q in mid], scale=[round(half, 6)] * 3)
        for p, q in zip(parts, points):
            at_, no, ix = p['attributes']['POSITION'], p['attributes']['NORMAL'], p['indices']
            normals, index = np.round(old[no] * 127).astype('i1'), old[ix]
            rows = np.zeros((len(q), 4), '<i2')
            rows[:, :3] = np.round(np.clip((q - np.round(mid, 5)) / round(half, 6), -1, 1) * 32767)
            write(at_, rows, 5122, 34962.8, normalized=True, min=[int(k) for k in rows[:, :3].min(0)], max=[int(k) for k in rows[:, :3].max(0)])
            write(no, np.hstack([normals, np.zeros((len(q), 1), 'i1')]), 5120, 34962.4, normalized=True)
            write(ix, index.astype('<u2' if len(q) < 65535 else '<u4'), 5123 if len(q) < 65535 else 5125, 34963)
    views, body = [], b''
    for heap, rows in out.items():
        rows += b'\0' * (-len(rows) % 4)
        views.append({'buffer': 0, 'byteOffset': len(body), 'byteLength': len(rows), 'target': int(heap), **({'byteStride': round(heap % 1 * 10)} if heap % 1 else {})})
        body += rows
    out = body
    doc.update(bufferViews=views, buffers=[{'byteLength': len(out)}], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'])
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(out)) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(out), b'BIN\0') + out)


for name, parts in groups.items():
    save(f'{OUT}/{name}.glb', parts)
    pack(f'{OUT}/{name}.glb')
