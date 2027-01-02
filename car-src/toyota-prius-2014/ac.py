# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds the front half of the air conditioning of the 2014 Prius Two: the condenser with its dryer, and the refrigerant lines with the two service ports and the pressure sensor. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/ac.py OUT_FOLDER

It writes ac.glb. The compressor is in engine.py, the rest of the system, inside the car, in heater.py. Shapes follow drawings and pictures of the parts. The places of the service ports, the joint, and the pipes at the wall were measured in photos of the bay, the rest is by eye.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from engine import DISCHARGE, SUCTION, V, rod, unit
from shapes import block, bolt, crate, curve, join, lathe, loft, pipe, ring

# where the lines go through the wall behind the engine. heater.py puts the expansion valve behind it
VALVE = V((-1.22, 6.32, -4.16))
PORTS = {'suction': VALVE + (-.14, .12, 0), 'liquid': VALVE + (.16, -.14, 0)}


def main(out):
    os.makedirs(out, exist_ok=True)
    black, dark, soot = m.material('plastic', (.028, .028, .03), 0, .5), m.material('dark', (.014, .014, .015), 0, .85), m.material('plastic_gray', (.075, .078, .082), 0, .6)
    alloy, steel, tube = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('steel', (.52, .52, .53), .5, .34), m.material('ac_pipe', (.6, .6, .59), .4, .36)
    rubber, foam, fins = m.material('rubber', (.02, .02, .021), 0, .7), m.material('sleeve', (.034, .034, .036), 0, .95), m.material('condenser_fins', (.23, .235, .24), .4, .55)
    cap_, glass, green = m.material('cap_gray', (.2, .2, .19), 0, .6), m.material('sight_glass', (.1, .2, .16), .1, .12), m.material('green', (.02, .3, .1), 0, .5)
    X, Y, Z = V((1., 0, 0)), V((0, 1., 0)), V((0, 0, 1.))

    # ---- the condenser: flat tubes and fins between two upright headers, below the inverter's radiator
    LOW, HIGH, DEEP = 2.9, 5.28, 7.1
    core = [block((-3.3, 3.3), (LOW + .06, HIGH - .06), (DEEP - .07, DEEP + .07), fins, .01)]
    core += [block((-3.32, 3.32), (y - .008, y + .008), (DEEP - .085, DEEP + .085), tube, .003) for y in np.linspace(LOW + .12, HIGH - .12, 34)]
    core += [block((-3.34, 3.34), (y - .02, y + .02), (DEEP - .09, DEEP + .09), tube, .008) for y in (LOW + .05, HIGH - .05)]
    for s in (1, -1):
        core.append(rod((s * 3.4, LOW - .02, DEEP), Y, [(0, .001), (0, .09), (.02, .1), (HIGH - LOW + .02, .1), (HIGH - LOW + .04, .09), (HIGH - LOW + .04, .001)], tube, 24))
        x = lambda a, b: tuple(sorted((s * a, s * b)))
        core += [block(x(3.3, 3.56), (HIGH - .36, HIGH - .06), (DEEP - .13, DEEP - .11), steel, .01), block(x(3.38, 3.42), (HIGH - .34, HIGH - .08), (DEEP - .13, DEEP), steel, .01)]
    DRYER = V((3.62, LOW - .02, DEEP + .02))                                       # the upright can beside the left header, with the dryer inside
    core += [rod(DRYER, Y, [(0, .001), (0, .11), (.04, .13), (HIGH - LOW + .0, .13), (HIGH - LOW + .05, .11), (HIGH - LOW + .05, .001)], tube, 32)]
    core += [block((3.44, 3.56), (y - .06, y + .06), (DEEP - .05, DEEP + .06), tube, .01) for y in (LOW + .25, LOW + .6, HIGH - .35)]
    INLET, OUTLET = V((-3.58, 3.66, DEEP)), V((-3.58, 3.24, DEEP))                 # the two blocks that the lines are bolted to
    for c in (INLET, OUTLET):
        core += [crate(c, (-.06, .1), (-.15, .15), (-.1, .1), alloy, .03), block((-3.5, -3.42), (c[1] - .05, c[1] + .05), (DEEP - .05, DEEP + .05), alloy, .01)]
    join('condenser', core)
    join('condenser_dryer_cap', [rod(DRYER + (0, HIGH - LOW + .05, 0), Y, [(-.3, .001), (-.3, .085), (-.02, .085), (-.02, .1), (.05, .1), (.06, .09), (.06, .06), (-.06, .06), (-.06, .001)], alloy, 6 * 6), ring(DRYER + (0, HIGH - LOW - .08, 0), .078, Y, rubber, .02, .014, 32)])
    join('condenser_dryer', [rod(DRYER + (0, .15, 0), Y, [(0, .001), (0, .05), (.05, .085), (1.9, .085), (1.95, .05), (1.95, .001)], m.material('dryer_bag', (.62, .6, .55), 0, .95), 20)] + [ring(DRYER + (0, h, 0), .082, Y, steel, .01, .008, 20) for h in (.35, 1.95)])
    join('condenser_cushions', [lathe((x, LOW - q, DEEP), -Y, [(-.02, .05), (0, .1), (.03, .1), (.04, .06), (.08, .05), (.08, .03), (-.02, .03)], rubber, 24) for x, q in ((3.62, .02), (-3.4, .02))])

    # ---- the lines
    def crimp(c, d, r):
        """The pressed metal sleeve at the end of a rubber hose."""
        return rod(V(c, float) - unit(d) * .2, d, [(0, r), (.02, r + .025), (.1, r + .025), (.11, r + .012), (.15, r + .012), (.16, r + .025), (.25, r + .025), (.26, r + .012), (.3, r + .012), (.31, r + .025), (.38, r + .025), (.4, r * .7)], tube, 24)

    def flange(c, d, side, mat=alloy, r=.11, far=.24):
        """The end of a line: a flat block with its tube on one side and the bolt on the other. `c` is on the face that it is bolted to, `d` away from that."""
        d, side = unit(d), unit(side)
        w = np.cross(d, side)
        eye = [(r * 1.25 * np.cos(t), r * 1.25 * np.sin(t)) for t in np.linspace(np.pi * .5, np.pi * 1.5, 9)] + [(far + r * .8 * np.cos(t), r * .8 * np.sin(t)) for t in np.linspace(-np.pi * .5, np.pi * .5, 9)]
        return loft('f', [[tuple(V(c) + side * a * k + w * b * k + d * h) for a, b in eye] for h, k in ((.0, 1), (.13, 1), (.145, .93))], mat, 30)

    bolts = {}
    # compressor to condenser
    start = DISCHARGE
    hose = [start + (0, 0, .1), start + (0, 0, .24), start + (-.03, -.02, .42)]
    bend = [(-3.55, 3.0, 4.75), (-3.8, 3.3, 5.15), (-4.12, 3.54, 5.6), (-4.2, 3.68, 6.1), (-4.22, 3.7, 6.6), (-4.18, 3.68, 6.94), (-4.04, 3.66, DEEP), INLET + (-.12, 0, 0)]
    line = curve([*hose, *bend], .06)
    n = len(line)
    join('discharge_hose', [pipe(line[:int(n * .17)], .075, tube, 18), pipe(line[int(n * .14):int(n * .8)], .1, rubber, 20), pipe(line[int(n * .78):], .075, tube, 18), crimp(line[int(n * .15)], line[int(n * .17)] - line[int(n * .14)], .1), crimp(line[int(n * .79)], line[int(n * .78)] - line[int(n * .81)], .1),
                            flange(start, Z, (-.3, 1, 0)), flange(INLET + (-.06, 0, 0), -X, Y, alloy, .1, .22)])
    bolts['compressor'] = [(start + unit((-.3, 1, 0)) * .24 + (0, 0, .15), Z)]
    bolts['condenser'] = [(INLET + (-.21, 0, 0) + Y * .22, -X)]
    # compressor to the joint beside the coolant tank
    JOINT = V((-4.93, 7.72, 2.72))
    DOWN = unit((.02, -.62, .78))                                                   # the way the suction line goes down from the joint
    c = SUCTION
    line = curve([c + (0, .08, 0), c + (0, .22, .08), c + (.03, .34, .46), (-3.42, 4.12, 4.12), (-3.7, 4.56, 4.32), (-4.08, 5.06, 4.42), (-4.26, 5.56, 4.14), (-4.42, 6.08, 3.66), (-4.72, 6.56, 3.24), (-4.9, 7.0, 3.18), (-4.92, 7.26, 3.2), JOINT + DOWN * .36, JOINT + DOWN * .1], .06)
    n = len(line)
    join('suction_hose', [pipe(line[:int(n * .2)], .1, tube, 20), pipe(line[int(n * .17):int(n * .66)], .13, rubber, 22), pipe(line[int(n * .64):], .1, tube, 20), pipe(line[int(n * .74):int(n * .95)], .15, foam, 20), crimp(line[int(n * .18)], line[int(n * .2)] - line[int(n * .17)], .13), crimp(line[int(n * .65)], line[int(n * .64)] - line[int(n * .67)], .13),
                          flange(c, Y, (.35, 0, .9), alloy, .13, .27), flange(JOINT, DOWN, (1, .3, .15), alloy, .14, .25)])
    bolts['compressor'].append((c + unit((.35, 0, .9)) * .27 + (0, .15, 0), Y))
    bolts['pipe'] = [(JOINT + DOWN * .15 + unit((1, .3, .15)) * .25, DOWN)]
    # the joint to the expansion valve, in foam along the back of the engine
    UP = -DOWN
    PORT = JOINT + UP * .56
    a = PORTS['suction']
    line = curve([JOINT, JOINT + UP * .3, PORT, PORT + UP * .14 + (.03, -.01, 0), (-4.84, 7.86, 1.86), (-4.6, 7.8, 1.5), (-4.46, 7.7, .95), (-4.42, 7.6, .3), (-4.16, 7.4, -.4), (-3.7, 7.02, -1.05), (-3.05, 6.45, -1.85), (-2.4, 5.98, -2.6), (-1.85, 5.68, -3.12), (-1.5, 5.7, -3.34), (-1.38, 5.95, -3.38), (-1.36, 6.22, -3.4), (-1.36, 6.4, -3.5), a + (0, 0, .5), a + (0, 0, .1)], .06)
    at = lambda p: int(np.argmin([np.linalg.norm(V(p) - q) for q in line]))
    low_cap = PORT + (0, .1, 0)
    join('suction_pipe', [pipe(line, .1, tube, 20), pipe(line[at((-4.84, 7.86, 1.86)):at((-1.7, 5.64, -3.27))], .15, foam, 20), rod(JOINT, UP, [(0, .1), (0, .155), (.26, .155), (.3, .1)], alloy, 6 * 4), flange(JOINT, UP, (1, .3, .15), alloy, .145, .25), rod(low_cap, Y, [(-.02, .09), (.1, .09), (.1, .065), (.2, .065)], alloy, 6 * 4),
                          flange(a + (0, 0, .36), Z, (.5, -.45, 0), alloy, .13, .2)])
    service = lambda c, r: [rod(c, Y, [(0, r), (.02, r + .008), (.17, r + .004), (.19, r - .01), (.19, .001)], cap_, 32), *[rod(V(c) + V((np.cos(t), 0, np.sin(t))) * r, Y, [(.02, .012), (.15, .012)], cap_, 6) for t in np.linspace(0, 2 * np.pi, 18, endpoint=False)], crate(V(c) + (0, .19, 0), (-.05, .05), (0, .006), (-.01, .01), cap_, .002)]
    join('service_cap_low', service(low_cap + (0, .1, 0), .085))
    # condenser to the expansion valve: the thin line, with a block for the sensor and the other port
    BLOCK = V((-4.86, 7.8, 1.22))
    b = PORTS['liquid']
    line = curve([OUTLET + (-.12, 0, 0), (-3.98, 3.25, 7.08), (-4.22, 3.32, 7.06), (-4.38, 3.6, 7.1), (-4.38, 3.95, 6.9), (-4.36, 4.15, 6.4), (-4.36, 4.2, 5.6), (-4.38, 4.3, 4.7), (-4.4, 4.6, 4.0), (-4.44, 5.1, 3.45), (-4.66, 5.6, 3.15), (-4.92, 6.1, 3.0), (-5.03, 6.6, 2.92), (-5.14, 7.15, 2.82), (-5.22, 7.6, 2.72), (-5.22, 7.8, 2.56), (-5.2, 7.84, 2.3), (-5.14, 7.83, 1.95), (-5.0, 7.8, 1.62), BLOCK, (-4.7, 7.78, 1.0), (-4.68, 7.6, .8), (-4.64, 7.42, .45), (-4.56, 7.3, 0), (-4.3, 7.1, -.6), (-3.8, 6.68, -1.3), (-3.15, 6.12, -2.1), (-2.5, 5.66, -2.85), (-1.9, 5.38, -3.3), (-1.4, 5.36, -3.44), (-1.12, 5.5, -3.46), (-1.06, 5.74, -3.44), (-1.06, 6.0, -3.44), (-1.06, 6.14, -3.54), b + (0, 0, .5), b + (0, 0, .1)], .06)
    along = unit((.28, 0, -.6))
    side = V((along[2], 0, -along[0]))
    box = lambda u, h, w: loft('b', [[tuple(BLOCK + along * p + side * q + (0, y, 0)) for p, q in ((u[0], w[0]), (u[1], w[0]), (u[1], w[1]), (u[0], w[1]))][::-1] for y in h], alloy, 20)
    top = lambda u: BLOCK + along * u + (0, .12, 0)
    join('liquid_line', [pipe(line, .05, tube, 16), box((-.3, .34), (-.1, .12), (-.11, .11)), flange(OUTLET + (-.06, 0, 0), -X, -Y, alloy, .08, .2), flange(b + (0, 0, .36), Z, (-.5, .45, 0), alloy, .09, .16), rod(top(-.18), Y, [(0, .085), (.08, .085), (.08, .06), (.19, .06)], alloy, 6 * 4),
                         rod(top(.0), Y, [(0, .07), (.012, .065), (.012, .045)], alloy, 24), rod(top(.0), Y, [(0, .045), (.008, .045), (.008, .001)], glass, 24), rod(top(.2), Y, [(0, .1), (.03, .1)], alloy, 24)])
    join('service_cap_high', service(top(-.18) + (0, .09, 0), .08))
    s = top(.2)
    join('ac_pressure_sensor', [rod(s + (0, .02, 0), Y, [(0, .05), (.04, .05), (.04, .12), (.14, .12), (.15, .09), (.18, .09)], steel, 6), rod(s + (0, .2, 0), Y, [(0, .085), (.06, .085), (.07, .07), (.18, .07)], black, 24), crate(s + (0, .4, 0), (-.09, .09), (-.08, .09), (-.08, .08), soot, .02), crate(s + (0, .4, 0), (-.05, .05), (-.03, .05), (.08, .12), soot, .01)] +
         [pipe(curve([s + (k * .03, .49, 0), s + (k * .03, .6, -.03), s + (-.12 + k * .02, .66, -.05), s + (-.25, .58 + k * .02, -.02), s + (-.3, .4, .0)]), .014, c, 8) for k, c in ((-1, dark), (0, green), (1, steel))] + [pipe(curve([s + (-.27, .52, -.01), s + (-.31, .3, .0), s + (-.33, .05, .02), s + (-.4, -.15, .05)]), .04, dark, 12)])
    bolts['condenser'].append((OUTLET + (-.21, 0, 0) + -Y * .2, -X))
    bolts['pipe'].append((a + (0, 0, .51) + unit((.5, -.45, 0)) * .2, Z))
    for name, q in bolts.items():
        join(f'refrigerant_bolts_{name}', [p for c, d in q for p in (bolt(c, .085, steel, d), pipe([V(c) - unit(d) * .3, V(c) + unit(d) * .03], .03, steel, 10))])
    # what carries the lines: a clamp for both beside the tank, and the frame at the wall
    K = JOINT + UP * .46
    L = V((-5.21, K[1] + .01, K[2]))
    way = lambda a, h, w: tuple(K + unit(L - K) * a + np.cross(unit(L - K), UP) * h + UP * w)
    far = np.linalg.norm(L - K)
    wheel = lambda a, r, hole: [loft('w', [[way(a + q * np.cos(t), q * np.sin(t), w) for q, w in ((r, -.07), (r, .07), (r - .03, .07), (r - .03, -.07))] for t in np.linspace(0, 2 * np.pi, 30, endpoint=False)], black, 30, True), loft('w', [[way(a + q * np.cos(t), q * np.sin(t), w) for q, w in ((hole + .03, -.07), (hole + .03, .07), (hole, .07), (hole, -.07))] for t in np.linspace(0, 2 * np.pi, 30, endpoint=False)], black, 30, True),
                                *[loft('w', [[way(a + q * np.cos(t) - s * .012 * np.sin(t), q * np.sin(t) + s * .012 * np.cos(t), w) for s, w in ((-1, -.06), (1, -.06), (1, .06), (-1, .06))] for q in (hole + .01, r - .01)], black, 30) for t in np.linspace(.3, .3 + 2 * np.pi, 7, endpoint=False)]]
    join('refrigerant_line_holders', [*wheel(0, .2, .1), *wheel(far, .12, .05), loft('h', [[tuple(K + (u, v, w)) for w in (-.1, .1)] + [tuple(K + (u + .03, v, w)) for w in (.1, -.1)] for u, v in ((-.02, -.19), (-.02, -.5), (-.04, -.62), (-.08, -.7))], steel, 30),
                                      loft('p', [[(VALVE[0] + k * .34 * np.cos(t), VALVE[1] + k * .46 * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)] for z, k in ((-3.8, 1), (-3.74, 1), (-3.7, .9))], dark, 30)])

    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            o.data.validate()
    print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
    m.export(f'{out}/ac.glb')


if __name__ == '__main__':
    main(sys.argv[1])
