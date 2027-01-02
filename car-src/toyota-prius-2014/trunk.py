# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds what is below the cargo floor of the 2014 Prius Two: the 12-volt battery in the right rear corner with its clamp, temperature sensor, terminals, cables, vent hose, and the metal that it stands in, the storage box, the hybrid battery with its air duct and service plug, and the spare wheel with the tools. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/trunk.py OUT_FOLDER

It writes trunk.glb. The floor boards and the panel behind the battery are in seats.py. The sizes of the 12-volt battery and the spare tire are published ones, the other shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import CORNER, block, bolt, curve, grown, join, lathe, loft, outline, pipe, ribbed, sculpt, slab, smax, smin, step, text

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array
case, top_mat, lead = m.material('battery_case', (.03, .03, .034), 0, .5), m.material('battery_lid', (.05, .052, .056), 0, .45), m.material('battery_post', (.42, .42, .44), .5, .45)
white, red, steel = m.material('print', (.8, .8, .78), 0, .5), m.material('mark_red', (.55, .02, .02), 0, .4), m.material('steel', (.6, .6, .61), .8, .3)
frame, black, rubber = m.material('clamp_black', (.02, .02, .022), .2, .4), m.material('black_plastic', (.014, .014, .015), 0, .55), m.material('rubber', (.02, .02, .021), 0, .7)
gray, sheet, copper = m.material('plug_gray', (.12, .125, .13), 0, .55), m.material('floor_paint', (.2, .225, .225), .1, .5), m.material('terminal', (.55, .5, .4), .8, .35)
cover_red, silver, orange = m.material('terminal_red', (.42, .018, .022), 0, .45), m.material('battery_silver', (.5, .51, .52), .55, .42), m.material('high_voltage', (.72, .1, .008), 0, .5)
box_mat = m.material('storage_box', (.045, .046, .05), 0, .75)

# ---- the battery: 238 x 128 x 202 mm, 227 mm with its posts. Both posts are along its inner long side, the positive one in front
X, Z, LOW, TOP = (-7.03, -5.75), (-33.13, -30.75), 4.36, 6.38
MX, MZ = sum(X) / 2, sum(Z) / 2
PLUS, MINUS = V((-6.0, TOP + .25, -31.07)), V((-6.0, TOP + .25, -32.81))
post = lambda p: pipe([p - (0, .3, 0), p - (0, .17, 0), p - (0, .17, 0), p], [.15, .15, .078, .07], lead, 28)
bits = [block((X[0] + .03, X[1] - .03), (LOW, TOP - .24), (Z[0] + .04, Z[1] - .04), case, .05), block(X, (TOP - .27, TOP - .03), Z, top_mat, .04), block((X[0] + .05, X[1] - .5), (TOP - .1, TOP), (Z[0] + .08, Z[1] - .08), top_mat, .04), post(PLUS), post(MINUS)]
for x in np.linspace(X[0] + .1, X[1] - .1, 11):                                     # ribs on the short sides
    bits += [block((x - .018, x + .018), (LOW + .05, TOP - .27), (z - .035, z + .035), case, .012) for z in (Z[0] + .035, Z[1] - .035)]
for z in np.linspace(Z[0] + .06, Z[1] - .06, 44):                                   # the fine ribs of the lid's rim
    bits += [block((x - .012, x + .012), (TOP - .25, TOP - .06), (z - .012, z + .012), top_mat, .006) for x in X]
for x in np.linspace(X[0] + .06, X[1] - .06, 22):
    bits += [block((x - .012, x + .012), (TOP - .25, TOP - .06), (z - .012, z + .012), top_mat, .006) for z in Z]
flat = lambda x, y, z: lambda a, b, h: (x - b, y + h, z - a)                         # reads right from the middle of the car
bits += [text('+', .26, flat(-5.87, TOP - .026, PLUS[2] - .27), red), text('-', .34, flat(-5.87, TOP - .026, MINUS[2] + .3), white)]
bits += [block((-6.92, -6.42), (TOP - .01, TOP + .005), (-32.95, -32.3), white, .01), text('12V', .2, flat(-6.67, TOP + .008, -32.62), black)]
VENT = V((-6.5, 6.12, Z[1]))
bits += [lathe(VENT, (0, 0, 1), [(-.05, .001), (-.05, .1), (.035, .1), (.035, .05)], case, 24)]
strap = curve([(-6.55, TOP, -31.0), (-6.54, TOP + .035, -31.25), (-6.53, TOP + .035, -31.5)], .06)
bits += [loft('h', [[(p[0] - .09, p[1], p[2]), (p[0] + .09, p[1], p[2]), (p[0] + .09, p[1] + .02, p[2]), (p[0] - .09, p[1] + .02, p[2])] for p in strap], black)]
join('battery_12v', bits)

# ---- the clamp across the battery: a pressed strip with raised edges, a bolt at its foot inside, and a nut on a stud outside
CZ, WIDE = -31.9, .17
line = curve([(-7.68, 6.58), (-7.5, 6.58), (-7.2, 6.56), (-6.95, 6.5), (-6.75, 6.4), (-6.5, 6.385), (-5.95, 6.385), (-5.76, 6.38), (-5.69, 6.28), (-5.58, 5.7), (-5.47, 5.12), (-5.43, 4.97), (-5.36, 4.93), (-5.14, 4.93)], .05)
way = np.gradient(line, axis=0)
way /= np.linalg.norm(way, axis=1)[:, None]
rings = []
for (x, y), (dx, dy) in zip(line, way):
    n = V((-dy, dx)) if dx > 0 else V((dy, -dx))
    high = .07 * float(step(x, -7.6, -7.45)) * (1 - float(step(x, -5.48, -5.4)))
    put = lambda h, z: (x + n[0] * h, y + n[1] * h, CZ + z)
    rings.append([put(0, -WIDE), put(high + .03, -WIDE), put(high + .03, -WIDE + .03), put(.025, -WIDE + .05), put(.025, WIDE - .05), put(high + .03, WIDE - .03), put(high + .03, WIDE), put(0, WIDE)])
holes = [lathe((x, 6.412, CZ), (0, 1, 0), [(0, .05), (.003, .05), (.003, .001)], black, 16) for x in (-6.45, -6.2, -5.95)]
join('battery_clamp', [loft('c', rings, frame, 30), *holes])
NUT, FOOT = V((-7.45, 6.61, CZ)), V((-5.25, 4.955, CZ))
join('battery_clamp_nut', [bolt(NUT, .085, steel)])
join('battery_clamp_bolt', [bolt(FOOT, .085, steel), pipe([FOOT, FOOT - (0, .18, 0)], .04, steel, 12)])

# ---- the temperature sensor on the clamp, and its plug
S = V((-6.98, 6.6, CZ - .27))
join('battery_temp_sensor', [block((S[0] - .1, S[0] + .1), (6.5, 6.53), (S[2] - .1, CZ - .1), frame, .01), lathe(S - (0, .07, 0), (0, 1, 0), [(0, .001), (0, .075), (.06, .075), (.08, .05), (.15, .05), (.15, .001)], black, 24), block((S[0] - .07, S[0] + .07), (6.63, 6.77), (S[2] - .2, S[2] + .02), black, .02)])
plug = S + (0, .1, -.3)
wire = curve([plug + (0, 0, -.06), plug + (-.03, 0, -.22), plug + (-.12, -.06, -.42), (-7.16, 6.5, -32.85), (-7.4, 6.1, -32.95), (-7.65, 5.6, -32.9), (-7.81, 5.2, -32.85)], .06)
join('battery_sensor_connector', [block((plug[0] - .09, plug[0] + .09), (plug[1] - .09, plug[1] + .09), (plug[2] - .1, plug[2] + .12), gray, .025), block((plug[0] - .035, plug[0] + .035), (plug[1] + .08, plug[1] + .12), (plug[2] - .08, plug[2] + .08), gray, .012), ribbed(wire, .035, black, .05, .008, 10)])


def holder(p, out_to):
    """The ring of a terminal around a post, with the two ears that its bolt pulls together. They point to `out_to`, 1 or -1 along the car."""
    c = p - (0, .09, 0)
    ring = lathe(c, (0, 1, 0), [(-.06, .079), (-.06, .135), (.06, .135), (.06, .075)], copper, 28)
    return [ring] + [block((c[0] + a, c[0] + b), (c[1] - .06, c[1] + .06), tuple(sorted((c[2] + out_to * .1, c[2] + out_to * .27))), copper, .012) for a, b in ((-.1, -.035), (.035, .1))], c + (0, 0, out_to * .2)


# ---- the positive terminal: the ring on the post with a gray block beside it, and a red cover. Its lid lies over the post, and its tall part hangs in front of the battery, where the cable comes in
ring, ear = holder(PLUS, -1)
bits = ring + [block((-6.0, -5.5), (6.5, 6.53), (-31.0, -30.86), copper, .01), block((-6.09, -5.95), (6.5, 6.53), (-30.94, -30.4), copper, .01), block((-6.09, -5.95), (5.44, 6.53), (-30.44, -30.4), copper, .01), block((-5.78, -5.5), (6.34, 6.58), (-31.2, -30.68), gray, .03), block((-5.72, -5.44), (6.12, 6.4), (-31.14, -30.74), gray, .03)]
bits += [block((-5.46, -5.4), (6.08, 6.42), (z - .018, z + .018), gray, .008) for z in np.linspace(-31.12, -30.76, 8)] + [bolt((-5.64, 6.58, -31.06), .06, steel)]
join('battery_positive_terminal', bits)
join('battery_positive_nut', [pipe([ear - (.13, 0, 0), ear + (.14, 0, 0)], .035, steel, 12), bolt(ear + (.1, 0, 0), .075, steel, (1, 0, 0))])
lid = lambda y, k: [(-6.21 + k, y, -30.54), (-6.2 + k, y, -31.28 + k), (-5.84 - k, y, -31.28 + k), (-5.8 - k, y, -31.05), (-5.74 - k, y, -30.54)]
red_parts = [block((-6.3, -5.74), (5.9, 6.78), (-30.56, -30.28), cover_red, .05), block((-6.22, -5.82), (5.45, 5.95), (-30.54, -30.3), cover_red, .04), block((-6.14, -5.9), (6.2, 6.5), (-30.29, -30.25), cover_red, .02)]
plus = lambda a, b, h: (-6.02 - b, 6.802 + h, -30.98 - a)
join('battery_terminal_cap', red_parts)
join('battery_terminal_lid', [slab(lid(6.8, 0), .17, cover_red, .05, .03), text('+', .2, plus, cover_red, .006), block((-6.2, -5.76), (6.785, 6.81), (-30.6, -30.57), black, .008)])      # it turns on its front edge
main = curve([(-6.02, 5.5, -30.42), (-6.02, 5.3, -30.42), (-5.95, 5.0, -30.42), (-5.7, 4.86, -30.4), (-5.47, 4.85, -30.14), (-5.42, 4.84, -29.5), (-5.42, 4.84, -28.9), (-5.42, 5.2, -28.35), (-5.42, 5.95, -27.95), (-5.42, 6.06, -27.4), (-5.42, 6.06, -26.2), (-5.42, 6.06, -25.4), (-5.42, 6.06, -24.7), (-5.42, 6.06, -24.42)], .1)
join('battery_positive_cable', [pipe(main[:4], .06, white, 16), ribbed(main[2:], .095, black, .07, .014, 14)] + [block((-5.54, -5.3), (4.7, 4.97), (z - .05, z + .05), black, .02) for z in (-29.45,)] + [block((-5.54, -5.3), (5.94, 6.18), (-26.65, -26.55), black, .02)])

# ---- the negative terminal, and its cable to the body behind the battery
ring, ear = holder(MINUS, -1)
GROUND = V((-7.79, 5.75, -33.28))
run = curve([MINUS + (-.1, -.07, .02), MINUS + (-.3, .0, -.05), MINUS + (-.55, .02, -.25), (-7.15, 6.45, -33.25), (-7.6, 6.15, -33.3), GROUND + (.05, .16, 0)], .06)
join('battery_negative_terminal', ring + [pipe([MINUS + (-.1, -.09, 0), MINUS + (-.3, -.02, -.05)], .075, copper, 14), pipe(run[2:], .055, black, 14), slab([GROUND + V(q) for q in ((.05, .16, .07), (.05, .16, -.07), (.03, -.1, -.1), (.03, -.1, .1))], .02, copper, .03, .004), bolt(GROUND + (.05, 0, 0), .08, steel, (1, 0, 0))])
join('battery_negative_nut', [pipe([ear - (.17, 0, 0), ear + (.14, 0, 0)], .03, steel, 12), bolt(ear + (.1, 0, 0), .065, steel, (1, 0, 0))])

# ---- the vent hose: from the front end of the battery down through the floor
DOWN = V((-5.4, 4.72, -31.35))
hose = curve([VENT + (0, 0, .09), VENT + (.02, -.02, .11), VENT + (.08, -.16, .1), (-6.3, 5.78, -30.655), (-6.0, 5.66, -30.655), (-5.66, 5.52, -30.66), (-5.52, 5.36, -30.84), (-5.44, 5.12, -31.12), (-5.405, 4.92, -31.32), DOWN], .05)
join('battery_vent_hose', [pipe(hose, .045, rubber, 14), lathe(VENT, (0, 0, 1), [(.02, .03), (.02, .065), (.12, .065), (.12, .03)], black, 20), lathe(DOWN, (0, 1, 0), [(-.06, .09), (-.02, .09), (-.02, .13), (.03, .13), (.06, .08), (.1, .06), (.1, .04)], rubber, 24)])

# ---- the metal: a hollow that the battery stands in, the ridge beside it, and the wall with the stud for the clamp


def ground(x, z):
    y = 4.34 + .36 * step(x, -5.68, -5.6) + .3 * step(z, -30.64, -30.5) * (1 - step(x, -5.68, -5.6))
    y = y + .012 * (np.cos((x + 6.39) * 2 * math.pi / .32) > .3) * (x < -5.75) * (z < -30.8) * (z > -33.1)
    return y + .05 * (1 - step(np.hypot(x + 5.25, (z - CZ) * .8), .16, .24))


xs, zs = np.unique(np.r_[np.linspace(-7.85, -5.26, 66), -5.68, -5.6]), np.unique(np.r_[np.linspace(-33.45, -30.46, 72), -30.64, -30.5])
up = np.meshgrid(xs, zs, indexing='ij')
H = ground(*up)
n = len(zs)
pts = [(x, y + d, z) for d in (0, -.03) for x, y, z in zip(up[0].ravel(), H.ravel(), up[1].ravel())]
N = len(xs) * n
quads = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(xs) - 1) for j in range(n - 1)]
pan = m.add('p', [m.at(*p) for p in pts], quads + [tuple(N + q for q in f[::-1]) for f in quads], sheet)
side = [(-33.47, 4.3)] + [(-27 - math.sqrt(3.6 ** 2 - (y - 3.07) ** 2), y) for y in np.linspace(4.3, 6.3, 14)] + [(-28.5, 6.69), (-30.6, 6.69), (-30.6, 7.25), (-33.05, 7.25), (-33.05, 6.69), (-33.47, 6.69)]      # along the wheel liner in front
walls = [loft('w', [[(x, y, z) for z, y in side] for x in (-7.85, -7.82)], sheet), block((-7.85, -5.2), (4.3, 6.58), (-33.47, -33.43), sheet, .01)]
walls += [block((-7.85, -7.81), (4.8, 6.2), (z - .12, z + .12), sheet, .012) for z in (-30.75, -31.3, -32.55, -33.1)]
walls += [block((-7.85, -7.3), (6.52, 6.57), (CZ - .16, CZ + .16), sheet, .02), block((-7.85, -7.8), (6.2, 6.55), (CZ - .16, CZ + .16), sheet, .01), pipe([(NUT[0], 6.5, CZ), (NUT[0], 6.78, CZ)], .032, steel, 12)]
walls += [block((FOOT[0] - .13, FOOT[0] + .13), (4.68, 4.92), (CZ - .15, CZ + .15), sheet, .04)]
join('battery_tray', [pan, *walls])
SHIFT = .55                                                                        # all of it stands this much further in. In front of the wheel the cable keeps its place
for o in bpy.data.objects:
    if o.name.startswith('battery_'):
        for v in o.data.vertices:
            v.co.x += SHIFT * float(step(v.co.y, 26.9, 28.6))

# ---- the storage box below the cargo floor: a deep part with a slanted corner on the right in front, a flat shelf there, and two small trays
RIM, DEEP = 6.87, 5.42
plan = outline([(4.58, -27.05), (-4.5, -27.05), (-4.5, -33.03), (-3.4, -33.16), (-2, -33.27), (0, -33.33), (2, -33.27), (3.4, -33.16), (4.58, -33.03)], 1, .03)
room = outline([(4.27, -27.36), (-2.1, -27.36), (-2.45, -27.6), (-4.26, -30.25), (-4.26, -30.9), (-3.86, -31.02), (-3.86, -32.2), (-4.2, -32.32), (-4.2, -32.62), (-2, -32.76), (0, -32.8), (2, -32.76), (4.27, -32.62)], 1, .12)


def sheet_of(f, thick=.05):
    """The outermost layer of a solid."""
    return smax(f, -f - thick, .01)


def main_bin(x, y, z):
    f = smax(y - RIM - .03 * (1 - step(shelf(x, z), -.05, .0)), -smax(room(x, z) + .11 * (RIM - y), DEEP - y, .1), .04)
    gap = smax(smax(3.7 - x, 5.57 - y, .03), smax((z + 30.3 - .4 * (y - 6.2)) / 1.08, -z - 32.42, .03), .04)      # toward the left bin only a low edge is left
    o = sheet_of(smax(f, -gap, .04))
    return smax(o, -smax(smax(x + 3.9, np.abs(z + 31.6) - .5, .03), 5.9 - y, .03), .03)     # room for the tray above the battery


shelf = outline([(-2.25, -27.12), (-4.1, -27.12), (-4.1, -27.5), (-2.25, -27.5)], 1, .05)
bead = lambda q: pipe([(x, RIM + .004, z) for x, z in q], .016, box_mat, 6)
beads = [bead([(-3.05, -27.75), (-4.0, -27.75), (-3.55, -28.5)]), bead([(-3.8, -28.75), (-4.2, -28.2), (-4.25, -29.55), (-4.2, -29.62)]), block((-4.46, -4.2), (RIM, RIM + .05), (-29.95, -29.87), box_mat, .02), block((4.26, 4.48), (RIM, RIM + .05), (-29.85, -29.77), box_mat, .02)]
yellow = m.material('label_yellow', (.75, .52, .01), 0, .6)
beads += [loft('v', [[(4.215 - .11 * (RIM - y) + d, y, z) for y, z in ((6.62, a), (6.62, b), (5.95, b), (5.95, a))] for d in (.0, -.012)], c) for a, b, c in ((-28.6, -28.85, black), (-28.85, -29.8, yellow))]
hatch = outline([(-.7, 6.27), (.14, 6.27), (.14, 6.57), (-.7, 6.57)], 1, .06)          # the hole that leads to the lever of the latch
join('cargo_storage_box', [sculpt('v', main_bin, (-4.65, 4.7), (5.3, 6.95), (-33.45, -26.95), box_mat, .045, .14, None, [(plan, 'y', 5, 7.2, 'only'), (hatch, 'z', -34, -32.6, None)]), *beads])

# ---- the bin at the left side, below its lid. Toward the large bin it is open: only a sill is left there, with slopes up to the edge at both ends
BRIM, BASE = 6.92, 5.12                                                            # its upper edge, and its underside. It stands on three feet
corner = outline(CORNER, 2, .1)
INNER, NUT = 4.66, (5.5, -31.77)                                                   # where it ends beside the large bin, and the stud of the body that comes through its bottom
dish = outline([(4.0, -30.0), (4.9, -30.0), (5.6, -30.65), (6.25, -31.1), (6.68, -31.42), (6.74, -31.7), (6.7, -32.4), (6.5, -32.6), (5.6, -32.86), (4.9, -32.95), (4.0, -32.95)], 2, .12)
tray = outline([(4.3, -31.0), (4.98, -31.0), (4.98, -31.72), (4.3, -31.72)], 1, .06)


def side_bin(x, y, z):
    sill = smin(smin(y - 5.72, (y - 5.72 - 2 * (z + 30.6)) / 2.24, .06), (y - 5.72 + 2 * (z + 32.3)) / 2.24, .06)      # level in the middle, and steep at both ends
    sill = smax(sill, -smax(tray(x, z), 5.6 - y, .03), .03)
    oval = np.hypot(np.maximum(np.abs(x - NUT[0]) - .12, 0), z - NUT[1]) - .11
    hollow = smax(dish(x, z) + .22 * (BRIM - y), BASE + .1 - .08 * (1 - step(oval, -.02, .03)) - y, .1)
    f = smin(smax(y - BRIM, -hollow, .04), smax(x - 5.07 - .08 * (BRIM - y), sill, .04), .03)
    return sheet_of(f)


niche = m.material('trim_light', (.52, .52, .5), 0, .95)
SLOTS = [((5.58, 5.78), (-30.68, -30.58)), ((5.7, 5.95), (-33.02, -32.94)), ((4.94, 5.0), (-29.96, -29.86)), ((4.96, 5.02), (-33.24, -33.14))]      # for the claws of the lid
bits = [sculpt('v', side_bin, (4.5, 7.15), (5.05, 6.95), (-33.55, -29.35), box_mat, .035, .16, None, [(grown(corner, .08), 'y', 4.9, 7.2, 'only'), ([(INNER, -34), (8, -34), (8, -29), (INNER, -29)], 'y', 4.8, 7.3, 'only'), ([(5.93, -31.86), (7.1, -31.86), (7.1, -31.3), (5.93, -31.3)], 'x', 6.4, 8, None)])]      # with the tall notch at the outer side
bits += [lathe((x, BASE + .03, z), (0, -1, 0), [(0, .001), (0, .16), (.1, .14), (.455, .085), (.455, .001)], box_mat, 24) for x, z in ((5.3, -31.05), (5.3, -32.45), (6.2, -31.9))]
bits += [block(a, (BRIM - .02, BRIM + .003), b, black, .002) for a, b in SLOTS] + [block((6.93, 6.96), (5.9, 6.9), (-31.85, -31.31), niche, .01), block((6.45, 6.95), (5.9, 5.94), (-31.85, -31.31), niche, .01), block((6.89, 6.94), (6.15, 6.35), (-31.66, -31.5), niche, .01)]
join('side_storage_bin', bits)
join('side_bin_nut', [lathe((NUT[0], BASE + .03, NUT[1]), (0, 1, 0), [(0, .001), (0, .1), (.02, .1), (.03, .08), (.03, .001)], black, 28), lathe((NUT[0], BASE + .05, NUT[1]), (0, 1, 0), [(0, .001), (0, .07), (.1, .07), (.115, .055), (.115, .001)], black, 6)])

# ---- the hybrid battery behind the rear seat: a sheet metal case with pressed grooves, held by brackets
L, R, HZ0, HZ1, H0, H1 = 4.35, -2.55, -26.78, -24.55, 4.72, 6.82
pack = [block((R, L), (H0, H1 - .28), (HZ0, HZ1), silver, .05), block((R + .05, L - .05), (H1 - .3, H1), (HZ0 + .22, HZ1), silver, .05)]
pack += [pipe([(x, H0 + .25, HZ0), (x, H1 - .55, HZ0), (x + .28, H1 - .55, HZ0), (x + .28, H0 + .25, HZ0)], .035, silver, 8) for x in (-1.7, -.7, 1.0, 2.6, 3.5)]
pack += [pipe([(x, H1, HZ1 - .3), (x, H1, HZ0 + .5)], .07, silver, 10) for x in (1.3, 2.2, 3.1)]
pack += [bolt((x, y, HZ0), .05, steel, (0, 0, -1)) for x in (-2.3, -.2, 1.9, 4.1) for y in (H0 + .12,)] + [bolt((x, H1, HZ0 + .4), .045, steel) for x in (-2.2, .4, 3.9)]
for x in (3.4, -1.5):
    pack += [slab([(x - .6, H0 + .06, HZ0 + .1), (x + .6, H0 + .06, HZ0 + .1), (x + .35, H0 + .06, HZ0 - .24), (x - .35, H0 + .06, HZ0 - .24)][::-1], .06, silver, .05, .01), bolt((x, H0 + .06, HZ0 - .1), .08, steel)]
pack += [block((-1.3, .1), (H1 - .002, H1 + .004), (-26.1, -25.3), white, .002), block((-3.3, R + .05), (H0, H1 - .5), (HZ0 + .05, HZ1 - .2), silver, .05), block((-3.1, -2.65), (5.55, 6.1), (HZ0 + .035, HZ0 + .055), white, .004), block((-3.1, -2.65), (5.94, 6.1), (HZ0 + .03, HZ0 + .05), orange, .004)]
join('hybrid_battery', pack)
# the orange service plug with its handle, beside the label
join('service_plug', [block((-3.75, -3.28), (5.25, 5.75), (HZ0 + .02, HZ0 + .4), black, .04), block((-3.66, -3.34), (5.3, 5.72), (HZ0 - .14, HZ0 + .04), orange, .04), pipe([(-3.36, 5.36, HZ0 - .12), (-3.36, 5.36, HZ0 - .3), (-3.5, 5.52, HZ0 - .33), (-3.64, 5.66, HZ0 - .3), (-3.64, 5.66, HZ0 - .12)], .05, orange, 12)])
# the duct that leads air from the inlet beside the seat into the battery
top = [(-1.9, -24.65), (-1.95, -25.9), (-3.0, -26.6), (-4.45, -26.75), (-4.75, -26.3), (-4.9, -25.2), (-4.9, -24.65)]
join('battery_duct', [slab([(x, H1 + .03, z) for x, z in top], .32, black, .2, .05), pipe([(-2.2, H1 + .03, -25.2), (-3.4, H1 + .03, -25.9), (-4.5, H1 + .03, -26.2)], .03, black, 8), block((-5.0, -4.3), (5.9, 6.6), (-25.4, -24.6), black, .06)])

# ---- the spare wheel: T135/80D16, 62 cm across, lying in the well, with the tool tray in its middle
WX, WZ, WY = .95, -29.55, 3.27
up = (0, 1, 0)
tire = [(.15, 2.05), (.1, 2.2), (.04, 2.5), (.0, 2.8), (.06, 3.0), (.2, 3.09), (.67, 3.11), (1.15, 3.09), (1.29, 3.0), (1.35, 2.8), (1.31, 2.5), (1.25, 2.2), (1.2, 2.05), (1.1, 2.0), (.25, 2.0)]
wheel = [lathe((WX, WY, WZ), up, tire + tire[:1], rubber, 72, angle=40)]
wheel += [lathe((WX, WY + .6, WZ), up, [(.05, 3.113), (.08, 3.115), (.08, 3.08)], rubber, 72)]
wheel += [lathe((WX, WY, WZ), up, [(.2, 2.04), (.14, 2.1), (.18, 1.9), (.4, 1.75), (.5, 1.6), (.5, .9), (.36, .7), (.36, .28), (.3, .28), (.3, .75), (.44, .95), (.44, 1.55), (.34, 1.8), (1.1, 1.84), (1.22, 2.1), (1.24, 2.04), (1.16, 1.92), (.3, 1.92)], frame, 64)]
join('spare_wheel', wheel)
# the tool kit: a tray that one large knob holds to the middle of the wheel. Places are right and back from the knob, 145 to an app unit
K = lambda u, v, y=0: (WX - u / 145, y, WZ - v / 145)
flat_at = lambda pts: [(K(u, v)[0], K(u, v)[2]) for u, v in pts]
TOP_T, DISC = 4.94, WY + .6
edge_of = outline(flat_at([(-72, -238), (10, -243), (173, -253), (368, -238), (408, -208), (388, 242), (358, 254), (258, 257), (83, 292), (68, 167), (-122, 177), (-147, 142), (-142, 72), (-102, -118), (-77, -148)]), 2, .12)
JA, JB = V((105, -190)), V((222, 290))
trough = outline(flat_at([(70, -195), (152, -200), (262, 300), (172, 318)]), 2, .06)
tow_slot = outline(flat_at([(-135, 102), (-90, 92), (115, 78), (115, 128), (-90, 152), (-135, 142)]), 2, .12)
slots = [outline(flat_at(q), 2, .1) for q in ([(228, -88), (262, -84), (280, 42), (258, 46)], [(74, 10), (112, 4), (112, 34), (74, 36)], [(-58, -222), (-12, -224), (-12, -180), (-58, -178)])]


def tray(x, y, z):
    r = np.hypot(x - WX, z - WZ)
    low = 4.67 - .5 * (1 - step(r, 1.55, 1.75))
    o = smax(smax(edge_of(x, z), y - TOP_T, .05), low - y, .05)
    cone = r - .5 - .28 * (y - DISC - .3)
    o = smin(o, smax(smax(cone - .09, y - TOP_T, .05), DISC + .22 - y, .05), .05)      # the bowl that reaches down to the wheel
    for a, floor in ((cone, DISC + .32), (trough(x, z), 4.74), (tow_slot(x, z), 4.72), *((q(x, z), 0) for q in slots)):
        o = smax(o, -smax(a, floor - y, .04), .04)
    return o


kit = [sculpt('v', tray, (-2.1, 2.1), (3.75, 5.0), (-31.7, -27.7), black, .045, .2)]
kit += [block((K(u, v)[0] - .09, K(u, v)[0] + .09), (4.88, 5.0), (K(u, v)[2] - .05, K(u, v)[2] + .05), black, .02) for u, v in ((215, -102), (306, 74), (350, 80), (270, -184))]
kit += [text('FR', .26, lambda a, b, h: K(376 + b * 145, -150 + a * 145, TOP_T + .002 + h), gray, .006), pipe([K(376, -222, TOP_T), K(376, -195, TOP_T)], .012, gray, 6), pipe([K(369, -212, TOP_T), K(376, -224, TOP_T), K(383, -212, TOP_T)], .012, gray, 6)]
join('tool_tray', kit)
knob = V((WX, DISC + .34, WZ))
join('spare_wheel_knob', [lathe(knob, up, [(0, .001), (0, .28), (.03, .34, 1), (.2, .34, 1), (.25, .3, 1), (.25, .17), (.19, .15), (.19, .001)], black, 96, flutes=8, deep=.07), bolt(knob + (0, .2, 0), .07, steel), pipe([knob, (WX, WY + .28, WZ)], .05, steel, 14)])

# the jack, folded flat: two channels, the saddle, the joints at both ends, and the eye that turns its screw
at = lambda t, side, y: K(*(JA + (JB - JA) * t + V((JB[1] - JA[1], JA[0] - JB[0])) / math.dist(JA, JB) * side), y)
bar = lambda a, b, w, y0, y1, mat=frame: loft('j', [[at(a, -w, y), at(b, -w, y), at(b, w, y), at(a, w, y)] for y in (y0, y1)], mat)
jack = [bar(0, .97, 34, 4.76, 4.93), bar(.02, .38, 24, 4.93, 4.98), bar(.66, .95, 24, 4.93, 4.98)]
for t in (.02, .96):
    jack += [pipe([at(t, -42, 4.87), at(t, 42, 4.87)], .1, frame, 18), pipe([at(t, -47, 4.87), at(t, 47, 4.87)], .05, steel, 12)]
saddle = [(.32, -62), (.42, -38), (.56, -38), (.68, -66), (.68, 66), (.56, 38), (.42, 38), (.32, 62)]
jack += [loft('j', [[at(.5 + (t - .5) * k, w * k, y) for t, w in saddle] for k, y in ((.8, 4.97), (.96, 5.06), (1, 5.14), (.9, 5.14), (.74, 5.08))], frame, 50)]
jack += [pipe([at(.5 + e, w, 5.1) for e, w in ((-.1, -20), (-.03, -13), (.03, -13), (.1, -20))], .025, frame, 8), pipe([at(.5 + e, w, 5.1) for e, w in ((-.1, 20), (-.03, 13), (.03, 13), (.1, 20))], .025, frame, 8)]
ring_c = V(at(1.2, 0, 4.87))
along = V(at(1, 0, 0)) - V(at(0, 0, 0))
along /= np.linalg.norm(along)
cross = np.cross(up, along)
loop = lambda c, r, a=along, b=cross: [c + a * r * math.cos(t) + b * r * math.sin(t) for t in np.linspace(0, 2 * math.pi, 29)]
jack += [pipe([at(.95, 0, 4.87), at(1.06, 0, 4.87)], .05, steel, 12), lathe(at(1.04, 0, 4.87), along, [(0, .001), (0, .12), (.16, .12), (.24, .08), (.24, .001)], steel, 24), pipe(loop(ring_c, .11), .05, steel, 12)]
join('spare_jack', jack)

# the tools in their clips
path = lambda pts, y: curve([K(u, v, y) for u, v in pts], .07)
wrench = path([(222, -182), (262, -172), (302, -163), (328, -120), (338, -20), (350, 90), (362, 190)], 5.0)
w0 = V(K(200, -188, 5.0))
join('lug_wrench', [pipe(wrench, .055, frame, 14), lathe(w0, wrench[1] - w0, [(0, .001), (0, .07), (-.03, .07), (-.03, .125), (.22, .125), (.3, .06)], frame, 24), block((K(366, 0)[0] - .05, K(366, 0)[0] + .05), (4.975, 5.025), (K(0, 236)[2], K(0, 185)[2]), frame, .015)])
join('jack_hook', [pipe(path([(31, -240), (34, -170), (46, -128), (90, -114), (170, -116), (232, -118), (268, -98), (284, -40), (296, 70), (312, 190), (304, 245), (290, 285), (306, 326), (340, 330), (360, 300)], 5.0), .042, frame, 12)])
e0, e1 = V(K(-112, 124, 4.88)), V(K(128, 104, 4.88))
d = (e1 - e0) / np.linalg.norm(e1 - e0)
join('tow_eye', [pipe(loop(e0, .17, d, np.cross(up, d)), .06, silver, 14), lathe(e0, d, [(.2, .001), (.2, .1), (.4, .085), (1.3, .085), (1.3, .075), *((1.32 + .03 * k, .078 if k % 2 else .062) for k in range(9)), (1.6, .001)], silver, 24)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/trunk.glb')
