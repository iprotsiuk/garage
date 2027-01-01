"""Sizes, materials and shapes that the scripts of this trailer share. App units: 1 = 10 cm, x to the left, y up, z forward, from the middle of the axle, on the ground.
The tools that make solids are the Ram's, from car-src/ram-1500-2023/shapes.py."""
import math  # noqa: F401  (the scripts take it from here)
import sys
from importlib.machinery import SourceFileLoader

sys.path.insert(0, 'car-src/tools')
import model as m  # noqa: E402  (brings bpy)
import bpy  # noqa: E402, F401  (after model)
import bmesh  # noqa: E402, F401
import numpy as np  # noqa: E402

ram = SourceFileLoader('ram_shapes', 'car-src/ram-1500-2023/shapes.py').load_module()
ram.LIFT = 0                                                 # its finish() raises the truck on its springs: not here
at, V, clear, loft, prism, round_off, cut, both, stroke_sides = ram.at, ram.V, ram.clear, ram.loft, ram.prism, ram.round_off, ram.cut, ram.both, ram.stroke_sides
tube, rod, box, lathe, bolt, nut, one, start, put, groups, finish = ram.tube, ram.rod, ram.box, ram.lathe, ram.bolt, ram.nut, ram.one, ram.start, ram.put, ram.groups, ram.finish
black, dark, frame_black, steel, zinc, rubber, red, amber, lamp = ram.black, ram.dark, ram.frame_black, ram.steel, ram.zinc, ram.rubber, ram.red, ram.amber, ram.lamp
LETTERS = ram.LETTERS | {'D': [[(0, 0), (0, 1)], [(0, 1), (1, 1, 1), (1, 0, 1), (0, 0)]]}

LENGTH = 65.3                                                # published, with the hitch and without the spare tire
TIRE, TIRE_W, RIM = 3.44, 2.05, 15 * 2.54 / 20               # ST205/75R15
HALF = 12.1                                                  # half of the width, without the ribs of the siding and the trim
REAR, TIP = -22.8, 42.5                                      # the back of the bumper and the front of the coupler: estimate, they are LENGTH apart
WALL_REAR, SKIRT, SPLIT, EAVE = -21.2, 4.4, 9.8, 26.5        # the rear wall, the lower edge of the siding, where its black part ends, and the edge of the roof: read from photos, estimate

white = m.material('siding_white', (.83, .84, .85), .1, .38)
coal = m.material('siding_dark', (.05, .05, .055), .15, .42)
silver = m.material('graphic_silver', (.42, .43, .45), .3, .4)
alloy = m.material('wheel_silver', (.55, .56, .58), .75, .35)
tank_white = m.material('tank_white', (.82, .82, .8), 0, .4)
plastic = m.material('plastic_white', (.78, .78, .76), 0, .5)
poly = m.material('tank_plastic', (.62, .63, .6), 0, .55)
deck = m.material('floor', (.4, .34, .27), 0, .8)
liner = m.material('wall_inside', (.68, .67, .64), 0, .8)
membrane = m.material('roof_white', (.8, .8, .78), 0, .8)
brass = m.material('brass', (.6, .42, .16), .9, .35)
glass = clear('glass_trailer', (.012, .014, .016), .72)


# ---- the outline of a side: the front wall leans and bends into the roof, as (height, forward)
def spline(points, steps=10):
    P, out = [V(*p) for p in points], []
    P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, steps, endpoint=False)]
    return np.array(out + [P[-2]])


NOSE = spline([(SKIRT + .35, 34.0), (9.7, 35.5), (12.8, 35.75), (16, 35.35), (19, 34.6), (22.2, 33.45), (24.7, 32.3), (25.9, 31.35), (EAVE, 30.2)])
nose = lambda y: float(np.interp(y, NOSE[:, 0], NOSE[:, 1]))
DECK, CEILING, SKIN = 6.2, EAVE - .15, HALF - .5             # the top of the floor, the ceiling, and the inside of the side walls
COOLER = (12.35, 18.35, 21.9, 25.85)                         # the opening in the left wall for the window air conditioner: (rear, front, low, high), read from photos, estimate
frame_of = lambda q, d=0, r=.9: round_off([(q[0] - d, q[2] - d), (q[1] + d, q[2] - d), (q[1] + d, q[3] + d), (q[0] - d, q[3] + d)], max(r + d, .05), 6)
