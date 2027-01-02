"""The engine of the 2014 Prius Two: block, cylinder head, timing chain cover, crankshaft pulley, electric water pump, A/C compressor, intake manifold, throttle body, and the exhaust gas recirculation with its cooler. bay.py puts it into its file.

The tops of the parts were measured in photos of the bay. The block, the front of the engine, and the recirculation are drawn after pictures of the parts, with sizes by eye. No belt runs on the pulley: the pump and the compressor are electric.
App units: 1 = 10 cm, x to the car's left, y up, z forward."""
import math, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
import inside
from inside import CRANK, CYLINDERS, LEAN_PLUG, MAINS, WELL_TOP, WELLS, rod
from shapes import block, bolt, crate, curve, cut, join, loft, pipe, ribbed, ring, rounded, slab, tilt, unit, upright

V = np.array
black, dark, soot = m.material('plastic', (.028, .028, .03), 0, .5), m.material('dark', (.014, .014, .015), 0, .85), m.material('plastic_gray', (.075, .078, .082), 0, .6)
alloy, rough, steel = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('cast_rough', (.3, .295, .28), .2, .6), m.material('steel', (.52, .52, .53), .5, .34)
chrome, orange, yellow = m.material('chrome', (.72, .73, .75), .8, .16), m.material('high_voltage', (.72, .1, .008), 0, .5), m.material('yellow', (.75, .5, .01), 0, .45)
brown, rubber, label, green = m.material('hose_brown', (.075, .06, .05), 0, .7), m.material('rubber', (.02, .02, .021), 0, .7), m.material('label_white', (.6, .6, .58), 0, .5), m.material('green', (.02, .3, .1), 0, .5)
brass, stainless, shiny = m.material('zinc_yellow', (.5, .4, .17), .6, .35), m.material('stainless', (.5, .49, .47), .75, .27), m.material('manifold', (.026, .026, .029), 0, .24)

# ---- the points that the rest is measured from
ENGINE = V((-1.95, 5.2, 1.25))                                                     # the middle of the engine block
GEARS = ENGINE + (3.95, -.6, .1)                                                   # the transaxle, to the left of the engine
INVERTER = GEARS + (1.2, 2.72, 3.08)                                               # the middle of the inverter's upper face
LEAN = 14.5                                                                        # the inverter and the filter box slope toward the front
LOW_PIPE = V((-5.62, 7.0, 3.4)), V((-5.55, 6.7, 3.84))                            # the lower pipe of the engine's coolant tank: out of its front wall, beside the bolt
TANK_TOP, TANK_LOW = V((4.17, 7.25, 2.34)), V((4.17, 6.74, 2.2))                   # the ends of the two pipes of the inverter's coolant tank
SEAT_PLUG = 6.53                                                                   # how high the spark plugs sit in them, before they lean
KNOCK, CRANK_EYE = V((-1.72, 5.72, 2.3)), V((-3.62, 4.35, .36))                     # the faces that the knock sensor and the crankshaft sensor are bolted to
CAM_EYE, OIL_EYE, HEAT_EYE = V((.45, 7.8, 1.9)), V((-3.8, 4.95, .2)), V((.8, 7.42, .6))     # and where the camshaft sensor, the oil pressure switch, and the coolant temperature sensor sit
PUMP = V((-3.82, 4.5, 3.05))                                                       # the electric water pump, where it sits on the timing chain cover
THERMO = PUMP + (1.12, .1, .5)                                                     # the face that the water inlet with the thermostat is bolted to. It looks to the front
GEARBOX = V((GEARS[0], CRANK[1], CRANK[2]))                                   # the transaxle's case lies on the line of the crankshaft
HEAD_OUTLET = V((.86, 6.68, 2.62))                                                 # where the coolant leaves the cylinder head, at its left end
COMPRESSOR = V((-2.75, 2.92, 3.3))                                                 # the middle of the A/C compressor
SUCTION, DISCHARGE = COMPRESSOR + (-.72, .64, -.1), COMPRESSOR + (-.7, -.12, .68)    # where the two refrigerant hoses are bolted to it
MOUNT = V((-4.3, 7.05, 2.6))                                                       # engine mount on the right side rail
PORT, RAKE = (0, 6.9, 2.95), -35                                                   # the face of the intake ports looks forward and up
STICK = V((-3.59, 7.5, 3.25))
STUB = V((-.74, 5.6, 3.8))                                                         # the end of the pipe stub on the intake manifold
POST = V((-2.6, 7.46, 3.46))                                                       # the inlet air cleaner is bolted on this post
TAB = V((-.16, 6.49, 3.95))                                                        # and the filter's case on this tab
INLET = V((.3, 6.93, 3.42))                                                        # where the exhaust gas enters the end of the intake manifold
THROTTLE = V((-1.46, 6.0, 4.62))                                                   # where the air hose ends
NOD, TWIST = 22, 5                                                                 # the throttle body leans toward the front, and is turned a little on its own axis
BORE = V((0, math.cos(math.radians(NOD)), math.sin(math.radians(NOD))))            # the way its opening looks


def panel(line, x0, x1, mat, bevel=.05, times=2, shrink=0):
    """A plate that stands across the car: an outline of (z, y) from x1 out to x0, with a round edge there. `shrink` makes its outer side smaller."""
    p = rounded(line, times)
    mid, size = p.mean(0), np.linalg.norm(p - p.mean(0), axis=1, keepdims=True)
    at = lambda x, d: [(x, y, z) for z, y in p - (p - mid) / size * d]
    s = math.copysign(1, x1 - x0)
    return loft('p', [at(x1, 0), at(x0 + s * bevel, shrink), at(x0 + s * bevel * .3, shrink + bevel * .3), at(x0, shrink + bevel)], mat, 40)


def flange(c, d, long, line, thick, mat, times=3):
    """A plate with the outline `line`, given along `long` and across it, that reaches `thick` along d from c."""
    d, a = unit(d), unit(long)
    b = np.cross(d, a)
    return loft('f', [[tuple(V(c) + d * h + a * u * k + b * v * k) for u, v in rounded(line, times)] for h, k in ((0, 1), (thick * .85, 1), (thick, .97))], mat, 40)


def bent(points, radius, r, mat, n=24):
    """A tube of straight lengths with round bends between them."""
    p, line = [V(q, float) for q in points], [V(points[0], float)]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = unit(a - b), unit(c - b)
        half = math.acos(float(np.clip(-(u @ w), -1, 1))) / 2
        k = min(radius * math.tan(half), .48 * np.linalg.norm(a - b), .48 * np.linalg.norm(c - b))
        q, t = k / math.tan(half), unit(u + w)
        o = b + t * math.hypot(k, q)
        for s in np.linspace(-half, half, 9):
            line.append(o - q * (t * math.cos(s) - unit(w - u) * math.sin(s)))
    return pipe(line + [p[-1]], r, mat, n)


def aim(objects, pivot, *turns):
    """Turns objects around a point, by (axis, degrees) one after the other."""
    t = np.eye(3)
    for k, deg in turns:
        k, a = unit(k), math.radians(deg)
        x = V([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        t = (np.eye(3) + math.sin(a) * x + (1 - math.cos(a)) * x @ x) @ t
    for o in objects:
        for v in o.data.vertices:
            v.co = m.at(*(V(pivot) + t @ (V((v.co.x, v.co.z, -v.co.y)) - pivot)))
    return objects


def stadium(x, y, z, a, b, n=28):
    return [(x + (a - b) * (1 if math.cos(t) > 0 else -1) + b * math.cos(t), y + b * math.sin(t), z) for t in np.linspace(.01, 2 * math.pi + .01, n, endpoint=False)]


def cylinder_block():
    """The block with the cylinder head and the valve cover."""
    parts = [block((-3.72, .62), (3.3, 6.5), (.55, 2.05), rough, .12), block((-3.72, .72), (6.4, 7.72), (.42, 2.6), alloy, .12)]
    for x in CYLINDERS:                                                            # the walls around the cylinders, and the crankcase below them
        parts += [rod((x, 4.75, 1.6), (0, 1, 0), [(0, .2), (.12, .5), (1.55, .5), (1.62, .44)], rough, 40)]
    bulge = [(.72, 3.3), (.5, 3.5), (.42, 4.05), (.5, 4.6), (.68, 4.85), (1.95, 4.85), (2.18, 4.62), (2.34, 4.1), (2.34, 3.5), (2.3, 3.3)]
    parts += [panel(bulge, -3.72, .62, rough, .02)]
    for y, z, h in ((6.28, 2.3, .1), (5.42, 2.2, .05), (4.9, 2.24, .06)):          # level ribs
        parts += [block((-3.7, .6), (y - h, y + h), (1.6, z), rough, .03)]
    for x in (-3.3, *MAINS[1:4], .36):                                      # upright ribs between the cylinders, with a boss at the foot of each
        parts += [block((x - .035, x + .035), (3.4, 6.3), (1.7, 2.3), rough, .02), rod((x, 3.52, 2.2), (0, 0, 1), [(0, .13), (.2, .13), (.22, .11)], rough, 24), bolt((x, 3.52, 2.42), .085, steel, (0, 0, 1)), rod((x, 4.45, 2.1), (0, 0, 1), [(0, .1), (.2, .1)], rough, 20)]
    parts += [block((-3.74, .64), (3.3, 3.42), (.5, 2.4), rough, .04)]             # the edge that the oil pan is bolted to
    parts += [pipe([(a, b, 2.24), (c, d, 2.24)], .03, rough, 8) for a, b, c, d in ((-3.2, 4.9, -2.3, 5.42), (-2.15, 4.9, -1.45, 5.42), (-3.3, 5.45, -2.25, 6.25), (-1.3, 4.3, -.65, 3.6), (-.5, 4.3, .25, 3.6), (-3.2, 4.3, -2.3, 3.6))]
    parts += [block((-3.0, -2.35), (5.98, 6.16), (2.1, 2.34), alloy, .03), block((-2.1, -1.75), (5.98, 6.16), (2.1, 2.34), alloy, .03)]     # the pads for the engine's number
    parts += [rod((KNOCK[0], KNOCK[1], 2.0), (0, 0, 1), [(0, .17), (.3, .15)], rough, 28), rod(CRANK_EYE + (.05, .03, .3), (0, 0, -1), [(0, .36), (.24, .32), (.3, .3)], rough, 36)]     # where the knock sensor and the crankshaft sensor are bolted on
    # the end toward the transaxle: a round flange with bolts
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    parts += [loft('f', [[(x, CRANK[1] + r * math.cos(t), CRANK[2] + r * math.sin(t)) for t in a] for x, r in ((.3, 1.1), (.52, 1.52), (.54, 1.62), (.7, 1.62))], rough, 40)]
    parts += [pipe([(.4, CRANK[1] + 1.55 * math.cos(t), CRANK[2] + 1.55 * math.sin(t)), (.69, CRANK[1] + 1.55 * math.cos(t), CRANK[2] + 1.55 * math.sin(t))], .13, rough, 20) for t in (-.9, -.3, .35, .95, 1.6, 2.3, 4.0)]
    parts += [bolt((.4, CRANK[1] + 1.55 * math.cos(t), CRANK[2] + 1.55 * math.sin(t)), .09, steel, (-1, 0, 0)) for t in (-.3, .35, .95, 1.6)]
    # the cylinder head: arches over the ports in front, and the face for the exhaust manifold behind
    for x in CYLINDERS:
        parts += [rod((x, 7.1, 2.4), (0, 1, 0), [(0, .16), (.06, .24), (.14, .28), (.62, .28)], alloy, 32)]
    parts += [block((-3.34, .56), (6.52, 6.98), (.28, .5), alloy, .05), block((0, .8), (6.5, 7.78), (.5, 2.5), alloy, .08)]
    parts += [block((x - .04, x + .04), (3.4, 6.4), (.42, .7), rough, .02) for x in (-3.3, *MAINS[1:4], .36)] + [block((-3.7, .6), (y - .05, y + .05), (.44, .7), rough, .02) for y in (5.9, 5.2)]
    parts += [rod((x, y, .5), (0, 0, -1), [(0, .2), (.06, .2), (.08, .17)], alloy, 28) for x in CYLINDERS for y in (5.55,)] + [rod((x, 6.15, .6), (0, 0, -1), [(0, .11), (.22, .11), (.24, .09)], rough, 20) for x in (-3.0, -1.6, -.2)]
    for x in CYLINDERS:
        parts += [loft('o', [stadium(x, 6.75, z, .34, .24) for z in (.6, .28)], alloy), pipe([(x + .41, 6.62, .4), (x + .41, 6.62, .02)], .04, steel, 12), pipe([(x - .41, 6.9, .4), (x - .41, 6.9, .02)], .04, steel, 12)]
    parts += [rod((x, 6.55, .44), (0, 0, -1), [(0, .16), (.03, .16), (.05, .13)], steel, 24) for x in (-3.5,)]
    edge_ = [(-3.97, 2.4), (-3.72, 2.68), (-3.2, 2.68), (-2.95, 2.78), (-2.7, 2.66), (-2.25, 2.62), (-2.1, 2.7), (-1.9, 2.62), (-.95, 2.62), (-.72, 2.7), (-.5, 2.62), (.08, 2.6), (.14, .5), (-.2, .36), (-3.6, .3), (-3.97, .5), (-3.97, 1.3)]
    parts += [slab([(x, 7.8, z) for x, z in edge_], .1, alloy, .08, .02), slab([(-1.93 + (x + 1.93) * .97, 7.98, 1.6 + (z - 1.6) * .82) for x, z in edge_], .24, alloy, .12, .08, .08)]     # the valve cover and its rim
    parts += [slab([(-1.86, 8.2, 2.2), (-.72, 8.2, 2.2), (-.72, 8.2, 1.62), (-1.86, 8.2, 1.62)], .3, alloy, .14, .1, .05), slab([(-1.72, 8.215, 2.12), (-1.52, 8.215, 2.12), (-1.52, 8.215, 1.7), (-1.72, 8.215, 1.7)], .1, alloy, .06, .03, .03)]
    parts += [pipe(curve([(-3.3, 8.0, 1.12), (-3.27, 8.09, 1.4), (-3.2, 8.08, 1.9), (-3.12, 7.98, 2.3), (-3.08, 7.8, 2.5)]), .15, alloy, 24), ring((-3.26, 8.09, 1.5), .15, (.06, 0, 1), alloy, .03, .02), pipe([(-3.33, 8.02, 1.1), (-3.38, 8.05, .9)], .11, soot, 16), block((-3.62, -3.48), (7.95, 8.1), (1.75, 2.05), alloy, .06)]
    parts += [upright(-2.6, 1.6, [(7.9, .39), (8.0, .35), (8.04, .31), (8.04, .001)], alloy, 40)]
    parts += [bolt((x, 7.84, z), .085, steel) for x, z in ((-3.72, 2.52), (-3.02, 2.64), (-2.1, 2.55), (-.72, 2.55), (-3.76, 1.5), (-.08, 2.45))]
    for x, z in ((-2.92, 2.35), (.62, 2.1), (-.16, 1.0)):                              # round studs that hold the ribbed cover
        parts += [upright(x, z, [(7.75, .07), (7.92, .07), (7.92, .04), (8.0, .035), (8.03, .055), (8.08, .055), (8.11, .001)], steel, 16)]
    parts += [slab([(.02, 7.72, 2.62), (.86, 7.72, 2.5), (.92, 7.72, 1.3), (.02, 7.72, 1.1)], .9, alloy, .12, .05), slab([(.12, 7.8, 2.3), (.8, 7.8, 2.2), (.8, 7.8, 1.6), (.12, 7.8, 1.6)], .15, alloy, .15, .04)]
    parts += [upright(.52, 2.48, [(7.4, .17), (7.72, .15), (7.8, .14), (7.8, .07), (7.5, .07), (7.5, .001)], alloy, 28), upright(.52, 2.48, [(7.52, .066), (7.53, .066), (7.53, .001)], dark, 20)]     # the boss that the air cleaner case's arm is bolted to
    parts += [ring((.52, y, 2.48), .062, (0, 1, 0), steel, .006, .01, 20) for y in np.arange(7.56, 7.79, .035)]
    parts += [bolt((x, 7.84, z), .09, steel) for x, z in ((.8, 1.68), (.2, 2.42), (.74, 2.42))]
    parts += [slab([(-3.72, 7.6, 2.98), (-3.05, 7.6, 2.98), (-3.05, 7.6, 2.6), (-3.72, 7.6, 2.6)][::1], .4, alloy, .08, .04), pipe([(-3.62, 7.42, 3.0), (-3.62, 7.42, 3.12)], .13, rough, 18), bolt((-3.62, 7.42, 3.12), .07, steel, (0, 0, 1))]     # the oil control valve's housing
    # the plastic channel that leads the wiring over the intake manifold, open below. It clips on there, and three connectors hang from the wiring at its end
    way = [(-2.0, 7.6, 2.72, .4), (-2.0, 7.56, 3.06, .4), (-2.0, 7.5, 3.24, .38), (-2.06, 7.4, 3.44, .25), (-2.04, 7.2, 3.7, .24), (-2.02, 6.95, 3.88, .23), (-2.0, 6.68, 3.97, .22)]     # wide above the fuel rail, narrow below it
    rings = []
    for k, (x, y, z, w) in enumerate(way):
        a, b = way[max(k - 1, 0)], way[min(k + 1, len(way) - 1)]
        up_ = unit(np.cross(unit(V(b[:3]) - V(a[:3])), (-1., 0, 0)))               # out of its open side
        rings.append([tuple(V((x, y, z)) + V((u * w / 2, 0, 0)) - up_ * d) for u, d in ((-1, .015), (-.94, 0), (.94, 0), (1, .015), (1, .12), (.88, .12), (.88, .03), (-.88, .03), (-.88, .12), (-1, .12))])
    spot = V(way[4][:3]) + (-.04, .004, .008)
    bundle = [(-2.05, 7.3, 3.44), (-2.04, 7.1, 3.66), (-2.02, 6.88, 3.82), (-2.0, 6.62, 3.9), (-2.05, 6.4, 3.97), (-2.3, 6.2, 4.02), (-2.7, 6.08, 4.0), (-2.98, 5.98, 3.94)]
    tails = [[bundle[-1], (-3.12, 5.8, 3.9), (-3.2, 5.55, 3.84)], [bundle[-1], (-2.9, 5.84, 3.96), (-2.72, 5.78, 3.94)], [bundle[-1], (-3.02, 5.7, 3.98), (-3.0, 5.35, 4.02)]]
    join('intake_wire_bracket', [loft('w', rings, black, 30), pipe([spot, spot + (0, .006, .008)], .03, dark, 12), ribbed(bundle, .075, dark, .06, .012, 12), ring(bundle[-1], .085, (-1, -.3, -.2), black, .07, .02, 16), pipe(curve([(-2.0, 6.64, 3.92), (-2.02, 6.56, 4.02), (-2.06, 6.5, 4.1)]), .035, dark, 8)] + [pipe(curve(t), .04, dark, 8) for t in tails])
    join('intake_wire_plugs', [crate(t[-1], (-.08, .08), (-.16, .02), (-.07, .07), soot, .02) for t in tails])
    ports = [block((-3.0, .22), (6.7, 7.12), (2.25, 2.93), alloy, .05)]
    for x in CYLINDERS:                                                                # the intake ports, with the rim that the manifold seals on
        ports += [loft('o', [stadium(x, 6.9, 2.3, .36, .27), stadium(x, 6.9, 2.95, .36, .27)], alloy)]
    for x, y in ((-3.2, 6.86), (MAINS[1], 7.02), (MAINS[2], 6.76), (MAINS[3], 7.02), (.29, 6.86)):
        ports += [pipe([(x, y, 2.3), (x, y, 2.95)], .1, alloy, 20)]
    parts += inside.belongs('cylinder_head', tilt(ports, PORT, RAKE))
    parts += inside.belongs('engine', [slab([(-1.48, 6.42, 2.44), (.08, 6.42, 2.44), (.08, 6.42, 2.2), (-1.48, 6.42, 2.2)], .96, alloy, .06, .03)] + [pipe([(a, b, 2.43), (c, d, 2.43)], .025, alloy, 8) for a, b, c, d in ((-1.42, 5.9, -.9, 5.5), (-1.42, 5.62, -.3, 6.38), (-.72, 6.38, .02, 5.66), (-.3, 5.5, .02, 5.8), (-1.2, 5.5, .02, 6.3), (-1.44, 6.38, .04, 6.38), (-1.44, 5.5, .04, 5.5), (-1.44, 5.5, -1.44, 6.38), (.04, 5.5, .04, 6.38))] + [bolt((x, y, 2.45), .06, steel, (0, 0, 1)) for x, y in ((-1.4, 6.34), (-.7, 6.36), (0, 6.34), (-1.42, 5.95), (-.02, 5.9), (-1.4, 5.54), (-.05, 5.54))] + [pipe([(-.68, 5.78, 2.43), (-.68, 5.78, 2.46)], .07, alloy, 20)])     # the cover on the block, with ribs that cross
    parts += inside.belongs('engine', [loft('c', [stadium(-.97, 6.1, z, a, b) for z, a, b in ((2.42, .2, .17), (2.6, .19, .165), (2.68, .16, .14), (2.71, .1, .09))], alloy, 40), bolt((-1.7, 6.3, 2.36), .1, steel, (0, 0, 1)), block((-1.78, -1.62), (5.95, 6.2), (2.2, 2.42), dark, .03)])
    parts += inside.belongs('cylinder_head', [rod((.7, *VALVE_LUG[1:]), SIDE, [(0, .1), (.28, .1)], alloy, 20), rod((.7, *COOLER_TAB[1:]), SIDE, [(0, .09), (.34, .09)], alloy, 20)]) + inside.belongs('engine', [rod((.5, *COOLER_LUG[1:]), SIDE, [(0, .1), (.63, .1)], rough, 20)])     # the bosses for the EGR valve with its cooler
    for x in CYLINDERS:                                                                # the sockets for the injectors, above the ports
        parts += inside.belongs('cylinder_head', [pipe([(x, 6.86, 2.45), (x, 7.14, 2.73), (x, 7.185, 2.775)], [.16, .13, .115], alloy, 28), pipe([(x, 7.16, 2.75), (x, 7.19, 2.78)], .09, dark, 24)])
    way = V((0, math.cos(math.radians(LEAN_PLUG)), math.sin(math.radians(LEAN_PLUG))))     # the wells lean like the spark plugs in them, whose thread ends in the roof of the chamber
    well = lambda x, z, profile: rod((x, WELL_TOP, z), -way, [(WELL_TOP - y, r) for y, r in profile], alloy, 32)
    holes = lambda: [well(x, z, [(8.5, .122), (SEAT_PLUG, .122), (SEAT_PLUG, .0745), (6.1, .0745)]) for x, z in WELLS]
    tubes = lambda: [well(x, z, [(7.95, .16), (7.72, .16), (7.7, .135)]) for x, z in WELLS]
    inside.castings(parts, holes, tubes)
    join('spark_plug_tubes', [loft('w', [[tuple(V((x, WELL_TOP, z)) + way * (y - WELL_TOP) + (r * math.cos(t), -r * math.sin(t) * way[2], r * math.sin(t) * way[1])) for y, r in ((SEAT_PLUG + .2, .122), (7.69, .122), (7.69, .133), (SEAT_PLUG + .2, .133))] for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)], steel, 30, True) for x, z in WELLS])
    # a cast block with a threaded hole at the front right corner of the head: bare metal for the negative jumper clamp
    LUG = V((-3.21, 7.86, 2.83))
    join('engine_lug', [slab([tuple(LUG + p) for p in ((-.17, .03, -.2), (.17, .03, -.2), (.17, -.02, .13), (-.17, -.02, .13))][::-1], .34, alloy, .04, .02), slab([tuple(LUG + p) for p in ((-.17, -.2, .1), (.17, -.2, .1), (.17, -.22, .36), (-.17, -.22, .36))][::-1], .22, alloy, .03, .02), pipe([LUG - (0, .1, 0), LUG + (0, .008, 0)], .062, dark, 20)])


def front_end():
    """What sits on the right end of the engine: the timing chain cover, the mount, the pulley, the water pump, and the compressor."""
    T = [(.34, 7.64), (2.64, 7.64), (2.6, 7.05), (2.48, 6.65), (2.6, 6.3), (2.5, 5.9), (2.5, 5.35), (2.85, 5.2), (3.3, 5.25), (3.66, 4.95), (3.72, 4.45), (3.5, 3.95), (3.0, 3.72), (2.55, 3.6), (2.4, 3.3), (.62, 3.3), (.55, 3.8), (.5, 4.5), (.45, 5.1), (.41, 5.8), (.41, 6.4), (.38, 6.9), (.34, 7.3)]
    cover = [panel(T, -4.0, -3.56, alloy, .05), panel([(.24, 7.48), (2.72, 7.48), (2.72, 7.74), (.24, 7.74)], -4.0, -3.56, alloy, .03, 1)]
    cover += [panel([(.4, 7.74), (2.55, 7.74), (2.5, 7.15), (2.2, 6.7), (1.75, 6.5), (1.2, 6.5), (.75, 6.7), (.45, 7.15)], -4.24, -3.9, alloy, .09, 2, .03)]     # the round part in front of the cam wheels
    cover += [panel([(.85, 6.92), (1.62, 6.92), (1.62, 7.46), (.85, 7.46)], -4.29, -4.1, alloy, .03, 2), panel([(.91, 6.98), (1.56, 6.98), (1.56, 7.4), (.91, 7.4)], -4.3, -4.2, rough, .004, 2)]
    cover += [panel([(1.05, 3.45), (2.0, 3.45), (2.2, 4.0), (2.1, 4.75), (1.5, 5.0), (.9, 4.75), (.8, 4.0)], -4.08, -3.95, alloy, .05)]     # around the crankshaft
    ribs = [((.72, 6.1), (1.35, 6.05)), ((1.35, 6.35), (1.35, 5.1)), ((.7, 5.75), (1.35, 5.75)), ((.72, 5.4), (1.0, 5.0)), ((1.35, 5.45), (2.5, 5.5)), ((1.7, 6.45), (2.45, 5.55)), ((1.55, 5.2), (2.1, 4.9)), ((2.45, 6.6), (2.1, 6.3)), ((1.0, 3.6), (.66, 3.4)), ((1.9, 3.6), (2.3, 3.4))]
    cover += [pipe([(-4.0, y, z) for z, y in q], .045, alloy, 10) for q in ribs] + [pipe([(-3.9, y, z), (-4.07, y, z)], .08, alloy, 16) for z, y in ((1.35, 6.05), (1.35, 5.75), (1.35, 5.45), (1.35, 5.1), (1.0, 5.0))]
    edge = [(.42, 7.05), (.42, 6.5), (.42, 6.1), (.43, 5.4), (.43, 4.85), (.42, 4.2), (.52, 3.5), (2.62, 6.95), (2.6, 6.3), (2.58, 5.9), (2.52, 5.5), (2.58, 3.72), (2.3, 3.45)]
    cover += [pipe([(-3.55, y, z), (-4.03, y, z)], .12, alloy, 20) for z, y in edge] + [bolt((-4.04, y, z), .1, steel, (-1, 0, 0)) for z, y in edge]
    cover += [rod((-3.9, y, z), (-1, 0, 0), [(0, .15), (.2, .15), (.21, .13), (.21, .08), (.1, .08), (.1, .001)], alloy, 24) for z, y in ((1.75, 6.25), (2.2, 6.2))]
    cover += [rod((-3.75, 6.15, .7), (0, 0, -1), [(0, .1), (.5, .1), (.52, .08)], alloy, 20), rod(OIL_EYE + (0, 0, .45), (0, 0, -1), [(0, .17), (.45, .15)], alloy, 28)]
    a = np.linspace(.15, 1.25, 14)                                                 # the scale for the ignition timing
    cover += [loft('s', [[(x, CRANK[1] + r * math.cos(t), CRANK[2] + r * math.sin(t)) for x, r in ((-3.95, .8), (-4.2, .8), (-4.2, .88), (-3.95, .92))] for t in a], alloy, 30)]
    cover += [crate(PUMP, (.02, .16), (-.62, .62), (-.6, .6), alloy, .1), rod(PUMP + (.1, 0, 0), (1, 0, 0), [(0, .6), (.32, .6), (.42, .5), (.46, .3)], alloy, 40)]     # the housing that the pump's wheel turns in
    cover += [pipe([PUMP + (.3, .02, .1), (THERMO[0] - .1, THERMO[1], PUMP[2] + .12), (THERMO[0] + .22, THERMO[1], PUMP[2] + .12)], [.34, .3, .26], alloy, 32), rod(THERMO, (0, 0, -1), [(0, .3), (.3, .3), (.5, .24)], alloy, 40), flange(THERMO - (0, 0, .1), (0, 0, 1), (1, 0, 0), [(-.5, .12), (-.3, .42), (.1, .4), (.42, .2), (.46, -.1), (.2, -.42), (-.1, -.46), (-.36, -.3)], .1, alloy)]     # the passage from the water inlet to the pump
    # the outline of the pump, and the eyes of its bolts as they lie from its middle
    shell = [(-.5, -.42), (-.1, -.62), (.3, -.6), (.58, -.3), (.62, .2), (.72, .55), (.66, .98), (-.1, 1.02), (-.35, .8), (-.5, .2)]
    shell = [(PUMP[2] + z, PUMP[1] + y) for z, y in shell]
    ears = [(-.56, -.3), (-.5, .62), (.1, -.68), (.66, -.34), (.72, .24)]          # the two at the rear take the long bolts
    cover += [panel(shell, PUMP[0] + .01, PUMP[0] + .2, alloy, .01, 2)]            # the face that the pump and its gasket sit on
    cover = inside.hollow(inside.melt(cover), [panel(shell, PUMP[0] - .6, PUMP[0] + .03, alloy, .02, 2, -.07), *[rod(PUMP + (-.6, y, z), (1, 0, 0), [(0, .14), (.73, .14)]) for z, y in ears], inside.chain_room(-3.4), inside.bulge_room(), rod((-4.4, *CRANK[1:]), (1, 0, 0), [(0, .285), (.6, .285)], n=48), rod((-3.75, 6.15, -.1), (0, 0, 1), [(0, .066), (.9, .066)], n=24), rod(PUMP + (-.2, 0, 0), (1, 0, 0), [(0, .5), (.5, .5), (.58, .42)], n=48)])
    inside.finish(cover, 'timing_cover')

    plate = [(-.3, .12, -.75), (.34, .12, -.7), (.4, .12, .3), (.1, .12, .5), (-.5, .12, .3), (-.55, .12, -.2)]
    mount = [slab([tuple(MOUNT + p) for p in plate], .2, alloy, .12, .03)]
    mount += [loft('m', [[(MOUNT[0] + x, y, z) for x, z in ((a, b), (.32, b), (.32, c), (a, c))] for y, a, b, c in ((6.98, -.42, zs, zs + .16), (6.5, -.12, zs + .04, zs + .2), (5.72, .18, zs + .16, zs + .3))], alloy, 30) for zs in (1.95, 2.72)]     # its two arms
    mount += [loft('m', [[(MOUNT[0] + x, y, z) for x, z in ((a, 2.0), (a + .1, 2.0), (a + .1, 2.85), (a, 2.85))] for y, a in ((6.98, -.3), (6.5, -.02), (5.95, .18))], alloy, 30)]
    mount += [bolt(MOUNT + p, .12, steel) for p in ((.05, .14, -.45), (-.22, .14, .05), (.2, .14, .1))] + [bolt((-4.1, y, z), .11, steel, (-1, 0, 0)) for y, z in ((5.7, 2.2), (5.7, 2.95))] + [pipe([(-3.97, 5.7, z), (-4.09, 5.7, z)], .14, alloy, 20) for z in (2.2, 2.95)]
    mount += [rod(MOUNT + (-.3, -.1, -.28), (0, -1, 0), [(0, .2), (.05, .34), (.12, .41), (1.3, .41), (1.4, .35), (1.55, .35)], dark, 36), crate(MOUNT, (-.95, .1), (-1.95, -1.55), (-.72, .16), rough, .08)]
    bracket = inside.melt(mount)
    line = [(.4, 7.74), (2.55, 7.74), (2.5, 7.15), (2.2, 6.7), (1.75, 6.5), (1.2, 6.5), (.75, 6.7), (.45, 7.15)]
    inside.finish(inside.hollow(bracket, [panel(line, -4.235, -3.5, alloy, .09, 2, .03)]), 'engine_mount')

    c, face = CRANK, .5
    groove = [(face, .7), (face, .74), (face - .03, .76)] + [(face - .045 - .027 * i, .755 if i % 2 == 0 else .71) for i in range(13)] + [(.1, .74), (.08, .7), (.08, .6), (face - .1, .58), (face - .02, .6), (face, .64)]
    turn = lambda profile, mat: loft('t', [[(c[0] - u, c[1] + r * math.cos(t), c[2] + r * math.sin(t)) for u, r in profile] for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)], mat, 30, True)
    wheel = [turn(groove, steel), turn([(.16, .5), (.16, .62), (.28, .62), (.28, .5)], steel), turn([(.1, .135), (.1, .3), (.3, .3), (.34, .26), (.34, .135)], steel)]
    wheel += [loft('w', [[(c[0] - u, c[1] + r * math.cos(t), c[2] + r * math.sin(t)) for u, r in ((.18, .25), (.18, .55), (.27, .55), (.27, .25))] for t in np.linspace(q - .38, q + .38, 9)], steel, 30) for q in np.linspace(.4, .4 + 1.5 * math.pi, 4)]
    wheel += [turn([(-.13, .135), (-.13, .2), (.12, .2), (.12, .135)], steel), rod(c, (-1, 0, 0), [(.3, .17), (.4, .17), (.42, .15)], brass, 32), rod(c, (-1, 0, 0), [(.4, .115), (.52, .115), (.54, .1)], brass, 6)]
    join('crank_pulley', wheel)

    p = PUMP                                                                       # the cap with its electronics, its pins for cooling, and the pipe that the coolant comes in through
    pump = [panel(shell, p[0] - .5, p[0] + .02, alloy, .06), panel(shell, p[0] - .06, p[0] + .02, alloy, .02, 2, -.06)]
    pump += [pipe([(p[0] - .48, y, z), (p[0] - .58, y, z)], .024, alloy, 6) for z in np.arange(p[2] - .36, p[2] + .5, .088) for y in np.arange(p[1] - .44, p[1] + .46, .088) if math.hypot(z - p[2] - .02, y - p[1] + .02) < .5 and not (z > p[2] - .08 and y < p[1] + .06)]
    pump += [block((p[0] - .58, p[0] - .46), (y - .012, y + .012), (p[2] - .06, p[2] + .4), alloy, .004) for y in p[1] + V((-.42, -.24, -.06, .06))] + [block((p[0] - .58, p[0] - .46), (p[1] - .42, p[1] + .07), (z - .012, z + .012), alloy, .004) for z in (p[2] - .06, p[2] + .18, p[2] + .4)]
    pump += [pipe([p + (.12, y, z), p + (-.12, y, z)], .12, alloy, 20) for z, y in ears]
    pump += [crate(p, (-.42, -.12), (.99, 1.06), (.05, .5), label, .01), crate(p, (-.2, .1), (.5, .85), (.7, .9), black, .04), crate(p, (-.16, .06), (.55, .8), (.88, 1.08), soot, .03)]
    join('water_pump', pump)
    for name, some, long in (('water_pump_bolts_long', ears[:2], .35), ('water_pump_bolts_short', ears[2:], .18)):
        join(name, [q for z, y in some for q in (bolt(p + (-.13, y, z), .095, steel, (-1, 0, 0)), pipe([p + (-.12, y, z), p + (-.12 + long, y, z)], .038, steel, 10))])
    edge_ = rounded([(z, y) for z, y in V(shell) + (V((p[2] + .08, p[1] + .1)) - shell) * .07], 2)
    join('water_pump_gasket', [pipe([(p[0] + .02, y, z) for z, y in [*edge_, edge_[0]]], .018, rubber, 8)])

    q, axis = COMPRESSOR, (1, 0, 0)
    comp = [rod(q, axis, [(-1.02, .3), (-.98, .4), (-.9, .47), (-.5, .5), (-.48, .56), (-.36, .56), (-.34, .5), (-.1, .5), (-.08, .56), (.02, .56), (.04, .5), (.62, .5), (.66, .44), (.98, .42), (1.05, .34)], alloy, 48)]
    for t in np.radians((20, 80, 140, 200, 260, 320)):                             # the long bolts that hold its two halves together
        w = V((0, math.cos(t), math.sin(t))) * .56
        comp += [pipe([q + w + (-.75, 0, 0), q + w + (.02, 0, 0)], .09, alloy, 16), bolt(q + w + (-.76, 0, 0), .075, steel, axis if 0 else (-1, 0, 0))]
    comp += [pipe([q + (-1.0, .1 * k, .06), q + (-.5, .42 * k, .2)], .05, alloy, 8) for k in (-1, .2, 1)]
    for c, d in ((SUCTION, V((0, 1., 0))), (DISCHARGE, V((0, 0, 1.)))):            # where the two hoses of the refrigerant are bolted on
        wide = (-.17, .17)
        comp += [crate(c, wide, (-.42, 0), (-.2, .42), alloy, .05) if d[1] else crate(c, wide, (-.18, .4), (-.4, 0), alloy, .05)]
    comp += [crate(q, (-.3, .9), (.38, .64), (.0, .62), alloy, .06), crate(q, (-.32, .92), (.62, .76), (-.02, .64), black, .05), crate(q, (-.28, .0), (.74, .98), (.3, .56), black, .04), crate(q, (.35, 1.05), (.74, .92), (.12, .42), black, .04)] + [bolt(q + (x, .76, z), .05, steel) for x in (-.24, .84) for z in (.05, .57)]
    for x, y in ((-.55, .62), (.8, -.58), (-.3, -.62)):                            # its feet on the block
        comp += [pipe([(q[0] + x, q[1] + y * .9, 2.25), (q[0] + x, q[1] + y * .9, q[2] + .15)], .12, alloy, 20), crate((q[0] + x, q[1] + y * .7, q[2] - .1), (-.1, .1), (-.16, .16), (-.3, .2), alloy, .04), bolt((q[0] + x, q[1] + y * .9, q[2] + .16), .095, steel, (0, 0, 1))]
    comp += [block((q[0] - .68, q[0] + .92), (q[1] + .4, q[1] + .74), (2.28, 2.5), rough, .05)]
    join('ac_compressor', comp)
    socket = q + (1.02, .83, .27)
    join('compressor_cable', [crate(socket, (-.02, .2), (-.1, .1), (-.16, .16), orange, .04), pipe(curve([socket + (.15, 0, 0), socket + (.5, .04, .1), (-.6, 3.95, 3.95), (.6, 4.35, 4.25), (1.7, 5.2, 4.3), (2.3, 6.0, 4.35), (2.35, 6.45, 4.35)]), .1, orange, 18)] + [ring(c_, .1, d_, soot, .05, .02) for c_, d_ in (((-.6, 3.95, 3.95), (1, .3, .2)), ((1.7, 5.2, 4.3), (.6, .7, 0)))])


def small_parts():
    """The dipstick, the PCV valve with its hose, and the fuel rail."""
    wire_clip = lambda c, d, tail_, q: [ring(c, q, d, steel, .012, .014, 32), pipe([V(c) + V(tail_) * q, V(c) + V(tail_) * (q + .1), V(c) + V(tail_) * (q + .15) + V(d) * .035, V(c) + V(tail_) * (q + .19), V(c) + V(tail_) * (q + .15) - V(d) * .035, V(c) + V(tail_) * (q + .1)], .012, steel, 6)]
    PCV = V((-.8, 6.1, 2.6))                                                           # the crankcase ventilation valve is screwed sideways into its housing
    join('pcv_valve', [rod(PCV, (1, 0, 0), [(-.1, .07), (-.06, .085)] + [(-.05 + i * .008, .09 if i % 2 else .08) for i in range(9)], steel, 24), rod(PCV, (1, 0, 0), [(.015, .125), (.1, .125), (.11, .115)], steel, 6), rod(PCV, (1, 0, 0), [(.11, .1), (.14, .1), (.145, .06), (.27, .06), (.28, .07), (.3, .055)], steel, 24)])
    join('pcv_hose', [pipe(curve([PCV + (.15, 0, 0), PCV + (.32, 0, 0), PCV + (.5, -.02, .02), PCV + (.64, -.12, .1), PCV + (.67, -.28, .3), PCV + (.64, -.4, .6), PCV + (.58, -.47, .9), PCV + (.45, -.5, 1.12), STUB + (.16, 0, .0), STUB + (.0, 0, 0), STUB + (-.18, 0, 0)], .07), .092, brown, 20), pipe([STUB + (.06, 0, 0), STUB + (-.2, 0, 0)], .105, brown, 20)] + wire_clip(PCV + (.24, 0, 0), (1., 0, 0), (0, -.94, .34), .094) + wire_clip(STUB + (-.05, 0, 0), (1., 0, 0), (0, -.94, .34), .107))
    rail = [slab([(-2.9, 7.5, 3.09), (.03, 7.5, 3.09), (.03, 7.5, 2.86), (-2.9, 7.5, 2.86)], .19, chrome, .06, .05), slab([(-2.92, 7.34, 3.11), (.05, 7.34, 3.11), (.05, 7.34, 2.84), (-2.92, 7.34, 2.84)], .035, chrome, .06, .01), pipe(curve([(-.02, 7.42, 2.98), (.38, 7.42, 2.95), (.5, 7.36, 2.9), (.5, 7.1, 2.82), (.48, 6.6, 2.7)]), .04, steel, 12)]
    for x in CYLINDERS:                                                                # the fuel rail across the front, and the injectors that lean from it into the head
        rail += [pipe([(x, 7.38, 2.97), (x, 7.27, 2.86)], .105, steel, 24), pipe([(x, 7.3, 2.89), (x, 7.2, 2.79), (x, 7.05, 2.64)], [.08, .08, .06], black, 24), ring((x, 7.225, 2.815), .08, (0, 1, 1), green, .022, .016), block((x + .05, x + .22), (7.16, 7.29), (2.83, 2.97), soot, .03), pipe(curve([(x + .17, 7.22, 2.95), (x + .27, 7.28, 3.06), (x + .32, 7.4, 3.12), (x + .3, 7.55, 3.02), (x + .28, 7.64, 2.86)]), .032, dark, 8)]
    rail += [bolt((x, 7.51, 2.97), .075, steel) for x in (-2.35, -.3)]
    rail += [block((x - .1, x + .1), (7.3, 7.46), (2.62, 2.9), chrome, .03) for x in (MAINS[1], MAINS[3])]     # the feet that hold the rail to the head
    join('fuel_rail', rail)
    way = curve([(-1.95, 3.75, 2.3), (-2.0, 4.0, 2.5), (-2.4, 4.75, 2.66), (-3.0, 5.6, 2.78), (-3.38, 6.3, 2.95), (-3.46, 6.9, 3.06), STICK])
    join('dipstick_guide', [pipe(way, .055, black, 12), ring((-3.46, 6.85, 3.05), .055, (0, 1, .2), steel, .05, .015), slab([(-3.48, 7.05, 3.17), (-3.1, 7.05, 3.22), (-3.1, 6.94, 3.3), (-3.48, 6.94, 3.13)], .03, steel, .03, .004), slab([(-3.1, 5.66, 2.84), (-2.72, 5.66, 2.84), (-2.72, 5.44, 2.84), (-3.1, 5.44, 2.84)], .03, steel, .04, .004)])
    join('dipstick_guide_seal', [ring(way[2], .055, way[3] - way[2], rubber, .02, .012, 20)])
    join('dipstick', [pipe(way[1::2], .018, steel, 5), pipe([STICK + (-.01, 0, 0), STICK + (-.03, .06, .02)], .08, yellow, 14), pipe([STICK + (-.03 + .17 * math.cos(a), .2 + .08 * math.sin(a), .05 + .13 * math.sin(a)) for a in np.linspace(-1.5, 4.7, 26)], .042, yellow, 10)])


# ---- the exhaust gas recirculation: from the exhaust up through the cooler to the valve, and through a pipe into the intake manifold
ALONG = unit((.05, .78, .62))                                                      # the valve's motor looks this way
DOWN = unit((0, -.68, -.73))                                                       # and the cooler runs this way: behind the engine, down to the exhaust
SIDE = V((1., 0, 0))
OVER = np.cross(SIDE, DOWN)                                                        # across the cooler: up and to the front
SEAT = V((1.24, 7.14, 1.92))                                                       # where the cooler meets the valve
COOLANT_OUT = SEAT + DOWN * 1.76 + OVER * .08 + SIDE * .18                         # the lower coolant pipe of the cooler. It looks to the car's left
GAS_END = SEAT + DOWN * 2.52                                                       # and where it meets the exhaust
TUBE_END, TUBE_WAY = SEAT - DOWN * .1 - OVER * 1.34 + SIDE * .17, unit(-DOWN * .26 - OVER * .52)     # where the coolant leaves the cooler's long pipe
VALVE_LUG, COOLER_LUG = V((1.22, 7.09, 2.57)), SEAT + DOWN * 1.11 - OVER * .62 + SIDE * .0                    # the two nuts that hold them to the engine
COOLER_TAB = SEAT + DOWN * .41 + OVER * .55 - SIDE * .14                           # and the bolt
SMALL_PIPE = SEAT - OVER * 1.12 + V((.37, -.04, .06))                               # the small branch of the long pipe
RHOMB = [(-.42, .0), (-.38, .12), (-.1, .26), (.1, .26), (.38, .12), (.42, 0), (.38, -.12), (.1, -.26), (-.1, -.26), (-.38, -.12)]
TRIANGLE = [(-.18, .305), (-.05, .3), (.19, .1), (.33, .075), (.395, -.03), (.33, -.13), (.17, -.13), (.07, -.205), (-.07, -.2), (-.19, -.08), (-.32, -.065), (-.365, .03), (-.33, .11), (-.25, .27)]     # the plate at the intake manifold: two bolts, and a pin in its corner
OVAL = [(-.34, .0), (-.3, .1), (-.12, .15), (0, .17), (.12, .15), (.3, .1), (.34, 0), (.3, -.1), (.12, -.15), (0, -.17), (-.12, -.15), (-.3, -.1)]


def studs(c, a, b):
    """Two studs along the cooler."""
    return [pipe([c + DOWN * a + OVER * u, c + DOWN * b + OVER * u], .045, steel, 12) for u in (-.33, .33)]


def gasket(c, d, long):
    """A thin steel gasket: a raised bead around its hole, and bent tabs that hold it on the flange until it is bolted on."""
    d, a = unit(d), unit(long)
    b = np.cross(d, a)
    tab = lambda u, v, w: loft('t', [[tuple(V(c) + a * (u + s * w[0]) + b * (v + s * w[1]) + d * h + (a * w[1] - b * w[0]) * q) for s, q in ((-.045, 0), (.045, 0), (.045, .012), (-.045, .012))] for h in (.0, .1, .12)], steel, 30)
    return [flange(c, d, long, [(u * 1.03, v * 1.05) for u, v in RHOMB], .014, steel), ring(c, .2, d, chrome, .018, .03)] + [tab(.12, .275, (1, 0)), tab(-.12, -.285, (1, 0)), tab(.3, -.19, (.9, .4))]


def recirculation():
    face = V((1.19, 7.88, 2.46))                                                   # the round face of the valve's motor
    valve = [pipe([face - ALONG * .42, face - ALONG * .1, face - ALONG * .06], [.2, .2, .18], black, 36), pipe([face - ALONG * .08, face - ALONG * .01, face + ALONG * .01], [.12, .12, .09], black, 28), pipe([face, face + ALONG * .035], .035, dark, 14), pipe([face - ALONG * .36, face - ALONG * .3], .235, black, 36)]
    valve += [block((1.1, 1.36), (7.86, 8.12), (2.0, 2.28), black, .04), block((1.14, 1.32), (8.02, 8.2), (1.94, 2.12), soot, .03)] + [pipe(curve([(1.17 + k * .035, 8.12, 1.98), (1.16 + k * .03, 8.16, 1.88), (1.12 + k * .02, 8.12, 1.8)]), .012, c, 6) for k, c in enumerate((green, orange, yellow, label))]
    foot = face - ALONG * .4                                                       # the cast body below the motor
    valve += [rod(foot, -ALONG, [(-.04, .25), (.05, .25), (.07, .21), (.34, .21), (.38, .27)], alloy, 36), crate(foot - ALONG * .2, (-.3, .26), (-.1, .1), (-.16, .16), alloy, .05), flange(SEAT - DOWN * .1, DOWN, OVER, RHOMB, .1, alloy), rod(SEAT - DOWN * .32, DOWN, [(0, .18), (.1, .22), (.24, .26)], alloy, 32)]
    valve += [bolt(foot + V(q), .07, steel, ALONG) for q in ((-.21, .03, .0), (.2, .02, .02), (0, .16, -.17))] + [slab([(.9, 7.5, 2.3), (1.1, 7.5, 2.3), (1.1, 7.5, 1.95), (.9, 7.5, 1.95)], .5, alloy, .08, .04)]
    way = unit((0, -.26, 1))                                                       # the pipe leaves the valve toward the front
    mouth = V((1.1, 7.3, 2.8))
    valve += [pipe([foot - ALONG * .25, V((1.13, 7.34, 2.38)), mouth - way * .05], [.2, .16, .14], alloy, 28), pipe([(1.34, 7.46, 2.34), (1.34, 7.3, 2.42)], .1, alloy, 20), pipe([(1.34, 7.465, 2.338), (1.34, 7.44, 2.35)], .055, dark, 16), flange(mouth - way * .07, way, SIDE, OVAL, .07, alloy)]
    valve += [rod((.99, *VALVE_LUG[1:]), SIDE, [(0, .1), (.23, .1)], alloy, 20), slab([(1.0, 7.3, 2.66), (1.18, 7.3, 2.66), (1.18, 7.3, 2.4), (1.0, 7.3, 2.4)], .18, alloy, .03, .01)] + studs(SEAT, -.02, .22)
    join('egr_valve', valve)

    line = [(-.95 * u, v) for u, v in TRIANGLE]
    rise = unit((0, .78, -.62))
    tube = [flange(mouth + way * .012, way, SIDE, OVAL, .1, stainless), flange(INLET + (.072, 0, 0), SIDE, rise, line, .09, stainless), bent([mouth + way * .05, mouth + way * .36, INLET + (.44, 0, 0), INLET + (.1, 0, 0)], .17, .115, stainless, 28)]
    tube += [ring(mouth + way * .12, .115, way, stainless, .015, .014), ring(INLET + (.175, 0, 0), .115, SIDE, stainless, .015, .014)]
    join('egr_pipe', tube)
    join('egr_pipe_bolts', [bolt(mouth + way * .115 + SIDE * k * .24, .075, steel, way) for k in (-1, 1)] + [bolt(INLET + (.165, 0, 0) + rise * u + np.cross(SIDE, rise) * v, .075, steel, SIDE) for u, v in ((.26, .0), (-.29, -.02))])
    HOLD = INLET + (.165, 0, 0) + rise * .13 + np.cross(SIDE, rise) * .18           # the support of the wiring, held by a bolt beside the pipe
    join('egr_harness_support', [slab([tuple(HOLD + q) for q in ((0, -.06, -.1), (.5, -.16, -.04), (.5, -.18, .1), (0, -.08, .06))][::-1], .02, steel, .04, .004), loft('b', [[tuple(HOLD + (x, a * .78 + b * .62, -a * .62 + b * .78)) for a, b in ((-.09, -.09), (.05, -.09), (.05, .05), (-.09, .05))] for x in (0, .02)], steel, 20)])
    join('egr_harness_support_bolt', [bolt(HOLD + (.022, 0, 0), .06, steel, SIDE)])
    join('egr_pipe_gasket_valve', [flange(mouth, way, SIDE, [(u * 1.03, v * 1.05) for u, v in OVAL], .012, steel)])
    join('egr_pipe_gasket_intake', [ring(INLET + (.066, 0, 0), .14, SIDE, steel, .012, .02, 32)])
    join('egr_valve_gasket', gasket(SEAT + DOWN * .002, DOWN, OVER))
    join('egr_cooler_gasket', gasket(GAS_END - DOWN * .016, DOWN, OVER))

    spot = lambda s, u, v: SEAT + DOWN * s + OVER * u + SIDE * v                   # a point along the cooler, across it, and to the car's left
    def shell(s0, s1, a, b, mat, e=.05):
        return loft('c', [[tuple(spot(s, u * k, v * k)) for u, v in rounded([(-a, -b), (a, -b), (a, b), (-a, b)], 2, .16)] for s, k in ((s0, .93), (s0 + e, 1), (s1 - e, 1), (s1, .93))], mat, 40)
    cooler = [flange(SEAT + DOWN * .018, DOWN, OVER, RHOMB, .07, stainless), pipe([spot(.06, 0, 0), spot(.14, 0, 0), spot(.26, 0, 0)], [.22, .22, .28], stainless, 32)]
    cooler += [shell(.2, 2.12, .33, .2, stainless), shell(.24, .74, .36, .225, stainless), shell(1.5, 1.98, .36, .225, stainless), shell(.48, .56, .375, .235, stainless, .02), shell(1.74, 1.8, .375, .235, stainless, .02)]
    cooler += [loft('e', [[tuple(spot(s, u * k, v * k)) for u, v in rounded([(-.33, -.2), (.33, -.2), (.33, .2), (-.33, .2)], t)] for s, k, t in ((2.08, .97, 3), (2.2, .9, 3), (2.38, .6, 3), (2.45, .58, 3))], stainless, 40), flange(GAS_END - DOWN * .1, DOWN, OVER, RHOMB, .08, stainless)]
    cooler += [loft('e', [[tuple(spot(s, u, v)) for u, v in ((-.37, -.02), (-.34, -.02), (-.34, .02), (-.37, .02))] for s in (.22, 2.1)], stainless, 20), loft('e', [[tuple(spot(s, u, v)) for u, v in ((.34, -.02), (.37, -.02), (.37, .02), (.34, .02))] for s in (.22, 2.1)], stainless, 20)]     # the seam of its two halves
    cooler += [rod(spot(s, u, .195), SIDE, [(0, .04), (.02, .035), (.03, .015)], stainless, 16) for s, u in ((.86, .2), (.86, -.2), (1.12, 0), (1.38, .2), (1.38, -.2))]
    cooler += [rod(spot(.62, .3, 0), OVER, [(0, .14), (.06, .12), (.08, .095), (.36, .095), (.38, .11), (.41, .11), (.43, .095)], stainless, 28), rod(spot(1.76, .08, .18), SIDE, [(0, .15), (.06, .13), (.08, .105), (.34, .105), (.36, .12), (.39, .12), (.4, .1)], stainless, 28)]     # where the coolant goes in and out
    outflow = [spot(.42, -.1, .1), spot(.4, -.5, .1), spot(.16, -.82, .17), spot(-.1, -1.34, .17)]     # it passes the water outlet of the cylinder head on the outside
    cooler += [bent(outflow, .2, .09, stainless, 24), ring(outflow[-1] + unit(outflow[-2] - outflow[-1]) * .05, .09, outflow[-1] - outflow[-2], stainless, .02, .015), pipe([spot(.0, -1.12, .17), SMALL_PIPE], .05, stainless, 14)]
    cooler += [slab([tuple(spot(s, u, v)) for s, u, v in ((.3, .32, -.17), (.3, .32, .13), (.28, .72, .13), (.28, .72, -.17))], .02, black, .06, .004)]
    cooler += [loft('b', [[tuple(spot(s, u, v)) for s, v in ((a, -.05), (b, -.05), (b, -.02), (a, -.02))] for u, a, b in ((-.3, 1.15, 1.5), (-.45, 1.1, 1.38), (-.62, 1.0, 1.22), (-.7, 1.02, 1.2))], stainless, 20), rod(COOLER_LUG + (-.07, 0, 0), SIDE, [(0, .1), (.05, .1)], stainless, 20)]     # its brackets
    cooler += [loft('b', [[tuple(spot(s, u, v)) for s, u in ((.3, .28), (.3, .66), (.38, .7), (.5, .66), (.56, .28))] for v in (-.17, -.145)], stainless, 20)]
    for c, d in ((SEAT + DOWN * .017, -DOWN), (GAS_END - DOWN * .019, DOWN)):           # its open ends, with the thin walls between the passages
        cooler += [pipe([c, c + d * .002], .19, dark, 28)] + [pipe([c + d * .004 + OVER * k - SIDE * w, c + d * .004 + OVER * k + SIDE * w], .008, stainless, 4) for k, w in ((-.14, .125), (-.07, .174), (0, .187), (.07, .174), (.14, .125))]
    join('egr_cooler', cooler)
    join('egr_valve_nuts', [bolt(spot(.1, u, 0), .075, steel, DOWN) for u in (-.33, .33)])
    join('egr_exhaust_nuts', [bolt(spot(2.42, u, 0), .075, steel, -DOWN) for u in (-.33, .33)])
    join('egr_exhaust_studs', studs(SEAT, 2.33, 2.68))
    join('egr_mount_studs', [pipe([c - (a, 0, 0), c + (.1, 0, 0), c + (.105, 0, 0), c + (.16, 0, 0)], [.045, .045, .032, .032], steel, 12) for c, a in ((VALVE_LUG, .3), (COOLER_LUG, .14))])     # their ends are for a Torx socket
    join('egr_mount_nuts', [bolt(c + (.01, 0, 0), .075, steel, SIDE) for c in (VALVE_LUG, COOLER_LUG)])
    join('egr_mount_bolt', [pipe([COOLER_TAB - (.16, 0, 0), COOLER_TAB], .04, steel, 12), bolt(COOLER_TAB + (.01, 0, 0), .07, steel, SIDE)])
    up = spot(.62, .7, 0)
    join('egr_coolant_hoses', [pipe(curve([up - OVER * .2, up, up + OVER * .2, (1.26, 7.72, .98), (1.0, 7.62, 1.1), (.86, 7.55, 1.18)]), .115, rubber, 18), ring(up - OVER * .1, .115, OVER, steel, .04, .012)])


# ---- the intake manifold: one shell with four humps, a seam with ribs, and a neck down to the throttle body
OUTER = [(2.84, 7.1), (2.98, 7.19), (3.18, 7.22), (3.4, 7.17), (3.58, 7.03), (3.7, 6.84), (3.74, 6.64)]             # over a hump: z, y
INNER = [(3.0, 6.84), (3.08, 6.85), (3.18, 6.88), (3.34, 6.9), (3.52, 6.84), (3.66, 6.74), (3.72, 6.64)]         # between two humps
UNDER = [(3.72, 6.45), (3.68, 6.2), (3.5, 6.02), (3.27, 6.02), (3.18, 6.28), (3.12, 6.68)]
hump = lambda x: float(np.clip(max(1 - (abs(x - c) / .4) ** 3.2 for c in CYLINDERS), 0, 1)) ** .7


def section(x):
    """The manifold cut across at x."""
    end = float(np.clip(min(x + 3.27, .3 - x) / .22, 0, 1))
    k, small = hump(x) * float(np.clip(min(x + 3.11, .26 - x) / .08, 0, 1)), .55 + .45 * math.sqrt(1 - (1 - end) ** 2)
    line = [(a[0] * k + b[0] * (1 - k), a[1] * k + b[1] * (1 - k)) for a, b in zip(OUTER, INNER)] + UNDER
    return [(x, 6.6 + (y - 6.6) * small, 3.36 + (z - 3.36) * small) for z, y in line]


def around(c, wide_, thick, d, grow=0, n=36):
    """A rounded outline across the neck."""
    up_ = np.cross(V(d, float) / np.linalg.norm(d), (1, 0, 0))
    ring_ = []
    for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
        a, b = math.cos(t), math.sin(t)
        k = (abs(a) ** 3.5 + abs(b) ** 3.5) ** (-1 / 3.5)
        ring_.append(tuple(V(c) + V((1, 0, 0)) * a * k * (wide_ + grow) + up_ * b * k * (thick + grow)))
    return ring_


def intake():
    """The intake manifold."""
    xs = np.linspace(-3.27, .3, 120)
    parts = [loft('m', [section(x) for x in xs], shiny, 40)]
    parts += [slab([(-3.16, y, 3.8 - d), (-3.02, y, 3.84 - d), (.12, y, 3.84 - d), (.26, y, 3.8 - d), (.26, y, 3.6), (-3.16, y, 3.6)], .035, black, .05, .008) for y, d in ((6.65, 0), (6.38, .03))]     # the two edges of the seam
    parts += [block((x - .012, x + .012), (6.3, 6.64), (3.6, 3.82), black, .005) for x in np.linspace(-3.02, .12, 21)]
    for c in CYLINDERS:                                                                # three fins on each hump, and the rolled edge behind it
        for d, a in ((-.14, .55), (.02, .7), (.17, .6)):
            parts.append(loft('g', [[(c + d + w, 6.66, 3.72), (c + d + w, 6.66, 3.79), (c + d + w * .4, 6.66 + a * .6, 3.69), (c + d + w * .4, 6.66 + a * .62, 3.6)] for w in (-.014, .014)], black, 20))
    edge_line = [section(x) for x in np.linspace(-3.02, .2, 90)]
    parts.append(pipe([(q[1][0], q[1][1] + .012, q[1][2] - .02) for q in edge_line], .03, black, 8))
    flange_ = [slab([(-3.32, 7.12, 3.0), (.58, 7.12, 3.0), (.58, 7.12, 2.945), (-3.32, 7.12, 2.945)], .46, black, .02, .01)]
    own = lambda name, made: join(name, tilt(made, PORT, RAKE))
    for x, y in ((-3.2, 6.86), (MAINS[2], 6.98), (.46, 6.86)):                           # bolts and nuts that hold it to the head. The one on the right holds the guide of the dipstick too
        flange_ += [pipe([(x, y, 2.945), (x, y, 3.12)], .08 if x < -3 else .12, black, 20)]
    for x in (MAINS[1], MAINS[3]):
        flange_ += [pipe([(x, 7.04, 2.945), (x, 7.04, 3.04)], .095, black, 20)]
    for x in CYLINDERS:                                                            # its openings
        flange_ += [loft('o', [stadium(x, 6.9, z, .29, .2) for z in (2.95, 2.942)], dark)]
    parts += tilt(flange_, PORT, RAKE)
    own('intake_bolts', [bolt((x, y, 3.13), .1, steel, (0, 0, 1)) for x, y in ((MAINS[2], 6.98), (.46, 6.86))])
    own('intake_nuts', [bolt((x, 7.04, 3.05), .09, steel, (0, 0, 1)) for x in (MAINS[1], MAINS[3])])
    own('intake_studs', [pipe([(x, 7.04, 2.8), (x, 7.04, 3.22)], .035, steel, 10) for x in (MAINS[1], MAINS[3])])
    own('intake_gasket', [pipe([(a, b, 2.944) for a, b, _ in (lambda q: q + q[:2])(stadium(x, 6.9, 0, .33, .24))], .016, orange, 8) for x in CYLINDERS])
    own('dipstick_guide_bolts', [bolt((-3.2, 6.86, 3.235), .1, steel, (0, 0, 1))]).name = 'dipstick_guide_bolt_upper'
    join('dipstick_guide_bolt_lower', [bolt((-2.79, 5.55, 2.85), .08, steel, (0, 0, 1))])
    parts += [upright(POST[0], POST[2], [(6.9, .16), (7.3, .13), (POST[1], .12), (POST[1], .001)], black, 24), upright(POST[0], POST[2], [(POST[1] - .01, .085), (POST[1] + .012, .085), (POST[1] + .012, .05), (POST[1] - .1, .05), (POST[1] - .1, .001)], steel, 24)]
    parts += [slab([tuple(TAB + p) for p in ((-.2, .04, -.32), (-.17, 0, .1), (0, -.02, .2), (.17, 0, .1), (.2, .04, -.32))], .07, black, .1, .01), upright(TAB[0], TAB[2], [(6.4, .1), (6.525, .1), (6.525, .05), (6.41, .05), (6.41, .001)], steel, 24)]
    parts += [pipe([INLET + (-.35, 0, -.02), INLET + (.0, 0, 0)], .17, black, 24), flange(INLET, SIDE, (0, .78, -.62), [(-u, v) for u, v in TRIANGLE], .06, black), pipe([(.0, 6.45, 3.3), (.36, 6.45, 3.3)], .07, black, 14)]
    # the neck: wide below the humps, then narrow, bent to the front and up to the throttle body, with a grid of ribs
    foot = THROTTLE - BORE * .62
    path = [((-1.45, 6.36, 3.38), 1.66, .34, (0, -1, .02)), ((-1.45, 6.08, 3.37), 1.44, .32, (0, -1, .0)), ((-1.45, 5.78, 3.36), 1.14, .31, (0, -1, .02)), ((-1.45, 5.48, 3.37), .84, .3, (0, -1, .08)), ((-1.45, 5.2, 3.43), .66, .3, (0, -.95, .3)), ((-1.45, 4.94, 3.6), .56, .3, (0, -.7, .7)), ((-1.45, 4.84, 3.86), .53, .32, (0, -.15, 1)), (tuple(foot + (.0, -.5, -.02)), .52, .42, (0, .5, .86)), (tuple(foot - BORE * .2), .5, .47, tuple(BORE)), (tuple(foot - BORE * .05), .5, .48, tuple(BORE))]
    steps = []
    for (c0, a0, b0, d0), (c1, a1, b1, d1) in zip(path, path[1:]):
        steps += [(V(c0) * (1 - t) + V(c1) * t, a0 * (1 - t) + a1 * t, b0 * (1 - t) + b1 * t, unit(V(d0) * (1 - t) + V(d1) * t)) for t in (0, .25, .5, .75)]
    steps.append((foot - BORE * .05, .5, .48, BORE))
    parts.append(loft('n', [around(*q) for q in steps], black, 40))
    level = [tuple(a * (1 - t) + b * t for a, b in zip(steps[i], steps[i + 1])) for i, t in ((0, 0), (2, 0), (4, 0), (6, 0), (8, 0), (10, 0), (12, .0), (14, .0), (16, 0), (18, 0), (20, 0), (22, 0), (24, 0))]
    for c, a, b, d in level:                                                       # level ribs all around
        d = unit(d)
        parts.append(loft('g', [around(c - d * .011, a, b, d, .05), around(c + d * .011, a, b, d, .05)], black, 30))
    for x in np.arange(-1.5, 1.51, .2):                                            # and upright ones, on both sides of it
        for side in (-1, 1):
            row = [(c + (x, 0, 0), np.cross(unit(d), (1, 0, 0)) * side, b) for c, a, b, d in steps[:25] if abs(x) < a - .08]
            if len(row) > 2:
                parts.append(loft('g', [[tuple(c + o * (b + h) + (w, 0, 0)) for w, h in ((-.011, -.05), (-.011, .05), (.011, .05), (.011, -.05))] for c, o, b in row], black, 30))
    for s in (-1, 1):                                                              # the seam along its two edges
        parts.append(pipe([c + (s * (a + .02), 0, 0) for c, a, b, d in steps[:30]], .045, black, 8))
    square = [(a * .52, b * .52) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    parts += aim([flange(foot - BORE * .1, BORE, SIDE, square, .1, black, 2)], THROTTLE, (BORE, TWIST)) + [rod(foot, BORE, [(-.01, .36), (.002, .36)], dark, 48)]
    join('throttle_gasket', [ring(foot, .37, BORE, rubber, .004, .03, 48)])
    parts += [pipe([STUB + (-.62, 0, -.02), STUB + (-.2, 0, 0), STUB + (.05, 0, 0)], [.1, .085, .075], black, 20), ring(STUB + (-.24, 0, 0), .085, (1, 0, 0), black, .03, .02), slab([tuple(STUB + p) for p in ((-.6, .06, .05), (-.25, .06, .05), (-.25, .06, -.25), (-.6, .06, -.25))], .14, black, .03, .01)]
    # beside the flange: the sensor for the pressure in the manifold, and the mouth for the vapor hose below it
    sense = foot + (.72, -.1, .02)
    sensor = aim([crate(sense, (-.3, .2), (-.12, .0), (-.3, .36), black, .05), crate(sense, (-.12, .16), (-.02, .16), (-.16, .14), soot, .04), crate(sense, (.14, .3), (.0, .14), (-.09, .09), black, .03), pipe([sense + (.02, .0, -.22), sense + (.02, .03, -.22)], .06, steel, 20)], THROTTLE, (SIDE, NOD))
    join('intake_pressure_sensor', sensor)
    join('intake_pressure_sensor_bolt', aim([bolt(sense + (.02, .02, .25), .085, steel)], THROTTLE, (SIDE, NOD)))
    join('intake_manifold', parts)
    wire = pipe(curve([sense + q for q in ((.36, .07, 0), (.5, .07, 0), (.75, .0, .04), (1.25, -.16, .08), (1.8, -.1, .0), (2.2, .1, -.2))]), .05, dark, 12)
    join('intake_sensor_wire', aim([crate(sense, (.24, .42), (-.01, .15), (-.1, .1), soot, .03), wire], THROTTLE, (SIDE, NOD)))
    # the valve that lets in the gasoline vapor, hung below the left end of the manifold
    w = V((.52, 5.88, 3.55))
    purge = [rod(w, (0, -1, 0), [(-.2, .17), (-.16, .2), (.12, .2), (.13, .25), (.2, .25)], soot, 32), rod(w, (0, -1, 0), [(.2, .24), (.27, .22), (.3, .12), (.44, .1)], label, 32), pipe([w + (.1, -.08, 0), w + (.44, -.08, 0)], .07, soot, 20), crate(w, (.1, .36), (.04, .2), (-.12, .1), black, .03), slab([tuple(w + p) for p in ((-.16, .24, .1), (.16, .24, .1), (.14, .24, -.1), (-.14, .24, -.1))], .05, brass, .04, .01), block((.36, .4), (6.1, 6.62), (3.16, 3.5), brass, .01), block((.36, .62), (6.1, 6.15), (3.3, 3.62), brass, .01), pipe([(.2, 6.45, 3.3), (.37, 6.45, 3.3)], .1, black, 20)]
    join('purge_valve', purge)
    join('purge_valve_bolt', [bolt((.41, 6.45, 3.3), .08, steel, (1, 0, 0))])
    join('purge_valve_plug', [crate(w, (.37, .56), (.05, .19), (-.1, .08), soot, .03)])
    start = foot + (.5, -.52, .12)
    join('purge_hose', [pipe(curve([w + (0, -.34, 0), w + (0, -.6, .0), w + (-.05, -.95, .12), w + (-.4, -1.24, .4), start + (.35, -.04, .1), start, start - (.12, -.01, .02)]), .13, rubber, 22), pipe(curve([w + (.34, -.08, 0), w + (.6, -.08, 0), w + (.82, -.14, -.1), w + (.92, -.5, -.25), w + (.92, -.9, -.35)]), .1, rubber, 20), ring(w + (0, -.4, 0), .13, (0, 1, 0), steel, .04, .012)])


def throttle():
    """The throttle body, built upright below the point where the air hose ends, and then leaned to the front."""
    low = lambda x, y, z: THROTTLE + (x, y, z)
    plate = lambda y, h, w, mat: slab([tuple(low(a * w, y, b * w)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], h, mat, .12, .02)
    body = [plate(-.5, .12, .5, alloy), loft('t', [[tuple(low(q * math.cos(a), y, q * math.sin(a))) for y, q in ((-.5, .42), (-.42, .4), (.06, .39), (.18, .4), (.2, .415), (.24, .415), (.24, .36), (-.5, .35))] for a in np.linspace(0, 2 * math.pi, 56, endpoint=False)], alloy, 35, True)]
    body += [loft('v', [[tuple(low(.345 * math.cos(a), -.2 + .1 * math.sin(a) + h, .335 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for h in (0, .02)], chrome), pipe([low(-.42, -.19, 0), low(.42, -.19, 0)], .035, steel, 12)] + [bolt(low(x, -.17, 0), .035, steel) for x in (-.15, .15)]     # the throttle plate on its shaft
    for a in (-.4, .4):                                                            # the four long bolts
        for b in (-.4, .4):
            body += [rod(low(a, -.6, b), (0, 1, 0), [(0, .12), (.06, .12), (.1, .1), (.42, .09), (.46, .105)], alloy, 24)]
    gears = [(z, y) for z, y in ((-.66, .12), (-.3, .2), (.3, -.12), (.52, -.5), (.4, -.82), (.05, -.84), (-.3, -.5), (-.7, .05))]     # the housing of its motor and gears, on the car's right side
    wall = [(low(0, y, z)[2], low(0, y, z)[1]) for z, y in gears]
    x = THROTTLE[0]
    body += [panel(wall, x - .74, x - .4, alloy, .03, 2, -.02), panel(wall, x - .86, x - .74, black, .03, 2, -.05), panel(wall, x - .9, x - .84, black, .02, 2, .09), rod(low(-.42, -.18, -.42), SIDE, [(0, .2), (.5, .2), (.56, .15)], alloy, 28), crate(THROTTLE, (-.44, -.3), (-.46, .0), (-.36, .36), alloy, .05)]
    body += [bolt((x - .87, y, z), .045, steel, (-1, 0, 0)) for z, y in V(wall) + (V(wall).mean(0) - V(wall)) * .02]
    hub = low(-.905, -.42, .1)
    body += [pipe([hub + V((0, math.cos(t), math.sin(t))) * .1, hub + V((-.01, math.cos(t), math.sin(t))) * .27], .014, black, 6) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    turned = ((0, 1, 0), TWIST), (SIDE, NOD)
    join('throttle_plug', aim([crate(THROTTLE, (-.86, -.6), (.14, .3), (-.62, -.3), black, .03), crate(THROTTLE, (-.82, -.64), (.28, .34), (-.57, -.35), dark, .01)], THROTTLE, *turned))
    join('throttle_bolts', aim([bolt(low(a, -.13, a), .09, steel) for a in (-.4, .4)], THROTTLE, *turned))
    join('throttle_nuts', aim([bolt(low(a, -.13, -a), .09, steel) for a in (-.4, .4)], THROTTLE, *turned))
    join('throttle_studs', aim([pipe([low(a, -.75, -a), low(a, .02, -a)], .035, steel, 10) for a in (-.4, .4)], THROTTLE, *turned))
    body += [pipe([low(.38, -.19, 0), low(.6, -.19, 0), low(.62, -.19, 0)], [.15, .15, .12], alloy, 24), pipe([low(.61, -.19, 0), low(.64, -.19, 0)], .09, soot, 20), crate(THROTTLE, (-.3, .42), (-.4, .0), (-.66, -.34), alloy, .07)]
    body += [pipe([low(.36, -.08, -.5), low(.5, -.08, -.52)], .075, alloy, 18), pipe([low(.38, -.3, -.46), low(.56, -.3, -.48)], .065, alloy, 18)]
    for o in body:                                                                 # room for the head of the bolt beside the motor
        cut(o, rod(low(-.4, -.13, -.4), (0, 1, 0), [(0, .001), (0, .12), (.8, .12), (.8, .001)], alloy, 24))
    aim(body, THROTTLE, *turned)
    join('throttle_body', body)
    tip = lambda *q: THROTTLE + V((q[0], q[1] * BORE[1] - q[2] * BORE[2], q[1] * BORE[2] + q[2] * BORE[1]))
    a, b = tip(.42, -.08, -.55), tip(.46, -.3, -.5)
    join('throttle_hoses', [pipe(curve([a, a + (.12, .0, -.0), a + (.3, .06, -.04), a + (.7, .02, -.12), a + (1.15, -.02, -.22), (.2, 6.04, 3.22), (.7, 5.98, 3.1), TUBE_END + TUBE_WAY * .25, TUBE_END, TUBE_END - TUBE_WAY * .16]), .11, rubber, 18), ring(TUBE_END - TUBE_WAY * .08, .11, TUBE_WAY, steel, .04, .012), pipe(curve([b, b + (.15, 0, 0), b + (.5, -.06, -.03), b + (.95, -.17, -.18), (.22, 5.74, 3.22), (.75, 5.76, 3.12), (1.3, 5.88, 3.16), (1.62, 6.05, 3.06), (1.66, 6.2, 2.86), SMALL_PIPE + (.1, -.02, .03), SMALL_PIPE, SMALL_PIPE - (.07, -.014, .02)], .07), .085, rubber, 14), ring(SMALL_PIPE + (.0, 0, 0), .085, (.2, -.04, .06), steel, .04, .012), ring(b + (.1, 0, 0), .085, (1, 0, 0), steel, .05, .014), ring(a + (.07, .0, -.0), .095, (1, 0, 0), steel, .04, .012)])


def build():
    cylinder_block()
    front_end()
    small_parts()
    recirculation()
    intake()
    throttle()
