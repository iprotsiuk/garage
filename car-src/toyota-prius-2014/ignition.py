# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds the ignition and the engine's sensors of the 2014 Prius Two: the spark plugs in their wells, the coils with their bolts and connectors, the sensors for the camshaft, the crankshaft, knocking, and the coolant temperature, the oil pressure switch, and both exhaust sensors with their cables. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/ignition.py OUT_FOLDER

It writes ignition.glb. The wells and the faces that the sensors are bolted to are in engine.py, and so is the intake pressure sensor. The air flow meter is in bay.py. The exhaust is in chassis.py. The shapes follow drawings of the parts, the sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from engine import CAM_EYE, CRANK_EYE, HEAT_EYE, KNOCK, LEAN_PLUG, OIL_EYE, SEAT_PLUG, WELLS, WELL_TOP, aim, rod, unit
from shapes import block, bolt, curve, join, loft, pipe, ring, rounded, slab

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
X, Y, Z = np.eye(3)
black, soot, gray = m.material('plastic', (.028, .028, .03), 0, .5), m.material('black_plastic', (.014, .014, .015), 0, .55), m.material('plastic_gray', (.075, .078, .082), 0, .6)
steel, zinc, brass = m.material('steel', (.52, .52, .53), .5, .34), m.material('zinc_plug', (.6, .6, .58), .6, .3), m.material('brass', (.6, .42, .16), .8, .35)
rubber, white, copper = m.material('rubber', (.02, .02, .021), 0, .7), m.material('ceramic', (.78, .77, .73), 0, .28), m.material('gasket_copper', (.5, .27, .14), .7, .4)
sleeve, green, iridium = m.material('dark', (.014, .014, .015), 0, .85), m.material('o_ring', (.03, .03, .032), 0, .6), m.material('iridium', (.66, .66, .67), .8, .25)
wire = lambda points, r=.035, mat=sleeve, n=10: pipe(curve(points, .07), r, mat, n)


def bar(c, d, up, wide, high, long, mat, r=.18):
    """A block with round edges along d from c. `wide` is across d and `up`, `high` along `up`."""
    d = unit(d)
    a = unit(np.cross(up, d))
    b = np.cross(d, a)
    line, e = rounded([(-wide / 2, -high / 2), (wide / 2, -high / 2), (wide / 2, high / 2), (-wide / 2, high / 2)], 2, r), min(.015, long / 5)
    return loft('b', [[tuple(V(c) + d * h + a * u * k + b * v * k) for u, v in line] for h, k in ((0, .9), (e, 1), (long - e, 1), (long, .9))], mat, 40)


def plug(c, d, up, points, wide=.19, high=.15, long=.26, mat=gray, r=.035):
    """A connector from c along d, with its lock on the side `up`, a rubber seal behind it, and its wire through the points."""
    c, d = V(c), unit(d)
    a = unit(np.cross(up, d))
    top = np.cross(d, a)
    return [bar(c, d, up, wide, high, long, mat), bar(c + top * (high / 2 + .012) + d * .03, d, up, wide * .42, .03, long * .7, mat), bar(c + top * (high / 2 + .032) + d * long * .5, d, up, wide * .5, .025, .05, mat),
            rod(c + d * (long - .01), d, [(0, .055), (.05, .055), (.06, .045), (.09, .045)], rubber, 16), wire([c + d * long, c + d * (long + .1), *points], r)]


# ---- the spark plugs: thread and electrodes below the seat, the hexagon, and the insulator with its ribs
lean = lambda parts, x, z: aim(parts, (x, WELL_TOP, z), (X, LEAN_PLUG))            # like the wells
plugs = []
for x, z in WELLS:
    p, had = V((x, SEAT_PLUG, z)), len(plugs)
    plugs += [rod(p, Y, [(-.265, .001), (-.265, .05), (-.255, .062)] + [(-.25 + i * .009, .07 if i % 2 else .062) for i in range(25)] + [(-.02, .06), (.0, .06)], zinc, 24), rod(p, Y, [(.0, .062), (.0, .1), (.018, .104), (.034, .1), (.034, .07)], steel, 32)]
    plugs += [rod(p, Y, [(.03, .07), (.03, .086), (.05, .09), (.1, .09)], zinc, 32), rod(p, Y, [(.1, .07), (.105, .081), (.255, .081), (.262, .074), (.262, .06)], zinc, 6), rod(p, Y, [(.25, .062), (.28, .06), (.29, .052)], zinc, 32)]
    plugs += [rod(p, Y, [(.28, .05)] + [(.29 + i * .022, .052 if i % 2 else .045) for i in range(7)] + [(.45, .048), (.6, .045), (.615, .04), (.615, .02)], white, 32), rod(p, Y, [(.6, .018), (.625, .018), (.63, .031), (.655, .033), (.67, .026), (.69, .033), (.71, .03), (.715, .001)], zinc, 24)]
    plugs += [rod(p, -Y, [(.26, .026), (.285, .022), (.285, .001)], white, 20), rod(p, -Y, [(.28, .008), (.298, .005), (.298, .001)], iridium, 12), pipe([p + (.045, -.255, 0), p + (.045, -.3, 0), p + (.038, -.312, 0), p + (-.008, -.314, 0)], .011, zinc, 8)]
    lean(plugs[had:], x, z)
join('spark_plugs', plugs)

# ---- the coils. Each has a tube down to its spark plug with a rubber boot, and is held by a bolt at its right end
coils, bolts, connectors = [], [], []
for x, z in WELLS:
    o = V((x - .3, 0, z + .02))
    at = lambda u, y, w: tuple(o + (u, y, w))
    low, had = SEAT_PLUG + .33, (len(coils), len(bolts), len(connectors))
    high = 7.97 - low                                                              # the tube reaches up to the coil
    c = V((x, low, z))
    coils += [rod(c, Y, [(.4, .001), (.4, .056), (.02, .056), (0, .062), (0, .09), (.03, .098), (.38, .098), (.4, .104), (.46, .104)], rubber, 32), rod(c, Y, [(.45, .05), (.45, .112), (high, .115), (high + .01, .1)], black, 32)]     # the boot is open below: the spark plug stands in it
    coils += [rod((x, 7.9, z), Y, [(0, .1), (.01, .112), (.1, .112), (.102, .16), (.12, .16), (.125, .12)], rubber, 32), slab([at(-.1, 8, .1), at(.12, 8.04, .13), at(.5, 8.04, .1), at(.56, 8.02, -.1), at(.1, 8.02, -.14), at(-.1, 8, -.1)], .05, black, .06, .02)]
    coils += [rod(at(0, 7.915, 0), Y, [(0, .07), (.085, .07), (.09, .065)], steel, 20), bar(at(.53, 7.975, -.06), (.03, 0, -1), Y, .15, .11, .12, black)]
    bolts += [bolt(at(0, 8.01, 0), .075, steel), pipe([at(0, 7.84, 0), at(0, 8.01, 0)], .032, steel, 12)]
    connectors += plug(at(.53, 7.975, -.15), (.03, 0, -1), Y, [at(.6, 7.97, -.5), at(.72, 7.93, -.58)], .18, .12, .2, gray, .04)
    for made, n in zip((coils, bolts, connectors), had):
        lean(made[n:], x, z)
join('ignition_coils', coils)
join('ignition_coil_bolts', bolts)
join('ignition_coil_plugs', connectors)


def position_sensor(c, d, side, long, r=.085):
    """A sensor that is pushed into the engine at c along -d, with an O-ring, and an ear for its bolt toward `side`. Returns where the bolt goes."""
    c, d, side = V(c), unit(d), unit(side)
    b = np.cross(d, side)
    ear = loft('e', [[tuple(c + d * h + side * u + b * v) for u, v in rounded([(-.13, -.07), (-.06, -.13), (.06, -.13), (.27, -.085), (.31, 0), (.27, .085), (.06, .13), (-.06, .13), (-.13, .07)], 2)] for h in (.004, .05)], black, 40)
    return [ear, rod(c, -d, [(-.01, r), (.05, r), (.055, r * .86), (.085, r * .86), (.09, r), (.13, r), (.14, r * .9), (long, r * .88), (long + .01, r * .8)], black, 28), ring(c - d * .07, r * .86, d, green, .03, .016, 32), rod(c + side * .2, d, [(0, .055), (.056, .055)], steel, 20)], c + side * .2 + d * .056


# ---- the camshaft position sensor, upright in the cylinder head's cover at the left end of the engine
c = CAM_EYE
body, spot = position_sensor(c, Y, (.6, 0, -.8), .17)
join('camshaft_sensor', body + [rod(c, Y, [(.04, .09), (.13, .09), (.15, .075)], black, 28), bar(c + (0, .15, -.08), Z, Y, .17, .15, .24, black)])
join('camshaft_sensor_bolt', [bolt(spot + (0, .01, 0), .075, steel), pipe([spot - (0, .25, 0), spot + (0, .01, 0)], .032, steel, 12)])
join('camshaft_sensor_plug', plug(c + (0, .15, .1), Z, Y, [c + (-.02, .2, .34), c + (-.12, .27, .31), c + (-.26, .29, .2)], .19, .165, .13))

# ---- the crankshaft position sensor, in the rear of the block beside the timing chain cover. It has a socket for two wires
c, d = CRANK_EYE, -Z
body, spot = position_sensor(c, d, (-.45, .9, 0), .62)
OUT = unit((.62, -.3, -.72))
head = c + d * .1
join('crankshaft_sensor', body + [rod(c, d, [(.04, .1), (.12, .1), (.15, .08)], black, 28), bar(head - OUT * .05, OUT, (.2, .9, -.2), .2, .15, .3, black)])
join('crankshaft_sensor_bolt', [bolt(spot + d * .01, .075, steel, d), pipe([spot - d * .25, spot + d * .01], .032, steel, 12)])
t = head + OUT * .17
join('crankshaft_sensor_plug', plug(t, OUT, (.2, .9, -.2), [t + OUT * .42 + (.05, .06, 0), t + OUT * .45 + (.02, .3, .06), (-2.62, 4.75, -.34), (-2.68, 5.1, -.32), (-2.95, 5.6, -.05), (-3.2, 6.1, .1), (-3.42, 6.6, .05)], .22, .17, .24))

# ---- the knock sensor: a ring on the front of the block under the intake manifold, with its connector hanging down
c = KNOCK
join('knock_sensor', [rod(c, Z, [(0, .11), (0, .15), (.03, .155), (.05, .145), (.17, .145), (.19, .12), (.19, .08)], black, 36), rod(c, Z, [(.18, .1), (.2, .1), (.205, .05)], steel, 28), bar(c + (0, -.11, .09), -Y, Z, .16, .13, .22, black)])
join('knock_sensor_bolt', [bolt(c + (0, 0, .215), .1, steel, Z), pipe([c - (0, 0, .25), c + (0, 0, .2)], .042, steel, 14)])
join('knock_sensor_plug', plug(c + (0, -.24, .09), -Y, Z, [c + (.03, -.66, .1), c + (.14, -.74, .12), c + (.3, -.7, .14)], .19, .16, .24))

# ---- the coolant temperature sensor, in the left end of the cylinder head
c = HEAT_EYE
join('coolant_temp_gasket', [rod(c, X, [(.0, .062), (.0, .098), (.016, .098), (.016, .062)], copper, 32)])
join('coolant_temp_sensor', [rod(c, -X, [(-.03, .058), (.12, .056), (.13, .034), (.3, .032), (.31, .001)], brass, 24), rod(c, X, [(.016, .06), (.016, .1), (.03, .104), (.045, .1)], brass, 32), rod(c, X, [(.04, .07), (.045, .109), (.1, .109), (.108, .09)], brass, 6), rod(c, X, [(.1, .075), (.16, .075), (.17, .06)], black, 24), bar(c + (.14, 0, 0), X, Y, .15, .13, .12, black)])
join('coolant_temp_sensor_plug', plug(c + (.21, 0, 0), X, Y, [c + (.42, .1, -.1), c + (.3, .32, -.16), c + (.05, .5, -.14)], .17, .15, .14))

# ---- the oil pressure switch, in the rear of the timing chain cover
c, d = OIL_EYE, -Z
join('oil_pressure_switch', [rod(c, -d, [(-.02, .05), (.1, .048), (.1, .001)], zinc, 20), rod(c, d, [(.005, .06), (.01, .135), (.11, .138), (.12, .12)], zinc, 6), rod(c, d, [(.11, .115), (.2, .115), (.24, .095), (.3, .09), (.3, .05), (.24, .05), (.24, .001)], black, 32), rod(c, d, [(.2, .02), (.34, .02), (.345, .012)], brass, 12)])
join('oil_pressure_switch_plug', [rod(c, d, [(.26, .02), (.26, .046), (.3, .046), (.31, .085), (.42, .08), (.45, .05), (.52, .045), (.53, .03)], soot, 24), wire([c + d * .5, c + d * .58, c + d * .62 + (.02, .1, 0), c + (.1, .5, -.42), c + (.25, .95, -.3), c + (.33, 1.45, -.16)], .03)])


def exhaust_sensor(c, d):
    """A sensor that is screwed into the exhaust at c and points along d: its tip, its gasket, the hexagon, and its case with the seal for the cable."""
    return [rod(c, d, [(-.24, .001), (-.24, .035), (-.06, .042), (-.05, .085), (0, .085)], steel, 24), rod(c, d, [(.0, .08), (.0, .115), (.022, .115), (.03, .1)], zinc, 32), rod(c, d, [(.025, .09), (.03, .127), (.12, .127), (.13, .11)], zinc, 6),
            rod(c, d, [(.12, .1), (.16, .098), (.17, .085), (.42, .083), (.44, .07), (.62, .068), (.63, .05)], steel, 32), rod(c, d, [(.6, .055), (.66, .055), (.72, .042)], rubber, 20)]


def cable_end(c, d, up, flat=1.0):
    return [bar(c, d, up, .2, .17 * flat, .3, soot), bar(V(c) + unit(d) * .27, d, up, .16, .13 * flat, .1, gray), rod(V(c) - unit(d) * .05, d, [(0, .035), (.07, .05 * min(flat * 1.2, 1))], rubber, 16)]


# ---- the air-fuel ratio sensor, in the upper end of the exhaust manifold's collector as in chassis.py, with its connector beside the timing chain cover
d = unit((.63, .45, -.61))
c = V((-.72, 5.58, -.87)) + .35 * V((.466, -.871, -.158)) + d * .385
t = c + d * .66
END, WAY = V((-2.55, 4.72, -.02)), unit((-1, -.1, .1))
join('air_fuel_sensor', exhaust_sensor(c, d) + [wire([t, t + d * .14, t + d * .25 + (-.08, .12, -.04), t + (-.3, .42, -.28), (-1.25, 5.75, -1.62), (-1.9, 5.35, -1.3), (-2.3, 5.0, -.75), (-2.38, 4.78, -.25), END - WAY * .16, END], .032, soot)] + cable_end(END, WAY, Y))
t = END + WAY * .36
join('air_fuel_sensor_plug', plug(t, WAY, Y, [t + (-.36, .06, .0), t + (-.5, .3, .02), (-3.3, 5.5, .0), (-3.42, 6.05, .05)], .22, .19, .16) + [block((-2.98, -2.72), (4.5, 4.59), (-.1, .12), steel, .01), block((-2.92, -2.78), (4.5, 4.53), (.08, .46), steel, .01)])

# ---- the oxygen sensor, in the left side of the front catalytic converter as in chassis.py. Its cable goes through the floor to a connector below the carpet
CAN, FALL = V((.3, 3.72, -1.62)), unit((0, -.47, -.883))
d = unit((.94, -.3, -.12))
c = CAN + FALL * 1.95 + d * .45
t = c + d * .66
HOLE, RISE, IN = V((1.5, 2.7, -4.69)), unit((0, .939, .344)), unit((0, .344, -.939))     # where the cable goes through the floor, up along it, and into the cabin
deep = HOLE + IN * .085
join('oxygen_sensor', exhaust_sensor(c, d) + [wire([t, t + d * .12, t + (.2, -.1, -.16), t + (.22, -.02, -.5), (1.5, 2.45, -4.25), HOLE - IN * .28, HOLE - IN * .05, HOLE], .032, soot), wire([HOLE, deep + X * .1, deep + X * .25], .03, soot)] + cable_end(deep + X * .28, X, IN, .55))
join('oxygen_sensor_grommet', [rod(HOLE, -IN, [(-.02, .06), (-.02, .13), (.02, .13), (.03, .1), (.06, .09), (.12, .06), (.13, .04)], rubber, 28)])
k = V((1.5, 2.45, -4.25))
join('oxygen_sensor_bracket', [bar(k + (-.1, .05, 0), X, Y, .1, .02, .34, steel), pipe([k + (.2, .04, 0), k + (.2, 1.18, 0)], .022, steel, 10), ring(k, .034, (0, .3, -1), gray, .06, .02, 20)])
join('oxygen_sensor_plug', [bar(deep + X * .64, X, IN, .2, .1, .16, gray), wire([deep + X * .8, deep + X * .95, deep + X * 1.1 + RISE * .15, deep + X * 1.15 + RISE * .5], .03)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/ignition.glb')
