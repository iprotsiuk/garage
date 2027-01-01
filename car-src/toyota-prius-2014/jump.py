# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds what a jump start brings along: the battery of the other car and a pair of jumper cables with their clamps. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/jump.py OUT_FOLDER

It writes jump.glb. The parts show only while a step uses them. The clamps sit on the jump start terminal of fuses.py and on the block at the engine of bay.py. All shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from fuses import P
from shapes import block, curve, join, loft, pipe, text

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
red, black, copper, lead = m.material('clamp_red', (.55, .02, .02), 0, .4), m.material('clamp_black', (.02, .02, .022), 0, .45), m.material('clamp_jaw', (.5, .24, .12), .7, .35), m.material('battery_post', (.42, .42, .44), .5, .45)
case, lid, steel, white = m.material('battery_case', (.03, .03, .034), 0, .5), m.material('battery_lid', (.09, .095, .1), 0, .5), m.material('steel', (.6, .6, .61), .8, .3), m.material('print', (.8, .8, .78), 0, .5)


def clamp(name, tip, back, across, mat, gap=.01):
    """A clamp whose jaws hold something `gap` to each side of `tip`. Its handles point `back`, and it opens `across`. Gives the place where the cable leaves it."""
    t, d = V(tip, float), V(back, float) / np.linalg.norm(back)
    w = V(across, float) - d * np.dot(across, d)
    w /= np.linalg.norm(w)
    n = np.cross(d, w)
    parts = []
    for s in (1, -1):
        at = lambda a, b: t + d * a + w * s * (b + max(gap * (1 - a), 0))
        ring = lambda a, b, h, k: [tuple(at(a, b) + n * k * i + w * h * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        parts += [loft('c', [ring(-.06, .02, .02, .05), ring(.12, .05, .025, .07), ring(.34, .1, .025, .07)], copper), loft('c', [ring(.24, .1, .04, .085), ring(.5, .11, .045, .1), ring(.8, .2, .045, .1), ring(1.3, .3, .04, .085)], mat)]
    coil = [t + d * (.56 + .05 * math.cos(a)) + w * (.02 * a - .12) + n * .05 * math.sin(a) for a in np.linspace(0, 12, 60)]
    join(name, parts + [pipe([t + d * .5 - n * .12, t + d * .5 + n * .12], .04, steel, 16), pipe(coil, .014, steel, 6)])
    return t + d * 1.26 + w * .3


# the other battery stands in front of the car
BX, BZ, HIGH = (1.6, 4.1), (13.4, 15.1), 1.75
PLUS, MINUS = V((3.7, HIGH + .16, 13.85)), V((2.0, HIGH + .16, 13.85))
post = lambda p: pipe([p - (0, .2, 0), p], [.1, .085], lead, 24)
flat = lambda x, z: lambda a, b, h: (x + a, HIGH + .012 + h, z - b)
join('donor_battery', [block(BX, (0, HIGH - .22), BZ, case, .06), block((BX[0] - .03, BX[1] + .03), (HIGH - .24, HIGH), (BZ[0] - .03, BZ[1] + .03), lid, .05), post(PLUS), post(MINUS), text('+', .4, flat(3.7, 14.35), red), text('-', .5, flat(2.0, 14.35), white), text('12V', .32, flat(2.85, 14.7), white)] + [pipe([(x, HIGH - .02, 14.2), (x, HIGH + .02, 14.2)], .09, case, 20) for x in (2.4, 2.7, 3.0, 3.3)])

a = clamp('clamp_terminal', P(928, 1096, .23), (.08, .95, .2), (0, 0, 1), red)
b = clamp('clamp_plus', PLUS - (0, .07, 0), (.35, .75, -.35), (1, 0, 0), red, .09)
join('cable_plus', [pipe(curve([a - (.04, .1, 0), a + (.1, .3, .2), (6.9, 9.9, 2.6), (7.2, 9.5, 5.5), (6.0, 8.9, 8.6), (5.2, 7.4, 10.6), (4.9, 4.9, 11.9), (4.7, 3.6, 12.6), b + (.15, .2, -.1), b - (.03, .1, -.04)], .15), .055, red, 12)])
a = clamp('clamp_minus', MINUS - (0, .07, 0), (-.35, .75, -.35), (1, 0, 0), black, .09)
b = clamp('clamp_engine', (-3.21, 7.74, 2.88), (.05, .72, .69), (1, 0, 0), black, .18)
join('cable_minus', [pipe(curve([a - (-.03, .1, -.04), a + (-.15, .2, -.1), (.6, 3.4, 12.6), (.0, 4.9, 11.9), (-.4, 7.6, 10.6), (-1.0, 8.9, 8.6), (-2.0, 9.4, 6.0), b + (.1, .3, .4), b - (.02, .08, .08)], .15), .055, black, 12)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/jump.glb')
