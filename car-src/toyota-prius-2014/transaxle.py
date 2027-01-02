# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds the hybrid transaxle of the 2014 Prius Two, P410, with what is inside: flywheel and input damper, both motor-generators, the power split and the motor reduction planetary gears, the counter gears, the differential, the oil pump, and the parking lock. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/transaxle.py OUT_FOLDER

It writes transaxle.glb with the case, and geartrain.glb with what is inside. The numbers of teeth are the real ones, and so are the sizes of the motors' iron cores. The case is smaller than the real one, so the gears are drawn to fit it: the tooth ratios are right, the diameters are not. The engine ends at x = 0.60 with the flange of its crankshaft.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from engine import GEARBOX
from gears import around, ball_bearing, bevel, circle, coil, dot, gear, mate, plate, ring, roller_bearing, solid, spline, spot, tube
from shapes import block, bolt, curve, join, loft, pipe, rounded, sculpt, slab, smax, smin, upright

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V, TAU = np.array, 2 * math.pi
X, Y, Z = np.eye(3)
alloy, rough = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('cast_rough', (.3, .295, .28), .2, .6)
steel, dark_steel, gray_steel = m.material('steel', (.52, .52, .53), .5, .34), m.material('gear_steel', (.3, .3, .315), .45, .36), m.material('ground_steel', (.48, .48, .49), .5, .28)
iron, sheets, magnet = m.material('cast_iron', (.11, .108, .105), .5, .55), m.material('core_steel', (.3, .305, .31), .55, .45), m.material('magnet', (.05, .05, .055), .3, .4)
copper, lacing, potting = m.material('winding_copper', (.55, .2, .07), .6, .36), m.material('lacing', (.75, .72, .64), 0, .7), m.material('potting', (.42, .43, .43), 0, .55)
black, rubber, cage = m.material('plastic', (.028, .028, .03), 0, .5), m.material('rubber', (.02, .02, .021), 0, .7), m.material('bearing_cage', (.42, .32, .12), .6, .4)
bronze, orange, green = m.material('friction', (.16, .12, .08), 0, .8), m.material('high_voltage', (.72, .1, .008), 0, .5), m.material('o_ring', (.03, .03, .032), 0, .6)

# ---- the three lines that everything turns on, as (y, z)
MAIN = (GEARBOX[1], GEARBOX[2])                                                    # the engine, both motors, and both planetary gears
DIFF = (3.2, -.75)                                                                 # the drive shafts, as in under.py
DRIVE, DRIVEN, SMALL, FINAL = 54, 55, 24, 77                                       # teeth of the counter gears and the final gears
MOD, MOD_FINAL = 2 * .66 / DRIVE, 2 * .8 / FINAL
a, b = MOD * (DRIVE + DRIVEN) / 2, MOD_FINAL * (SMALL + FINAL) / 2                 # the distances from the counter shaft to the other two
d = math.hypot(DIFF[0] - MAIN[0], DIFF[1] - MAIN[1])
u = V(((DIFF[0] - MAIN[0]) / d, (DIFF[1] - MAIN[1]) / d))
k = (a * a - b * b + d * d) / (2 * d)
COUNTER = tuple(V(MAIN) + u * k + V((-u[1], u[0])) * math.sqrt(a * a - k * k))     # above the line between them
way = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0])
SPLIT, REAR = 2.30, 3.30                                                           # where the three pieces of the case meet


def put(name, parts):
    return join(name, parts)


def holes(r, n, size, start=0, k=16):
    return [circle(size, k, (r * math.cos(start + TAU * i / n), r * math.sin(start + TAU * i / n))) for i in range(n)]


def slot(r0, r1, wide, mid, n=8):
    """A bent hole between two radii."""
    t = np.linspace(mid - wide / 2, mid + wide / 2, n)
    return [(r1 * math.cos(q), r1 * math.sin(q)) for q in t] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in t[::-1]]


# ---- flywheel and input damper, in the bell between the engine and the transaxle
fly = [plate(MAIN, .605, .665, [circle(1.27, 96), circle(.12, 32), *holes(.28, 8, .05), *holes(.72, 6, .13, .3)], iron), ring(MAIN, .66, .79, 1.06, 1.27, iron, 96), ring(MAIN, .66, .69, .36, .44, iron, 64)]
fly += [pipe([spot(MAIN, .78, 1.1, t), spot(MAIN, .85, 1.1, t)], .03, steel, 12) for t in (.2, .2 + TAU / 3, .2 + 2 * TAU / 3)]
put('flywheel', fly)
put('flywheel_bolts', [q for i in range(8) for p in (spot(MAIN, .665, .28, TAU * i / 8),) for q in (bolt(p, .068, steel, X), pipe([V(p) - (.14, 0, 0), p], .046, steel, 12))])
WINDOWS = [TAU * i / 4 for i in range(4)]
wide = [slot(.43, .66, .66, t) for t in WINDOWS]
cover = [plate(MAIN, .795, .815, [circle(1.25, 96), circle(.84, 64), *holes(1.165, 6, .05, .52), *holes(1.1, 3, .035, .2)], dark_steel)]
cover += [tube(MAIN, [(.815, .84), (.815, .9), (.845, .95), (.86, .95), (.83, .84)], dark_steel, 72), ring(MAIN, .846, .862, .78, 1.02, dark_steel, 80)]
cover += [ring(MAIN, .80, .815, .74, .98, bronze, 72), ring(MAIN, .83, .845, .74, .98, bronze, 72), ring(MAIN, .815, .83, .60, .97, steel, 72)]      # the lining that slips when the load is too high
for x in (.785, .865):                                                             # two side plates with windows for the springs
    cover.append(plate(MAIN, x, x + .014, [circle(.76, 72), circle(.245, 40), *wide, *holes(.71, 8, .02, .39)], dark_steel))
cover += [q for i in range(8) for q in (pipe([spot(MAIN, .775, .71, .39 + TAU * i / 8), spot(MAIN, .889, .71, .39 + TAU * i / 8)], .026, steel, 10),)]
cover.append(plate(MAIN, .818, .846, [[(r * math.cos(t), r * math.sin(t)) for t, r in [(w + s, q) for w in WINDOWS for s, q in ((-.78, .30), (-.42, .32), (-.36, .66), (.36, .66), (.42, .32))]], circle(.15, 32), *[slot(.44, .645, .6, t) for t in WINDOWS]], steel))
cover += [tube(MAIN, [(.74, .118), (.95, .118), (.95, .17), (.89, .2), (.79, .2), (.74, .17)], steel, 48)] + [pipe([spot(MAIN, .75, .117, TAU * i / 23), spot(MAIN, .94, .117, TAU * i / 23)], .007, steel, 6) for i in range(23)]
for t in WINDOWS:
    line = lambda s: V(spot(MAIN, .832, .545, t + s))
    cover += [coil(line(-.3), line(.3), .078, 7, .019, gray_steel, 8, 14), coil(line(-.28), line(.28), .042, 9, .011, steel, 6, 12), *[dot(line(s * .305), .06, steel, 12) for s in (-1, 1)]]
put('input_damper', cover)
put('input_damper_bolts', [q for i in range(6) for p in (spot(MAIN, .815, 1.165, .52 + TAU * i / 6),) for q in (bolt(p, .066, steel, X), pipe([V(p) - (.13, 0, 0), p], .044, steel, 12))])

# ---- the input shaft with the carrier of the power split gear
SUN, PLANET, CROWN = 30, 23, 78
MP = 2 * .545 / CROWN
ARM = MP * (SUN + PLANET + .5) / 2
SUN2, PLANET2, CROWN2 = 22, 18, 58
MR = 2 * .53 / CROWN2
ARM2 = MR * (SUN2 + PLANET2) / 2
put('input_shaft', [spline(MAIN, .76, .95, .113, 23, gray_steel), solid(MAIN, [(.95, .1), (.955, .112), (1.16, .112), (1.165, .108), (1.7, .108), (1.705, .112), (1.93, .112), (1.935, .14), (1.945, .2), (1.965, .2), (1.97, .12), (2.02, .115), (2.02, .06)], gray_steel),
    plate(MAIN, 1.943, 1.967, [circle(.5, 72), circle(.1, 24), *holes(ARM, 4, .035), *holes(.3, 4, .03, math.pi / 4)], gray_steel)])
PSD = [TAU * i / 4 for i in range(4)]
carrier = [plate(MAIN, 1.728, 1.752, [rounded([(r * math.cos(t), r * math.sin(t)) for i in range(4) for t, r in ((PSD[i] - .42, .5), (PSD[i] + .42, .5), (PSD[i] + .6, .44), (PSD[i] + .97, .44))], 2), circle(.23, 40), *holes(ARM, 4, .035)], gray_steel)]
carrier += [pipe([spot(MAIN, 1.72, ARM, t), spot(MAIN, 1.975, ARM, t)], .037, steel, 16) for t in PSD] + [pipe([spot(MAIN, 1.75, .425, t + math.pi / 4), spot(MAIN, 1.945, .425, t + math.pi / 4)], .05, gray_steel, 14) for t in PSD]
put('power_split_carrier', carrier)
put('power_split_pinions', [gear(tuple(V(MAIN) + ARM * V((math.cos(t), math.sin(t)))), 1.76, 1.935, PLANET, MP, mate(0, SUN, PLANET, t), -18, .04, dark_steel) for t in PSD])
put('power_split_sun', [gear(MAIN, 1.755, 1.94, SUN, MP, 0, 18, .165, dark_steel), ring(MAIN, 1.73, 1.765, .165, .185, steel, 40)])
# the ring gear unit: both ring gears inside, the counter drive gear and the parking gear outside
unit = [gear(MAIN, 1.755, 1.94, CROWN, MP, around(mate(0, SUN, PLANET, 0), PLANET, CROWN, 0), -18, .605, dark_steel, True), gear(MAIN, 2.035, 2.2, CROWN2, MR, around(mate(0, SUN2, PLANET2, 0), PLANET2, CROWN2, 0), -18, .605, dark_steel, True)]
unit += [ring(MAIN, 1.715, 1.756, .572, .6, dark_steel, 96), ring(MAIN, 1.939, 2.036, .572, .605, dark_steel, 96), ring(MAIN, 2.199, 2.295, .572, .6, dark_steel, 96)]
unit += [gear(MAIN, 1.99, 2.185, DRIVE, MOD, 0, 28, .6, dark_steel, slices=8)]
NOTCH = 22
unit += [plate(MAIN, 1.845, 1.94, [[(r * math.cos(t), r * math.sin(t)) for i in range(NOTCH) for s, r in ((-.5, .635), (-.27, .635), (-.2, .71), (.2, .71), (.27, .635)) for t in (TAU * (i + s) / NOTCH,)], circle(.6, 96)], dark_steel)]
put('ring_gear_unit', unit)
put('ring_gear_bearings', ball_bearing(MAIN, 1.735, 1.83, .602, .73, 34, steel, cage) + ball_bearing(MAIN, 2.2, 2.292, .602, .73, 34, steel, cage))

# ---- the motor reduction gear. Its carrier stands still in the case
RED = [TAU * i / 5 for i in range(5)]
rim = [(r * math.cos(t), r * math.sin(t)) for i in range(5) for t, r in ((RED[i] - .2, .56), (RED[i] + .24, .56), (RED[i] + .3, .7), (RED[i] + .62, .7), (RED[i] + .68, .56))]
still = [plate(MAIN, 2.298, 2.33, [rim, circle(.245, 40), *holes(ARM2, 5, .035)], gray_steel), ring(MAIN, 2.215, 2.3, .245, .29, gray_steel, 48), plate(MAIN, 2.205, 2.225, [circle(.5, 72), circle(.245, 40), *holes(ARM2, 5, .035)], gray_steel), plate(MAIN, 2.0, 2.02, [circle(.5, 72), circle(.23, 40), *holes(ARM2, 5, .035)], gray_steel)]
still += [pipe([spot(MAIN, 1.99, ARM2, t), spot(MAIN, 2.335, ARM2, t)], .037, steel, 16) for t in RED] + [pipe([spot(MAIN, 2.015, .42, t + .63), spot(MAIN, 2.3, .42, t + .63)], .04, gray_steel, 12) for t in RED]
put('reduction_carrier', still)
put('reduction_pinions', [gear(tuple(V(MAIN) + ARM2 * V((math.cos(t), math.sin(t)))), 2.03, 2.2, PLANET2, MR, mate(0, SUN2, PLANET2, t), -18, .04, dark_steel) for t in RED])
put('reduction_sun', [gear(MAIN, 2.03, 2.2, SUN2, MR, 0, 18, .135, dark_steel), ring(MAIN, 2.19, 2.3, .135, .172, dark_steel, 48)])

# ---- the counter shaft
start = mate(0, DRIVE, DRIVEN, way(MAIN, COUNTER))
c = COUNTER
put('counter_driven_gear', [gear(c, 1.99, 2.185, DRIVEN, MOD, start, -28, .585, dark_steel, slices=8), plate(c, 2.055, 2.115, [circle(.59, 72), circle(.15, 32), *[slot(.38, .5, .85, t) for t in PSD]], dark_steel),
    tube(c, [(1.96, .15), (2.2, .15), (2.2, .24), (2.13, .27), (2.04, .27), (1.96, .24)], dark_steel, 48)])
SPIN = .1
put('final_drive_pinion', [gear(c, 1.69, 1.9, SMALL, MOD_FINAL, SPIN, 25, .1, dark_steel, slices=8), tube(c, [(1.612, .07), (2.33, .07), (2.33, .155), (2.215, .155), (2.21, .165), (1.93, .165), (1.91, .2), (1.69, .2), (1.688, .155), (1.612, .155)], gray_steel, 48)])
put('counter_shaft_bearings', ball_bearing(c, 1.61, 1.685, .157, .34, 9, steel, cage) + ball_bearing(c, 2.225, 2.325, .157, .36, 9, steel, cage))

# ---- the differential
c, MID = DIFF, 1.46
put('differential_ring_gear', [gear(c, 1.69, 1.9, FINAL, MOD_FINAL, mate(SPIN, SMALL, FINAL, way(COUNTER, DIFF)), -25, .7, dark_steel, slices=8), plate(c, 1.705, 1.86, [circle(.705, 96), circle(.46, 64), *holes(.57, 12, .045, .2)], dark_steel)])
put('differential_ring_bolts', [q for i in range(12) for p in (spot(c, 1.86, .57, .2 + TAU * i / 12),) for q in (bolt(p, .07, steel, X), pipe([V(p) - (.25, 0, 0), p], .042, steel, 12))])
body = [tube(c, [(1.14, .15), (1.3, .15), (1.3, .33), (1.34, .36), (1.58, .36), (1.66, .33), (1.66, .15), (2.34, .15), (2.34, .2), (1.9, .2), (1.84, .24), (1.78, .4), (1.7, .455), (1.7, .66), (1.61, .66), (1.58, .46), (1.5, .425), (1.36, .41), (1.29, .36), (1.26, .2), (1.14, .2)], iron, 72)]
for t in (math.pi / 2, 3 * math.pi / 2):                                           # two windows show the gears inside
    tool = pipe([spot(c, MID, .2, t), spot(c, MID, .6, t)], .145, iron, 32)
    for o in body:
        q = o.modifiers.new('b', 'BOOLEAN')
        q.object, q.operation, q.solver = tool, 'DIFFERENCE', 'EXACT'
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=q.name)
    bpy.data.objects.remove(tool)
put('differential_case', body)
O = V((MID, *c))
put('differential_gears', [bevel(O, (s, 0, 0), 14, .19, .136, dark_steel, .62, (.045, .1), 0) for s in (1, -1)] + [bevel(O, (0, s, 0), 10, .136, .19, dark_steel, .55, (.03, .045), math.pi / 10) for s in (1, -1)] + [pipe([O - Y * .405, O + Y * .405], .044, steel, 20), ring(c, MID + .19, MID + .198, .1, .2, cage, 40), ring(c, MID - .198, MID - .19, .1, .2, cage, 40)])
put('differential_bearings', roller_bearing(c, 1.172, 1.268, .202, .32, 20, steel, cage, -1) + roller_bearing(c, 2.215, 2.33, .202, .32, 20, steel, cage))

# ---- motor-generator 1: 12 teeth with one coil each, in gray potting
SA, SB = 1.225, 1.495                                                              # its iron core is 27 mm long
teeth12 = [TAU * i / 12 for i in range(12)]
inner = []
for t in teeth12:                                                                  # the inner edge of the core: the face of a tooth, and the room for the coils beside it
    for r, w in ((1.03, -.262), (1.03, -.13), (.81, -.155), (.79, -.225), (.7635, -.228), (.7635, -.11), (.7635, 0), (.7635, .11), (.7635, .228), (.79, .225), (.81, .155), (1.03, .13)):
        inner.append((r * math.cos(t + w), r * math.sin(t + w)))
edge = [(r * math.cos(t), r * math.sin(t)) for i in range(3) for t, r in [(TAU * i / 3 + q, 1.23) for q in np.linspace(.13, TAU / 3 - .13, 28)] + [(TAU * (i + 1) / 3 - .05, 1.262), (TAU * (i + 1) / 3 + .05, 1.262)]]
put('mg1_stator', [plate(MAIN, SA + i * (SB - SA) / 9 + .0015, SA + (i + 1) * (SB - SA) / 9 - .0015, [edge, inner], sheets) for i in range(9)] + [ring(MAIN, SA, SB, 1.06, 1.215, sheets, 96)])


def wound(c, x0, x1, r0, r1, half, grow, t, layers=1):
    """The turns of a coil around one tooth, with round corners. `half` is how wide the tooth is there, as an angle."""
    loops = []
    for k in range(layers):
        g = grow * (k + .5) / layers
        for r in np.linspace(r0, r1, 7 if layers > 1 else 2):
            w = half * r + g
            lo, hi = x0 - g, x1 + g
            e = min(.03, w / 2)
            line = [(lo + e, -w), (hi - e, -w), (hi, -w + e), (hi, w - e), (hi - e, w), (lo + e, w), (lo, w - e), (lo, -w + e)]
            loops.append([tuple(V(spot(c, x, r, t)) + s * V((0, -math.sin(t), math.cos(t)))) for x, s in line + line[:1]])
    return loops


put('mg1_windings', [pipe(line, .016, copper, 6, 64) for t in teeth12 for line in wound(MAIN, SA - .01, SB + .01, .84, 1.0, .135, .07, t, 2)])
lumps = []
for t in teeth12:
    for lo, hi in ((SA - .088, SA - .002), (SB + .002, SB + .09)):
        s = 1 if hi > SB else -1
        root, top = (lo, hi) if s > 0 else (hi, lo)
        rings = [[spot(MAIN, x, r, t + w) for r, w in rounded([(.8 + g, -.24 + g), (1.02, -.245 + g), (1.05 - g, -.2 + g), (1.05 - g, .2 - g), (1.02, .245 - g), (.8 + g, .24 - g)], 2)] for x, g in ((root, 0), (root + (top - root) * .6, .004), (root + (top - root) * .9, .022), (top, .05))]
        lumps.append(loft('p', rings, potting, 50))
put('mg1_potting', lumps + [ring(MAIN, a, b, 1.0, 1.19, potting, 96) for a, b in ((SA - .05, SA - .002), (SB + .002, SB + .05))])


def vees(r_in, r_out, lean, half, thick, poles):
    """The places of the magnets: two in a V for each pole."""
    loops = []
    for i in range(poles):
        for s in (1, -1):
            t = TAU * i / poles
            mid = V(((r_in + r_out) / 2, s * half))
            along = V((math.cos(lean), s * math.sin(lean)))
            across = V((-along[1], along[0]))
            q = [mid + along * p + across * w for p, w in thick]
            loops.append([(p[0] * math.cos(t) - p[1] * math.sin(t), p[0] * math.sin(t) + p[1] * math.cos(t)) for p in q])
    return loops


def rotor(xs, r, bore, *slots):
    return [plate(MAIN, a + .001, b - .001, [circle(r, 192), circle(bore, 72), *slots], sheets) for a, b in zip(xs, xs[1:])]


room = lambda a, b, g: [(-a - g, -b), (-a - g, b), (-a * .6, b + .002), (a * .6, b + .002), (a + g, b), (a + g, -b)]
ONE = vees(.59, .66, 1.15, .135, room(.1053, .032, .03), 8)                          # magnets of 21.06 x 6.35 mm
put('mg1_rotor', rotor(np.linspace(1.222, 1.498, 7), .7565, .45, *ONE) + [ring(MAIN, 1.208, 1.222, .45, .735, gray_steel, 96), ring(MAIN, 1.498, 1.512, .45, .735, gray_steel, 96),
    tube(MAIN, [(1.14, .128), (1.76, .128), (1.76, .163), (1.69, .163), (1.68, .2), (1.59, .2), (1.56, .24), (1.42, .25), (1.39, .36), (1.5, .4), (1.5, .452), (1.22, .452), (1.22, .4), (1.34, .36), (1.34, .25), (1.25, .2), (1.14, .2)], gray_steel, 64)])
put('mg1_magnets', [plate(MAIN, 1.2225, 1.4975, [q], magnet) for q in vees(.59, .66, 1.15, .135, [(-.1053, -.0315), (-.1053, .0315), (.1053, .0315), (.1053, -.0315)], 8)])
put('mg1_bearings', ball_bearing(MAIN, 1.145, 1.225, .202, .36, 11, steel, cage) + ball_bearing(MAIN, 1.6, 1.68, .202, .36, 11, steel, cage))


def resolver(name, x0, x1, r, tab, feet):
    """The sensor that tells how the rotor stands: a ring with coils, and the oval plate on the shaft."""
    n, parts = 14, [plate(MAIN, x0 + .02, x1 - .02, [circle(r, 72), [(q * math.cos(t), q * math.sin(t)) for i in range(14) for w, q in ((-.5, r * .88), (-.22, r * .88), (-.22, r * .74), (.22, r * .74), (.22, r * .88)) for t in (TAU * (i + w) / 14,)]], sheets), ring(MAIN, x0 + .015, x1 - .015, r * .9, r * .985, black, 64)]
    parts += [pipe([tuple(p) for p in line], .009, copper, 6) for i in range(n) for line in wound(MAIN, x0 + .012, x1 - .012, r * .78, r * .86, .24, .012, TAU * i / n)]
    parts += [pipe([spot(MAIN, x, r + .014, .9 + TAU * i / 3) for x in feet], .013, steel, 10) for i in range(3)]
    plug_ = V(spot(MAIN, (x0 + x1) / 2, r + .05, tab))
    parts += [block((plug_[0] - .03, plug_[0] + .03), (plug_[1] - .05, plug_[1] + .05), (plug_[2] - .06, plug_[2] + .06), black, .015)]
    return put(name, parts + [plate(MAIN, x0 + .03, x1 - .03, [[((r * .66 + .022 * r / .4 * math.cos(4 * t)) * math.cos(t), (r * .66 + .022 * r / .4 * math.cos(4 * t)) * math.sin(t)) for t in np.linspace(0, TAU, 72, endpoint=False)], circle(.2, 40)], sheets)])


resolver('mg1_resolver', 1.265, 1.335, .36, .3, (1.2, 1.285))

# ---- motor-generator 2: 48 slots with wound copper, magnets in a V
SA, SB = 2.57, 3.078                                                               # its iron core is 50.8 mm long
R1, R0, DEEP = 1.32, .8095, .309
FIT = 1.295 / R1                                                                   # drawn 2 % smaller, so that it fits into the case
inner = []
for i in range(48):
    t = TAU * i / 48
    for r, w in ((R0, -.5 * TAU / 48), (R0, -.0116), (R0 + .012, -.0116), (R0 + .03, -.032), (R0 + DEEP - .02, -.032), (R0 + DEEP, -.018), (R0 + DEEP, .018), (R0 + DEEP - .02, .032), (R0 + .03, .032), (R0 + .012, .0116), (R0, .0116)):
        inner.append((r * FIT * math.cos(t + w), r * FIT * math.sin(t + w)))
ear = [(TAU * i / 3 + .9) for i in range(3)]
edge = [(R1 * FIT * math.cos(t), R1 * FIT * math.sin(t)) for t in np.linspace(0, TAU, 144, endpoint=False)]
put('mg2_stator', [plate(MAIN, SA + i * (SB - SA) / 12 + .0015, SA + (i + 1) * (SB - SA) / 12 - .0015, [edge, inner], sheets) for i in range(12)] + [ring(MAIN, SA, SB, 1.16 * FIT, (R1 - .012) * FIT, sheets, 128)])
put('mg2_stator_bolts', [q for t in ear for p in (spot(MAIN, SB + .003, 1.235, t),) for q in (bolt(p, .05, steel, X), pipe([(SA - .14, p[1], p[2]), p], .024, steel, 10))])
wires = [pipe([spot(MAIN, x, r * FIT, TAU * i / 48 + w) for x in (SA - .03, SB + .03)], .0125, copper, 6, 64) for i in range(48) for r in np.linspace(R0 + .045, R0 + DEEP - .03, 8) for w in (-.0145, .0145)]
rng = np.random.default_rng(3)
ends = []
for lo, hi in ((SA - .15, SA - .015), (SB + .015, SB + .155)):                     # the ends of the coils: bundles that cross over from slot to slot
    s = 1 if hi > SB else -1
    near, far = (lo, hi) if s > 0 else (hi, lo)
    for layer, r in enumerate(np.linspace(R0 + .07, R0 + DEEP - .045, 6)):
        for i in range(24):
            t, span = TAU * (i + .5 * (layer % 2)) / 24, TAU * 5 / 48
            high = .62 + .3 * math.sin(math.pi * layer / 5) + .06 * rng.random()
            pts = [(near, t), (near + (far - near) * high * .7, t + .04), (near + (far - near) * high, t + span * .3), (near + (far - near) * high, t + span * .7), (near + (far - near) * high * .7, t + span - .04), (near, t + span)]
            ends.append(pipe(curve([spot(MAIN, x, (r + .012 * math.sin(3 * q + i)) * FIT, q) for x, q in pts], .05), .024, copper, 6))
    ends += [tube(MAIN, [(near + (far - near) * p, (R0 + q) * FIT) for p, q in ((.0, .05), (.55, .05), (.72, .1), (.72, .22), (.55, .28), (.0, .28))], copper, 96)]
put('mg2_windings', wires + ends)
cords = []
for lo, hi in ((SA - .156, SA - .05), (SB + .05, SB + .162)):
    for i in range(24):
        t = TAU * i / 24
        o, top = (lo, lo) if lo < SA else (hi, hi)
        base = hi if lo < SA else lo
        cords.append(pipe(curve([spot(MAIN, base, (R0 + .035) * FIT, t), spot(MAIN, top + (base - top) * .18, (R0 + .07) * FIT, t + .02), spot(MAIN, top, (R0 + .15) * FIT, t + .07), spot(MAIN, top + (base - top) * .18, (R0 + .235) * FIT, t + .12), spot(MAIN, base, (R0 + .285) * FIT, t + .14)], .04), .011, lacing, 6))
put('mg2_lacing', cords)
G0 = R0 * FIT - .0075
TWO = vees(.57, .69, .95, .155, room(.0894, .036, .026), 8)                          # magnets of 17.88 x 7.16 mm
voids = [rounded([((r) * math.cos(TAU * (i + .5) / 8 + w), r * math.sin(TAU * (i + .5) / 8 + w)) for r, w in ((.33, -.2), (.5, -.17), (.52, 0), (.5, .17), (.33, .2))], 2) for i in range(8)]
put('mg2_rotor', rotor(np.linspace(SA, SB, 11), G0, .255, *TWO, *voids) + [tube(MAIN, [(2.24, .08), (3.37, .08), (3.37, .155), (3.25, .155), (3.25, .2), (3.16, .2), (3.14, .256), (2.5, .256), (2.48, .19), (2.435, .172), (2.24, .172)], gray_steel, 64), tube(MAIN, [(3.12, .254), (3.15, .254), (3.15, .31), (3.12, .33)], gray_steel, 64)])
put('mg2_rotor_plates', [ring(MAIN, SA - .03, SA - .001, .256, G0 - .012, steel, 128), ring(MAIN, SB + .001, SB + .03, .256, G0 - .012, steel, 128)] + [ring(MAIN, *q, .6, .64, gray_steel, 96) for q in ((SA - .034, SA - .03), (SB + .03, SB + .034))])
put('mg2_magnets', [plate(MAIN, SA + .0075, SB - .0075, [q], magnet) for q in vees(.57, .69, .95, .155, [(-.0894, -.0355), (-.0894, .0355), (.0894, .0355), (.0894, -.0355)], 8)])
put('mg2_bearings', ball_bearing(MAIN, 2.342, 2.43, .174, .32, 10, steel, cage) + ball_bearing(MAIN, 3.265, 3.35, .157, .3, 10, steel, cage))
resolver('mg2_resolver', 3.155, 3.245, .48, .5, (3.2, 3.39))

# ---- the oil pump behind the rear cover, driven by the engine through both rotors
PUMP = [3.4, 3.47]
put('oil_pump_shaft', [solid(MAIN, [(2.03, .045), (2.035, .055), (2.2, .055), (2.21, .05), (3.38, .05), (3.385, .056), (3.475, .056), (3.48, .05)], gray_steel, 32)])
INNER, OFF = 10, .018
lobe = lambda n, r, h: [((r + h * math.cos(n * t)) * math.cos(t), (r + h * math.cos(n * t)) * math.sin(t)) for t in np.linspace(0, TAU, n * 12, endpoint=False)]
put('oil_pump_drive_rotor', [plate((MAIN[0] + OFF, MAIN[1]), *PUMP, [lobe(INNER, .165, OFF), circle(.058, 32, (-OFF, 0))], gray_steel, 40)])
put('oil_pump_driven_rotor', [plate(MAIN, *PUMP, [circle(.25, 72), lobe(INNER + 1, .186, OFF * .95)], dark_steel, 40)])
cap = [ring(MAIN, 3.475, 3.51, .09, .36, alloy, 64), solid(MAIN, [(3.505, .13), (3.53, .125), (3.535, .11), (3.535, .05)], alloy, 48), solid(MAIN, [(3.475, .09), (3.51, .09)], alloy, 40)]
for i in range(4):
    p = V(spot(MAIN, 3.475, .375, .6 + TAU * i / 4))
    cap += [pipe([p, p + (.035, 0, 0)], .065, alloy, 20)]
put('oil_pump_cover', cap)
put('oil_pump_cover_bolts', [q for i in range(4) for p in (V(spot(MAIN, 3.51, .375, .6 + TAU * i / 4)),) for q in (bolt(p, .045, steel, X), pipe([p - (.1, 0, 0), p], .026, steel, 10))])
put('oil_pump_plug', [solid(MAIN, [(3.53, .055), (3.55, .055), (3.555, .05), (3.555, .03), (3.545, .03), (3.545, .001)], steel, 6), ring(MAIN, 3.532, 3.54, .055, .068, green, 32)])
put('oil_pump_o_ring', [tube(MAIN, [(3.466 + .008 * math.cos(t), .285 + .008 * math.sin(t)) for t in np.linspace(0, TAU, 8, endpoint=False)], green, 72)])
net = [block((1.85, 2.2), (2.63, 2.71), (.15, .85), black, .03), *[block((x - .03, x + .03), (2.55, 2.64), (z - .03, z + .03), black, .01) for x in (1.9, 2.15) for z in (.165, .835)], pipe([(2.02, 2.69, .3), (2.02, 2.86, .3)], .06, black, 20), pipe([(2.02, 2.84, .3), (2.02, 2.855, .3)], .07, green, 20)]
net += [block((1.87 + i * .052, 1.88 + i * .052), (2.617, 2.632), (.18, .82), dark_steel, .002) for i in range(7)] + [block((1.87, 2.19), (2.617, 2.632), (.18 + i * .105, .19 + i * .105), dark_steel, .002) for i in range(7)]
put('oil_strainer', net)
put('oil_magnet', [block((1.62, 1.76), (2.572, 2.62), (.5, .68), magnet, .02)])

# ---- the parking lock: the actuator turns the lever, its rod pushes the sleeve below the pawl
lock = lambda x, up, ahead: (x, MAIN[0] + up, MAIN[1] + ahead)
PAWL = [(-.44, .52), (-.50, .43), (-.56, .47), (-.70, .38), (-.84, .2), (-.97, .17), (-1.06, .24), (-1.02, .36), (-.9, .44), (-.83, .56), (-.73, .72), (-.64, .74), (-.54, .62)]
AIM = math.atan2(.475, -.47)
turn_ = round(AIM / (TAU / NOTCH) - .5) + .5                                      # the gap between two notches that is nearest to the pawl's tooth
put('parking_pawl', [plate(MAIN, 1.855, 1.93, [rounded(PAWL, 1, .12), circle(.045, 20, (-.975, .265))], gray_steel)])
put('parking_pawl_shaft', [pipe([lock(1.685, -.975, .265), lock(2.345, -.975, .265)], .043, steel, 20), coil(lock(1.94, -.975, .265), lock(2.06, -.975, .265), .06, 5, .009, steel, 6, 14), pipe([lock(1.94, -.915, .265), lock(1.935, -.8, .42)], .009, steel, 6)])
HINGE, ROD = (2.1, -.62), (-.79, .7)                                               # where the lever turns, and the line of the rod
put('parking_lever', [pipe([lock(2.1, -.62, .76), lock(2.1, -.62, .8)], .14, gray_steel, 28), block((2.06, 2.14), (MAIN[0] - .84, MAIN[0] - .6), (MAIN[1] + .76, MAIN[1] + .8), gray_steel, .015), pipe([lock(2.1, -.62, .76), lock(2.1, -.62, 1.36)], .045, steel, 20)] +
    [pipe([lock(2.1 + .135 * math.cos(t), -.62 + .135 * math.sin(t), .76), lock(2.1 + .135 * math.cos(t), -.62 + .135 * math.sin(t), .8)], .03, gray_steel, 12) for t in (.5, 1.1, 1.7)])
put('parking_rod', [pipe(curve([lock(2.1, -.8, .81), lock(2.1, -.8, .7), lock(2.04, -.79, .7), lock(1.9, -.79, .7), lock(1.72, -.79, .7)], .04), .018, steel, 10), pipe([lock(1.83, *ROD), lock(1.875, *ROD), lock(1.95, *ROD), lock(1.96, *ROD)], [.03, .055, .055, .035], gray_steel, 24), coil(lock(1.96, *ROD), lock(2.06, *ROD), .036, 6, .007, steel, 6, 14)])
put('parking_sleeve', [pipe([lock(1.705, -.9, .815), lock(1.86, -.9, .815)], .075, gray_steel, 20), block((1.715, 1.83), (MAIN[0] - .87, MAIN[0] - .74), (MAIN[1] + .64, MAIN[1] + .8), gray_steel, .03)])
put('parking_detent', [slab([lock(2.12 + x, .0 + y, .83) for x, y in ((-.03, -.49), (.03, -.49), (.045, -.2), (-.045, -.2))][::-1], .012, steel, .01, .003), pipe([lock(2.07, -.49, .815), lock(2.17, -.49, .815)], .022, steel, 12), bolt(lock(2.12, -.23, .83), .04, steel, Z), pipe([lock(2.12, -.23, .78), lock(2.12, -.23, .84)], .022, steel, 10), pipe([lock(2.09, -.23, .785), lock(2.35, -.23, .785)], .03, steel, 14)])
E1 = V(lock(2.1, -.62, 1.36))                                                      # the actuator on the front of the case
act = [pipe([E1, E1 + Z * .02, E1 + Z * .05, E1 + Z * .2, E1 + Z * .24, E1 + Z * .25], [.33, .345, .345, .345, .32, .28], black, 56), pipe([E1 + Z * .24, E1 + Z * .27], .2, black, 40), pipe([E1 + Z * .26, E1 + Z * .28], .05, black, 20)]
EYES = [E1 + V((.4 * math.cos(t), .4 * math.sin(t), .0)) for t in (2.2, 4.3, .1)]
act += [pipe([p + Z * .03, p + Z * .15], .075, black, 24) for p in EYES] + [block(tuple(sorted((p[0], (p[0] + E1[0]) / 2))), (p[1] - .06, p[1] + .06), (E1[2] + .04, E1[2] + .14), black, .02) for p in EYES]
act += [block((E1[0] - .1, E1[0] + .1), (E1[1] + .3, E1[1] + .5), (E1[2] + .06, E1[2] + .2), black, .02)]
put('shift_actuator', act)
put('shift_actuator_bolts', [q for p in EYES for q in (bolt(p + Z * .15, .06, steel, Z), pipe([p - Z * .12, p + Z * .15], .035, steel, 12))])
put('shift_actuator_seal', [pipe([E1 - Z * .05, E1 - Z * .005], .085, green, 28)])

# ---- the seals of the shafts
put('input_shaft_seal', [tube(MAIN, [(1.02, .2), (1.02, .195), (1.045, .135), (1.05, .115), (1.07, .125), (1.07, .19), (1.085, .195), (1.085, .21), (1.02, .21)], rubber, 56)])
put('drive_shaft_seals', [tube(DIFF, [(x, .2), (x + s * .02, .2), (x + s * .07, .205), (x + s * .07, .25), (x + s * .08, .25), (x + s * .08, .275), (x, .275)][::s], rubber, 56) for x, s in ((1.085, 1), (2.995, -1))])

# ---- the case: one shape outside, hollow inside, cut into housing, motor case, and rear cover
far = lambda c, y, z: np.hypot(y - c[0], z - c[1])
slab_ = lambda x, a, b: np.maximum(a - x, x - b)
BARREL = ([.7, .86, 2.4, 3.3, 3.42, 3.5], [1.5, 1.5, 1.42, 1.4, 1.33, 1.15])
AXLE = ([1.08, 1.28, 1.5, 1.62, 2.33, 2.7, 3.0], [.42, .56, .78, .9, .9, .47, .42])
both = lambda *q: np.maximum.reduce(np.broadcast_arrays(*q))
cube = lambda x, y, z, q, e=.1: smax(smax(slab_(x, *q[:2]), slab_(y, *q[2:4]), e), slab_(z, *q[4:]), e)
SUMP, TOP = (1.35, 2.85, 2.5, 3.9, -.6, 1.9), (.9, 2.9, 4.95, 6.22, 1.7, 2.6)


def barrel(x, y, z):
    return smax(far(MAIN, y, z) - np.interp(x, *BARREL), slab_(x, .5, 3.5), .03)


def outside(x, y, z):
    f = barrel(x, y, z)
    f = smin(f, smax(far(DIFF, y, z) - np.interp(x, *AXLE), slab_(x, 1.08, 3.0), .03), .12)
    f = smin(f, smax(far(COUNTER, y, z) - .8, slab_(x, 1.5, 2.44), .05), .12)
    f = smin(f, cube(x, y, z, SUMP, .2), .08)
    return smin(f, cube(x, y, z, TOP, .1), .08)


def hollow(x, y, z):
    """What is empty inside, in all three pieces."""
    rm, rd, rc = far(MAIN, y, z), far(DIFF, y, z), far(COUNTER, y, z)
    o = outside(x, y, z) + .065
    f = both(rm - 1.40, x - 1.0)                                                   # the bell
    f = np.minimum(f, both(rm - 1.27, x - 1.595))                                  # motor-generator 1
    f = np.minimum(f, both(rm - 1.345, x - 1.075))                                 # the seat of the front plate
    f = np.minimum(f, both(rm - .365, slab_(x, 1.5, 1.71)))
    f = np.minimum(f, both(o, slab_(x, 1.69, 2.34)))                               # the gears
    f = np.minimum(f, both(rd - np.interp(x, *AXLE) + .07, slab_(x, 1.27, 2.2)))   # the differential
    f = np.minimum(f, both(rd - .325, slab_(x, 1.14, 2.34)))
    f = np.minimum(f, rd - .278)
    f = np.minimum(f, both(rc - .345, slab_(x, 1.605, 1.72)))                      # the bearings of the counter shaft
    f = np.minimum(f, both(rc - .365, slab_(x, 2.2, 2.33)))
    f = np.minimum(f, both(cube(x, y, z, SUMP, .2) + .07, 1.36 - rm, .94 - rd, 1.42 - x, x - 2.78))   # the room for the oil
    f = np.minimum(f, both(cube(x, y, z, TOP, .1) + .07, 1.5 - rm))                # the room for the cable terminals
    f = np.minimum(f, both(slab_(x, 1.48, 1.64), slab_(z, 1.86, 2.4), slab_(y, 4.9, 5.7)))      # the ways of the leads to the terminals
    f = np.minimum(f, both(slab_(x, 2.38, 2.58), slab_(z, 1.86, 2.4), slab_(y, 4.9, 5.7)))
    f = np.minimum(f, both(rm - 1.325, slab_(x, 2.4, 3.38)))                      # motor-generator 2
    f = np.minimum(f, both(rm - .322, slab_(x, 2.3, 2.5)))
    f = np.minimum(f, both(rm - .26, slab_(x, 3.395, 3.6)))                       # the oil pump
    f = np.minimum(f, both(rm - .303, slab_(x, 3.2, 3.352)))
    f = np.minimum(f, both(rm - .09, slab_(x, 2.3, 3.6)))
    f = np.minimum(f, both(np.hypot(x - 2.1, y - MAIN[0] + .62) - .087, MAIN[1] + .8 - z))      # the shaft of the parking lever
    return f


def case(x, y, z, piece):
    o = outside(x, y, z)
    lip = smax(smax(o - .085, slab_(x, SPLIT - .065, SPLIT + .065), .05), y - 5.0, .05)
    o = smin(o, lip, .03)
    o = smin(o, smax(far(MAIN, y, z) - 1.62, slab_(x, .5, .84), .04), .03)
    o = smin(o, smax(smax(far(MAIN, y, z) - 1.475, slab_(x, REAR - .055, REAR + .055), .045), y - 5.0 - 9 * (z < 1.6), .05), .03)
    for p, q in [(E1, .3)] + [(p, .078) for p in EYES]:                            # where the actuator of the parking lock is bolted on
        o = smin(o, both(np.hypot(x - p[0], y - p[1]) - q, slab_(z, MAIN[1] + .9, E1[2] + (.0 if q > .1 else .03))), .03)
    if piece == 2:                                                                 # ribs on the rear cover, and the seat of the pump
        r, t = far(MAIN, y, z), np.arctan2(z - MAIN[1], y - MAIN[0])
        rib = np.abs(((t * 9 / TAU + .5) % 1) - .5) * TAU / 9 * r - .025
        o = smin(o, smax(smax(rib, r - 1.25, .04), slab_(x, 3.3, 3.53), .03), .05)
        o = smin(o, both(r - .44, slab_(x, 3.3, 3.475)), .03)
        o = np.maximum(o, -both(r - .44, 3.475 - x))
    solid_ = np.sqrt((x - 1.75) ** 2 + (y - 5.38) ** 2 + (z - 1.22) ** 2) - .24          # the boss where a cable ends
    return np.maximum(o, -np.maximum(hollow(x, y, z), -solid_))


for i, (name, a, b) in enumerate((('transaxle_housing', .7, SPLIT), ('transaxle_motor_case', SPLIT, REAR), ('transaxle_rear_cover', REAR, 3.7))):
    flat = [(a, 1), (b, 1), (b, 8), (a, 8)]                                        # the faces where the pieces meet are cut flat
    put(name, [sculpt(name, lambda x, y, z: case(x, y, z, i), (a - .06, min(b + .06, 3.56)), (2.2, 6.3), (-1.75, 3.1), alloy, .026, .25, None, [(flat, 'z', -3, 4.5, 'only')])])
front = [tube(MAIN, [(1.0, .212), (1.03, .212), (1.09, .212), (1.14, .26), (1.14, .362), (1.21, .362), (1.21, .39), (1.1, .43), (1.07, .5), (1.05, 1.26), (1.07, 1.3), (1.07, 1.34), (1.01, 1.34), (1.0, 1.26), (.985, .6), (.96, .4), (.96, .24), (1.0, .212)][:-1], alloy, 96)]
for i in range(12):
    front.append(pipe([spot(MAIN, .985, .45, TAU * i / 12), spot(MAIN, 1.0, 1.24, TAU * i / 12)], [.03, .015], alloy, 8))
put('transaxle_front_plate', front)
put('transaxle_front_plate_bolts', [bolt(spot(MAIN, 1.008, 1.3, TAU * (i + .5) / 10), .045, steel, -X) for i in range(10)])


def along_edge(f, n):
    """Points on the edge of the case, about the same way apart, as seen from the middle of its flange."""
    o, pts = V((3.75, .45)), []
    r = np.linspace(.3, 3.4, 1500)
    for t in np.linspace(0, TAU, 720, endpoint=False):
        v = f(o[0] + r * math.cos(t), o[1] + r * math.sin(t)) < 0
        if v.any():
            q = r[len(v) - 1 - v[::-1].argmax()]
            pts.append(o + q * V((math.cos(t), math.sin(t))))
    way_ = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])])
    return [p for s in np.linspace(0, way_[-1], n, endpoint=False) for p in (pts[int(np.searchsorted(way_, s))],) if p[0] < 5.1]


EDGE = along_edge(lambda y, z: outside(np.full_like(y, SPLIT), y, z), 20)
put('transaxle_case_bolts', [q for p in EDGE for q in (pipe([(SPLIT - .1, *p), (SPLIT + .1, *p)], .085, alloy, 20), bolt((SPLIT + .1, *p), .06, steel, X))] + [bolt((REAR + .05, MAIN[0] + 1.425 * math.cos(t), MAIN[1] + 1.425 * math.sin(t)), .05, steel, X) for t in np.linspace(.75, TAU - .75, 12)])
put('transaxle_engine_bolts', [q for t in (-.9, 2.3) for p in (V(spot(MAIN, .84, 1.55, t)),) for q in (pipe([p - X * .12, p + X * .02], .11, alloy, 20), bolt(p + X * .02, .09, steel, X))])
for name, p in (('filler_plug', (DIFF[0] + .02, DIFF[1] - .6)), ('drain_plug_transaxle', (DIFF[0] - .6, DIFF[1] + .06))):
    c = V((1.25, *p))                                                              # both look at the engine's side
    put(name, [pipe([c, c + X * .17], .135, alloy, 32), pipe([c - X * .035, c - X * .03, c - X * .004], [.1, .115, .115], steel, 32), pipe([c - X * .042, c - X * .034], .055, black, 6)])
    put(name + '_gasket', [pipe([c - X * .005, c + X * .006], .122, copper, 32)])
put('transaxle_breather', [upright(1.5, 2.1, [(6.2, .05), (6.27, .05), (6.27, .07), (6.3, .075), (6.33, .06), (6.335, .001)], steel, 20)])

# ---- the left engine mount: a bracket on top of the case, and a rubber bush at the body's side
FEET = ((3.0, .8), (3.0, 1.36), (3.2, 1.08))
put('transaxle_mount_bracket', [slab([(2.88, 5.5, .68), (3.25, 5.5, .7), (3.5, 5.5, 1.0), (3.5, 5.5, 1.46), (2.88, 5.5, 1.48)][::-1], .05, rough, .08, .015), *[pipe([(x, MAIN[0] + math.sqrt(1.96 - (z - MAIN[1]) ** 2) - .03, z), (x, 5.49, z)], .11, rough, 24) for x, z in FEET],
    block((3.42, 3.52), (5.22, 5.5), (1.02, 1.46), rough, .03), pipe([(3.5, 5.36, 1.3), (3.62, 5.36, 1.3)], .1, rough, 24)])
put('transaxle_mount_bolts', [bolt((x, 5.5, z), .075, steel) for x, z in FEET])
put('transaxle_mount', [pipe([(3.6, 5.36, 1.3), (3.9, 5.36, 1.3)], .2, rubber, 36), tube((5.36, 1.3), [(3.63, .19), (3.87, .19), (3.87, .25), (3.63, .25)], steel, 40), block((3.88, 3.97), (5.06, 5.66), (.95, 1.65), steel, .03), block((3.66, 3.92), (5.08, 5.16), (1.12, 1.48), steel, .02)])

# ---- the ends of the motor cables on top of the case, and the three terminals of each in the room below
for name, at in (('generator_cable_shell', V((2.2, 5.56, 1.4))), ('motor_cable_shell', V((2.6, 5.62, 1.35)))):
    put(name, [pipe([at - Y * .14, at - Y * .05, at + Y * .06, at + Y * .1], [.19, .19, .17, .16], alloy, 32), *[bolt(at + V((x, -.06, z)), .05, steel) for x, z in ((.0, .225), (.0, -.225))], *[pipe([at + V((0, -.1, z * 1.0)), at + V((0, -.05, z))], .065, alloy, 16) for z in (.225, -.225)]])
terminals = []
for x, r, low in ((1.56, 1.12, 1.56), (2.48, 1.06, 2.47)):                           # motor-generator 1, then 2
    terminals.append(block((x - .11, x + .11), (5.6, 5.72), (1.84, 2.4), black, .03))
    for z in (1.94, 2.12, 2.3):
        t = math.asin((z - MAIN[1]) / (r + .28))
        terminals += [pipe([(x, 5.7, z), (x, 5.78, z)], .035, steel, 12), bolt((x, 5.74, z), .045, steel), pipe(curve([(x, 5.64, z), (x, 5.5, z), spot(MAIN, low, r + .2, t), spot(MAIN, low, r, t)], .05), .026, copper, 8)]
put('motor_cable_terminals', terminals)
join('air_cleaner_bracket', [slab([(-.02, 5.9, 4.78), (.5, 5.9, 4.78), (.95, 5.86, 4.5), (1.75, 5.8, 4.3), (1.75, 5.8, 3.95), (.9, 5.86, 4.15), (.45, 5.9, 4.32), (-.02, 5.9, 4.36)], .05, black, .1, .01), upright(.24, 4.56, [(5.74, .1), (5.93, .1), (5.93, .055), (5.76, .055), (5.76, .001)], steel, 24)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
# two files, so that the shade of the closed case doesn't darken what is inside
CASE = set('''transaxle_mount transaxle_mount_bracket transaxle_mount_bolts transaxle_housing transaxle_motor_case transaxle_rear_cover transaxle_case_bolts transaxle_engine_bolts transaxle_breather filler_plug filler_plug_gasket drain_plug_transaxle drain_plug_transaxle_gasket
    generator_cable_shell motor_cable_shell air_cleaner_bracket shift_actuator shift_actuator_bolts drive_shaft_seals oil_pump_cover oil_pump_cover_bolts oil_pump_plug'''.split())
hold = bpy.data.collections.new('hold')
every = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for name, outer in (('transaxle', True), ('geartrain', False)):
    for o in every:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        (bpy.context.scene.collection if (o.name in CASE) == outer else hold).objects.link(o)
    m.export(f'{out}/{name}.glb')
