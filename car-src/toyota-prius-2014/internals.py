# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds what runs inside the engine of the 2014 Prius Two: crankshaft, bearings, connecting rods, pistons with their rings, oil pump, both chains with their gears, guides, and tensioners, camshafts, rocker arms, lash adjusters, valves with their springs, gaskets, and seals. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/internals.py OUT_FOLDER

It writes internals.glb. The castings around it are in engine.py, and the points both are measured from in inside.py. Cylinder 1 stands at the top of its compression stroke, and the camshafts, valves, and pistons are where they belong then. The shapes follow drawings of the parts.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from inside import (ARM, BASE, BORE_R, BORE_Z, CAM, CAP_BOLTS, CAP_Y, CAPS, CHAIN, CRANK, CROWN, CYLINDERS, DECK, FACE, FLOOR, GASKET_HOLES, HEAD_BOLTS, COVER_LINE, JOURNAL, MAINS, PHI, PIN, PUMP_BOLTS, PUMP_CHAIN, PUMP_LUG, PUMP_SHAFT, RIM, ROLLER, SEAT_R, STEM, THROW, VALVE, VALVES, WELL_LINES, finish, head_outline, melt, rod, try_carve, valve)
from shapes import block, curve, join, pipe, prism, rounded, unit

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
X, Y, Z = np.eye(3)
steel, dark_steel, forged = m.material('steel', (.52, .52, .53), .5, .34), m.material('steel_dark', (.16, .16, .165), .6, .4), m.material('forged', (.33, .32, .31), .6, .45)
polished, iron, alloy = m.material('chrome', (.72, .73, .75), .8, .16), m.material('crank_iron', (.27, .265, .26), .5, .5), m.material('cast_alloy', (.45, .45, .44), .35, .42)
piston_mat, skirt, shell = m.material('piston', (.58, .58, .58), .45, .35), m.material('piston_skirt', (.07, .072, .078), .1, .6), m.material('bearing', (.56, .55, .52), .5, .3)
copper, nylon, brown = m.material('bearing_back', (.5, .33, .2), .6, .35), m.material('chain_guide', (.05, .045, .04), 0, .45), m.material('guide_plastic', (.16, .1, .055), 0, .5)
rubber, gray_seal, black_seal = m.material('rubber', (.02, .02, .021), 0, .7), m.material('seal_gray', (.3, .3, .31), 0, .6), m.material('seal_black', (.03, .03, .032), 0, .6)
gasket_mat, orange, pink = m.material('gasket_steel', (.4, .41, .42), .6, .4), m.material('mark_orange', (.8, .3, .03), .2, .45), m.material('mark_pink', (.8, .25, .35), .2, .45)
plastic, spring_mat, brass = m.material('plastic', (.028, .028, .03), 0, .5), m.material('spring', (.2, .21, .24), .6, .3), m.material('brass', (.6, .42, .16), .8, .35)

turn = lambda a: V((0, math.cos(a), math.sin(a)))                                  # a direction around the engine's long axis: 0 is up, and more is toward the front, the way the engine turns


# ---- solids as plain points and faces, so that many can go into one object quickly
def solid(rings, closed=False):
    n, k = len(rings[0]), len(rings)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j) for i in range(k if closed else k - 1) for j in range(n)]
    return [p for r in rings for p in r], f + ([] if closed else [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))])


def pack(name, solids, mat, angle=35):
    """One object of many solids."""
    v, f = [], []
    for p, q in solids:
        f += [tuple(i + len(v) for i in t) for t in q]
        v += [m.at(*map(float, t)) for t in p]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return finish(o, name, angle)


def frame(d, along=None):
    """Two directions across d."""
    d = unit(d)
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)) if along is None else V(along, float) - d * (d @ V(along, float))
    u = unit(u)
    return d, u, np.cross(d, u)


def lathe(c, d, profile, n=32, closed=False):
    """Round on the line d from c: (along, radius). With `closed` the profile goes around a hole in the middle."""
    d, u, v = frame(d)
    if closed:
        return solid([[V(c) + d * a + (u * math.cos(t) + v * math.sin(t)) * r for a, r in profile] for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], True)
    return solid([[V(c) + d * a + (u * math.cos(t) + v * math.sin(t)) * max(r, .0005) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for a, r in profile])


def tube(c, d, a0, a1, r0, r1, n=32, e=.006):
    """A bush: from a0 to a1 along d, between two radii."""
    return lathe(c, d, [(a0, r0), (a0, r1 - e), (a0 + e, r1), (a1 - e, r1), (a1, r1 - e), (a1, r0)], n, True)


def slab(c, d, along, line, thick, e=.008):
    """A plate of an outline (along, across) that reaches `thick` along d from c, with small bevels."""
    d, a, b = frame(d, along)
    p = V(line, float)
    mid = p.mean(0)
    far = np.maximum(np.linalg.norm(p - mid, axis=1, keepdims=True), 1e-6)
    put = lambda h, s: [V(c) + d * h + a * u + b * v for u, v in p - (p - mid) / far * s]
    return solid([put(0, e), put(e, 0), put(thick - e, 0), put(thick, e)])


def wire(path, r, n=8):
    p, rings, a = V(path, float), [], None
    for i in range(len(p)):
        d = unit(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])
        a = np.cross(d, Z if abs(d[2]) < .8 else X) if a is None else a - d * (a @ d)
        a = unit(a)
        b = np.cross(d, a)
        rings.append([p[i] + r * (a * math.cos(t) + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return solid(rings)


def half(c, d, up, a0, a1, r0, r1, n=18, gap=.01, turn_=math.pi / 2):
    """Half of a bush: the shell of a bearing on the side `up`."""
    d, u, v = frame(d, up)
    return solid([[V(c) + d * a + (u * math.cos(t) + v * math.sin(t)) * r for a, r in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))] for t in np.linspace(-turn_ + gap, turn_ - gap, n)])


def screw(c, up, r, long, head='hex', high=None):
    """A bolt with its head at c and its shank going down from there. Heads: hex with a flange, or round with twelve points."""
    up = unit(up)
    out_ = [lathe(c, -up, [(0, r), (long - .02, r), (long, r * .7)], 12)]
    if head == 'hex':
        h = high or r * 1.5
        return out_ + [lathe(c, up, [(0, r * 2.1), (h * .22, r * 2.05), (h * .3, r * 1.7)], 18), lathe(c, up, [(h * .2, r * 1.66), (h * .95, r * 1.66), (h, r * 1.45)], 6)]
    h = high or r * 1.9
    d, u, v = frame(up)
    star = lambda k: [(u * math.cos(t) + v * math.sin(t)) * r * 1.7 * k * (1 if i % 2 else .88) for i, t in enumerate(np.linspace(0, 2 * math.pi, 24, endpoint=False))]
    return out_ + [lathe(c, up, [(0, r * 1.95), (h * .2, r * 1.95), (h * .25, r * 1.8)], 24), solid([[V(c) + d * a + q for q in star(k)] for a, k in ((h * .2, 1), (h * .93, 1), (h, .9))])]


# ---- the crankshaft. Its pins 1 and 4 stand up, 2 and 3 down
LINE = lambda x: V((x, CRANK[1], CRANK[2]))
ANGLE = (0, math.pi, math.pi, 0)
MAIN_R, PIN_R = .48 / 2, .44 / 2
PINS = [LINE(x) + turn(a) * THROW for x, a in zip(CYLINDERS, ANGLE)]


def web(x0, x1, a):
    """A cheek of the crankshaft with its counterweight."""
    up, side = turn(a), turn(a + math.pi / 2)
    line = [up * THROW + (up * math.cos(t) + side * math.sin(t)) * .28 for t in np.linspace(-1.75, 1.75, 17)]
    line += [up * -.021 + side * .309] + [(up * math.cos(t) + side * math.sin(t)) * .624 for t in np.linspace(math.radians(118), math.radians(242), 21)] + [up * -.021 - side * .309]
    line = V(line)
    mid = line.mean(0)
    at = lambda x, k: [LINE(x) + mid + (q - mid) * k for q in line]
    e = .0128
    return solid([at(x0, .965), at(x0 + e, 1), at(x1 - e, 1), at(x1, .965)])


crank = [lathe(LINE(0), X, [(FACE - .555, .05), (FACE - .555, .12), (FACE - .54, .134), (FACE - .01, .134), (FACE, .165), (FACE + .2, .17), (FACE + .25, .2), (MAINS[0] - .138, .2), (MAINS[0] - .133, .27), (MAINS[0] - .112, .27), (MAINS[0] - .107, MAIN_R), (MAINS[0] + .139, MAIN_R)], 48)]
for i, x in enumerate(CYLINDERS):
    a, b = MAINS[i], MAINS[i + 1]
    crank += [web(a + .133, x - .117, ANGLE[i]), web(x + .117, b - .133, ANGLE[i]), lathe(PINS[i], X, [(-.139, PIN_R + .021), (-.115, PIN_R + .0128), (-.107, PIN_R), (.107, PIN_R), (.115, PIN_R + .0128), (.139, PIN_R + .021)], 40)]
    if i < 3:
        crank += [lathe(LINE(b), X, [(-.149, MAIN_R + .021), (-.117, MAIN_R), (.117, MAIN_R), (.149, MAIN_R + .021)], 48)]
crank += [lathe(LINE(0), X, [(MAINS[-1] - .149, MAIN_R + .021), (MAINS[-1] - .117, MAIN_R), (.468, MAIN_R), (.469, .3), (.474, .3), (.475, .4), (.588, .4), (.6, .388)], 64)]
crank = pack('crankshaft', crank, iron, 30)
for t in np.linspace(0, 2 * math.pi, 8, endpoint=False):                           # the threads for the flywheel, the centre hole, and the thread for the pulley bolt
    h = rod(LINE(.45) + turn(t) * .28, X, [(0, .048), (.3, .048)], iron, 12)
    try_carve(crank, h, 'DIFFERENCE')
    bpy.data.objects.remove(h)
for c, r, l in ((LINE(.5), .13, .3), (LINE(FACE - .7), .062, .62)):
    h = rod(c, X, [(0, r), (l, r)], iron, 24)
    try_carve(crank, h, 'DIFFERENCE')
    bpy.data.objects.remove(h)
for i, x in enumerate(CYLINDERS):                                                  # the oil holes in the pins and bearings
    for c, d in ((PINS[i], turn(ANGLE[i] + .9)), (LINE(MAINS[i]), turn(.6))):
        h = rod(c, d, [(.107, .0149), (.427, .0149)], iron, 10)
        try_carve(crank, h, 'DIFFERENCE')
        bpy.data.objects.remove(h)
finish(crank, 'crankshaft', 30)

GAP = .002                                                                         # so that faces that touch don't lie in the same place
pack('main_bearings', [half(LINE(x), X, s, -.107, .107, MAIN_R + GAP, .261) for x in MAINS for s in (Y, -Y)], shell)
pack('thrust_washers', [half(LINE(MAINS[2] + s * .12), X, Y, -.0123, .0123, .264, .347) for s in (-1, 1)], copper)
caps = []
for x in MAINS:
    edge = [(-GAP, .267), (-GAP, .501), (-.32, .501), (-.384, .448), (-.427, .32), (-.469, .235), (-.469, -.235), (-.427, -.32), (-.384, -.448), (-.32, -.501), (-GAP, -.501), (-GAP, -.267)]
    inner = [(-.267 * math.sin(t), -.267 * math.cos(t)) for t in np.linspace(.03, math.pi - .03, 21)]
    o = prism([(CRANK[1] + y, CRANK[2] + z) for y, z in edge + inner], 'x', x - .107, x + .107)
    o.data.materials.append(iron)
    caps.append(o)
join('main_bearing_caps', caps)
finish(bpy.data.objects['main_bearing_caps'], 'main_bearing_caps', 30)
pack('main_bearing_cap_bolts', sum((screw(LINE(x) + (0, -.395, s * .389), -Y, .05, .854, 'star') for x in MAINS for s in (-1, 1)), []), dark_steel)

# ---- the connecting rods with their pistons
ROD = math.hypot(DECK - .01 - CROWN - CRANK[1] - THROW, BORE_Z - CRANK[2])           # from eye to eye, so that the pistons end just below the head
WRISTS = []                                                                        # the piston pins
for p in PINS:
    z = BORE_Z - p[2]
    WRISTS.append(V((p[0], p[1] + math.sqrt(ROD ** 2 - z * z), BORE_Z)))
BIG, SMALL = .272, .137                                                            # the eyes of the rods from outside
rods, rod_caps, rod_bolts, rod_shells, bushes = [], [], [], [], []
for p, w in zip(PINS, WRISTS):
    d, a, b = frame(w - p, Z)                                                      # d up the rod, a to the front
    b = X
    at = lambda h, u, x: p + d * h + a * u + b * x
    # the lower eye as an arch with shoulders for the bolts
    arch = [(.2363 * math.sin(t), .2363 * math.cos(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 21)]
    top = [(.376, 0), (.376, .096), (.368, .123), (.347, .144), (.315, .165), (.283, .192), (.251, .224), (.213, .267), (.171, .315), (.128, .352), (-.128, .352), (-.171, .315), (-.213, .267), (-.251, .224), (-.283, .192), (-.315, .165), (-.347, .144), (-.368, .123), (-.376, .096), (-.376, 0)]
    both = top + arch
    rods.append(solid([[at(h + GAP, u, x) for u, h in both] for x in (-.105, .105)]))
    low = [(.376, 0), (.376, -.123), (.357, -.142), (.267, -.146)] + [(.312 * math.cos(a), -.312 * math.sin(a)) for a in np.radians(np.linspace(34, 146, 15))] + [(-.267, -.146), (-.357, -.142), (-.376, -.123), (-.376, 0)]
    rod_caps.append(solid([[at(h - GAP, u, x) for u, h in low + [(-q, -r) for q, r in arch[::-1]]] for x in (-.105, .105)]))
    # the shank: an I across, thinner toward the top
    sect = lambda wide, flat, web_, lip: [(-wide, -flat), (-wide, flat), (-wide + lip, flat), (-wide + lip * 1.3, web_), (wide - lip * 1.3, web_), (wide - lip, flat), (wide, flat), (wide, -flat), (wide - lip, -flat), (wide - lip * 1.3, -web_), (-wide + lip * 1.3, -web_), (-wide + lip, -flat)]
    rods.append(solid([[at(h, u, x) for u, x in sect(wd, fl, wb, .034)] for h, wd, fl, wb in ((.32, .16, .091, .053), (.384, .13, .085, .032), (.533, .115, .079, .023), (1.06, .087, .07, .021), (1.2, .083, .068, .023), (1.275, .096, .07, .053))]))
    rods.append(tube(w, X, -.107, .107, .1136, SMALL, 40))
    bushes.append(tube(w, X, -.106, .106, .1019, .113, 32, .0021))
    for s in (-1, 1):
        rod_bolts += screw(at(-.144, s * .309, 0), -d, .035, .427, 'star')
        rod_shells.append(half(p, X, d * s, -.091, .091, PIN_R + GAP, .2353))
pack('connecting_rods', rods, forged, 30)
pack('connecting_rod_bushes', bushes, copper)
pack('connecting_rod_caps', rod_caps, forged, 30)
pack('connecting_rod_bolts', rod_bolts, dark_steel)
pack('connecting_rod_bearings', rod_shells, shell)

pistons, skirts, rings_, pins_, snaps = [], [], [], [], []
R = BORE_R - .0043
for w in WRISTS:
    o = V((w[0], w[1] + CROWN, BORE_Z))                                            # the middle of the top's edge
    # top with a low dome and the ring grooves, hollow from below
    groove = lambda y, h: [(-y, R - .0021), (-y - .0011, R - .034), (-y - h + .0011, R - .034), (-y - h, R - .0021)]
    shape = [(.0192, .0005), (.0171, .213), (.0064, .309), (0, .352), (-.0021, R - .0128), (-.0107, R - .0053)] + groove(.059, .0133) + groove(.107, .0133) + groove(.155, .023) + [(-.203, R - .0021), (-.208, R - .021), (-.208, .32), (-.139, .288), (-.091, .213), (-.085, .0005)]
    body = pack('p', [lathe(o, Y, shape, 72)], piston_mat, 30)
    for side, r in ((1, SEAT_R[1]), (-1, SEAT_R[-1])):                             # the pockets for the valves
        for e in (-PIN, PIN):
            c = valve(w[0] + e, side)
            t = rod(V((c[0], o[1] + .0128, c[2] + side * .0128)), STEM[side], [(-.0192, r * 1.02), (.32, r * 1.02)], piston_mat, 32)
            try_carve(body, t, 'DIFFERENCE')
            bpy.data.objects.remove(t)
    finish(body, 'p', 30)
    pistons.append(body)
    # bosses for the pin, and the two skirts
    for s in (-1, 1):
        pistons.append(pack('p', [tube(w, X, *sorted((s * .123, s * .32)), .1019, .16, 32), solid([[w + X * (s * x) + (0, h, z) for x, z in ((.133, -zz), (.288, -zz), (.288, zz), (.133, zz))] for h, zz in ((.075, .149), (.139, .213))])], piston_mat))
        ring_ = lambda y, t0, r0, r1: [[o + (r * math.sin(t), y, s * r * math.cos(t)) for r in (r0, r1)] for t in np.linspace(-t0, t0, 17)]
        pieces = []
        for (y0, w0), (y1, w1) in (((-.203, .875), (-.32, .854)), ((-.32, .854), (-.469, .704)), ((-.469, .704), (-.533, .533))):
            A, B = ring_(y0, w0, R - .032, R - .0011), ring_(y1, w1, R - .032, R - .0011)
            n = len(A)
            v = [q for g in (A, B) for pair in g for q in pair]                     # A inner/outer pairs, then B
            I = lambda g, i, k: g * 2 * n + 2 * i + k
            f = []
            for i in range(n - 1):
                f += [(I(0, i, 1), I(0, i + 1, 1), I(1, i + 1, 1), I(1, i, 1)), (I(0, i, 0), I(1, i, 0), I(1, i + 1, 0), I(0, i + 1, 0)), (I(0, i, 0), I(0, i + 1, 0), I(0, i + 1, 1), I(0, i, 1)), (I(1, i, 0), I(1, i, 1), I(1, i + 1, 1), I(1, i + 1, 0))]
            f += [(I(0, 0, 0), I(0, 0, 1), I(1, 0, 1), I(1, 0, 0)), (I(0, n - 1, 0), I(1, n - 1, 0), I(1, n - 1, 1), I(0, n - 1, 1))]
            pieces.append((v, f))
        skirts.append(pack('k', pieces, skirt, 50))
        for e in (-1, 1):                                                          # walls from the skirts to the bosses
            pistons.append(pack('p', [solid([[w + (e * .213 + q, h, zz) for q, h in ((-.021, .107), (.021, .107), (.021, -.117), (-.021, -.117))] for zz in (s * .107, s * (R * .83))])], piston_mat))
    for y, h, gap, mat in ((.059, .0133, .64, polished), (.107, .0133, .64 + math.pi / 2, dark_steel), (.155, .023, .64, polished)):
        rings_.append(pack('g', [solid([[o + (r * math.cos(t), -y - k, r * math.sin(t)) for r, k in ((BORE_R - .034, .0011), (BORE_R - .0005, .0011), (BORE_R - .0005, h - .0011), (BORE_R - .034, h - .0011))] for t in np.linspace(gap + .012, gap + 2 * math.pi - .012, 90)])], mat))
    pins_.append(lathe(w, X, [(-.293, .053), (-.293, .096), (-.288, .1008), (.288, .1008), (.293, .096), (.293, .053)], 40, True))
    for s in (-1, 1):
        snaps.append(wire([w + X * s * .304 + turn(t) * .099 for t in np.linspace(.4, 2 * math.pi - .1, 30)], .0064, 6))
join('pistons', pistons + skirts)
join('piston_rings', rings_)
pack('piston_pins', pins_, polished)
pack('piston_pin_snap_rings', snaps, dark_steel)

# ---- the oil nozzles that cool the pistons from below
nozzles = []
for x in CYLINDERS:
    c = V((x + .256, 4.75, BORE_Z + .384))
    nozzles += [slab(c, -Y, X, rounded([(-.085, -.059), (.107, -.059), (.107, .059), (-.085, .059)]), .032)] + screw(c + (.053, -.032, 0), -Y, .027, .128, 'star') + [lathe(c - (.043, .021, 0), -Y, [(0, .037), (.053, .037), (.064, .027)], 16), wire(curve([c - (.043, .064, 0), c + (-.064, -.107, -.032), c + (-.139, -.085, -.096), c + (-.181, .032, -.139)], .021), .0139)]
pack('oil_nozzles', nozzles, steel)

# ---- what sits on the front end of the crankshaft
SPROCKET, GEAR = .205, .41                                                         # the chain runs at these radii around the crankshaft and the camshafts
PITCH = 2 * GEAR * math.sin(math.pi / 36)


def toothed(c, r, n, half_, bore, depth=.028, start=0.0):
    """A chain wheel across the car: teeth on the radius r."""
    rim = []
    for i in range(n):
        for f, k in ((-.5, -depth), (-.22, -depth * .75), (-.1, depth * .62), (.1, depth * .62), (.22, -depth * .75)):
            rim.append((start + (i + .5 + f) * 2 * math.pi / n, r + k))
    return solid([[V(c) + X * x + turn(t) * q for x, q in ((-half_, bore), (-half_, k - .006), (-half_ + .008, k), (half_ - .008, k), (half_, k - .006), (half_, bore))] for t, k in rim], True)


keys = [slab(LINE(x) + turn(0) * .12, Y, X, [(-.055, -.02), (.055, -.02), (.055, .02), (-.055, .02)], .038, .003) for x in (FACE - .07, CHAIN - .02)]
pack('crank_keys', keys, steel)
plate = []
for i in range(36):                                                                # 34 teeth, and a gap where two are missing
    a = i * 2 * math.pi / 36
    k = .40 if i > 33 else .43
    plate += [(a - .05, .4), (a - .04, k), (a + .04, k), (a + .05, .4)]
o = pack('crank_sensor_plate', [solid([[LINE(-3.615) + X * x + turn(t + 2.2) * r for x, r in ((-.01, .137), (-.01, k), (.01, k), (.01, .137))] for t, k in plate], True)], steel, 30)
for t in np.linspace(0, 2 * math.pi, 8, endpoint=False):
    h = rod(LINE(-3.7) + turn(t + .3) * .28, X, [(0, .05), (.2, .05)], steel, 20)
    try_carve(o, h, 'DIFFERENCE')
    bpy.data.objects.remove(h)
finish(o, 'crank_sensor_plate')
pack('oil_pump_drive_gear', [toothed(LINE(PUMP_CHAIN), .19, 19, .02, .137, .02), tube(LINE(0), X, PUMP_CHAIN - .042, -3.627, .137, .168)], dark_steel)
pack('crank_sprocket', [toothed(LINE(CHAIN), SPROCKET, 18, .022, .137), tube(LINE(0), X, CHAIN - .083, CHAIN + .06, .137, .175)], dark_steel)


# ---- the chains: links of plates on rollers, along a closed line
def along(line, n):
    """n points at equal distances along a closed line."""
    p = V(list(line) + [line[0]])
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, way[-1], n, endpoint=False)
    return np.stack([np.interp(t, way, p[:, i]) for i in range(3)], 1), way[-1]


def chain(name, line, pitch, wide, high, mat, marks=()):
    _, length = along(line, 10)
    n = 2 * round(length / pitch / 2)
    p, _ = along(line, n)
    plates, rollers, colored = [], [], {}
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        d = unit(b - a)
        v = np.cross(X, d)
        L = np.linalg.norm(b - a)
        link = [a + (d * math.cos(t) + v * math.sin(t)) * high for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 7)] + [a + d * L / 2 - v * high * .72] + [b + (d * math.cos(t) + v * math.sin(t)) * high for t in np.linspace(-math.pi / 2, math.pi / 2, 7)] + [a + d * L / 2 + v * high * .72]
        x = wide if i % 2 else wide - .014
        where = plates
        for spot, color in marks:
            if np.linalg.norm((a + b) / 2 - spot) < L * .55 and color not in colored:
                where = colored.setdefault(color, [])
        for s in (-1, 1):
            where.append(solid([[q + X * s * (x + h) for q in link] for h in (0, .011)]))
        rollers += [lathe(a, X, [(-wide + .012, high * .62), (wide - .012, high * .62)], 10), lathe(a, X, [(-wide - .016, high * .36), (wide + .016, high * .36)], 8)]
    parts = [pack('c', plates, mat, 30), pack('c', rollers, steel, 50)] + [pack('c', q, c, 30) for c, q in colored.items()]
    return join(name, parts)


def tangent(c0, r0, c1, r1):
    """Where a line from wheel 0 to wheel 1 touches them, with both on its right side as it goes around clockwise: the two angles are the same."""
    d = V(c1)[1:] - V(c0)[1:]
    far, a = np.linalg.norm(d), math.atan2(d[1], d[0])                             # the angle from up toward the front
    return a - math.acos((r0 - r1) / far)


IN, EX = V((CHAIN, *CAM[1][1:])), V((CHAIN, *CAM[-1][1:]))
low = LINE(CHAIN)
a1, a2, a3 = tangent(EX, GEAR, IN, GEAR), tangent(IN, GEAR, low, SPROCKET), tangent(low, SPROCKET, EX, GEAR)
sweep = lambda c, r, a, b: [V(c) + turn(t) * r for t in np.linspace(a, a + (b - a) % (2 * math.pi), 40)]
top_run, tight, slack = (EX + turn(a1) * GEAR, IN + turn(a1) * GEAR), (IN + turn(a2) * GEAR, low + turn(a2) * SPROCKET), (low + turn(a3) * SPROCKET, EX + turn(a3) * GEAR)


def run(ends, bulge, n=40):
    """A stretch of chain between two wheels, pressed aside in its middle."""
    a, b = ends
    d = unit(b - a)
    side = np.cross(X, d)
    return [a + (b - a) * t + side * bulge * 4 * t * (1 - t) for t in np.linspace(0, 1, n)[1:-1]]


TIGHT, SLACK = .03, .1
main = sweep(EX, GEAR, a3, a1) + run(top_run, 0) + sweep(IN, GEAR, a1, a2) + run(tight, TIGHT) + sweep(low, SPROCKET, a2, a3) + run(slack, SLACK)
chain('timing_chain', main, PITCH, .03, .031, dark_steel, ((EX + turn(0) * GEAR, orange), (IN + turn(0) * GEAR, orange), (low + turn(0) * SPROCKET, pink), (low + turn(1.0) * SPROCKET, pink)))
c0, c1 = LINE(PUMP_CHAIN), V((PUMP_CHAIN, *PUMP_SHAFT[1:]))
b1, b2 = tangent(c0, .19, c1, .19), tangent(c1, .19, c0, .19)
runs = (c0 + turn(b1) * .19, c1 + turn(b1) * .19), (c1 + turn(b2) * .19, c0 + turn(b2) * .19)
chain('oil_pump_chain', sweep(c0, .19, b2, b1) + run(runs[0], 0) + sweep(c1, .19, b1, b2) + run(runs[1], -.02), 2 * .19 * math.sin(math.pi / 19), .024, .026, dark_steel, ((c0 + turn(-math.pi / 2) * .19, orange), (c1 + turn(0) * .19, orange)))


def strip(line, off0, off1, x0, x1):
    """A band that follows a line of chain at a distance from it, on its outer side."""
    p = V(line)
    out_ = []
    for i in range(len(p)):
        d = unit(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])
        n = np.cross(d, X)
        o0, o1 = (q[i] if hasattr(q, '__len__') else q for q in (off0, off1))
        out_.append([p[i] + n * o + X * x for o, x in ((o0, x0 - CHAIN), (o1, x0 - CHAIN), (o1, x1 - CHAIN), (o0, x1 - CHAIN))])
    return solid(out_)


outer = lambda ends, bulge, t0, t1, n=40: [q for q, t in zip([ends[0]] + run(ends, bulge, 200) + [ends[1]], np.linspace(0, 1, 200)) if t0 <= t <= t1][::200 // n]
# ---- the fixed guide in front, on the tight side, with two bolts
g = outer(tight, TIGHT, .1, .9)
bulk = [.05 + .05 * math.sin(math.pi * t) for t in np.linspace(0, 1, len(g))]
guide = [pack('g', [strip(g, .034, .05, CHAIN - .045, CHAIN + .045)], nylon), pack('g', [strip(g, .05, V(bulk) + .035, CHAIN - .03, CHAIN + .045), strip(g, -.05, V(bulk) + .035, CHAIN + .046, CHAIN + .062)], dark_steel)]
spots = [g[int(len(g) * k)] + unit(np.cross(unit(tight[1] - tight[0]), X)) * .085 for k in (.22, .86)]
guide += [pack('g', [lathe(V((FACE, *q[1:])), -X, [(.0, .07), (.12, .07), (.13, .062)], 24) for q in spots], dark_steel)]
join('chain_damper_1', guide)
pack('chain_damper_1_bolts', sum((screw(V((FACE - .13, *q[1:])), -X, .036, .3) for q in spots), []), steel)
# ---- the guide between the two camshaft gears, on top
g = [top_run[0] * (1 - t) + top_run[1] * t for t in np.linspace(.2, .8, 14)]
mid = (top_run[0] + top_run[1]) / 2                                                # the middle of the chain's upper run
bridge = [pack('g', [strip(g, .034, .05, CHAIN - .04, CHAIN + .045)], nylon), pack('g', [strip(g, .05, .062, CHAIN - .04, CHAIN + .16)], steel)]
bridge += [pack('g', [slab(V((CHAIN + .16, mid[1] + .061, mid[2])), X, Z, rounded([(-.2, 0), (.2, 0), (.2, .12), (.15, .3), (-.15, .3), (-.2, .12)]), .03)], steel)]
join('chain_damper_2', bridge)
feet = [V((CHAIN + .16, mid[1] - .16, mid[2] + s * .09)) for s in (-1, 1)]
pack('chain_damper_2_bolts', sum((screw(q, -X, .03, .32) for q in feet), []), steel)
# ---- the slipper: it swings on a pin at its foot, and the tensioner presses on its back
g = outer(slack, SLACK, .2, .88)
k = np.linspace(0, 1, len(g))
back = V([.1 + .085 * math.sin(math.pi * min(t * 1.05, 1)) ** .8 for t in k])
slip = [pack('s', [strip(g, .034, .05, CHAIN - .045, CHAIN + .045)], nylon), pack('s', [strip(g, .05, .066, CHAIN - .04, CHAIN + .04), strip(g, back - .018, back, CHAIN - .04, CHAIN + .04)], brown)]
ribs = []
for i in range(0, len(g) - 2, 3):                                                  # the ribs that cross between its face and its back
    n0, n1 = (np.cross(unit(V(g[min(j + 1, len(g) - 1)]) - g[max(j - 1, 0)]), X) for j in (i, i + 2))
    for a, b in ((g[i] + n0 * .06, g[i + 2] + n1 * back[i + 2]),):
        d = unit(b - a)
        v = np.cross(X, d)
        ribs.append(solid([[q + v * s + X * x for s, x in ((-.006, -.036), (.006, -.036), (.006, .036), (-.006, .036))] for q in (a, b)]))
foot = V(g[0]) + np.cross(unit(V(g[1]) - g[0]), X) * .112
slip += [pack('s', ribs, brown), pack('s', [tube(foot, X, -.045, .045, .034, .07, 24)], brown)]
join('chain_slipper', slip)
pack('chain_slipper_pin', [lathe(V((FACE + .1, *foot[1:])), -X, [(0, .032), (.38, .032), (.39, .025)], 20)], steel)
# ---- the tensioner: screwed into the rear of the timing chain cover, its plunger pushes the slipper to the front
BACK = V((-3.75, 6.15, .165))
j = int(np.argmin([abs(q[1] - BACK[1]) for q in g]))
touch = g[j][2] - back[j] - .004
tension = [slab(BACK, -Z, Y, rounded([(-.17, 0), (-.1, .085), (.1, .085), (.17, 0), (.1, -.085), (-.1, -.085)], 2, .2), .035), lathe(BACK - Z * .03, -Z, [(0, .06), (.03, .058), (.05, .03)], 24), lathe(BACK, Z, [(0, .062), (touch - BACK[2] - .09, .062), (touch - BACK[2] - .085, .05)], 28)]
tension = [pack('t', tension, alloy), pack('t', [lathe(V((BACK[0], BACK[1], touch)), -Z, [(0, .03), (.01, .038), (.3, .038)], 20)] + [lathe(V((BACK[0], BACK[1], touch - .1 + i * .016)), -Z, [(0, .038), (.008, .042), (.009, .038)], 20) for i in range(5)], steel), pack('t', [slab(V((BACK[0] - .05, BACK[1] - .03, touch - .13)), X, Z, rounded([(-.05, -.02), (.06, -.02), (.06, .03), (-.05, .03)]), .1)], dark_steel)]
join('chain_tensioner', tension)
pack('chain_tensioner_nuts', sum(([lathe(BACK + (0, s * .135, -.035), -Z, [(0, .05), (.01, .05)], 16), lathe(BACK + (0, s * .135, -.04), -Z, [(0, .042), (.045, .042), (.05, .035)], 6), lathe(BACK + (0, s * .135, .12), -Z, [(0, .024), (.24, .024)], 12)] for s in (-1, 1)), []), steel)
pack('chain_tensioner_gasket', [solid([[BACK + Z * (h + .001) + Y * u * f + X * v * f for f, h in ((1.02, 0), (1.02, .012), (.0, .012), (.0, 0))] for u, v in rounded([(-.17, 0), (-.1, .085), (.1, .085), (.17, 0), (.1, -.085), (-.1, -.085)], 2, .2)], True)], gasket_mat)
# ---- the sprung plate that keeps the oil pump's chain tight
q = (runs[1][0] + runs[1][1]) / 2
n = unit(np.cross(unit(runs[1][1] - runs[1][0]), X))
d = unit(runs[1][0] - runs[1][1])
pivot = q + n * .2 + d * .14
line = [q - d * .2 + n * .05, q - d * .1 + n * .05, q + n * .047, q + d * .1 + n * .05, q + d * .18 + n * .07, pivot + d * .07 + n * .0, pivot + d * .05 + n * .06, pivot - d * .02 + n * .075, pivot - d * .08 + n * .05, q - d * .05 + n * .16, q - d * .16 + n * .12, q - d * .22 + n * .07]
pack('oil_chain_tensioner', [solid([[V((PUMP_CHAIN + x, *p[1:])) for p in line] for x in (-.035, .03)])], nylon)
pack('oil_chain_tensioner_bolt', screw(V((PUMP_CHAIN - .036, *pivot[1:])), -X, .026, .16), steel)
pack('oil_chain_tensioner_spring', [wire([V((PUMP_CHAIN + .038 + .01 * i / 12, *pivot[1:])) + turn(i * math.pi / 6) * .05 for i in range(46)] + [V((PUMP_CHAIN + .08, *pivot[1:])) + turn(45 * math.pi / 6) * .13], .007, 6)], spring_mat, 64)

# ---- the oil pump with its pickup, in front of the first bearing
P = V((0, *PUMP_SHAFT[1:]))
ROT = V((-3.49, *(PUMP_SHAFT[1:])))                                                # the middle of its rotors
case = rounded([(-.27, -.1), (-.26, .16), (-.1, .28), (.05, .26), (.09, .17), (.2, .14), (.28, .04), (.28, -.08), (.2, -.27), (-.02, -.33), (-.2, -.27)], 2)
pump = [slab(ROT + X * .07, -X, Y, case, .14), lathe(ROT - X * .07, -X, [(0, .15), (.02, .13), (.03, .09), (.055, .085), (.06, .07)], 32)]
pump += [lathe(ROT + V((-.05, u, v)), X, [(0, .055), (.11, .055)], 20) for u, v in ((.24, .09), (.24, -.17), (-.24, .17), (-.27, -.16), (-.03, .27))]
sleeve = [lathe(ROT + (.025, -.18, .1), unit((0, -.9, .43)), [(0, .085), (.24, .085), (.25, .075)], 28)]
suction = [ROT + (.05, -.2, -.12), ROT + (.2, -.42, -.2), ROT + (.44, -.72, -.3), ROT + (.62, -1.0, -.36), ROT + (.72, -1.16, -.38)]
pump = [pack('o', pump + sleeve, alloy), pack('o', [wire(curve(suction, .05), .07, 24)], alloy)]
mouth = suction[-1]
pump += [pack('o', [lathe(mouth + Y * .04, -Y, [(0, .08), (.05, .2), (.11, .235), (.13, .235), (.13, .215), (.12, .215)], 36)], alloy), pack('o', [lathe(mouth - Y * .085, -Y, [(0, .216), (.004, .216)], 36)], dark_steel)]
pump += [pack('o', [wire([mouth + (u, -.093, -math.sqrt(.046 - u * u)), mouth + (u, -.093, math.sqrt(.046 - u * u))], .004, 4) for u in np.arange(-.2, .21, .025)] + [wire([mouth + (-math.sqrt(.046 - u * u), -.095, u), mouth + (math.sqrt(.046 - u * u), -.095, u)], .004, 4) for u in np.arange(-.2, .21, .025)], steel)]
join('oil_pump', pump)
lobes = lambda n, r, k: [(r + k * math.cos(n * t), t) for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)]
pack('oil_pump_rotors', [solid([[ROT + X * x + turn(t) * r for r, t in lobes(6, .092, .019)] for x in (.072, .115)]), solid([[ROT + X * x + turn(t) * q for x, q in ((.072, .115 + .015 * math.cos(6 * t)), (.072, .165), (.114, .165), (.114, .115 + .015 * math.cos(6 * t)))] for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)], True), lathe(ROT, X, [(PUMP_CHAIN - .07 - ROT[0], .04), (.122, .04)], 20)], steel)
pack('engine_oil_pump_cover', [solid([[ROT + X * x + Y * u * f + Z * v * f for x, f in ((.071, .78), (.071, 1), (.125, 1), (.14, .93), (.14, .05), (.12, .05), (.12, .78))] for u, v in case], True)], alloy)
pack('engine_oil_pump_cover_bolts', sum((screw(ROT + V((.14, u, v)), X, .024, .17) for u, v in ((.19, .08), (.19, -.14), (-.19, .14), (-.215, -.13), (-.03, .22))), []), steel)
t = unit((0, -.9, .43))
s0 = ROT + (.025, -.18, .1)
pack('oil_pump_relief_valve', [lathe(s0 + t * .25, t, [(0, .062), (.02, .078), (.025, .078)], 24), lathe(s0 + t * .27, t, [(0, .07), (.06, .07), (.07, .06)], 6), lathe(s0 + t * .05, t, [(0, .05), (.07, .05), (.071, .035)], 20), wire([s0 + t * (.12 + .13 * i / 72) + (X * math.cos(i * math.pi / 6) + np.cross(t, X) * math.sin(i * math.pi / 6)) * .038 for i in range(73)], .006, 5)], steel)
pack('oil_pump_bolts', sum((screw((x, PUMP_LUG - .145, z), -Y, .034, .34) for x, z in PUMP_BOLTS), []), steel)
mounts = [lathe((x, PUMP_LUG - .002, z), -Y, [(0, .075), (.14, .075)], 20) for x, z in PUMP_BOLTS] + [slab(V((-3.44, 3.51, 1.9)), -X, Y, rounded([(-.06, -.17), (.07, -.17), (.07, .1), (-.06, .1)]), .14), slab(V((-3.28, 3.5, 1.58)), -X, Y, rounded([(-.06, .0), (.07, .0), (.07, .5), (-.06, .5)]), .29)]
bpy.data.objects['oil_pump'].name = 'pump_'
join('oil_pump', [bpy.data.objects['pump_'], pack('o', mounts, alloy)])
pack('oil_pump_shaft_gear', [toothed(V((PUMP_CHAIN, *PUMP_SHAFT[1:])), .19, 19, .02, .04, .02, .1)], dark_steel)
pack('oil_pump_shaft_nut', [lathe(V((PUMP_CHAIN - .021, *PUMP_SHAFT[1:])), -X, [(0, .085), (.012, .085), (.018, .07)], 20), lathe(V((PUMP_CHAIN - .03, *PUMP_SHAFT[1:])), -X, [(0, .068), (.05, .068), (.06, .055)], 6)], steel)

# ---- seals at both ends of the crankshaft
pack('crank_seal_front', [tube(LINE(0), X, -4.075, -3.98, .205, .283, 56, .01)], rubber)
pack('crank_seal_rear', [tube(LINE(0), X, .485, .585, .403, .473, 72, .01)], rubber)

# ---- between block and head
line = head_outline()
g = prism(line, 'y', DECK + .0005, DECK + .0095)
g.data.materials.append(gasket_mat)
for x, z, r in GASKET_HOLES:
    h = rod((x, DECK - .1, z), Y, [(0, r), (.3, r)], gasket_mat, 48 if r > .2 else 16)
    try_carve(g, h, 'DIFFERENCE')
    bpy.data.objects.remove(h)
finish(g, 'head_gasket')
rims = pack('r', [tube((x, DECK + .005, BORE_Z), Y, -.0055, .0055, BORE_R + .004, BORE_R + .03, 64, .001) for x in CYLINDERS], polished)
join('head_gasket', [g, rims])
pack('head_bolts', sum(([lathe((x, FLOOR + .01, z), -Y, [(0, .047), (1.35, .047), (1.36, .035)], 16), lathe((x, FLOOR + .01, z), Y, [(0, .076), (.085, .076), (.1, .066), (.1, .047), (.045, .045), (.045, .001)], 24)] for x, z in HEAD_BOLTS), []), dark_steel)
pack('head_bolt_washers', [tube((x, FLOOR - .008, z), Y, 0, .017, .05, .094, 24, .003) for x, z in HEAD_BOLTS], steel)

# ---- the valves with what holds them, and how far each one is open right now
CYCLE = (0, 180, 540, 360)                                                         # crankshaft degrees since each cylinder fired
PEAK = {1: 480, -1: 250}                                                           # when its intake and exhaust valves are open widest
WIDTH, LIFT = math.radians(62), .06
bump = lambda a: LIFT * math.cos(a / WIDTH * math.pi / 2) ** 2 if abs(a) < WIDTH else 0
wrapped = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
PHASE = {(i, s): wrapped(math.radians(CYCLE[i] - PEAK[s]) / 2) for i in range(4) for s in (1, -1)}         # the turn of each pair of cams past the point where they press hardest
made = {n: [] for n in ('valves_intake', 'valves_exhaust', 'valve_springs', 'valve_retainers', 'valve_locks', 'valve_stem_caps', 'seals_i', 'seals_e', 'valve_spring_seats', 'valve_guides', 'valve_seats', 'lash_adjusters', 'rockers', 'rollers', 'roller_pins')}
for x, s in VALVES:
    i = min(range(4), key=lambda q: abs(CYLINDERS[q] - x))
    d, r = STEM[s], SEAT_R[s]
    open_ = 2 * bump(PHASE[i, s]) * .8
    c = valve(x, s) - d * open_
    made['valves_intake' if s > 0 else 'valves_exhaust'].append(lathe(c, d, [(0, .0005), (0, r - .012), (.003, r - .002), (.012, r), (.024, r - .012), (.036, r * .7), (.06, r * .42), (.1, r * .24), (.15, .03), (.18, .0258), (VALVE - .055, .0258), (VALVE - .05, .021), (VALVE - .035, .021), (VALVE - .03, .0258), (VALVE - .004, .0258), (VALVE, .022)], 36))
    made['valve_seats'].append(lathe(valve(x, s), d, [(.014, r + .0035), (.05, r + .0035), (.05, r - .024), (.03, r - .018)], 40, True))
    made['valve_guides'].append(tube(valve(x, s), d, .27, .655, .0272, .049, 20))
    made['valve_spring_seats'].append(lathe(valve(x, s), d, [(.556, .053), (.556, .125), (.566, .125), (.566, .07), (.575, .07), (.575, .053)], 28, True))
    made['seals_i' if s > 0 else 'seals_e'].append(lathe(valve(x, s), d, [(.6, .05), (.6, .06), (.67, .06), (.68, .05), (.71, .045), (.712, .0275), (.665, .0275), (.66, .05)], 24, True))
    top = valve(x, s, VALVE - .07) - d * open_
    made['valve_retainers'].append(lathe(top, d, [(-.03, .07), (-.03, .085), (0, .088), (.0, .123), (.014, .123), (.03, .09), (.045, .07), (.045, .038), (-.03, .034)], 32, True))
    for side in (0, math.pi):
        e0, e1 = frame(d)[1:]
        made['valve_locks'].append(half(top, d, e0 * math.cos(side) + e1 * math.sin(side), -.025, .048, .0265, .0365, 10, .08))
    made['valve_stem_caps'].append(lathe(valve(x, s, VALVE) - d * open_, d, [(-.022, .029), (-.022, .038), (.008, .038), (.012, .034), (.012, .0005), (.001, .0005), (.001, .029)], 20, True))
    a0, a1 = valve(x, s, .568), top - d * .002                                     # the spring, between its seat and its retainer
    d_, u, v = frame(d)
    n = 6.6
    coil = []
    for t in np.linspace(0, 1, 120):
        h = np.interp(t, (0, .12, .88, 1), (.0, .035, .965, 1))
        coil.append(a0 + d * .014 + (a1 - a0 - d * .028) * h + (u * math.cos(t * n * 2 * math.pi) + v * math.sin(t * n * 2 * math.pi)) * (.104 - .006 * t))
    made['valve_springs'].append(wire(coil, .0145, 7))
    # the lash adjuster, the rocker arm on it, and the roller in the arm that the cam runs on
    ball = valve(x, s, VALVE + .012, 2 * ARM)
    made['lash_adjusters'] += [lathe(ball, -d, [(-.03, .0005), (-.025, .018), (-.008, .03), (.01, .032), (.03, .026), (.05, .026), (.055, .05), (.06, .0565), (.2, .0565), (.205, .053), (.225, .053), (.23, .0565), (.42, .0565), (.43, .05)], 24)]
    tip = valve(x, s, VALVE + .012) - d * open_
    axle = CAM[s] * (0, 1, 1) + X * x - d * (BASE + ROLLER + bump(PHASE[i, s]))
    across = unit(ball - tip)
    upward = np.cross(across, X)
    upward = upward if upward @ d > 0 else -upward
    for e in (-1, 1):                                                              # two walls along the arm, with the roller between them
        line = [tip - across * .035 + upward * .002, tip - across * .035 + upward * .05, tip + across * .04 + upward * .06, axle - across * .05 + upward * .05, axle + upward * .062, axle + across * .05 + upward * .05, ball - across * .05 + upward * .065, ball + across * .045 + upward * .055, ball + across * .05 - upward * .005, ball - across * .05 - upward * .0, axle + across * .05 - upward * .06, axle - upward * .066, axle - across * .05 - upward * .05, tip + across * .05 - upward * .012]
        made['rockers'].append(solid([[q + X * (e * .05 + h) for q in line] for h in (-.009, .009)]))
    made['rockers'] += [solid([[q + X * h for q in (tip - across * .035 + upward * .001, tip - across * .035 + upward * .026, tip + across * .055 + upward * .026, tip + across * .055 + upward * .001)] for h in (-.055, .055)]), solid([[q + X * h for q in (ball - across * .055 + upward * .018, ball - across * .055 + upward * .05, ball + across * .048 + upward * .048, ball + across * .048 + upward * .012)] for h in (-.055, .055)])]
    made['rollers'].append(lathe(axle, X, [(-.038, .03), (-.038, ROLLER - .006), (-.033, ROLLER), (.033, ROLLER), (.038, ROLLER - .006), (.038, .03)], 32, True))
    made['roller_pins'].append(lathe(axle, X, [(-.062, .024), (-.06, .03), (.06, .03), (.062, .024)], 16))
for n, mat in (('valves_intake', steel), ('valves_exhaust', forged), ('valve_springs', spring_mat), ('valve_retainers', steel), ('valve_locks', polished), ('valve_stem_caps', polished), ('valve_spring_seats', steel), ('valve_guides', shell), ('valve_seats', dark_steel), ('lash_adjusters', polished)):
    pack(n, made[n], mat, 56 if n == 'valve_springs' else 35)
join('valve_stem_seals', [pack('a', made['seals_i'], gray_seal), pack('a', made['seals_e'], black_seal)])
join('rocker_arms', [pack('a', made['rockers'], forged, 30), pack('a', made['rollers'], polished), pack('a', made['roller_pins'], steel)])

# ---- the camshafts
for s, name, end in ((1, 'camshaft_intake', .54), (-1, 'camshaft_exhaust', .46)):
    c = lambda x: CAM[s] * (0, 1, 1) + X * x
    press = math.pi + s * PHI                                                      # the way from the camshaft to the rollers
    big, small = JOURNAL(0) - GAP, JOURNAL(1) - GAP
    shaft = [lathe(c(0), X, [(-3.66, .05), (-3.66, .105), (-3.655, .11), (-3.58, .11), (-3.575, .19), (-3.545, .19), (-3.54, big), (-3.36, big), (-3.355, .19), (-3.33, .19), (-3.325, big), (-3.07, big), (-3.065, .088), (end - .01, .088), (end, .078)], 40)]
    shaft += [lathe(c(x), X, [(-.07, small - .006), (-.064, small), (.064, small), (.07, small - .006)], 40) for x in MAINS[1:]]
    for i, x in enumerate(CYLINDERS):
        for e in (-PIN, PIN):
            line = [(BASE + bump(wrapped(t)), t + press + PHASE[i, s]) for t in np.linspace(-math.pi, math.pi, 72, endpoint=False)]
            shaft.append(solid([[c(x + e + w) + turn(t) * (r - k) for r, t in line] for w, k in ((-.055, .006), (-.049, 0), (.049, 0), (.055, .006))]))
    shaft.append(lathe(c(CYLINDERS[0]), X, [(-.07, .12), (-.064, .126), (.064, .126), (.07, .12)], 6))         # the hexagon for a wrench
    if s > 0:                                                                      # the wheel that the camshaft sensor reads
        line = [(.15 if (t % (2 * math.pi)) % (2 * math.pi / 3) < 1.15 else .118, t) for t in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
        shaft.append(solid([[c(x) + turn(t) * r for r, t in line] for x in (.44, .53)]))
    pack(name, shaft, iron, 30)
# the sprocket on the exhaust camshaft, with holes that make it lighter
o = pack('cam_sprocket_exhaust', [toothed(EX, GEAR, 36, .022, .05)], dark_steel)
for t in np.linspace(0, 2 * math.pi, 8, endpoint=False):
    h = rod(EX - X * .1 + turn(t + .2) * .265, X, [(0, .062), (.2, .062)], dark_steel, 24)
    try_carve(o, h, 'DIFFERENCE')
    bpy.data.objects.remove(h)
finish(o, 'w')
join('cam_sprocket_exhaust', [o, pack('w', [lathe(EX, X, [(-.05, .045), (-.05, .12), (-.045, .125), (.139, .125), (.139, .045)], 36, True), slab(EX - X * .03 + turn(0) * .35, X, Y, [(-.012, -.02), (.018, -.02), (.018, .02), (-.012, .02)], .02, .002)], dark_steel)])
pack('cam_sprocket_bolt', screw(EX - X * .05, -X, .045, .45, high=.075), steel)
# the gear with the hydraulic timing adjuster, on the intake camshaft
vvt = [toothed(IN, GEAR, 36, .022, .05), lathe(IN, X, [(-.03, .05), (-.03, .36), (.03, .365), (.139, .345), (.139, .05)], 64, True)]
vane = [lathe(IN, -X, [(.03, .05), (.03, .325), (.05, .325), (.055, .28), (.13, .28), (.14, .265), (.285, .255), (.295, .245), (.295, .05)], 64, True)]
vvt = [pack('v', vvt, dark_steel), pack('v', vane, steel)]
join('cam_gear_intake', vvt + [pack('v', sum((screw(IN - X * .295 + turn(t) * .19, -X, .026, .1) for t in (.5, .5 + math.pi / 2, .5 + math.pi, .5 + 1.5 * math.pi)), []), dark_steel), pack('v', [slab(IN - X * .03 + turn(0) * .385, X, Y, [(-.012, -.02), (.018, -.02), (.018, .02), (-.012, .02)], .008, .002)], orange)])
pack('cam_gear_bolt', screw(IN - X * .296, -X, .045, .7, high=.06), steel)

# ---- the bearings of the camshafts
upper = []
for i, (a, b) in enumerate(CAPS):
    edge = []
    r0 = JOURNAL(i) + .065
    for z in np.linspace(.66, 2.3, 83):
        y = .09 if min(abs(z - q) for q in CAP_BOLTS[0] + CAP_BOLTS[1]) < .085 else .055
        for s in (1, -1):
            e = abs(z - CAM[s][2])
            if e < r0 + .03:
                y = max(y, math.sqrt(max((r0 + .03) ** 2 - e * e, 0)))
        edge.append((CAP_Y + GAP + y, z))
    o = prism([(CAP_Y + GAP, .66)] + edge + [(CAP_Y + GAP, 2.3)], 'x', a, b)
    o.data.materials.append(alloy)
    for s in (1, -1):
        h = rod(CAM[s] * (0, 1, 1) + X * (a - .1), X, [(0, JOURNAL(i) + (.012 if i == 0 else .001)), (b - a + .2, JOURNAL(i) + (.012 if i == 0 else .001))], alloy, 40)
        try_carve(o, h, 'DIFFERENCE')
        bpy.data.objects.remove(h)
    if i == 0:                                                                     # the lug in front that the upper chain guide is bolted to
        o = melt([o, block((a - .003, a + .05), (CAP_Y + .03, mid[1] - .08), (mid[2] - .16, mid[2] + .16), alloy, .03)])
    upper.append(o)
finish(join('cam_bearing_caps', upper), 'cam_bearing_caps', 30)
mid = (CAPS[0][0] + CAPS[0][1]) / 2
pack('cam_bearings', [half(CAM[s] * (0, 1, 1) + X * mid, X, up, -.1, .1, JOURNAL(0), JOURNAL(0) + .0115) for s in (1, -1) for up in (Y, -Y)], shell)
places = lambda zs: [((a + b) / 2, CAP_Y + .092, z) for a, b in CAPS for z in zs]
pack('cam_cap_bolts_long', sum((screw(q, Y, .038, .55) for q in places(CAP_BOLTS[0])), []), steel)
pack('cam_cap_bolts_short', sum((screw(q, Y, .03, .3) for q in places(CAP_BOLTS[1])), []), steel)

# ---- the oil control valve for the timing adjuster, and its filter
c = V((-3.16, 7.345, 3.1))
body = [pack('k', [lathe(c, -Z, [(-.12, .1), (-.11, .11), (.14, .11), (.15, .08)], 28)], dark_steel), pack('k', [lathe(c - Z * .15, -Z, [(0, .075)] + [(a, r) for i in range(4) for a, r in ((.05 + i * .13, .075), (.055 + i * .13, .052), (.105 + i * .13, .052), (.11 + i * .13, .075))] + [(.58, .075), (.585, .06)], 24)], alloy), pack('k', [ring_ for ring_ in [lathe(c - Z * .17, -Z, [(0, .07), (0, .084), (.022, .084), (.022, .07)], 28, True)]], rubber)]
body += [pack('k', [slab(c + (0, -.02, .1), Z, X, rounded([(-.075, -.06), (.075, -.06), (.075, .06), (-.075, .06)]), .1), slab(c + (-.02, 0, -.09), -Z, X, rounded([(-.1, -.1), (.26, -.05), (.26, .05), (-.1, .1)]), .03)], plastic)]
body += [pack('k', screw(c + (.17, 0, -.09), Z, .03, .2), steel)]
join('oil_control_valve', body)
c = V((-3.2, CAP_Y + .06, 1.46 - .17))
join('oil_control_valve_filter', [pack('k', [lathe(c, -Y, [(0, .035), (.03, .035), (.031, .026), (.2, .026), (.2001, .035), (.23, .035), (.235, .028)], 20)], plastic), pack('k', [lathe(c - Y * .032, -Y, [(0, .029), (.166, .029)], 20)], brass)])

# ---- the seals of the cylinder head cover
join('head_cover_gasket', [pipe([(x, RIM + .012, z) for x, z in (lambda q: [*q, q[0]])(rounded(COVER_LINE, 2, .12))], .022, rubber, 8)])
pack('plug_tube_gaskets', [tube(p, d, -.03, .03, .134, .158, 32, .006) for p, d in WELL_LINES], rubber)

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
if os.environ.get('LIST'):
    for o in sorted((o for o in bpy.context.scene.objects if o.type == 'MESH'), key=lambda o: -len(o.data.polygons)):
        print(o.name, len(o.data.polygons))
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/internals.glb')
