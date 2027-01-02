# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds what is under the 2014 Prius Two from the front seats to the rear bumper: the floor with its covers and heat shields, the exhaust from the manifold to the muffler, and the high-voltage cable. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/chassis.py OUT_FOLDER

Then bake the shade of chassis.glb, compress it, and put it on the car, as README.md says. The shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from inside import CYLINDERS, MAINS
from shapes import block, bolt, curve, join, lathe, loft, outline, pipe, ribbed, rounded, slab, step

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array

sheet, dark, plastic = m.material('floor_paint', (.2, .225, .225), .1, .5), m.material('dark', (.018, .018, .02), 0, .85), m.material('cover_plastic', (.05, .05, .053), 0, .7)
foil, pipe_mat, barrel_mat = m.material('heat_shield', (.55, .55, .54), .6, .4), m.material('exhaust_pipe', (.33, .29, .25), .7, .38), m.material('exhaust_steel', (.45, .42, .38), .75, .32)
frame, steel, rubber = m.material('frame_black', (.035, .035, .038), .2, .45), m.material('steel', (.52, .52, .53), .5, .34), m.material('rubber', (.02, .02, .021), 0, .7)
orange, soot = m.material('high_voltage', (.72, .1, .008), 0, .5), m.material('black', (.022, .022, .024), 0, .42)
gray, seam_mat = m.material('cover_gray', (.3, .3, .29), 0, .6), m.material('weld', (.25, .19, .14), .6, .5)


def surface(xs, zs, height, mat, name='v', angle=40, edge=None):
    """A sheet over a grid, as high as height(x, z). Where that is not a number there is no sheet. With `edge`, an outline from shapes.py, it ends there."""
    X, Z = np.meshgrid(xs, zs, indexing='ij')
    if edge:
        far = edge(X, Z)
        near = far > 0
        for _ in range(3):                                                         # what is just outside moves onto the outline
            gx, gz = (edge(X + .01, Z) - edge(X - .01, Z)) / .02, (edge(X, Z + .01) - edge(X, Z - .01)) / .02
            d = np.where(near, edge(X, Z), 0)
            X, Z = X - gx * d, Z - gz * d
        keep = far <= 0
    Y, n = np.broadcast_to(height(X, Z), X.shape), len(zs)
    faces = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(xs) - 1) for j in range(n - 1) if not np.isnan(Y[i:i + 2, j:j + 2]).any() and (not edge or keep[i:i + 2, j:j + 2].any())]
    used = {k: i for i, k in enumerate(sorted({q for f in faces for q in f}))}
    o = m.add(name, [m.at(X.flat[k], Y.flat[k], Z.flat[k]) for k in used], [tuple(used[q] for q in f) for f in faces], mat)
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o


def grid(a, b, fine, edges, near=.05):
    """Places from a to b, `fine` apart, with two more beside each edge."""
    return np.unique(np.round(np.concatenate([np.linspace(a, b, int(abs(b - a) / fine) + 1), *[(e - near, e, e + near) for e in edges]]), 3).clip(min(a, b), max(a, b)))


inside = lambda v, a, b, k=.12: step(v, a - k, a) * (1 - step(v, b, b + k))          # 1 between a and b
head = lambda p, r=.13: join('n', [bolt(p, r, steel, (0, -1, 0))])

# ---- the floor: flat below the seats, a tunnel in the middle, higher over the fuel tank, the rear axle, and the muffler
TUNNEL = .98                                                                       # half of its width
HOLE = (3.67, -21.35)                                                              # the service hole above the fuel pump, as in fuel.py
RAIL = 2.42                                                                        # where the strong strips beside the tunnel end


DENTS = [(1.6, -24.75, 3.2, -24.75, .22, .07), (-1.3, -24.75, .1, -24.75, .22, .07), (4.98, -29.0, 4.98, -30.6, .2, .06), (-3.35, -25.6, -4.4, -25.6, .24, .07), (4.9, -32.0, 4.9, -32.0, .28, .05), (-2.9, -24.9, -2.9, -24.9, .26, .05)]


def floor(x, z):
    a = np.abs(x)
    y = 2.22 - .17 * inside(a, TUNNEL + .2, RAIL, .06) + .84 * (1 - step(a, TUNNEL - .2, TUNNEL + .12))
    y = y + (.05 * (np.cos(z * 2 * math.pi / 1.15) > .8) - .04 * inside(a, 2.1, RAIL, .04)) * inside(a, TUNNEL + .2, RAIL, .06)      # ribs across the strips, and their edges
    y = y + .03 * (np.cos(z * 2 * math.pi / 2.3) > .6) * inside(a, 2.7, 6.9)
    y = y + np.maximum(2.6 * step(z, -5.7, -4.05) ** 1.3 - .9 * step(z, -6.2, -5), 0) * (1 - inside(x, -5.6, -3.0, .15))      # up to the front wall
    y = y - .22 * inside(x, -5.6, -3.0, .15) * step(z, -7.1, -6.9)      # lower below the feet on the right
    y = y + 2.2 * inside(x, -5.6, -3.0, .15) * step(z, -4.9, -4.05) ** 1.6
    seat = 3.43 + .72 * inside(x, -5.5, 5.5, .3) * step(-z, 19.9, 20.3)
    y = y + (np.maximum(seat, y) - y) * step(-z, 19.3, 19.5) * (1 - step(a, 5.9, 6.1))
    rear = 4.65 + .4 * inside(x, -4.45, -2.62, .1) * step(-z, 26.5, 26.8)
    for x0, z0, x1, z1, r_, d_ in DENTS:                                           # pressed in, in long and in round shapes
        t = np.clip(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / max((x1 - x0) ** 2 + (z1 - z0) ** 2, 1e-9), 0, 1)
        rear = rear - d_ * (1 - step(np.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)), r_ - .1, r_ + .06))
    y = y + (rear - y) * step(-z, 23.75, 23.95)
    return np.where((z < -23.3) & (a > 5.63) | (x < -5.04) & (z < -30.45) | (np.hypot(x - HOLE[0], z - HOLE[1]) < .93), np.nan, y)


flat = lambda x0, x1, y0, y1, z0, z1, mat=dark, r=.06: block((x0, x1), (y0, y1), (z0, z1), mat, r)
xs = grid(-7.6, 7.6, .16, [s * e for s in (1, -1) for e in (TUNNEL - .15, TUNNEL, TUNNEL + .15, RAIL, 2.1, 5.62, 6)] + [-5.6, -3.0, -2.72, -2.62, -2.52, -4.45, -4.55, -4.35, -5.03])
zs = grid(-4.02, -32.9, .15, [-6.9, -19.3, -19.5, -23.3, -23.75, -23.95, -26.5, -26.8])
pan = [surface(xs, zs[zs >= -23.301], floor, sheet)]
# the hollow for the spare wheel: round in front, with straight sides that run back to the rear panel. Rings lead from the floor over its edge, down the wall, and to the middle
MID = V((.95, -29.55))
ARC = [(MID[0] + 3.2 * math.cos(t), MID[1] + 3.2 * math.sin(t)) for t in np.linspace(math.pi, 0, 97)]
CORNERS = [[(4.19, -32.0), (4.28, -32.82), (3.5, -32.84)], [(-1.6, -32.84), (-2.5, -32.82), (-2.3, -32.0)]]
turn_ = lambda a, b, c: [tuple((1 - t) ** 2 * V(a) + 2 * t * (1 - t) * V(b) + t * t * V(c)) for t in np.linspace(0, 1, 15)]
ring_ = V(ARC + turn_(*CORNERS[0]) + turn_(*CORNERS[1]))
way_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([ring_, ring_[:1]]), axis=0), axis=1))])
ring_ = np.stack([np.interp(np.linspace(0, way_[-1], 288, endpoint=False), way_, np.r_[ring_[:, k], ring_[0, k]]) for k in (0, 1)], 1)
tang = np.roll(ring_, -2, 0) - np.roll(ring_, 2, 0)
norm_ = np.stack([-tang[:, 1], tang[:, 0]], 1) / np.linalg.norm(tang, axis=1, keepdims=True)
norm_ *= np.sign(((ring_ - MID) * norm_).sum(1))[:, None]
lip_ = 1 - .55 * step(-ring_[:, 0], 1.7, 2.1) * step(-ring_[:, 1], 27, 28)             # the edge is narrower beside the muffler
WELL = outline(ring_ + norm_ * (.47 * lip_)[:, None], 0)
fine_x, fine_z = grid(-5.62, 5.62, .1, [-5.03, -4.55, -4.45, -4.35, -2.62, -2.52, -2.72]), grid(-23.3, -32.9, .1, [-23.75, -23.95, -26.5, -26.8])
pan += [surface(fine_x, fine_z, floor, sheet, edge=lambda x, z: -WELL(x, z))]
around = np.arctan2(ring_[:, 1] - MID[1], ring_[:, 0] - MID[0])
flute = step(np.cos(around * 16), .35, .9) * step(ring_[:, 1], -29.9, -29.2)          # upright ribs in the front half of the wall
rows = []
for off, y in ((.47, 4.65), (.34, 4.645), (.22, 4.615), (.12, 4.55), (.05, 4.45), (.015, 4.32), (0, 4.15), (-.01, 3.95), (-.025, 3.75), (-.04, 3.55), (-.07, 3.4), (-.13, 3.31), (-.22, 3.265), (-.32, 3.25)):
    p = ring_ + norm_ * (off * lip_ + .07 * flute * step(y, 3.38, 3.6) * (1 - step(y, 4.1, 4.5)))[:, None]
    p[:, 1] = np.maximum(p[:, 1], -32.9)
    rows.append([(a, y + (float(floor(V(a), V(b))) - 4.65) * float(step(V(off), .05, .45)), b) for a, b in p])
last = ring_ - norm_ * .32
far_ = np.linalg.norm(last - MID, axis=1)
for k in np.linspace(.95, .02, 34):
    near_ = float(step(V(k), .7, .95))                                             # round in the middle, and like the wall at the edge
    p = MID + (last - MID) / far_[:, None] * (k * (2.88 * (1 - near_) + far_ * near_))[:, None]
    r_ = np.hypot(*(p - MID).T)
    y = 3.25 - .13 * (1 - step(r_, 1.6, 2.1)) + .13 * (1 - step(r_, .3, .62)) + .045 * step(np.cos(around * 8), .5, .95) * inside(r_, 1.0, 2.5, .15)
    rows.append([(a, c, b) for (a, b), c in zip(p, y)])
w_ = len(ring_)
bowl_ = m.add('v', [m.at(*q) for r_ in rows for q in r_], [(i * w_ + j, i * w_ + (j + 1) % w_, (i + 1) * w_ + (j + 1) % w_, (i + 1) * w_ + j) for i in range(len(rows) - 1) for j in range(w_)] + [tuple((len(rows) - 1) * w_ + j for j in range(w_))], sheet)
with bpy.context.temp_override(active_object=bowl_, object=bowl_, selected_objects=[bowl_], selected_editable_objects=[bowl_]):
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
pan.append(bowl_)
pan += [flat(-7.6, -1.25, 3.35, 9.1, -4.1, -3.8), flat(1.25, 7.6, 3.35, 9.1, -4.1, -3.8), flat(-1.3, 1.3, 3.45, 9.1, -4.1, -3.8)]                      # the wall to the engine bay
pan += [flat(-7.6, -6.9, 2.3, 9.1, -4.1, -3.8), flat(6.9, 7.6, 2.3, 9.1, -4.1, -3.8)]
pan += [flat(-5.62, 5.62, 4.6, 6.9, -24.4, -23.9), flat(5.6, 7.2, 4.58, 4.65, -33.35, -30.68, sheet, .02), flat(-5.0, 5.48, 6.6, 6.77, -34, -32.85), flat(-5.0, 5.48, 3.7, 6.7, -33.0, -32.85)] + [flat(*sorted((s * 7.2, s * 7.8)), 1.95, 2.2, -22, -5) for s in (1, -1)]
for s in (1, -1):                                                                  # the boxes in front of the rear wheels that carry the axle
    pan += [flat(*sorted((s * 5.15, s * 6.95)), 1.9, 2.46, -23.4, -21.35, frame, .1)]
    pan += [lathe((s * x, 1.905, z), (0, -1, 0), [(0, .001), (0, .17), (.006, .17), (.012, .15), (.012, .001)], dark, 24) for x, z in ((5.6, -23.0), (6.35, -23.0), (6.0, -22.2))]
    pan += [lathe((s * x, 2.0, z), (0, -1, 0), [(0, .001), (0, .15), (.006, .15), (.01, .13), (.01, .001)], dark, 24) for x, z in ((2.24, -7.4), (2.24, -11.5), (2.24, -17.0))]
pan.append(lathe((HOLE[0], 4.15, HOLE[1]), (0, 1, 0), [(-.02, .9), (.012, .9), (.012, 1.2), (-.02, 1.2), (-.02, .9)], sheet, 72))      # the rim of the service hole
join('floor', pan)

# ---- plastic covers below the front and the rear seats
RIGHT = [(-5.75, 2.5), (-5.85, 3.7), (-6.1, 4.2), (-6.1, 6.2), (-6.9, 6.35), (-7.3, 6.0), (-8.5, 5.9), (-9.5, 6.45), (-10.4, 6.9), (-17.6, 6.9), (-18.6, 6.1), (-18.9, 5.5), (-19.1, 4.2), (-19.1, 2.5)]      # along the car, and outward
WAVES = [[(-18.3, 5.6), (-17.0, 6.35), (-15.4, 6.65), (-12.8, 6.7)], [(-18.5, 4.85), (-17.0, 5.5), (-15.0, 5.5), (-12.9, 5.1), (-10.7, 4.6), (-9.5, 4.5)], [(-18.7, 3.6), (-17.9, 4.0), (-16.2, 4.3), (-14.5, 4.2), (-12.8, 3.8), (-11.7, 3.78), (-9.4, 3.4), (-6.3, 2.95)], [(-9.6, 6.05), (-8.5, 5.5), (-6.5, 5.05)]]
STUDS = [(-17.6, 5.5), (-11.8, 6.35), (-15.5, 3.8), (-11.9, 3.8), (-18.8, 3.75), (-6.5, 4.0), (-9.0, 5.2)]
for s, e in ((1, ''), (-1, '_r')):
    bits = [slab([(s * x, 1.9, z) for z, x in RIGHT][::s], .05, plastic, .18, .015)]
    for w in WAVES:
        bits.append(pipe([(s * x, 1.86, z) for z, x in curve([(a, b) for a, b in w], .3)], .075, plastic, 10))
    bits += [pipe([(s * 2.55, 1.855, z), (s * b, 1.855, z)], .022, plastic, 6) for z, b in ((-12.6, 6.85), (-15.0, 6.85), (-10.2, 6.6), (-8.0, 5.9), (-17.2, 6.8))]
    bits += [lathe((s * x, 1.86, z), (0, -1, 0), [(0, .24), (.025, .22), (.025, .13), (.018, .11), (.018, .001)], plastic, 28) for z, x in STUDS]
    bits += [lathe((s * x, 1.835, z), (0, -1, 0), [(0, .09), (.02, .08), (.03, .001)], soot, 16) for z, x in STUDS]
    bits += [pipe([(s * x, 1.88, z), (s * x, 2.26, z)], .07, soot, 10) for z, x in STUDS]
    if s < 0:
        bits.append(flat(-5.45, -4.05, 1.9, 2.35, -20.95, -19.3, plastic, .1))
    join('floor_cover' + e, bits)

# ---- heat shields: pressed sheet with small bumps
bumps = lambda x, z: .014 * np.sin(2 * math.pi * x / .17) * np.sin(2 * math.pi * z / .17)
edge = lambda z: np.interp(z, (-18.4, -15, -11.5, -10, -8, -4.2), (.86, .9, 1.0, 1.16, 1.05, 1.2)) + .04 * np.sin(z * 3)


def tunnel_shield(u, z):
    """Across the tunnel from -1 to 1: a place on an arch."""
    w, t = edge(z), u * 1.22
    side = np.clip(np.abs(t) - .8, 0, .42) / .42
    return np.sign(u) * (np.minimum(np.abs(t), .8) / .8 * .74 + side * (w - .74)), 2.96 - .16 * np.clip(np.abs(t) / .8, 0, 1) ** 4 - .86 * side ** .9


us, zz = np.linspace(-1, 1, 49), np.linspace(-4.15, -18.4, 300)
U, Z = np.meshgrid(us, zz, indexing='ij')
X, Y = tunnel_shield(U, Z)
n = len(zz)
shield = m.add('v', [m.at(x, y, z) for x, y, z in zip(X.ravel(), (Y - .02 + bumps(U * 1.4, Z)).ravel(), Z.ravel())], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(us) - 1) for j in range(n - 1) if not (X[i, j] > .8 and -8.25 < zz[j] < -6.25)], foil)      # its left edge is cut out beside the heat exchanger
tabs = [slab([(s * 1.0, 2.0, z + .3), (s * 1.5, 2.0, z + .1), (s * 1.5, 2.0, z - .1), (s * 1.0, 2.0, z - .3)][::s], .02, foil, .08, .005) for s in (1, -1) for z in (-10.4, -6.0, -16.6)] + [head((s * 1.38, 1.968, z), .1) for s in (1, -1) for z in (-10.4, -6.0, -16.6)]
join('tunnel_heat_shield', [shield] + tabs)
CRESCENT = outline([(-2.35, -4.0), (-1.9, -3.55), (-1.1, -3.1), (-.1, -2.9), (1.0, -3.0), (1.9, -3.4), (2.6, -4.1), (2.72, -4.75), (1.7, -4.95), (1.35, -4.35), (.9, -4.0), (-.3, -3.95), (-1.0, -4.1), (-1.4, -4.6), (-2.15, -4.7)], 2)
front = surface(np.linspace(-2.6, 2.9, 111), np.linspace(-2.8, -5.05, 47), lambda x, z: 1.98 + bumps(x, z) * .8 + .02 * np.exp(-(CRESCENT(x, z) / .05) ** 2), foil, edge=CRESCENT)
join('front_heat_shield', [front] + [head((x, 1.97, z), .085) for x, z in ((-2.0, -4.3), (-1.5, -3.6), (0, -3.15), (1.6, -3.6), (2.3, -4.35), (1.95, -4.7))])
MUFF = V((-3.66, 3.98, -27.55))                                                     # the front end of the muffler, and the line along its middle
LONG, WIDE = 3.75, .97
turns = np.radians(np.linspace(-12, 142, 54))
zm = np.linspace(-26.9, -31.15, 105)
r = lambda t: WIDE + .12 + .04 * np.abs(np.cos(t))
arch = m.add('v', [m.at(MUFF[0] + (r(t) + bumps(t * 1.05, z)) * math.cos(t), MUFF[1] - .03 + (r(t) + bumps(t * 1.05, z)) * math.sin(t) * .98, z) for t in turns for z in zm], [(i * 105 + j, i * 105 + j + 1, (i + 1) * 105 + j + 1, (i + 1) * 105 + j) for i in range(53) for j in range(104)], foil)
join('rear_heat_shield', [arch])

# ---- exhaust: the manifold on the cylinder head with a branch to the EGR cooler, the front pipe with the first catalytic converter, the second one, the heat exchanger for the coolant, the resonator, and the rear pipe with the muffler
PORTS, FACE = CYLINDERS, V((0, 6.75, .28))                                         # the exhaust ports in the rear face of the cylinder head, as in engine.py
MEET, WAY = V((-.1, 4.42, -1.08)), V((.42, -.86, -.25))                            # where the manifold ends, and which way the gas goes on
WAY /= np.linalg.norm(WAY)
GAS, COOLER = V((1.24, 5.43, .08)), V((0, -.68, -.73))                             # the flange of the EGR cooler, as in engine.py
SIDE, LIFT_ = V((1, 0, 0)), V((0, .73, -.68))
manifold = [loft('v', [[(x + .33 * math.cos(t), FACE[1] + .3 * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for z in (.285, .17)], pipe_mat, 30) for x in PORTS]
manifold += [block((a, b), (FACE[1] + y - .07, FACE[1] + y + .07), (.185, .27), pipe_mat, .03) for a, b in zip(PORTS, PORTS[1:]) for y in (-.16, .16)]
for i, x in enumerate(PORTS):
    u, v = ((-1, -1), (-1, 1), (1, 1), (1, -1))[i]
    manifold.append(pipe(curve([(x, 6.75, .25), (x, 6.74, -.05), (x + (-1.2 - x) * .18, 6.58, -.38), (x + (-1.0 - x) * .62, 6.15, -.66), (-.82 + .13 * u, 5.72, -.84 + .11 * v), (-.68 + .1 * u, 5.45, -.9 + .08 * v)], .08), .165, pipe_mat, 18))
manifold += [bolt((x, FACE[1] + y, .17), .085, steel, (0, 0, -1)) for x, y in ((-3.11, .0), (MAINS[1], .27), (MAINS[2], -.27), (MAINS[3], .27), (.33, .0))]
manifold += [lathe((-.72, 5.58, -.87), MEET - V((-.72, 5.58, -.87)), [(0, .001), (0, .31), (.3, .33), (.75, .31), (.95, .24), (1.12, .22), (1.12, .001)], barrel_mat, 40, angle=28), pipe([(-.35, 4.9, -.98), MEET], .21, pipe_mat, 24), lathe(MEET, WAY, [(-.1, .001), (-.1, .38), (-.02, .38), (-.02, .001)], pipe_mat, 6)]
rhomb = rounded([(-.5, 0), (-.2, -.3), (.2, -.3), (.5, 0), (.2, .3), (-.2, .3)], 2)
manifold += [loft('v', [[tuple(GAS + COOLER * d + SIDE * p + LIFT_ * q) for p, q in rhomb] for d in (0, .08)], pipe_mat, 30), pipe(curve([GAS + COOLER * .04, GAS + COOLER * .3, (1.12, 5.0, -.48), (.75, 4.82, -.78), (.2, 4.86, -.95), (-.3, 4.9, -.98)], .08), .14, pipe_mat, 18)]
manifold.append(lathe(V((-.72, 5.58, -.87)) + .35 * V((.466, -.871, -.158)) + .28 * V((.63, .45, -.61)), (.63, .45, -.61), [(0, .17), (.09, .15), (.1, .1), (.1, .001)], barrel_mat, 28))     # the thread for the air-fuel ratio sensor, as in ignition.py
join('exhaust_manifold', manifold)
CAN, FALL = V((.3, 3.72, -1.62)), V((0, -.47, -.883))                               # where the front catalytic converter begins, and how it slopes
FALL /= np.linalg.norm(FALL)
join('exhaust_pipe', [lathe(MEET, WAY, [(0, .001), (0, .38), (.08, .38), (.1, .25), (.2, .24), (.2, .001)], pipe_mat, 6), pipe(curve([MEET + WAY * .05, MEET + WAY * .3, CAN - FALL * .22, CAN + FALL * .05]), .22, pipe_mat, 24),
                      pipe(curve([CAN + FALL * 2.5, CAN + FALL * 2.72, (.285, 2.24, -4.38), (.27, 2.2, -4.7)]), .22, pipe_mat, 24)])
can = lambda profile, mat=barrel_mat: lathe(CAN, FALL, profile, mat, 56, angle=28)
OXYGEN, OUTWARD = CAN + FALL * 1.95, V((.94, -.3, -.12))                            # the oxygen sensor is screwed into its left side, as in ignition.py
OUTWARD /= np.linalg.norm(OUTWARD)
join('catalytic_converter_front', [can([(0, .001), (0, .23), (.07, .24), (.3, .39), (.42, .43), (1.5, .43), (1.56, .4), (2.05, .4), (2.2, .37), (2.5, .25), (2.56, .23), (2.56, .001)])] + [can([(a - .03, r - .01), (a - .012, r + .014), (a + .012, r + .014), (a + .03, r - .01)], seam_mat) for a, r in ((.38, .415), (1.53, .415))] +
     [lathe(OXYGEN + OUTWARD * .36, OUTWARD, [(0, .17), (.072, .15), (.082, .1), (.082, .001)], barrel_mat, 28)])
LINE = lambda z: V((float(np.interp(z, (-12.3, -4.4), (.1, .27))), 2.2, z))          # the middle of the three barrels
AIM = LINE(-12.3) - LINE(-4.4)
AIM /= np.linalg.norm(AIM)
barrel = lambda z, profile, mat=barrel_mat: lathe(LINE(z), AIM, profile, mat, 56, angle=28)
welds = lambda z, at: [barrel(z, [(a - .03, r - .01), (a - .012, r + .014), (a + .012, r + .014), (a + .03, r - .01)], seam_mat) for a, r in at]
join('catalytic_converter', [barrel(-4.45, [(0, .001), (0, .23), (.08, .24), (.2, .36), (.34, .47), (.5, .52), (.9, .535), (1.3, .535), (1.5, .52), (1.68, .47), (1.84, .4), (1.95, .4), (1.95, .001)])] + welds(-4.45, [(.44, .508), (1.56, .508)]) + [pipe([LINE(-5.4) + (.3, .4, 0), LINE(-5.4) + (.52, .66, 0)], .09, steel, 6)])
join('exhaust_heat_exchanger', [barrel(-6.36, [(0, .001), (0, .42), (.1, .47), (.22, .585), (.3, .6), (.62, .6), (.7, .625), (1.42, .625), (1.5, .6), (1.66, .6), (1.72, .5), (1.72, .001)])] + welds(-6.36, [(.28, .6), (1.6, .6)]))
join('exhaust_resonator', [barrel(-8.02, [(0, .001), (0, .58), (.05, .66), (.14, .69), (2.9, .69), (3.02, .67), (3.3, .5), (3.62, .33), (3.84, .25), (4.0, .22), (4.05, .22), (4.05, .001)])] + welds(-8.02, [(.16, .69), (1.3, .69), (2.95, .68)]) +
     [pipe([LINE(-12.0), LINE(-12.42)], .2, pipe_mat, 20), lathe(LINE(-12.42), AIM, [(-.05, .001), (-.05, .36), (.03, .36), (.03, .001)], pipe_mat, 6)])
TAIL = curve([(.1, 2.2, -12.5), (.08, 2.2, -14), (.02, 2.2, -17.4), (-.1, 2.19, -18.5), (-.47, 2.15, -19.22), (-1.25, 2.15, -19.72), (-2.0, 2.15, -20.2), (-2.8, 2.18, -20.7), (-3.65, 2.25, -21.3), (-4.25, 2.4, -21.9), (-4.4, 2.68, -22.45), (-4.15, 3.12, -22.95), (-3.7, 3.65, -23.55), (-3.5, 3.84, -24.3), (-3.6, 3.9, -26.2), (-3.66, 3.97, -27.0), (-3.66, 3.98, -27.6)], .1)
END = MUFF + V((0, 0, -LONG))
join('tail_pipe', [pipe(TAIL, .215, pipe_mat, 24), lathe((.1, 2.2, -12.5), (0, 0, -1), [(-.04, .001), (-.04, .36), (.04, .36), (.06, .26), (.16, .24), (.16, .001)], pipe_mat, 6)])
join('muffler', [lathe(MUFF, (0, 0, -1), [(0, .001), (0, .24), (.02, .5), (.1, .8), (.24, .93), (.32, .955), (.34, .985), (.42, .985), (.44, WIDE), (LONG - .44, WIDE), (LONG - .42, .985), (LONG - .34, .985), (LONG - .32, .955), (LONG - .24, .93), (LONG - .1, .8), (LONG - .02, .5), (LONG, .24), (LONG, .001)], barrel_mat, 72, angle=28),
                 pipe(curve([END + (0, -.35, .1), END + (0, -.36, -.15), END + (-.02, -.6, -.38), END + (-.02, -1.25, -.45)], .06), .19, pipe_mat, 24)] + [lathe(MUFF - (0, 0, .46), (0, 0, -1), [(-.03, WIDE - .01), (-.012, WIDE + .014), (.012, WIDE + .014), (.03, WIDE - .01)], seam_mat, 64)])
# the flanges at both ends of the front pipe are held by two bolts with springs each, and five rubber blocks carry it all
def spring(p, d):
    """A bolt through both flanges at p, along d, with a spring under its head."""
    p, d = V(p), V(d, float)
    u = np.cross(d, (1, 0, .3))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    return [pipe([p - d * .3, p + d * .28], .035, steel, 10), lathe(p + d * .28, d, [(0, .001), (0, .09), (.07, .09), (.07, .001)], steel, 6), pipe([p + d * (.05 + .23 * t / (8 * math.pi)) + (u * math.cos(t) + w * math.sin(t)) * .07 for t in np.linspace(0, 8 * math.pi, 80)], .012, steel, 6)]


across = np.cross(WAY, (0, .3, 1))
across /= np.linalg.norm(across)
join('exhaust_springs', [q for s in (1, -1) for q in spring((.1 + s * .3, 2.2, -12.44), (0, 0, 1)) + spring(MEET + across * s * .31 + WAY * .1, WAY)])
hang = []


def hanger(a, b, up):
    """A rod from the exhaust at a to b, in a rubber block that hangs from the floor at `up`."""
    a, b, up = V(a), V(b), V(up)
    hang.extend([pipe(curve([a, (a + b) / 2 + (0, -.08, 0), b, b + (0, 0, -.25)], .06), .05, pipe_mat, 10), loft('k', [[tuple(b + (x * k, y * k, z)) for x, y in ((-.16, -.12), (.16, -.12), (.14, .25), (.06, .32), (-.06, .32), (-.14, .25))] for z, k in ((-.16, .9), (-.13, 1), (.07, 1), (.1, .9))], rubber, 30), pipe([b + (0, .2, .13), b + (0, .2, -.3), up], .04, frame, 8)])


hanger(LINE(-9.6) + (-.66, 0, 0), (-1.3, 1.86, -9.15), (-1.5, 2.1, -9.5))
hanger(LINE(-9.6) + (.66, 0, 0), (1.62, 1.86, -9.15), (1.75, 2.1, -9.5))
hanger(LINE(-8.75) + (.6, -.2, 0), (1.5, 1.8, -8.6), (1.65, 2.1, -8.85))
hanger((-.05, 2.2, -18.3), (.45, 2.0, -18.55), (.55, 3.0, -18.7))
hanger(END + (.55, .3, .05), END + (1.15, .2, -.2), END + (1.3, .75, -.2))
join('exhaust_hangers', hang)

# ---- the brace across the tunnel, and the two that tie the subframe to the floor
half = [(-2.5, -12.72), (-1.9, -12.78), (-.9, -12.95), (.9, -12.95), (1.9, -12.78), (2.5, -12.72), (2.5, -13.58), (1.9, -13.52), (.9, -13.35), (-.9, -13.35), (-1.9, -13.52), (-2.5, -13.58)]
join('floor_brace', [slab([(x, 1.42 if abs(x) < 1 else 1.8 if abs(x) > 2 else 1.5, z) for x, z in half], .05, frame, .1, .015)] + [pipe(curve([(-2.3, 1.76, z), (-1.9, 1.74, z), (-.9, 1.4, z * .5 - 6.575), (.9, 1.4, z * .5 - 6.575), (1.9, 1.74, z), (2.3, 1.76, z)], .2), .035, frame, 8) for z in (-12.9, -13.4)] + [block((s * 2.3 - .2, s * 2.3 + .2), (1.78, 2.05), (-13.5, -12.8), frame, .04) for s in (1, -1)])
join('floor_brace_bolts', [head((s * 2.3, 1.75, z)) for s in (1, -1) for z in (-12.95, -13.35)])
ties = []
for s in (1, -1):
    for a, b, y, thick in (((2.15, -6.0), (3.05, -3.95), 2.0, .09), ((3.05, -3.95), (3.95, -4.35), 1.985, .06)):
        d = V((b[0] - a[0], b[1] - a[1])) / math.dist(a, b)
        w = V((-d[1], d[0]))
        ties.append(slab([(s * x, y, z) for x, z in [tuple(V(p) + d * k + w * h) for p, k, h in ((a, -.22, -.14), (a, .3, -.2), (b, -.3, -.2), (b, .22, -.14), (b, .22, .14), (b, -.3, .2), (a, .3, .2), (a, -.22, .14))]][::s], thick, frame, .1, .02))
    ties += [head((s * x, 1.91, z), .15) for x, z in ((2.15, -6.0), (3.05, -3.95), (3.95, -4.35))] + [block(tuple(sorted((s * 2.0, s * 2.3))), (1.98, 2.12), (-6.15, -5.85), frame, .03), block(tuple(sorted((s * 2.9, s * 3.6))), (1.97, 2.25), (-4.1, -3.65), frame, .04)]
join('subframe_braces', ties)


# ---- cover below the cargo area
COVER = outline([(-2.3, -25.5), (2.3, -25.5), (2.7, -25.9), (3.9, -26.0), (4.1, -26.6), (4.1, -31.3), (3.6, -31.85), (-2.1, -31.85), (-2.45, -31.3), (-2.45, -26.0)], 2, .1)


def low_cover(x, z):
    return 2.5 + .12 * step(-z, 30.3, 31.9) + .03 * (np.abs(z + 28.9) < .05) - .035 * inside(x, -1.9, 3.5) * (np.cos(z * 2 * math.pi / 1.6) > .55) * inside(z, -28.5, -25.9) + .1 * np.exp(-(COVER(x, z) / .1) ** 2)


rear = [surface(grid(-2.5, 4.15, .09, []), grid(-25.45, -31.9, .09, [-28.9]), low_cover, gray, edge=COVER)]
rear += [lathe((x, 2.515, z), (0, -1, 0), [(0, .12), (.045, .1), (.045, .001)], soot, 20) for x, z in ((-1.7, -25.85), (.8, -25.85), (2.9, -26.3), (-1.9, -28.6), (.8, -28.6), (3.6, -28.6), (-1.7, -31.3), (.8, -31.3), (3.4, -31.3))]
rear += [slab([(x - .5, 2.47, -26.5), (x + .35, 2.47, -26.42), (x + .35, 2.47, -26.58)], .07, gray, .03, .01) for x in (-.7, 1.9)]
rear += [pipe([(x, 2.53, z), (x, 3.1, z)], .07, soot, 10) for x, z in ((-1.9, -28.6), (.8, -28.6), (3.6, -28.6))]
join('rear_floor_cover', rear)
join('rear_jack_point', [lathe((0, 2.28, -25.29), (0, 1, 0), [(0, .001), (0, .1), (.03, .14), (.3, .17), (.9, .19), (.9, .001)], sheet, 20), loft('v', [[(x, y, -25.29 - q) for x in (-w, w) for y in ((3.0, 3.18) if x < 0 else (3.18, 3.0))] for q, w in ((0, .17), (.5, .24), (1.06, .36))], sheet), loft('v', [[(x, y, z) for x, z in ((-.36, -26.31), (.36, -26.31), (.36, -26.38), (-.36, -26.38))] for y in (3.0, 4.72)], sheet)])      # where a floor jack lifts the rear: a peg between the axle beam and the cover

# ---- high-voltage cable: from the inverter down behind the engine, above the right floor cover, and up to the battery behind the rear seat
line = [(.75, 4.5, .05), (.55, 4.35, -.35), (.25, 3.95, -.66), (-.15, 3.55, -.95), (-.45, 3.33, -1.5), (-.55, 3.27, -2.1), (-.62, 3.15, -2.7), (-.9, 2.9, -3.2), (-1.5, 2.55, -3.6), (-2.2, 2.25, -3.85), (-2.66, 2.1, -4.2), (-2.72, 2.1, -5), (-2.78, 2.09, -6.2), (-2.8, 2.05, -9), (-2.8, 2.05, -13), (-2.8, 2.05, -17), (-2.8, 2.05, -18.7), (-3.05, 2.1, -19.5), (-3.3, 2.6, -19.95), (-3.35, 3.0, -20.1), (-3.35, 3.9, -20.15)]
join('high_voltage_line', [ribbed(line, .085, orange, .07, .014, 14)] + [lathe(c, w, [(-.06, .085), (-.06, .115), (.06, .115), (.06, .085)], soot, 24) for c, w in (((-.15, 3.55, -.95), (-.5, -.5, -.6)), ((-.62, 3.15, -2.7), (-.2, -.35, -.9)), ((-2.8, 2.05, -9), (0, 0, -1)), ((-2.8, 2.05, -15), (0, 0, -1)))])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
        print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=f'{out}/chassis.glb', use_selection=True, export_yup=True, export_apply=True)
