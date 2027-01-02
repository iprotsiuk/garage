# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds the fuel system of the 2014 Prius Two: the tank with its straps, heat shield, and pads, the pump with the fuel gauge sender under the rear seat, the filler pipe with its cap, the charcoal canister with its pump and hoses, and the lines to the engine. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/fuel.py OUT_FOLDER

It writes fuel.glb. The floor above the tank is in chassis.py, and the fuel rail and the purge valve are in engine.py. The shapes follow drawings and pictures of the parts, the sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import block, bolt, box, crate, curve, join, lathe, line, loft, outline, pipe, ribbed, ring, sculpt, slab, smax, smin, step

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
shell, pad, black = m.material('tank_plastic', (.022, .022, .025), 0, .4), m.material('pad_gray', (.16, .16, .165), 0, .9), m.material('black_plastic', (.014, .014, .015), 0, .55)
rubber, frame, steel = m.material('rubber', (.02, .02, .021), 0, .7), m.material('frame_black', (.035, .035, .038), .2, .45), m.material('steel', (.52, .52, .53), .5, .34)
green, cream, foil = m.material('valve_green', (.03, .3, .09), 0, .5), m.material('pump_cream', (.66, .63, .53), 0, .5), m.material('heat_shield', (.55, .55, .54), .6, .4)
sheet, line_mat, gray = m.material('floor_paint', (.2, .225, .225), .1, .5), m.material('fuel_line', (.03, .035, .034), .1, .5), m.material('clip_gray', (.2, .2, .205), 0, .6)
red, blue, label = m.material('wire_red', (.45, .02, .02), 0, .5), m.material('wire_blue', (.03, .08, .4), 0, .5), m.material('print', (.8, .8, .78), 0, .5)
tube = lambda points, r, mat, n=14, step=.1: pipe(curve(points, step), r, mat, n)
inside = lambda v, a, b, k=.12: step(v, a - k, a) * (1 - step(v, b, b + k))          # 1 between a and b


def plug(p, d, r, mat=black, tab=gray, long=.34):
    """A quick connector at p for a tube of radius r, pointing along d, with the retainer that locks it."""
    p, d = V(p, float), V(d, float) / np.linalg.norm(d)
    return [lathe(p, d, [(0, .001), (0, r * 1.15), (long * .3, r * 1.2), (long * .34, r * 1.55), (long * .9, r * 1.6), (long, r * 1.45), (long, .001)], mat, 24), ring(p + d * long * .62, r * 1.56, d, tab, long * .17, r * .3, 24)]


def flange_bolt(p, up, r=.1):
    return bolt(p, r, steel, up)


# ---- the tank: a low chamber, and an upper one that also reaches over the exhaust pipe on the right
PUMP = V((3.67, 3.86, -21.35))                                                     # the middle of the pump's plate. The hole in chassis.py is above it
AT = lambda u, v: (-4.2 + 9.25 * u, -19.6 - 3.62 * v)                              # a place on the tank: from its right to its left end, and from its front to its rear
WHOLE = outline([AT(*q) for q in ((.0, .40), (.0, .66), (.07, .92), (.14, 1.0), (.47, 1.0), (.6, .93), (.74, .97), (.84, .93), (.9, .7), (.985, .5), (1.0, .34), (.97, .17), (.88, .03), (.77, .0), (.68, .04), (.62, .09), (.54, .0), (.28, .0), (.13, .16), (.04, .3))], 2)
LOW = outline([(-1.7, -23.1), (-1.95, -22.0), (-1.85, -21.2), (-1.3, -20.45), (-.4, -19.9), (.9, -19.66), (1.9, -19.72), (3.1, -19.75), (4.2, -19.8), (4.9, -20.4), (4.95, -21.5), (4.75, -22.5), (4.1, -23.0), (1.0, -23.16)], 2)
GROOVE = line([AT(.14, .36), AT(.2, .55), AT(.235, .68)])                          # pressed in from above, where the two halves meet
CHANNEL = line([AT(.45, .66), AT(.53, .83), AT(.6, .7), AT(.69, .68), AT(.73, .8), AT(.72, 1.1)])      # the large vent tube lies in it
PADS = [AT(.05, .5), AT(.335, .3), AT(.575, .44)]
VENTS = [AT(.16, .8), AT(.63, .84)]
DEEP = [AT(.27, .55), AT(.64, .2)]                                                 # the two dents that go far up into the bottom


def deck(x, z):
    """The height of the tank's top."""
    y = 3.97 - .8 * (1 - step(-z, 19.75, 20.6)) - .12 * step(-z, 22.5, 23.3)
    y = y - (y - 3.74) * (1 - step(np.hypot(x - PUMP[0], z - PUMP[2]), 1.0, 1.5)) * step(-z, 19.9, 20.4)
    y = y - .34 * np.exp(-(CHANNEL(x, z) / .2) ** 2) - .5 * np.exp(-(GROOVE(x, z) / .22) ** 2)
    for a, b in PADS:
        y = y - .05 * (1 - step(np.maximum(np.abs(x - a), np.abs(z - b)), .33, .38))
    for a, b in VENTS:
        y = y - .07 * (1 - step(np.maximum(np.abs(x - a) * .75, np.abs(z - b)), .24, .29))
    return y - .08 * np.exp(-((x - 1.75) / .1) ** 2) * inside(-z, 20.3, 21.8)


def bottom(x, z, t=0):
    """The height of its low side: flat, with the grooves of the straps, ribs, and dents, which are wider by `t`."""
    y = 1.87 + .12 * np.exp(-((x - 2.22) / .2) ** 4)
    y = y + .05 * np.exp(-((np.hypot(x - 3.6, z + 21.35) - .95) / .07) ** 2) + .05 * np.exp(-((np.hypot(x - 1.15, z + 21.4) - .3) / .06) ** 2)
    y = y + .22 * inside(x, -1.0, 1.7, .2) * (inside(-z, 22.25, 22.5, .1) + inside(-z, 22.75, 22.85, .1))
    for (a, b), h in zip(DEEP, (1.0, .9)):
        y = y + h * (1 - step(np.hypot(x - a, z - b), .1 + 1.3 * t, .5 + 1.3 * t))
    return y


def solid(x, y, z, t=0):
    """The tank's wall, `t` inside its surface."""
    roof = y - deck(x, z) + t
    upper = smax(smax(WHOLE(x, z) + t, roof, .3), 2.86 + .06 * inside(x, -2.35, -2.05) + t - y, .3)
    low = smax(smax(LOW(x, z) + t, roof, .3), bottom(x, z, t) + t - y, .3)
    return smin(upper, low, .2)


def tank(x, y, z):
    o = solid(x, y, z)
    r = np.hypot(x - PUMP[0], z - PUMP[2])
    o = smin(o, smax(np.abs(r - .74) - .12, np.abs(y - 3.72) - .1, .03), .03)      # the collar around the opening
    return smax(smax(o, -solid(x, y, z, .1), .02), -smax(r - .61, 3.4 - y, .02), .02)


NECK = V((AT(.8, .97)[0], 3.42, -23.14))                                           # where the filler hose starts
VALVE, SMALL = V((*AT(.41, .64), 0))[[0, 2, 1]], V((*AT(.365, .82), 0))[[0, 2, 1]]
for p in (VALVE, SMALL):
    p[1] = deck(p[0], p[2])
parts = [sculpt('v', tank, (-4.3, 5.15), (1.8, 4.05), (-23.35, -19.5), shell, .05, .4)]
edge, sides = np.array(WHOLE.points), []
edge = V(curve(list(edge) + [edge[0]], .2))[:-1]
for d, h in ((-.06, .02), (.045, .02), (.045, -.02), (-.06, -.02)):                # the edge where the two halves are welded together
    g = np.stack([WHOLE(edge[:, 0] + .02, edge[:, 1]) - WHOLE(edge[:, 0] - .02, edge[:, 1]), WHOLE(edge[:, 0], edge[:, 1] + .02) - WHOLE(edge[:, 0], edge[:, 1] - .02)], 1)
    sides.append(np.insert(edge + g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9) * d, 1, 3.04 + h, 1))
parts.append(loft('v', [[tuple(q[i]) for q in sides] for i in range(len(edge))], shell, 30, True))
parts += [lathe(VALVE - (0, .04, 0), (0, 1, 0), [(0, .001), (0, .46), (.06, .46), (.08, .4), (.1, .36), (.13, .2), (.13, .001)], green, 40), lathe(SMALL - (0, .04, 0), (0, 1, 0), [(0, .001), (0, .24), (.06, .24), (.08, .16), (.12, .12), (.12, .001)], green, 32)]
parts += [pipe([VALVE + (.1, .05, -.1), VALVE + (.36, .03, -.34)], .1, green, 16), lathe(NECK, (0, .1, -1), [(-.1, .001), (-.1, .34), (.05, .34), (.07, .26), (.3, .25), (.3, .001)], green, 36)]
join('fuel_tank', parts)
join('fuel_tank_cushions', [slab([(a + s * .29, deck(a, b) + .03, b + t * .29) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))], .05, pad, .04, .01) for a, b in PADS] + [slab([(a + s * .3, deck(a, b) + .05, b + t * .2) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))], .07, black, .03, .01) for a, b in VENTS])

# ---- the straps, with a bolt at each end
straps, bolts = [], []
for x, path in ((-2.2, [(2.16, -18.95), (2.15, -19.18), (2.3, -19.35), (2.72, -19.7), (2.8, -19.85), (2.79, -21.5), (2.79, -23.05), (2.95, -23.25), (4.05, -23.44), (4.12, -23.52), (4.12, -23.68)]), (2.22, [(1.98, -18.95), (1.97, -19.2), (1.93, -19.5), (1.91, -19.9), (1.92, -21.3), (1.91, -22.95), (2.02, -23.16), (2.4, -23.24), (4.05, -23.44), (4.12, -23.52), (4.12, -23.68)])):
    p = np.array(path)
    d = np.gradient(p, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True) * .014
    straps.append(loft('v', [[(x - .15, *(a + b)), (x - .11, *(a + b * 2.2)), (x + .11, *(a + b * 2.2)), (x + .15, *(a + b)), (x + .15, *(a - b)), (x - .15, *(a - b))] for a, b in zip(p, n)], frame, 30))
    bolts += [flange_bolt((x, y - .03, z), (0, -1, 0), .12) for y, z in (path[0], path[-1])]
    bolts += [pipe([(x, y - .02, z), (x, y + .14, z)], .05, steel, 10) for y, z in (path[0], path[-1])]
join('fuel_tank_straps', straps)
join('fuel_tank_strap_bolts', bolts)

# ---- the heat shield between the exhaust pipe and the tank: a strip of sheet metal along the pipe
EXHAUST = curve([(-.85, 2.15, -19.5), (-1.25, 2.15, -19.72), (-2.0, 2.15, -20.2), (-2.8, 2.18, -20.7), (-3.65, 2.25, -21.3), (-4.25, 2.4, -21.9), (-4.4, 2.68, -22.45)], .1)      # as in chassis.py
rows = []
for i, c in enumerate(EXHAUST[1:-1], 1):
    d = EXHAUST[i + 1] - EXHAUST[i - 1]
    d = V((d[0], 0, d[2])) / np.hypot(d[0], d[2])
    side = V((-d[2], 0, d[0]))                                                     # toward the front right of the pipe
    w = .55 + .18 * math.sin(math.pi * i / len(EXHAUST)) ** 2
    lift = .035 * math.cos(i * 1.1)
    rows.append([tuple(c + side * a + (0, h + (lift if abs(a) < .3 else 0), 0)) for a, h in ((w * .62, .3), (w * .5, .38), (.2, .42), (-.2, .42), (-w * .62, .34), (-w * .9, .12), (-w, -.02), (-w * 1.25, -.04))])
k, n = len(rows[0]), len(rows)
shield = m.add('v', [m.at(*q) for r in rows for q in r], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], foil)
with bpy.context.temp_override(active_object=shield, object=shield, selected_objects=[shield], selected_editable_objects=[shield]):
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
ears = [(-1.2, 2.53, -19.7), (-2.45, 2.56, -20.42), (-3.95, 2.72, -21.58)]
up = [(-1.2, 2.88, -19.7), (-2.45, 2.84, -20.42), (-3.95, 2.86, -21.58)]
join('fuel_tank_protector', [shield] + [lathe(p, (0, 1, 0), [(-.01, .001), (-.01, .16), (.03, .16), (.03, .001)], foil, 20) for p in ears])
join('fuel_tank_protector_bolts', [flange_bolt(V(p) - (0, .02, 0), (0, -1, 0), .09) for p in ears] + [pipe([p, q], .045, steel, 10) for p, q in zip(ears, up)])

# ---- the pump: a plate on the tank, and below it the cup that stays full, with the filter, the pump, the pressure regulator, and the sender
at = lambda x, y, z: tuple(PUMP + (x, y, z))
turn = lambda a, r, y=0: at(r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a)))
plate = [lathe(PUMP, (0, 1, 0), [(-.05, .001), (-.05, .6), (-.03, .63), (.0, .63), (.02, .61), (.02, .001)], cream, 72)]
plate += [slab([turn(a - 5, .6, .02), turn(a + 5, .6, .02), turn(a + 5, .7, .02), turn(a - 5, .7, .02)][::-1], .05, cream, .01, .01) for a in (80, 260)]
plate += [lathe(at(.16, 0, -.28), (0, 1, 0), [(0, .09), (.03, .09), (.04, .001)], cream, 24), slab([at(-.42, .028, .05), at(-.24, .028, .05), at(-.24, .028, -.2), at(-.42, .028, -.2)], .01, label, .01, .002)]
SOCKET, JOINT = V(at(.36, 0, -.2)), V(at(.34, 0, .24))                             # the connector, and the place where the fuel comes out
plate += [loft('v', [[tuple(SOCKET + (p, h, q)) for p, q in box((-.14, .14), (-.12, .12), .05).points] for h in (0, .13)], cream), lathe(JOINT, (0, 1, 0), [(0, .13), (.06, .12), (.06, .1), (.11, .1), (.11, .001)], cream, 28)]
guide = sculpt('v', lambda x, y, z: smax(smax(np.abs(np.hypot(x - PUMP[0], z - PUMP[2]) - .53) - .025, np.abs(y - PUMP[1] + .6) - .56, .02), PUMP[2] - .06 - z, .02), (PUMP[0] - .6, PUMP[0] + .6), (PUMP[1] - 1.2, PUMP[1]), (PUMP[2] - .1, PUMP[2] + .6), cream, .03, .4)
cup = lathe(PUMP, (0, 1, 0), [(-1.78, .001), (-1.78, .44), (-1.75, .48), (-.92, .5), (-.92, .465), (-1.7, .45), (-1.72, .001)], cream, 64)
plate += [guide] + [pipe([at(p + .035 * math.cos(t), -.06 - .9 * t / (28 * math.pi), .42 + .035 * math.sin(t)) for t in np.linspace(0, 28 * math.pi, 300)], .009, steel, 5) for p in (-.16, .2)] + [pipe([at(p, -.05, .42), at(p, -1.05, .42)], .016, steel, 8) for p in (-.16, .2)]
plate += [crate(at(0, -.2 - i * .09, -.46), (-.12, .12), (-.02, .02), (-.03, .04), cream, .01) for i in range(9)] + [crate(at(0, -.48, -.41), (-.09, .09), (-.5, .46), (-.02, .03), cream, .01)]
join('fuel_pump_plate', plate)
hooks = [crate(turn(a, .5, -.95), (-.05, .05), (-.22, .1), (-.05, .05), gray, .015) for a in (20, 140, 260)]
join('fuel_sub_tank', [cup] + hooks + [pipe([at(-.1, -1.62, -.5), at(-.3, -1.62, -.56)], .05, cream, 12)])
F = V(at(-.06, 0, -.04))
join('fuel_filter', [lathe(F, (0, 1, 0), [(-1.3, .001), (-1.3, .12), (-1.24, .3), (-1.2, .34), (-.72, .35), (-.7, .37), (-.6, .37), (-.56, .34), (-.54, .001)], cream, 48), pipe([F + (.1, -.54, .1), F + (.1, -.49, .1)], .04, cream, 14), pipe([F + (-.12, -.54, .08), F + (-.12, -.49, .08)], .04, cream, 14),
                     slab([tuple(F + q) for q in ((-.36, -.47, .05), (.36, -.47, .05), (.36, -.47, -.1), (-.36, -.47, -.1))], .05, gray, .05, .01)] + [crate(F + (s * .38, -.62, -.02), (-.03, .03), (-.16, .14), (-.07, .07), gray, .01) for s in (1, -1)] +
     [ribbed([F + (-.3, -1.16, .1), F + (-.39, -1.0, .06), F + (-.4, -.6, .04), F + (-.34, -.3, .08), F + (-.1, -.17, .2), JOINT - (.06, .14, 0), JOINT - (0, .05, 0)], .05, black, .05, .01, 12)])
join('fuel_pressure_regulator', [lathe(F + (-.3, -1.16, .1), (0, -1, 0), [(-.04, .001), (-.04, .04), (.04, .045), (.05, .085), (.1, .085), (.11, .06), (.2, .05), (.2, .001)], steel, 24)])
join('fuel_pump', [lathe(F + (.1, 0, 0), (0, 1, 0), [(-1.68, .001), (-1.68, .15), (-1.64, .17), (-1.32, .17), (-1.3, .001)], steel, 36), slab([tuple(F + q) for q in ((-.28, -1.66, .22), (.3, -1.66, .22), (.3, -1.66, -.2), (-.16, -1.66, -.24))], .05, black, .06, .015), tube([F + (.24, -1.6, .1), F + (.36, -1.4, .16), F + (.4, -1.2, .1)], .025, black, 8)])
S = V(at(-.47, -1.2, .22))                                                         # the sender sits at the side of the cup, and its float hangs beside it
arm = [S + (-.1, -.03, .0), S + (-.13, -.03, .16), S + (-.2, .0, .5), S + (-.3, .08, .9), S + (-.3, .08, 1.0)]
join('fuel_sender', [crate(S, (-.07, .05), (-.24, .2), (-.12, .12), cream, .02), lathe(S + (-.07, -.03, 0), (-1, 0, 0), [(0, .09), (.03, .09), (.04, .05), (.04, .001)], black, 24), pipe(arm, .012, steel, 8), crate(arm[-1], (-.13, .13), (-.1, .1), (-.16, .2), black, .03)])
join('fuel_pump_wires', [tube([at(x, -.05, z), at(x + .02, -.3, z - .06), at(x - .1, -.45, z - .1), *q], .012, c, 6) for x, z, c, q in ((.3, -.16, red, [F + (.2, -.5, -.12)]), (.34, -.2, blue, [F + (.22, -.5, -.16)]), (.38, -.16, black, [at(.3, -.6, .36), at(-.1, -.72, .46), S + (.0, .2, .03)]), (.4, -.22, blue, [at(.33, -.62, .38), at(-.1, -.75, .48), S + (.0, .2, -.03)]))])
join('fuel_pump_gasket', [ring(PUMP + (0, -.035, 0), .625, (0, 1, 0), rubber, .03, .03, 72)])
lugs = [slab([turn(a - 7, .8, .06), turn(a + 7, .8, .06), turn(a + 6, .9, .06), turn(a - 6, .9, .06)][::-1], .08, black, .02, .015) for a in range(15, 375, 45)]
join('fuel_pump_retainer', [lathe(PUMP, (0, 1, 0), [(-.05, .87), (.04, .87), (.06, .85), (.075, .72), (.075, .58), (.03, .58), (.02, .66), (-.05, .68), (-.05, .87)], black, 96)] + lugs + [slab([turn(a - 4, .6, .1), turn(a + 4, .6, .1), turn(a + 3, .84, .09), turn(a - 3, .84, .09)][::-1], .05, black, .01, .01) for a in range(0, 360, 30)])

# ---- the cover of the service hole in the floor, and the wire that goes through it
LID = V((PUMP[0], 4.162, PUMP[2]))


def lid(x, z):
    """The height of the cover."""
    r = np.hypot(x - LID[0], z - LID[2])
    return 4.17 + .1 * (1 - step(r, .78, .93)) + .015 * np.exp(-((r - .5) / .05) ** 2) - .03 * (1 - step(np.hypot(x - LID[0] - .3, z - LID[2] + .2), .16, .2))


g = [(r, a) for r in np.linspace(.0, 1.12, 29) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
top = [(LID[0] + max(r, .001) * math.cos(a), LID[2] + max(r, .001) * math.sin(a)) for r, a in g]
top = m.add('v', [m.at(x, float(lid(x, z)), z) for x, z in top], [(i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j) for i in range(28) for j in range(64)], sheet)
with bpy.context.temp_override(active_object=top, object=top, selected_objects=[top], selected_editable_objects=[top]):
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
GROM = LID + (.3, .09, -.2)
join('fuel_service_cover', [top, ring(LID + (0, .004, 0), 1.06, (0, 1, 0), black, .008, .05, 64)])
join('fuel_pump_connector', [lathe(GROM, (0, 1, 0), [(-.05, .001), (-.05, .17), (.01, .19), (.03, .1), (.04, .001)], rubber, 28), crate(SOCKET, (-.12, .12), (.08, .24), (-.1, .1), black, .03), tube([SOCKET + (0, .2, 0), SOCKET + (-.03, .3, .0), GROM], .045, black, 10), tube([GROM, GROM + (.1, .02, -.05), GROM + (.5, -.03, -.1), GROM + (.9, -.07, -.1), (5.35, 4.185, -21.7)], .028, black, 10)])

# ---- the tube from the pump to the line below the floor
LINE_END = V((5.3, 3.3, -19.95))
main = [JOINT + (.0, .17, .0), JOINT + (.16, .17, .05), (4.5, 4.04, -20.95), (4.95, 3.95, -20.75), (5.22, 3.78, -20.48), (5.3, 3.58, -20.25)]
join('fuel_main_tube', [lathe(JOINT, (0, 1, 0), [(.06, .001), (.06, .08), (.1, .085), (.22, .085), (.25, .06), (.25, .001)], black, 24), tube(main, .045, line_mat, 12)] + plug(main[-1], LINE_END - V(main[-1]), .05, black, gray, .36))
join('fuel_tube_joint_clip', [slab([tuple(JOINT + q) for q in ((-.16, .15, .13), (.2, .15, .13), (.2, .15, -.13), (-.16, .15, -.13))], .025, gray, .04, .008)])

# ---- the filler pipe behind the left rear wheel, with the filter box of the canister's air around its upper end
MOUTH = V((7.5, 8.55, -29.1))
DOWN = V((-.86, -.42, -.1)) / np.linalg.norm((-.86, -.42, -.1))
FILL = [MOUTH + DOWN * .9, MOUTH + DOWN * 1.2, (6.3, 7.5, -29.4), (6.2, 6.6, -29.95), (6.05, 5.6, -30.38), (5.87, 4.78, -30.44), (5.6, 4.34, -30.5), (5.2, 4.14, -30.2), (4.98, 4.08, -29.7), (4.75, 4.02, -28.7), (4.32, 3.98, -27.55), (4.12, 3.92, -26.6), (4.02, 3.86, -25.6), (3.98, 3.84, -25.1)]
MEET = V(FILL[-1])
mouth = [lathe(MOUTH, DOWN, [(.02, .25), (-.02, .29), (.0, .33), (.3, .33), (.34, .3), (.34, .27), (.1, .26), (.06, .25), (.02, .25)], black, 48), lathe(MOUTH, DOWN, [(.3, .28), (.32, .44), (.38, .46), (.95, .46), (1.0, .42), (1.02, .24), (1.02, .001), (.4, .001)], black, 48)]
mouth += [tube(FILL, .15, black, 20, .15)]
AIR = [V(FILL[0]) + (.06, -.2, -.26), (6.5, 7.45, -29.68), (6.42, 6.6, -30.2), (6.3, 5.6, -30.5), (6.12, 4.75, -30.52), (5.86, 4.3, -30.6), (5.5, 4.0, -30.54), (5.05, 3.85, -30.2), (4.62, 3.9, -29.5), (4.44, 4.08, -28.6), (4.06, 4.2, -27.5), (4.0, 4.27, -26.5), (3.85, 4.28, -25.7)]
SNIFF = [V(FILL[0]) + (.06, .22, -.22), (6.52, 7.66, -29.6), (6.58, 6.6, -30.1), (6.47, 5.6, -30.4), (6.29, 4.75, -30.45), (5.98, 4.16, -30.64), (5.55, 3.85, -30.62), (5.02, 3.7, -30.2), (4.56, 3.74, -29.45), (4.39, 3.9, -28.55), (3.94, 4.04, -27.4), (3.82, 4.1, -26.5), (3.72, 4.1, -25.7), (3.62, 4.03, -25.0)]
mouth += [tube(AIR, .08, black, 12, .15), tube(SNIFF, .045, black, 10, .15)]
mouth += [crate((6.3, 5.9, -30.28), (-.44, .28), (-.03, .03), (-.3, .2), green, .02), block((4.15, 4.8), (3.76, 4.2), (-28.66, -28.58), green, .02)]
join('fuel_filler_pipe', mouth)
CAP = lambda profile, mat=black: lathe(MOUTH, -DOWN, profile, mat, 48)
join('fuel_cap', [CAP([(-.2, .001), (-.2, .2), (-.02, .22), (.0, .34), (.05, .37), (.12, .37), (.15, .34), (.15, .001)])] + [slab([tuple(MOUTH - DOWN * .24 + V((0, 0, 1)) * a + np.cross(DOWN, (0, 0, 1)) * b) for a, b in ((-.3, .05), (.3, .05), (.3, -.05), (-.3, -.05))], .1, black, .03, .02)] +
     [tube([MOUTH - DOWN * .08 + (0, -.36, 0), MOUTH + (.0, -.5, .1), MOUTH + (-.1, -.5, .28), MOUTH + (-.25, -.42, .3), MOUTH + DOWN * .32 + (0, -.3, .12)], .022, black, 8)])
# the hose from the pipe to the tank, pushed onto the pipe and locked with a retainer
hose = [NECK + (0, .02, -.26), NECK + (.04, .1, -.55), (3.5, 3.72, -23.95), (3.85, 3.83, -24.35), (3.98, 3.84, -24.75), MEET]
join('fuel_filler_hose', [tube(hose, .215, rubber, 24), ring(MEET + (0, 0, .1), .215, (0, 0, 1), black, .1, .05, 32), crate(MEET + (0, -.27, .1), (-.14, .14), (-.05, .05), (-.09, .09), gray, .02), ring(NECK + (0, .01, -.2), .24, (0, .1, -1), steel, .05, .015, 32)])

# ---- the charcoal canister above the rear axle: two chambers side by side, and the leak detection pump on the end of its own filter
CAN = V((0, 3.88, 0))
X0, X1 = -.55, 2.45
body = outline([(3.5, -24.28), (3.5, -25.3), (3.3, -25.42), (3.3, -26.0), (4.28, -26.0), (4.28, -25.42), (4.38, -25.3), (4.38, -24.28)], 3, .12)      # up, and along the car


def canister(x, y, z):
    o = smax(body(y, z), np.abs(x - (X0 + X1) / 2) - (X1 - X0) / 2, .1)
    for w in (-24.55, -25.05, -25.7):                                              # the ribs along it
        o = o - .025 * np.exp(-((z - w) / .035) ** 2) * inside(x, X0 + .3, X1 - .25, .1)
    o = smax(o, -smax(np.abs(z + 25.36) - .045, 2.1 - x, .03), .04)                 # the gaps between the three domes at the left end
    return smin(o, smax(body(y, z) - .06, np.abs(x - X0 - .03) - .05, .03), .02)


can = [sculpt('v', canister, (X0 - .1, X1 + .1), (3.15, 4.5), (-26.1, -24.15), black, .035, .3)]
VENT, PURGE, FAR = V((X1, 3.95, -24.62)), V((X1, 3.9, -25.08)), V((X1, 3.75, -25.7))
for p, r in ((VENT, .1), (PURGE, .065), (FAR, .1)):
    can.append(lathe(p, (1, 0, 0), [(-.05, .001), (-.05, r * 1.7), (.05, r * 1.6), (.08, r), (.2, r), (.22, r * 1.2), (.26, r * 1.2), (.3, r), (.34, r * .9), (.34, .001)], black, 24))
# the metal brackets: at the pump's end, and at the left end with two ears and a clip
RIGHT, LEFT = (-1.0, 4.52, -25.55), [(2.72, 4.56, -24.2), (2.95, 4.56, -25.65)]
can += [loft('v', [[(X0 - .1 - t, y, z) for y, z in ((3.45, -24.5), (3.45, -25.1), (4.4, -25.75), (4.5, -25.75), (4.5, -25.3), (4.1, -24.5))] for t in (0, .03)], frame, 30), slab([(-1.18, 4.52, -25.35), (X0 - .1, 4.52, -25.3), (X0 - .1, 4.52, -25.78), (-1.18, 4.52, -25.75)], .03, frame, .1, .005)]
can += [slab([(2.5, 4.54, -24.05), (2.95, 4.54, -24.02), (3.0, 4.54, -24.45), (2.85, 4.54, -25.0), (3.15, 4.54, -25.5), (3.12, 4.54, -25.85), (2.72, 4.54, -25.85), (2.55, 4.54, -25.2)], .03, frame, .12, .005), block((2.5, 2.53), (3.5, 4.54), (-26.05, -25.85), frame, .005), block((2.3, 2.6), (4.32, 4.53), (-25.45, -25.25), frame, .02)]
can += [lathe((1.45, 4.4, -25.0), (0, 1, 0), [(-.05, .06), (.1, .06), (.14, .09), (.2, .05), (.24, .001)], black, 14)]
join('charcoal_canister', can)
join('canister_bolts', [flange_bolt(V(p) - (0, .05, 0), (0, -1, 0), .1) for p in (RIGHT, *LEFT)] + [pipe([V(p) - (0, .03, 0), V(p) + (0, .14, 0)], .05, steel, 10) for p in (RIGHT, *LEFT)])
# the pump with its filter
Y, Z = 3.72, -23.93
leak = [lathe((-.55, Y, Z), (1, 0, 0), [(0, .001), (0, .3), (2.3, .3), (2.3, .34), (2.5, .34), (2.5, .28), (2.54, .001)], black, 40), crate((-.9, Y, Z), (-.38, .42), (-.34, .34), (-.2, .24), black, .05), crate((-1.33, Y + .04, Z), (-.1, .1), (-.24, .24), (-.18, .18), black, .03)]
leak += [crate((-.9, Y + .345, Z + i * .05), (-.3, .3), (-.01, .02), (-.01, .01), black, .004) for i in range(-3, 5)] + [crate((-1.3, Y - .32, Z + .02), (-.09, .09), (-.09, .1), (-.1, .1), black, .02)]
leak += [lathe((-1.42, Y + .12, Z), (-1, 0, 0), [(0, .13), (.05, .09), (.22, .09), (.25, .11), (.3, .11), (.36, .09), (.36, .001)], black, 24), lathe((1.97, Y, Z), (1, 0, 0), [(0, .001), (0, .09), (.3, .085), (.3, .001)], black, 20), block((.2, 1.1), (Y + .27, Y + .36), (Z - .12, Z + .12), black, .02), block((-.72, -.55), (Y - .2, Y + .3), (Z - .6, Z - .15), frame, .02)]
leak += [ribbed([(2.2, Y, Z), (2.5, Y, Z), (2.82, Y - .08, Z - .12), (2.98, Y - .22, Z - .55), (3.0, Y - .22, -25.2), (2.98, Y - .08, -25.55), (2.72, 3.75, -25.7)], .1, black, .06, .015, 14)]
join('leak_detection_pump', leak)
# the hoses at the canister
INLET = V((-1.78, Y + .12, Z))
join('canister_air_hose', plug(INLET + (.2, 0, 0), (-1, 0, 0), .09, black, gray, .3) + [ribbed([INLET, INLET + (-.16, .03, 0), INLET + (-.28, .22, -.08), INLET + (-.1, .5, -.14), (-.9, 4.42, -24.05), (.3, 4.5, -24.03), (1.6, 4.5, -24.03)], .085, black, .06, .012, 12), tube([(1.45, 4.48, -24.03), (1.9, 4.42, -24.06), (2.4, 4.3, -24.12), (3.0, 4.22, -24.35), (3.6, 4.25, -25.0), V(AIR[-1]) - (0, 0, .15)], .09, rubber, 12)])
vent = [VALVE + (.34, .05, -.32), (*AT(.5, .8), 3.62), (*AT(.56, .75), 3.6), (*AT(.6, .67), 3.6), (*AT(.68, .67), 3.6), (*AT(.725, .78), 3.62), (*AT(.715, .95), 3.66)]
vent = [V(p) if i == 0 else V((p[0], deck(p[0], p[1]) + .17, p[1])) for i, p in enumerate(vent)] + [V((2.52, 3.9, -23.45)), V((2.75, 3.94, -23.85)), V((3.04, 3.95, -24.22)), V((3.1, 3.95, -24.5)), VENT + (.52, 0, .02)]
join('canister_vent_tube', [ribbed(vent, .085, black, .06, .012, 12)] + plug(VENT + (.5, 0, 0), (-1, 0, 0), .09, black, gray, .3))
# a thin tube from the tank's second valve to the filler pipe, which stops the pump nozzle when the tank is full
thin = [SMALL + (0, .05, -.05), SMALL + (.1, .05, -.35), (*AT(.42, .97), 0), (*AT(.6, .96), 0), (*AT(.72, 1.02), 0)]
thin = [V(p) if i < 2 else V((p[0], deck(p[0], p[1]) + .06, p[1])) for i, p in enumerate(thin)] + [V((2.95, 3.99, -23.6)), V((3.3, 4.0, -24.2)), V((3.52, 4.0, -24.82))]
join('fuel_breather_tube', [tube(thin, .04, black, 10)] + plug(thin[-1], V(SNIFF[-1]) - thin[-1], .045, black, gray, .3))

# ---- the two lines to the engine: gasoline, and the vapor from the canister. They run side by side above the left floor cover
RUN = [(5.3, 3.3, -19.95), (5.28, 2.8, -19.7), (5.25, 2.25, -19.58), (5.1, 2.08, -19.2), (4.6, 2.06, -18.6), (3.5, 2.06, -17.7), (3.0, 2.06, -16.8), (2.95, 2.06, -15), (2.95, 2.06, -11), (2.95, 2.1, -7.4), (2.92, 2.11, -6.2), (2.9, 2.13, -5.2), (2.85, 2.3, -4.55), (2.6, 2.85, -3.95), (2.2, 3.6, -3.62), (1.75, 4.3, -3.5), (1.62, 5.0, -3.4)]
aside = [(.19, .0, .04), (.16, 0, .0), (.13, 0, .0), (.12, 0, .1), (.1, 0, .13)] + [(.14, 0, 0)] * 5 + [(.14, 0, 0)] * 4 + [(.14, 0, .03)] * 3 + [(.24, 0, 0)]
RAIL_END, PURGE_END = V((.48, 6.6, 2.7)), V((1.44, 4.98, 3.2))                     # where the fuel rail's pipe and the purge valve's hose end, as in engine.py
ahead = [(1.64, 5.12, -2.86), (1.64, 5.36, -2.1), (1.76, 5.48, -1.2), (1.76, 5.96, -.46), (1.88, 6.32, .02), (2.12, 6.6, .6), (2.2, 6.58, 1.4), (1.98, 6.32, 1.86), (1.6, 6.29, 2.05), (1.12, 6.29, 2.1), (.97, 6.29, 2.26), (.8, 6.28, 2.48), (.58, 6.28, 2.7), (.5, 6.34, 2.74)]
join('fuel_line', [tube(RUN, .05, line_mat, 12, .15)])
join('fuel_hose_engine', plug(RUN[-1], (0, 1, .03), .05, black, gray, .34) + [tube([V(RUN[-1]) + (0, .3, .02), *ahead], .065, rubber, 14)] + plug((.5, 6.36, 2.72), RAIL_END - V((.5, 6.36, 2.72)), .05, black, gray, .3))
VAPOR = [V(p) + q for p, q in zip(RUN, aside)]
back = [PURGE + (.3, 0, 0), PURGE + (.5, .05, .05), (3.05, 4.15, -24.92), (3.05, 4.4, -24.72), (3.15, 4.43, -24.4), (3.5, 4.43, -24.17), (4.2, 4.42, -24.12), (5.05, 4.3, -24.06), (5.4, 3.95, -23.75), (5.47, 3.8, -22.8), (5.48, 3.72, -21.5), (5.49, 3.55, -20.5), VAPOR[0]]
join('purge_line', [tube(VAPOR, .05, line_mat, 12, .15), tube(back[5:], .05, line_mat, 12, .15)])
join('canister_purge_hose', [tube(back[:6], .06, rubber, 12), ring(back[0] + (.04, 0, 0), .075, (1, 0, 0), steel, .025, .01, 24)])
join('purge_hose_engine', [tube([VAPOR[-1] - (0, .1, 0), VAPOR[-1] + (0, .1, .02), (1.95, 5.0, -2.9), (2.2, 4.96, -2.3), (2.3, 5.05, -1.3), (2.45, 5.08, -.46), (2.96, 5.12, .02), (3.44, 5.42, .5), (3.66, 5.44, 1.2), (3.64, 5.3, 1.94), (3.5, 5.18, 2.42), (3.08, 5.08, 2.86), (2.6, 5.06, 3.02), (2.1, 5.04, 3.06), (1.66, 5.0, 3.14), PURGE_END + (0, .02, 0)], .085, rubber, 14)])
clips = [crate((3.02, 2.06, z), (-.18, .18), (-.07, .13), (-.1, .1), gray, .02) for z in (-15.5, -12.5, -9.5)] + [crate((2.05, 3.95, -3.57), (-.2, .26), (-.1, .1), (-.24, .07), gray, .02), crate((5.35, 2.95, -19.77), (-.16, .22), (-.07, .07), (-.1, .1), gray, .02)]
join('fuel_line_clamps', clips)

# ---- the front part of the parking brake cables: out of the tunnel, along the front of the tank, and to the sides
ROUTE = {1: [(.72, 2.55, -18.5), (.75, 2.5, -19.1), (1.0, 2.46, -19.46), (1.7, 2.46, -19.54), (3.4, 2.46, -19.54), (4.5, 2.48, -19.58), (5.05, 2.5, -19.9), (5.36, 2.53, -20.4), (5.56, 2.6, -21.0)],
         -1: [(-.6, 2.76, -18.5), (-.68, 2.76, -19.1), (-1.0, 2.75, -19.48), (-1.7, 2.74, -19.54), (-3.4, 2.7, -19.54), (-4.6, 2.6, -19.6), (-5.15, 2.55, -20.0), (-5.4, 2.55, -20.45), (-5.56, 2.6, -21.0)]}
join('parking_brake_cables_front', [tube(ROUTE[s], .055, rubber, 12) for s in (1, -1)] + [crate((s * 1.75, ROUTE[s][3][1] + .1, -19.5), (-.07, .07), (-.16, .22), (-.03, .1), frame, .01) for s in (1, -1)])
join('parking_brake_cable_bolts', [flange_bolt((s * 1.75, ROUTE[s][3][1] + .22, -19.54), (0, 0, -1), .08) for s in (1, -1)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
        print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=f'{out}/fuel.glb', use_selection=True, export_yup=True, export_apply=True)
