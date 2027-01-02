# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the electric parts of the body of the 2014 Prius Two: the wipers with their motors and linkage, the horns, the speaker that warns people on foot, the outside temperature sensor, the window regulators with their motors, the door and liftgate latches, and the speakers. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/electrics.py OUT_FOLDER

It writes electrics.glb. The shapes follow drawings and pictures of the parts. Sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
from airbags import put
from shapes import V, block, bolt, both, curve, frame_of, join, lathe, loft, pipe, ribbed, ring, slab
from skin import cowl_strip, cowl_top, hood_rear, on_skin

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
black, dark = m.material('black_plastic', (.014, .014, .015), 0, .55), m.material('dark', (.02, .02, .022), 0, .8)
gray, white = m.material('plastic_gray', (.13, .135, .14), 0, .6), m.material('connector_white', (.72, .72, .68), 0, .5)
steel, zinc = m.material('steel', (.45, .45, .46), .9, .34), m.material('zinc', (.5, .49, .43), .8, .34)
alloy, sheet = m.material('cast_alloy', (.5, .5, .5), .5, .42), m.material('painted_metal', (.03, .031, .034), .2, .42)
can, white_sheet = m.material('motor_can', (.33, .34, .35), .8, .3), m.material('body_white', (.62, .63, .63), 0, .3)
rubber, cone = m.material('rubber', (.02, .02, .021), 0, .8), m.material('speaker_cone', (.035, .034, .034), 0, .9)
magnet, red = m.material('magnet', (.05, .05, .053), .3, .5), m.material('horn_red', (.03, .03, .032), .3, .3)
grease = m.material('gear_white', (.55, .55, .5), 0, .5)


def strip(points, wide, thick, mat, across):
    """A flat bar along points. `wide` is measured along `across`, with one width or one for each point, and `thick` at right angles to both."""
    p, a = np.array(points, float), np.array(across, float)
    w = wide if hasattr(wide, '__len__') else [wide] * len(p)
    rings = []
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        u = a - d * (a @ d)
        u /= np.linalg.norm(u)
        n = np.cross(d, u) * thick / 2
        u = u * w[i] / 2
        rings.append([tuple(q) for q in (p[i] - u - n, p[i] + u - n, p[i] + u + n, p[i] - u + n)])
    return loft('s', rings, mat, 30)


def torx(p, r, d):
    """A round screw head with a hollow for the bit."""
    return lathe(p, d, [(-.02, r), (.0, r), (r * .5, r * .8), (r * .6, r * .55), (r * .6, r * .42), (r * .2, r * .38), (r * .2, .001)], zinc, 24)


# ---- front wipers. The right one has two arms that turn on two pivots in front, and a plate joins them to the long arm. The left one turns on one pivot. Each long arm folds up from its base
PIVOTS = [(-.42, 1.0), (2.0, .84), (5.2, -.62)]                                     # x, z: the two of the right wiper, and the left one's
mix = lambda p, q, k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
on = lambda q, h: (q[0], on_skin(abs(q[0]), z=q[1]) + h, q[1])


def over(q, h):
    """A point h above the cowl or the glass, which stays clear of the closed hood."""
    x, z = q
    y = cowl_top(x, z) if z > cowl_strip(x) else on_skin(abs(x), z=z)
    return x, min(y + h, on_skin(abs(x), z=z) - .4 if z > hood_rear(x) - .04 else 99), z


def arm(path, w, h, rise=.05, hinge=0):
    """An arm with a hollow underside along points on the cowl or the glass. `w`: half its width at both ends. `hinge`: the share of its length that stays down when the arm is lifted. Returns the piece that lifts, its end, and the piece that stays."""
    q = np.array(curve([(x, 0, z) for x, z in path], .12))
    k = np.linspace(0, 1, len(q))
    line = np.array([over((x, z), h + rise * math.sin(math.pi * t)) for (x, _, z), t in zip(q, k)])
    rows = []
    for i, (p, t) in enumerate(zip(line, k)):
        d = line[min(i + 1, len(q) - 1)] - line[max(i - 1, 0)]
        n = np.array((-d[2], 0, d[0])) / math.hypot(d[0], d[2]) * (w[0] + (w[1] - w[0]) * t)
        rows.append([tuple(p + n * a + (0, b, 0)) for a, b in ((-1, -.06), (-1, .02), (-.75, .05), (.75, .05), (1, .02), (1, -.06), (.8, -.06), (.8, .0), (-.8, .0), (-.8, -.06))])
    cut = round(hinge * (len(rows) - 1))
    if cut:
        print('hinge', [round(float(c), 2) for c in line[cut]])
    return loft('a', rows[cut:], dark, 40), tuple(line[-1]), cut and loft('a', rows[:cut + 1], dark, 40)


def blade(name, a, b):
    ends = [on(mix(a, b, k), .035) for k in np.linspace(0, 1, 18)]
    grow = [min(1, .35 + 5 * min(k, 1 - k)) for k in np.linspace(0, 1, 18)]
    lip = loft('b', [[(x, y - .09, z - .008), (x, y, z - .016), (x, y, z + .016), (x, y - .09, z + .008)] for x, y, z in ends], rubber)
    spine = loft('b', [[(x, y - .002, z - .055 * g), (x, y + .03 * g, z - .05 * g), (x, y + .085 * g, z - .01), (x, y + .03 * g, z + .06 * g), (x, y - .002, z + .055 * g)] for (x, y, z), g in zip(ends, grow)], dark)
    near = [on(mix(a, b, k), .07) for k in (.43, .46, .54, .57)]
    clip = loft('b', [[(x, y - .04, z - c), (x, y + h, z - c * .8), (x, y + h, z + c * .8), (x, y - .04, z + c)] for (x, y, z), c, h in zip(near, (.07, .1, .1, .07), (.04, .1, .1, .04))], dark)
    join(name, [lip, spine, clip])
    return on(mix(a, b, .5), .1)


hub = lambda q, h: pipe([over(q, -.04), over(q, h - .06), over(q, h - .04)], [.15, .14, .11], dark, 24)
mid = blade('wiper_blade_right', (-6.2, -1.5), (-1.5, -.57))
main, end, root = arm([(.85, .1), (-.3, .1), (-1.6, -.1), (-2.8, -.52), (-3.84, -1.0)], (.14, .08), .14, hinge=.14)
first, *_ = arm([PIVOTS[0], (.25, .97), (.85, .74), (1.2, .5)], (.12, .1), .15, 0)
second, *_ = arm([PIVOTS[1], (1.98, .55), (1.85, .25)], (.11, .09), .15, 0)
gloss = m.material('trim_black', (.012, .012, .014), 0, .2)
plate = [(.48, .02), (1.06, -.1), (2.28, -.02), (2.42, .25), (1.68, .76), (1.22, .68), (.9, .34)]
plate = slab([tuple(np.array(over(q, .25)) + (0, .1 if q[1] > hood_rear(q[0]) else 0, 0)) for q in plate][::-1], .1, gloss, .18, .05)
join('wiper_arm_right', [main, pipe([end, mid], .06, dark, 8)])
join('wiper_arm_base_right', [root, first, second, plate, hub(PIVOTS[0], .17), hub(PIVOTS[1], .17)])
mid = blade('wiper_blade', (-3.0, -1.06), (3.6, -1.36))
main, end, root = arm([PIVOTS[2], (4.75, -.78), (4.1, -.9), (2.4, -1.05), (.3, -1.21)], (.17, .1), .16, hinge=.12)
join('wiper_arm', [main, pipe([end, mid], .06, dark, 8)])
join('wiper_arm_base', [root, hub(PIVOTS[2], .2)])
TOPS = [over(p, h) for p, h in zip(PIVOTS, (.19, .19, .21))]
join('wiper_nuts', [bolt(p, .1, zinc) for p in TOPS])
x, y, z = TOPS[2]                                                                   # a hollow cover over the left nut
join('wiper_caps', [loft('c', [[(x + 1.15 * r * math.cos(t), y + h, z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for r, h in ((.175, -.04), (.17, .08), (.14, .125), (.02, .135), (.02, .125), (.13, .115), (.155, .08), (.16, -.04))], dark, 40, True)])

# ---- what moves them, below the cowl: a frame of two tubes between three bearings, the rods, and the motor with its crank
LOW = 8.86                                                                          # the height of the frame
P = [V((x, LOW, z)) for x, z in PIVOTS]
link, top = [], [p[1] + .06 for p in TOPS]
for p, h in zip(P, top):
    link += [pipe([p - (0, .12, 0), p + (0, .22, 0), p + (0, .24, 0)], [.15, .13, .1], alloy, 24), pipe([p - (0, .22, 0), (p[0], h, p[2])], .05, zinc, 16)]
link += [pipe([P[0] + (.05, 0, 0), P[1]], .085, sheet, 16), pipe([P[1], V((2.6, LOW, -.3)), V((3.9, LOW, -.5)), P[2]], .085, sheet, 16)]
EARS = [P[0] + (-.62, .1, .02), P[1] + (.55, .06, .05), V((2.75, LOW + .1, -1.38)), P[2] + (.42, .1, -.2)]      # where the four bolts go
for a, b in ((P[0], EARS[0]), (P[1], EARS[1]), (V((2.55, LOW, -.55)), EARS[2]), (P[2], EARS[3])):
    link += [strip([a, a + (b - a) * .5, b], [.22, .17, .2], .07, alloy, np.cross(b - a, (0, 1, 0))), pipe([b - (0, .06, 0), b + (0, .03, 0)], .13, rubber, 20)]
plate = [(1.9, .8), (1.95, -.25), (2.1, -1.12), (2.55, -1.2), (2.85, -1.0), (2.85, .3), (2.5, .6)]
link.append(loft('p', [[(x, LOW + h, z) for x, z in plate] for h in (-.05, .02)], alloy))
levers = [P[1] + (.1, -.2, -.62), P[2] + (-.15, -.2, .33)]                          # the ends of the levers below the bearings, and the rods between them
CRANK = V((2.42, LOW - .2, -.8))
CRANK_END = CRANK + (.38, -.06, .08)
for p, q in zip(P[1:], levers):
    link += [strip([p - (0, .2, 0), (p + q - (0, .2, 0)) / 2, q], [.17, .13, .13], .035, steel, np.cross(q - p, (0, 1, 0))), pipe([q - (0, .05, 0), q + (0, .05, 0)], .06, black, 16)]
link += [pipe([levers[0] - (0, .045, 0), levers[1] - (0, .045, 0)], .035, steel, 12), pipe([levers[0] - (0, .1, 0), CRANK_END - (0, .05, 0)], .035, steel, 12), pipe([CRANK_END - (0, .1, 0), CRANK_END + (0, .0, 0)], .065, black, 16)]
join('wiper_linkage', link)
join('wiper_linkage_bolts', [bolt(e + (0, .03, 0), .075, zinc) for e in EARS])
gear = [lathe(CRANK + (0, .21, 0), (0, 1, 0), [(0, .28), (.02, .36), (.2, .36), (.23, .32), (.25, .05), (.25, .001)], alloy, 40), pipe([CRANK + (0, -.07, 0), CRANK + (0, .24, 0)], .05, zinc, 16)]
body = V((2.7, LOW + .13, -.98))
gear += [lathe(body, (1, 0, 0), [(0, .14), (.02, .19), (.3, .2), (.32, .225), (.95, .225), (1.0, .2), (1.03, .1), (1.03, .001)], can, 36), block((2.12, 2.5), (LOW + .05, LOW + .22), (-1.34, -1.08), black, .03), block((2.2, 2.42), (LOW + .07, LOW + .19), (-1.46, -1.32), white, .02)]
join('wiper_motor', gear)
SCREWS = [CRANK + (.3 * math.cos(a), .15, .3 * math.sin(a)) for a in (.9, 2.9, 5.0)]
join('wiper_motor_bolts', [bolt(s, .06, zinc, (0, -1, 0)) for s in SCREWS])
join('wiper_crank', [strip([CRANK - (0, .03, 0), (CRANK + CRANK_END) / 2 - (0, .03, 0), CRANK_END], [.2, .15, .14], .05, steel, (0, 0, 1))])
join('wiper_crank_nut', [bolt(CRANK - (0, .055, 0), .08, zinc, (0, -1, 0))])

# ---- rear wiper: the arm outside, and the motor below the edge of the upper glass
ROOT = (2.72, -32.3)
path = [on(q, h) for q, h in ((ROOT, .2), ((2.95, -32), .27), ((3.5, -31.2), .28), ((4.05, -29.9), .24), ((4.45, -28.4), .18), ((4.65, -27.4), .12))]
rubbers = [on((3.95 + .85 * k, -30.7 + 3.95 * k), -.01) for k in np.linspace(0, 1, 14)]
join('rear_wiper', [pipe(path, [.17, .2, .18, .13, .09, .06], black, 14), pipe([on(ROOT, .03), on(ROOT, .2), on(ROOT, .3)], [.24, .23, .16], black, 24), pipe([path[-1], rubbers[7]], .06, dark, 8)])
join('rear_wiper_blade', [loft('b', [[(x - .07, y - .03, z), (x - .03, y + .07, z), (x + .03, y + .07, z), (x + .07, y - .03, z)] for x, y, z in rubbers], dark)])
glass_y = on_skin(ROOT[0], z=ROOT[1])
join('rear_wiper_nut', [bolt(on(ROOT, .3), .075, zinc)])
join('rear_wiper_grommet', [lathe((ROOT[0], glass_y - .17, ROOT[1]), (0, .96, .28), [(0, .07), (0, .2), (.05, .22), (.09, .13), (.15, .13), (.17, .19), (.2, .17), (.21, .06)], rubber, 32)])
low = glass_y - .68
rear = [pipe([(ROOT[0], low + .1, ROOT[1]), (ROOT[0], low + .4, ROOT[1]), (ROOT[0], low + .42, ROOT[1])], [.13, .11, .07], alloy, 24), pipe([(ROOT[0], low + .3, ROOT[1]), (ROOT[0], glass_y + .34, ROOT[1])], .05, zinc, 16),
        block((2.2, 2.95), (low - .1, low + .14), (-32.68, -32.1), alloy, .06), lathe((2.25, low + .03, -32.42), (-1, 0, 0), [(0, .15), (.02, .17), (.7, .17), (.74, .13), (.74, .001)], can, 32), block((1.5, 2.15), (low - .13, low + .16), (-32.24, -32.08), black, .03), block((1.62, 1.86), (low - .06, low + .1), (-32.1, -31.98), white, .02)]
FEET = [V((.95, low + .2, -32.62)), V((2.3, low + .2, -32.9)), V((3.45, low + .2, -32.62))]
for a, b in ((V((1.55, low + .02, -32.5)), FEET[0]), (V((2.4, low, -32.6)), FEET[1]), (V((2.9, low, -32.45)), FEET[2])):
    rear += [strip([a, (a + b) / 2 - (0, .04, 0), b - (0, .1, 0), b], [.2, .16, .17, .17], .05, alloy, np.cross(b - a, (0, 1, 0))), pipe([b - (0, .05, 0), b + (0, .05, 0)], .11, rubber, 20)]
join('rear_wiper_motor', rear)
join('rear_wiper_motor_bolts', [bolt(b - (0, .05, 0), .065, zinc, (0, -1, 0)) for b in FEET])

# ---- the horns hang from the bar above the radiator, behind the upper grille
join('radiator_support', [loft('r', [[(x, y, z) for y, z in ((6.92, 6.74), (6.92, 6.97), (6.96, 6.97), (7.04, 6.95), (7.08, 6.88), (7.08, 6.74))] for x in np.linspace(-3.72, 3.72, 16)], white_sheet, 40)])
def horn(name, x, r):
    c = V((x, 5.6, 7.25))
    disc = [(0, .001), (0, r * .5), (.03, r * .92), (.05, r), (.085, r * 1.03), (.12, r), (.14, r * .88), (.19, r * .74), (.2, r * .45), (.3, r * .4), (.32, r * .3), (.32, .001)]
    o = [lathe(c, (0, 0, 1), disc, red, 48)] + [ring(c + (0, 0, .165), r * k, (0, 0, 1), red, .03, .012) for k in (.82, .6)]
    o += [pipe([c + (r * .96 * math.cos(a), r * .96 * math.sin(a), .03), c + (r * .96 * math.cos(a), r * .96 * math.sin(a), .15)], .022, zinc, 8) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    o += [strip([(x, 5.55, 7.235), (x, 6.06, 7.235), (x, 6.4, 7.17), (x, 6.65, 7.03), (x, 6.76, 6.99), (x, 7.08, 6.99)], .17, .03, zinc, (1, 0, 0)), bolt(c + (0, 0, -.01), .06, zinc, (0, 0, -1))]
    join(name, o + [block((x + .12, x + .3), (5.44, 5.58), (7.52, 7.6), black, .02), pipe(curve([(x + .21, 5.5, 7.58), (x + .36, 5.66, 7.6), (x + .5, 6.0, 7.42), (x + .5, 6.4, 7.16)]), .035, dark, 8)])


horn('horn_high', -1.75, .41)
horn('horn_low', 1.95, .45)
join('horn_bolts', [bolt((x, 6.98, 7.005), .09, zinc, (0, 0, 1)) for x in (-1.75, 1.95)])

# ---- the speaker that warns people on foot, low behind the left end of the front bumper
c = V((5.35, 3.55, 6.75))
turn = lambda o: put(o, c, *frame_of((.25, -.1, 1)))
sound = turn([lathe((0, 0, 0), (0, 0, 1), [(-.3, .001), (-.3, .26), (-.14, .3), (-.1, .4), (0, .42), (.06, .42), (.07, .38), (.03, .36), (.02, .001)], black, 48)] + [ring((0, 0, .045), r, (0, 0, 1), black, .02, .03) for r in (.09, .18, .27)] + [block((-.012 + x, .012 + x), (-.36, .36), (.02, .055), black, .004) for x in (-.18, 0, .18)] + [block((-.1, .1), (-.14, .0), (-.42, -.28), white, .02)])
join('walk_speaker', sound + [strip([(5.3, 3.9, 6.6), (5.25, 4.15, 6.56), (5.0, 4.3, 6.56), (4.56, 4.3, 6.56)], .2, .035, sheet, (0, 0, 1)), strip([(4.525, 4.1, 6.56), (4.525, 4.75, 6.56)], .22, .035, sheet, (0, 0, 1))])
join('walk_speaker_bolts', [bolt((4.545, y, 6.56), .07, zinc, (1, 0, 0)) for y in (4.5, 4.68)])

# ---- the outside temperature sensor, in front of the lower edge of the condenser, below the opening in the radiator support cover
T = lambda a, b, y=0: V((.8 + (a - 690) * .00092, 3.2 + y, 7.14 + (b - 420) * .00092))      # from a picture of it, looking down. Its upper edge is the condenser
flat = lambda p, y0, y1, mat: loft('t', [[tuple(T(a, b, y)) for a, b in p] for y in (y0, y1)], mat, 30)
fork = [(508, 490), (590, 490), (602, 730), (648, 790), (648, 870), (672, 870), (672, 780), (622, 690), (775, 690), (732, 780), (732, 870), (755, 870), (755, 790), (785, 730), (782, 490), (866, 490), (880, 760), (862, 800), (862, 985), (540, 985), (542, 810), (508, 750)]
hold = [flat(fork, -.012, .012, zinc), loft('t', [[tuple(T(a, b, y)) for a, y in ((530, .03), (865, .03), (865, -.16), (800, -.25), (595, -.25), (530, -.16))] for b in (978, 1003)], zinc, 30)]
hold += [loft('t', [[tuple(T(a, b, y)) for a, y in ((a, .03), (a + 84, .03), (a + 84, -.1), (a, -.1))] for b in (470, 492)], zinc, 30) for a in (508, 782)]      # the ends of the fork hook over the condenser's edge
join('temp_sensor_bracket', hold)
side = lambda a0, a1, b0, b1, h, mat, r=.02: block((T(a0, 0)[0], T(a1, 0)[0]), (3.1 - h, 3.1 + h), (T(0, b0)[2], T(0, b1)[2]), mat, r)
AXIS = T(0, 1290)[2]
body = [side(612, 778, 885, 1000, .06, white, .03), lathe((T(700, 0)[0], 3.1, T(0, 1003)[2]), (0, 0, 1), [(0, .13), (.01, .14), (.035, .1), (.035, .001)], white, 28), side(600, 932, 1034, 1085, .085, white), side(565, 900, 1078, 1200, .1, black), side(488, 570, 1120, 1198, .05, black)]
body += [lathe((T(475, 0)[0], 3.1, AXIS), (1, 0, 0), [(0, .045), (.012, .06), (.155, .064), (.155, .085), (.22, .088), (.225, .07), (.25, .001)], black, 28), side(705, 935, 1222, 1395, .085, black, .03), side(840, 940, 1180, 1455, .1, black, .03)]
body += [side(932, 1180, 1155, 1470, .135, gray, .04), side(1170, 1284, 1158, 1430, .125, gray, .045), side(1060, 1160, 1275, 1330, .15, black, .01), side(1282, 1310, 1240, 1325, .04, rubber, .01)]
wires = [(T(1300, 0)[0], 3.1, AXIS), (T(1400, 0)[0], 3.1, AXIS + .01), (T(1490, 0)[0], 3.08, T(0, 1360)[2]), (T(1510, 0)[0], 3.04, T(0, 1520)[2]), (T(1470, 0)[0], 3.0, T(0, 1640)[2])]
body += [pipe(wires[:2], .018, white, 8), ribbed([(T(1375, 0)[0], 3.1, AXIS), *wires[1:]], .048, dark, .035, .01)]
join('temp_sensor', body)

# ---- window regulators: two arms that cross like scissors. Points in the door are z, y
def regulator(name, P, M, rail, foot, motor):
    """`P`: the pivot with the toothed segment, `M`: where the arms cross, `rail`: both ends of the channel that carries the glass, `foot`: the channel that stays."""
    high, deep = rail[0][1], 7.9                                                    # the arms lean in toward the glass above
    X = lambda y: deep - .21 * np.clip((y - M[1] - .1) / .45, 0, 1)
    spot = lambda q, d=0: V((X(q[1]) + d, q[1], q[0]))
    P, M = V(P, float), V(M, float)
    a, b = V(rail[0], float), V(rail[1], float)
    up = lambda k: a + (b - a) * k
    rear_end, front_end = up(.1), up(.86)
    def arm(p, q, w, d):
        return strip([spot(p + (q - p) * k, d) for k in np.linspace(0, 1, 12)], list(np.linspace(*w, 12)), .035, zinc, (0, .7, -.7) if (q - p)[0] * (q - p)[1] > 0 else (0, .7, .7))
    channel = lambda p, q, x: [loft('c', [[(x + u, r[1] + v, r[0]) for u, v in ((0, -.1), (.1, -.1), (.1, -.05), (.03, -.05), (.03, .05), (.1, .05), (.1, .1), (0, .1))] for r in (p + (q - p) * k for k in np.linspace(0, 1, 6))], zinc, 30)]
    x = X(high) - .07
    low_rear = M * 2 - front_end
    parts = [arm(P, rear_end, (.4, .18), 0), arm(front_end, M, (.16, .2), -.045), arm(M, low_rear, (.2, .16), -.045), *channel(a, b, x), *channel(V(foot[0], float), V(foot[1], float), deep + .02)]
    parts += [pipe([spot(M, -.09), spot(M, .04)], .1, steel, 20)] + [pipe([spot(q, -.08), spot(q, .05)], .065, white, 16) for q in (rear_end, front_end, low_rear)]
    way = math.atan2(*(P - rear_end)[::-1])                                         # the segment lies across the pivot from the arm
    fan = [P + .2 * V((math.cos(t), math.sin(t))) for t in np.linspace(way + 1.9, way - 1.9, 9)[::-1]]
    teeth = [P + (.66 + (.035 if k % 2 else 0)) * V((math.cos(t), math.sin(t))) for k, t in enumerate(np.linspace(way - .95, way + .95, 45))]
    parts.append(loft('g', [[(deep - .02 + d, q[1], q[0]) for q in [fan[4], *teeth]] for d in (-.03, .01)], steel, 20))
    D = V(motor, float)
    mid = (P + D) / 2
    ears = [P + (-.42, -.28), P + (-.18, .42), D + (.42, .28), D + (.1, -.52)]
    hull = [P + (-.5, -.36), P + (-.5, -.1), P + (-.3, .5), P + (-.05, .5), D + (.35, .42), D + (.54, .3), D + (.5, .12), D + (.24, -.6), D + (-.04, -.62)]
    parts.append(loft('p', [[(x, q[1], q[0]) for q in hull] for x in (7.97, 8.005)], zinc, 30))
    parts += [pipe([(7.99, q[1], q[0]), (8.19, q[1], q[0])], .09, zinc, 16) for q in ears]                          # the feet that reach the door
    parts.append(pipe([(7.85, P[1], P[0]), (8.0, P[1], P[0])], .12, steel, 20))
    feet = [V(foot[0], float) + (V(foot[1], float) - foot[0]) * k for k in (.12, .88)]
    parts += [pipe([(deep + .03, q[1], q[0]), (8.19, q[1], q[0])], .07, zinc, 16) for q in feet]
    both(name + '_regulator', parts)
    both(name + '_regulator_bolts', [bolt((7.965, q[1], q[0]), .07, zinc, (-1, 0, 0)) for q in ears] + [bolt((deep + .045, q[1], q[0]), .06, zinc, (-1, 0, 0)) for q in feet])
    both(name + '_glass_bolts', [bolt((x - .004, *up(k)[::-1]), .06, zinc, (-1, 0, 0)) for k in (.22, .74)])
    # the motor: a flat gear case, the round motor beside it, and the electronics with the connector
    gear = [lathe((7.96, D[1], D[0]), (-1, 0, 0), [(0, .28), (.02, .31), (.2, .31), (.24, .27), (.25, .12), (.3, .11), (.3, .001)], black, 40)]
    end = D + (.72, .36)
    d = (end - D) / np.linalg.norm(end - D)
    gear += [lathe((7.84, *(D + d * .24 + V((-d[1], d[0])) * .16)[::-1]), (0, d[1], d[0]), [(0, .1), (.02, .125), (.5, .125), (.54, .1), (.58, .05), (.58, .001)], can, 32), block((7.68, 7.93), (D[1] - .44, D[1] - .16), (D[0] - .2, D[0] + .2), black, .03), block((7.72, 7.9), (D[1] - .53, D[1] - .42), (D[0] - .14, D[0] + .14), white, .015)]
    gear.append(pipe([(7.9, D[1], D[0]), (8.02, D[1], D[0])], .08, grease, 12))
    both(name + '_window_motor', gear)
    both(name + '_window_motor_screws', [torx((7.72, D[1] + .25 * math.sin(t), D[0] + .25 * math.cos(t)), .05, (-1, 0, 0)) for t in (.3, 2.3, 4.4)])


regulator('front', (-9.45, 6.4), (-11.0, 7.72), ((-13.0, 9.2), (-8.9, 8.94)), ((-13.1, 6.5), (-11.5, 6.46)), (-8.75, 5.98))
regulator('rear', (-19.15, 6.75), (-20.65, 8.12), ((-22.5, 9.6), (-18.75, 9.42)), ((-22.6, 6.81), (-21.1, 6.79)), (-18.45, 6.35))

# ---- door latches: made with their face to the rear, at the origin, and the cabin to the right
def latch():
    mouth = [(-.34, -.3), (.2, -.3), (.2, -.06), (-.06, -.06), (-.06, .06), (.2, .06), (.2, .34), (-.34, .34)]         # the plate, with the slot for the striker
    o = [loft('p', [[(x, y, z) for x, y in mouth] for z in (-.05, 0)], zinc, 30), block((-.18, .19), (-.34, -.06), (-.34, -.05), black, .03), block((-.18, .19), (.06, .42), (-.34, -.05), black, .03), block((-.18, -.04), (-.1, .1), (-.3, -.05), black, .01)]
    o += [block((-.12, .2), (-.3, .62), (-.52, -.3), black, .04), block((-.02, .2), (-.52, -.28), (-.5, -.16), gray, .03), block((.0, .17), (-.6, -.48), (-.46, -.2), white, .02)]
    return o + [pipe([(.0, -.055, -.03), (.06, -.02, -.03), (.1, .0, -.03)], .03, steel, 8), lathe((.19, .36, -.4), (1, 0, 0), [(0, .1), (.02, .1), (.03, .08), (.03, .001)], gray, 20)]


screws = lambda: [torx((x, y, .0), .06, (0, 0, 1)) for x, y in ((-.12, .24), (.12, .26), (.06, -.2))]
def striker():
    loop = [(.1, .09, 0), (.1, .09, -.2), (.06, .09, -.24), (-.1, .0, -.24)]
    return [block((-.16, .18), (-.22, .22), (.05, .09), zinc, .012), pipe([(.16, .0, .06), (.16, 0, -.16), (.13, 0, -.19), (-.0, 0, -.19), (-.03, 0, -.16), (-.03, 0, .06)], .032, steel, 12)]


TILT = (0, .906, -.423)                                                            # the rear door's edge leans back
for name, spot, up in (('front', (7.84, 7.75, -14.82), (0, 1, 0)), ('rear', (7.86, 7.62, -23.86), TILT)):
    place = lambda o: put(o, spot, (-1, 0, 0), up)
    both(name + '_door_latch', place(latch()))
    both(name + '_door_latch_screws', place(screws()))
    stand = [block((-.1, .14), (-.17, .17), (.08, .55), white_sheet, .02)] if name == 'rear' else []              # the body reaches forward to it
    both(name + '_door_striker', place(striker() + stand))
    both(name + '_door_striker_screws', place([torx((x, y, .05), .065, (0, 0, -1)) for x, y in ((.06, .17), (.06, -.17))]))
for name, start, run, end in (('front', (7.72, 7.9, -14.32), [(7.9, 8.1, -13.6), (8.04, 8.05, -12.4), (8.04, 7.95, -11.0), (7.98, 7.95, -10.2)], (7.78, 8.02, -9.7)), ('rear', (7.74, 7.95, -23.5), [(7.9, 8.1, -22.9), (8.04, 8.2, -21.8), (8.04, 8.25, -20.2), (7.98, 8.35, -19.4)], (7.78, 8.62, -18.75))):
    lines = []
    for k, mat in ((0, dark), (1, gray)):
        d = V((0, .13 * k, .03 * k))
        pts = [V(start) + d, *[V(q) + d for q in run], V(end) + d]
        lines += [pipe(curve(pts, .15), .028, mat, 10), pipe([pts[-1], pts[-1] - (.05, 0, -.02)], .045, white, 10), pipe([pts[0], V(pts[0]) + (0, 0, -.1)], .045, white, 10)]
    both(name + '_door_cables', lines)

# ---- the liftgate's latch, on the body below the sill plate, and its striker on the gate
box_ = [block((-.3, .3), (5.85, 6.4), (-34.38, -34.08), black, .03), loft('p', [[(x, y, z) for x, y in ((-.34, 5.94), (.34, 5.94), (.34, 6.56), (.07, 6.56), (.07, 6.3), (-.07, 6.3), (-.07, 6.56), (-.34, 6.56))] for z in (-34.07, -34.03)], zinc, 30),
        block((-.42, .42), (6.5, 6.56), (-34.08, -33.75), zinc, .01), block((.28, .62), (5.95, 6.25), (-34.34, -34.1), gray, .04), block((.58, .74), (6.02, 6.18), (-34.3, -34.14), white, .02), pipe(curve([(.72, 6.1, -34.22), (1.1, 6.15, -34.2), (1.6, 6.3, -34.15), (2.3, 6.3, -34.1)]), .035, dark, 8)]
join('liftgate_latch', box_)
join('liftgate_latch_bolts', [bolt((x, 6.5, z), .065, zinc, (0, -1, 0)) for x, z in ((-.35, -33.86), (0, -33.84), (.35, -33.86))])
join('liftgate_striker', [block((-.32, .32), (7.17, 7.22), (-34.52, -34.12), zinc, .01), pipe([(-.16, 7.2, -34.22), (-.16, 6.5, -34.22), (-.12, 6.43, -34.22), (.12, 6.43, -34.22), (.16, 6.5, -34.22), (.16, 7.2, -34.22)], .04, steel, 12)])
join('liftgate_striker_bolts', [bolt((x, 7.17, -34.38), .07, zinc, (0, -1, 0)) for x in (-.22, .22)])

# ---- speakers
def speaker(wide, high, deep, ears, r):
    """Made with its face along `out`. The frame is at 0, and the cone lies behind it."""
    oval = lambda k, h, mat, prof: loft('o', [[(wide * s * math.copysign(abs(math.cos(t)) ** .92, math.cos(t)), high * s * math.copysign(abs(math.sin(t)) ** .92, math.sin(t)), z) for t in np.linspace(0, 2 * math.pi, 56, endpoint=False)] for z, s in prof], mat, 35)
    o = [oval(0, 0, cone, [(-.05, .99), (-.05, .86), (-.02, .84), (.02, .8), (.025, .76), (.0, .72), (-.03, .7), (-deep * .42, .3), (-deep * .42, .27), (-deep * .34, .2), (-deep * .3, .1), (-deep * .29, .001)]),
         oval(0, 0, black, [(-.03, .9), (.03, .88), (.035, .92), (.025, .99), (-.02, 1.0), (-.05, 1.0), (-.06, .9), (-deep * .5, .55), (-deep * .55, .4), (-deep * .55, .001)])]
    o += [lathe((0, 0, -deep * .5), (0, 0, -1), [(0, r), (.01, r), (deep * .46, r), (deep * .5, r * .93), (deep * .5, .001)], magnet, 40), block((wide * .55, wide * .55 + .16), (-.12, .12), (-deep * .45, -.05), white, .02)]
    for a, d in ears:
        q = V((wide * d * math.cos(a), high * d * math.sin(a), 0))
        o.append(pipe([q - (0, 0, .045), q + (0, 0, .01)], .13, black, 20))
    return o, [V((wide * d * math.cos(a), high * d * math.sin(a), .01)) for a, d in ears]


rivet = lambda q: [lathe(q, (0, 0, 1), [(0, .065), (.012, .065), (.03, .035), (.032, .001)], zinc, 16)]
for name, size, spot in (('front', (.78, 1.04, .43, [(a, 1.03) for a in np.radians((48, 132, 228, 312))], .36), (7.88, 4.68, -6.12)), ('rear', (.76, .76, .4, [(a, 1.06) for a in np.radians((90, 210, 330))], .33), (7.95, 4.2, -16.62))):
    o, holes = speaker(*size)
    place = lambda o: put(o, spot, (0, 0, 1), (0, 1, 0))
    both(name + '_door_speaker', place(o))
    both(name + '_door_speaker_rivets', place(sum((rivet(q) for q in holes), [])))
o, holes = speaker(.36, .36, .3, [(0, 1.22), (math.pi, 1.22)], .17)
DASH = (6.1, 9.68, -2.9)
both('dash_speaker', put(o, DASH, (1, 0, -.05), (0, 0, -1)))
both('dash_speaker_bolts', put([bolt(q, .05, zinc, (0, 0, 1)) for q in holes], DASH, (1, 0, -.05), (0, 0, -1)))
top = lambda x, z: 10.0 - .05 * (x - 6) + .03 * (z + 2.9)
edge = [(5.55, -3.3), (6.45, -3.35), (6.7, -2.5), (5.75, -2.45)]
grille = [loft('g', [[(x, top(x, z) + h, z) for x, z in edge] for h in (-.04, .02)], black, 30)]
for v in np.linspace(.1, .9, 11):
    for u in np.linspace(.07, .93, 13):
        q = (1 - v) * ((1 - u) * V(edge[0]) + u * V(edge[1])) + v * ((1 - u) * V(edge[3]) + u * V(edge[2]))
        grille.append(pipe([(q[0], top(*q) + .012, q[1]), (q[0], top(*q) + .023, q[1])], .018, dark, 6))
both('dash_speaker_grille', grille)
for o in m.bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
m.export(f'{out}/electrics.glb')
