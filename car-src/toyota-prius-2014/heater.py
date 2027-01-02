# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy", "scikit-image"]
# ///
"""Builds the heater and air conditioner box of the 2014 Prius Two, under the middle of the dash: its two cases, the evaporator with the expansion valve, the heater core, the electric heater, the blower motor, the servo motors, and the A/C amplifier. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/heater.py OUT_FOLDER

It writes heater.glb. The housing of the blower and the cabin air filter, beside the box, is in dash.py, the lines that come through the wall are in ac.py. Shapes and the order inside follow drawings of the parts, with sizes by eye: air from the blower goes up through the evaporator, then through the heater core and the electric heater, or past them. The dampers inside are left out.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from ac import PORTS, VALVE
from engine import V, rod, unit
from shapes import bolt, box, crate, curve, join, lathe, loft, outline, pipe, ring, rounded, sculpt, smax

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
white, black, soot = m.material('housing', (.66, .65, .6), 0, .5), m.material('plastic', (.028, .028, .03), 0, .5), m.material('plastic_gray', (.075, .078, .082), 0, .6)
alloy, steel, tube = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('steel', (.52, .52, .53), .5, .34), m.material('ac_pipe', (.6, .6, .59), .4, .36)
fins, foam, brass = m.material('condenser_fins', (.23, .235, .24), .4, .55), m.material('foam_black', (.03, .03, .031), 0, .95), m.material('brass', (.6, .42, .16), .8, .35)
rubber, ceramic, zinc = m.material('rubber', (.02, .02, .021), 0, .7), m.material('heater_ceramic', (.3, .29, .27), 0, .8), m.material('clip', (.36, .32, .24), .6, .42)
ivory, green, gold = m.material('plug_ivory', (.55, .5, .32), 0, .5), m.material('board_green', (.02, .18, .08), 0, .5), m.material('wire_yellow', (.6, .45, .03), 0, .45)
X, Y, Z = V((1., 0, 0)), V((0, 1., 0)), V((0, 0, 1.))
WIDE, WALL = 1.27, .05

# ---- the cases: an outline seen from the side, as (z, y), hollow, in two halves that meet along the evaporator
SIDE = outline([(-4.36, 8.12), (-5.3, 8.16), (-6.0, 7.96), (-6.42, 7.45), (-6.58, 6.7), (-6.56, 5.75), (-6.42, 5.1), (-6.1, 4.72), (-5.3, 4.62), (-4.86, 5.06), (-4.52, 5.62), (-4.4, 6.1)], 2, .12)
TOP, FOOT = V((0, 6.36, -4.68)), V((0, 5.02, -6.16))                               # the upper front and the lower rear end of the evaporator
DOWN = unit(FOOT - TOP)
OVER = V((0, -DOWN[2], DOWN[1]))                                                   # square to it, up and to the rear
OVER = OVER if OVER[1] > 0 else -OVER
over = lambda y, z: (y - TOP[1]) * OVER[1] + (z - TOP[2]) * OVER[2]                # how far a point is above the evaporator's middle
solid = lambda x, y, z: smax(SIDE(z, y), np.abs(x) - WIDE, .12)
tubes = lambda x, y: np.hypot((x - VALVE[0] + .02), (y - VALVE[1]) * .62) - .24    # the opening for the expansion valve
SLOT_H, SLOT_E = V((0, 7.0, -5.15)), V((0, 7.34, -5.36))                           # the middles of the heater core and the electric heater
lie = unit((0, -.62, -1))                                                          # both lie flatter than the evaporator
rise = V((0, -lie[2], lie[1]))


def flat(c, half, thick):
    """The distance to a flat thing that lies along `lie` around c, seen from the side."""
    def f(y, z):
        u, v = (y - c[1]) * lie[1] + (z - c[2]) * lie[2], (y - c[1]) * rise[1] + (z - c[2]) * rise[2]
        return np.maximum(np.abs(u) - half, np.abs(v) - thick)
    return f


core_slot, heat_slot = flat(SLOT_H, .76, .17), flat(SLOT_E, .46, .13)


def case(x, y, z):
    s = solid(x, y, z)
    f = smax(s, -(s + WALL), .01)
    f = np.maximum(f, -np.maximum(box((-5.15, -4.5), (7.7, 9), .05)(z, y), np.abs(x) - 1.1))          # to the windshield
    f = np.maximum(f, -np.maximum(box((-6.3, -5.3), (7.72, 9), .05)(z, y), np.abs(np.abs(x) - .58) - .5))   # to the vents in the dash
    f = np.maximum(f, -np.maximum(box((-5.5, -4.66), (5.05, 5.75), .1)(z, y), x + 1.1))               # from the blower
    f = np.maximum(f, -np.maximum(tubes(x, y), -4.7 - z))
    f = np.maximum(f, -np.maximum(core_slot(y, z), 1.1 - x))                                          # the heater core slides in from the left,
    return np.maximum(f, -np.maximum(heat_slot(y, z), 1.1 + x))                                       # the electric heater from the right


PART = -.19                                                                        # the halves meet this far below the middle of the evaporator
ribs = []
for x in np.linspace(-1.1, 1.1, 7):                                                # the ribs on the side toward the seats, and around the drum above it
    edge = [(z, y) for z, y in SIDE.points if z < -5.9 and 5.3 < y < 7.6]
    edge = sorted(edge, key=lambda q: q[1])
    ribs.append(loft('r', [[(x + a, y + b * .05, z - .0 - b * .045) for a, b in ((-.014, -1), (.014, -1), (.014, 1), (-.014, 1))] for z, y in edge], white, 20))
flange = lambda h: [pipe([(s * (WIDE + .01), *(TOP[1:] + OVER[1:] * h + DOWN[1:] * t)) for t in np.linspace(-.02, 2.2, 12)], .03, white, 8) for s in (1, -1)]
upper = sculpt('v', lambda x, y, z: np.maximum(case(x, y, z), PART + .006 - over(y, z)), (-1.3, 1.3), (4.6, 8.2), (-6.65, -4.3), white, .03, .22)
screws = lambda ps, d: [q for p in ps for q in (rod(V(p) - unit(d) * .02, d, [(0, .06), (.1, .06)], white, 14), bolt(V(p) + unit(d) * .09, .05, zinc, d))]
boss = [rod((WIDE - .02, y, z), X, [(0, r), (.05, r), (.05, r * .55), (.09, r * .5)], white, 28) for y, z, r in ((7.55, -5.0, .2), (7.5, -5.85, .22), (6.3, -6.1, .17))]
collar = [pipe([(a, 8.12, b) for a, b in q], .03, white, 8) for q in ([(-1.13, -4.48), (1.13, -4.48), (1.13, -5.17), (-1.13, -5.17), (-1.13, -4.48)], [(-1.13, -5.27), (1.13, -5.27)])]
join('heater_case', [upper, *ribs, *flange(PART + .035), *boss, *collar] + [crate((x, 8.05, -4.42), (-.12, .12), (-.05, .3), (-.03, .03), white, .03) for x in (-.9, .9)] + [crate((s * 1.36, 7.9, -4.6), (-.08, .08), (-.16, .16), (-.03, .03), white, .03) for s in (1, -1)])
lower = sculpt('v', lambda x, y, z: np.maximum(case(x, y, z), over(y, z) - PART + .006), (-1.3, 1.3), (4.5, 6.7), (-6.65, -4.3), white, .03, .25)
NIP = V((-1.28, 4.76, -5.1))                                                       # where the water leaves
spout = [pipe(curve([NIP + (.12, .03, 0), NIP, (-1.5, 4.72, -5.0), (-1.78, 4.66, -4.78), (-2.0, 4.6, -4.63)], .05), .085, white, 18)]
grid = [crate((x, 4.69, -5.5), (-.012, .012), (-.05, .05), (-.6, .25), white, .004) for x in np.linspace(-1.0, 1.0, 9)] + [crate((0, 4.66, z), (-1.15, 1.15), (-.045, .0), (-.012, .012), white, .004) for z in (-5.9, -5.6, -5.3)]
join('heater_case_lower', [lower, *flange(PART - .035), *spout, *grid] + screws([(s * (WIDE + .05), *(TOP[1:] + OVER[1:] * (PART - .09) + DOWN[1:] * t)) for s in (1, -1) for t in (.35, 1.85)], tuple(OVER * -1)))

# ---- a radiator of flat tubes, lying along `d` from a, `high` long that way and `thick` across it
def radiator(a, d, up, high, half, thick, mat, rows):
    at = lambda x, t, h: tuple(V(a) + X * x + V(d) * t + V(up) * h)
    slab_ = lambda x, t, h, stuff: loft('s', [[at(p, t[0], h[0]), at(p, t[1], h[0]), at(p, t[1], h[1]), at(p, t[0], h[1])] for p in x], stuff, 20)
    return [slab_((-half, half), (.02, high - .02), (-thick * .88, thick * .88), mat)] + [slab_((x - .006, x + .006), (.01, high - .01), (-thick, thick), tube) for x in np.linspace(-half, half, rows)]


high = np.linalg.norm(FOOT - TOP)
evap = radiator(TOP, DOWN, OVER, high, 1.12, .17, fins, 44)
evap += [loft('t', [[tuple(c + d_ * a + OVER * b) for a, b in rounded([(-.1, -.19), (.1, -.19), (.1, .19), (-.1, .19)], 2)] for c, d_ in ((V(c) + X * x, DOWN) for x in (-1.17, 1.17))], tube, 30) for c in (TOP, FOOT)]
neck = V((VALVE[0] + .02, 6.34, -4.44))
evap += [loft('n', [[tuple(c + V((a, b, 0))) for a, b in rounded([(-.2 * k, -.26 * k), (.2 * k, -.26 * k), (.2 * k, .26 * k), (-.2 * k, .26 * k)], 2)] for c, k in ((V((VALVE[0] + .06, 6.36, -4.66)), .8), (neck, 1), (neck + (0, 0, .04), 1))], alloy, 30)]
evap += [rod((*p[:2], neck[2]), Z, [(0, r), (.11, r), (.11, r * .7), (0, .001)], tube, 24) for p, r in ((PORTS['suction'], .095), (PORTS['liquid'], .065))]
join('evaporator', evap)
probe = TOP + DOWN * 1.35 + OVER * .2 + X * .35
join('evaporator_sensor', [crate(probe, (-.09, .09), (-.05, .05), (-.05, .05), soot, .02), pipe([probe, probe - OVER * .2], .03, steel, 10), pipe(curve([probe + X * .08, probe + X * .3 + OVER * .02, probe + X * .6 + DOWN * .15 + OVER * .03, probe + X * .76 + DOWN * .5 + OVER * .03]), .022, black, 8), crate(probe + X * .76 + DOWN * .58 + OVER * .04, (-.07, .07), (-.06, .06), (-.08, .08), ivory, .02)])

# ---- the expansion valve: an alloy block with the head of its diaphragm on top, bolted to the evaporator from the front
body = [crate(VALVE, (-.17, .17), (-.36, .34), (-.15, .15), alloy, .02), rod(VALVE + (0, .34, 0), Y, [(0, .11), (.05, .11), (.06, .17), (.1, .175), (.13, .15), (.15, .05), (.17, .04), (.17, .001)], steel, 36), rod(VALVE + (0, -.36, 0), -Y, [(0, .1), (.05, .1), (.05, .05), (.02, .001)], steel, 6)]
body += [rod((*p[:2], VALVE[2] + .15), Z, [(-.02, r + .035), (.012, r + .035), (.012, r), (-.05, r), (-.05, .001)], steel, 24) for p, r in ((PORTS['suction'], .1), (PORTS['liquid'], .06))]
join('expansion_valve', body)
join('expansion_valve_bolts', [q for p in ((-.1, -.16), (.1, .18)) for q in (rod(VALVE + (*p, .15), Z, [(-.34, .025), (0, .025), (0, .05), (.06, .05), (.06, .03), (.02, .03), (.02, .001)], steel, 18),)])
join('expansion_valve_seal', [loft('s', [[(VALVE[0] + .02 + k * math.cos(t) * a, VALVE[1] + k * math.sin(t) * b, z) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for a, b, z, k in ((.24, .42, -4.37, 1), (.24, .42, -4.1, 1), (.36, .54, -4.1, 1), (.36, .54, -4.37, 1))], foam, 40, True)])

# ---- the heater core, with its two pipes to the wall
a = SLOT_H - lie * .72
core = radiator(a + X * .02, lie, rise, 1.44, 1.06, .13, fins, 40)
core += [loft('t', [[tuple(V(a) + X * (.02 + x) + lie * (t + p) + rise * q) for p, q in rounded([(-.09, -.15), (.09, -.15), (.09, .15), (-.09, .15)], 2)] for x in (-1.1, 1.14)], tube, 30) for t in (0, 1.44)]
ends = [V((1.56, 6.84, -3.82)), V((1.2, 6.5, -3.82))]                              # they meet the hoses of cooling.py in the wall
up, low = V(a) + X * 1.14 + lie * .02, V(a) + X * 1.14 + lie * 1.42
pipes = [pipe(curve([low, low + X * .2, low + (.36, .05, .1), (1.6, 6.66, -5.2), (1.62, 6.8, -4.6), (1.58, 6.84, -4.2), ends[0]], .05), .09, tube, 20), pipe(curve([up, up + X * .1, up + (.2, -.05, .06), (1.44, 7.1, -4.44), (1.36, 6.74, -4.26), (1.24, 6.54, -4.12), ends[1]], .05), .09, tube, 20)]
join('heater_core', core + pipes)
K = V((1.42, 6.9, -4.3))
join('heater_core_clamp', [crate(K, (-.03, .03), (-.3, .3), (-.1, .1), steel, .01), crate(K, (-.1, .0), (.2, .26), (-.1, .1), steel, .01), bolt(K + (.03, .2, 0), .05, zinc, X)])

# ---- the electric heater above it: bars with heating elements between fins, and its cable to the plug beside the blower
a = SLOT_E - lie * .42
heat = []
at = lambda x, t, h: tuple(V(a) + X * x + lie * t + rise * h)
bar = lambda x, t, h, mat: loft('b', [[at(p, t[0], h[0]), at(p, t[1], h[0]), at(p, t[1], h[1]), at(p, t[0], h[1])] for p in x], mat, 20)
for k in range(4):
    t = .03 + .2 * k
    heat += [bar((-.95, .95), (t, t + .03), (-.07, .07), ceramic), bar((-.97, .97), (t + .03, t + .045), (-.075, .075), brass), *[bar((x - .006, x + .006), (t + .045, t + .195), (-.065, .065), tube) for x in np.linspace(-.93, .93, 50)]]
heat += [bar((-.98, .98), (s, s + .03), (-.09, .09), steel) for s in (-.02, .83)] + [bar((-1.1, -.95), (-.03, .87), (-.11, .11), black), bar((-1.4, -1.1), (.02, .82), (-.11, .11), black), bar((.95, 1.03), (-.03, .87), (-.1, .1), black)]
heat += [bolt(V(at(-1.4, t, 0)) - X * .01, .05, zinc, -X) for t in (.12, .72)]
PLUG = V((-2.3, 5.86, -5.78))
wires = [pipe(curve([at(-1.38, .2 + .12 * k, .04), V(at(-1.5, .2 + .12 * k, .05)), (-1.55, 7.36 - .03 * k, -5.85), (-1.62, 7.24, -6.24 - .02 * k), (-1.64, 6.9 + .02 * k, -6.3), (-1.66, 6.35, -6.2 - .02 * k), (-1.9 + .04 * k, 6.14, -6.0), (-2.24 + .04 * k, 6.1, -5.84), PLUG + (-.06 + .04 * k, .1, 0)]), .022, c, 8) for k, c in enumerate((black, black, black, soot))]
join('electric_heater', heat + wires + [crate(PLUG, (-.14, .14), (-.1, .1), (-.1, .1), soot, .02), crate(PLUG, (-.11, .11), (-.22, -.1), (-.08, .08), ivory, .02)] + [ring(c, .06, d, black, .04, .01, 20) for c, d in (((-1.63, 7.1, -6.28), (0, -1, 0)), ((-1.66, 6.4, -6.24), (0, -1, 0)))])

# ---- the blower motor with its wheel, from below in the blower housing
M = V((-4.15, 6.22, -5.05))
wheel = [lathe(M + (0, .42, 0), Y, [(0, .001), (0, .5), (.02, .7), (.05, .7), (.07, .48), (.3, .2), (.34, .001)], black, 48), ring(M + (0, .87, 0), .68, Y, black, .03, .04, 48)]
wheel += [loft('f', [[tuple(M + V((math.cos(t + s) * r, h, math.sin(t + s) * r))) for r, s in ((.6, 0), (.65, .035), (.71, .03), (.71, .05), (.645, .058), (.595, .02))] for h in (.44, .86)], black, 20) for t in np.linspace(0, 2 * math.pi, 43, endpoint=False)]
motor = [lathe(M, Y, [(-.2, .001), (-.2, .3), (-.17, .34), (.02, .36), (.02, .78), (.07, .78), (.07, .4), (.36, .36), (.4, .1), (.44, .1), (.44, .001)], black, 48)]
motor += [lathe(M - (0, .2, 0), -Y, [(0, .24), (.03, .22), (.03, .001)], soot, 32)] + [pipe([M + V((math.cos(t) * .38, .01, math.sin(t) * .38)), M + V((math.cos(t) * .76, .01, math.sin(t) * .76))], .022, black, 8) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
EARS = [M + V((math.cos(t) * .84, .045, math.sin(t) * .84)) for t in np.radians((35, 160, 275))]
motor += [rod(p, Y, [(-.03, .11), (.03, .11)], black, 20) for p in EARS] + [crate(M + (.3, -.1, .36), (-.16, .16), (-.1, .1), (-.12, .18), soot, .03), crate(M + (.3, -.1, .58), (-.11, .11), (-.07, .07), (-.06, .08), ivory, .02)]
motor += [pipe(curve([M + (-.1, .02, .68), M + (-.15, -.06, .52), M + (-.12, -.13, .34), M + (-.05, -.17, .1)]), .06, black, 14)]
join('blower_motor', wheel + motor)
join('blower_motor_screws', [q for p in EARS for q in (bolt(p - (0, .03, 0), .065, zinc, -Y), pipe([p, p + (0, .2, 0)], .025, zinc, 8))])


# ---- the three servo motors that turn the dampers, and the amplifier
def servo(name, c, face, up, size=(.3, .36), arm=1):
    """A flat motor case on the side of the box: `face` is where it looks, `up` its long way."""
    face, up = unit(face), unit(up)
    w = np.cross(up, face)
    at = lambda a, b, h: tuple(V(c) + w * a + up * b + face * h)
    plate = lambda o, h, mat: loft('p', [[at(x, y, z) for x, y in o] for z in h], mat, 30)
    p, q = size
    o = [plate(rounded([(-p, -q), (p, -q), (p, q * .6), (p * .5, q), (-p, q)], 2, .1), (.07, .1, .26, .29), black), plate(rounded([(-p * .5, -q * 1.35), (p * .5, -q * 1.35), (p * .5, -q), (-p * .5, -q)], 1), (.1, .24), ivory)]
    o += [rod(at(0, q * .2, 0), face, [(-.06, .07), (.07, .07), (.3, .1), (.31, .1), (.31, .06), (.29, .001)], soot, 24), rod(at(0, q * .2, 0), face, [(.02, arm * .22), (.05, arm * .22)], white, 30)]
    o += [x for a, b in ((-p - .07, -q * .7), (p + .07, q * .2), (-p - .07, q * .8)) for x in (rod(at(a, b, 0), face, [(0, .06), (.12, .06)], black, 16), bolt(at(a, b, .12), .05, zinc, face))]
    return join(name, o)


servo('servo_outlet', (-WIDE - .01, 7.8, -4.7), -X, (0, 1, .1), (.2, .26), .8)
servo('servo_mix', (-WIDE - .01, 6.5, -5.95), -X, (0, 1, -.4), (.22, .27))
servo('servo_inlet', (-3.07, 8.04, -4.75), X, (0, 1, 0), (.24, .26))
AMP = V((.24, 5.62, -6.72))
join('ac_amplifier', [crate(AMP, (-.62, .62), (-.45, .45), (-.1, .1), soot, .03), crate(AMP, (-.66, .66), (-.47, -.4), (-.11, .11), black, .01), crate(AMP, (-.52, -.06), (-.6, -.42), (-.08, .08), ivory, .02), crate(AMP, (.04, .5), (-.6, -.42), (-.08, .08), m.material('plug_gray', (.22, .225, .24), 0, .6), .02), crate(AMP, (.6, .74), (-.46, -.2), (.0, .06), black, .02), bolt(AMP + (.69, -.34, .0), .05, zinc, -Z)] +
     [crate(AMP, (x - .05, x + .05), (.42, .52), (.0, .14), black, .01) for x in (-.45, .45)] + [crate(AMP, (-.35, .3), (-.1, .2), (-.104, -.1), m.material('label_white', (.6, .6, .58), 0, .5), .001)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/heater.glb')
