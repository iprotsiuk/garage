"""Builds the outer body and the wheels of the 2023 Ram 1500 crew cab, 5'7" box. No scan yet: see README.md for what is an estimate.
Run from the repo's folder: python3 car-src/ram-1500-2023/build.py OUT_FOLDER [--pictures]
It writes body.glb and wheels.glb, and with --pictures front.png, rear.png and side.png."""
import functools

import shapes
from shapes import *  # noqa: F403
from mathutils import Vector
from mathutils.bvhtree import BVHTree

cut = functools.partial(shapes.cut, first='MANIFOLD')         # all solids here are closed, and the other solver fails on thin sheets

OUT = sys.argv[1]
FRONT = 9.98                                                 # front overhang: estimate, split by a side photo
REAR = FRONT - LENGTH


@functools.cache
def surface(skin, g):
    """The skin, `g` above itself, to look up where it is."""
    o = triangles(skin('tool', g, paint))
    tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])
    bpy.data.objects.remove(o)
    return tree


def lay(o, skin, axis, lo, hi, g, t, grid=0):
    """A flat piece laid on the skin: its front goes `g` above it, its back `t` behind that. A large piece is split along a grid first, so that it can bend."""
    out = Vector(at(*(float(axis == a) for a in 'xyz')))
    if grid:
        b = bmesh.new()
        b.from_mesh(o.data)
        for way in (Vector(at(*(float(a == c) for a in 'xyz'))) for c in 'xyz' if c != axis):
            along = [v.co @ way for v in b.verts]
            for k in np.arange(min(along) + grid / 2, max(along), grid):
                bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=way * float(k), plane_no=way)
        b.to_mesh(o.data)
        b.free()
    for v in triangles(o).data.vertices:
        far = v.co @ out
        v.co = surface(skin, g if far > (lo + hi) / 2 else g - t).ray_cast(v.co + out * (hi + 1 - far), -out)[0]
    return o


def badge(text, skin, place, w, h, stroke, axis, lo, hi, mat, g, t, gap=.25):
    """A word that follows the skin."""
    return lay(recolor(word(text, place, w, h, stroke, axis, lo, hi, gap, mat), mat), skin, axis, lo, hi, g, t)


# ---- the lower body: front end, doors and box in one skin. Heights behind the hood from the side photo; ahead of them see README.md
TOP = [(0, 14.0), (-3, 13.8), (-5, 13.7), (-8, 13.75), (-29.2, 13.75), (-29.6, 13.95), (REAR, 14.1)]
HALF = [(3, 10.05), (2, 10.06), (0, 10.03), (-3, 10.06), (-6, 10.1), (-15, 10.12), (-22, 10.145), (-28.5, 10.12), (-29.6, 10.0), (-33, 10.02), (-39, 10.02), (-42, 9.92), (-45.5, 9.72), (REAR, 9.55)]      # half the width: published in front, at the front seats, at its widest and at the rear axle
LOW = [(FRONT, 6.6), (5.4, 6.6), (4.6, 3.95), (-41.5, 3.95), (-42.5, 5), (REAR, 5)]      # the lower edge. The front bumper sits below it, the rear one in a cutout of the box
CREASE = [(FRONT, 7.6), (-4, 7.35), (-10, 6.85), (-18, 6.65), (-26, 6.95), (-31, 7.4), (REAR, 7.5)]                 # the line along the lower part of the doors
DEEP = [(FRONT, 0), (-4.6, 0), (-6.6, .15), (-43, .15), (-46, .08), (REAR, .08)]                                       # how far the panel steps in below it
BOX_END = REAR + .75
UP = .15                                                     # the measured truck stood on tires pressed flat by its weight, these are round
up = lambda points: [(a, y + UP) for a, y in points]
soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def plan(points, w):
    """A curve seen from above, from the side to the middle, with soft bends: (x, z), the way out, and the length along it."""
    P = np.array(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, s[-1], 600)
    P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]
    k = int(w / u[1])
    far = np.r_[2 * P[0] - P[k:0:-1], P, P[-2:-k - 2:-1] * (-1, 1)]      # straight on at the side, mirrored at the middle
    weight = np.hanning(2 * k + 3)[1:-1]
    P = np.c_[[np.convolve(far[:, i], weight / weight.sum(), 'valid') for i in (0, 1)]].T
    n = np.gradient(P, axis=0) @ np.array([[0, 1], [-1, 0]]) * (-1, -1)
    n = n / np.linalg.norm(n, axis=1)[:, None]
    n = n * np.sign(n[300, 1])
    return P, n, np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


# the nose from above. In front of the axle the skin is made of rings that end on this curve
NOSE, NOSE_N, NOSE_S = plan([(10.06, 2), (9.99, 3.3), (9.75, 4.65), (9.33, 5.8), (8.28, 7.15), (6.6, 8.45), (5.1, 9.14), (3.9, 9.42), (2, 9.63), (0, 9.7)], .9)
nose_z = lambda x: np.interp(np.abs(x), NOSE[::-1, 0], NOSE[::-1, 1])
# the hood: its highest line, then what is lower than that. All by z
DOME = [(9.7, 11.23), (9.58, 11.32), (9.45, 11.49), (9.35, 11.62), (9.2, 11.77), (9.04, 11.89), (8.62, 12.17), (8.11, 12.46), (7.53, 12.71), (7.11, 12.87), (6.52, 13.03), (5.81, 13.18), (4.8, 13.36), (3.46, 13.51), (2.12, 13.67), (.44, 13.84), (-1.45, 14.0), (-4, 14.05)]
SHUT = [(6.35, 11.38), (5.81, 11.52), (4.97, 11.68), (3.75, 11.82), (2.03, 12.0), (-.19, 12.16), (-2.58, 12.34), (-4, 12.6)]      # the gap to the fender
SHUT_X = [(8.9, 6.3), (6.5, 8.37), (4.07, 8.66), (1.55, 8.87), (-.97, 9.12), (-4, 9.18)]
RISE = {'in': [(9, 3.0), (6.8, 3.21), (2.9, 3.54), (-1, 3.84), (-2.3, 3.96)], 'out': [(9, 3.7), (6.6, 4.13), (2.8, 4.55), (-.55, 4.82), (-1.6, 4.93)], 'high': [(9.2, .05), (8, .16), (5, .27), (-2, .38)]}
RIDGE = [(9, 5.3), (6.5, 6.2), (3, 7.0), (-1, 7.6)]          # where the hood starts to fall off to the side
CHANNEL = [(9.4, .22), (2, .12), (-1.7, 0)]


def hood_top(x, z):
    """The height of the hood at x (an array) and z."""
    x = np.abs(np.asarray(x, float))
    def base(x):
        d = np.maximum(nose_z(x) - z, 0)                     # how far behind the front edge: near it the edge counts, further back the axle
        return np.interp(z + (NOSE[-1, 1] - nose_z(x)) * np.clip(1 - d / 5, 0, 1), *zip(*sorted(DOME))), d
    y, d = base(x)
    a, b, high, r, q = curve(z, RISE['in']), curve(z, RISE['out']), curve(z, RISE['high']), curve(z, RIDGE), curve(z, SHUT_X)
    y = y - curve(z, CHANNEL) * (1 - soft((x - .35) / .47)) - high * np.clip((x - a) / (b - a), 0, 1)
    k = soft((z - 5.5) / 1.5)
    fall = k * (.1 + .32 * soft(d / .6)) + (1 - k) * (base(np.array([q]))[0][0] - high - curve(z, SHUT))
    return y - fall * soft((x - r) / (q - r)) + UP


SIDE, OVER = 19, 44                                          # points up the side, and from there to the middle


def rear_ring(z, g):
    """Half a ring at the cab and the box."""
    w, top = smooth(z, HALF) + g, smooth(z, TOP, .35) + g
    w -= .45 * (1 - math.sqrt(1 - np.clip(1 - (z + g - BOX_END) / .7, 0, 1) ** 2))      # the corner beside the tailgate is round
    low = curve(z, LOW)
    hood = min(max((z + 5) / 3, 0), 1)                       # the hood falls off more to the sides than the box rail
    side = [(w - .75, low - g), (w - .3, low + .25), (w - .22, max(5.2, low + .4)), (w - .08, max(6.3, low + .6)), (w - .1, max(6.9, low + .8)), (w - .03, min(8.6, top - 2.9)), (w, min(10.1, top - 2.4)), (w - .06, min(10.9, top - 2.0)),
            (w - .23, min(11.6, top - 1.6)), (w - .38, min(12.4, top - 1.1)), (w - .52 - .15 * hood, top - .55 - .5 * hood), (w - .72 - .5 * hood, top - .22 - .3 * hood), (w - 1.1 - 1.2 * hood, top - .05 - .1 * hood), (w - 3.4, top + .02), (w * .3, top + .08 + .1 * hood), (.02, top + .08 + .1 * hood)]
    return up_the_side(np.array(side), z)


def up_the_side(P, z):
    """The same count of points for each ring: 9 below the crease, the step itself, 10 above it, then the top if there is one."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    c = float(np.interp(max(smooth(z, CREASE, 1.5), curve(z, LOW) + .75), P[:7, 1], s[:7]))
    u = np.r_[np.linspace(0, c - .05, 9), np.linspace(c + .05, s[7], 10)]
    if len(P) > 8:
        u = np.r_[u, np.linspace(s[7], s[-1], OVER + 1)[1:]]
    P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]
    for _ in range(2):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    P[:9, 0] -= smooth(z, DEEP) * np.linspace(.55, 1, 9)
    return P


def front_ring(x, z, nx, nz, g):
    """Half a ring at the hood, up to the point (x, z) of the nose's curve. nx, nz: the way out there. Returns points (x, y, z)."""
    low, edge = curve(z, LOW), min(curve(z, SHUT_X), x - .3 * nx - .001)
    top = float(hood_top(edge, z))
    h = curve(z, [(-2, 2.2), (2, 2.0), (4.5, 1.2), (6.9, .3)]) * nx + .001      # the fender rolls over from the gap to the side
    side = up_the_side(np.array([(-.75, low - g), (-.3, low + .25), (-.22, max(5.2, low + .4)), (-.08, max(6.3, low + .6)), (-.1, max(6.9, low + .8)), (-.02, 8.2), (0, min(9.4, top + g - h - .2)), (0, top + g - h)]), z)
    out, y = side[:, 0], side[:, 1]
    corner = soft((x - 7.3) / 1.8) * soft((z - 2.2) / 2)      # the panel under the lamp stands out at the corner. The grille leans the other way
    out = out + g + corner * .14 * soft((9.35 - y) / .7) - (1 - corner) * nz ** 2 * .29 * np.clip((11.2 - y) / 4, 0, 1)
    P = [(max(x + nx * q, .008), v, z + nz * q) for q, v in zip(out, y)]
    a, k = np.linspace(0, math.pi / 2, 9)[1:], float(soft((z - 5.5) / 2.5))      # near the front edge the hood moves in and out with it
    P += [(max(.008, edge + (x - edge) * math.cos(q) + nx * g * max(math.cos(q), k)), top + g - h * (1 - math.sin(q)), z + nz * g) for q in a]
    keys = [edge, curve(z, RIDGE), curve(z, RISE['out']), curve(z, RISE['in']), .82, .35, .02]
    keys = [min(k, edge * q) for k, q in zip(keys, (1, .82, .62, .48, .15, .06, .01))]
    xs = np.concatenate([np.linspace(p, q, n + 1)[1:] for p, q, n in zip(keys, keys[1:], (9, 6, 6, 8, 4, 3))])
    return np.array(P + [(max(.004, p + nx * g * k * p / edge), v + g, z + nz * g) for p, v in zip(xs, hood_top(xs, z))])


def skin_ring(z, g, i=None):
    if i is not None:
        P = front_ring(*NOSE[i], *NOSE_N[i], g)
    else:
        P, k = None, float(soft((-2 - z) / 2.8))
        if k < 1:
            P = front_ring(smooth(z, HALF), z, 1, 0, g)
        if k > 0:
            q = rear_ring(z, g)
            q = np.c_[q, np.full(len(q), z)]
            P = q if P is None else P * (1 - k) + q * k
    return [tuple(p) for p in P] + [(-x, y, z) for x, y, z in P[::-1]]


def lower(name='body', g=0, mat=paint, rear=BOX_END):
    zs = np.r_[rear - g + np.array([0, .04, .12, .24, .4, .58]), np.linspace(rear + .8, -5, 60), np.linspace(-4.6, 1.8, 26)] if rear < -5 else np.linspace(rear, 1.8, 6)
    steps = [int(np.argmin(abs(NOSE_S - s))) for s in np.linspace(0, NOSE_S[-1] - .012, 72)]
    return loft(name, [skin_ring(z, g) for z in zs] + [skin_ring(0, g, i) for i in steps], mat)


front_skin = functools.partial(lower, rear=1)                # the same, only ahead of the axle


wall = lambda z0, z1, y0, y1, x0, x1, mat=paint: prism([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], 'x', x0, x1, mat)
parts = {}


def panel(name, *pieces, twin=False):
    o = one(name, *pieces)
    parts[name] = o
    if twin:
        parts[name + '_r'] = both(o)[1]
    return o


# ---- the lower body as one block, hollowed out
body = triangles(lower())
ARCH, TOP_ARCH = 5.35, TIRE + .3
ARCH_F = up([(5.2, 2.5), (5.2, 3.67), (5.03, 4.34), (4.93, 4.93), (4.76, 5.44), (4.61, 5.98), (4.38, 6.62), (4.17, 6.95), (3.92, 7.42), (3.63, 7.84), (3.17, 8.4), (2.58, 8.78), (1.74, 9.07), (.86, 9.23), (0, 9.26), (-.82, 9.25), (-1.74, 9.12),
             (-2.58, 8.84), (-3.25, 8.32), (-3.67, 7.78), (-3.96, 7.35), (-4.36, 6.49), (-4.63, 5.7), (-4.91, 4.62), (-5.03, 3.9), (-5.1, 2.5)])      # the front wheel opening is flat on top
for z in (0, -BASE):
    for s in (1, -1):
        if not z:
            cut(body, prism(ARCH_F, 'x', *sorted((s * 6.6, s * 12))))
            continue
        cut(body, prism(circle(z, TOP_ARCH, ARCH, 72), 'x', *sorted((s * 6.6, s * 12))))
        cut(body, prism([(z - ARCH, 3), (z + ARCH, 3), (z + ARCH, TOP_ARCH), (z - ARCH, TOP_ARCH)], 'x', *sorted((s * 6.6, s * 12))))
# the box: open at the top, with wheel housings
hollow = prism([(-8.4, BOX_END + .6), (8.4, BOX_END + .6), (8.4, -30.1), (-8.4, -30.1)], 'y', 8.6, 16)
for s in (1, -1):
    cut(hollow, prism(circle(-BASE, TOP_ARCH, 5.65), 'x', *sorted((s * 6.45, s * 9))))
cut(body, hollow)
# hollow under the hood, behind the nose and from below, so that there is room for what sits inside
bay = cut(triangles(lower('tool', -.3, dark)), prism([(-4.2, 0), (9.45, 0), (9.45, 20), (-4.2, 20)], 'x', -9.2, 9.2), 'INTERSECT')
cut(body, bay)
for z0, z1, y, x in ((-4.2, 5.4, 8, 8.9), (5.3, 6.6, 8, 7.9), (6.5, 7.9, 8, 6.3), (-29.1, -4.3, 5.3, 8.9), (BOX_END + .5, -29.6, 8.2, 9.3)):
    cut(body, wall(z0, z1, 0, y, -x, x))
for z0, z1, y, x in ((7.4, 9.2, 6.7, 5.2), (-6.2, -4.0, 5.95, 5.4), (-29.9, -27.3, 6.1, 5.6), (BOX_END - 1, BOX_END + .7, 7.2, 5.2),   # room for the frame
                    (-24.0, -23.0, 6.3, 5.1), (-19.8, -4.0, 7.9, 1.9), (-11.0, -4.0, 8.25, 2.2), (-17.6, -12.8, 6.2, 3.4), (-29.2, -19.7, 6.3, .9)):   # its crossmember, the transmission tunnel, the transfer case, the rear driveshaft
    cut(body, wall(z0, z1, 0, y, -x, x))
cut(body, wall(3.4, 12, 0, 7.1, -12, 12))                     # the front bumper is here
# the cab: a floor with the tunnel on it, open above
FLOOR = 6.55
room = wall(-28.75, -4.55, FLOOR, 15, -8.75, 8.75)
for z0, z1, y, x in ((-11.4, -4, 8.55, 2.5), (-20.1, -4, 8.2, 2.2)):
    cut(room, wall(z0, z1, 5, y, -x, x))
cut(body, room)
bulkhead = panel('bulkhead', recolor(cut(wall(-4.35, -4.18, 5.72, 12.6, -7.2, 7.2, frame_black), wall(-5, -4, 5, 8.25, -2.2, 2.2, frame_black)), frame_black))
greenhouse = shell(cab, 0, .4, paint)

# ---- openings in the cab, then the glass
GLASS_F = [(-6.75, 13.95), (-8.05, 14.88), (-9.4, 15.75), (-10.7, 16.5), (-11.9, 17.05), (-13.1, 17.45), (-14.5, 17.7), (-16.1, 17.78), (-16.1, 13.95)]      # its front edge runs along the windshield, with the painted pillar between them
GLASS_R = [(-18.2, 13.95), (-18.2, 17.78), (-24.2, 17.75), (-25.2, 17.35), (-26, 14.6), (-25.4, 13.95)]
TRIM = round_off([(-6.2, 13.6), (-8, 15.06), (-9.33, 15.92), (-10.62, 16.67), (-11.85, 17.22), (-13.05, 17.62), (-14.5, 17.87), (-16.1, 17.95), (-24.25, 17.92), (-25.4, 17.45), (-26.2, 14.5), (-25.5, 13.6)], .5)      # a thin seal around the glass, and the pillar between the doors
SCREEN = round_off([(-8.2, 14.42), (8.2, 14.42), (6.7, 18.3), (-6.7, 18.3)], .5)
BACK = round_off([(-8.15, 14.4), (8.15, 14.4), (7.1, 17.95), (-7.1, 17.95)], .3)
cut(greenhouse, prism(inset(SCREEN, .2), 'z', -16, 0))
cut(greenhouse, prism(inset(BACK, .25), 'z', -31, -26))
panel('windshield', sheet(cab, SCREEN, 'z', -16, 0, glass, .05, .1))
panel('windshield_edge', cut(sheet(cab, SCREEN, 'z', -16, 0, black, .055, .02), prism(inset(SCREEN, .25), 'z', -16, 0)))
# the rear window: a pane on each side, and between them one that slides behind them in its own channels, pulled by a cable from each side
back = lambda outline, mat, g, t: sheet(cab, outline, 'z', -31, -26, mat, g, t)
rect_at = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
WAY = rect_at(-2.05, 2.05, 14.98, 17.32)
panel('glass_rear', cut(back(BACK, privacy, .05, .1), prism(WAY, 'z', -31, -26)))
panel('rear_window_frame', cut(back(BACK, black, .055, .015), prism(inset(BACK, .3), 'z', -31, -26)), cut(back(rect_at(-2.2, 2.2, 14.72, 17.5), black, .06, .12), prism(WAY, 'z', -31, -26)))
panel('rear_window_slider', back(rect_at(-2.16, 2.16, 14.84, 17.44), privacy, -.075, .05))
panel('rear_window_channels', *[back(rect_at(-w, w, y0, y1), black, -.135, .05) for w, y0, y1 in ((7.2, 14.72, 14.98), (6.5, 17.34, 17.52))])
blocks = [back(rect_at(min(s * 6.3, s * 6.62), max(s * 6.3, s * 6.62), 14.82, 15.0), black, -.19, .13) for s in (1, -1)]
middle = [sum((V(*(b.matrix_world @ v.co)) for v in b.data.vertices), V(0, 0, 0)) / len(b.data.vertices) for b in blocks]
panel('rear_window_screws', *[rod((p[0], 14.72, -p[1]), (p[0], 14.84, -p[1]), .05, steel, 12) for p in middle])
panel('rear_window_cables', *blocks, *[back(rect_at(min(s * 2.1, s * 6.3), max(s * 2.1, s * 6.3), 14.9, 14.93), steel, -.2, .03) for s in (1, -1)],
      *[back(ribbon([(s * 6.6, 14.91), (s * 7.0, 14.9), (s * 7.3, 14.76), (s * 7.4, 14.68)], .035), black, -.19, .06) for s in (1, -1)])


def side_door(name, outline, window):
    """A door: the outer panel, its frame around the window, the black trim and the glass."""
    gap = inset(outline, .06)
    low = recolor(cut(triangles(cut(triangles(lower('tool')), triangles(lower('tool', -.22)))), prism(gap, 'x', 8.88, 12), 'INTERSECT'), paint)
    # the inner sheet, so that a door has a body of its own
    inner = cut(wall(-30, -4, 5.4, 13.6, 8.78, 8.9), prism(inset(outline, .3), 'x', 6, 12), 'INTERSECT')
    cut(inner, prism(inset(round_off(DOOR_OPENING[name[5:]], .35, 3), .06), 'x', 8.7, 8.95))
    # below the plates at its ends, a floor from the inner sheet to the outer panel
    floor = cut(cut(prism(inset(outline, .24), 'x', 8.84, 12, paint), prism(inset(outline, .3), 'x', 8, 13, paint)), triangles(lower('tool', -.1)), 'INTERSECT')
    split = (outline[0][0] + outline[2][0]) / 2 if name == 'door_rear' else -12
    cut(floor, wall(split, 0, 6.32, 20, 6, 13))
    cut(floor, wall(-40, split, 7.52 if name == 'door_rear' else 6.32, 20, 6, 13))
    top = cut(cut(shell(cab, 0, .32, paint), prism(inset(outline, .075), 'x', 6, 12), 'INTERSECT'), wall(-60, 10, 0, 13.55, 0, 12))      # its edge lies just inside the edge of the trim
    hole = prism(round_off(window, .5), 'x', 6, 12)
    trim = cut(cut(sheet(cab, TRIM, 'x', 6, 12, black, .03, .3), prism(gap, 'x', 6, 12), 'INTERSECT'), prism(inset(round_off(window, .5), .02), 'x', 6, 12))
    panel(name, recolor(low, paint), recolor(inner, paint), recolor(floor, paint), recolor(cut(top, hole), paint), twin=True)
    panel(name + '_trim', trim, twin=True)


for s in (1, -1):
    for line in (DOOR_F, DOOR_R):
        cut(body, prism(line, 'x', *sorted((s * 8.7, s * 12))))
        cut(greenhouse, prism(line, 'x', *sorted((s * 6.2, s * 12))))
side_door('door_front', DOOR_F, GLASS_F)
side_door('door_rear', DOOR_R, GLASS_R)
panel('glass_door_front', sheet(cab, inset(round_off(GLASS_F, .5), -.12), 'x', 6, 12, glass, -.04, .1), twin=True)
panel('glass_door_rear', sheet(cab, inset(round_off(GLASS_R, .5), -.12), 'x', 6, 12, privacy, -.04, .1), twin=True)

# ---- the front end: hood, header, lamps, grille. Outlines measured on public photos and a factory drawing, see README.md
def spot(x=None, z=None):
    """How far along the nose's curve: at an x in front, or at a z on the side."""
    return float(np.interp(-x, -NOSE[:, 0], NOSE_S) if z is None else np.interp(z, NOSE[:, 1], NOSE_S))


def wrap(low, high, mat=dark, lo=-1.7, hi=.8):
    """A block that goes around the corner with the nose, from `lo` behind its curve to `hi` in front. low, high: its edges, as (length along the curve, y)."""
    low, high = sorted(low), sorted(high)
    s0, s1 = max(low[0][0], high[0][0]), min(low[-1][0], high[-1][0])
    ss = sorted({s0, s1, *np.linspace(s0, s1, 40), *(s for s, _ in low + high if s0 < s < s1)})
    ss = [s for i, s in enumerate(ss) if not i or s - ss[i - 1] > .004]
    rings = []
    for s in ss:
        i = min(int(np.searchsorted(NOSE_S, s)), len(NOSE_S) - 1)
        (x, z), (nx, nz) = NOSE[i], NOSE_N[i]
        y0 = np.interp(s, *zip(*low))
        y1 = max(np.interp(s, *zip(*high)), y0 + .004)
        rings.append([(x + nx * q, y, z + nz * q) for q, y in ((lo, y0), (hi, y0), (hi, y1), (lo, y1))])
    return loft('tool', rings, mat)


def around(low, high, mat, g, t):
    """A piece of the skin that goes around the corner."""
    return recolor(cut(shell(front_skin, g, t, mat), wrap(low, high, mat, g - t - .3), 'INTERSECT'), mat)


def outside(o, x):
    """Only what is further out than x."""
    mat = o.data.materials[0]
    return recolor(cut(o, prism([(-60, 0), (12, 0), (12, 25), (-60, 25)], 'x', x, 14, mat), 'INTERSECT'), mat)


def mirror(points):
    """The right half of an outline, given from the middle out and back to the middle, as a whole one."""
    return points + [(-x, y) for x, y in points[::-1] if x > .001]


# the hood from above: (x, z)
HOOD = [(0, 9.34), (1.36, 9.18), (3.04, 9.01), (4.3, 8.8), (5.56, 8.46), (6.52, 8.0), (7.36, 7.37), (8.28, 6.55), (8.37, 6.45), (8.66, 4.07), (8.87, 1.55), (9.12, -.97), (9.18, -2.6), (8.95, -3.4), (8.3, -3.95), (0, -3.95)]
over = lambda d, y0=10.6, mat=dark: prism(mirror(inset_half(HOOD, d)), 'y', y0, 18, mat)


def inset_half(points, d):
    """The half outline moved inward by d, still ending in the middle."""
    P = inset(mirror(points), d)
    return P[:len(points)]


hood = cut(shell(lower, 0, .28, paint), over(.05, mat=paint), 'INTERSECT')
frame = cut(shell(lower, -.3, .3, paint), over(.7, mat=paint), 'INTERSECT')
for s in (1, -1):
    cut(frame, prism(round_off([(s * x, z) for x, z in ((7.6, -2.9), (7.2, 5.4), (5.6, 7.2), (.4, 7.9), (.4, -2.9))], 1), 'y', 5, 18))
panel('hood', recolor(hood, paint), recolor(frame, paint))
hinge = [prism(round_off([(-3.9, 13.05), (-1.9, 13.0), (-1.9, 12.7), (-3.6, 12.45), (-4.05, 12.5)], .1), 'x', 7.45, 7.55, frame_black), rod((7.35, 12.75, -3.8), (7.7, 12.75, -3.8), .14, zinc)]
panel('hood_hinge', *hinge, twin=True)
panel('hood_latch', box((-.55, 11.1, 7.9), (.55, 11.5, 8.2), frame_black), tube('tool', [(-.25, 11.45, 8.05), (-.25, 11.75, 8.05), (.25, 11.75, 8.05), (.25, 11.45, 8.05)], .045, zinc))
cut(body, over(0))

# the header: a chrome strip in front of the hood that runs on over the lamps
HEADER = up([(0, 11.09), (2.26, 11.11), (5.04, 11.06), (5.31, 11.02), (5.6, 10.87), (5.81, 10.83), (6.08, 10.82), (6.59, 10.89), (7.27, 10.94), (8.26, 10.95), (8.95, 10.97), (8.75, 11.08), (8.3, 11.2), (8.3, 15), (0, 15)])
# the frame of the grille: its outside, the opening, and a bar like a C on each side with a slot in it
FRAME = up([(0, 10.96), (2.26, 10.98), (4.97, 10.93), (5.31, 10.9), (5.6, 10.81), (5.88, 10.78), (6.04, 10.36), (6.19, 9.81), (6.42, 9.22), (6.51, 8.9), (6.33, 8.75), (5.81, 8.13), (5.4, 7.47), (5.25, 7.41), (2.22, 7.41), (0, 7.41)])
OPEN = up([(0, 10.77), (4.96, 10.76), (5.12, 10.73), (5.27, 10.64), (5.41, 10.42), (5.53, 10.11), (5.6, 9.85), (5.68, 9.45), (5.66, 9.08), (5.55, 8.81), (5.35, 8.44), (5.17, 8.14), (4.96, 7.96), (4.75, 7.84), (4.53, 7.78), (0, 7.73)])
C_BAR = up([(5.72, 9.73), (2.89, 9.73), (2.67, 9.67), (2.56, 9.54), (2.53, 9.28), (2.64, 9.13), (2.88, 9.08), (5.72, 9.08)])
SLOT = up([(5.62, 9.61), (2.95, 9.58), (2.91, 9.49), (2.97, 9.3), (3.05, 9.28), (5.62, 9.28)])
header = cut(sheet(front_skin, mirror(HEADER), 'z', 6.2, 12, chrome, .03, .3), over(-.1, mat=chrome))
seam = [prism(ribbon([(s * 6.62, 10.9), (s * 6.5, 12.6)], .035), 'z', 6, 12, chrome) for s in (1, -1)]
for q in seam:
    cut(header, q)
cut(body, prism(inset(mirror(HEADER), -.05), 'z', 6.2, 12))
cut(body, prism(inset(mirror(FRAME), -.07), 'z', 6, 12))
cut(body, wall(6, 12, 10.9, 11.4, -5.5, 5.5))                 # nothing of the body shows between the header and the frame, or below the frame
cut(body, wall(6, 12, 6.5, 7.65, -5.45, 5.45))
rim = cut(sheet(front_skin, mirror(FRAME), 'z', 6, 12, chrome, .02, .5), prism(mirror(OPEN), 'z', 5, 13, chrome))
bead = cut(sheet(front_skin, inset(mirror(OPEN), -.14), 'z', 6, 12, chrome, .1, .3), prism(inset(mirror(OPEN), .015), 'z', 5, 13, chrome))      # its raised inner edge
arms = []
for s in (1, -1):
    side_ = lambda P: [(s * x, y) for x, y in P]
    arms.append(cut(sheet(front_skin, round_off(side_(C_BAR), .1), 'z', 6, 12, chrome, .1, .4), prism(round_off(side_(SLOT), .06), 'z', 5, 13, chrome)))
panel('grille_frame', recolor(header, chrome), recolor(rim, chrome), recolor(bead, chrome))
panel('grille_bars', *[recolor(q, chrome) for q in arms])


def mesh(outline, y0, y1, half, g, start=0, step=.35, wide=1.28):
    """Rows of flat tabs joined by thin webs, each row half a step on from the last, in front of a black plate."""
    out = [sheet(front_skin, inset(outline, -.25), 'z', 6, 12, dark, g - .3, .1)]
    for i, y in enumerate(np.arange(y0, y1, step)):
        up_, x = [], -half - wide + (i + start) % 2 * wide / 2
        while x < half + wide:
            up_ += [(x, .035), (x + .1, .115), (x + .54, .115), (x + .64, .035)]
            x += wide
        row = [(a, y + b) for a, b in up_] + [(a, y - b) for a, b in up_[::-1]]
        row = cut(prism(row, 'z', 6, 12, black), prism(outline, 'z', 5, 13, black), 'INTERSECT')
        out.append(recolor(cut(row, shell(front_skin, g, .22, black), 'INTERSECT'), black))
    return out


behind = [sheet(front_skin, [(-5.7, a), (5.7, a), (5.7, b), (-5.7, b)], 'z', 6, 12, dark, -.35, .05) for a, b in ((6.9, 7.75), (10.8, 11.3))]      # black behind the gaps above and below
panel('grille', *mesh(inset(mirror(OPEN), -.1), 7.9, 11.1, 5.9, -.3), *behind)
panel('grille_letters', badge('RAM', front_skin, lambda u, v: (u * 1.6, 9.44 + UP + v), .885, .52, .135, 'z', 6, 12, chrome, .16, .42, .13))

# LED headlights: a clear lens, behind it a black plate with two cups, the low beam outside and the high beam inside, and under them a strip of small LEDs on a bright plate
EYE_LOW = [(spot(6.08), 10.80), (spot(6.22), 10.24), (spot(6.39), 9.57), (spot(6.65), 8.92), (spot(7.24), 9.01), (spot(8.23), 9.15), (spot(9.05), 9.27), (spot(z=5.6), 9.3), (spot(z=5.2), 9.5), (spot(z=4.85), 9.88), (spot(z=4.6), 10.3), (spot(z=4.5), 10.6)]
EYE_TOP = [(spot(6.08), 10.82), (spot(6.56), 10.86), (spot(7.59), 10.92), (spot(8.49), 10.93), (spot(8.95), 10.93), (spot(z=5.4), 10.87), (spot(z=4.8), 10.82), (spot(z=4.55), 10.73), (spot(z=4.5), 10.62)]
eye = lambda d=0: (up([(s, y + d) for s, y in EYE_LOW]), up([(s, y - d) for s, y in EYE_TOP]))


def eye_in(d):
    """The outline of the lamp, d smaller all around."""
    s0, s1 = EYE_LOW[-1][0], EYE_LOW[0][0]
    return [[(min(max(s, s0 + d), s1 - d), y) for s, y in P] for P in eye(d)]


low, high = eye(-.07)                                        # the opening in the body reaches the one of the grille
for q in both(wrap([(s + .3 * (i < 4), y) for i, (s, y) in enumerate(low)], [(s + .3 * (i < 1), y) for i, (s, y) in enumerate(high)])):
    cut(body, q)
bowl = cut(around(*eye_in(.03), black, -.05, 1.25), wrap(*eye_in(.1), black, -1.2, 1.5))
LOWBEAM = up([(7.24, 10.64), (8.84, 10.66), (8.96, 10.4), (8.8, 9.88), (8.5, 9.8), (7.5, 9.82)])
HIGH = up([(6.38, 10.6), (7.12, 10.6), (7.32, 9.9), (6.66, 9.9)])
STRIP_TOP = [(6.62, 9.72), (7.2, 9.71), (7.6, 9.62), (8.0, 9.55), (8.5, 9.56), (8.92, 9.7)]
STRIP_LOW = [(9.0, 9.58), (8.7, 9.38), (8.3, 9.27), (7.9, 9.27), (7.5, 9.35), (7.2, 9.43), (6.7, 9.45)]
STRIP = up(STRIP_TOP + STRIP_LOW)
led = m.material('led', (.9, .92, .95), .1, .2)
below = lambda: prism(up([(5.5, 9.75), *STRIP_TOP, (9.1, 9.76), (10.5, 9.8), (10.5, 7), (5.5, 7)]), 'z', 2, 13, lamp)
plate, bright = cut(around(*eye_in(.1), black, -.3, .06), below()), cut(around(*eye_in(.1), lamp, -.3, .06), below(), 'INTERSECT')
for q in (LOWBEAM, HIGH):
    cut(plate, prism(round_off(q, .1), 'z', 3, 12, black))
cut(bright, prism(round_off(STRIP, .05), 'z', 3, 12, lamp))


def tray(outline, deep, mat):
    """The walls and the floor behind an opening of the plate."""
    walls = cut(prism(round_off(inset(outline, -.05), .12), 'z', 3, 12, mat), prism(round_off(outline, .12), 'z', 2, 13, mat))
    walls = cut(walls, shell(front_skin, -.32, deep, mat), 'INTERSECT')
    return [recolor(walls, mat), sheet(front_skin, inset(outline, -.05), 'z', 3, 12, mat, -.32 - deep, .05)]


def dish(c, d, r, deep, mat, n=20):
    """A reflector: a bowl with flat facets, open the way of `d`."""
    c, d = V(*c), V(*d) / np.linalg.norm(V(*d))
    a = np.cross(V(0, 1, 0), d)
    a = a / np.linalg.norm(a)
    b = np.cross(d, a)
    turn_ = lambda q, k: [tuple(c + d * k + (a * math.cos(p) + b * math.sin(p)) * q) for p in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    ks = np.linspace(.18, 1, 6)
    return loft('tool', [turn_(r * k, -deep * (1 - k * k)) for k in ks] + [turn_(r + .04, 0), turn_(r + .04, -deep * .3), turn_(r * .4, -deep - .06)], mat)


def bulb(c, d, r, mat=lamp):
    c, d = V(*c), V(*d) / np.linalg.norm(V(*d))
    return tube('tool', [c - d * .5, c, c + d * .1, c + d * .16], [r * .8, r, r * .8, r * .2], mat, sides=16, bend=False)


deep_at = lambda x, y, g: (x, y + UP, float(nose_z(x)) + g)
aim = V(.25, 0, .97)


def cup(outline, deep, x0, x1, y0, y1):
    """A cup of the headlight: ribbed on its floor, with the shelf at the top that holds the LEDs, which shine down and back into it."""
    out = tray(outline, deep, lamp)
    for y in np.arange(y0 + .06, y1 - .16, .09):              # the fine ribs across the reflector
        row = [(x0 + .02, y), (x1 - .02, y), (x1 - .02, y + .03), (x0 + .02, y + .03)]
        out.append(recolor(cut(sheet(front_skin, up(row), 'z', 3, 12, chrome, -.3 - deep, .03), prism(inset(outline, .03), 'z', 3, 12, chrome), 'INTERSECT'), chrome))
    x = (x0 + x1) / 2
    shelf = lambda lo, hi, wide, mat, front: box((x - wide, lo + UP, float(nose_z(x)) - deep - .3), (x + wide, hi + UP, float(nose_z(x)) + front), mat)
    return out + [shelf(y1 - .12, y1 - .03, .24, black, -.42)], shelf(y1 - .15, y1 - .12, .13, led, -.46)


(low_cup, low_led), (high_cup, high_led) = cup(LOWBEAM, .42, 7.3, 8.92, 9.82, 10.64), cup(HIGH, .36, 6.42, 7.3, 9.92, 10.6)
panel('headlight_housing', recolor(bowl, black), twin=True)
panel('headlight_reflector', recolor(plate, black), recolor(bright, lamp), *low_cup, *high_cup, *tray(STRIP, .14, lamp), twin=True)
panel('headlight_led_low', low_led, twin=True)
panel('headlight_led_high', high_led, twin=True)
line_of = lambda P, x: float(np.interp(x, *zip(*sorted(P))))
guide = [(x, line_of(STRIP_LOW, x) + .035) for x in np.linspace(6.74, 8.9, 24)]
panel('headlight_led_strip', sheet(front_skin, up(guide + [(x, y + .035) for x, y in guide[::-1]]), 'z', 3, 12, led, -.36, .06),
      *[bulb(deep_at(x, (line_of(STRIP_TOP, x) + line_of(STRIP_LOW, x)) / 2 + .03, -.42), aim, .055, led) for x in np.linspace(6.82, 8.78, 11)], twin=True)
panel('marker_light', around([(spot(9.12), 9.86 + UP), (spot(z=5.25), 9.9 + UP)], [(spot(9.12), 10.5 + UP), (spot(z=5.25), 10.5 + UP)], amber, -.2, .15), twin=True)
panel('headlight', around(*eye_in(.02), lens, .01, .05), twin=True)

shut = [(4.59, 9.67), (3.96, 9.18), (3.38, 8.77), (3.04, 8.4)]      # the gap from the lamp to the wheel opening
for s in (1, -1):
    cut(body, prism(ribbon(up(shut), .05), 'x', *sorted((s * 9, s * 12))))

deck = prism(round_off([(-6.7, 5.9), (6.7, 5.9), (5.9, 7.0), (4.3, 7.95), (-4.3, 7.95), (-5.9, 7.0)], .4), 'y', 11.02, 11.1, black)
cut(deck, prism(round_off([(-.75, 7.4), (.75, 7.4), (.75, 8.4), (-.75, 8.4)], .1), 'y', 10.5, 12.5, black))
pins = [V(x, 11.1, z) for x, z in ((-6.1, 6.2), (-5.3, 7.1), (-4.0, 7.65), (-1.5, 7.7), (1.5, 7.7), (4.0, 7.65), (5.3, 7.1), (6.1, 6.2), (-4.4, 6.1), (-1.5, 6.1), (1.5, 6.1), (4.4, 6.1))]
panel('closeout_panel', deck, [box((x - .04, 11.06, 6.3), (x + .04, 11.14, 7.2), black) for x in (-4.8, -3.0, 3.0, 4.8)], tube('tool', [(-5.6, 11.08, 6.7), (-3, 11.13, 6.75), (3, 11.13, 6.75), (5.6, 11.08, 6.7)], .06, black, sides=10))
panel('closeout_pins', *[[rod(p, p + V(0, .04, 0), .16, plug_grey, 20), rod(p + V(0, .03, 0), p + V(0, .06, 0), .09, black, 16)] for p in pins])

# fenders end at the door; what is left of the front goes with them
nose = cut(m.add('tool', [v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons], paint, False), wall(-5.64, 12, 0, 20, 0, 12), 'INTERSECT')
# the wheel arch has a lip
arch = lambda z: prism(circle(z, TOP_ARCH, ARCH + .3, 72), 'x', 6, 12)
def lip(z):
    o = cut(cut(shell(lower, .07, .3, paint), arch(z), 'INTERSECT'), prism(circle(z, TOP_ARCH, ARCH - .02, 72), 'x', 6, 12))
    return recolor(cut(o, wall(-60, 12, 0, 5.2, 6, 12)), paint)
flare = cut(cut(shell(lower, .06, .3, paint), prism(inset(ARCH_F, -.5), 'x', 6, 12), 'INTERSECT'), prism(inset(ARCH_F, .02), 'x', 5, 13))
cut(flare, wall(0, 12, 0, 7.12, 6, 12))
cut(flare, wall(-12, 1, 0, 5.2, 6, 12))
panel('fender', recolor(nose, paint), recolor(flare, paint), twin=True)
box_ = cut(m.add('tool', [v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons], paint, False), wall(-60, -29.3, 0, 20, -12, 12), 'INTERSECT')
for a in body.data.materials[1:]:
    box_.data.materials.append(a)
cut(body, wall(-5.7, 13, 0, 25, -13, 13))
cut(body, wall(-60, -29.2, 0, 25, -13, 13))

# ---- the cab: floor, sills and pillars in one, then the roof


def underneath(o):
    """What only shows from below is dark, not white."""
    o.data.materials.append(under)
    k = len(o.data.materials) - 1
    for p in o.data.polygons:
        x, y, z = p.center.x, p.center.z, -p.center.y
        if y < 8.6 and abs(x) < 8.95 and not (p.normal.y > .5 and z < BOX_END + .3 and y > 7):
            p.material_index = k
    return o


under = m.material('underbody', (.05, .05, .052), 0, .85)
# the door openings: a sill between the floor and the outside, the foot of the front pillar, the pillar between the doors and the frame around both
BOTH = DOOR_F[:6] + DOOR_R[1:-1] + DOOR_F[6:]
sills, frames = [], []
for s in (1, -1):
    flat = lambda z0, z1, y0, y1, x0, x1: wall(z0, z1, y0, y1, *sorted((s * x0, s * x1)))
    sills += [flat(-27.1, -5.75, 4.97, 5.04, 8.5, 8.96), flat(-27.1, -6, 5.03, 6.95, 8.69, 8.73), flat(-5.9, -5.72, 5.0, 7.02, 8.69, 9.45)]
    ring = cut(prism(inset(BOTH, -.07), 'x', *sorted((s * 6, s * 12))), prism(inset(BOTH, .012), 'x', *sorted((s * 5, s * 13)), paint))
    frames += [cut(cut(shell(cab, -.12, .8, paint), ring, 'INTERSECT'), wall(-60, 10, 0, 13.6, -12, 12)),
               cut(shell(cab, -.37, .3, paint), flat(-17.45, -16.75, 13.05, 18.45, 6, 12), 'INTERSECT')]
# a black seal on the pillar behind the gap between the doors
seals = [cut(cut(cut(shell(cab, -.33, .06, black), wall(-18.5, -15.5, 13.6, 18.4, *sorted((s * 6, s * 12))), 'INTERSECT'), prism(inset(DOOR_F, .16), 'x', -13, 13)), prism(inset(DOOR_R, .16), 'x', -13, 13)) for s in (1, -1)]
panel('body', underneath(body), *[recolor(o, paint) for o in sills])
panel('cab', greenhouse, *[recolor(o, paint) for o in frames], *[recolor(o, black) for o in seals])
# the cowl cover: a black grille from the hood up to the glass, with a wall down to the engine bay. The wiper drive is below it
COWL = [(-7.4, 13.6), (-5, 13.88), (0, 14.0), (5, 13.88), (7.4, 13.6), (8.05, 14.05), (7.95, 14.38), (-7.95, 14.38), (-8.05, 14.05)]
PIVOTS = {'driver': (V(6.6, 13.62, -4.92), .78), 'passenger': (V(-1.0, 13.66, -4.92), 1.03)}      # the same as in underhood.py, and how far along its shaft the head sits
unit = lambda v: V(*v) / np.linalg.norm(v)
LEAN = unit((0, .66, .75))
cowl = sheet(cab, COWL, 'z', -7, 0, black, .07, .07)
ribs = sheet(cab, inset(COWL, .12), 'z', -7, 0, black, .1, .05)
corners, faces = [], []
for x in np.arange(-7.3, 7.31, .15):
    if min(abs(x - p[0]) for p, _ in PIVOTS.values()) > .3:
        k = len(corners)
        corners += [at(x + dx, y, z) for dx in (-.03, .03) for y in (13, 15) for z in (-7, 0)]
        faces += [tuple(k + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
cut(ribs, m.add('tool', corners, faces, black), 'INTERSECT')
front = cut(prism([(-3.98, 13.3), (-3.98, 14.02), (-4.05, 14.02), (-4.05, 13.3)], 'x', -8.6, 8.6, black), prism([(-8.6, 13), (8.6, 13), (8.6, 13.3), (7.4, 13.62), (5, 13.9), (0, 14.02), (-5, 13.9), (-7.4, 13.62), (-8.6, 13.3)], 'z', -7, 0, black), 'INTERSECT')
for p, k in PIVOTS.values():
    cut(cowl, rod(p, p + LEAN * 1.6, .13, black, 24))
apron = sheet(cab, [(-8.4, 13.0), (8.4, 13.0), (8.4, 13.36), (7.4, 13.66), (5, 13.94), (0, 14.06), (-5, 13.94), (-7.4, 13.66), (-8.4, 13.36)], 'z', -7, 0, black, .035, .025)      # under the rear edge of the hood
panel('cowl', cowl, ribs, front, apron, *[tube('tool', [p + LEAN * (k - q) for q in (.2, .19, .1, .09)], [.13, .19, .19, .15], black, sides=22, bend=False) for p, k in PIVOTS.values()])

# ---- the wipers: a head on each pivot, the arm with its bent end, and a flat blade that follows the glass
OFF = unit((0, .86, .5))                                      # square to the glass
pane = BVHTree.FromPolygons([tuple(v.co) for v in parts['windshield'].data.vertices], [tuple(f.vertices) for f in parts['windshield'].data.polygons])


def on_glass(x, z, up=0):
    """The point of the windshield over x, z, and `up` above it."""
    return V(x, pane.ray_cast(Vector((x, -z, 30)), Vector((0, 0, -1)))[0].z, z) + OFF * up


def strip(path, outline, mat):
    """A bar along a path on the glass. outline: (across the glass, up from it)."""
    rings = []
    for i, q in enumerate(path):
        along = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        up = unit(OFF - along * along.dot(OFF))
        rings.append([tuple(q + np.cross(along, up) * w + up * h) for w, h in outline])
    return loft('tool', rings, mat)


wiper_rubber = m.material('wiper_rubber', (.012, .012, .013), 0, .85)
for name, (xa, za), (xb, zb) in (('driver', (5.2, -5.1), (-.35, -5.2)), ('passenger', (-2.3, -5.1), (-7.55, -5.8))):
    pivot, seat_ = PIVOTS[name]
    foot = [on_glass(xa + (xb - xa) * k, za + (zb - za) * k) for k in np.linspace(0, 1, 23)]
    joint = foot[11] + OFF * .2
    along = unit(foot[14] - foot[8])
    across = unit(np.cross(OFF, along))
    blade = [strip(foot, [(-.009, .012), (.009, .012), (.014, .05), (.035, .06), (.035, .085), (-.035, .085), (-.035, .06), (-.014, .05)], wiper_rubber),
             strip(foot[:11], [(-.06, .085), (.06, .085), (.05, .115), (.0, .2), (-.03, .2), (-.05, .12)], black), strip(foot[12:], [(-.06, .085), (.06, .085), (.05, .115), (.0, .2), (-.03, .2), (-.05, .12)], black),
             strip([foot[11] + along * k for k in (-.46, -.42, .42, .46)], [(-.085, .07), (.085, .07), (.085, .15), (.06, .19), (-.06, .19), (-.085, .15)], black)]
    blade += [strip([foot[i] - along * .045, foot[i] + along * .045], [(-.07, .07), (.07, .07), (.065, .15), (.0, .215), (-.045, .215), (-.065, .15)], black) for i in (0, 22)]
    blade += [strip([joint - along * .24, joint + along * .2], [(s * .07 - .012, -.03), (s * .07 + .012, -.03), (s * .07 + .012, .1), (s * .07 - .012, .1)], black) for s in (-1, 1)]      # the cheeks that hold the hook
    panel('wiper_blade_' + name, *blade)
    lid = prism([(-.3, 0), (.26, 0), (.12, .2), (-.12, .2)], 'x', -.115, .115, black)
    cut(lid, prism([(-.5, -.1), (.21, -.1), (.21, .02), (.09, .165), (-.5, .165)], 'x', -.095, .095, black))      # hollow, and open to the arm
    for v in lid.data.vertices:
        x, y, z = v.co.x, v.co.z, -v.co.y
        v.co = at(*(joint + across * x + OFF * (y - .02) + along * z))
    panel('wiper_cover_' + name, lid)
    # the head sits on the ribbed end of the pivot, the arm turns on it
    top = pivot + LEAN * seat_
    hinge = top + unit((-.66, .2, -.2)) * .78
    panel('wiper_head_' + name, tube('tool', [top - LEAN * .06, top - LEAN * .04, top + LEAN * .1, top + LEAN * .13], [.13, .15, .15, .12], black, sides=20, bend=False),
          tube('tool', [top + LEAN * .04, (top + hinge) / 2 + OFF * .06, hinge + OFF * .02], [.125, .12, .1], black, ry=[.09, .09, .085], sides=14))
    panel('wiper_nut_' + name, nut(top + LEAN * .13, LEAN, .085, .08, .05))
    panel('wiper_nut_cap_' + name, tube('tool', [top + LEAN * .1, top + LEAN * .24, top + LEAN * .29], [.125, .12, .08], black, sides=18, bend=False))
    grip = joint - along * .02 + OFF * .055
    knee = grip - along * .95 + across * (.3 if across[2] > 0 else -.3) + OFF * .1
    reach = hinge + (knee - hinge) * .6 + OFF * .07
    panel('wiper_arm_' + name, tube('tool', [hinge - unit(reach - hinge) * .12 + OFF * .03, hinge + OFF * .05, hinge + (reach - hinge) * .5 + OFF * .1, reach], [.11, .125, .1, .062], black, ry=[.06, .075, .07, .045], sides=12),
          rod(hinge - across * .13 + OFF * .03, hinge + across * .13 + OFF * .03, .04, black, 12),
          tube('tool', [reach - unit(knee - reach) * .1, reach + (knee - reach) * .5, knee, knee + (grip - along * .25 - knee) * .55, grip - along * .25, grip + along * .1], [.05, .045, .045, .045, .045, .045], black, ry=[.025] * 6, sides=10),
          tube('tool', [grip + along * .1, grip + along * .16 - OFF * .035, grip + along * .1 - OFF * .07, grip - along * .04 - OFF * .07], .04, black, ry=.018, sides=10))      # the hook
    lean = math.radians(75)
    print('WIPER', name, 'hinge', np.round(hinge, 3), 'axis', np.round(np.cross(along, OFF), 3), 'down when raised', np.round(-(along * math.cos(lean) + OFF * math.sin(lean)), 3), 'joint', np.round(joint, 2))

# ---- the box and what is on it
fuel = round_off([(-30.7, 9.8), (-30.7, 11.5), (-32.85, 11.5), (-32.85, 9.8)], .55)
door = sheet(lower, inset(fuel, .05), 'x', 6, 12, paint, 0, .2)
cut(box_, prism(fuel, 'x', 9.3, 12))
way = lambda mat: tube('tool', [(9.55, 11.05, -31.87), (9.13, 10.35, -31.7), (8.88, 9.4, -31.2), (8.7, 8.2, -30.72), (8.6, 7.7, -30.72)], .4, mat, sides=24)
cut(box_, way(paint))                                        # for the filler tube
panel('fuel_door', door, cut(box((8.9, 9.7, -33), (9.5, 11.6, -30.55), paint), way(paint)))
GATE = [(-8.05, 7.95), (8.05, 7.95), (8.05, 16), (-8.05, 16)]
gate = cut(m.add('tool', [v.co.copy() for v in box_.data.vertices], [tuple(f.vertices) for f in box_.data.polygons], paint, False), prism(inset(GATE, .05), 'z', BOX_END - 2, BOX_END + .62), 'INTERSECT')
cut(box_, prism(GATE, 'z', BOX_END - 2, BOX_END + .64))
cut(box_, wall(REAR - 1, REAR + 4.06, 3, 7.76, -12, 12))
cut(box_, wall(BOX_END - 2, BOX_END + 1.1, 7, 8.1, -8.05, 8.05))      # open below the tailgate
cut(gate, wall(BOX_END - 2, BOX_END + 1, 14.1, 16, -9, 9))
HANDLE = round_off([(-1.2, 12.36), (1.2, 12.36), (1.56, 13.5), (-1.56, 13.5)], .15)      # as the photos show: wider at the top, with the camera in the part that lifts
cut(gate, prism(HANDLE, 'z', BOX_END - 1, BOX_END + .25))
DIP = lambda x: 10.15 - .42 * soft((3.95 - abs(x)) / 1.4)      # the crease above the lower part, deeper in the middle


def gate_in(x, y):
    """How far the outside of the tailgate steps in at a place."""
    return .13 * soft((DIP(x) - y) / .4) - .07 * soft((8.85 - y) / .35) + .05 * math.exp(-((y - 13.25) / .3) ** 2) + .16 * max(0, (y - 13.92) / .18) ** 2 + .12 * max(0, (8.12 - y) / .17) ** 2


XS, YS = np.linspace(-8, 8, 81), np.r_[np.linspace(8, 8.2, 5), np.linspace(8.3, 13.8, 56), np.linspace(13.88, 14.1, 6)]
k = len(YS)
face_ = [at(x, y, BOX_END + gate_in(x, y)) for x in XS for y in YS]
back_ = [at(x, y, BOX_END + .3) for x in XS for y in YS]
quads = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(XS) - 1) for j in range(k - 1)]
edge_ = [j for j in range(k)] + [i * k + k - 1 for i in range(1, len(XS))] + [(len(XS) - 1) * k + j for j in range(k - 2, -1, -1)] + [i * k for i in range(len(XS) - 2, 0, -1)]
N = len(face_)
outer = m.add('tool', face_ + back_, quads + [tuple(N + q for q in f[::-1]) for f in quads] + [(a, b, N + b, N + a) for a, b in zip(edge_, edge_[1:] + edge_[:1])], paint)
cut(gate, wall(BOX_END - 2, BOX_END + .29, 7, 16, -9, 9))
cut(outer, prism(HANDLE, 'z', BOX_END - 1, BOX_END + .25))
# a cable on each side holds it when it is open. Closed, the cable hangs folded in a hollow of the gate's edge. It is drawn as two halves with a joint between them, and as long as from bolt to bolt with the gate open
HINGE, BOLT_BOX, BOLT_GATE = (8.2, -48.1), (11.45, BOX_END + .57), (11.45, BOX_END + .28)     # (height, z)
half = math.dist(BOLT_BOX, (HINGE[0] + BOLT_GATE[1] - HINGE[1], HINGE[1] - BOLT_GATE[0] + HINGE[0])) / 2
gap_ = np.subtract(BOLT_GATE, BOLT_BOX)
down = V(-abs(gap_[1]), gap_[0] * np.sign(gap_[1]), 0)[:2] / np.linalg.norm(gap_)
fold = np.add(BOLT_BOX, BOLT_GATE) / 2 + down * math.sqrt(half ** 2 - gap_ @ gap_ / 4)
for q in (gate, outer):
    for s in (1, -1):
        cut(q, box((min(s * 7.88, s * 8.1), fold[0] - .25, BOX_END + .12), (max(s * 7.88, s * 8.1), 11.75, BOX_END + .75), paint))
print('cable', half, BOLT_BOX, BOLT_GATE, fold)
for name, p, x_ in (('box', BOLT_BOX, 8.06), ('gate', BOLT_GATE, 7.87)):
    a_, b_ = V(7.955, *p), V(7.955, *fold)
    d_ = (b_ - a_) / np.linalg.norm(b_ - a_)
    panel(f'tailgate_cable_{name}', rod(a_, b_, .032, black, 10), rod(a_ + d_ * .12, a_ + d_ * .55, .052, plug_black, 12), rod((7.92, *p), (7.99, *p), .13, plug_black, 20), rod((x_, *p), (7.955, *p), .06, zinc, 14),
          rod((7.923, *fold), (7.987, *fold), .034, black, 10), twin=True)
panel('tailgate', recolor(gate, paint), outer, prism([(BOX_END - .02, 13.85), (BOX_END + .62, 13.85), (BOX_END + .62, 14.17), (BOX_END - .02, 14.15)], 'x', -8, 8, black))
bezel = prism(inset(HANDLE, .03), 'z', BOX_END - .02, BOX_END + .22, paint)
pocket = round_off([(-.86, 12.5), (.86, 12.5), (.97, 12.86), (-.97, 12.86)], .1)
cut(bezel, prism(pocket, 'z', BOX_END - .2, BOX_END + .15, black))
bar_ = round_off([(-1.08, 12.93), (1.08, 12.93), (1.1, 13.36), (-1.1, 13.36)], .05)
cut(bezel, prism(inset(bar_, -.02), 'z', BOX_END - .2, BOX_END + .1, black))
panel('tailgate_handle', bezel, prism([(BOX_END + .1, 12.95), (BOX_END - .05, 12.95), (BOX_END - .08, 13.14), (BOX_END - .11, 13.18), (BOX_END - .11, 13.27), (BOX_END - .05, 13.35), (BOX_END + .1, 13.35)], 'x', -1.08, 1.08, chrome),
      rod((0, 13.06, BOX_END + .05), (0, 13.06, BOX_END - .1), .1, plug_black, 24), rod((0, 13.06, BOX_END + .05), (0, 13.06, BOX_END - .115), .055, dark, 20))


def on_gate(cx, cy, k):
    """Turns a drawing of a badge as seen from behind, x to the right and y up, into the truck's x and y. k: the size of one unit of the drawing."""
    return lambda x, y: (cx - x * k, cy + y * k)


def flat(points, place, lo, hi, mat, r=0):
    """A piece of a badge between two heights above the tailgate."""
    pts = [place(*q) for q in points]
    return prism(round_off(pts, r) if r else pts, 'z', BOX_END - hi, BOX_END - lo, mat)


def ram_head(cx, cy, w):
    """The emblem: an eight-sided chrome plate with RAM in its top edge, and the head in facets in front of a dark, ribbed window."""
    put = on_gate(cx, cy, w)
    spot = lambda x, y: put(x - .5, .475 - .95 * y)            # x from the left, y from the top, both 0 to 1
    eight = lambda *half: [spot(.5 + s * a, b) for s in (1, -1) for a, b in half[::s]]
    solid = lambda pts, lo, hi, mat, r=.03: prism(round_off(pts, r), 'z', BOX_END - hi, BOX_END - lo, mat)
    window = eight((.3, .115), (.45, .27), (.45, .715), (.18, .95))
    plate = cut(solid(eight((.33, 0), (.5, .2), (.5, .715), (.2, 1)), -.04, .1, chrome), solid(window, -.1, .2, chrome))
    ribs = [flat([(-.44, .475 - .95 * y), (.44, .475 - .95 * y), (.44, .465 - .95 * y), (-.44, .465 - .95 * y)], put, 0, .035, black) for y in np.arange(.3, .71, .035)]
    name = word('RAM', lambda u, v: spot(.5 + u / w, .066 - v / w / .95), .165 * w, .068 * w, .02 * w, 'z', BOX_END - .105, BOX_END, .14, black)
    # half of the head: x from the middle, y from the top, how far it stands out. First the outline, then the ridge of the horn, the nose and the brow
    P = dict(n=(0, .3, .45), a=(.12, .18, .3), b=(.25, .145, .3), c=(.34, .18, .25), d=(.4, .28, .25), e=(.4, .67, .25), f=(.36, .73, .2), t=(.28, .74, .2), i=(.24, .705, .2), j=(.29, .64, .2), k=(.29, .43, .2), l=(.255, .39, .2), m=(.195, .49, .25),
             s=(.195, .64, .2), u=(.1, .8, .2), v=(.06, .93, .2), w=(0, .93, .2), r1=(.13, .28, .75), r2=(.24, .25, .85), r3=(.335, .33, .85), r4=(.345, .56, .75), r5=(.305, .69, .5), g=(0, .465, 1), h=(.065, .465, 1), o=(0, .85, .95), p=(.04, .85, .95), q=(.12, .6, .65))
    F = 'n a r1|a b r2 r1|b c r3 r2|c d r3|d e r4 r3|e f r5 r4|f t r5|t i r5|i j r4 r5|j k r3 r4|k l r2 r3|l m r1 r2|m h r1|n r1 h g|m q h|m s q|s u q|h q p|q u p|u v p|v w o p|g h p o'.split('|')
    verts, faces, index = [], [], {}
    for s in (1, -1):
        for f in F:
            ids = []
            for k in f.split():
                x, y, z = P[k]
                key = (k, s if x else 0)
                if key not in index:
                    index[key] = len(verts)
                    verts.append(at(*spot(.5 + s * x, y), BOX_END - .02 - .16 * z))
                ids.append(index[key])
            faces.append(tuple(ids[::s]))
    rim = [index[(k, 1 if P[k][0] else 0)] for k in 'nabcdefijklmsuvw'.replace('fi', 'fti')]
    rim += [index[(k, -1)] for k in 'vusmlkjitfedcba']
    back = len(verts)
    verts += [verts[i][:1] + (at(0, 0, BOX_END + .03)[1],) + verts[i][2:] for i in rim]
    n = len(rim)
    faces += [(rim[i], rim[(i + 1) % n], back + (i + 1) % n, back + i) for i in range(n)] + [tuple(range(back, back + n))]
    return [plate, solid(eight((.31, .1), (.46, .26), (.46, .72), (.19, .96)), -.03, .02, black), *ribs, name, facets(m.add('tool', verts, faces, chrome))]


def facets(o):
    """Every face on its own, so that the shading keeps each edge."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.split_edges(b, edges=b.edges)
    b.to_mesh(o.data)
    b.free()
    return o


def bighorn(cx, cy, w):
    """One strip: black slab letters with a chrome edge that follows them. The letters are 95 units high."""
    box_ = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # for each letter its width, how round it is, its pieces, then its holes. A number after a piece rounds it
    G = {'B': (155, 25, [(box_(0, 0, 70, 24),), (box_(0, 71, 70, 95),), (box_(18, 0, 60, 95),), (box_(45, 0, 155, 50), 20), (box_(45, 45, 150, 95), 20)], [box_(62, 20, 112, 38), box_(62, 57, 108, 75)]),
         'I': (85, 0, [(box_(0, 0, 85, 24),), (box_(0, 71, 85, 95),), (box_(20, 0, 65, 95),)], []),
         'G': (150, 30, [(box_(0, 0, 150, 95), 30), (box_(118, 0, 150, 40),)], [box_(48, 22, 104, 73), box_(100, 54, 160, 66)]),
         'H': (170, 0, [(box_(0, 0, 78, 22),), (box_(92, 0, 170, 22),), (box_(0, 73, 78, 95),), (box_(92, 73, 170, 95),), (box_(18, 0, 60, 95),), (box_(110, 0, 152, 95),), (box_(50, 38, 120, 58),)], []),
         'O': (150, 35, [(box_(0, 0, 150, 95), 35)], [box_(50, 22, 100, 73)]),
         'R': (170, 25, [(box_(0, 0, 78, 22),), (box_(0, 73, 70, 95),), (box_(18, 0, 60, 95),), (box_(45, 36, 152, 95), 25), ([(92, 45), (138, 45), (146, 20), (170, 20), (170, 0), (112, 0)],)], [box_(62, 56, 106, 75)]),
         'N': (170, 0, [(box_(0, 0, 72, 22),), (box_(0, 73, 62, 95),), (box_(98, 73, 170, 95),), (box_(20, 0, 52, 95),), (box_(118, 0, 150, 95),), ([(22, 95), (74, 95), (149, 0), (100, 0)],)], [])}
    total = sum(G[c][0] for c in 'BIGHORN') + 6 * 15
    k, x, edge, letters = w / (total + 28), -total / 2, [], []
    for c in 'BIGHORN':
        wide, r, pieces, holes = G[c]
        put = on_gate(cx, cy, k)
        spot = lambda q, x=x: put(q[0] + x, q[1] - 47.5)
        shape = lambda pts, lo, hi, mat, r=0: flat(pts, lambda *q: spot(q), lo, hi, mat, r * k)
        edge.append(shape(box_(-14, -14, wide + 14, 109), -.04, .05, chrome, r + 6))
        letter = fuse(*[shape(q[0], 0, .07, black, *q[1:]) for q in pieces])
        for q in holes:
            cut(letter, shape(q, -.1, .2, black))
        letters.append(letter)
        x += wide + 15
    return [recolor(fuse(*edge), chrome), *[recolor(q, black) for q in letters]]


def four_by_four(cx, cy, w):
    """4x4 in chrome, with no plate behind it."""
    put = on_gate(cx, cy, w / 1083)
    four = [(0, 42), (190, 139), (367, 142), (365, 74), (265, 72), (267, 120), (210, 118), (135, 46), (418, 52), (363, 17), (362, 0), (265, 0), (263, 16), (60, 16)]
    piece = lambda pts, dx, hi: flat([(x + dx - 541.5, y - 71) for x, y in pts], put, -.04, hi, chrome)
    return [piece(four, 0, .08), piece(four, 665, .08), piece([(398, 4), (460, 4), (700, 112), (630, 112)], 0, .06), piece([(400, 110), (475, 110), (695, 8), (630, 4)], 0, .08)]


panel('badge_ram_head', *ram_head(0, 11.1, 1.82))
for o in (panel('badge_big_horn', *bighorn(6.47, 9.37, 2.6)), panel('badge_4x4', *four_by_four(-6.49, 9.42, 2.35))):
    for v in o.data.vertices:                                 # they sit below the crease
        v.co.y -= .12
panel('box', underneath(box_))
panel('box_lip', lip(-BASE), twin=True)
liner_black = m.material('bedliner', (.02, .02, .021), 0, .95)


def bed(k, y0, y1, end):
    """The room inside the box, k smaller on each side."""
    o = prism([(-8.4 + k, end), (8.4 - k, end), (8.4 - k, -30.1 - k), (-8.4 + k, -30.1 - k)], 'y', y0, y1, liner_black)
    for s in (1, -1):
        cut(o, prism(circle(-BASE, TOP_ARCH, 5.65 + k), 'x', *sorted((s * (6.45 - k), s * 9)), liner_black))
    return o


# a drop-in liner: a tray that lies loose in the box and ends under the rail, with ribs on its floor and walls. The tailgate has a panel of its own, held by screws
tray_ = cut(bed(.06, 8.63, 13.86, BOX_END + .78), bed(.13, 8.71, 16, BOX_END - 1))
ribs = [box((x - .2, 8.7, BOX_END + .84), (x + .2, 8.82, -30.3), liner_black) for x in np.arange(-6.3, 6.4, .7)]
for s in (1, -1):                                             # the walls, not where the wheel housings are
    for z in np.arange(BOX_END + 1.5, -30.6, .8):
        if abs(z + BASE) > 6.1:
            ribs.append(box((min(s * 8.2, s * 8.29), 8.75, z - .22), (max(s * 8.2, s * 8.29), 13.6, z + .22), liner_black))
ribs += [box((x - .22, 8.75, -30.25), (x + .22, 13.6, -30.16), liner_black) for x in np.arange(-7.2, 7.3, .8)]
panel('bedliner', recolor(tray_, liner_black), *ribs)
gate = cut(prism(round_off([(-7.9, 8.8), (7.9, 8.8), (7.9, 13.7), (-7.9, 13.7)], .25), 'z', BOX_END + .61, BOX_END + .69, liner_black), prism(round_off([(-1.9, 11.9), (1.9, 11.9), (1.9, 13.3), (-1.9, 13.3)], .2), 'z', BOX_END + .5, BOX_END + .8, liner_black))
panel('bedliner_tailgate', gate, *[box((x - .24, 9.1, BOX_END + .68), (x + .24, 11.6, BOX_END + .75), liner_black) for x in np.arange(-7.2, 7.3, .8)],
      *[rod((x, y, BOX_END + .68), (x, y, BOX_END + .73), .09, steel, 14) for x in (-7.6, -2.6, 2.6, 7.6) for y in (8.95, 13.45)])
rail = round_off([(BOX_END + .3, 13.9), (-29.6, 13.8), (-29.6, 14.12), (BOX_END + .3, 14.24)], .1)
panel('box_rail_cap', prism(rail, 'x', 8.29, 9.25, black), twin=True)

# taillight: a red frame with a deeper red lens above and two clear windows below
E = BOX_END
TAIL = round_off([(E - .5, 13.1), (E + .95, 13.05), (E + 1.45, 12.2), (E + 2.0, 9.6), (E + 1.9, 9.45), (E - .5, 9.42)], .2)
STOP = round_off([(E - .5, 12.72), (E + .7, 12.7), (E + 1.08, 12.1), (E + 1.2, 11.68), (E - .5, 11.68)], .12)
WINDOWS = [round_off([(E - .5, 11.46), (E + 1.3, 11.46), (E + 1.42, 10.84), (E - .5, 10.84)], .1), round_off([(E - .5, 10.72), (E + 1.46, 10.72), (E + 1.62, 9.78), (E - .5, 9.78)], .1)]
deep_red = m.material('lens_deep_red', (.2, .004, .006), 0, .12)
for s in (1, -1):
    cut(box_, prism(inset(TAIL, -.05), 'x', *sorted((s * 8.09, s * 12))))
LAMP_BACK = inset(TAIL, .035)                                     # the grey housing stays inside the edge of the lens
housing = [outside(sheet(lower, LAMP_BACK, 'x', 5, 12, black, -.42, .1), 8.44), outside(cut(sheet(lower, LAMP_BACK, 'x', 5, 12, black, -.1, .36), prism(inset(LAMP_BACK, .07), 'x', 5, 13)), 8.42)]
grey = m.material('lamp_housing', (.34, .34, .35), 0, .6)
# LED: the back is closed and has one plug
housing += [box((8.46, 9.95, -47.62), (8.94, 12.6, -47.42), grey), *[box((8.46, y - .02, -47.44), (8.94, y + .02, -47.36), grey) for y in (10.2, 10.45, 11.2, 11.5, 11.8, 12.1, 12.4)], box((8.54, 10.58, -47.44), (8.86, 10.98, -47.24), black)]
panel('taillight_housing', *housing, twin=True)
panel('taillight_connector', box((8.58, 10.64, -47.3), (8.82, 10.92, -47.02), black), tube('tool', [(8.7, 10.7, -47.04), (8.68, 10.6, -46.94), (8.66, 10.3, -46.9)], .05, black, sides=8), twin=True)
panel('taillight_screws', *[[rod((8.05, y, -48.12), (8.45, y, -48.12), .03, steel, 10), rod((8.042, y, -48.12), (8.056, y, -48.12), .075, steel, 16)] for y in (12.2, 10.3)], twin=True)
panel('taillight_covers', *[tube('tool', [(8.056, y, -48.12), (8.02, y, -48.12), (8.012, y, -48.12)], [.115, .115, .09], black, sides=18, bend=False) for y in (12.45, 10.09)], twin=True)
lamp = outside(sheet(lower, TAIL, 'x', 5, 12, red, .06, .2), 8.12)
for w in WINDOWS + [inset(STOP, .05)]:
    cut(lamp, prism(w, 'x', 5, 12))
panel('taillight', lamp, outside(sheet(lower, inset(STOP, .06), 'x', 5, 12, deep_red, .03, .1), 8.14), twin=True)
glow = m.material('lens_glow', (.5, .012, .015), 0, .2)
panel('taillight_led', outside(sheet(lower, ribbon([(E - .5, 12.56), (E + .62, 12.54), (E + .93, 12.05), (E + 1.02, 11.83), (E - .5, 11.83)], .09), 'x', 5, 12, glow, .045, .06), 8.16), twin=True)    # the line of light around it
clear_ = []
for i, w in enumerate(WINDOWS):
    top, low_ = max(y for _, y in w), min(y for _, y in w)
    clear_ += [outside(sheet(lower, inset(w, .03), 'x', 5, 12, lens, .035, .05), 8.16), outside(sheet(lower, inset(w, .015), 'x', 5, 12, chrome, -.3, .08), 8.2)]
    clear_ += [outside(cut(sheet(lower, inset(w, .015), 'x', 5, 12, chrome, .02, .3), prism(inset(w, .07), 'x', 5, 13)), 8.2)]      # its bright rim
    clear_ += [outside(sheet(lower, [(z, low_ + .1), (z + .03, low_ + .1), (z + .03, low_ + (.5 if not i else .32)), (z, low_ + (.5 if not i else .32))], 'x', 5, 12, chrome, -.12, .2), 8.2) for z in np.arange(E + .15, E + 1.0, .11)]
panel('reverse_light', *clear_, twin=True)


# ---- bumpers
def bumper(mat, z_end, y0, y1, depth, half, wrap, sign, bow=.9, corner=1.1, lean=0):
    """A bar across the car that wraps around the corners. sign: 1 in front, -1 at the rear. lean: how far the lower edge sits back."""
    def outline(inset_):
        w, out = half - inset_, []
        edge = lambda x: bow * (abs(x) / half) ** 2.5 + inset_
        xs = np.linspace(0, w - corner, 16)
        out += [(x, edge(x)) for x in xs]
        z0 = edge(w - corner)
        out += [(w - corner + corner * math.sin(a), z0 + corner * (1 - math.cos(a))) for a in np.linspace(.15, math.pi / 2, 8)]
        out += [(w, z) for z in np.linspace(z0 + corner, bow + wrap, 5)[1:]]
        return out
    rings, e = [], min(.22, (y1 - y0) * .35)
    for y, k in ((y0, e), (y0 + e * .3, e * .3), (y0 + e, 0), ((y0 + y1) / 2, -.05), (y1 - e, 0), (y1 - e * .3, e * .3), (y1, e)):
        k += lean * max(0, 1 - (y - y0) / (.45 * (y1 - y0)))
        o, i = outline(k), outline(depth)
        n = len(o)
        full = o + i[::-1] + [(-x, z) for x, z in i][1:] + [(-x, z) for x, z in o[::-1]][:-1]
        rings.append([(x, y, z_end - sign * z) for x, z in full])
    return loft('tool', rings, mat)


# the front bumper follows its own curve from above. Its face, from the lower edge up: how far along, and how far behind the curve
BAR, BAR_N, BAR_S = plan([(10.12, 3.9), (10.05, 4.4), (9.88, 5.5), (9.6, 6.53), (9.06, 7.37), (7.76, 8.21), (6.3, 9.05), (5.34, 9.47), (4.3, 9.68), (3.04, 9.89), (0, 9.99)], .7)
FACE = [(0, .5), (.02, .32), (.07, .17), (.16, .1), (.3, .1), (.5, .13), (.6, .13), (.67, .04), (.74, 0), (.9, 0), (.96, .05), (.99, .15), (1, .3), (1.0, 1.2)]
BAR_TOP = up([(0, 7.24), (3.99, 7.28), (5.24, 7.27), (5.6, 7.17), (5.95, 7.03), (6.4, 6.97), (7.47, 6.98), (8.48, 6.88), (9.6, 6.82), (10.2, 6.85)])
BAR_LOW = up([(0, 4.2), (3.5, 4.17), (3.83, 4.1), (4.16, 3.96), (4.5, 3.85), (4.85, 3.81), (6.29, 3.78), (6.74, 3.76), (6.95, 3.83), (7.14, 3.93), (7.77, 4.05), (8.64, 3.9), (9.3, 3.9), (9.65, 4.0), (10.2, 4.0)])


def bar(g, t, mat):
    """The bumper's face, g in front of itself and t thick."""
    rings = []
    for s in np.r_[np.linspace(0, BAR_S[-1], 70), np.linspace(BAR_S[-1], 0, 70)[1:]]:
        i, way = min(int(np.searchsorted(BAR_S, s)), len(BAR_S) - 1), 1 if len(rings) < 70 else -1
        (x, z), (nx, nz) = BAR[i], BAR_N[i]
        y0, y1 = curve(x, BAR_LOW), curve(x, BAR_TOP)
        pts = [(q - g, y0 + (y1 - y0) * v) for v, q in FACE]
        back = [(q - g + t, y0 + (y1 - y0) * (.05 + .9 * v)) for v, q in FACE[:-1]] + [(1.2 - g, y1 - .1)]
        rings.append([(way * (x - nx * q), y, z - nz * q) for q, y in pts + back[::-1]])
    return loft('tool', rings, mat)


INTAKE = mirror(up([(0, 6.38), (2.21, 6.34), (4.66, 6.35), (5.11, 6.24), (5.33, 6.12), (5.39, 5.95), (5.4, 5.69), (5.33, 5.41), (5.22, 5.34), (2.2, 5.34), (0, 5.39)]))
INTAKE = round_off(INTAKE, .1)
FOG = round_off(up([(9.36, 6.23), (8.75, 6.12), (7.72, 6.25), (7.38, 6.24), (7.2, 6.14), (7.08, 5.92), (7.06, 5.65), (7.15, 5.42), (7.34, 5.24), (7.67, 5.21), (8.39, 5.13), (9.02, 5.12), (9.26, 5.23), (9.32, 5.73)]), .12)
HOOK = round_off(up([(6.43, 4.47), (6.36, 4.67), (6.21, 4.79), (5.92, 4.93), (5.58, 5.03), (5.08, 5.01), (4.5, 4.98), (4.27, 4.88), (4.18, 4.66), (4.22, 4.44), (4.38, 4.25), (4.61, 4.15), (4.91, 4.06), (5.33, 4.03), (5.93, 4.04), (6.18, 4.08), (6.34, 4.22)]), .12)
ways = lambda P: [[(s * x, y) for x, y in P] for s in (1, -1)]
o = bar(0, .22, chrome)
for q in [INTAKE] + ways(FOG) + ways(HOOK):
    cut(o, prism(q, 'z', 5, 12, chrome))
face = lambda name, g, mat: bar(g, .22, mat)


def lip_on(points, r, close=False):
    """A round lip on the bumper's face along an outline."""
    P = []
    for x, y in points:
        q = surface(face, 0).ray_cast(Vector(at(x, y, 12)), Vector(at(0, 0, -1)))[0]
        P.append(V(q.x, q.z, -q.y) + V(0, 0, -r * .25))
    return tube('tool', P + P[:2] * close, r, chrome, sides=12, bend=False)


hooks, fogs = ways(inset(HOOK, -.06)), ways([q for q in inset(FOG, -.07) if q[1] < 5.5 + UP and q[0] < 9.25])
rims = [lip_on(q, .075, True) for q in hooks]
lips = [lip_on(sorted(q), .085) for q in fogs]
for x in (.89, -.89):                                        # holes for the license plate
    for y in (4.37 + UP, 4.89 + UP):
        z = -surface(face, 0).ray_cast(Vector(at(x, y, 12)), Vector(at(0, 0, -1)))[0].y
        rims.append(rod((x, y, z - .1), (x, y, z + .006), .04, dark, 16))
opening = lambda: [prism(inset(ARCH_F, -.06), 'x', *sorted((s * 6, s * 12)), chrome) for s in (1, -1)]
for q in opening():
    cut(o, q)
panel('bumper_front', recolor(o, chrome), *rims, *lips)


def tabs(outline, y0, y1, x0, x1):
    """The same mesh as in the grille, behind an opening of the bumper."""
    out = [cut(bar(-.45, .1, dark), prism(inset(outline, -.05), 'z', 5, 12, dark), 'INTERSECT')]
    for i, y in enumerate(np.arange(y0, y1, .27)):
        row, x = [], x0 - 1 + i % 2 * .42
        while x < x1 + 1:
            row += [(x, .03), (x + .08, .09), (x + .34, .09), (x + .42, .03)]
            x += .84
        row = cut(prism([(a, y + b) for a, b in row] + [(a, y - b) for a, b in row[::-1]], 'z', 5, 12, black), prism(inset(outline, -.04), 'z', 4, 13, black), 'INTERSECT')
        out.append(recolor(cut(row, bar(-.2, .2, black), 'INTERSECT'), black))
    return out


HOOK_AT = lambda s: box((min(s * 4.62, s * 6.02), 4.44, 5), (max(s * 4.62, s * 6.02), 4.9, 12), dark)       # the way of the tow hook
panel('bumper_front_inlet', *tabs(INTAKE, 5.6, 6.5, -5.4, 5.4), *[recolor(cut(cut(bar(-.4, .08, black), prism(inset(w, -.05), 'z', 5, 12, black), 'INTERSECT'), HOOK_AT(1 if w[0][0] > 0 else -1)), black) for w in ways(HOOK)])
well = cut(bar(-.75, .1, black), prism(inset(FOG, -.05), 'z', 6.3, 12, black), 'INTERSECT')
sides = cut(cut(prism(inset(FOG, -.03), 'z', 6.2, 12, black), prism(inset(FOG, .06), 'z', 3, 13, black)), bar(.01, .85, black), 'INTERSECT')
panel('fog_light_bezel', recolor(well, black), recolor(sides, black), twin=True)
FOG_LENS = round_off(up([(9.12, 6.04), (8.74, 5.97), (7.72, 6.1), (7.38, 6.09), (7.24, 5.98), (7.22, 5.62), (7.32, 5.5), (9.02, 5.42), (9.12, 5.55)]), .1)
FOG_STRIP = up([(8.86, 5.84), (7.56, 5.93), (7.52, 5.8), (8.88, 5.7)])
panel('fog_light', recolor(cut(bar(-.62, .3, black), prism(FOG_LENS, 'z', 6.2, 12, black), 'INTERSECT'), black), recolor(cut(bar(-.31, .03, lens), prism(inset(FOG_LENS, .02), 'z', 6.2, 12, lens), 'INTERSECT'), lens), twin=True)
panel('fog_light_led', recolor(cut(bar(-.325, .03, led), prism(FOG_STRIP, 'z', 6.2, 12, led), 'INTERSECT'), led), twin=True)


def dam():
    """The black lower edge: it slopes back under the bumper."""
    rings, line = [], [(4.35, .5), (3.6, .85), (3.2, 1.25), (2.92, 2.1), (2.45, 2.25), (2.4, 2.35), (2.45, 2.45), (2.95, 2.3), (3.25, 1.45), (3.65, 1.05), (4.35, .7)]
    for s in np.r_[np.linspace(0, BAR_S[-1], 50), np.linspace(BAR_S[-1], 0, 50)[1:]]:
        i, way = min(int(np.searchsorted(BAR_S, s)), len(BAR_S) - 1), 1 if len(rings) < 50 else -1
        x, z = BAR[i]
        z = max(z, 5.27)                                     # it ends ahead of the tire
        rings.append([(way * x * (1 - .015 * q - .02), y, 5.27 + (z - 5.27) * (1 - q / 4.75)) for y, q in line])
    return loft('tool', rings, black)


panel('air_dam', dam())
PIPES = (5.72, 7.28)                                         # from where to where the lower bumper is open for a tailpipe: TIP in driveline.py
TOP_EDGE = [(0, 5.5), (2.8, 5.5), (2.95, 5.56), (3.35, 6.36), (3.55, 6.5), (3.9, 6.54), (7.7, 6.62), (8.15, 6.72), (8.5, 7.02), (8.8, 7.5), (9.0, 7.66), (9.2, 7.72)]      # the chrome's upper edge, from the middle outward
LOW_EDGE = [(0, 5.0), (3.2, 5.0), (3.5, 5.08), (3.95, 5.44), (4.2, 5.5), (9.2, 5.5)]      # the pipes come out below it
WIDE, BOW = 9.75, .4
around_ = lambda pts: [(-x, y) for x, y in pts[::-1]] + [p for p in pts if p[0] > 0]
face_z = lambda x: REAR + BOW * (abs(x) / WIDE) ** 2.5 + (.8 - math.sqrt(max(.64 - max(0, abs(x) - WIDE + .8) ** 2, 0)))
o = bumper(chrome, REAR, 5.0, 7.72, .3, WIDE, 3.2, -1, BOW, .8)
cut(o, prism(around_(TOP_EDGE) + [(9.2, 9), (-9.2, 9)], 'z', -51, -44, chrome))
cut(o, prism([(-12, 4), (12, 4), (12, 5.5)] + around_(LOW_EDGE)[::-1] + [(-12, 5.5)], 'z', -51, -44, chrome))
rim = tube('tool', [(x, y - .05, face_z(x) + .1) for x, y in around_([(x, y) for x, y in zip(np.r_[0:2.8:5j, 2.95:3.55:7j, 3.9:7.7:6j, 7.9:9.1:9j], np.interp(np.r_[0:2.8:5j, 2.95:3.55:7j, 3.9:7.7:6j, 7.9:9.1:9j], *zip(*TOP_EDGE)))])], .13, chrome, sides=14)
low = bumper(black, REAR + .1, 4.92, 5.52, .8, WIDE - .12, 3.1, -1, BOW, .8)
cut(low, wall(-51, -44, 4, 6, -3.75, 3.75, black))
steps = prism([(x, y - .12) for x, y in around_([p for p in TOP_EDGE if p[0] < 8.6])] + [(8.6, 5.8), (3.6, 5.8), (3.3, 5.15), (-3.3, 5.15), (-3.6, 5.8), (-8.6, 5.8)], 'z', REAR + .3, REAR + 1.7, black)
cut(steps, prism([(-2.6, 4.9), (2.6, 4.9), (2.6, 5.25), (-2.6, 5.25)], 'z', REAR + .2, REAR + 1.5, black))
upright = prism(round_off([(-8.75, 5.8), (-3.6, 5.8), (-3.3, 5.3), (3.3, 5.3), (3.6, 5.8), (8.75, 5.8), (8.75, 7.62), (-8.75, 7.62)], .1), 'z', REAR + 1.6, REAR + 1.85, black)
for s in (-1, 1):
    a, b = (s * x for x in PIPES)
    cut(low, prism(round_off([(a, 4), (b, 4), (b - s * .12, 5.6), (a + s * .12, 5.6)], .05), 'z', -51, -44, black))
cap = bumper(black, REAR + .04, 7.45, 7.73, 1.3, WIDE - .04, 3.3, -1, BOW, .8)      # closes the gap between the chrome and the box
cut(cap, wall(-51, -44, 7, 8, -8.75, 8.75, black))
ribs = [prism(round_off([(s * a, face_z(5.9) + z0), (s * b, face_z(5.9) + z0), (s * b, face_z(5.9) + z0 + .1), (s * a, face_z(5.9) + z0 + .1)], .03), 'y', 6.4, 6.52, black) for s in (1, -1) for a, b in ((3.95, 5.75), (5.95, 7.75)) for z0 in (.42, .62, .82, 1.02)]
recess = prism(round_off([(-2.72, 5.35), (2.72, 5.35), (2.78, 7.5), (-2.78, 7.5)], .25), 'z', REAR + 1.48, REAR + 1.62, black)
strip = both(prism([(REAR + 3.5, 4.95), (REAR + 4.0, 4.95), (REAR + 4.0, 7.5), (REAR + 3.5, 7.68)], 'x', 8.95, WIDE - .1, black))
panel('bumper_rear', recolor(o, chrome), rim)
panel('bumper_rear_lower', recolor(low, black), recolor(cap, black), *strip)
panel('bumper_rear_step', steps, upright, recess, *ribs, prism(round_off([(-1.6, REAR + .5), (1.6, REAR + .5), (1.6, REAR + 1.3), (-1.6, REAR + 1.3)], .06), 'y', 5.36, 5.41, m.material('step_plate', (.55, .56, .57), .8, .4)),
      *[prism([(s * 3.02, 5.86), (s * 3.22, 6.26), (s * 3.12, 6.3), (s * 2.92, 5.9)], 'z', REAR + .85, REAR + 1.3, lens) for s in (1, -1)])

# ---- badges, handles, mirrors, antenna, sills, flaps
def lettered(name, make, joined=False):
    """A badge on both sides. A mirrored word reads backwards, so the right one is written the other way around first. `make` gets the way the word runs along z."""
    o = one(name, *make(1))
    right = both(o)[1]
    bpy.data.objects.remove(o)
    if joined:                                                # both on one part, such as the hood
        return panel(name, *make(-1), right)
    parts[name + '_r'] = right
    panel(name, *make(-1))


def hood_badge(way):
    """A chrome plate with a black pocket: 1500 in it, HEMI eTORQUE below."""
    at_ = lambda a, b: (.5 - a, 12.5 + .04 * a + b)          # a: back from the front end of the plate, b: up from its lower edge
    edge = round_off([at_(*q) for q in ((0, .52), (0, .36), (.22, .02), (2.64, 0), (2.9, .1), (2.86, .24), (2.56, .7), (2.32, .78), (.26, .8))], .1)
    pocket = round_off([at_(*q) for q in ((.36, .5), (.46, .72), (2.42, .71), (2.62, .33), (.44, .28))], .07)
    line = lambda text, off, b, w, h, stroke, mat, g, t, gap: badge(text, lower, lambda u, v: at_(1.52 - way * (off + u), b + v), w, h, stroke, 'x', 5, 12, mat, g, t, gap)
    plate = lay(recolor(cut(prism(edge, 'x', 5, 12), prism(pocket, 'x', 4, 13)), chrome), lower, 'x', 5, 12, .12, .17, .15)
    return [plate, lay(prism(inset(pocket, -.03), 'x', 5, 12, black), lower, 'x', 5, 12, .04, .08, .15),
            line('1500', .05 * way, .505, .41, .31, .08, chrome, .12, .12, .15), line('HEMI', -.72, .15, .145, .16, .034, black, .15, .06, .24), line('eTORQUE', .41, .15, .145, .16, .034, blue, .15, .06, .24)]


lettered('badge_hood', hood_badge, joined=True)
lettered('badge_door', lambda way: [badge('RAM', lower, lambda u, v: (-8.1 + way * u, 7.62 + v), .62, .44, .12, 'x', 5, 12, black, .08, .16, .2)])
for name, z in (('handle_front', -14.9), ('handle_rear', -25.2)):
    w = curve(z, HALF) - .13                                 # the skin leans in at this height
    pocket = round_off([(z - 1.3, 11.65), (z + 1.3, 11.6), (z + 1.3, 12.3), (z - 1.3, 12.42)], .28)
    for q in ('door_front' if 'front' in name else 'door_rear', ('door_front' if 'front' in name else 'door_rear') + '_r'):
        k = -1 if q.endswith('_r') else 1
        cut(parts[q], prism(inset(pocket, .12), 'x', *sorted((k * (w - .3), k * 12))))
    panel(name + '_cup', sheet(lower, pocket, 'x', 9, 12, paint, -.2, .08), twin=True)
    panel(name, tube('tool', [(w - .28, 12.02, z + 1.12), (w + .02, 12.0, z + .95), (w + .1, 12.0, z), (w + .02, 12.02, z - .85), (w - .28, 12.02, z - 1.08)], .1, chrome, ry=.19, sides=14), twin=True)
rings = []
for t in np.linspace(0, 1, 19):                               # a rounded box on an arm
    arm = t < .22
    k = 1 if .3 < t < .82 else .95 if t < .9 else .88 if t < .97 else .74
    h, d = (.38, .3) if arm else (1.05 * k, .74 * k)
    x = 9.3 + 3.11 * t
    rings.append([(x, 14.75 + (0 if arm else .12) + h * math.copysign(abs(math.sin(a)) ** .45, math.sin(a)), -7.45 - (0 if arm else .55) - .35 * t + d * math.copysign(abs(math.cos(a)) ** (.55 if math.cos(a) > 0 else .2), math.cos(a))) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)])
panel('mirror', loft('tool', rings, black), prism(round_off([(-7.75, 13.2), (-6.75, 13.2), (-6.75, 14.1), (-7.7, 15.0)], .2), 'x', 9.0, 9.6, black), twin=True)
panel('mirror_glass', prism(round_off([(10.4, 14.05), (12.05, 14.05), (12.05, 15.75), (10.4, 15.75)], .2), 'z', -9.12, -8.9, chrome), twin=True)
panel('antenna', loft('tool', [[(w * math.cos(a), y, zc + d * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for w, d, y, zc in ((.34, 1.0, 19.1, -25.3), (.3, .95, 19.3, -25.35), (.16, .7, 19.5, -25.55), (.05, .3, 19.75, -25.95))], black))
lamp_ = lambda x0, x1, y0, y1, r, mat, g, t: sheet(cab, round_off([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r), 'z', -31, -26, mat, g, t)
panel('stop_light', lamp_(-2.2, 2.2, 17.98, 18.62, .22, black, .06, .15), lamp_(-1.03, 1.03, 18.06, 18.54, .06, red, .1, .08), *[lamp_(*sorted((s * 1.06, s * 2.0)), 18.06, 18.54, .14, chrome, .075, .05) for s in (1, -1)], *[lamp_(*sorted((s * 1.08, s * 1.98)), 18.08, 18.52, .13, lens, .1, .02) for s in (1, -1)])
panel('rocker', sheet(lower, [(-6.4, 3.5), (-28.9, 3.5), (-28.9, 4.35), (-6.4, 4.35)], 'x', 8, 12, black, .04, .2), twin=True)
panel('mud_flap_front', prism(round_off([(-4.9, 5.75), (-5.2, 4.4), (-5.6, 3.35), (-6.4, 3.35), (-6.45, 3.9), (-5.35, 4.3)], .12), 'x', 7.6, 9.75, black), twin=True)
panel('mud_flap_rear', prism(round_off([(-41.75, 6.3), (-42.0, 4.9), (-41.95, 3.95), (-42.4, 3.95), (-42.35, 5.0), (-42.0, 6.3)], .08), 'x', 7.6, 9.45, black), twin=True)
liner = lambda z, x, out: recolor(sweep([(ARCH - .08, x), (ARCH - .08, out), (ARCH + .02, out), (ARCH + .02, x)], TOP_ARCH, z, -8, 188, black, 36), black)


def front_liner():
    """The front one has an inner wall too, with a gap for the shock and the upper arm. How far in the wall sits: as close to the parts behind it as they allow."""
    section = [(5.27, 9.7), (5.27, 8.6), (5.27, 7.8), (5.23, 7.2), (5.12, 6.75), (4.9, 6.4), (4.55, 6.2), (4.0, 6.1), (3.3, 6.08), (2.4, 6.08), (1.4, 6.08)]
    angles = np.radians(np.linspace(-10, 184, 98))
    edge_ = np.array(inset(ARCH_F, .09))

    def room(a):
        """How far the opening in the fender lets the liner go in this direction."""
        d, far = np.array([math.cos(a), math.sin(a)]), 5.27
        for p, q in zip(edge_, np.roll(edge_, -1, axis=0)):
            p, q = p - (0, TOP_ARCH), q - (0, TOP_ARCH)
            det = d[0] * (p - q)[1] - d[1] * (p - q)[0]
            if abs(det) > 1e-9:
                t, u = (p[0] * (p - q)[1] - p[1] * (p - q)[0]) / det, (d[0] * p[1] - d[1] * p[0]) / det
                if t > 3 and 0 <= u <= 1:
                    far = min(far, t)
        return far
    skins = []
    for d in (0, .07):                                       # the side to the wheel, then the back
        for a in angles:
            c, s = math.cos(a), math.sin(a)
            for r, x in section:
                r = min(r, room(a))
                z = r * c
                deep = 1.45 * soft((-z - 3.0) / 1.0)         # the bulkhead is in the way behind the wheel
                pad = .07 * (soft((.3 - abs(math.degrees(a) - 62) / 14 * .3) / .06) * soft((.33 - abs(r - 4.35)) / .08))      # a raised field
                X = max(x, min(9.6, 6.08 + deep))
                roof = 8.88 + .75 * soft((X - 7.4) / .9)      # the battery and the air box sit right above it
                skins.append(at(max(x, min(9.6, 6.08 + deep)) - d * min(1, max(0, (7.8 - x) / 1.2)) + pad, min(roof, TOP_ARCH + r * s) + d * min(1, max(0, (x - 6.2) / 1)) * s, (r + d * min(1, max(0, (x - 6.2) / 1))) * c))
    n, k = len(angles), len(section)
    w = n * k
    grid = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    edge = [i * k for i in range(n)] + [(n - 1) * k + j for j in range(1, k)] + [i * k + k - 1 for i in range(n - 2, -1, -1)] + list(range(k - 2, 0, -1))
    o = m.add('tool', skins, grid + [tuple(w + q for q in f[::-1]) for f in grid] + [(a, b, w + b, w + a) for a, b in zip(edge, edge[1:] + edge[:1])], black)
    cut(o, prism(round_off([(-2.75, 2), (-2.65, 6.0), (-2.0, 7.5), (-1.3, 8.2), (1.35, 8.2), (1.95, 7.5), (2.3, 6.2), (2.45, 2)], .3), 'x', 5, 8.3, black))
    cut(o, prism(circle(0, TIRE, TIRE + .15, 72), 'x', 6.9, 11, black))
    heads = []
    for a in np.radians((8, 27, 46, 63, 80, 97, 114, 133, 152, 172)):      # ten screws along the edge
        p = V(9.3, TOP_ARCH + (room(a) - .02) * math.sin(a), (room(a) - .02) * math.cos(a))
        u = V(0, -math.sin(a), -math.cos(a))
        heads.append(rod(p, p + u * .06, .1, zinc, 6))
    return [recolor(o, black)] + heads


panel('splash_shield_front', *front_liner(), twin=True)
panel('splash_shield_rear', liner(-BASE, 6.5, 9.45), twin=True)

# ---- wheels: six wide spokes, six lug nuts and a cap, as in the photo
bright = m.material('wheel', (.8, .81, .82), .95, .12)
tire_rubber = m.material('tire', (.02, .02, .02), 0, .9)
wheels = []


def wheel(end, x, z):
    R = RIM + .12
    spin = lambda name, prof, mat, k=96: m.add(name, [at(x + u, TIRE + q * math.sin(a), z + q * math.cos(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False) for q, u in prof],
                                              [(i * len(prof) + j, i * len(prof) + (j + 1) % len(prof), (i + 1) % k * len(prof) + (j + 1) % len(prof), (i + 1) % k * len(prof) + j) for i in range(k) for j in range(len(prof))], mat, False)
    disc = spin('tool', [(.45, -.3), (.58, -.3), (.98, -.4), (1.2, -.3), (2.1, -.13), (R - .16, -.1), (R - .05, -.06), (R, .02), (R, -.5), (R - .2, -.75), (2.0, -.8), (.95, -.95), (.45, -.95)], bright)
    turn = lambda a, pts: [(z + p * math.cos(a) - q * math.sin(a), TIRE + p * math.sin(a) + q * math.cos(a)) for p, q in pts]
    for i in range(6):
        a = math.radians(60 * i + 120)
        cut(disc, prism(round_off(turn(a, [(1.12, -.17), (1.12, .17), (1.7, .62), (2.12, .72), (2.3, .4), (2.3, -.4), (2.12, -.72), (1.7, -.62)]), .28), 'x', x - 2, x + 1, bright))
        cut(disc, prism(round_off(turn(a - math.radians(30), [(1.72, -.24), (1.72, .24), (2.28, .3), (2.28, -.3)]), .06), 'x', x - .2, x + 1, bright))      # the flat field at the end of each spoke
    nuts = []
    for i in range(6):
        a = math.radians(60 * i + 90)
        p = V(x, TIRE + .6985 * math.sin(a), z + .6985 * math.cos(a))
        nuts += [tube('tool', [p + V(-.5, 0, 0), p + V(-.36, 0, 0)], .16, bright, sides=20), tube('tool', [p + V(-.4, 0, 0), p + V(-.16, 0, 0), p + V(-.12, 0, 0)], [.125, .125, .09], bright, sides=6, bend=False)]
    wheels.extend(both(one('rim_' + end, disc)))
    wheels.extend(both(one('lug_nuts_' + end, nuts)))
    wheels.extend(both(one('barrel_' + end, lathe([(R - .02, x - .3), (R - .02, x - TIRE_W), (R + .06, x - TIRE_W), (R + .06, x - TIRE_W + .1), (R - .1, x - TIRE_W + .1), (R - .12, x - .3)], TIRE, z, steel))))
    wheels.extend(both(one('cap_' + end, spin('tool', [(.01, -.16), (.36, -.17), (.4, -.21), (.47, -.21), (.52, -.27), (.52, -.5), (.01, -.5)], bright, 48))))
    # the tire: four grooves around it and notches at both shoulders
    R, w, k = RIM + .1, TIRE_W, 180
    prof = [(R, -.08, 0), (R + .12, .0, 0), (R + .2, .0, 0), (R + .22, .03, 0), (TIRE - .85, .06, 0), (TIRE - .55, .02, 0), (TIRE - .3, -.05, 1), (TIRE - .09, -.18, 1), (TIRE - .02, -.38, 1), (TIRE, -.56, 1)]
    for g in (-.78, -1.16, -w + 1.16, -w + .78):
        prof += [(TIRE, g + .06, 0), (TIRE - .09, g + .04, 0), (TIRE - .09, g - .04, 0), (TIRE, g - .06, 0)]
    prof += [(TIRE, -w + .56, 1), (TIRE - .02, -w + .38, 1), (TIRE - .09, -w + .18, 1), (TIRE - .3, -w + .05, 1), (TIRE - .75, -w - .05, 0), (R, -w + .08, 0)]
    n = len(prof)
    P = [at(x + u, TIRE + (q - (.07 if c and i % 5 == 0 else 0)) * math.sin(2 * math.pi * i / k), z + (q - (.07 if c and i % 5 == 0 else 0)) * math.cos(2 * math.pi * i / k)) for i in range(k) for q, u, c in prof]
    wheels.extend(both(m.add('tire_' + end, P, [(i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j) for i in range(k) for j in range(n)], tire_rubber)))


for end, z, track in (('front', 0, TRACK[0]), ('rear', -BASE, TRACK[1])):
    wheel(end, track / 2 + TIRE_W / 2, z)

left = [o.name for o in bpy.data.objects if o.name.startswith('tool')]
assert not left, left
finish(f'{OUT}/body.glb', list(parts.values()))
finish(f'{OUT}/wheels.glb', wheels)
if '--pictures' in sys.argv:
    m.picture(f'{OUT}/front.png', eye=(30, 14, 30), look=(0, 8.5, -8))
    m.picture(f'{OUT}/rear.png', eye=(26, 22, -80), look=(0, 8, -30))
    m.picture(f'{OUT}/side.png', eye=(100, 9, -19.6), look=(0, 9, -19.6), size=(2000, 750))
