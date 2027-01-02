# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds the rear suspension of the 2014 Prius Two: the axle beam with its bushings and bolts, the springs with their insulators, the shock absorbers with their bumpers and upper mounts, the places on the body that carry them, and the brace in front of the beam. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/rear.py OUT_FOLDER

It writes rear.glb. The lengths of the shock absorbers and the size of the axle bushings are published ones, the other shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground. One side is built on the left and mirrored."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import block, curve, cut, join, lathe, loft, moved, outline, pipe, sculpt, slab, smax, smin, step

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array

frame, sheet, steel = m.material('frame_black', (.035, .035, .038), .2, .45), m.material('floor_paint', (.2, .225, .225), .1, .5), m.material('steel', (.52, .52, .53), .5, .34)
dark, rubber, black, chrome = m.material('dark', (.018, .018, .02), 0, .85), m.material('rubber', (.02, .02, .021), 0, .7), m.material('black', (.022, .022, .024), 0, .42), m.material('shock_rod', (.62, .62, .63), .9, .18)
zinc, coil_mat, mark = m.material('bolt_zinc', (.45, .46, .46), .5, .4), m.material('spring_black', (.025, .025, .028), .1, .38), m.material('spring_mark', (.7, .5, .03), 0, .55)
inner_mat, boot = m.material('bushing_sleeve', (.3, .3, .31), .6, .42), m.material('bumper_black', (.016, .016, .017), 0, .6)

HUB, AXLE = 3.07, -27                                                              # height of the wheels' middle, and where the rear wheels are
PIVOT, TURN = V((5.22, 2.85, -23.47)), math.radians(20)                            # the middle of the axle bushing, and how far its outer end points to the rear
A, F, UP = V((math.cos(TURN), 0, -math.sin(TURN))), V((math.sin(TURN), 0, math.cos(TURN))), V((0, 1, 0))      # along its bolt, across it to the front, and up
SEAT, SPRING = 2.45, (5.07, -26.85)                                                # the lower spring seat, and the middle of the spring
EYE, TOP = V((6.08, 2.66, -27.9)), V((6.03, 7.13, -28.2))                          # the lower eye of the shock absorber, and the shoulder of its rod
RISE = (TOP - EYE) / np.linalg.norm(TOP - EYE)
ROOF, SHELF = TOP[1] + .02, 4.65                                                   # the sheet below the upper mount, and the one above the spring


def ends(o, name):
    """Names a part of the left side, and adds the one of the right side."""
    o.name = o.data.name = name
    moved(o, (0, 0, 0), name + '_r', True)


def same(o, name):
    """Names a part of the left side, and adds the same one on the right side."""
    o.name = o.data.name = name
    moved(o, (-2 * SPRING[0], 0, 0), name + '_r')


def drilled(o, tool):
    cut(o, tool)
    return o


def along(c, d, a):
    return V(c) + V(d) * a


def hexagon(c, d, r, high, mat=zinc):
    """A hex head or nut with a flange, standing on c."""
    return [lathe(c, d, [(0, .001), (0, r * 1.42), (r * .22, r * 1.38), (r * .36, r * 1.1), (r * .36, .001)], mat, 32), lathe(c, d, [(r * .2, .001), (r * .2, r * 1.15), (high - .012, r * 1.15), (high, r * 1.0), (high, .001)], mat, 6)]


def thread(c, d, a, b, r, mat=zinc):
    """A threaded end from a to b along d, with a cone at b."""
    n = max(4, int((b - a) / .03))
    return lathe(c, d, [(a, .001)] + [(a + (b - a - r * .5) * i / n, r if i % 2 else r * .88) for i in range(n + 1)] + [(b, r * .6), (b, .001)], mat, 18)


# ---- the axle beam: a middle part of bent sheet that is open below and twists, and an arm on each side with a pan for the spring, a plate for the hub, and a fork for the shock absorber
WAY = [(5.22, 2.85, -23.5), (5.26, 2.84, -24.0), (5.38, 2.82, -24.6), (5.62, 2.83, -25.3), (5.92, 2.87, -25.9), (6.2, 2.93, -26.35), (6.42, 2.97, -26.58)]
WIDE, TALL = [.2, .26, .3, .31, .29, .24, .2], [.25, .28, .31, .31, .33, .33, .32]
PAN = [(4.75, -25.6), (5.2, -25.3), (5.6, -25.4), (5.86, -25.9), (5.93, -26.6), (5.94, -27.3), (5.85, -27.62), (5.4, -27.72), (4.8, -27.68), (4.36, -27.35), (4.27, -26.8), (4.4, -26.1)]
PLATE = outline([(-26.38, 3.4), (-26.9, 3.72), (-27.5, 3.78), (-27.9, 3.76), (-27.98, 3.56), (-27.85, 3.42), (-27.5, 3.36), (-27.45, 2.8), (-27.3, 2.52), (-26.95, 2.42), (-26.6, 2.5), (-26.36, 2.8)], 2, .2)


def arm(x, y, z):
    best = 9.
    for i in range(len(WAY) - 1):
        p, q = V(WAY[i]), V(WAY[i + 1])
        d = q - p
        t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2]) / (d @ d), 0, 1)
        w, h = WIDE[i] + (WIDE[i + 1] - WIDE[i]) * t, TALL[i] + (TALL[i + 1] - TALL[i]) * t
        side, high = np.hypot(x - p[0] - t * d[0], z - p[2] - t * d[2]), np.abs(y - p[1] - t * d[1])
        k = .14
        box = np.hypot(np.maximum(side - w + k, 0), np.maximum(high - h + k, 0)) + np.minimum(np.maximum(side - w, high - h), 0) * .5 - k * (np.maximum(side - w, high - h) > -k)
        best = smin(best, np.maximum(box, np.maximum(side - w, high - h)), .06)
    flare = smax(np.abs(y - 2.75) - .38, np.hypot((x - 4.95) / 1.5, z + 24.62) - .42 - .1 * step(x, 4.4, 5.2), .1)      # where the middle part runs into the arm
    best = smin(best, smax(flare, 4.62 - x, .05), .12)
    plate = smax(np.abs(x - 6.53 + .08 * step(-z, 27.33, 27.5)) - .045, PLATE(z, y), .03)
    best = smin(best, plate, .1)
    best = smax(best, .25 - np.hypot(y - HUB, z - AXLE), .03)                          # the opening behind the hub, and the one for the bushing
    return smax(best, .37 - np.hypot(y - PIVOT[1], (x - PIVOT[0]) * F[0] + (z - PIVOT[2]) * F[2]), .03)


bits = [sculpt('v', arm, (4.2, 6.62), (2.1, 3.85), (-28.05, -23.5), frame, .045, .34)]
bits += [lathe(PIVOT, A, [(-.268, .347), (-.268, .385), (-.25, .395), (.25, .395), (.27, .385), (.27, .347), (-.268, .347)], frame, 48)]
edge = outline(PAN, 3, .2).points
way = np.roll(edge, -1, 0) - np.roll(edge, 1, 0)
way = np.stack([way[:, 1], -way[:, 0]], 1) / np.linalg.norm(way, axis=1, keepdims=True)
if ((edge - SPRING) * way).sum() < 0:
    way = -way
turn = np.arctan2(edge[:, 1] - SPRING[1], edge[:, 0] - SPRING[0])
hole = np.stack([np.cos(turn), np.sin(turn)], 1) * .17 + SPRING
ringed = lambda q, y: [(x, y, z) for x, z in q]
bits.append(loft('v', [ringed(hole, SEAT - .06), ringed(edge - way * .1, SEAT - .06), ringed(edge - way * .03, SEAT - .03), ringed(edge, SEAT + .06), ringed(edge, SEAT + .27), ringed(edge + way * .05, SEAT + .3), ringed(edge + way * .05, SEAT + .33), ringed(edge - way * .02, SEAT + .33), ringed(edge - way * .05, SEAT + .28), ringed(edge - way * .05, SEAT + .07), ringed(edge - way * .09, SEAT + .01), ringed(edge - way * .15, SEAT - .01), ringed(hole, SEAT - .01)], frame, 40, True))
bits += [lathe((SPRING[0] + .4 * math.cos(g), SEAT - .06, SPRING[1] + .4 * math.sin(g)), (0, -1, 0), [(-.01, .001), (-.01, .05), (.003, .05), (.003, .001)], dark, 14) for g in (.6, 2.2, 3.9, 5.3)]      # the small holes around the large one
fork = [(-27.55, 2.42), (-27.55, 2.72), (-27.7, 2.9), (-27.9, 2.94), (-28.08, 2.86), (-28.16, 2.66), (-28.1, 2.42), (-27.9, 2.34)]
for x in (EYE[0] - .345, EYE[0] + .305):
    o = loft('v', [[(a, y, z if x < EYE[0] else min(z, -27.73)) for z, y in outline(fork, 2).points] for a in (x, x + .04)], frame)
    bits.append(drilled(o, lathe((x - .1, EYE[1], EYE[2]), (1, 0, 0), [(0, .001), (0, .066), (.3, .066), (.3, .001)], frame, 20)))
bits.append(block((EYE[0] - .34, EYE[0] + .34), (2.335, 2.375), (-28.08, -27.55), frame, .015))
half = join('half', bits)
other = moved(half, (0, 0, 0), 'v', True)
middle = loft('b', [[(x, 2.72 + y * h, -24.62 + z * w) for y, z in ((.40, -.02), (.34, .16), (-.34, .44), (-.42, .40), (-.40, .32), (.06, .06), (.12, 0), (.06, -.06), (-.40, -.32), (-.42, -.40), (-.34, -.44), (.34, -.16))] for x, h, w in [(x, 1 + .12 * (abs(x) / 5) ** 4, 1 + .35 * (abs(x) / 5) ** 5) for x in np.linspace(-4.85, 4.85, 41)]], frame, 40)
join('rear_axle_beam', [half, other, middle])

# ---- the bushing in the front end of each arm: an outer ring, rubber with two gaps, and a sleeve that the bolt clamps
local = lambda p: PIVOT + p[:, :1] * A + p[:, 1:2] * UP + p[:, 2:] * F
GAP = math.radians(75)                                                             # the gaps lie on a line that leans this far up from level


def cushion(a, b, c):
    r = np.hypot(b, c)
    body = smax(smax(r - .335, .125 - r, .01), np.abs(a) - .25 + .07 * np.exp(-((r - .235) / .05) ** 2), .03)
    way = np.abs((b * math.sin(GAP) + c * math.cos(GAP)) / np.maximum(r, .01))
    return smax(body, .035 - smax(np.abs(r - .245), (.72 - way) * .2, .02), .02)


ends(join('v', [sculpt('v', cushion, (-.27, .27), (-.35, .35), (-.35, .35), rubber, .028, .4, local),
                lathe(PIVOT, A, [(-.3, .31), (-.3, .415), (-.285, .42), (-.27, .415), (-.27, .345), (.265, .345), (.265, .325), (-.28, .325), (-.28, .31), (-.3, .31)], inner_mat, 48),
                lathe(PIVOT, A, [(-.42, .072), (-.42, .125), (-.3, .13), (-.16, .16), (.16, .16), (.3, .13), (.42, .125), (.42, .072), (-.42, .072)], inner_mat, 36)]), 'rear_axle_bushing')
ends(join('v', hexagon(along(PIVOT, A, .465), A, .135, .15) + [lathe(PIVOT, A, [(-.5, .001), (-.5, .066), (.47, .066), (.47, .001)], zinc, 20), thread(PIVOT, -A, .48, .78, .068)]), 'rear_axle_bolt')

# ---- springs with their insulators: the same parts on both sides, so these are not mirrored
TURNS, LOW, HIGH = 5.6, SEAT + .075, SHELF - .15
cx, cz, wire = *SPRING, .0625
t = np.linspace(0, TURNS, 330)
wide = np.interp(t, (0, .7, 1.5, 4.1, 4.9, TURNS), (.47, .53, .605, .605, .53, .44))
high = LOW + wire + (HIGH - LOW - 2 * wire) * np.interp(t, (0, .75, TURNS - .75, TURNS), (0, .05, .95, 1))
first = -math.pi / 2 - 2 * math.pi * 1.25
path = [(cx + w * math.cos(first + 2 * math.pi * k), h, cz - w * math.sin(first + 2 * math.pi * k)) for k, w, h in zip(t, wide, high)]
dots = []
for k in (1.25, 2.25):                                                             # the paint marks face the rear
    i = int(np.abs(t - k - .25).argmin())
    i = min(range(max(i - 40, 0), min(i + 40, len(path))), key=lambda j: path[j][2])
    dots.append(pipe(path[i - 1:i + 2], wire + .004, mark, 14))
same(join('v', [pipe(path, wire, coil_mat, 14)] + dots), 'rear_spring')
lower = [lathe((SPRING[0], SEAT, SPRING[1]), UP, [(0, .3), (0, .63), (.05, .635), (.07, .62), (.075, .54), (.075, .4), (.16, .385), (.26, .35), (.26, .3), (0, .3)], rubber, 48)]
same(join('v', lower), 'rear_spring_insulator_lower')
upper = [lathe((SPRING[0], SHELF - .042, SPRING[1]), -UP, [(0, .29), (0, .6), (.04, .62), (.17, .61), (.18, .57), (.12, .55), (.12, .37), (.22, .36), (.24, .33), (.24, .29), (0, .29)], rubber, 48)]
g = first + 2 * math.pi * TURNS + .16
stop = V((math.cos(g), 0, -math.sin(g)))
side = np.cross(stop, UP)
upper.append(loft('v', [[tuple(V((cx, y, cz)) + stop * q + side * k) for q, k in ((.36, -.05), (.56, -.05), (.56, .05), (.36, .05))] for y in (SHELF - .3, SHELF - .15)], rubber))      # the stop for the end of the spring
upper += [lathe((SPRING[0] + .6 * math.cos(g), SHELF - .09, SPRING[1] + .6 * math.sin(g)), (math.cos(g), 0, math.sin(g)), [(-.02, .001), (-.02, .055), (.05, .05), (.06, .001)], rubber, 14) for g in (.5, 2.6, 4.7)]
same(join('v', upper), 'rear_spring_insulator_upper')

# ---- shock absorbers: the eye with its bushing, the tube with a bright cap, and the rod
TUBE, ROD = 3.72, np.linalg.norm(TOP - EYE)
X = V((1., 0, 0))
ends(join('v', [lathe(EYE, RISE, [(.17, .001), (.17, .12), (.26, .13), (.3, .21), (.36, .247), (.42, .252), (TUBE - .22, .252), (TUBE - .22, .001)], black, 48),
                lathe(EYE, RISE, [(TUBE - .22, .2), (TUBE - .22, .268), (TUBE - .03, .268), (TUBE, .25), (TUBE, .08), (TUBE - .03, .07), (TUBE - .22, .07)], steel, 48),
                lathe(EYE, RISE, [(TUBE - .1, .001), (TUBE - .1, .0625), (ROD - .05, .0625), (ROD - .05, .001)], chrome, 24),
                lathe(EYE, RISE, [(ROD - .07, .001), (ROD - .07, .1), (ROD - .05, .11), (ROD - .01, .11), (ROD, .1), (ROD, .001)], steel, 24),
                lathe(EYE, RISE, [(ROD - .01, .001), (ROD - .01, .058), (ROD + .3, .058), (ROD + .3, .001)], steel, 18), thread(EYE, RISE, ROD + .28, ROD + .58, .06, steel),
                lathe(EYE, RISE, [(ROD + .575, .001), (ROD + .575, .034), (ROD + .583, .034), (ROD + .583, .001)], black, 6),                                    # the hex socket in its end
                lathe(EYE, X, [(-.2, .175), (-.2, .222), (.2, .222), (.2, .175), (-.2, .175)], black, 36),
                lathe(EYE, X, [(-.25, .09), (-.25, .15), (-.18, .178), (.18, .178), (.25, .15), (.25, .09), (-.25, .09)], rubber, 32),
                lathe(EYE, X, [(-.3, .063), (-.3, .1), (.3, .1), (.3, .063), (-.3, .063)], inner_mat, 24)]), 'rear_shock')
ends(join('v', hexagon(along(EYE, -X, .35), -X, .12, .13) + [lathe(EYE, X, [(-.36, .001), (-.36, .058), (.36, .058), (.36, .001)], zinc, 18), thread(EYE, X, .34, .58, .06)]), 'rear_shock_bolt')
ends(join('v', hexagon(along(EYE, X, .35), X, .12, .13)), 'rear_shock_nut')

# the bumper with its dust cover: a tube around the rod, with a collar at the top and folds at both ends
folds = [(.06 + .045 * i, .31 if i % 2 else .345) for i in range(7)]
ends(join('v', [lathe(TOP, -RISE, [(-.0, .12), (-.0, .2), (.03, .3)] + folds + [(.38, .32), (1.82, .312)] + [(1.86 + .045 * i, .315 if i % 2 else .345) for i in range(8)] + [(2.2, .33), (2.2, .295), (.5, .29), (.45, .12), (-.0, .12)], boot, 44),
                lathe(TOP, -RISE, [(.1, .075), (.1, .2), (.5, .2), (.56, .16), (.62, .19), (.7, .14), (.76, .075), (.1, .075)], rubber, 32)]), 'rear_shock_bumper')

# the upper mount, as seen from the cargo area: a rubber cushion on a steel ring, a washer with its rim down, and the lock nut
top = V((TOP[0], ROOF + .04, TOP[2]))
ends(join('v', [lathe(top, UP, [(-.05, .09), (-.05, .155), (.0, .16), (.02, .3), (.1, .31), (.13, .2), (.17, .19), (.21, .25), (.28, .255), (.33, .22), (.34, .15), (.31, .1), (.31, .075), (-.05, .075), (-.05, .09)], rubber, 48),
                lathe(top, UP, [(0, .17), (0, .29), (.03, .335), (.06, .345), (.07, .34), (.045, .325), (.02, .29), (.02, .17), (0, .17)], steel, 48)]), 'rear_shock_mount')
ends(lathe(top, UP, [(.325, .062), (.325, .15), (.31, .2), (.3, .22), (.315, .225), (.345, .2), (.36, .15), (.35, .11), (.35, .062), (.325, .062)], steel, 40), 'rear_shock_washer')
ends(join('v', [lathe(top, UP, [(.352, .055), (.352, .1), (.36, .112), (.45, .112), (.46, .1), (.46, .055)], zinc, 6)]), 'rear_shock_lock_nut')

# ---- what carries it on the body: a bracket with a square nut for each bushing, the seat above each spring, and the tower above each shock absorber
wall = [(-.3, 2.98), (-.3, 3.46), (.42, 3.46), (.42, 2.62), (.25, 2.5), (.02, 2.54), (-.2, 2.7)]
mount = []
for a, n in ((.435, .03), (-.475, .04)):
    o = loft('v', [[tuple(PIVOT * (1, 0, 1) + A * (a + k) + F * f + UP * y) for f, y in outline(wall, 2, .12).points] for k in (0, n)], sheet)
    mount.append(drilled(o, lathe(along(PIVOT, A, a - .1), A, [(0, .001), (0, .074), (.3, .074), (.3, .001)], sheet, 20)))
mount.append(slab([tuple(PIVOT * (1, 0, 1) + A * a + F * f + UP * 3.47) for a, f in ((-.47, -.3), (-.47, .42), (.46, .42), (.46, -.3))], .035, sheet, .05, .01))
nut = along(PIVOT, A, -.478)
mount.append(loft('v', [[tuple(nut - A * k + F * f * g + UP * y * g) for f, y in ((.1, .1), (-.1, .1), (-.1, -.1), (.1, -.1))] for k, g in ((0, .95), (.015, 1), (.1, 1), (.115, .95))], zinc))
mount.append(lathe((SPRING[0], SHELF - .005, SPRING[1]), -UP, [(0, .001), (0, .76), (.02, .78), (.1, .78), (.11, .76), (.03, .72), (.025, .32), (.05, .28), (.2, .25), (.22, .2), (.22, .001)], sheet, 56))
base = V((TOP[0], 0, TOP[2]))
mount.append(lathe(base, UP, [(ROOF, .17), (ROOF, .36), (ROOF - .03, .42), (ROOF - .3, .46), (6.38, .5), (6.38, .53), (ROOF - .28, .49), (ROOF + .01, .45), (ROOF + .035, .38), (ROOF + .035, .17), (ROOF, .17)], sheet, 56))
ends(join('v', mount), 'rear_suspension_mount')

# ---- the brace: a tube from side to side in front of the beam, flat at its ends, with two bolts each
bar = curve([(-4.85, 2.06, -23.16), (-4.5, 2.12, -23.3), (-3, 2.1, -23.42), (0, 2.1, -23.46), (3, 2.1, -23.42), (4.5, 2.12, -23.3), (4.85, 2.06, -23.16)], .2)
brace, bolts = [pipe(bar, .165, frame, 20)], []
for s in (1, -1):
    flat = [(5.0, 1.95, -23.02, .11, .2), (5.1, 1.875, -23.03, .03, .26), (5.44, 1.872, -23.05, .02, .33)]
    rings = [(4.78, 2.07, -23.18, .16, .16)] + flat
    brace.append(loft('v', [[(s * x, y + h * math.sin(g), z + w * math.cos(g)) for g in np.linspace(0, 2 * math.pi, 24, endpoint=False)[::s]] for x, y, z, h, w in rings], frame, 50))
    bolts += [q for z in (-22.87, -23.22) for q in hexagon((s * 5.3, 1.852, z), (0, -1, 0), .095, .09)]
join('rear_suspension_brace', brace)
join('rear_brace_bolts', bolts)

# ---- the bolts that hold the hub: four, from the inner side of the plate
ends(join('v', [q for g in (45, 135, 225, 315) for c in [V((6.485, HUB + .4 * math.sin(math.radians(g)), AXLE + .4 * math.cos(math.radians(g))))] for q in hexagon(c, (-1, 0, 0), .08, .085) + [pipe([c, c + (.2, 0, 0)], .045, zinc, 12)]]), 'rear_hub_bolts')

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
        if not o.name.endswith('_r'):
            print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=f'{out}/rear.glb', use_selection=True, export_yup=True, export_apply=True)
