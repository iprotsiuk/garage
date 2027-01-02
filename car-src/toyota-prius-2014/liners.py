# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy", "scipy"]
# ///
"""Builds what lines the wheel wells of the 2014 Prius Two: the front fender liners with their fasteners and mud strips, the body metal beside the front struts, the coated rear wheel housings, and the plates in front of and behind the rear wheels. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/liners.py OUT_FOLDER

It writes liners.glb. The shapes follow drawings and pictures of the parts, with sizes by eye.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground. One side is built on the left and mirrored."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import block, both, cut, lathe, loft, outline, pipe, slab, step, upright
from skin import HUB, field

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array

plastic, coat, felt = m.material('liner_plastic', (.03, .03, .032), 0, .62), m.material('undercoat', (.05, .05, .052), 0, .9), m.material('liner_felt', (.5, .5, .48), 0, .95)
sheet, zinc, clip_mat, rubber = m.material('floor_paint', (.2, .225, .225), .1, .5), m.material('bolt_zinc', (.45, .46, .46), .5, .4), m.material('clip', (.045, .045, .048), 0, .45), m.material('rubber', (.02, .02, .021), 0, .7)
dark, green = m.material('dark', (.014, .014, .015), 0, .85), m.material('plug_green', (.05, .33, .2), 0, .5)

THICK = .03
REACH = np.arange(7, 9, .01)


def wide(y, z, inset):
    """How far out the skin of the body is at a height and a place along the car, less `inset`."""
    return float(REACH[np.argmax(field(REACH, y, z) > 0)]) - inset


def bump(a, lo, hi, soft=.06):
    """1 between two places, 0 outside, with slopes of the width `soft`."""
    return step(a, lo - soft / 2, lo + soft / 2) * (1 - step(a, hi - soft / 2, hi + soft / 2))


class Sheet:
    """A molded sheet that follows a path along the car, and runs across it between two edges. `press` says how far each spot is pushed away from the wheel."""
    def __init__(self, path, inner, outer, press, across=.055):
        self.path, self.inner, self.outer, self.press = V(path, float), inner, outer, press
        d = np.gradient(self.path[:, :2], axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        self.n = np.stack([d[:, 1], -d[:, 0]], 1)
        self.cols = int(max(outer - inner) / across)

    def at(self, t, x, up=0):
        """A point and the direction away from the wheel, at the place t of the path. `up`: how far off the face on the wheel's side."""
        a = self.path[:, 2]
        z, y, nz, ny = (np.interp(t, a, c) for c in (*self.path[:, :2].T, *self.n.T))
        h = self.press(V([t]), V([x]))[0] - up
        return V((x, y + ny * h, z + nz * h)), V((0, ny, nz))

    def solid(self, mat, lo=-1e9, hi=1e9, x0=None, x1=None, base=0, thick=THICK):
        keep = (self.path[:, 2] >= lo) & (self.path[:, 2] <= hi)
        p, n, t = self.path[keep], self.n[keep], self.path[keep, 2]
        a, b = (self.inner[keep] if x0 is None else np.full(len(p), x0)), (self.outer[keep] if x1 is None else np.full(len(p), x1))
        k = self.cols if x0 is None else max(6, int((x1 - x0) / .07))
        x = a[:, None] + (b - a)[:, None] * np.linspace(0, 1, k)[None]
        h = self.press(np.repeat(t[:, None], k, 1), x) + base
        rows = len(p)
        v = [m.at(x[i, j], p[i, 1] + n[i, 1] * (h[i, j] + g), p[i, 0] + n[i, 0] * (h[i, j] + g)) for g in (0, thick) for i in range(rows) for j in range(k)]
        quads = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(rows - 1) for j in range(k - 1)]
        edge = list(range(k)) + [i * k + k - 1 for i in range(1, rows)] + [(rows - 1) * k + j for j in range(k - 2, -1, -1)] + [i * k for i in range(rows - 2, 0, -1)]
        c = rows * k
        o = m.add('s', v, quads + [tuple(q + c for q in f[::-1]) for f in quads] + [(a, b, b + c, a + c) for a, b in zip(edge, edge[1:] + edge[:1])], mat)
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
        return o


def track(r, hub_z, front, rear, low_front, low_rear, tray=None):
    """Points z, y, t. t is the angle around the hub in degrees from the front, and goes on below `front` and `rear` at 10 a unit of length."""
    a = np.radians(np.linspace(front, rear, int((rear - front) / 1.1)))
    arc = [(hub_z + r * math.cos(g), HUB + r * math.sin(g), math.degrees(g)) for g in a]
    (z0, y0, _), (z1, y1, _) = arc[0], arc[-1]
    lead = [(z0, y, front - 10 * (y0 - y)) for y in np.linspace(low_front, y0, max(2, int((y0 - low_front) / .06)), endpoint=False)]
    tail = [(z1, y, rear + 10 * (y1 - y)) for y in np.linspace(y1, low_rear, max(2, int((y1 - low_rear) / .06)))[1:]]
    if tray:
        end = lead[0][2]
        lead = [(z, low_front, end - 10 * (z - z0)) for z in np.linspace(tray, z0 + .05, int((tray - z0) / .05))] + [(z0 + .012, low_front + .012, end - .3)] + lead[1:]
    return lead + arc + tail


# ---- the front liner. The floor under the corner of the bumper, the wall in front of the tire, the arch, and the wall behind the tire are one piece
R, LOW, TRAY, FRONT, REAR = 3.57, 1.69, 5.98, -8, 186
path = track(R, 0, FRONT, REAR, LOW, 1.74, TRAY)
T = V([p[2] for p in path])
CREASE = FRONT - 10 * (HUB + R * math.sin(math.radians(FRONT)) - LOW)                 # where the floor meets the wall
ZW = R * math.cos(math.radians(FRONT))
place = lambda z: CREASE - 10 * (z - ZW)                                           # t of a spot on the floor
inner = np.interp(T, [place(TRAY), place(5.75), place(4.5), place(4.42), place(4.2), place(4.12), CREASE, FRONT, 24, 34, 50, 64, 74, 84, 100, 112, 124, 140, 172, 186, 200], [6.25, 5.72, 5.5, 5.45, 5.42, 5.42, 5.55, 5.72, 5.8, 5.95, 6.4, 6.75, 7.1, 7.16, 7.12, 6.8, 6.3, 6.0, 5.95, 6.0, 6.15])
outer = V([wide(max(y, 2.1), z, .25) for z, y, _ in path])
front_end = np.clip((TRAY - V([p[0] for p in path])) / .9, 0, 1)
outer = np.where(T < CREASE, np.minimum(outer - .05, 6.45 + 1.15 * np.sqrt(1 - (1 - front_end) ** 2) + .42 * (1 - step(V([p[0] for p in path]), 4.15, 4.5))), outer)
edge_x = lambda t: np.interp(t, T, outer)


def front_press(t, x):
    """The molded shapes: a pillow in front of the tire, a step and a flat field above it, a low rib along the top, and behind the tire a deep field with two pockets for clips."""
    rim = edge_x(t) - x
    inside = step(rim, .2, .34)
    h = .05 - .13 * (1 - bump(t, -40, 30, 5) * bump(x, 6.3, 7.8, .45)) * step(t, -12, 2) * (1 - step(t, 30, 36)) * inside - .05 * step(t, 30, 36)
    h += .12 * bump(t, -40, -9, 6) * bump(x, 6.3, 7.8, .5)
    h -= .07 * bump(t, 32, 37, 2.5) * step(x, 5.95, 6.2) * inside
    h -= .13 * bump(t, 41, 59, 1.6) * bump(x, 6.75, 7.65, .09)
    h -= .46 * bump(t, -14, 52, 9) * (1 - step(x - np.interp(t, T, inner), .02, .5)) ** 1.5      # its inner side turns back beside the tire
    h -= .09 * bump(t, 62, 65, 1.4) * inside                                         # where its two halves are joined
    h -= .05 * bump(t, 68, 114, 3) * bump(x, 7.46, 7.62, .1)
    h -= .04 * bump(t, 70, 116, 6) * (1 - step(x - np.interp(t, T, inner), .03, .16))       # the edge around the strut is turned down
    h -= .09 * bump(t, 92, 95, 1.4) * inside
    h -= .2 * bump(t, 116, 181, 3) * step(x, 5.98, 6.16) * inside
    h += .24 * bump(t, 127, 151, 2.4) * bump(x, 6.35, 7.55, .1)
    h += .16 * bump(t, 169, 178, 2) * bump(x, 6.5, 7.4, .1)
    for c in (119.5, 160):
        h += .22 * bump(t, c - 4, c + 4, 2.2) * bump(x, 6.74, 7.16, .12)
    floor = t < CREASE - 1
    z = ZW + (CREASE - t) / 10
    left = 6.1 + .38 * step(z, 4.6, 4.75)
    right = np.minimum(edge_x(t) - .3, 7.3)
    f = .09 * bump(z, 3.72, TRAY - .52, .1) * bump(x, left, right, .1)
    for c in (4.2, 4.75, 5.25):
        f -= .05 * bump(z, c - .05, c + .05, .05) * (1 - bump(x, left + .25, edge_x(t) - .6, .08)) * bump(x, left, right, .1)
    return np.where(floor, f, h)


liner = Sheet(path, inner, outer, front_press)
body = liner.solid(plastic)


def hole(s, t, x, r):
    p, n = s.at(t, x)
    return lathe(p - n * .3, n, [(0, .001), (0, r), (.6, r), (.6, .001)], dark, 20)


for z, x, r in ((4.95, 6.85, .15), (4.72, 6.6, .07), (4.0, 6.6, .05)):                 # the drain holes of the floor
    cut(body, hole(liner, place(z), x, r))
pieces = [body, liner.solid(felt, 66, 114.5, 7.26, 7.86, THICK, .035)]                  # the felt pad on its upper side
# the small ear that reaches to the inside at the foot behind the tire
ear = [(6.3, 1.78), (6.3, 2.5), (5.98, 2.34), (5.7, 2.28), (5.42, 2.36), (5.24, 2.52), (5.14, 2.44), (5.2, 2.12), (5.42, 1.8)]
z_foot = path[-1][0] - .1
pieces.append(loft('e', [[(x, y, z_foot + w) for x, y in outline(ear, 2).points] for w in (-.045, -.01)], plastic))
pieces.append(block((5.5, 6.25), (1.93, 2.0), (z_foot - .02, z_foot + .05), plastic, .02))
# the steel strip that the mud strip is bolted to
pieces.append(loft('b', [[(x, y, ZW - .04 - w) for x, y in outline([(5.72, 1.86), (5.98, 1.86), (6.04, 1.89), (6.5, 1.89), (6.56, 1.83), (7.3, 1.83), (7.3, 1.97), (6.6, 1.97), (6.54, 2.01), (6.04, 2.01), (5.98, 2.0), (5.72, 2.0)], 1, .1).points] for w in (0, .025)], zinc))
both('wheel_liner', pieces)

# the mud strip below the crease: rubber, with a foot at each bolt and a bent outer end
strip = [(5.68, 1.5), (7.2, 1.5), (7.62, 1.42), (7.9, 1.44), (7.92, 1.56), (7.66, 1.66), (7.34, 1.94), (7.22, 1.99), (6.62, 1.99), (6.56, 1.9), (6.54, 1.76), (6.5, 1.76), (6.48, 1.86), (6.02, 1.86), (6.0, 1.76), (5.96, 1.76), (5.94, 1.96), (5.86, 2.03), (5.78, 2.03), (5.7, 1.96)]
strips = [loft('p', [[(x, y, ZW - .075 - w) for x, y in outline(strip, 1, .12).points] for w in (0, .04)], rubber), block((5.68, 7.25), (1.5, 1.54), (ZW - .2, ZW - .08), rubber, .012)]
strips += [loft('r', [[(x + w, y, z) for y, z in ((1.53, ZW - .1), (1.53, ZW - .19), (1.74, ZW - .1))] for w in (-.012, .012)], rubber) for x in (5.78, 5.94, 6.12, 6.27, 6.42, 6.66, 6.86, 7.06, 7.22)]
both('front_mud_strip', strips)


# ---- the fasteners. Heads are on the wheel's side
def push_clip(p, d, r=.1):
    """A push clip: a flat round head with its pin in the middle, and the split shaft behind it."""
    return [lathe(p, d, [(-.2, .001), (-.19, .03), (-.1, .048), (0, .042), (0, r), (.016, r), (.034, r * .8), (.034, r * .55), (.028, r * .5), (.028, .001)], clip_mat, 24)]


def screw(p, d, r=.058, long=.17):
    """A tapping screw with a hex head and a washer."""
    return [lathe(p, d, [(-long, .001), (-long + .03, .018), (-.01, .028), (0, r * 1.75), (.014, r * 1.75), (.022, r * 1.2), (.022, .001)], zinc, 24), lathe(p, d, [(.018, .001), (.018, r * 1.15), (.07, r * 1.15), (.08, r), (.08, .001)], zinc, 6)]


def on(s, t, x):
    p, n = s.at(t, x)
    return p, -n


rim = lambda t: edge_x(t) - .1
both('liner_corner_screw', screw(*on(liner, place(5.66), 6.4)))
both('liner_corner_clip', push_clip(*on(liner, CREASE - 3.5, edge_x(CREASE - 3.5) - .14), .115))
clips = [(place(4.15), 5.56), (49, 6.56), (21, 5.9), (56, rim(56)), (88, rim(88)), (147, rim(147)), (167.6, rim(167.6)), (119.5, 6.93), (160, 6.93)]
both('liner_clips', [q for t, x in clips for q in push_clip(*on(liner, t, x))])
p, d = on(liner, 23.7, rim(23.7))
both('liner_pin_clip', [lathe(p, d, [(.0, .001), (.0, .12), (.045, .12), (.055, .105), (.055, .001)], clip_mat, 4), lathe(p, d, [(.05, .001), (.05, .075), (.08, .07), (.085, .001)], clip_mat, 24)])
p, d = on(liner, T[-1] - 4, rim(T[-1] - 4))
both('liner_screws', screw(p, d) + screw((6.55, LOW - .03, z_foot + .1), (0, -1, 0)) + screw((5.27, 2.32, z_foot - .01), (0, 0, 1)) + [slab([(6.3, LOW, z_foot - .14), (6.3, LOW, z_foot + .2), (6.8, LOW, z_foot + .2), (6.8, LOW, z_foot - .14)][::-1], .03, plastic, .05, .004)])
both('mud_strip_bolts', [q for x, y in ((5.82, 1.94), (6.72, 1.91), (7.12, 1.91)) for q in screw((x, y, ZW - .115), (0, 0, -1), .066, .1)])

# ---- the body metal beside the front strut, from the frame rail up to the arch
t = np.radians(np.linspace(38, 156, 41))
top = [(3.62 * math.cos(a), HUB + 3.62 * math.sin(a)) for a in t]
apron = top + [(-3.25, 4.08), (-1.3, 4.08), (-1.1, 4.16), (1.5, 4.16), (1.75, 4.08), (2.84, 4.08)]
metal = [loft('a', [[(x, y, z) for z, y in apron] for x in (5.33, 5.37)], sheet, 30), block((5.35, 5.71), (5.74, 5.94), (-1.45, -1.05), sheet, .03), block((5.36, 5.42), (4.55, 4.68), (-3.1, 2.8), sheet, .03)]
metal += [pipe([(5.38, 4.68, z), (5.38, HUB + math.sqrt(3.5 ** 2 - z * z), z)], .045, sheet, 10) for z in (-2.3, 1.9)]
for o in metal[:1]:
    cut(o, upright(5.78, -.38, [(6.05, 1.06), (7.2, 1.06)], sheet, 48))
g = np.linspace(math.acos((5.36 - 5.78) / 1.07), 2 * math.pi - math.acos((5.36 - 5.78) / 1.07), 24)      # and has a round niche there, up to the tower
metal.append(loft('n', [[(5.78 + r * math.cos(a), y, -.38 + r * math.sin(a)) for r, y in ((1.05, 6.03), (1.09, 6.03), (1.09, 6.8), (1.05, 6.8))] for a in g], sheet, 30))
metal.append(loft('n', [[(5.78 + 1.07 * math.cos(a), y, -.38 + 1.07 * math.sin(a)) for a in g] for y in (6.03, 6.06)], sheet, 30))
both('front_wheel_house', metal)

# ---- the rear wheel housing: body metal with a sprayed coat. The inner half has pressed ribs, and the outer half is welded to it along a seam
AXLE, RR, WALL = -27, 3.55, 5.66
path = track(RR, AXLE, -22, 166, HUB - RR * math.sin(math.radians(22)) - .05, 3.9)[1:]
T = V([p[2] for p in path])
outer = V([wide(max(y, 2.1), z, .2) for z, y, _ in path])
outer = np.minimum(outer, np.interp(T, [146, 152], [9, 7.3]))                            # its outer side ends above the panel behind the tire


def rear_press(t, x):
    h = -.16 * (1 - step(x, WALL + .05, WALL + .38)) ** 2                            # round where it meets the inner wall
    h -= .035 * (bump(x, 7.32, 7.5, .05) + bump(x, 7.02, 7.14, .08) * (1 - step(t, 90, 106)))      # the seam, and a groove beside it
    for c in (28, 54, 76, 152):
        h -= .05 * bump(t, c - 3, c + 3, 3) * bump(x, WALL + .35, 6.9, .2)
    h -= .07 * bump(t, 131, 134, 1.5) * step(x, 6.1, 6.3)                            # the edge of the next panel
    h -= .08 * bump(t, 32, 44, 3) * bump(x, 7.25, 7.65, .1)                            # room for the crash sensor behind it
    return h - .03 * (1 - step(x, 7.4, 7.44))


house = Sheet(path, np.full(len(path), WALL), outer, rear_press, .11)
shell = house.solid(coat)
a = np.radians(np.linspace(-20, 184, 70))
side = [(AXLE + (RR + .02) * math.cos(g), HUB + (RR + .02) * math.sin(g)) for g in a]
gap = [(AXLE + 2.3 * math.cos(g), HUB + 2.3 * math.sin(g)) for g in np.radians(np.linspace(184, -20, 40))]
wall = loft('w', [[(x, y, z) for z, y in side + gap] for x in (WALL - .05, WALL)], coat, 30)
ribs = [pipe([(WALL, HUB + q * math.sin(g), AXLE + q * math.cos(g)) for q in (2.45, 3.3)], .05, coat, 10) for g in np.radians((30, 58, 82, 152))]
for o in (shell, wall):
    cut(o, upright(6.03, -28.2, [(5.4, .56), (7, .56)], dark))                        # the shock absorber and its tower, as in rear.py
    cut(o, block((5.4, 5.98), (2.2, 3.5), (-24.9, -23.2), dark, .05))                   # the front end of the axle beam
# behind the shock absorber: a flange that stands off the housing, painted metal without the coat, and a green plug in it
paint = house.solid(sheet, 122, 130.4, 6.15, 7.9, -.02, .02)
flange = []
for x in np.linspace(5.95, 7.9, 24):
    p, n = house.at(120.9 + 1.1 * step(x, 6.3, 7.2), x)
    along_ = np.cross((1, 0, 0), n)
    flange.append([p + n * .02 - along_ * .014, p - n * .15 - along_ * .014, p - n * .15 + along_ * .014, p + n * .02 + along_ * .014])
p, n = house.at(127, 6.6)
q = np.cross((1, 0, 0), n)
plug = loft('p', [[tuple(p - n * (.02 + h) + V((a * k, 0, 0)) + q * b * k) for a, b in ((-.06, -.09), (.06, -.09), (.06, .09), (-.06, .09))] for h, k in ((0, 1), (.045, 1), (.06, .85))], green)
both('rear_wheel_house', [shell, wall, *ribs, paint, loft('f', flange, sheet, 30), plug])

# the plate in front of the tire, below the housing: it has slots, and a foot under the sill
z = AXLE + 3.5
face = outline([(6.3, 1.74), (7.85, 1.7), (7.93, 1.86), (7.98, 2.86), (7.8, 3.04), (6.5, 3.04), (6.3, 2.9)], 2)
slots = [outline(q, 1).points for q in ([(6.75, 2.78), (7.35, 2.62), (7.35, 2.5), (6.75, 2.66)], [(6.75, 2.36), (7.35, 2.46), (7.35, 2.34), (6.75, 2.24)], [(7.5, 2.66), (7.6, 2.66), (7.6, 2.05), (7.5, 2.05)])]
plate = loft('p', [[(x, y, z + w) for x, y in face.points] for w in (0, .035)], plastic)
for q in slots:
    cut(plate, loft('q', [[(x, y, z + w) for x, y in q] for w in (-.2, .2)], dark))
both('rear_house_front_plate', [plate, slab([(6.7, 1.76, z), (6.7, 1.76, z + .62), (7.5, 1.76, z + .62), (7.5, 1.76, z)], .035, plastic, .06, .005), block((6.35, 7.9), (1.98, 2.03), (z - .05, z + .01), plastic, .02)])
both('rear_house_front_plate_clip', push_clip(V((7.2, 2.92, z)), V((0, 0, -1)), .11))
both('rear_house_front_plate_screw', screw(V((7.1, 1.725, z + .36)), V((0, -1, 0))))
# the panel behind the tire, along the edge of the bumper cover: broad below, with a horn at its outer side that two clips hold
path = [p for p in track(3.45, AXLE, 125, 162, HUB, 1.95) if p[2] > 124.9]
T = V([p[2] for p in path])
outer = V([wide(max(y, 2.1), z - .2 * (y < 4.4), .25) for z, y, _ in path])
inner = np.minimum(np.interp(T, [124, 141, 146, 151, 157, 200], [7.72, 7.66, 7.5, 6.9, 6.4, 6.35]), outer - .2)
panel = Sheet(path, inner, outer, lambda t, x: (.05 + .27 * step(t, 150, 168)) * step(x, 7.1, 7.85) - .03 * bump(x, 6.9, 7.1, .1) * step(t, 158, 166), .08)
both('rear_house_rear_plate', [panel.solid(plastic)])
both('rear_house_rear_clips', [q for t in (129.4, 138.7) for q in push_clip(*on(panel, t, float(np.interp(t, T, inner + outer)) / 2), .105)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
        if not o.name.endswith('_r'):
            print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=f'{out}/liners.glb', use_selection=True, export_yup=True, export_apply=True)
