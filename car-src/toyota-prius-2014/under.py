# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds what is under the front of the 2014 Prius Two: the under covers, the oil pan, the oil filter, the subframe, and the jack and stands. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/under.py OUT_FOLDER

Then bake the shade of under.glb, compress both files, and put them on the car, as README.md says.

It prints how the jack moves, for data/oil-change/procedures.js. The shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import json, math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bmesh
import bpy
from mathutils import Vector
import numpy as np
from shapes import block, bolt, curve, join, loft, pipe, ribbed, slab

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array

plastic, dark, soot = m.material('cover_plastic', (.05, .05, .053), 0, .7), m.material('dark', (.014, .014, .015), 0, .85), m.material('filter_cap', (.022, .022, .024), 0, .42)
alloy, rough, steel = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('cast_rough', (.3, .295, .28), .2, .6), m.material('steel', (.52, .52, .53), .5, .34)
cast, perforated, label = m.material('alloy_bright', (.58, .58, .57), .45, .36), m.material('zinc', (.5, .53, .55), .55, .36), m.material('label_white', (.6, .6, .58), 0, .5)
orange, exhaust, braid = m.material('high_voltage', (.72, .1, .008), 0, .5), m.material('exhaust', (.17, .14, .12), .5, .5), m.material('braid', (.3, .29, .27), .5, .45)
painted, zinc, rubber = m.material('sheet_black', (.022, .022, .024), .1, .3), m.material('zinc_yellow', (.5, .4, .17), .6, .35), m.material('rubber', (.02, .02, .021), 0, .7)
paper, clip_mat, frame = m.material('filter_paper', (.8, .33, .045), 0, .85), m.material('clip', (.13, .13, .135), 0, .5), m.material('frame_black', (.035, .035, .038), .2, .55)
gasket_mat, white, red = m.material('gasket', (.55, .56, .58), .2, .5), m.material('body_white', (.62, .63, .63), 0, .3), m.material('jack_red', (.5, .03, .03), .2, .4)
chock_mat, ramp_mat = m.material('chock', (.75, .5, .03), 0, .6), m.material('ramp', (.05, .05, .053), 0, .75)

# ---- the points that the rest is measured from
ENGINE = V((-1.95, 5.2, 1.25))                                                     # the middle of the engine block, as in bay.py
GEARS = ENGINE + (3.95, -.6, .1)                                                   # the transaxle, as in bay.py
HUB = V((7.62, 3.07, 0))                                                           # the middle of the left front wheel
SUMP = ENGINE + (.25, -2.48, -.35)                                                 # the seam between the upper and the lower oil pan
FILTER, AXIS = SUMP + (-.7, -.2, -.92), V((.966, 0, -.259))                         # the mouth of the filter housing, and the way its cap points: along the engine to the transaxle, 15 degrees to the rear
PLUG = V((0, -.72, -.69))                                                          # the way the drain plug points
COVER = 1.72                                                                       # the lower face of the under cover
HINGE = 1.75                                                                       # the crease that the access cover folds along
BACK = -1.2                                                                        # the rear edge of the under cover and of the opening
LIFT = V((1.2, 1.98, 4.8))                                                         # where the jack touches the front crossmember
STAND = V((7.35, 1.58, -6))                                                        # the seam under the left side sill, at the front stand


def lathe(c, d, profile, mat, n=48, flutes=0, deep=0, angle=35):
    """Something round on the line d from c: (along, radius) along its outline. `flutes` cuts that many flats into it, where `deep` is above 0."""
    d = V(d, float) / np.linalg.norm(d)
    u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .9 else np.cross(d, (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    n = flutes * 8 if flutes else n
    cut = lambda i: deep * abs(math.sin(math.pi * i / 8)) if flutes else 0
    return loft('l', [[tuple(V(c) + d * p[0] + (u * math.cos(t) + v * math.sin(t)) * max(p[1] - (cut(i) if len(p) > 2 else 0), .001)) for i, t in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False))] for p in profile], mat, angle)


def plate(outline, y, thick, mat, r=.12, bevel=.015, taper=0):
    return slab([(x, y + thick, z) for x, z in outline], thick, mat, r, bevel, taper)


def pad(outline, y, deep, mat, r=.1, slope=.05):
    """A low step on the lower side of a cover."""
    return slab([(x, y + .01, z) for x, z in outline], deep + .01, mat, r, .001, -slope)


def tidy(o):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def cut(o, *tools):
    for t in tools:
        b = o.modifiers.new('b', 'BOOLEAN')
        b.object, b.operation, b.solver = tidy(t), 'DIFFERENCE', 'EXACT'
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=b.name)
        bpy.data.objects.remove(t)
    return o


def hole(x, z, r, y=COVER):
    return lathe((x, y - .3, z), (0, 1, 0), [(0, r), (.6, r)], dark, 24)


def window(x0, x1, z0, z1, y=COVER):
    return slab([(x, y + .3, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], .6, dark, .12, .001)


def clip(x, z, y=COVER):
    """A push clip: a flat round head with a pin in its middle."""
    return join('c', [lathe((x, y, z), (0, -1, 0), [(-.22, .001), (-.2, .035), (-.05, .045), (0, .045), (0, .1), (.02, .1), (.032, .085), (.032, .001)], clip_mat, 28), lathe((x, y - .03, z), (0, -1, 0), [(0, .05), (.012, .045), (.012, .001)], dark, 20)])


# ---- oil pan: the cast upper half on the block, and the pressed steel lower half with the drain plug
S = SUMP
PAN = ((-3.15, .2), (.58, 1.7))                                                    # the pressed bowl: across the car, and along it
STUDS, BOLTS = [(.12, .53), (-3.1, .55)], [(-.34, .5), (-1.41, .5), (-2.42, .5), (.26, 1.15), (-3.22, 1.15), (.05, 1.77), (-1.0, 1.77), (-2.05, 1.77), (-3.0, 1.77)]


def bowl(x, z):
    """How far the lower oil pan reaches down: round walls, a slope at the rear, a level floor, and pressed creases."""
    (x0, x1), (z0, z1), r = *PAN, .38
    qx, qz = abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r
    inside = max(r - math.hypot(max(qx, 0), max(qz, 0)) - min(max(qx, qz), 0), 0)
    soft = lambda a, b, k: min(a, b) - max(k - abs(a - b), 0) ** 2 / (4 * k)
    wall = .78 * math.sqrt(max(1 - (1 - min(inside / .3, 1)) ** 2, 0))
    slope = .16 + (z - z0) * .98
    floor = .66 + .05 * (1 / (1 + math.exp(-(z - 1.12) / .025))) * (1 / (1 + math.exp((x + 1.32) / .04)))
    crease = sum(.05 * math.exp(-((x - c) / .055) ** 2) for c in (-1.22, -2.15)) + .035 * math.exp(-((z - 1.02) / .035) ** 2) / (1 + math.exp(-(x + 1.2) / .04))
    return max(soft(soft(wall, slope, .12), floor, .1) - crease * min(inside / .2, 1), 0)


def bumps(x, at, w=.15):
    return sum(math.exp(-((x - c) / w) ** 2) for c in at)


xs, zs = np.linspace(*PAN[0], 121), np.linspace(*PAN[1], 49)
v = [m.at(x, S[1] - .03 - bowl(x, z), z) for x in xs for z in zs]
n = len(zs)
ring_ = [i * n for i in range(121)] + [120 * n + j for j in range(1, n)] + [i * n + n - 1 for i in range(119, -1, -1)] + list(range(n - 2, 0, -1))
pan = m.add('p', v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(120) for j in range(n - 1)] + [tuple(ring_)], painted)
with bpy.context.temp_override(active_object=pan, object=pan, selected_objects=[pan], selected_editable_objects=[pan]):
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
tidy(pan)
bpy.context.view_layer.update()
hit = lambda o, p, d: V((lambda q: (q.x, q.z, -q.y))(o.ray_cast(m.at(*p), V((d[0], -d[2], d[1])))[1]))
SEAT = hit(pan, V((-.68, S[1] - .35, .82)) + PLUG / np.linalg.norm(PLUG) * 2, -PLUG) + PLUG * .045         # where the gasket of the drain plug sits
low_edge = [(x, .55 - .05 * bumps(x, (.12, -.34, -1.41, -2.42, -3.1))) for x in np.linspace(.2, -3.2, 69)] + [(-3.3, .75), (-3.33, 1.15), (-3.3, 1.6)] + [(x, 1.735 + .07 * bumps(x, (.05, -1.0, -2.05, -3.0))) for x in np.linspace(-3.2, .2, 45)] + [(.31, 1.6), (.34, 1.15), (.31, .75)]
flange = loft('f', [[(x, y, z) for x, z in [tuple(V(low_edge).mean(0) + (V(p) - V(low_edge).mean(0)) * k) for p in low_edge]] for y, k in ((S[1], .995), (S[1] - .012, 1), (S[1] - .03, 1), (S[1] - .036, .996))], painted, 40)
pan_bolt = lambda x, z: join('n', [lathe((x, S[1] - .034, z), (0, -1, 0), [(0, .001), (0, .078), (.014, .078), (.02, .066), (.02, .001)], steel, 24), lathe((x, S[1] - .05, z), (0, -1, 0), [(0, .001), (0, .058), (.062, .058), (.072, .05), (.072, .03), (.064, .025), (.064, .001)], steel, 6)])
stud = lambda x, z: join('n', [pan_bolt(x, z), pipe([(x, S[1] - .1, z), (x, S[1] - .19, z)], .026, steel, 12), pipe([(x, S[1] - .19, z), (x, S[1] - .23, z)], .017, steel, 10)])
join('oil_pan', [pan, flange, lathe(SEAT - PLUG * .12, PLUG, [(0, .3), (.06, .24), (.1, .19), (.12, .165), (.12, .001)], painted, 40), lathe(SEAT, PLUG, [(-.02, .001), (-.02, .058), (.003, .058), (.003, .001)], dark, 24)] +
     [pan_bolt(*p) for p in BOLTS] + [stud(*p) for p in STUDS])
join('drain_gasket', [lathe(SEAT, PLUG, [(0, .07), (0, .138), (.01, .142), (.02, .138), (.02, .07)], gasket_mat, 40)])
join('drain_plug', [lathe(SEAT, PLUG, [(-.14, .001), (-.14, .055), (.02, .06), (.02, .13), (.036, .13), (.05, .104), (.054, .001)], steel, 40), lathe(SEAT + PLUG * .05, PLUG, [(0, .001), (0, .084), (.082, .084), (.098, .072), (.1, .06), (.094, .045), (.094, .001)], steel, 6)])
# the upper half: a tall rear wall with soft columns, a pointed end, a ledge on top with bolts, and a web toward the transaxle
TOP_Y = 1.12
rows = []
for x in np.linspace(-3.38, .62, 121):
    out_ = min(1, (x + 3.38) / .3)
    col = []
    for h in np.linspace(0, TOP_Y, 25):
        z = .42 + .04 * math.exp(-h / .04) - .085 * bumps(x, (-.95, -2.0), .2) * min(1, .25 + h) - .13 * bumps(x, (.3,), .17) * math.exp(-h * .4) + .015 * bumps(x, (-1.5,), .16) + .12 * h * (1 - out_) - .02 * h
        col.append((x, S[1] + h, z - .17 * math.exp(-((h - TOP_Y) / .13) ** 2) * (.45 + .55 * min(1, bumps(x, (.1, -.6, -1.3, -2.0, -2.7), .13)))))
    rows.append(col + [(x, S[1] + TOP_Y, 1.4), (x, S[1], 1.4)])
wall = loft('w', rows, alloy, 45)
body_ = [wall, plate([(-3.6, .75), (.72, .75), (.72, 2.2), (-3.6, 2.2)], S[1], .62, alloy, .1)]
body_ += [lathe((x, S[1] + TOP_Y - .1, .3), (0, -1, 0), [(-.06, .001), (-.06, .115), (.03, .115), (.04, .1), (.04, .001)], alloy, 28) for x in (.1, -.6, -1.3, -2.0, -2.7)]
body_ += [bolt((x, S[1] + TOP_Y - .15, .3), .078, steel, (0, -1, 0)) for x in (.1, -.6, -1.3, -2.0, -2.7)]
body_ += [slab([(.3, S[1] + .02, .46), (.42, S[1] + .02, .72), (1.45, S[1] + 1.0, .72), (1.45, S[1] + 1.0, .3)], .3, alloy, .06, .05)]
body_ += [slab([(-3.62, S[1] + .1, .62), (-3.3, S[1] + .1, .42), (-3.2, S[1] + .1, .75), (-3.5, S[1] + .1, .9)][::-1], .1, alloy, .04, .02)]
join('oil_pan_upper', body_)

# ---- oil filter: the cast housing, the clip, and the cap that holds the element. Along the axis 0 is the mouth of the housing
F, d = FILTER, AXIS / np.linalg.norm(AXIS)
E1 = np.cross(d, (0, 1, 0)) / np.linalg.norm(np.cross(d, (0, 1, 0)))               # to the front
E2 = np.cross(E1, d)                                                               # up
side_ = lambda t: E1 * math.cos(t) + E2 * math.sin(t)
spot = lambda a, b, c: F + E1 * a + E2 * b + d * c                                 # a point beside, above, and in front of the mouth


def shaped(profile, mat, n, radius, angle=35, closed=False):
    """Like lathe, on the axis of the filter, with the radius of each point given by radius(r, turn, along)."""
    return loft('s', [[tuple(F + d * s + side_(t) * max(radius(r, t, s), .001)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for s, r in profile], mat, angle, closed)


def near(t, at, w):
    """1 at the turn `at`, 0 more than `w` from it, both in degrees."""
    a = abs((math.degrees(t) - at + 180) % 360 - 180)
    return min(1, max(0, (w - a) / 5))


tabs = lambda r, t, s: r + (.15 * near(t, -42, 21) + .07 * near(t, -128, 24) + .05 * near(t, 95, 7) if -.075 < s < .002 and r > .4 else 0)
bore = [(-.6, .001), (-.6, .3), (-.42, .34), (-.38, .352)] + [(-.36 + i * .0133, .366 if i % 2 else .376) for i in range(16)] + [(-.14, .378), (-.02, .38), (0, .386)]
house = shaped([(-.74, .001), (-.74, .25), (-.66, .31), (-.4, .385), (-.12, .415), (-.076, .418), (-.074, .428), (-.01, .428), (0, .42)] + bore[::-1], cast, 144, tabs, 30)
foot_ = loft('w', [[tuple(spot(a, b, c)) for a, b in ((-.17, -.3), (.1, -.3), (.07, -.3 - deep_), (-.13, -.3 - deep_))] for c, deep_ in ((-.62, .06), (-.55, .19), (-.3, .2), (-.24, .15))], cast, 25)
neck = block((F[0] - 1.0, F[0] - .32), (S[1] - .05, S[1] + .55), (F[2] + .12, .75), alloy, .12)
hole_ = lathe(spot(.505 * math.cos(math.radians(-42)), .505 * math.sin(math.radians(-42)), -.09), d, [(0, .045), (.12, .045)], dark, 4)
house = cut(tidy(house), hole_)
join('oil_filter_housing', [house, foot_, neck, lathe(F, d, [(-.62, .16), (-.5, .15), (-.46, .11), (-.2, .1), (-.18, .095), (-.18, .07), (-.62, .07)], cast, 36), lathe(spot(.02, .02, -.595), d, [(0, .001), (0, .2), (.02, .19), (.03, .17), (.03, .001)], cast, 36)])
u_, w_ = math.cos(math.radians(-42)), math.sin(math.radians(-42))
join('oil_filter_clip', [lathe(spot(.505 * u_, .505 * w_, -.1), d, [(0, .001), (0, .036), (.13, .036), (.15, .06), (.18, .055), (.18, .001)], label, 4), pipe(curve([spot(r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), c) for r, t, c in ((.5, -42, .05), (.475, -34, .075), (.455, -22, .07), (.45, -8, .05), (.455, 6, .055), (.445, 14, .03))]), .014, steel, 8)])
FLATS = 14
facet = lambda r, t: r * math.cos(math.pi / FLATS) / math.cos((t + math.pi / FLATS) % (2 * math.pi / FLATS) - math.pi / FLATS)
gap_ = lambda t: max(near(t, 0, 16), near(t, 180, 16))                             # the thread is left out on both sides
screw = [(-.35 + i * .011, .368 if i % 2 else .35) for i in range(17)]
skin = [(-.36, .318), (-.36, .346)] + screw + [(-.168, .352), (-.166, .334), (-.142, .334), (-.14, .358), (-.004, .36), (-.002, .397), (.03, .4), (.045, .393), (.047, .335), (.06, .335), (.37, .327), (.38, .318), (.38, .3), (.365, .295), (.35, .292), (.35, .185), (.372, .182), (.374, .16), (.352, .157), (.35, .12), (.33, .085), (.33, .001)]
inside_ = [(.19, .001), (.19, .3), (.14, .312)]
cap = [shaped(inside_ + skin, soot, 224, lambda r, t, s: facet(r, t) if s > .046 and r > .29 else r - (max(r - .35, 0)) * gap_(t) if s < -.17 else r - .012 * max(near(t, 45 + k * 90, 6) for k in range(4)) if -.003 < s < .046 and r > .37 else r, 30)]
for k in range(FLATS):                                                             # ribs between the flats and the collar
    t = 2 * math.pi * (k + .5) / FLATS
    q = lambda a, r, s: tuple(F + d * s + side_(t + a / r) * r)
    cap.append(loft('r', [[q(-w, r, s) for r, s in ((.31, .04), (.385, .04), (.378, .075), (.345, .15), (.31, .165))] for w in (-.014, .014)], soot, 20))
for k in range(8):                                                                 # raised pads in the end of the cap
    a = np.radians(np.linspace(-15, 15, 9)) + 2 * math.pi * k / 8
    cap.append(loft('q', [[tuple(F + d * s + side_(t) * r) for s, r in ((.34, .205), (.362, .212), (.368, .225), (.368, .255), (.362, .268), (.34, .275))] for t in a], soot, 40))
cap += [lathe(F + d * .325, d, [(0, .001), (0, .06), (.022, .055), (.03, .04), (.03, .001)], soot, 32), lathe(F + d * .35, d, [(0, .001), (0, .026), (.012, .026), (.012, .001)], soot, 4)]
tube_ = [lathe(F, d, [(.19, .2), (.175, .2), (.172, .15), (.165, .138), (-.4, .138), (-.408, .134), (-.4, .127), (.165, .127)], perforated, 48)]
verts, faces = [], []
for i in range(9):                                                                 # the holes in the tube, dark on both sides
    for j in range(14):
        c, t0 = .12 - i * .058, 2 * math.pi * (j + .5 * (i % 2)) / 14
        for r, way in ((.1392, 1), (.1258, -1)):
            b = len(verts)
            verts += [m.at(*(F + d * (c + .012 * math.sin(a)) + side_(t0 + .02 * math.cos(a) / .138) * r)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
            faces.append(tuple(range(b, b + 8))[::way])
join('oil_filter_cap', cap + tube_ + [m.add('h', verts, faces, dark, False)])
join('oil_filter_o_ring', [loft('o', [[tuple(F + d * (-.154 + .015 * math.cos(b)) + side_(a) * (.349 + .015 * math.sin(b))) for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)] for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], rubber, 60, True)])
PLEATS = 46
star = [(r, 2 * math.pi * (k + o) / PLEATS) for k in range(PLEATS) for r, o in ((.182, -.5), (.182, -.36), (.272, -.12), (.279, -.05), (.279, .05), (.272, .12), (.182, .36))]
pleat = loft('p', [[tuple(F + d * s + side_(t) * r) for r, t in star] for s in (-.49, .16)], paper, 25)
core = lathe(F, d, [(.158, .19), (.158, .148), (-.488, .148), (-.488, .19)], paper, 46)
glue = [lathe(F, d, [(s, .16), (s + .012 * w, .17), (s + .012 * w, .195), (s, .205)], paper, 92) for s, w in ((-.489, -1), (.159, 1))]
join('oil_filter_element', [pleat, core] + glue)

# ---- under covers
front = [(-4.35, 7.55), (4.35, 7.55), (5.3, 6.2), (5.35, 3.75), (4.85, 2.7), (4.55, .4), (3.8, -.4), (2.9, BACK), (-.28, BACK), (-.28, HINGE), (-3.35, HINGE), (-4.75, HINGE), (-4.9, 2.7), (-5.35, 3.75), (-5.3, 6.2)]
flap = [(-.31, BACK + .02), (-.31, HINGE - .01), (-3.38, HINGE - .01), (-3.5, 1.0), (-2.5, -.8), (-2.1, BACK + .02)]
second = [(-2.1, BACK - .04), (2.1, BACK - .04), (1.85, -2.25), (-1.85, -2.25)]
JACK_HOLE = .82
cover = cut(tidy(plate(front[:1] + front[1:], COVER, .05, plastic, .16)), hole(LIFT[0], LIFT[2], JACK_HOLE), window(2.45, 3.95, 2.05, 2.95), window(3.75, 4.55, 3.7, 4.2), window(1.5, 2.3, -.75, -.35),
            *[hole(x, z, .1) for x, z in ((-3.1, 2.2), (-1.6, 2.2), (1.3, 1.35), (3.9, .7), (-3.7, 3.3), (1.9, 3.2), (2.9, -.7), (-.1, 3.2))])
pads = [[(-4.0, 5.55), (.1, 5.55), (.1, 6.9), (-4.0, 6.9)], [(2.25, 5.75), (4.1, 5.75), (4.0, 6.9), (2.25, 6.9)], [(-4.5, 2.4), (-2.5, 2.4), (-2.5, 4.4), (-4.7, 4.4)], [(-2.3, 2.4), (-.35, 2.4), (-.35, 4.4), (-2.3, 4.4)], [(.1, 1.7), (2.2, 1.7), (2.2, 3.0), (.1, 3.0)],
        [(.0, -.9), (1.1, -.9), (1.1, 1.4), (.0, 1.4)], [(1.5, .05), (3.2, .05), (4.1, .9), (4.1, 1.45), (1.5, 1.45)]]
steps = [cut(tidy(pad(p, COVER, .06, plastic)), *[hole(x, z, .1) for x, z in ((-3.1, 2.2), (-1.6, 2.2), (1.3, 1.35), (1.9, 3.2), (2.9, -.7), (-3.7, 3.3)) if min(q[0] for q in p) < x < max(q[0] for q in p) and min(q[1] for q in p) < z < max(q[1] for q in p)]) for p in pads]
a = np.linspace(0, 2 * math.pi, 64, endpoint=False)
collar = loft('r', [[(LIFT[0] + r * math.cos(t), y, LIFT[2] + r * math.sin(t)) for y, r in ((COVER + .02, JACK_HOLE), (COVER - .07, JACK_HOLE), (COVER - .07, JACK_HOLE + .07), (COVER + .02, JACK_HOLE + .14))] for t in a], plastic, 30, True)
lids = [plate([(x, z) for x, z in p], COVER - .03, .025, plastic, .1) for p in ([(3.8, 2.0), (4.15, 2.0), (4.15, 2.35), (3.8, 2.35)],)]
join('under_cover', [cover, collar] + steps + lids)
join('under_cover_bolts', [join('n', [bolt((x, COVER, z), .075, steel, (0, -1, 0))]) for x, z in ((-3.76, 7.25), (-1.0, 7.25), (1.37, 7.25), (3.7, 7.25), (-3.8, 5.15), (3.6, 5.15))])
join('under_cover_clips', [clip(x, z) for x, z in ((-.05, 5.1), (4.75, 5.0), (5.1, 4.45), (5.0, 3.35), (4.6, 1.7), (4.3, .75), (-5.1, 4.25), (-5.1, 3.9), (-4.7, 2.75), (-4.55, 2.15))])
CLIPS = [(-.45, -.5), (-1.65, -1.04), (-3.2, .6)]
fold = cut(tidy(plate(flap, COVER, .035, plastic, .06, .008)), window(-1.05, -.75, -.75, -.45), hole(-1.8, 1.22, .07), hole(-2.6, 1.1, .11))
rib = [pad(p, COVER, .05, plastic, .08) for p in ([(-2.4, -.2), (-1.3, -.2), (-1.3, 1.1), (-2.4, 1.1)], [(-1.15, -.25), (-.62, -.25), (-.62, 1.1), (-1.15, 1.1)], [(-3.2, 1.38), (-.5, 1.38), (-.5, 1.6), (-3.2, 1.6)])]
hem = pipe([(-.31, COVER + .02, HINGE), (-3.38, COVER + .02, HINGE)], .022, plastic, 10)
join('oil_access_cover', [fold, hem] + rib)
join('oil_access_clips', [clip(x, z) for x, z in CLIPS])
join('rear_under_cover', [cut(tidy(plate(second, COVER, .045, plastic, .14)), hole(0, -1.75, .12)), pad([(-1.5, -2.1), (-.3, -2.1), (-.3, -1.55), (-1.5, -1.55)], COVER, .05, plastic), pad([(.3, -2.1), (1.5, -2.1), (1.5, -1.55), (.3, -1.55)], COVER, .05, plastic)])
nose = lambda x: float(np.interp(abs(x), (0, 2.5, 4.5, 6, 6.9), (8.35, 8.25, 7.95, 7.4, 6.7)))
rim_ = [(x, nose(x)) for x in np.linspace(-6.9, 6.9, 25)]
join('front_lower_cover', [loft('n', [[(x, COVER - .04, z), (x, COVER + .01, z), (x, COVER + .01, max(7.3, z - 1.4) if abs(x) < 5 else 3.8), (x, COVER - .04, max(7.3, z - 1.4) if abs(x) < 5 else 3.8)] for x, z in rim_ if lo - .01 <= x <= hi + .01], plastic) for lo, hi in ((-4.6, 4.6), (-6.9, -5.1), (5.1, 6.9))] +
     [block(tuple(sorted((s * 4.5, s * 5.3))), (COVER - .04, COVER + .01), (6.9, 7.95), plastic, .01) for s in (1, -1)])
join('rear_under_cover_clips', [clip(x, -1.38) for x in (-1.15, 1.15)])

# ---- what carries it all: the front crossmember, the subframe, the lower arms, the drive shafts, the gear case, the side sill seams
beam = [block((-4.2, 4.2), (LIFT[1] + .12, LIFT[1] + .58), (LIFT[2] - .38, LIFT[2] + .38), frame, .12)] + [block(tuple(sorted((s * 3.72, s * 4.38))), (LIFT[1] + .2, LIFT[1] + .85), (LIFT[2] - .3, 6.95), frame, .1) for s in (1, -1)]
beam += [lathe(LIFT, (0, 1, 0), [(0, .001), (0, .42), (.04, .5), (.2, .5)], frame, 40), lathe(LIFT, (0, 1, 0), [(.02, .56), (.02, .66), (.2, .66), (.2, .56)], frame, 40)]
beam += [block((x - .08, x + .08), (COVER + .04, LIFT[1] + .2), (z - .08, z + .08), frame, .03) for x, z in ((-3.8, 5.15), (3.6, 5.15), (-.05, 5.1))] + [block((x - .1, x + .1), (COVER + .04, LIFT[1] + .3), (6.85, 7.35), frame, .03) for x in (-3.76, 3.7)]
join('front_crossmember', beam)
rear = [block((-3.3, 3.3), (2.15, 2.7), (-2.5, -1.62), frame, .16)] + [block((-1.7, 1.7), (1.8, 2.2), (-2.15, -1.9), frame, .08)]
for s in (1, -1):
    rear += [pipe(curve([(s * 2.6, 2.4, -2.05), (s * 3.5, 2.4, -1.5), (s * 3.95, 2.5, -.2), (s * 4.05, 2.7, 1.6), (s * 4.1, 2.6, 4.8)], .3), .3, frame, 14), slab([(s * 2.4, 2.5, -1.8), (s * 4.3, 2.5, -1.7), (s * 4.6, 2.4, -3.6), (s * 3.4, 2.4, -3.9), (s * 2.2, 2.5, -2.6)][::s], .3, frame, .15, .05), pipe([(s * 3.95, 4.4, .6), (s * 3.95, 2.6, .6)], .16, frame, 14)]
    rear += [bolt((s * x, 2.1, z), .13, steel, (0, -1, 0)) for x, z in ((3.05, -2.3), (3.9, -2.2), (4.2, -3.2), (3.6, -3.4))]
rear += [k for x in (-1.15, 1.15) for k in (block((x - .09, x + .09), (COVER + .04, 2.32), (-1.43, -1.33), frame, .03), block((x - .09, x + .09), (2.22, 2.32), (-1.7, -1.33), frame, .03))]
join('front_subframe', rear)
for s, e in ((1, ''), (-1, '_r')):
    arm = [slab([(s * 3.75, 2.5, .3), (s * 5.2, 2.42, .42), (s * 6.45, 2.35, .28), (s * 6.55, 2.35, -.2), (s * 5.6, 2.42, -.45), (s * 4.7, 2.46, -1.5), (s * 4.3, 2.5, -2.4), (s * 3.6, 2.5, -2.3), (s * 3.85, 2.5, -.9)][::s], .2, frame, .2, .06)]
    arm = [cut(tidy(arm[0]), lathe((s * 5.0, 1.9, -.25), (0, 1, 0), [(0, .24), (.9, .24)], dark, 28))]
    arm += [pipe([(s * 3.95, 2.4, -.2), (s * 3.95, 2.4, .5)], .26, rubber, 24), pipe([(s * 3.95, 2.4, -.3), (s * 3.95, 2.4, .6)], .09, steel, 12), lathe((s * 3.95, 2.18, -2.0), (0, 1, 0), [(0, .001), (0, .3), (.4, .3), (.4, .001)], rubber, 28), lathe((s * 6.4, 2.18, .02), (0, 1, 0), [(0, .001), (0, .2), (.3, .2), (.4, .1), (.55, .1), (.55, .001)], steel, 24), pipe([(s * 6.4, 2.6, .02), (s * 6.55, 3.0, 0)], .12, frame, 14)]
    join('lower_arm' + e, arm)
G = V((GEARS[0] + .1, 3.2, -.75))                                                 # the differential, behind and above the line of the front axle
join('gear_case', [lathe(G - (1.05, 0, 0), (1, 0, 0), [(0, .001), (0, .3), (.15, .5), (.4, .78), (1.5, .78), (1.8, .5), (2.0, .3), (2.0, .001)], rough, 44), block((G[0] - .75, G[0] + .75), (2.5, 3.9), (-.6, 1.9), rough, .25)] +
     [lathe(G + (-.3, -.63, .5), (0, -.8, -.6), [(0, .15), (.05, .15), (.05, .09), (.12, .09), (.12, .001)], steel, 6), lathe(G + (.3, .1, -.78), (0, 0, -1), [(-.05, .16), (.04, .16), (.04, .1), (.12, .1), (.12, .001)], steel, 6)])
band = lambda c, w, r: join('c', [lathe(c, w, [(-.035, r), (-.035, r + .012), (.035, r + .012), (.035, r)], steel, 40), lathe(V(c) + V((0, -r - .012, 0)), w, [(-.03, .001), (-.03, .022), (.03, .022), (.03, .001)], steel, 4)])
for e, x0, x1 in (('', G[0] + .85, 5.85), ('_r', G[0] - .95, -5.85)):
    a, b = V((x0, G[1], G[2])), V((x1, HUB[1], 0))
    far = np.linalg.norm(b - a)
    w = (b - a) / far
    bellows = lambda c, w: lathe(c, w, [(0, .001), (0, .33), (.05, .335)] + [(.07 + i * .032, .33 - i * .0135 - (.045 if i % 2 else 0)) for i in range(15)] + [(.56, .125), (.64, .125), (.64, .001)], rubber, 40)
    parts = [pipe([a, b], .085, frame, 24), lathe(a, w, [(-.05, .001), (-.05, .3), (.05, .33), (.3, .33), (.33, .3), (.33, .001)], rough, 40), bellows(a + w * .3, w), bellows(b - w * .02, -w), band(a + w * .33, w, .335), band(a + w * .9, w, .126), band(b - w * .06, w, .335), band(b - w * .62, w, .126)]
    if e:                                                                          # the long right one has a thick tube and a damper
        parts += [lathe(a, w, [(.97, .08), (1.0, .125), (1.12, .13), (1.2, .165), (far - 1.05, .165), (far - .97, .13), (far - .93, .08)], frame, 32)]
        mid = a + w * 2.65
        parts += [lathe(mid, w, [(-.28, .15), (-.28, .19), (-.2, .19), (-.18, .205), (-.14, .255), (-.02, .263), (-.014, .27), (.014, .27), (.02, .263), (.12, .255), (.15, .205), (.17, .19), (.26, .19), (.26, .15)], rubber, 48), band(mid - w * .24, w, .191), band(mid + w * .215, w, .191)]
    join('drive_shaft' + e, parts)
# steering rack on the subframe, exhaust pipe, and the high-voltage cable to the battery
RACK = V((0, 2.95, -2.0))
rack = [pipe([RACK - (2.7, 0, 0), RACK + (2.7, 0, 0)], .15, alloy, 28)] + [block((x - .16, x + .16), (2.62, 3.13), (RACK[2] - .2, RACK[2] + .2), rough, .06) for x in (-2.1, 2.1)] + [bolt((x, 3.13, RACK[2]), .1, steel) for x in (-2.1, 2.1)] + [lathe((1.75, 3.0, RACK[2]), (.25, 1, .1), [(-.1, .001), (-.1, .2), (.45, .17), (.5, .1), (.75, .09), (.75, .001)], alloy, 28)]
for s in (1, -1):
    knee, end = RACK + (s * 3.5, 0, 0), V((s * 6.2, 3.02, -1.05))
    rack += [lathe(RACK + (s * 2.6, 0, 0), (s, 0, 0), [(0, .001), (0, .19)] + [(.03 + i * .045, .2 - (.05 if i % 2 else 0)) for i in range(17)] + [(.82, .1), (.9, .09), (.9, .001)], rubber, 32), pipe([RACK + (s * 3.3, 0, 0), knee, end], .07, steel, 14), lathe(end - (0, .14, 0), (0, 1, 0), [(0, .001), (0, .1), (.05, .14), (.2, .14), (.24, .07), (.36, .06), (.36, .001)], frame, 24), pipe([end + (0, .1, 0), (s * 6.35, 3.1, -.5), (s * 6.5, 3.07, -.05)], .12, frame, 14)]
join('steering_rack', rack)
flow = curve([(-1.1, 6.5, .52), (-1.05, 6.1, -.1), (-.75, 5.3, -.6), (-.15, 4.4, -.95), (.3, 3.75, -1.25), (.48, 3.5, -1.5)])
join('exhaust_pipe', [pipe(flow, .21, exhaust, 24), lathe((.48, 3.5, -1.5), (.1, -.12, -1), [(-.05, .001), (-.05, .24), (.05, .24), (.07, .22)] + [(.1 + i * .03, .235 - (.012 if i % 2 else 0)) for i in range(22)] + [(.78, .22), (.8, .24), (.9, .24), (.9, .001)], braid, 40), pipe(curve([(.57, 3.39, -2.35), (.6, 3.25, -2.9), (.6, 3.0, -3.4), (.6, 2.95, -3.85)]), .2, exhaust, 24), lathe((-.75, 5.3, -.6), (.45, -.65, -.4), [(-.45, .2), (-.4, .34), (.4, .34), (.45, .2)], exhaust, 32)])
line_ = [(.75, 4.5, .05), (.5, 4.45, -.5), (.0, 4.1, -.85), (-.35, 3.6, -1.15), (-.5, 3.3, -1.6), (-.55, 3.27, -2.1), (-.58, 3.2, -2.7), (-.6, 2.95, -3.3), (-.6, 2.9, -3.85)]
join('high_voltage_line', [ribbed(line_, .085, orange, .05, .014, 18)] + [lathe(c, w, [(-.06, .085), (-.06, .115), (.06, .115), (.06, .085)], soot, 24) for c, w in (((-.35, 3.6, -1.15), (-.3, -.75, -.6)), ((-.58, 3.2, -2.7), (0, -.25, -1)))])
seams = []
for s in (1, -1):
    low = COVER + .2
    notch = lambda z: min(1, abs(z)) if abs(z) > .07 else 0
    zs = np.unique(np.concatenate([np.linspace(-4.4, -22.4, 91)] + [c + np.linspace(-.42, .42, 43) for c in (STAND[2], -21)]))
    foot = lambda z: STAND[1] + max(.12 * max(0, 1 - ((abs(abs(z - c) - .28)) / .07) ** 2) for c in (STAND[2], -21))      # two notches at each place for a stand
    seams.append(loft('s', [[(s * STAND[0] - .03, foot(z), z), (s * STAND[0] + .03, foot(z), z), (s * STAND[0] + .03, low + .02, z), (s * STAND[0] - .03, low + .02, z)] for z in zs], white, 20))
join('sill_seams', seams)
UNDER = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']

# ---- jack, stands, chocks, and ramps: a file of its own, on the car only while a step uses them. The car stays where it is and the ground moves down
RISE, ARM, PIVOT = 1.3, 3.3, .75
a0 = math.asin((LIFT[1] - .25 - PIVOT) / ARM)
LOW = V((0, .75, 0))                                                                # how far the saddle is below the car when the jack rolls in: the parts are built like this
low = math.asin((LIFT[1] - LOW[1] - .25 - PIVOT) / ARM)
a1 = math.asin((LIFT[1] - .25 - PIVOT + RISE) / ARM)
X, zp = LIFT[0], LIFT[2] + ARM * math.cos(a0)
REST = V((X, LIFT[1] - LOW[1], zp - ARM * math.cos(low)))                          # the top of the saddle then
sides = [k for s in (1, -1) for k in (block(tuple(sorted((X + s * .6, X + s * .7))), (.22, .95), (zp - 3.6, zp + 1), red, .03), lathe((X + s * .8, .26, zp - 3.4), (s, 0, 0), [(-.1, .001), (-.1, .26), (.1, .26), (.1, .001)], steel, 28), lathe((X + s * .85, .2, zp + .8), (s, 0, 0), [(-.1, .001), (-.1, .2), (.1, .2), (.1, .001)], steel, 24))]
join('jack', sides + [block((X - .62, X + .62), (.3, .85), (zp - .2, zp + .95), red, .08)])
join('jack_arm', [pipe([(X + q, PIVOT, zp), (X + q * .8, (PIVOT + REST[1] - .25) / 2, (zp + REST[2]) / 2), (X + q * .6, REST[1] - .25, REST[2])], .14, red, 12) for q in (.4, -.4)])
join('jack_saddle', [lathe(REST - (0, .4, 0), (0, 1, 0), [(0, .001), (0, .2), (.2, .2), (.24, .4), (.4, .44), (.4, .001)], rubber, 32)])
join('jack_handle', [pipe([(X, .8, zp + .8), (X, 2.6, zp + 3.8), (X, 5.2, zp + 8)], .09, steel, 14)])
for s, e in ((1, ''), (-1, '_r')):
    x, z, y = s * STAND[0], STAND[2], STAND[1]
    legs = [pipe([(x + a * .75, -RISE, z + b * .75), (x + a * .4, -.4, z + b * .4), (x + a * .17, .5, z + b * .17)], .07, red, 10) for a in (1, -1) for b in (1, -1)]
    legs += [block((x - .85, x + .85), (-RISE, -RISE + .07), (z + b * .75 - .1, z + b * .75 + .1), red, .02) for b in (1, -1)] + [block((x - .2, x + .2), (.35, .58), (z - .2, z + .2), red, .04), pipe([(x, -.5, z), (x, y - .2, z)], .12, steel, 16), block((x - .26, x + .26), (y - .22, y - .01), (z - .42, z + .42), rubber, .04)]
    legs += [block((min(x + a * .06, x + a * .26), max(x + a * .06, x + a * .26)), (y - .05, y + .16), (z - .42, z + .42), rubber, .04) for a in (1, -1)]
    join('jack_stand' + e, legs)
    join('wheel_chocks' + e, [loft('k', [[(s * tx, y, -27 + k * z) for y, z in ((0, 1.75), (1.15, 2.65), (1.15, 2.85), (0, 3.6))] for tx in (6.75, 8.25)], chock_mat) for k in (1, -1)])
for s, e in ((1, ''), (-1, '_r')):
    x = lambda a: s * (HUB[0] + a)
    side = [(-7.2, -1.62), (-7.2, -1.55), (-1.5, -.02), (-1.1, -.02), (-.6, -.12), (.6, -.12), (1.1, -.02), (1.75, .5), (1.95, .5), (2.05, -1.62)]      # along the car: the slope, the hollow for the tire, and the stop
    body = [loft('m', [[(x(a), y, z) for z, y in side] for a in (-1.15, 1.15)], ramp_mat, 20)]
    body += [block(tuple(sorted((x(-1.0), x(1.0)))), (y, y + .05), (z - .06, z + .06), ramp_mat, .01) for z, y in [(z, np.interp(z, (-7.2, -1.5), (-1.55, -.02)) - .02) for z in np.linspace(-6.8, -1.8, 14)]]
    for v in join('ramp' + e, body).data.vertices:                                 # they start on the ground in front of the wheels
        v.co += Vector(m.at(0, 1.62, 8.4))
print('how the jack moves:', json.dumps(dict(pivot=[round(float(v), 3) for v in (X, PIVOT, zp)], touch=round(math.degrees(a0 - low), 2), up=round(math.degrees(a1 - low), 2), move=[0, -RISE, round(ARM * (math.cos(a1) - math.cos(a0)), 3)], saddle=[round(float(v), 3) for v in LIFT - REST])))
print('drain plug', SEAT.round(3), 'filter', FILTER.round(3))

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        tidy(o)
        for p in o.data.polygons:                                                  # large level faces stay flat
            if abs(p.normal.z) > .985 and p.area > .05:
                p.use_smooth = False
for f, test in (('under', lambda n: n in UNDER), ('lift', lambda n: n not in UNDER)):
    for o in bpy.context.scene.objects:
        o.select_set(o.type == 'MESH' and test(o.name))
    print(f, sum(len(o.data.polygons) for o in bpy.context.selected_objects), 'faces')
    bpy.ops.export_scene.gltf(filepath=f'{out}/{f}.glb', use_selection=True, export_yup=True, export_apply=True)
