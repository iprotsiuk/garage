# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds the hydraulic side of the brakes of the 2014 Prius Two: the brake booster with the master cylinder, the anti-lock valves, and the brake computer in one unit, its pump with the accumulator, the fluid reservoir, and the lines and hoses to the four wheels. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/hydraulics.py OUT_FOLDER

It writes hydraulics.glb. The calipers that the hoses end at are in brakes.py, the rear axle beam is in rear.py, and the lines run beside the fuel line of fuel.py. The shapes follow drawings and pictures, the sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import bolt, both, box, crate, curve, join, lathe, loft, outline, pipe, ring, sculpt, slab, smax, smin, unit, upright

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
alloy, shell, steel = m.material('brake_alloy', (.5, .5, .49), .45, .42), m.material('ecu_cover', (.42, .43, .44), .5, .45), m.material('steel', (.52, .52, .53), .5, .34)
black, rubber, soot = m.material('bracket_black', (.022, .022, .024), .1, .45), m.material('rubber', (.02, .02, .021), 0, .7), m.material('black_plastic', (.014, .014, .015), 0, .55)
gray, tank, pad = m.material('connector_gray', (.2, .2, .205), 0, .6), m.material('tank_white', (.74, .73, .67), 0, .4), m.material('wall_pad', (.03, .03, .031), 0, .95)
lime, cream, brown = m.material('union_green', (.45, .48, .18), 0, .45), m.material('union_white', (.7, .69, .6), 0, .45), m.material('bleeder_cap', (.09, .05, .03), 0, .7)
tube_mat, sleeve, zinc = m.material('brake_line', (.13, .14, .125), .3, .45), m.material('hose_sleeve', (.33, .32, .29), 0, .9), m.material('bracket_zinc', (.42, .43, .43), .45, .42)
yellow, ink, sheet = m.material('label_yellow', (.85, .62, .02), 0, .5), m.material('ink', (.015, .015, .015), 0, .6), m.material('floor_paint', (.2, .225, .225), .1, .5)
wires = [m.material(f'wire_{n}', c, 0, .5) for n, c in (('red', (.45, .02, .02)), ('white', (.7, .7, .68)), ('green', (.03, .25, .06)), ('yellow', (.6, .45, .03)), ('blue', (.03, .08, .4)))]
LINE = .03                                                                         # radius of a brake line
run = lambda points, r=LINE, mat=tube_mat, n=10, step=.05: pipe(curve(points, step), r, mat, n)


def nut(p, d, mat=steel, r=.062, long=.17):
    """A union nut that sits at p and points along d, away from the port."""
    return lathe(p, d, [(0, .001), (0, r), (long * .8, r), (long, r * .72), (long, .001)], mat, 6)


def port(p, d, mat, r=.1, long=.14):
    """A short round boss around a port at p."""
    p = V(p, float)
    return lathe(p - unit(d) * long, d, [(0, .001), (0, r * 1.1), (long * .8, r), (long, r * .9), (long, .001)], mat, 24)


def hose_clip(p, d, r):
    """A spring clip around a hose, with its two ears."""
    d = unit(d)
    u = unit(np.cross(d, (.3, .2, 1)))
    w = np.cross(d, u)
    return [ring(p, r, d, steel, .045, .014, 28)] + [crate(V(p) + u * (r + .05) + w * s * .035, (-.016, .016), (-.03, .03), (-.03, .03), steel, .004) for s in (1, -1)]


def horseshoe(p, d, r=.1):
    """The flat clip that locks the end of a hose in its bracket."""
    d = unit(d)
    u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)))
    w = np.cross(d, u)
    flat = [(-1.25, -1.1), (1.3, -1.1), (1.3, -.55), (.55, -.5), (.6, .5), (1.3, .55), (1.3, 1.1), (-1.25, 1.1)]
    return loft('h', [[tuple(V(p) + d * k + (u * a + w * b) * r) for a, b in flat] for k in (0, .025)], steel, 20)


def hose(points, r=.055):
    """A flexible hose with the crimped metal sleeves at both ends."""
    p = curve(points, .06)
    a, b = unit(V(p[1]) - p[0]), unit(V(p[-2]) - p[-1])
    sleeve_ = lambda c, d: lathe(c, d, [(0, .001), (0, .085), (.06, .09), (.08, .075), (.11, .09), (.14, .075), (.17, .09), (.24, .085), (.25, .06), (.25, .001)], steel, 20)
    tip = lambda c, d: lathe(c, d, [(.01, .001), (.01, .066), (-.11, .066), (-.11, .001)][::-1], steel, 6)      # goes through the bracket, to the nut of the line
    return [pipe(p, r, rubber, 14), sleeve_(p[0], a), sleeve_(p[-1], b), tip(p[0], a), tip(p[-1], b)]


# ---- the unit on the front wall: booster, master cylinder, valves, and computer
AXIS, FACE = V((3.8, 7.15, 0)), -2.76                                              # the line of the push rod, and where the unit sits on the wall
TOWER = (4.65, -2.2)                                                               # the stroke simulator beside it, seen from above
PORTS = {'fl': V((4.06, 7.56, -.52)), 'rr': V((4.06, 7.26, -.5)), 'pump': V((4.06, 6.96, -.5)), 'rl': V((4.06, 6.66, -.52)), 'fr': V((3.36, 7.5, -.6))}
PLATE = outline([(3.28, 7.72), (3.62, 7.6), (4.0, 7.6), (4.36, 7.74), (4.46, 7.62), (4.34, 7.25), (4.36, 7.0), (4.48, 6.68), (4.36, 6.56), (4.0, 6.68), (3.6, 6.68), (3.26, 6.54), (3.14, 6.66), (3.26, 7.0), (3.25, 7.3), (3.14, 7.6)], 2)
STUDS = [(x, y) for x in (3.27, 4.34) for y in (6.68, 7.6)]


def body(x, y, z):
    bore = smax(np.hypot(x - AXIS[0], y - AXIS[1]) - .36, np.maximum(z + .62, -2.7 - z), .06)
    cone = smax(np.hypot(x - AXIS[0], y - AXIS[1]) - .36 - .16 * np.clip((-2.1 - z) / .6, 0, 1), np.maximum(z + 2.0, -2.74 - z), .05)
    valves = smax(box((3.27, 3.7), (6.42, 7.68), .06)(x, y), np.maximum(z + .72, -2.15 - z), .05)
    head = smax(box((3.3, 4.2), (6.46, 7.72), .1)(x, y), np.maximum(z + .66, -1.15 - z), .07)
    arm = smax(box((3.9, 4.6), (6.8, 7.3), .1)(x, y), np.maximum(z + 1.9, -2.45 - z), .06)
    saddle = smax(box((3.65, 4.25), (7.2, 7.62), .1)(x, y), np.maximum(z + 1.3, -2.2 - z), .07)
    shape = smin(smin(smin(bore, cone, .06), smin(valves, head, .05), .06), smin(arm, saddle, .06), .06)
    for a, b, c, r in ((3.95, 7.0, -1.35, .13), (4.3, 6.75, -.95, .12)):           # hollows between the castings
        shape = smax(shape, -(np.sqrt((x - 4.28) ** 2 + (y - b) ** 2 + (z - c) ** 2) - r), .05)
    return shape


def simulator(x, y, z):
    far = np.hypot(x - TOWER[0], z - TOWER[1])
    barrel = smax(far - .27, np.maximum(y - 7.85, 6.42 - y), .05)
    top = smax(TOP_EDGE(x, z), np.maximum(y - 7.94, 7.52 - y), .04)
    spout = smax(np.hypot(x - 4.68, y - 7.8) - .1, np.maximum(z + 1.82, -2.3 - z), .03)
    lug = smax(np.hypot(x - 4.55, y - 7.68) - .09, np.abs(z + 1.93) - .05, .02)
    foot = smax(far - .33, np.maximum(y - 6.62, 6.36 - y), .05)
    return smin(smin(barrel, top, .07), smin(smin(spout, lug, .04), foot, .05), .05)


TOP_EDGE = outline([(4.36, -2.2), (4.53, -2.0), (4.9, -1.98), (4.97, -2.1), (4.9, -2.34), (4.72, -2.5), (4.5, -2.46)], 1)
bits = [sculpt('v', body, (3.2, 4.7), (6.35, 7.8), (-2.8, -.55), alloy, .032, .45), sculpt('v', simulator, (4.25, 5.05), (6.3, 8.0), (-2.6, -1.75), alloy, .026, .4)]
bits += [loft('v', [[(x, y, z) for x, y in PLATE.points] for z in (FACE, FACE + .1)], alloy, 30)]
bits += [lathe((4.68, 7.94, -2.3), (0, 1, 0), [(-.01, .001), (-.01, .035), (.004, .035), (.004, .001)], soot, 14), lathe((4.55, 7.68, -1.89), (0, 0, 1), [(-.01, .001), (-.01, .04), (.012, .04), (.012, .001)], soot, 14)]
# the holes of the valve block's upper edge, and the plugs in its front face
bits += [lathe((x, 7.675, z), (0, 1, 0), [(-.02, .001), (-.02, .035), (.008, .035), (.008, .001)], soot, 12) for x, z in ((3.38, -1.56), (3.52, -1.56), (3.38, -1.4), (3.52, -1.4), (3.38, -1.02), (3.52, -.98), (3.6, -.84))]
bits += [lathe((x, y, -.68), (0, 0, 1), [(0, .001), (0, .1), (.05, .1), (.06, .085), (.06, .05), (.03, .04), (.03, .001)], alloy, 20) for x, y in ((3.55, 7.2), (3.55, 6.9), (3.8, 7.42), (3.8, 6.68), (3.5, 6.62))]
bits += [lathe((AXIS[0], AXIS[1], -.63), (0, 0, 1), [(0, .001), (0, .2), (.06, .2), (.09, .17), (.09, .001)], alloy, 6)]
bits += [port(p, (0, 0, 1), alloy) for k, p in PORTS.items() if k != 'fr'] + [crate(PORTS['fr'] + (.14, 0, 0), (-.12, .12), (-.12, .12), (-.2, .1), alloy, .04)]
bits += [bolt((3.95, 6.86, -2.12), .08, steel, (0, 0, 1)), bolt((4.44, 6.58, -1.86), .09, steel, (.2, 0, 1)), bolt((3.45, 7.62, -2.2), .08, steel), bolt((4.15, 7.66, -2.3), .08, steel)]
# the two inlets for the reservoir's hoses, white behind and green in front
INLET = {'one': (V((4.0, 7.66, -2.0)), V((.25, .12, 1.0))), 'two': (V((3.9, 7.7, -1.5)), V((.3, .16, 1.0)))}
for (p, d), mat in zip(INLET.values(), (cream, lime)):
    d = unit(d)
    bits += [upright(p[0], p[2], [(7.5, .12), (p[1] - .02, .13), (p[1] + .05, .12), (p[1] + .09, .08), (p[1] + .09, .001)], mat, 24), lathe(p, d, [(0, .001), (0, .1), (.14, .1), (.15, .075), (.42, .075), (.42, .05), (.3, .05), (.3, .001)], mat, 20), crate(p + d * .1, (-.13, .13), (-.1, .11), (-.03, .03), mat, .02)]
bits += [pipe([(x, y, FACE + .02), (x, y, FACE - .42)], .04, steel, 12) for x, y in STUDS]
bits += [lathe((x, y, FACE - .2), (0, 0, -1), [(.0, .04)] + [(.02 * k, .043 if k % 2 else .037) for k in range(1, 11)] + [(.21, .001)], steel, 12) for x, y in STUDS]
join('brake_booster', bits)

# the computer on the right side of the valves, with its cooling fins
cover = [loft('v', [[(x + (.03 if q else 0), y, z) for z, y in box((-2.28 + q, -.92 - q), (6.5 + q, 7.78 - q), .09).points] for x, q in ((3.27, 0), (2.93, 0), (2.86, .03), (2.84, .08))], shell, 35)]
cover += [crate((3.05, 7.5, -1.06), (-.2, .2), (-.9, .34), (-.1, .2), shell, .05), crate((3.05, 6.6, -1.6), (-.16, .18), (-.14, .1), (-.6, .6), shell, .04)]
cover += [loft('v', [[(x, y, z + w) for x, y in ((3.06, 7.77), (3.06, 7.84), (2.9, 7.84), (2.8, 7.76), (2.8, 7.5), (2.86, 7.5))] for w in (-.011, .011)], shell, 20) for z in np.linspace(-2.1, -1.5, 15)]
cover += [lathe(p, d, [(0, .001), (0, .055), (.04, .055), (.045, .04), (.02, .03), (.02, .001)], steel, 18) for p, d in (((2.99, 7.7, -.87), (0, 0, 1)), ((2.99, 6.75, -.87), (0, 0, 1)), ((2.84, 7.62, -1.2), (-1, 0, 0)), ((2.84, 6.7, -1.2), (-1, 0, 0)), ((2.84, 6.7, -2.1), (-1, 0, 0)))]
cover += [loft('v', [[(x, y, z) for z, y in box((-2.24 + q, -1.5 - q), (7.6, 8.02 - q), .07).points] for x, q in ((3.02, .03), (3.06, 0), (3.26, 0))], shell, 35)]
join('brake_computer', cover)
# its connector with the gray lock lever, and the wires that leave to the left
plug = [loft('v', [[(x, y, z) for z, y in box((-2.18 + q, -1.64 - q), (7.66 + q, 8.1 - q), .06).points] for x, q in ((3.26, .0), (3.54, 0), (3.58, .03))], gray, 35)]
plug += [crate((3.42, 7.88, -1.62), (-.15, .15), (-.2, .2), (-.02, .03), gray, .015)] + [crate((3.42, y, -1.585), (-.11, .11), (-.012, .012), (-.01, .012), soot, .003) for y in (7.74, 7.8, 7.95, 8.01)]
plug += [run([(3.56, 7.86 + .05 * (k % 3), -1.78 - .05 * k), (3.72 + .02 * k, 7.94 + .04 * (k % 3), -1.88 - .05 * k), (3.86, 8.0 + .03 * (k % 3), -2.12 - .04 * k), (3.84, 8.02, -2.5), (3.8, 8.0, -2.8)], .02, wires[k % 5], 6) for k in range(8)]
plug += [run([(3.8, 8.0, -2.66), (3.78, 8.0, -2.95), (3.72, 7.98, -3.35), (3.7, 7.95, -3.85)], .12, soot, 16), run([(3.57, 7.76, -1.72), (3.72, 7.78, -1.74), (3.82, 7.84, -1.9), (3.86, 7.93, -2.2), (3.8, 7.98, -2.7)], .07, soot, 12)]
join('brake_computer_connector', plug)

# the two short lines between the unit and the stroke simulator, and its bleeder
short = [nut((4.85, 7.84, -1.98), (0, .05, 1), zinc, .07), run([(4.85, 7.84, -1.86), (4.86, 7.85, -1.66), (4.9, 7.74, -1.5), (4.93, 7.45, -1.46), (4.88, 7.1, -1.4), (4.74, 6.86, -1.26), (4.5, 6.84, -1.12), (4.3, 6.9, -1.08)], LINE + .005), nut((4.2, 6.92, -1.07), (1, -.05, -.05), zinc, .07)]
short += [nut((4.74, 6.7, -1.94), (.1, 0, 1), zinc, .07), run([(4.75, 6.7, -1.82), (4.76, 6.68, -1.6), (4.7, 6.55, -1.42), (4.56, 6.5, -1.3), (4.42, 6.6, -1.28), (4.3, 6.72, -1.3)], LINE + .005), nut((4.16, 6.84, -1.32), (1, -.6, .1), zinc, .07)]
join('front_brake_tube_2', short)
join('simulator_bleeder', [lathe((4.68, 7.8, -1.84), (0, 0, 1), [(0, .001), (0, .075), (.07, .075), (.07, .001)], zinc, 6), lathe((4.68, 7.8, -1.78), (0, 0, 1), [(0, .001), (0, .07), (.03, .075), (.06, .055), (.13, .05), (.15, .03), (.15, .001)], brown, 20)])

# the gasket, the nuts on the cabin's side, and the part of the wall that carries the unit
WALL = FACE - .03
join('brake_booster_gasket', [loft('v', [[(x, y, z) for x, y in PLATE.points] for z in (WALL, FACE)], rubber, 20)])
join('brake_booster_nuts', [q for x, y in STUDS for q in [lathe((x, y, WALL - .07), (0, 0, -1), [(0, .04), (0, .12), (.025, .12), (.03, .088), (.12, .088), (.13, .07), (.13, .04)], zinc, 6)]])
MOUNT = [(2.72, 6.15), (5.05, 6.15), (5.05, 7.98), (2.72, 7.98)]
face = outline(MOUNT, 2)
mount = [loft('v', [[(AXIS[0] + (x - AXIS[0]) * k, AXIS[1] + (y - AXIS[1]) * k, z) for x, y in face.points] for z, k in ((-3.8, 1.1), (WALL - .12, 1.0), (WALL - .03, .98), (WALL, .94), (WALL, .25), (WALL - .07, .25), (WALL - .07, .9), (-3.8, 1.04))], pad, 35)]
join('brake_booster_mount', mount)

# the push rod to the pedal
A, B = V((3.8, 7.15, FACE - .02)), V((3.36, 6.82, -4.5))
way = unit(B - A)
rod = [lathe(A, way, [(0, .001), (0, .25)] + [(.05 + .055 * k, .25 - .009 * k + (.03 if k % 2 else 0)) for k in range(13)] + [(.8, .09), (.86, .075), (.86, .001)], rubber, 36), pipe([A + way * .6, B - way * .1], .05, steel, 14), lathe(B - way * .28, way, [(0, .001), (0, .09), (.1, .09), (.1, .001)], steel, 6)]
rod += [loft('v', [[tuple(B + (s * x, y, 0) + way * d) for x, y in ((.1, -.09), (.14, -.09), (.14, .09), (.1, .09))] for d in (-.14, .32)], steel, 20) for s in (1, -1)] + [crate(B - way * .12, (-.14, .14), (-.09, .09), (-.03, .03), steel, .02)]
join('brake_push_rod', rod)
pin = B + way * .24
join('brake_push_rod_pin', [lathe(pin + (.2, 0, 0), (-1, 0, 0), [(0, .001), (0, .065), (.04, .065), (.04, .04), (.42, .04), (.42, .001)], zinc, 20), pipe(curve([pin + (-.17, .1, 0), pin + (-.17, -.04, 0), pin + (-.17, -.12, .04), pin + (-.17, -.04, .08), pin + (-.17, .08, .07)], .03), .012, steel, 6)])

# ---- the reservoir, its bracket on the strut tower, and its three hoses
LOW = [(3.04, -.08), (4.42, -.12), (4.46, .7), (4.34, .92), (3.06, .98), (2.98, .8)]
TALL = [(3.4, .14), (4.24, .1), (4.28, .62), (4.2, .82), (3.36, .88)]
CAP = V((3.72, 9.06, .5))
at_height = lambda q, y: [(x, y, z) for x, z in q][::-1]
tank_ = [slab(at_height(LOW, 8.36), .28, tank, .16, .08, .03), slab(at_height([(3.72 + (x - 3.72) * 1.035, .44 + (z - .44) * 1.035) for x, z in LOW], 8.12), .05, tank, .16, .01), slab(at_height(LOW, 8.08), .38, tank, .16, .02, -.05), slab(at_height(TALL, 8.84), .6, tank, .14, .08, .05)]
tank_ += [upright(CAP[0], CAP[2], [(8.8, .26), (8.9, .26), (8.9, .001)], tank, 36)]
tank_ += [crate((4.36, 8.4, .0), (-.1, .36), (-.1, .04), (-.1, .12), tank, .02), crate((4.66, 8.46, .0), (-.02, .02), (-.1, .05), (-.1, .12), tank, .01), crate((4.4, 8.46, .0), (-.02, .02), (-.1, .02), (-.1, .12), tank, .01)]      # the tabs for the screws of the bracket
tank_ += [crate((2.86, 8.4, z), (-.2, .24), (-.14, a), (-b, b), tank, .006) for z, a, b in ((.72, -.06, .11), (.61, .06, .015), (.83, .06, .015))]
NIP = {'one': (V((4.3, 7.92, -.08)), V((.1, 0, -1.))), 'two': (V((3.0, 7.9, .4)), V((-1., 0, -.1))), 'pump': (V((3.5, 7.7, .3)), V((0, -1., -.1)))}
tank_ += [lathe(p, d, [(-.1, .001), (-.1, .09), (.04, .09), (.05, .07), (.28, .07), (.3, .055), (.3, .001)], tank, 20) for p, d in NIP.values()]
tank_ += [loft('v', [[(x, y, z) for x, y in ((3.5, 8.34), (4.0, 8.34), (4.0, 8.64), (3.5, 8.64))] for z in (.8, .905)], yellow, 20)] + [crate((3.75, 8.6 - .034 * k, .908), (-.22 if k else -.1, .2), (-.007, .007), (-.003, .003), ink, .001) for k in range(7)]
tank_ += [crate((4.14, y, .84), (-.05, .05), (-.008, .008), (-.02, .025), ink, .002) for y in (8.66, 8.52)] + [crate((4.14, 8.0, .92), (-.06, .06), (-.008, .008), (-.03, .0), ink, .002)]
join('brake_fluid_tank', tank_)
cap_ = [upright(CAP[0], CAP[2], [(8.84, .29), (8.84, .33), (9.02, .33), (9.06, .3), (9.06, .17), (9.05, .16), (9.05, .15), (9.13, .145), (9.15, .12), (9.15, .001)], soot, 48)] + [pipe([(CAP[0] + .33 * math.cos(a), 8.86, CAP[2] + .33 * math.sin(a)), (CAP[0] + .33 * math.cos(a), 9.01, CAP[2] + .33 * math.sin(a))], .017, soot, 6) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)]
join('brake_fluid_cap', cap_)

NUTS = [V((5.04, 8.4, -.56)), V((5.94, 8.4, .2))]                                  # the two nuts of the strut's upper mount that also hold the bracket
edge = [(4.0, -.78), (4.42, -.74), (4.78, -.78), (5.2, -.82), (5.18, -.42), (5.16, -.2), (5.24, .0), (5.42, .22), (5.66, .3), (5.86, .3), (6.06, .12), (6.2, .3), (6.1, .5), (5.6, .56), (5.1, .5), (4.72, .34), (4.6, .05), (4.56, -.3), (4.4, -.5), (4.0, -.52)]
carrier = [slab([(x, 8.42, z) for x, z in edge][::-1], .05, black, .09, .01), loft('v', [[(x, y, z) for x, y in ((4.0, 8.37), (4.3, 8.37), (4.3, 8.48), (4.0, 8.48))] for z in (-.79, -.76)], black, 20)]
carrier += [slab([(x, 7.66, z) for x, z in ((2.96, -.14), (4.52, -.18), (4.56, .76), (4.4, .98), (2.98, 1.03))][::-1], .045, black, .12, .01), loft('v', [[(4.52 + w, y, z) for z, y in ((-.15, 7.62), (.72, 7.62), (.68, 7.86), (.2, 8.1), (.16, 8.4), (-.15, 8.4))] for w in (0, .045)], black, 20), loft('v', [[(x, y, 1.0 + w) for x, y in ((3.0, 7.62), (4.36, 7.62), (4.3, 7.76), (3.0, 7.8))] for w in (-.02, .02)], black, 20)]
arm = [V((2.3, 8.4, .1)), V((2.4, 8.4, .3)), V((2.55, 8.37, .52)), V((2.74, 8.3, .76)), V((2.88, 8.18, .94)), V((2.96, 8.0, 1.01)), V((2.98, 7.7, 1.01))]
carrier += [loft('v', [[tuple(p + unit((1, 0, -.5)) * w + V((0, h, 0))) for w, h in ((-.15, -.02), (.15, -.02), (.15, .03), (.12, .0), (-.12, .0), (-.15, .03))] for p in arm], black, 30)]
carrier += [lathe((4.14, 8.42, -.65), (0, 1, 0), [(-.01, .001), (-.01, .05), (.01, .05), (.01, .001)], steel, 6), lathe((2.34, 8.4, .22), (0, 1, 0), [(-.01, .001), (-.01, .05), (.012, .05), (.012, .001)], steel, 6), bolt((2.74, 8.35, .72), .05, black), bolt((4.53, 8.45, .01), .05, black)]
join('reservoir_bracket', carrier)
join('reservoir_bracket_nuts', [q for p in NUTS for q in (lathe(p + (0, .02, 0), (0, 1, 0), [(0, .05), (0, .15), (.03, .15), (.05, .1), (.16, .1), (.17, .08), (.17, .05)], zinc, 6), lathe(p, (0, 1, 0), [(0, .001), (0, .05), (.26, .05), (.28, .03), (.28, .001)], zinc, 14))])
# the plug of the switch that tells when the fluid is low
S = V((5.1, 8.54, .4))
join('reservoir_switch_connector', [loft('v', [[tuple(S + unit((.55, -.15, .5)) * d + unit((.6, 0, -.6)) * a + V((0, b, 0))) for a, b in box((-h, h), (-h * .8, h * .8), .02).points] for d, h in ((-.2, .07), (.0, .075), (.0, .095), (.2, .095), (.2, .07), (.26, .06))], gray, 25), run([(4.4, 8.5, .1), (4.56, 8.6, .12), (4.82, 8.58, .18), S + unit((-.55, .15, -.5)) * .18], .035, soot, 10), run([S + unit((.55, -.15, .5)) * .22, (5.5, 8.5, .66), (5.8, 8.48, .7), (6.08, 8.46, .7), (6.3, 8.42, .64)], .06, soot, 12)])

(p, d), (q, e) = INLET['one'], NIP['one']
first = [p + unit(d) * .16, p + unit(d) * .5, V((4.3, 7.86, -1.05)), V((4.4, 7.98, -.55)), V((4.38, 7.95, -.3)), q + unit(e) * .06]
join('reservoir_hose_1', [run(first, .1, rubber, 18)] + hose_clip(p + unit(d) * .28, d, .1) + hose_clip(q + unit(e) * .17, e, .1))
(p, d), (q, e) = INLET['two'], NIP['two']
second = [p + unit(d) * .16, p + unit(d) * .42, V((4.13, 7.88, -.86)), V((4.0, 8.0, -.64)), V((3.7, 8.06, -.58)), V((3.35, 8.1, -.56)), V((2.95, 8.14, -.36)), V((2.66, 8.16, -.1)), V((2.54, 8.06, .12)), V((2.56, 7.94, .32)), q + unit(e) * .06]
sock = curve([V((4.0, 8.0, -.64)), V((3.7, 8.06, -.58)), V((3.35, 8.1, -.56))], .1)
join('reservoir_hose_2', [run(second, .1, rubber, 18), pipe(sock, .117, sleeve, 18)] + hose_clip(p + unit(d) * .28, d, .1) + hose_clip(q + unit(e) * .17, e, .1))

# ---- the pump with its motor and the accumulator, on rubber below the unit
P = V((2.98, 5.78, -1.3))                                                          # the middle of the pump's block
MOTOR, STORE = P + (.3, .0, .34), P + (.3, -.02, -.52)                             # where the motor and the accumulator meet it


def pump(x, y, z):
    core = smax(box((P[0] - .24, P[0] + .22), (P[1] - .36, P[1] + .3), .07)(x, y), np.abs(z - P[2] - .02) - .74, .06)
    flange = smax(np.hypot(y - MOTOR[1], z - MOTOR[2]) - .43, np.abs(x - P[0] - .24) - .08, .03)
    neck = smax(np.hypot(y - STORE[1], z - STORE[2]) - .3, np.abs(x - P[0] - .26) - .1, .03)
    spigot = smax(np.hypot(x - P[0], z - P[2] - .6) - .11, np.abs(y - P[1] - .35) - .13, .03)
    outlet = smax(np.hypot(x - P[0] + .2, z - P[2] - .2) - .1, np.abs(y - P[1] - .33) - .1, .03)
    eye = smax(smin(np.hypot(x - P[0] + .05, y - P[1] + .4) - .13, box((P[0] - .2, P[0] + .1), (P[1] - .4, P[1]), .05)(x, y), .05), np.abs(z - P[2] - .72) - .07, .03)
    cut_ = np.sqrt((x - P[0] + .26) ** 2 + (y - P[1] - .05) ** 2 + (z - P[2] + .3) ** 2) - .14
    return smax(smin(smin(smin(core, flange, .05), smin(neck, spigot, .05), .05), smin(outlet, eye, .05), .05), -cut_, .05)


HOSE_IN, TUBE_OUT = P + (0, .48, .6), P + (-.2, .43, .2)
units = [sculpt('v', pump, (P[0] - .32, P[0] + .42), (P[1] - .6, P[1] + .52), (P[2] - .8, P[2] + .86), alloy, .03, .45)]
units += [lathe(MOTOR, (1, 0, 0), [(0, .001), (0, .38), (.06, .4), (.95, .4), (1.02, .37), (1.06, .3), (1.07, .16), (1.1, .15), (1.12, .1), (1.12, .001)], shell, 48), lathe(HOSE_IN, (0, 1, 0), [(-.05, .001), (-.05, .07), (.26, .07), (.28, .055), (.28, .001)], steel, 20), lathe(P + (-.24, -.02, .34), (-1, 0, 0), [(0, .001), (0, .17), (.05, .17), (.06, .14), (.03, .1), (.03, .001)], alloy, 24)]
units += [lathe(P + (-.24, y, z), (-1, 0, 0), [(0, .001), (0, .07), (.04, .07), (.045, .05), (.045, .001)], steel, 14) for y, z in ((.18, .0), (-.2, -.05), (.16, -.55), (-.18, .62))]
units += [bolt(MOTOR + (.06, .47 * math.sin(a), .47 * math.cos(a)), .05, steel, (1, 0, 0)) for a in (.8, 2.5, 4.0)]
units += [crate(MOTOR + (.22, .4, s * .17 - .02), (-.16, .2), (-.06, .16), (-.12, .12), soot, .03) for s in (1, -1)]
units += [pipe([V((x0, c[1], c[2])), V((x1, c[1], c[2]))], .045, steel, 12) for c, x0, x1 in ((MOTOR, 4.2, 4.72), (STORE, 4.2, 4.72))]
join('brake_booster_pump', units)
join('brake_accumulator', [lathe(STORE, (1, 0, 0), [(.0, .001), (0, .2), (.1, .22), (.16, .36), (.22, .385), (1.02, .385), (1.08, .35), (1.11, .25), (1.12, .001)], black, 48), loft('v', [[tuple(STORE + (x, .389 * math.sin(a), .389 * math.cos(a))) for x in (.45, .85)] + [tuple(STORE + (x, .38 * math.sin(a), .38 * math.cos(a))) for x in (.85, .45)] for a in np.radians(np.linspace(35, 110, 12))], yellow, 40)])
join('brake_pump_connectors', [q for s in (1, -1) for q in (crate(MOTOR + (.3, .5, s * .17 - .02), (-.1, .3), (-.08, .1), (-.1, .1), gray, .025), run([MOTOR + (.58, .5, s * .17 - .02), MOTOR + (.8, .52, s * .1), MOTOR + (1.0, .5, .02), MOTOR + (1.16, .44, .06), (4.68, 6.16, -1.1)], .045, soot, 10))])
# what carries it: a tray with two rubber bushings at the left end and a pin at the right, bolted to the front wall
T = P[1] - .6
bracket = [slab([(x, T + .06, z) for x, z in ((2.62, -.4), (3.1, -.36), (3.6, -.44), (4.52, -.5), (4.58, -1.5), (4.52, -2.3), (3.4, -2.34), (2.7, -2.28), (2.56, -1.5))][::-1], .05, black, .14, .012)]
bracket += [loft('v', [[(4.54 + w, y, z) for z, y in outline([(c[2] - .3, T), (c[2] + .3, T), (c[2] + .22, c[1] + .05), (c[2] + .1, c[1] + .2), (c[2] - .1, c[1] + .2), (c[2] - .22, c[1] + .05)], 2).points] for w in (0, .05)], black, 30) for c in (MOTOR, STORE)]
bracket += [loft('v', [[(x, y, -.44 + w) for x, y in ((2.66, T), (3.12, T), (3.06, P[1] - .24), (2.8, P[1] - .24))] for w in (.0, .05)], black, 20), pipe([(P[0] - .05, P[1] - .4, -.64), (P[0] - .05, P[1] - .4, -.36)], .05, steel, 12)]
bracket += [slab([(x, T + .06, z) for x, z in ((a - .22, -2.2), (a + .22, -2.2), (a + .2, -3.78), (a - .2, -3.78))][::-1], .05, black, .03, .01) for a in (2.9, 4.2)]
bracket += [loft('v', [[(x, y, -3.78 + w) for x, y in outline([(a - .3, T - h), (a + .3, T - h), (a + .26, T + .34), (a - .26, T + .34)], 2).points] for w in (-.02, .03)], black, 30) for a, h in ((2.9, .5), (4.2, .04))]
join('brake_pump_bracket', bracket)
join('brake_pump_bracket_nuts', [bolt(p, .1, zinc, (0, 0, 1)) for p in ((2.78, T - .28, -3.74), (3.04, T - .05, -3.74), (4.2, T + .2, -3.74))])
join('brake_pump_cushions', [q for c in (MOTOR, STORE) for q in [lathe((4.42, c[1], c[2]), (1, 0, 0), [(0, .05), (0, .16), (.1, .17), (.11, .13), (.18, .13), (.19, .17), (.28, .16), (.28, .05)], rubber, 24)] + [crate((4.56, c[1] + .165 * math.sin(a), c[2] + .165 * math.cos(a)), (.06, .14), (-.02, .02), (-.02, .02), rubber, .005) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]] + [lathe((x, T + .06, z), (0, 1, 0), [(0, .001), (0, .14), (.08, .12), (.1, .08), (.1, .001)], rubber, 20) for x, z in ((3.3, MOTOR[2]), (3.5, STORE[2]))])
join('brake_pump_nuts', [lathe((4.7, c[1], c[2]), (1, 0, 0), [(0, .04), (0, .1), (.02, .1), (.025, .075), (.1, .075), (.11, .06), (.11, .04)], zinc, 6) for c in (MOTOR, STORE)])
# the stay from the pump's tray up to the side of the engine bay
stay = [V((3.7, T + .06, -.42)), V((3.7, P[1] - .05, -.36)), V((3.72, 5.94, -.3)), V((4.1, 5.98, -.22)), V((4.6, 5.98, -.14)), V((5.1, 5.98, -.12))]
blade = [loft('v', [[(p[0] + a, p[1], p[2] + b) for a, b in ((-w, -.02), (w, -.02), (w, .02), (-w, .02))] for p, w in zip(stay[:3], (.12, .1, .11))], black, 30)]
blade += [loft('v', [[(p[0], p[1] + h, p[2] + w) for w, h in ((-.11, -.02), (.11, -.02), (.11, .02), (-.11, .02))] for p in stay[2:]], black, 30)]
blade += [loft('v', [[(5.1 + w, y, z) for z, y in outline([(-.28, 6.0), (.04, 6.0), (.02, 5.66), (-.26, 5.66)], 2).points] for w in (0, .045)], black, 30)]
join('brake_pump_stay', blade)
join('brake_pump_stay_nuts', [bolt((3.7, T + .24, -.37), .09, zinc, (0, 0, 1)), bolt((5.1, 5.82, -.12), .09, zinc, (-1, 0, 0))])
# the hose from the reservoir to the pump, and the line from the pump up to the unit
(q, e) = NIP['pump']
down = [q + unit(e) * .06, V((3.5, 7.2, .2)), V((3.42, 6.92, .02)), V((3.2, 6.74, -.28)), V((3.02, 6.7, -.56)), HOSE_IN + (0, .26, .0), HOSE_IN + (0, .04, 0)]
join('brake_actuator_hose', [run(down, .1, rubber, 18)] + hose_clip(q + unit(e) * .17, e, .1) + hose_clip(HOSE_IN + (0, .12, 0), (0, 1, 0), .1))

# ---- the lines
LOOP = {'fl': (4.5, 7.5), 'rr': (4.42, 7.16), 'pump': (4.36, 6.84), 'rl': (4.42, 6.56)}


def lead(k):
    """The start of a line: out of its port to the front, and round to the left."""
    p, (x, y) = PORTS[k], LOOP[k]
    return [p + (0, 0, .12), p + (0, 0, .24), V((p[0] + .08, p[1] - .02, p[2] + .36)), V((x - .1, y, p[2] + .4)), V((x + .02, y, p[2] + .26))]


front = [nut(PORTS['fl'], (0, 0, 1)), run(lead('fl') + [V((4.54, 7.1, -.5)), V((4.5, 6.7, -.62)), V((4.5, 6.36, -.9)), V((4.75, 6.2, -1.25)), V((5.06, 6.12, -1.38)), V((5.3, 6.06, -1.36)), V((5.6, 6.02, -1.3)), V((5.82, 5.94, -1.27)), V((5.86, 5.78, -1.25))]), nut((5.86, 5.72, -1.25), (0, 1, 0)), lathe((5.12, 6.1, -1.38), (1, -.2, 0), [(0, .001), (0, .1), (.05, .12), (.07, .08), (.1, .08), (.12, .11), (.16, .09), (.16, .001)], rubber, 20)]
join('brake_line_front_left', front)
HIGH = [PORTS['fr'] - (.12, 0, 0), (3.08, 7.56, -.56), (2.96, 7.78, -.54), (2.88, 8.04, -.66), (2.7, 8.12, -1.15), (2.6, 8.14, -1.7), (2.5, 8.2, -2.5), (2.3, 8.28, -3.4), (1.99, 8.3, -3.68), (1.2, 8.2, -3.7), (.55, 8.11, -3.7), (.0, 8.02, -3.7), (-.24, 7.8, -3.7), (-.34, 7.4, -3.7), (-.5, 7.24, -3.7), (-.89, 7.48, -3.7), (-1.54, 7.79, -3.7), (-2.14, 7.33, -3.7), (-2.6, 7.28, -3.7), (-3.4, 7.1, -3.7), (-4.3, 6.9, -3.68), (-4.85, 6.7, -3.4), (-5.02, 6.5, -2.6), (-5.05, 6.34, -1.8), (-5.08, 6.12, -1.38), (-5.3, 6.06, -1.36), (-5.6, 6.02, -1.3), (-5.82, 5.94, -1.27), (-5.86, 5.78, -1.25)]
join('brake_line_front_right', [nut(PORTS['fr'], (-1, 0, 0)), run(HIGH), nut((-5.86, 5.72, -1.25), (0, 1, 0)), ring((2.85, 8.07, -.74), LINE, (-.2, .2, -.6), yellow, .03, .008, 16), lathe((-5.12, 6.1, -1.38), (-1, -.2, 0), [(0, .001), (0, .1), (.05, .12), (.07, .08), (.1, .08), (.12, .11), (.16, .09), (.16, .001)], rubber, 20)])
join('brake_line_pump', [nut(PORTS['pump'], (0, 0, 1)), run(lead('pump') + [V((4.36, 6.56, -.3)), V((4.2, 6.32, -.42)), V((3.8, 6.25, -.44)), V((3.2, 6.25, -.42)), V((2.82, 6.3, -.5)), V((2.72, 6.5, -.76)), V((2.72, 6.58, -.98)), TUBE_OUT + (-.01, .26, .02), TUBE_OUT + (0, .1, 0)]), nut(TUBE_OUT, (0, 1, 0))])

# the two rear lines: down beside the pump, below the left floor beside the fuel line, and along the front of the tank
JOINT = -6.6                                                                       # where the front and the rear pieces meet
JOIN_X = {'rr': 3.27, 'rl': 3.4}
FORE, AFT = {}, {}
for k, o in (('rr', 0), ('rl', .13)):
    drop = {'rr': [(4.56, 6.95, -.3), (4.6, 6.5, -.42), (4.8, 6.16, -.52), (4.95, 5.85, -.8)], 'rl': [(4.48, 6.25, -.34), (4.62, 5.98, -.36), (4.86, 5.72, -.58), (4.95, 5.58, -1.0)]}[k]
    FORE[k] = lead(k) + [V(q) for q in drop] + [V((4.95, 5.68 - o, -1.4)), V((4.95, 5.68 - o, -3.2)), V((4.6, 5.68 - o, -3.54)), V((4.1, 5.62 - o, -3.6)), V((3.72 + o, 5.2, -3.62)), V((3.62 + o, 4.4, -3.62)), V((3.42 + o, 3.4, -3.72)), V((3.29 + o, 2.75, -4.0)), V((JOIN_X[k], 2.28, -4.6)), V((JOIN_X[k], 2.1, -5.3)), V((JOIN_X[k], 2.07, -6.0)), V((JOIN_X[k], 2.06, JOINT + .16))]
    AFT[k] = [V((JOIN_X[k], 2.06, z)) for z in (JOINT - .16, -7.2, -11, -15)]
AFT['rl'] += [V(q) for q in ((3.4, 2.06, -16.2), (3.85, 2.06, -17.3), (4.9, 2.07, -18.15), (5.46, 2.08, -18.85), (5.62, 2.1, -19.4), (5.66, 2.4, -19.74), (5.66, 3.0, -19.86), (5.62, 3.3, -20.1), (5.42, 3.34, -20.6), (5.36, 3.34, -21.5), (5.34, 3.45, -22.6), (5.2, 3.6, -23.1), (4.9, 3.84, -23.5), (4.6, 4.0, -23.74), (4.5, 3.86, -23.8))]
AFT['rr'] += [V(q) for q in ((3.27, 2.07, -16.2), (3.27, 2.15, -16.9), (3.27, 2.15, -18.2), (3.26, 2.08, -18.8), (3.24, 2.12, -19.3), (3.22, 2.36, -19.43), (3.18, 2.7, -19.46), (3.04, 3.1, -19.54), (2.6, 3.24, -19.56), (1.7, 3.26, -19.56), (.6, 3.26, -19.56), (-1.0, 3.26, -19.56), (-2.4, 3.26, -19.56), (-4.4, 3.24, -19.56), (-5.1, 3.2, -19.62), (-5.46, 3.2, -19.95), (-5.42, 3.28, -20.6), (-5.36, 3.34, -21.5), (-5.34, 3.45, -22.6), (-5.2, 3.6, -23.1), (-4.9, 3.84, -23.5), (-4.6, 4.0, -23.74), (-4.5, 3.86, -23.8))]
for k, name in (('rl', 'rear_left'), ('rr', 'rear_right')):
    end = AFT[k][-1]
    join(f'brake_line_{name}', [nut(PORTS[k], (0, 0, 1)), run(FORE[k]), nut((JOIN_X[k], 2.06, JOINT + .08), (0, 0, 1)), run(AFT[k], LINE, tube_mat, 8, .1), nut((JOIN_X[k], 2.06, JOINT - .08), (0, 0, -1)), nut(end - (0, .14, 0), (0, 1, 0))])
join('brake_line_joints', [lathe((x, 2.06, JOINT - .1), (0, 0, 1), [(0, .001), (0, .075), (.2, .075), (.2, .001)], zinc, 6) for x in JOIN_X.values()] + [crate((3.335, 2.14, JOINT), (-.2, .2), (-.02, .11), (-.07, .07), zinc, .01)])

# ---- what holds the lines
clip = lambda p, w=.14, h=.12, d=.09: [crate(p, (-w, w), (-h, h), (-d, d), gray, .025), crate(p, (-w * .5, w * .5), (-h * 1.25, h * 1.25), (-d * .6, d * .6), gray, .015)]
hold = clip((-.28, 7.62, -3.72), .13, .2) + clip((-2.4, 7.29, -3.72), .16, .12)
hold += [q for z in (-8.2, -11.4, -14.6) for q in (crate((3.335, 2.06, z), (-.17, .17), (-.06, .13), (-.1, .1), gray, .02),)]
hold += [crate((x, 3.28, -19.56), (-.1, .1), (-.07, .13), (-.06, .06), gray, .02) for x in (1.9, -2.0)] + [crate((s * 5.36, 3.36, -21.5), (-.07, .07), (-.08, .1), (-.09, .09), gray, .02) for s in (1, -1)]
join('brake_line_clips', hold)
join('brake_tube_bracket', [loft('v', [[(x, y, -.2 + w) for x, y in outline([(4.2, 6.5), (4.42, 6.46), (4.52, 6.9), (4.5, 7.5), (4.34, 7.6), (4.2, 7.5), (4.28, 7.0)], 2).points] for w in (-.02, .02)], zinc, 30)] + [crate((4.36, y, -.13), (-.08, .08), (-.07, .07), (-.06, .05), gray, .02) for y in (7.48, 7.14, 6.84, 6.56)] + [slab([(x, 7.03, z) for x, z in ((4.2, -.18), (4.34, -.18), (4.34, -.74), (4.2, -.74))][::-1], .04, zinc, .02, .005)])
join('brake_tube_bracket_bolts', [bolt((4.27, 7.03, -.5), .065, zinc), bolt((4.34, 7.32, -.18), .065, zinc, (0, 0, 1))])

# ---- the hoses at the wheels. All of them are built on the left
INSIDE = V((5.86, 5.7, -1.25))                                                     # where the front line ends, at the inner wall of the wheel housing


def banjo(p, d, mat=alloy):
    """The eye at the end of a hose, with its bolt and both gaskets along d."""
    p, d = V(p, float), unit(d)
    return [lathe(p, d, [(-.06, .05), (-.06, .1), (.06, .1), (.06, .05)], mat, 28)], [lathe(p, d, [(-.085, .05), (-.085, .1), (-.065, .1), (-.065, .05)], copper, 28), lathe(p, d, [(.065, .05), (.065, .1), (.085, .1), (.085, .05)], copper, 28), lathe(p, d, [(-.2, .001), (-.2, .05), (.09, .05), (.09, .12), (.12, .12), (.125, .085), (.2, .085), (.21, .07), (.21, .001)], zinc, 6)]


copper = m.material('gasket', (.55, .5, .42), .6, .4)
C = V((6.52, 3.5, 1.12))                                                          # the inlet of the front caliper, as in brakes.py
eye, screw = banjo(C, (-1, 0, 0))
STRUT, KNEE = V((5.83, 4.62, -.52)), V((6.1, 4.1, .46))                            # where the hose is held on the strut, and on the knuckle
loop = hose([INSIDE - (0, .06, 0), INSIDE - (0, .4, .0), V((5.88, 4.72, -1.34)), V((5.89, 4.24, -1.22)), V((5.88, 4.1, -.92)), V((5.85, 4.24, -.62)), STRUT - (0, .1, 0)])
link = [run([STRUT + (0, .06, 0), STRUT + (.0, .16, .1), V((5.84, 4.72, -.1)), V((5.86, 4.5, .32)), V((5.98, 4.24, .44)), KNEE], .04, steel, 12)] + hose([KNEE, V((6.26, 3.94, .6)), V((6.42, 3.79, .84)), V((6.5, 3.68, .99)), C + (0, .09, -.03)])
held = [crate(STRUT, (-.09, .09), (-.12, .1), (-.09, .09), steel, .02), crate(KNEE, (-.08, .08), (-.07, .07), (-.08, .08), steel, .02)]
both('front_brake_hose', loop + link + held + eye)
both('front_hose_bolt', screw)
both('front_hose_bracket', [slab([(5.68, 5.72, -1.44), (6.0, 5.72, -1.38), (6.0, 5.72, -1.1), (5.68, 5.72, -1.06)], .035, black, .05, .006), loft('v', [[(x, y, z) for z, y in ((-1.46, 5.7), (-1.04, 5.7), (-1.1, 5.98), (-1.4, 5.98))] for x in (5.7, 5.735)], black, 20), slab([(5.72, 4.66, -.58), (5.98, 4.66, -.46), (5.98, 4.66, -.34), (5.72, 4.66, -.38)], .035, black, .03, .006)])
both('front_hose_clip', [horseshoe(INSIDE + (0, .03, 0), (0, 1, 0))])
both('front_hose_bracket_bolts', [bolt((5.92, 4.68, -.42), .07, zinc), bolt(KNEE + (.0, .09, -.02), .07, zinc, (-.2, 1, .1))])

# rear: a hose from the body to the axle beam, a line along the beam, and a hose to the caliper
R1, R2, R3 = V((4.5, 3.68, -23.8)), V((4.9, 3.5, -24.72)), V((6.0, 3.48, -26.24))
D = V((6.66, 3.84, -27.91))                                                        # the inlet of the rear caliper, as in brakes.py
both('rear_tube_hose', hose([R1, V((4.49, 3.5, -23.83)), V((4.48, 3.36, -23.95)), V((4.54, 3.32, -24.15)), V((4.72, 3.38, -24.38)), R2 + (-.03, -.02, .14), R2], .052))
both('rear_tube_hose_bracket', [slab([(4.3, 3.72, -23.66), (4.72, 3.72, -23.66), (4.72, 3.72, -23.92), (4.3, 3.72, -23.92)], .035, sheet, .05, .006), loft('v', [[(x, y, -23.68 + w) for x, y in ((4.3, 3.69), (4.72, 3.69), (4.68, 4.15), (4.34, 4.15))] for w in (-.02, .02)], sheet, 20), loft('v', [[(x, y, R2[2] - .02 + w) for x, y in outline([(4.76, 3.36), (5.05, 3.36), (5.12, 3.0), (5.36, 3.0), (5.36, 3.3), (5.12, 3.62), (4.8, 3.64)], 2).points] for w in (-.035, 0)], black, 20)])
both('rear_tube_hose_clip', [horseshoe(R1 + (0, .05, 0), (0, 1, 0))])
arm_line = [R2 + (0, 0, -.16), R2 + (.04, .0, -.28), V((5.12, 3.48, -25.1)), V((5.4, 3.4, -25.3)), V((5.64, 3.34, -25.72)), V((5.86, 3.4, -26.02)), R3 + (-.02, -.01, .16)]
both('rear_axle_brake_line', [nut(R2 + (0, 0, -.06), (0, 0, -1)), run(arm_line), nut(R3 + (0, 0, .06), (-.1, -.05, 1)), crate((5.4, 3.3, -25.3), (-.08, .08), (-.14, .1), (-.06, .06), gray, .02)])
eye, screw = banjo(D, (0, 1, .1))
both('rear_brake_hose', hose([R3, R3 + (.03, .03, -.24), V((6.16, 3.86, -26.86)), V((6.36, 4.2, -27.24)), V((6.52, 4.22, -27.6)), V((6.6, 4.02, -27.8)), D + (-.02, .02, .09)]) + eye)
both('rear_hose_bolt', screw)
both('rear_hose_bracket', [loft('v', [[(x, y, R3[2] + .02 + w) for x, y in outline([(5.84, 3.1), (6.14, 3.1), (6.16, 3.5), (6.1, 3.62), (5.9, 3.62), (5.84, 3.5)], 2).points] for w in (0, .035)], black, 30)])
both('rear_hose_clip', [horseshoe(R3 + (0, 0, .055), (0, 0, 1))])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
        print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=f'{out}/hydraulics.glb', use_selection=True, export_yup=True, export_apply=True)
