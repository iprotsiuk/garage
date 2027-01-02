# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds the two cooling circuits of the 2014 Prius Two: the inverter's with its pump, tray, radiator, and five hoses, and the engine's with the water inlet that holds the thermostat, the radiator pipe, the heater pipe, and the hoses. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/cooling.py OUT_FOLDER

It writes cooling.glb. The radiator, the fans, the tanks, and the inverter are in bay.py, the engine's water pump is in engine.py. Shapes follow drawings and pictures of the parts, with sizes by eye.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from engine import COOLANT_OUT, GEARBOX, HEAD_OUTLET, INVERTER, LEAN, LOW_PIPE, TANK_LOW, TANK_TOP, THERMO, V, bent, flange, rod, unit
from shapes import block, bolt, crate, curve, cut, join, lathe, loft, pipe, ring, slab

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
black, dark, soot = m.material('plastic', (.028, .028, .03), 0, .5), m.material('dark', (.014, .014, .015), 0, .85), m.material('plastic_gray', (.075, .078, .082), 0, .6)
alloy, steel, zinc = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('steel', (.52, .52, .53), .5, .34), m.material('clip', (.36, .32, .24), .6, .42)
rubber, sleeve, green = m.material('rubber', (.02, .02, .021), 0, .7), m.material('sleeve', (.034, .034, .036), 0, .95), m.material('green', (.02, .3, .1), 0, .5)
sheet, fins, blue = m.material('galvanized', (.5, .51, .52), .6, .38), m.material('radiator_fins', (.2, .205, .21), .4, .55), m.material('plug_blue', (.03, .1, .4), 0, .5)
X, Y, Z = V((1., 0, 0)), V((0, 1., 0)), V((0, 0, 1.))


def clip(c, d, r, ear):
    """A spring band around a hose at c, along d, with its window and its two ears toward `ear`."""
    d = unit(d)
    e = unit(V(ear, float) - d * (V(ear, float) @ d))
    w = np.cross(d, e)
    at = lambda a, b, h: tuple(V(c) + d * a + w * b + e * h)
    plate = lambda a, b, h: loft('e', [[at(x, y, z) for x, y in ((a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1]))] for z in h], zinc, 30)
    return [ring(c, r, d, zinc, .055, .013, 32), plate((-.055, .055), (-.075, .075), (r + .005, r + .03)), plate((-.03, .03), (-.03, .03), (r + .03, r + .034)), plate((-.05, .0), (-.085, -.068), (r, r + .13)), plate((.0, .05), (.068, .085), (r, r + .13))]


def hose(name, points, r, ears=((0, 1, 0), (0, 1, 0)), ends=(1, 1), wrap=None, more=()):
    """A rubber hose along points, with a clip near each end where `ends` has one. `wrap`: from and to, as parts of its length, where a woven sleeve is around it."""
    line = curve(points, .07)
    n = len(line)
    parts = [pipe(line, r, rubber, 20)]
    for i, j, k in ((0, 1, 0), (-1, -2, 1)):
        if ends[k]:
            d = unit(line[j] - line[i])
            parts += clip(line[i] + d * .12, d, r, ears[k])
    if wrap:
        part = line[int(n * wrap[0]):max(int(n * wrap[1]), int(n * wrap[0]) + 3)]
        fine = curve(part[:-2:3] + [part[-1]], .03)
        parts.append(pipe(fine, [r + (.018 if i % 2 else .011) for i in range(len(fine))], sleeve, 20))
    return join(name, parts + list(more))


def stub(c, d, r, long, mat, n=28):
    """A pipe end with the bead that keeps a hose on."""
    return rod(c, d, [(0, r), (long - .12, r), (long - .1, r + .018), (long - .06, r + .018), (long - .04, r), (long, r * .97), (long, r * .78), (long - .1, r * .78), (long - .1, .001)], mat, n)


lean = math.radians(LEAN)
on_inverter = lambda x, y, z: INVERTER + V((x, y * math.cos(lean) - z * math.sin(lean), y * math.sin(lean) + z * math.cos(lean)))
CORE = V((0, 5.76, 7.1))                                                            # the middle of the inverter's radiator, in front of the top of the engine's

# ---- the inverter's coolant pump, under the front of the inverter
P = GEARBOX + (1.35, .05, 3.5)                                                     # the plane of its three feet
FEET = [P + V((math.cos(a), 0, math.sin(a))) * .53 for a in np.radians((20, 145, 262))]
AWAY = unit((-.35, .16, -1))                                                       # the way its outlet points: to the rear
SPOUT = P + (.2, .4, -.1)
TOP = P + (0, .93, 0)                                                              # the end of its inlet
body = [lathe(P - (0, .5, 0), Y, [(0, .001), (0, .2), (.02, .28), (.1, .31), (.62, .31), (.66, .4), (.82, .41), (.84, .37), (.88, .34), (.96, .27), (1.02, .2), (1.04, .001)], black, 48)]
body += [loft('v', [[tuple(P + (math.cos(a) * r, h, math.sin(a) * r)) for a, r in zip(np.linspace(0, 2 * math.pi, 40, endpoint=False), np.linspace(.25, .36, 40))] for h in (.32, .44, .48)], black, 30)]     # the widening channel around its wheel
body += [crate(P, (math.cos(a) * .405 - .02, math.cos(a) * .405 + .02), (.17, .33), (math.sin(a) * .405 - .02, math.sin(a) * .405 + .02), black, .006) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
body += [block((P[0] + math.cos(a) * .3 - .025, P[0] + math.cos(a) * .3 + .025), (P[1] - .47, P[1] + .1), (P[2] + math.sin(a) * .3 - .025, P[2] + math.sin(a) * .3 + .025), black, .008) for a in np.linspace(.2, 2 * math.pi + .2, 16, endpoint=False)]
body += [stub(P + (0, .5, 0), Y, .1, .43, black), rod(P + (0, .5, 0), Y, [(0, .17), (.05, .14), (.12, .1)], black)]
body += [loft('r', [[tuple(P + V((math.cos(a), 0, math.sin(a))) * u + (0, h, 0) + V((-math.sin(a), 0, math.cos(a))) * w) for u, h in ((.09, .48), (.24, .48), (.09, .68))] for w in (-.012, .012)], black, 20) for a in np.linspace(.3, .3 + 2 * math.pi, 6, endpoint=False)]
body += [stub(SPOUT, AWAY, .1, .62, black), rod(SPOUT, AWAY, [(-.05, .13), (.18, .13), (.24, .1)], black)]
for f in FEET:                                                                     # its feet, with a rubber ring and a steel sleeve in each
    d = unit(f - P)
    w = np.cross(Y, d)
    body += [loft('a', [[tuple(P + d * u + w * v + (0, h, 0)) for u, v in ((.26, -.17), (.5, -.1), (.5, .1), (.26, .17))] for h in (-.06, .06)], black, 20), rod(f - (0, .07, 0), Y, [(0, .135), (.14, .135)], black), rod(f - (0, .09, 0), Y, [(0, .1), (.18, .1)], rubber), rod(f - (0, .1, 0), Y, [(0, .055), (.2, .055)], steel)]
SOCKET = P + (.02, .05, .29)
body += [crate(SOCKET, (-.11, .11), (-.06, .06), (-.02, .16), black, .02)]
join('inverter_pump', body)
join('inverter_pump_bolts', [q for k, f in enumerate(FEET) for s in ((1,) if k == 2 else (-1,)) for q in (bolt(f + (0, s * .11, 0), .075, steel, (0, s, 0)), pipe([f - (0, .2, 0), f + (0, .2, 0)], .03, steel, 10))])
a, b = FEET[1] + (0, .115, 0), FEET[0] + (0, .115, 0)
join('inverter_pump_bracket', [slab([tuple(a + q) for q in ((-.1, 0, -.1), (-.1, 0, .1), (.12, 0, .14), (.12, 0, -.02))][::-1], .02, black, .05, .005), slab([tuple(b + q) for q in ((-.14, 0, .0), (-.14, 0, .17), (.1, 0, .1), (.1, 0, -.1))][::-1], .02, black, .05, .005),
                                loft('s', [[tuple(a * (1 - t) + b * t + V((0, -.17 * math.sin(math.pi * t) ** .6, .3 * math.sin(math.pi * t) ** .6 + .03)) + (0, h, w)) for h, w in ((0, -.05), (0, .05), (-.02, .05), (-.02, -.05))] for t in np.linspace(0, 1, 14)], black, 30),
                                loft('s', [[tuple(a + (-.06 - u, h, w)) for w in (-.05, .05)] + [tuple(a + (-.06 - u, h - .02, w)) for w in (.05, -.05)] for u, h in ((0, 0), (.1, .0), (.14, .05), (.15, .22), (.11, .26))], black, 30)])
join('inverter_pump_plug', [crate(SOCKET, (-.12, .12), (-.07, .075), (.1, .34), soot, .02), crate(SOCKET, (-.05, .05), (.07, .11), (.12, .3), soot, .01), crate(SOCKET, (-.1, .1), (-.05, .05), (.33, .36), blue, .01)] + [pipe(curve([SOCKET + (k * .05, 0, .35), SOCKET + (k * .05, -.02, .42), SOCKET + (-.18 + k * .02, -.06, .5), SOCKET + (-.42, -.02 + k * .02, .48)]), .018, c, 8) for k, c in ((-1, dark), (0, blue), (1, zinc))] +
     [pipe(curve([SOCKET + (-.38, -.02, .48), SOCKET + (-.7, .1, .42), SOCKET + (-1.05, .4, .2), SOCKET + (-1.2, .9, -.1)]), .045, dark, 12)])
# the plate that it stands on, welded to the side rail
base = P - (0, .11, 0)
foot = slab([tuple(base + q) for q in ((-.66, 0, .47), (-.27, 0, .47), (-.2, 0, .1), (.28, 0, .1), (.34, 0, .36), (.66, 0, .36), (.66, 0, -.05), (.4, 0, -.7), (-.2, 0, -.7), (-.66, 0, .05))], .045, sheet, .1, .01)
cut(foot, pipe([base - (0, .3, 0), base + (0, .3, 0)], .35, sheet, 40))
join('inverter_pump_mount', [foot, slab([tuple(base + q) for q in ((.56, .48, .42), (.64, .48, .42), (.64, .48, -.3), (.56, .48, -.3))], .5, sheet, .02, .01)] + [bolt(base + (.56, .24, z), .08, steel, (-1, 0, 0)) for z in (-.1, .28)])

# ---- the tray that carries the inverter
T = GEARBOX + (1.2, 1.7, 0)                                                        # a point on its upper side, above the transaxle
tray = slab([tuple(T + q) for q in ((-.9, 0, 2.95), (-.78, 0, 2.4), (-.72, 0, 1.45), (-.25, 0, 1.3), (.45, 0, 1.3), (.95, 0, 1.7), (1.35, 0, 2.5), (1.4, 0, 3.75), (.95, 0, 3.95), (-.45, 0, 3.95), (-.88, 0, 3.7))][::-1], .05, sheet, .22, .012)
for x, z, r in ((-.45, 3.0, .2), (.5, 2.35, .17), (.0, 2.1, .12), (.95, 3.1, .17), (.3, 3.3, .24), (-.35, 2.0, .1)):
    cut(tray, pipe([T + (x, -.3, z), T + (x, .3, z)], r, sheet, 28))
rim = lambda q: pipe([T + (x, -.01, z) for x, z in q], .035, sheet, 8)
tray = [tray, rim(((-.82, 2.9), (-.72, 2.4), (-.66, 1.5))), rim(((.47, 1.36), (.9, 1.74), (1.28, 2.5), (1.34, 3.7)))] + [pipe([T + (x, .0, 1.5), T + (x + .12, .0, 2.9)], .03, sheet, 8) for x in (-.1, .22)]
LEGS = [(-.6, 1.62), (1.0, 2.0), (-.62, 3.72), (1.12, 3.72)]                       # where the inverter stands on it
for x, z in LEGS:
    foot = T + (x, 0, z)
    local = (foot - INVERTER)[2]
    high = on_inverter(0, -1.05, (local + 1.05 * -math.sin(lean) * -1) / math.cos(lean))[1] - foot[1]
    tray += [loft('l', [[tuple(foot + (u * k, h, w * k)) for u, w in ((-.17, -.15), (.17, -.15), (.17, .15), (-.17, .15))] for h, k in ((-.02, 1.25), (.06, 1), (max(high - .09, .08), .85), (max(high - .06, .1), .8))], sheet, 30)]
face = GEARBOX + (0, 0, 1.2)                                                      # the front of the flat top of the transaxle
tray += [slab([tuple(face + q) for q in ((.3, 1.72, .0), (1.25, 1.72, .0), (1.25, 1.72, .05), (.3, 1.72, .05))][::-1], .55, sheet, .03, .01), loft('k', [[tuple(face + (u, 1.7, w)) for u in (.35, 1.2)] + [tuple(face + (u, 1.65, w)) for u in (1.2, .35)] for w in (.0, .2)], sheet, 20)]
BOLTS = [(face + (x, y, .05), Z) for x, y in ((.45, 1.5), (1.1, 1.5), (.45, 1.28), (1.1, 1.28))] + [(T + (.1, 0, 1.62), Y)]
tray += [slab([tuple(T + q) for q in ((-.05, .0, 1.72), (.25, .0, 1.72), (.25, .0, 1.3), (-.05, .0, 1.3))], .04, sheet, .04, .01), pipe([T + (.1, -.55, 1.62), T + (.1, 0, 1.62)], .09, alloy, 16)]
post = T + (.62, 0, 1.42)                                                          # the arm at the rear that holds the tank
tray += [loft('p', [[tuple(post + (u + x, h, w + z)) for u, w in ((-.12, -.03), (.12, -.03), (.12, .03), (-.12, .03))] for x, h, z in ((0, -.02, 0), (0, .25, 0), (.0, .5, -.05), (.0, .75, -.2))], sheet, 30)]
join('inverter_tray', tray)
join('inverter_tray_bolts', [bolt(p, .1, steel, d) for p, d in BOLTS])

# ---- the radiator of the inverter: a low one, bolted to the top of the condenser
core = [block((-3.2, 3.2), (CORE[1] - .36, CORE[1] + .36), (CORE[2] - .055, CORE[2] + .055), fins, .01)]
core += [block((-3.22, 3.22), (CORE[1] + y - .008, CORE[1] + y + .008), (CORE[2] - .075, CORE[2] + .075), steel, .003) for y in np.linspace(-.34, .34, 15)]
core += [block((-3.3, 3.3), (CORE[1] + y - .025, CORE[1] + y + .025), (CORE[2] - .09, CORE[2] + .09), alloy, .01) for y in (-.39, .39)]
ENDS = []
for s in (1, -1):
    x = lambda a, b: tuple(sorted((s * a, s * b)))
    core += [block(x(3.2, 3.42), (CORE[1] - .44, CORE[1] + .44), (CORE[2] - .1, CORE[2] + .1), black, .05), block(x(3.24, 3.38), (CORE[1] + .42, CORE[1] + .56), (CORE[2] - .05, CORE[2] + .05), black, .02)]
    end = V((s * 3.4, CORE[1] + .2, CORE[2] + .06))
    core += [stub(end, (s, 0, 0), .095, .34, black), rod(end, (s, 0, 0), [(0, .13), (.05, .13), (.07, .1)], black)]
    core += [block(x(3.3, 3.56), (CORE[1] - .62, CORE[1] - .1), (CORE[2] - .12, CORE[2] - .1), steel, .01)]
    ENDS.append(end + (s * .34, 0, 0))
join('inverter_radiator', core)
join('inverter_radiator_bolts', [bolt((s * 3.35, CORE[1] + y, CORE[2] - .12), .07, steel, (0, 0, -1)) for s in (1, -1) for y in (-.5, -.24)])

# ---- the five hoses of the inverter's circuit, in the order of the flow
HIGH, LOW = GEARBOX + (.75, .2, 1.28), GEARBOX + (.75, -.35, 1.3)                  # the two pipes of the transaxle
join('transaxle_coolant_pipes', [q for c in (HIGH, LOW) for q in (stub(c + Z * .05, Z, .1, .45, alloy), rod(c, Z, [(.05, .17), (.1, .17), (.14, .12)], alloy))])
hose('inverter_hose_tank_pump', [TANK_LOW - (.1, 0, .16), TANK_LOW + (.01, 0, .02), TANK_LOW + (.2, -.1, .36), (4.72, 6.3, 3.1), (4.86, 5.95, 3.9), (4.87, 5.7, 4.6), (4.62, 5.46, 5.14), (4.05, 5.45, 5.3), P + (.25, 1.34, .25), P + (.04, 1.2, .04), P + (0, .98, 0), P + (0, .7, 0)], .14, ((0, 1, 0), (1, 0, 0)), wrap=(.3, .75))
far = SPOUT + AWAY * .62
hose('inverter_hose_pump_transaxle', [far - AWAY * .26, far, far + AWAY * .2, far + AWAY * .42 + (-.06, -.1, 0), LOW + (.14, .12, .86), LOW + (.02, .0, .66), LOW + (0, 0, .46), LOW + (0, 0, .2)], .14, ((0, 1, 0), (0, 1, 0)))
hose('inverter_hose_transaxle_radiator', [HIGH + (0, 0, .2), HIGH + (0, 0, .5), HIGH + (-.15, .02, .85), HIGH + (-1.0, .1, 1.75), (.75, 5.1, 5.2), (.3, 5.72, 5.72), (-.1, 6.02, 5.92), (-.7, 6.08, 5.94), (-1.3, 5.95, 5.88), (-2.0, 5.75, 5.8), (-2.9, 5.72, 5.84), (-3.4, 5.72, 5.9), (-3.66, 5.82, 6.05), (-3.9, 5.96, 6.22), (-4.05, 6.0, 6.45), (-4.05, 5.98, 6.9), (-3.95, 5.97, 7.17), ENDS[1] + (.03, 0, 0), ENDS[1] + (.26, 0, 0)], .14, ((0, 1, 0), (0, 0, 1)))
IN, OUT = on_inverter(-1.7, -.85, .62), on_inverter(1.4, -.8, .78)
plugs, LEADS = {}, {-1: unit((-.1, -.9, .35)), 1: unit((.35, .8, -.45))}
for name, c, s in (('in', IN, -1), ('out', OUT, 1)):                               # the push-on ends at the inverter: a green ring, a black barrel, and a retainer
    plugs[name] = [rod(c, (s, 0, 0), [(-.1, .19), (.02, .19), (.03, .16)], alloy), rod(c, (s, 0, 0), [(.02, .155), (.07, .155)], green), rod(c, (s, 0, 0), [(.07, .165), (.13, .165), (.15, .14), (.27, .14), (.29, .1), (.3, .001)], black), crate(c, (s * .1 - .06, s * .1 + .06), (.12, .2), (-.09, .09), black, .02), stub(c + (s * .17, 0, 0), LEADS[s], .1, .4, black)]
a, d = IN - X * .17, LEADS[-1]
hose('inverter_hose_radiator_inverter', [ENDS[0] + (-.26, 0, 0), ENDS[0] + (-.03, 0, 0), (3.95, 5.97, 7.17), (4.05, 5.98, 6.9), (4.05, 6.0, 6.45), (3.9, 5.96, 6.22), (3.66, 5.8, 6.03), (3.42, 5.7, 5.76), (2.7, 5.72, 5.64), (1.95, 5.7, 5.6), a + d * .78 + (.25, -.04, .3), a + d * .62 + (.02, 0, .05), a + d * .42, a + d * .16], .14, ((0, 0, 1), (-.3, 0, 1)), wrap=(.48, .9), more=plugs['in'])
a, d = OUT + X * .17, LEADS[1]
hose('inverter_hose_inverter_tank', [a + d * .16, a + d * .42, (5.06, 6.8, 4.52), (5.12, 6.8, 4.0), (4.98, 6.82, 3.36), (4.62, 6.88, 2.96), TANK_TOP + (.17, -.1, .3), TANK_TOP + (-.01, 0, -.01), TANK_TOP - (.11, 0, .17)], .135, ((0, 1, 0), (0, 1, 0)), more=plugs['out'])

# ---- the water inlet with the thermostat, on the front of the timing chain cover
F = THERMO
BIG, SMALL = unit((-.3, -.42, .86)), unit((.97, 0, -.1))
plate = [(-.5, .12), (-.3, .42), (.1, .4), (.42, .2), (.46, -.1), (.2, -.42), (-.1, -.46), (-.36, -.3)]
STUDS = [F + q for q in ((-.34, .24, 0), (.02, -.36, 0), (.35, .1, 0))]            # two studs with nuts, and one bolt
inlet = [flange(F + (0, 0, .02), Z, X, plate, .09, black), rod(F + (0, 0, .1), Z, [(0, .31), (.1, .3), (.22, .25), (.32, .15), (.36, .001)], black, 40)]
inlet += [stub(F + (0, 0, .18), BIG, .165, .78, black, 32), rod(F + (0, 0, .18), BIG, [(.1, .2), (.3, .2), (.34, .165)], black, 32), stub(F + (.05, .05, .22), SMALL, .11, .46, black), rod(F + (.05, .05, .22), SMALL, [(.1, .15), (.32, .15), (.36, .11)], black)]
inlet += [rod(p + (0, 0, .02), Z, [(0, .1), (.11, .1)], black, 20) for p in STUDS]
join('thermostat_housing', inlet)
join('thermostat_fasteners', [q for k, p in enumerate(STUDS) for q in ([bolt(p + (0, 0, .13), .08, steel, Z)] + ([pipe([p - (0, 0, .1), p + (0, 0, .36)], .032, steel, 12)] if k < 2 else [pipe([p - (0, 0, .1), p + (0, 0, .15)], .032, steel, 12)]))])
join('thermostat', [lathe(F + (0, 0, .03), -Z, [(0, .001), (0, .245), (.03, .245), (.04, .15), (.08, .14), (.1, .001)], m.material('brass', (.6, .42, .16), .8, .35), 36), ring(F + (0, 0, .01), .245, Z, rubber, .025, .03, 40)] + [pipe([F + V((.19 * math.cos(t), .19 * math.sin(t), -.02)), F + V((.13 * math.cos(t), .13 * math.sin(t), -.3))], .016, steel, 6) for t in (0, math.pi)] +
     [pipe([F + V((.12 * math.cos(t), .12 * math.sin(t), -.08 - .2 * t / (8 * math.pi))) for t in np.linspace(0, 8 * math.pi, 90)], .012, steel, 6), rod(F + (0, 0, -.08), -Z, [(0, .05), (.22, .05), (.24, .001)], m.material('brass', (.6, .42, .16), .8, .35), 16)])
join('thermostat_gasket', [pipe([F + V((.33 * math.cos(t), .33 * math.sin(t), .012)) for t in np.linspace(0, 2 * math.pi, 48)], .018, rubber, 8)])

# ---- the radiator hoses, and the pipe between them on the transaxle
end = F + (0, 0, .18) + BIG * .78
hose('radiator_hose_lower', [end - BIG * .3, end, end + BIG * .2, end + BIG * .42 + (.0, -.12, 0), (-3.0, 3.6, 5.35), (-3.3, 3.2, 5.95), (-3.55, 3.12, 6.3), (-3.62, 3.12, 6.6)], .21, ((1, .2, 0), (0, 1, 0)))
HEAD = HEAD_OUTLET
join('water_outlet', [crate(HEAD, (-.06, .1), (-.3, .3), (-.28, .28), alloy, .06), stub(HEAD + (.05, 0, 0), X, .17, .38, alloy, 32)] + [bolt(HEAD + (.1, y, z), .075, steel, X) for y, z in ((.22, .2), (-.22, -.2))])
START = HEAD + (.72, -.02, .0)
hose('radiator_hose_3', [HEAD + (.2, 0, 0), HEAD + (.47, 0, 0), START, START + (.22, 0, 0)], .205, ((0, 1, .3), (0, 1, .3)))
NIPPLE = START + (.42, .18, .02)
tube = [START, START + (.3, 0, .02), START + (.48, -.08, .24), START + (.5, -.5, .46), START + (.42, -1.0, .6), START + (.48, -1.3, .9), START + (.57, -1.38, 1.32)]
line = curve(tube, .08)
FRONT = line[-1]
ahead_ = unit(line[-1] - line[-3])
face = GEARBOX[2] + 1.2                                                            # the two brackets of the pipe are bolted to the front of the transaxle's flat top
HOLDS = [V((q[0], q[1], face, q[2] - face)) for q in (line[int(len(line) * t)] for t in (.5, .68))]
join('radiator_pipe', [pipe(line, .17, alloy, 28), ring(line[0] + X * .06, .17, X, alloy, .02, .018), ring(FRONT - ahead_ * .08, .17, ahead_, alloy, .02, .018), bent([NIPPLE - (.02, .1, 0), NIPPLE + (0, .22, 0), NIPPLE + (-.05, .3, .28)], .1, .085, alloy)] +
     [q for p in HOLDS for q in (crate(p[:3], (-.26, .26), (-.09, .09), (.0, .045), steel, .012), crate(V((p[0], p[1], 0)), (.1, .15), (-.09, .09), (p[2] + .02, p[2] + p[3]), steel, .01))])
join('radiator_pipe_bolts', [q for p in HOLDS for q in (bolt(p[:3] + (-.15, 0, .06), .09, steel, Z), pipe([p[:3] - (.15, 0, .12), p[:3] + (-.15, 0, .05)], .04, steel, 10))])
hose('radiator_hose_upper', [FRONT - ahead_ * .24, FRONT, FRONT + ahead_ * .25, (2.4, 5.12, 4.6), (2.75, 5.1, 5.4), (3.04, 5.3, 5.85), (3.2, 5.72, 6.08), (3.34, 6.05, 6.14), (3.55, 6.2, 6.28), (3.63, 6.22, 6.42), (3.63, 6.22, 6.62)], .185, ((0, 1, 0), (0, 1, 0)))

# ---- the small hoses of the engine's circuit
start = F + (.05, .05, .22) + SMALL * .46
HEATER = [V(q) for q in ((.72, 5.72, 2.72), (.75, 6.0, 2.3), (.77, 6.06, 1.5), (.77, 6.08, .6), (.8, 6.1, .0), (.84, 6.2, -.35))]
hose('bypass_hose_3', [start - SMALL * .2, start, (-2.06, 4.56, 3.5), (-2.03, 4.44, 3.14), (-1.72, 4.55, 2.76), (-1.2, 4.75, 2.64), (-.5, 4.98, 2.64), (.15, 5.2, 2.72), (.52, 5.42, 2.9), (.7, 5.56, 2.94), HEATER[0] + (0, -.02, .03), HEATER[0] + (-.0, .14, -.19)], .14, ((0, 1, 0), (0, 1, 0)), wrap=(.55, .8))
line = curve(HEATER, .08)
SENSOR = V((.78, 6.13, 1.95))
BRANCH = [V((.6, 5.84, -.62)), V((.3, 5.72, -.58)), V((1.02, 5.8, -.6))]          # the side pipes at its rear end: to and from the exhaust, and from the EGR cooler
join('heater_pipe', [pipe(curve([(.77, 6.04, .34), (.77 * .7 + b[0] * .3, 5.92, .06), b - (b - (.77, 5.92, .06)) * .35, b], .05), .085, alloy, 18) for b in BRANCH] + [pipe(line, .105, alloy, 24), ring(line[1], .105, unit(line[2] - line[0]), alloy, .02, .016), ring(line[-2], .105, unit(line[-1] - line[-3]), alloy, .02, .016), crate(SENSOR, (-.1, .1), (-.02, .1), (-.1, .1), alloy, .03)] + [crate(line[int(len(line) * .5)], (-.14, .02), (.06, .1), (-.08, .08), steel, .01)])
join('heat_recirculation_sensor', [rod(SENSOR + (0, .1, 0), Y, [(0, .085), (.06, .085), (.07, .06), (.14, .06)], m.material('brass', (.6, .42, .16), .8, .35), 6), crate(SENSOR, (-.07, .07), (.2, .34), (-.06, .06), soot, .02), crate(SENSOR, (-.03, .03), (.24, .33), (-.28, -.05), soot, .01)])
WALL = -3.8                                                                        # the wall behind the engine
CORE_IN, CORE_OUT = V((1.56, 6.84, WALL)), V((1.2, 6.5, WALL))
join('heater_core_pipes', [stub(c, Z, .1, .62, alloy) for c in (CORE_IN, CORE_OUT)] + [crate((CORE_IN + CORE_OUT) / 2, (-.4, .4), (-.38, .38), (-.01, .05), dark, .12)])
WARM = V((.84, 6.55, 2.13))                                                        # below the water outlet
join('heater_outlet', [crate(WARM, (-.06, .06), (-.17, .17), (-.17, .17), alloy, .04), stub(WARM, X, .1, .18, alloy)])
hose('heater_hose_inlet', [WARM + (.06, 0, 0), WARM + (.24, -.02, 0), (1.24, 6.34, 2.05), (1.42, 6.25, 1.92), (1.6, 6.38, 1.84), (1.71, 6.66, 1.74), (1.75, 6.94, 1.5), (1.76, 7.04, 1.0), (1.74, 7.05, .2), (1.68, 7.06, -1.4), (1.6, 6.92, -2.5), CORE_IN + (0, 0, .6), CORE_IN + (0, 0, .34)], .14, ((0, 1, 0), (0, 1, 0)), wrap=(.22, .6))
hose('heater_hose_outlet', [CORE_OUT + (0, 0, .34), CORE_OUT + (0, 0, .6), (1.14, 6.5, -2.5), (1.0, 6.5, -1.5), (.92, 6.45, -.8), HEATER[-1] + (.01, .06, -.14), HEATER[-1] + (-.03, -.08, .24)], .14, ((0, 1, 0), (0, 1, 0)), wrap=(.45, .85))

# ---- from the EGR cooler to the heater pipe, with a joint between two hoses
E = COOLANT_OUT
way = [unit(b - (.77, 5.92, .06)) for b in BRANCH]
JOINT, ALONG = V((1.66, 5.58, -.5)), unit((-1, .1, -.1))
join('egr_hose_joint', [rod(JOINT, ALONG, [(-.2, .09), (-.17, .1), (-.06, .09), (-.05, .125), (.05, .125), (.06, .09), (.17, .1), (.2, .09), (.2, .06), (.19, .001)], black)])
hose('egr_hose_cooler', [E + (.14, 0, 0), E + (.38, 0, 0), E + (.56, 0, -.06), (2.06, 5.84, .14), (2.02, 5.62, -.32), JOINT - ALONG * .22, JOINT - ALONG * .07], .12, ((0, 1, 0), (0, 1, 0)))
hose('egr_hose_heater_pipe', [JOINT + ALONG * .07, JOINT + ALONG * .24, BRANCH[2] + way[2] * .2, BRANCH[2] - way[2] * .18], .12, ((0, 1, 0), (0, -1, 0)))

# ---- the exhaust heat recirculation: what opens its valve when the coolant is warm, and its two hoses
A, BACK = V((1.02, 1.84, -7.42)), V((0, 0, -1.))                                     # the flange of the housing. The rod of the actuator pushes to the rear
LOBES = [(0, -.2), (-.17, .11), (.17, .11)]                                       # its three studs
three = [(0, -.28), (-.1, -.17), (-.25, .09), (-.18, .19), (.18, .19), (.25, .09), (.1, -.17)][::-1]
plate_at = lambda z, thick, mat: loft('f', [[(A[0] + u * k, A[1] + v * k, A[2] - h) for u, v in three] for h, k in ((z, 1), (z + thick, 1))], mat, 30)
ENDS = [V((1.16, 1.8, -6.5)), V((.9, 1.74, -6.3))]                                # the ends of its two pipes
join('heat_recirculation_housing', [rod(A, -BACK, [(0, .13), (.34, .13), (.4, .1), (.4, .001)], alloy), plate_at(-.03, .03, alloy), crate(A, (-.4, .0), (-.3, .0), (.02, .26), alloy, .03)] + [pipe([(A[0] + u, A[1] + v, A[2] + .03), (A[0] + u, A[1] + v, A[2] - .16)], .03, steel, 10) for u, v in LOBES] +
     [q for e, y in zip(ENDS, (.05, -.06)) for q in (pipe([A + (0, y, .34), A + (.01, y + .01, .5), e - (0, 0, .2)], .075, alloy, 18), stub(e - (0, 0, .2), Z, .075, .3, alloy))] + [slab([tuple(A + q) for q in ((-.42, -.02, .42), (.1, -.02, .42), (.1, -.02, .36), (-.42, -.02, .36))][::-1], .03, steel, .02, .005)])
join('heat_recirculation_gasket', [plate_at(0, .012, steel)])
join('heat_recirculation_case', [plate_at(.012, .03, alloy), rod(A, BACK, [(.03, .12), (.36, .12), (.4, .09), (.44, .05)], alloy), rod(A, BACK, [(.4, .035), (.72, .035), (.73, .05), (.77, .05), (.78, .001)], steel)])
join('heat_recirculation_actuator', [rod(A, BACK, [(-.3, .001), (-.3, .07), (-.1, .07), (-.08, .095), (-.02, .095), (-.02, .03), (.05, .03), (.05, .001)], m.material('brass', (.6, .42, .16), .8, .35)), ring(A - BACK * .05, .09, Z, rubber, .012, .012, 28)])
join('heat_recirculation_stopper', [loft('s', [[(A[0] + r * math.cos(t), A[1] + r * math.sin(t), A[2] + h) for r, h in ((.05, .315), (.1, .315), (.1, .335), (.05, .335))] for t in np.linspace(.6, 2 * math.pi - .6, 22)], steel, 30)])
join('heat_recirculation_nuts', [bolt((A[0] + u, A[1] + v, A[2] - .06), .06, steel, BACK) for u, v in LOBES])
join('heat_recirculation_bolts', [bolt(A + q, .055, steel, d) for q, d in (((-.2, .0, .2), (0, 1, 0)), ((-.34, .0, .12), (0, 1, 0)), ((-.2, -.3, .14), (0, -1, 0)))])
hose('exhaust_hose_inlet', [BRANCH[0] - way[0] * .18, BRANCH[0] + way[0] * .2, (.6, 5.55, -1.3), (.86, 4.8, -2.3), (1.2, 3.6, -2.58), (1.22, 2.5, -2.66), (1.2, 1.96, -2.8), (1.18, 1.74, -3.2), (1.18, 1.74, -4.1), (1.17, 1.75, -5.2), ENDS[0] + (0, 0, .28), ENDS[0] - (0, 0, .1)], .11, ((0, 1, 0), (1, 0, 0)), wrap=(.3, .8))
hose('exhaust_hose_outlet', [BRANCH[1] - way[1] * .18, BRANCH[1] + way[1] * .2, (.28, 5.3, -1.35), (.52, 4.5, -2.35), (.88, 3.4, -2.55), (.92, 2.4, -2.66), (.92, 1.92, -2.8), (.9, 1.71, -3.2), (.9, 1.7, -4.1), (.9, 1.71, -5.2), ENDS[1] + (0, 0, .28), ENDS[1] - (0, 0, .1)], .11, ((0, 1, 0), (0, -1, 0)), wrap=(.3, .8))

# ---- the drain plugs of both circuits
def hex_plug(name, c, d, r):
    """A plug with a flange and a hexagon socket, and its gasket."""
    d = unit(d)
    join(name, [rod(c, d, [(-.12, r * .72), (.0, r * .72), (.0, r * 1.25), (.05, r * 1.25), (.06, r), (.13, r), (.14, r * .94), (.14, r * .55), (.05, r * .5), (.05, .001)], steel, 30)])
    join(name + '_gasket', [ring(c - d * .008, r * .74, d, alloy, .008, r * .4, 30)])


hex_plug('inverter_drain_plug', GEARBOX + (.7, -1.56, .05), -Y, .1)
COCK = V((3.62, 2.86, 6.56))
join('radiator_drain_plug', [rod(COCK, -Z, [(-.05, .06), (.02, .06), (.03, .1), (.06, .1), (.08, .075), (.2, .075), (.21, .06), (.21, .001)], black, 24), crate(COCK, (-.09, .09), (-.018, .018), (-.3, -.2), black, .01)])
join('radiator_drain_seal', [ring(COCK - Z * .012, .06, Z, rubber, .012, .025, 24)])

# ---- the hoses of the engine's coolant tank: one to the radiator pipe, along the front of the engine, and two to the radiator
cool = [(-5.33, 7.62, 3.6), (-5.3, 7.6, 3.85), (-5.2, 7.4, 4.05), (-4.98, 7.1, 4.2), (-4.65, 6.82, 4.5), (-4.4, 6.78, 4.85), (-4.05, 6.78, 5.0), (-3.45, 6.8, 5.02), (-2.95, 6.8, 5.02), (-2.5, 6.85, 5.0), (-1.95, 6.86, 5.02), (-1.45, 6.76, 5.42), (-.9, 6.68, 5.66), (-.2, 6.65, 5.66), (.5, 6.65, 5.62), (1.05, 6.6, 5.45), (1.08, 6.38, 5.12), (1.035, 6.34, 4.6), (1.12, 6.36, 4.05), (1.26, 6.44, 3.66), (1.3, 6.68, 3.3), (1.52, 6.96, 3.08)]
tip = NIPPLE + (-.05, .3, .28)
way = unit((-.05, .02, .28))
hose('bypass_hose_4', [*cool, tip + way * .12, tip - way * .12], .13, ((1, 1, 0), (0, 1, 0)), more=[ring((-3.05, 6.8, 5.02), .13, (1, 0, 0), steel, .06, .015), crate((-3.62, 6.8, 5.02), (-.16, .16), (-.2, .2), (-.18, .18), black, .04), crate((-3.62, 6.8, 5.2), (-.12, .12), (-.2, .18), (-.05, .3), black, .03), ring((-2.65, 6.83, 5.01), .13, (1, .1, 0), dark, .03, .012)])
d = unit(LOW_PIPE[1] - LOW_PIPE[0])
TEE = V((-3.3, 5.97, 5.31))                                                        # where the hose from the top of the radiator joins it
hose('bypass_hose_radiator', [LOW_PIPE[1] - d * .24, LOW_PIPE[1] - d * .02, LOW_PIPE[1] + d * .22, (-5.42, 6.2, 4.3), (-5.1, 6.0, 4.5), (-4.6, 5.97, 4.72), (-4.0, 5.98, 4.98), TEE, (-2.9, 5.85, 5.44), (-2.75, 5.45, 5.52), (-3.0, 4.95, 5.7), (-3.45, 4.7, 6.05), (-3.62, 4.65, 6.35), (-3.62, 4.65, 6.62)], .11, ((1, 0, 0), (0, 1, 0)), wrap=(.1, .42), more=[rod(TEE, unit((.05, 1, .35)), [(0, .12), (.1, .08), (.16, .055), (.3, .05), (.3, .001)], black, 20), ring(TEE - (.1, 0, .03), .11, (1, -.1, .3), black, .02, .018), ring(TEE + (.1, 0, .03), .11, (1, -.1, .3), black, .02, .018)])
join('coolant_nipples', [stub(V((-3.62, 4.65, 6.58)), -Z, .1, .36, black), stub(V((3.63, 6.22, 6.58)), -Z, .145, .36, black), stub(V((3.6, 6.53, 6.58)), -Z, .045, .26, black)])
hose('bypass_hose_1', [(3.6, 6.53, 6.5), (3.6, 6.52, 6.28), (3.3, 6.44, 6.24), (2.9, 6.3, 6.3), (2.5, 6.18, 6.33), (1.3, 6.17, 6.33), (0, 6.17, 6.33), (-1.3, 6.17, 6.33), (-2.6, 6.18, 6.33), (-3.1, 6.12, 6.02), (-3.24, 6.2, 5.68), TEE + unit((.05, 1, .35)) * .27, TEE + unit((.05, 1, .35)) * .13], .07, ((0, 1, 0), (0, 1, 0)), more=[crate((x, 6.17, 6.34), (-.05, .05), (-.1, .09), (-.09, .1), black, .015) for x in (-2.6, -1.2, 1.2, 2.6)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/cooling.glb')
