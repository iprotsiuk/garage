# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds what the A/C refresh brings along: the drain hose pulled out of the floor, the cone with its tube, both cans, a pan, and towels. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/kit.py OUT_FOLDER

It writes kit.glb. The parts show only while a step uses them. The hose starts where the one in seats.py does. All shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import block, curve, join, pipe, text

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
rubber, dark, clear = m.material('black_plastic', (.014, .014, .015), 0, .6), m.material('hole', (.002, .002, .002), 0, 1), m.material('tube_clear', (.62, .64, .66), 0, .25)
can, cap, band = m.material('can_black', (.02, .021, .024), .2, .3), m.material('can_cap', (.012, .012, .013), 0, .55), m.material('can_band', (.55, .03, .015), 0, .4)
silver = m.material('can_silver', (.45, .45, .46), .4, .4)
steel, pan, cloth = m.material('steel', (.6, .6, .61), .8, .3), m.material('pan_blue', (.03, .1, .26), 0, .5), m.material('towel_felt', (.09, .13, .18), 0, 1)

FLOOR = 2.7  # the top of the carpet, where things stand
CASE = [(-2.0, 4.6, -4.62), (-2.25, 4.4, -4.5)]  # where the hose leaves the case, as in seats.py
END, WAY = V((-3.35, 3.5, -5.95)), V((-.2, -.42, -.88))  # the free end of the hose, and the way it points
WAY = WAY / np.linalg.norm(WAY)
hose = curve([*CASE, (-2.6, 4.12, -4.78), (-2.95, 3.92, -5.25), END - WAY * .3, END], .08)
ring = pipe([END - WAY * .02, END + WAY * .004], .062, dark, 18)
join('drain_hose_out', [pipe(hose, .1, rubber, 16), ring])

# the cone wedges into the end of the hose. A thin tube leads from it to the can
CAN = V((-4.45, FLOOR, -7.5))
TOP = CAN + (0, 2.35, 0)
cone = pipe([END - WAY * .16, END + WAY * .22, END + WAY * .26, END + WAY * .34], [.055, .15, .15, .06], cap, 24)
tube = pipe(curve([END + WAY * .3, END + WAY * .6, (-3.75, 3.25, -6.95), (-4.05, 4.1, -7.35), TOP + (.16, .14, -.02), TOP + (.03, .16, 0), TOP + (0, .08, 0), TOP + (0, -.03, 0)], .1), .035, clear, 10)
join('foam_cone', [cone, tube])


def spray(foot, up, high, r, number):
    """A spray can: the black body with red lines and a silver band, the shoulder, and the ribbed cap."""
    p, u = V(foot, float), V(up, float) / np.linalg.norm(up)
    at = lambda h: p + u * h
    side = V((1, 0, 0)) - u * u[0]
    side = side / np.linalg.norm(side)
    front = np.cross(side, u)
    front = front if front[2] < 0 else -front
    b, c = high * .8, high * .16                                                    # the height of the straight body, and of the cap
    turned = lambda t, h, q: at(h) + (side * math.cos(t) + front * math.sin(t)) * q
    parts = [pipe([at(.05), at(b - .05)], r, can, 36), pipe([at(0), at(.02), at(.05)], [r * 1.0, r * 1.05, r * 1.02], steel, 36), pipe([at(b - .05), at(b - .02), at(b), at(b + .03), at(high - c)], [r * 1.02, r * 1.05, r * 1.02, r * .9, r * .5], steel, 36)]
    parts += [pipe([at(h), at(h + .018)], r * 1.008, band, 36) for h in (.1, b - .12)] + [pipe([at(b * .56), at(b * .64)], r * 1.008, silver, 36)]
    parts += [pipe([at(high - c), at(high - .02), at(high)], [r * .5, r * .47, r * .43], cap, 30)] + [pipe([turned(t, high - c + .02, r * .495), turned(t, high - .03, r * .47)], .008, cap, 4) for t in np.linspace(0, 2 * math.pi, 30, endpoint=False)]
    face = lambda x, y, h: tuple(at(b * .76 + y) + (side * math.sin(-x / r) + front * math.cos(x / r)) * (r * 1.003 + h))
    return [*parts, text(number, r * .75, face, steel, .004)]


join('foam_can', spray(CAN, (0, 1, 0), 2.35, .33, '1'))
# the pan stands below the end of the hose
X, Z = (-4.15, -2.6), (-6.75, -5.65)
walls = [block(X, (FLOOR, FLOOR + .05), Z, pan, .02)] + [block(x, (FLOOR, FLOOR + .42), Z, pan, .02) for x in ((X[0], X[0] + .06), (X[1] - .06, X[1]))] + [block(X, (FLOOR, FLOOR + .42), z, pan, .02) for z in ((Z[0], Z[0] + .06), (Z[1] - .06, Z[1]))]
join('catch_pan', walls)
join('towels', [block((-5.0, -1.75), (FLOOR - .05, FLOOR - .005), (-7.7, -5.55), cloth, .02), block((-4.7, -2.1), (FLOOR - .02, FLOOR + .02), (-7.45, -6.9), cloth, .02)])
# the second can, held over the air intake of the cowl
NOZZLE = V((-4.05, 9.72, .3))
join('spray_can', spray(NOZZLE + V((-.1, .72, .7)) / 1.01 * 1.5, V((.1, -.72, -.7)), 1.4, .26, '2') + [pipe([NOZZLE + (0, .03, .03), NOZZLE], [.03, .02], steel, 8)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/kit.glb')
