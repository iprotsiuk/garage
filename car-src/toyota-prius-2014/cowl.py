# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds what is below the cowl cover of the 2014 Prius Two: the metal cowl panel with its felt pad, brace, and bolts, the clips of the cowl cover, and the connector of the wiper motor.

    uv run car-src/toyota-prius-2014/cowl.py OUT_FOLDER

It writes cowl.glb. The panel lies between the wiper linkage of electrics.py and the brake fluid reservoir of hydraulics.py. The shapes follow drawings of the parts. Sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
from shapes import block, bolt, curve, join, loft, pipe, upright
from skin import cowl_seal

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
sheet, zinc = m.material('painted_metal', (.03, .031, .034), .2, .42), m.material('zinc', (.5, .49, .43), .8, .34)
white_sheet = m.material('body_white', (.62, .63, .63), 0, .3)
black, dark = m.material('black_plastic', (.014, .014, .015), 0, .55), m.material('dark', (.02, .02, .022), 0, .8)
THICK, FLOOR, RIGHT = .03, 8.47, 8.72                                               # the panel, its floor, and its higher right end above the strut tower
tank = lambda x: np.interp(x, (2.48, 2.57), (0, 1))                                         # the front edge runs behind the brake fluid reservoir and the left strut tower
floor = lambda x: float(np.interp(x, (-4.6, -4.2), (RIGHT, FLOOR)))
back = lambda x: float(np.interp(x, (4.5, 4.75), (0, 1)))


def section(x):
    """The panel from rear to front at x: z, y."""
    y, k = floor(x), float(tank(x))
    up = lambda h: y + max(0, h - y) * float(np.interp(x, (2.05, 2.45), (1, 0)))      # the front rises to the cowl cover, but not beside the reservoir
    front = [(.35, y), (.62, up(8.56)), (1.0, up(8.58)), (cowl_seal(x) + .1, up(8.7)), (cowl_seal(x) + .27, up(8.78))]
    cut = [(-1.1, y), (-1.03, y), (-.97, y), (-.91, y), (-.85, y)]                   # where the edge runs farther back
    if back(x):
        cut = [(z + (w - z) * back(x), h) for (z, h), w in zip(cut, (-1.64, -1.58, -1.52, -1.46, -1.4))]
    line = [(z + (w - z) * k, h + (v - h) * k) for (z, h), (w, v) in zip(front, cut)]
    return [(-3.8, 8.94), (-3.5, 8.94), (-3.42, 8.9), (-3.25, y + .06), (-3.1, y), (-2.0, y), *line]


rows = []
for x in np.unique(np.r_[np.linspace(-5.7, 5.7, 40), -4.6, -4.2, 2.05, 2.45, 2.48, 2.57, 4.5, 4.75]):
    s = section(x)
    rows.append([(x, y, z) for z, y in s] + [(x, y - THICK, z) for z, y in s[::-1]])
panel = [loft('p', rows, sheet, 25)]
for x0, x1, z in ((-3.9, -1.2, -1.2), (-3.9, -1.2, -2.5), (.2, 1.7, -2.6), (2.1, 4.3, -2.75)):      # pressed ribs
    panel.append(pipe([(x0, FLOOR - .02, z), (x0 + .12, FLOOR + .012, z), (x1 - .12, FLOOR + .012, z), (x1, FLOOR - .02, z)], .035, sheet, 8))
join('cowl_panel', panel)
AT = [(-5.45, .45), (-5.2, -1.6), (-3.6, -.6), (-.6, -1.9), (2.3, .16), (2.9, -2.4), (4.2, -1.9), (5.4, -2.9), (5.4, -1.75)]
height = lambda x, z: float(np.interp(z, *zip(*section(x))))
join('cowl_panel_bolts', [bolt((x, height(x, z) + .03, z), .085, zinc) for x, z in AT])

# ---- the felt pad under the front of the panel, which shows below the cowl cover
felt, fiber = m.material('felt', (.05, .05, .053), 0, .97), m.material('glass_fiber', (.075, .06, .028), 0, .95)
rows, rim = [], []
for x in np.linspace(-3.55, 2.0, 34):
    e, k = cowl_seal(x), float(np.interp(x, (-3.55, -2.8, 1.5, 2.0), (.15, 1, 1, .3)))
    upper = [(e + .265, 8.742), (e + .1, 8.662), (1.0, 8.542), (.62, 8.522)]       # against the metal
    lower = [(.64, 8.505), (1.0, 8.495), (e + .17, 8.495), (e + .28, 8.53), (e + .315, 8.645), (e + .318, 8.66), (e + .33, 8.77)]      # its face has a crease along the middle
    top = [float(np.interp(z, [q[0] for q in upper[::-1]], [q[1] for q in upper[::-1]])) - .015 for z, _ in lower]
    rows.append([(x, y, z) for z, y in upper] + [(x, t + (y - t) * k, z) for (z, y), t in zip(lower, top)])
    rim.append([(x, rows[-1][-1][1] + b, e + a) for a, b in ((.285, -.004), (.333, -.004), (.333, .004), (.285, .004))])
join('cowl_pad', [loft('p', rows, felt, 50), loft('p', rim, fiber, 30)])

# ---- the brace from the panel's floor up to its rear edge
line = curve([(.35, FLOOR + .035, -1.45), (.45, FLOOR + .05, -1.9), (.62, FLOOR + .2, -2.6), (.8, 8.9, -3.3), (.84, 8.975, -3.45), (.86, 8.98, -3.7)], .14)
wide = np.interp(np.linspace(0, 1, len(line)), (0, .15, .5, .85, 1), (.13, .2, .26, .42, .42))
join('cowl_brace', [loft('b', [[(x - w, y, z), (x - w, y + .07, z), (x - w + .025, y + .07, z), (x - w + .03, y + .028, z), (x + w - .03, y + .028, z), (x + w - .025, y + .07, z), (x + w, y + .07, z), (x + w, y, z)] for (x, y, z), w in zip(line, wide)], white_sheet, 30)])
join('cowl_brace_bolts', [bolt((x, y, z), .085, zinc) for x, y, z in ((.36, FLOOR + .09, -1.58), (.62, 9.03, -3.6), (1.1, 9.03, -3.6))])

# ---- the clips at the ends of the cowl cover, and the connector of the wiper motor with the start of its cable
join('cowl_cover_clips', [upright(s * 6.2, .48, [(8.9, .05), (8.972, .05), (8.972, .125), (8.995, .125), (9.005, .1), (9.005, .06), (9.02, .05), (9.02, .001)], dark, 20) for s in (1, -1)])
join('wiper_motor_plug', [block((2.17, 2.45), (8.9, 9.07), (-1.66, -1.465), black, .03), pipe(curve([(2.31, 8.99, -1.64), (2.3, 8.95, -1.85), (2.0, 8.6, -2.05), (1.5, 8.53, -2.0), (1.0, 8.53, -1.95)], .12), .045, dark, 8)])
for o in m.bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
m.export(f'{out}/cowl.glb')
