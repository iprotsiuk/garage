# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds what is under the driver's side of the dashboard: the fuse box with its cover, and the panel with the OBD-II port. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/footwell.py OUT_FOLDER

It writes footwell.glb. The order of the fuses is that of the label on the cover. Sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import bolt, join, loft, pipe, text

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
shell, milky, dark = m.material('box_white', (.6, .59, .53), 0, .5), m.material('cover_milky', (.62, .63, .6), 0, .35), m.material('hole', (.02, .02, .022), 0, .9)
paper, ink, steel = m.material('label_white', (.75, .76, .76), 0, .5), m.material('label_blue', (.03, .1, .35), 0, .5), m.material('steel', (.55, .55, .56), .6, .35)
trim, mark, brass = m.material('trim_dark', (.035, .036, .04), 0, .6), m.material('print', (.85, .85, .82), 0, .5), m.material('contact', (.5, .4, .2), .7, .35)
COLORS = {'7.5': (.16, .05, .03), '10': (.5, .02, .03), '15': (.02, .1, .5), '20': (.62, .6, .04), '25': (.62, .63, .62), '30': (.02, .3, .13), 'big': (.16, .05, .4)}
hue = {k: m.material('fuse_' + k.replace('.', '_'), c, 0, .3) for k, c in COLORS.items()}


class Face:
    """A surface that faces the driver, or the floor with a `lean` of 90: u to the right, v down or forward, h out of it."""
    def __init__(self, at, lean):
        a = math.radians(lean)
        self.o, self.u, self.v, self.n = V(at, float), V((-1., 0, 0)), V((0, -math.cos(a), math.sin(a))), V((0, -math.sin(a), -math.cos(a)))

    def at(self, u, v, h=0):
        return tuple(self.o + self.u * u + self.v * v + self.n * h)

    def block(self, u0, u1, v0, v1, h0, h1, mat, r=.01):
        ring = lambda g, h: [self.at(a, b, h) for a, b in ((u0 + g, v0 + g + r), (u0 + g + r, v0 + g), (u1 - g - r, v0 + g), (u1 - g, v0 + g + r), (u1 - g, v1 - g - r), (u1 - g - r, v1 - g), (u0 + g + r, v1 - g), (u0 + g, v1 - g - r))]
        e = min(.012, (h1 - h0) / 3)
        return loft('b', [ring(0, h0), ring(0, h1 - e), ring(e, h1)], mat)

    def write(self, words, u, v, h, size, mat):
        return text(words, size, lambda a, b, c: self.at(u + a, v - b, h + c), mat, .002)


# ---- the fuse box: three columns, each place counted down from the top
F = Face((5.38, 6.35, -5.85), 90)                                                      # it faces the floor, with its top toward the driver
COLUMN, TOP, PITCH = (-.14, 0, .14), .1, .056
LEFT = {'ecu_ig_no1': (1.15, '10'), 'ecu_ig_no2': (2.15, '10'), 'gauge': (4.15, '10'), 'ac': (5.15, '10'), 'washer': (6.15, '15'), 'rr_wip': (7.15, '20'), 'wip': (8.15, '30'), 'met': (10.15, '7.5'), 'ign': (11.15, '10'), 'panel': (12.15, '10'), 'tail': (13.15, '10')}
MIDDLE = {'pwr_seat_fl': (.45, 'big'), 'obd': (2.15, '7.5'), 'rr_fog': (4.15, '7.5'), 'stop': (6.15, '10'), 'p_fr_door': (8.15, '25'), 'd_fr_door': (9.15, '25'), 'door_rr': (11.15, '25'), 'door_rl': (12.15, '25'), 's_roof': (13.6, 'big')}
RIGHT = {'cig': (0, '15'), 'ecu_acc': (1, '10'), 'pwr_outlet': (2, '15'), 'seat_htr_fr': (4, '10'), 'seat_htr_fl': (6, '10'), 'door_no1': (7, '25'), 'psb': (9.4, 'big'), 'pwr_seat_fr': (11.3, 'big'), 'dbl_lock': (12.8, '25'), 'fr_fog': (13.8, '7.5')}
EMPTY = ((0, 3.15), (0, 9.15), (1, 3.15), (1, 5.15), (1, 7.15), (1, 10.15), (2, 3), (2, 5), (2, 8))
case = [F.block(-.27, .27, -.24, 1.0, -.45, -.02, shell, .03), F.block(-.23, .23, .02, .95, -.03, .02, shell, .02), F.block(-.27, -.06, -.24, -.06, -.03, .05, shell, .02), F.block(-.06, .27, -.22, -.08, -.03, .03, shell, .02), F.block(-.12, .2, .98, 1.12, -.3, -.02, shell, .02), F.block(.13, .18, 1.1, 1.26, -.12, -.06, shell, .01)]
for k, (c, y) in enumerate(EMPTY):
    u, v = COLUMN[c], TOP + y * PITCH
    case += [F.block(u - .055, u + .055, v - .02, v + .02, .018, .024, dark, .004)] + [F.block(u + s * .035 - .005, u + s * .035 + .005, v - .014, v + .014, .02, .03, brass, .002) for s in (1, -1)]
case += [F.block(.26, .6, .42, .86, -.4, -.3, shell, .02), F.block(.26, .6, .42, .46, -.42, -.12, shell, .01), F.block(.26, .6, .82, .86, -.42, -.12, shell, .01), bolt(F.at(.46, .64, -.3), .09, steel, F.n)]
join('cabin_fuse_box', case)
for column, fuses in zip(COLUMN, (LEFT, MIDDLE, RIGHT)):
    for name, (y, amp) in fuses.items():
        v = TOP + y * PITCH
        if amp == 'big':
            parts = [F.block(column - .058, column + .058, v - .042, v + .042, .01, .07, hue['big'], .012), F.write('30', column, v, .071, .055, mark)]
        else:
            parts = [F.block(column - .055, column + .055, v - .02, v + .02, .01, .06, hue[amp], .006), F.write(amp, column, v, .061, .036, ink if amp in ('25', '20') else mark)]
        join('cabin_fuse_' + name, parts)
G = lambda *a: F.block(*a)
cover = [G(-.25, .25, -.02, .98, .115, .135, milky, .02), G(-.25, -.23, -.02, .98, .02, .12, milky, .004), G(.23, .25, -.02, .98, .02, .12, milky, .004), G(-.25, .25, -.02, 0, .02, .12, milky, .004), G(-.25, .25, .96, .98, .02, .12, milky, .004), G(-.07, .07, -.1, -.01, .1, .125, milky, .01),
         G(-.2, .2, .04, .93, .134, .138, paper, .01), G(-.2, .2, .04, .075, .137, .14, ink, .004)]
for column, rows in zip(COLUMN, (LEFT, MIDDLE, RIGHT)):
    for y, amp in rows.values():
        v, tall = .26 + y * .045, .026 if amp == 'big' else .011
        cover += [G(column - .045, column + .045, v - tall, v + tall, .137, .1395, ink, .004), G(column - .04, column + .04, v - tall + .005, v + tall - .005, .1385, .141, paper, .003)]
join('cabin_fuse_cover', cover)

# ---- the panel below the edge of the dashboard, with the port in a recess and the switch beside it
D = Face((4.35, 6.66, -6.36), 18)
hole = (-.3, .22, .2, .46)
panel = [D.block(-.62, hole[0], 0, .62, -.1, 0, trim, .02), D.block(hole[1], .62, 0, .62, -.1, 0, trim, .02), D.block(hole[0] - .01, hole[1] + .01, 0, hole[2], -.1, 0, trim, .005), D.block(hole[0] - .01, hole[1] + .01, hole[3], .62, -.1, 0, trim, .005), D.block(-.34, .26, .16, .5, -.3, -.09, trim, .01), D.block(-.62, .62, .56, .64, -.1, .06, trim, .02), D.block(-.56, -.4, .02, .5, -.02, .05, trim, .03), D.block(-.56, .62, -.12, .02, -.12, -.02, trim, .01)]
panel += [bolt(D.at(-.48, .1, .05), .05, steel, D.n)]
join('obd_panel', panel)
U, W = -.04, .33                                                                   # the middle of the port
ring = lambda a, b, h: [D.at(U + x, W + y, h) for x, y in ((-a, -b), (a, -b), (a * .88, b), (-a * .88, b))]
port = [loft('p', [ring(.21, .085, -.28), ring(.21, .085, -.01), ring(.195, .07, -.01), ring(.195, .07, -.12)], shell), loft('p', [ring(.17, .018, -.13), ring(.17, .018, -.03)], shell)]
port += [D.block(U + x - .006, U + x + .006, W + y - .012, W + y + .012, -.13, -.05, brass, .002) for x in np.linspace(-.147, .147, 8) for y in (-.042, .042)]
join('obd_port', port)
join('tire_reset_switch', [D.block(.34, .58, .32, .54, -.02, .02, trim, .015), pipe([D.at(.46, .39, .015), D.at(.46, .39, .04)], .045, dark, 20), D.write('SET', .47, .49, .021, .055, mark)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/footwell.glb')
