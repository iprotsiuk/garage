"""Sizes, materials and shapes that the scripts of this truck share."""
import json
import math
import os
import re
import struct
import sys

sys.path.insert(0, 'car-src/tools')
import model as m  # noqa: E402  (brings bpy)
import bpy  # noqa: E402
import bmesh  # noqa: E402  (after bpy)
import numpy as np  # noqa: E402

at = m.at
# published sizes, app units (1 = 10 cm)
LENGTH, BASE = 59.16, 36.70
RIM = 20 * 2.54 / 20                                         # 20 inch, as the photo shows
TIRE, TIRE_W = RIM + 2.75 * .55, 2.75                        # 275/55R20
TRACK = (17.40, 17.30)
HUB = [t / 2 + TIRE_W / 2 - .95 for t in TRACK]              # where the wheel sits on the hub, front and rear

paint = m.material('paint', (.86, .87, .88), .05, .3)
black = m.material('trim', (.02, .02, .022), 0, .6)
dark = m.material('gap', (.012, .012, .012), 0, .95)


def clear(name, color, alpha, rough=.05):
    """A material that you can see through."""
    mat = m.material(name, color, 0, rough)
    mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = alpha
    mat.surface_render_method = 'BLENDED'
    return mat


glass = clear('glass', (.03, .04, .045), .42)
privacy = clear('glass_dark', (.012, .014, .016), .78)       # the rear windows
lens = clear('lens', (.8, .84, .87), .07)
chrome = m.material('chrome', (.72, .73, .75), .95, .15)
lamp = m.material('lamp', (.8, .83, .86), .4, .12)
red = m.material('lamp_red', (.45, .01, .015), .1, .2)
amber = m.material('lamp_amber', (.85, .3, .02), .1, .25)
blue = m.material('badge_blue', (.01, .1, .5), .3, .3)
steel = m.material('steel', (.32, .33, .35), .8, .45)
cast = m.material('cast', (.5, .51, .53), .7, .5)
frame_black = m.material('frame_black', (.045, .045, .05), .3, .55)
rubber = m.material('rubber', (.03, .03, .03), 0, .85)
rust = m.material('exhaust', (.3, .2, .15), .55, .6)
zinc = m.material('zinc', (.6, .6, .56), .85, .35)
plug_black = m.material('plug', (.035, .035, .038), 0, .5)
plug_grey = m.material('plug_lock', (.3, .31, .33), 0, .5)


# ---- tools
def loft(name, rings, mat):
    """A closed solid through rings of points with the same count."""
    n = len(rings[0])
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    faces += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return m.add(name, [at(*p) for r in rings for p in r], faces, mat)


def prism(points, axis, lo, hi, mat=dark):
    """An outline pushed along one axis. axis x: points are (z, y). y: (x, z). z: (x, y)."""
    put = {'x': lambda a, b, c: (c, b, a), 'y': lambda a, b, c: (a, c, b), 'z': lambda a, b, c: (a, b, c)}[axis]
    return loft('tool', [[put(a, b, c) for a, b in points] for c in (lo, hi)], mat)


def round_off(points, r, steps=5):
    """The outline with rounded corners."""
    out, P = [], [np.array(p, float) for p in points]
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        k = min(r, la * .45, lb * .45)
        s, e = p + a / la * k, p + b / lb * k
        out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e) for t in np.linspace(0, 1, steps)]
    return out


def circle(a, b, r, n=48):
    return [(a + r * math.cos(2 * math.pi * i / n), b + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ribbon(line, w=.07):
    """A thin outline along a line, for the gap between two panels."""
    P = [np.array(p, float) for p in line]
    left, right = [], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w / 2
        left.append(tuple(p + n))
        right.append(tuple(p - n))
    return left + right[::-1]


def cut(o, tool, how='DIFFERENCE', first=None):
    before = o.data.copy()
    first = first or ('EXACT' if how == 'DIFFERENCE' else 'MANIFOLD')
    for solver in (first, 'MANIFOLD' if first == 'EXACT' else 'EXACT'):
        mod = o.modifiers.new('cut', 'BOOLEAN')
        mod.object, mod.operation, mod.solver, mod.material_mode = tool, how, solver, 'TRANSFER'
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier='cut')
        if len(o.data.polygons):
            break
        o.data = before.copy()                                # a solver that fails leaves nothing: try the other one
    else:
        raise ValueError(f'nothing is left of {o.name}')
    bpy.data.objects.remove(tool)
    return o


def fuse(*pieces):
    """Pieces that overlap, as one solid."""
    o = pieces[0]
    for p in pieces[1:]:
        cut(o, p, 'UNION')
    return o


def both(o):
    """The right twin of a left part."""
    twin = o.copy()
    twin.data, twin.name = o.data.copy(), o.name + '_r'
    bpy.context.scene.collection.objects.link(twin)
    for v in twin.data.vertices:
        v.co.x = -v.co.x
    twin.data.flip_normals()
    return o, twin


# strokes of the letters and digits, along the middle of the stroke: 0 and 1 are the edges of the letter. A third number rounds that corner.
# A stroke that meets another one ends inside it, since two faces in the same place show as a dark spot
LETTERS = {'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(.1, .5), (.9, .5)]], 'E': [[(1, 1), (0, 1), (0, 0), (1, 0)], [(.1, .5), (.85, .5)]], 'I': [[(.5, 0), (.5, 1)]], 'T': [[(0, 1), (1, 1)], [(.5, .9), (.5, 0)]],
           'M': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(.1, .88), (.5, .3), (.9, .88)]], 'A': [[(0, 0), (.38, 1), (.62, 1), (1, 0)], [(.22, .3), (.78, .3)]], 'R': [[(0, 0), (0, 1)], [(.1, 1), (1, 1, 1), (1, .38, 1), (.1, .38)], [(.55, .3), (.92, 0)]],
           'U': [[(0, 1), (0, 0, 1), (1, 0, 1), (1, 1)]], 'O': ['loop'], 'Q': ['loop', [(.7, .3), (.95, .05)]], 'e': [[(.1, .5), (.9, .5)], [(1, .5), (1, 1, 1), (0, 1, 1), (0, 0, 1), (1, 0)]],
           '1': [[(.1, 1), (.6, 1), (.6, 0)]], '5': [[(1, 1), (0, 1), (0, .56), (1, .56, 1), (1, 0, 1), (0, 0)]], '0': ['loop']}


def stroke_sides(P, s, r, soft, closed=False):
    """Both edges of a stroke, `s` wide, along points. The corners in `soft` get the radius `r` along the middle of the stroke, the others stay sharp."""
    P, n, sides = [np.array(p, float) for p in P], len(P), []
    unit = lambda v: v / np.linalg.norm(v)
    if not closed:                                           # the ends reach half a stroke further
        P[0], P[-1] = P[0] - unit(P[1] - P[0]) * s / 2, P[-1] + unit(P[-1] - P[-2]) * s / 2
    for way in (1, -1):
        edge, bend = [], []
        for i, p in enumerate(P):
            a = unit(p - P[i - 1]) if closed or i else unit(P[1] - p)
            b = unit(P[(i + 1) % n] - p) if closed or i < n - 1 else a
            k = unit(np.array([-a[1] - b[1], a[0] + b[0]]))
            edge.append(p + way * k * s / 2 / (k @ np.array([-a[1], a[0]])))
            bend.append(r + s / 2 * (-way if a[0] * b[1] - a[1] * b[0] > 0 else way))      # tighter on the inside of the corner
        out = []
        for i, p in enumerate(edge):
            out += round_off([edge[i - 1], p, edge[(i + 1) % n]], bend[i], 7)[7:14] if soft[i] and bend[i] > s * .1 else [p]
        sides.append(out)
    return sides


def word(text, place, w, h, stroke, axis, lo, hi, gap=.25, mat=dark):
    """A word as solids, pushed along an axis. `place` turns (along the word, up) into the outline's coordinates."""
    wide = [stroke if c == 'I' else w for c in text]
    out, total, r = [], sum(wide) + (len(text) - 1) * gap * w, .34 * min(w, h)
    solid = lambda pts, a=lo, b=hi: prism([place(*q) for q in pts], axis, a, b, mat)
    for i, c in enumerate(text):
        x = -total / 2 + sum(wide[:i]) + i * gap * w
        spot = lambda a, b: (x + stroke / 2 + a * (wide[i] - stroke), -h / 2 + stroke / 2 + b * (h - stroke))
        for line in LETTERS[c]:
            if line == 'loop':
                hole, ring = stroke_sides([spot(*q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], stroke, r, [1] * 4, True)
                out.append(cut(solid(ring), solid(hole, lo - 1, hi + 1)))
            else:
                left, right = stroke_sides([spot(*q[:2]) for q in line], stroke, r, [len(q) > 2 for q in line])
                out.append(solid(left + right[::-1]))
    edge = [(-total, -h / 2), (total, -h / 2), (total, h / 2), (-total, h / 2)]      # slanted strokes end level with the others
    return cut(fuse(*out), solid(edge, lo - 1, hi + 1), 'INTERSECT')


def brick(p, out, up, w, h, length, mat, taper=1.0):
    """A block that starts at a point and goes the way of `out`. w is across, h is along `up`."""
    d = V(*out) / np.linalg.norm(V(*out))
    u = V(*up) - d * (V(*up) @ d)
    u = u / np.linalg.norm(u)
    a = np.cross(d, u)
    return loft('tool', [[tuple(V(*p) + d * k + a * x * w * q / 2 + u * y * h * q / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, q in ((0, 1), (length, taper))], mat)


def plug(p, out, up=(0, 1, 0), w=.17, h=.13, length=.26, mat=None):
    """An electrical connector: a collar, the plug with its lock, and the start of its wires."""
    d, k = V(*out) / np.linalg.norm(V(*out)), mat or plug_black
    u = V(*up) - d * (V(*up) @ d)
    u = u / np.linalg.norm(u)
    q = V(*p)
    return [brick(q, d, u, w * 1.18, h * 1.25, length * .3, k), brick(q + d * length * .3, d, u, w, h, length * .6, k, .94), brick(q + d * length * .22 + u * h * .62, d, u, w * .4, h * .22, length * .5, plug_grey),
            tube('tool', [q + d * length * .9, q + d * length * 1.35], min(w, h) * .36, plug_black, sides=10)]


def clamp(p, d, r):
    """A spring clamp on a hose: the band and its two ears."""
    p, d = V(*p), V(*d) / np.linalg.norm(V(*d))
    s = np.cross(d, V(0, 1, 0) if abs(d[1]) < .9 else V(0, 0, 1))
    s = s / np.linalg.norm(s)
    u = np.cross(s, d)
    return [rod(p - d * .055, p + d * .055, r, zinc, 28)] + [brick(p + u * (r - .02) + s * k * .05 + d * k * .02, u, d, .025, .07, .11, zinc) for k in (-1, 1)]


def triangles(o):
    """Flat faces only, so that a cut leaves no open edges."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def recolor(o, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.material_index = 0
    return o


def shell(skin, g, t, mat):
    """The skin as a sheet: `g` above it, `t` thick."""
    return recolor(cut(triangles(skin('tool', g, mat)), triangles(skin('tool', g - t, mat)), first='MANIFOLD'), mat)


def sheet(skin, outline, axis, lo, hi, mat, g=.05, t=.12):
    """A piece of that sheet, cut to an outline."""
    return recolor(cut(shell(skin, g, t, mat), prism(outline, axis, lo, hi, mat), 'INTERSECT', 'MANIFOLD'), mat)


def inset(points, d):
    """The outline moved inward by d, so that a panel gets a gap around it."""
    P = [np.array(p, float) for p in points]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    out = []
    for i, p in enumerate(P):
        a, b = p - P[i - 1], P[(i + 1) % len(P)] - p
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        n = np.array([-a[1], a[0]]) + np.array([-b[1], b[0]])
        n = n / np.linalg.norm(n) * (1 if area > 0 else -1)
        k = max(.35, abs(n @ np.array([-a[1], a[0]])))
        out.append(tuple(p + n * d / k))
    return out


# ---- the cab above the belt line, as rings from the belt up to the roof
def cab(name='cab', g=0, mat=paint):
    rings = []
    levels = [(13.2, -2.7, -29.05, 9.3), (14.1, -4.05, -28.95, 9.02), (15.5, -6.45, -28.75, 8.69), (17, -9, -28.45, 8.15), (18, -10.85, -28.1, 7.72),
              (18.55, -12.1, -27.75, 7.46), (18.95, -13.6, -27.2, 7.05), (19.2, -15.6, -26, 5.9), (19.3, -17.5, -24, 3.8)]
    for y, zf, zr, w in levels:
        zf, zr, w, r = zf + g, zr - g, w + g, []
        mid, half = (zf + zr) / 2, (zf - zr) / 2
        for i in range(120):
            a = 2 * math.pi * i / 120
            c, s = math.cos(a), math.sin(a)
            n = 9 if c > 0 else 11
            q = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
            x, zz = w * q * s, half * q * c
            if c > 0:
                zz -= (abs(x) / w) ** 2.5 * .8 * (zz / half)   # the windshield is curved
            r.append((x, y + g, mid + zz))
        rings.append(r)
    return loft(name, rings, mat)


# the doors, as (z, y)
DOOR_F = [(-5.75, 13.6), (-5.6, 11), (-5.75, 7.4), (-6.2, 5.5), (-6.6, 5), (-17.1, 5.05), (-17.1, 18.6), (-14.6, 18.5), (-12.9, 18.15), (-11.6, 17.6), (-10.2, 16.75), (-8.1, 15.45), (-6.0, 14.0)]
DOOR_R = [(-17.1, 5.05), (-26.2, 5.15), (-26.9, 5.5), (-27.2, 6.4), (-27.35, 8.5), (-27.6, 11), (-27.55, 14.2), (-26.7, 17.3), (-26.0, 18.15), (-24.6, 18.55), (-17.1, 18.6)]


curve = lambda z, pairs: float(np.interp(z, *zip(*sorted(pairs))))


def smooth(z, pairs, w=.5):
    """The same with soft bends."""
    return float(np.mean([curve(z + d, pairs) for d in np.linspace(-w, w, 7)]))


V = lambda *p: np.array(p, float)


def tube(name, path, r, mat, ry=None, sides=16, bend=True):
    """A rod, pipe or arm along a path. r may be one number or one for each point; ry makes it flat."""
    P = [V(*p) for p in path]
    R = list(r) if np.ndim(r) else [r] * len(P)
    Y = list(ry) if np.ndim(ry) else [ry] * len(P) if ry else R
    if bend and len(P) > 2:                                   # a smooth curve through the points
        Q, A, B = [], [], []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for t in np.linspace(0, 1, 7)[:-1]:
                Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
                A.append(R[i] + (R[i + 1] - R[i]) * t)
                B.append(Y[i] + (Y[i + 1] - Y[i]) * t)
        P, R, Y = Q + [P[-1]], A + [R[-1]], B + [Y[-1]]
    rings, side = [], None
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        assert np.linalg.norm(t) > 1e-4, f'the path turns back on itself at {p}: two of its points are too close'
        t = t / np.linalg.norm(t)
        if side is None:
            side = np.cross(t, V(0, 1, 0) if abs(t[1]) < .9 else V(0, 0, 1))
        side = side - t * side.dot(t)
        side = side / np.linalg.norm(side)
        up = np.cross(side, t)
        rings.append([tuple(p + side * R[i] * math.cos(a) + up * Y[i] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)])
    return loft(name, rings, mat)


def rod(a, b, r, mat, sides=20):
    return tube('tool', [a, b], r, mat, sides=sides)


def box(lo, hi, mat):
    return prism([(lo[2], lo[1]), (hi[2], lo[1]), (hi[2], hi[1]), (lo[2], hi[1])], 'x', lo[0], hi[0], mat)


def beam(path, w, h, mat, along='z'):
    """A box section along the truck or across it."""
    P = [V(*p) for p in path]
    o = [V(a * w / 2, b * h / 2, 0) if along == 'z' else V(0, b * h / 2, a * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return loft('tool', [[tuple(p + q) for q in o] for p in P], mat)


def lathe(profile, y, z, mat, sides=64):
    """A ring turned around a line across the truck. profile: a closed outline of (radius, x)."""
    n = len(profile)
    P = [at(x, y + q * math.sin(a), z + q * math.cos(a)) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False) for q, x in profile]
    return m.add('tool', P, [(i * n + j, i * n + (j + 1) % n, (i + 1) % sides * n + (j + 1) % n, (i + 1) % sides * n + j) for i in range(sides) for j in range(n)], mat)


def sweep(section, y, z, a0, a1, mat, steps=14):
    """A piece of such a ring, from one angle to another. Degrees: 0 is forward, 90 is up."""
    return loft('tool', [[(x, y + q * math.sin(a), z + q * math.cos(a)) for q, x in section] for a in np.radians(np.linspace(a0, a1, steps))], mat)


def around(y, z, r, deg, x):
    return x, y + r * math.sin(math.radians(deg)), z + r * math.cos(math.radians(deg))


def bolt(at_, out, size=.1, length=.5, mat=None):
    """A hex head with a washer face at a point, its shank going the other way from `out`."""
    p, d = V(*at_), V(*out) / np.linalg.norm(out)
    return [tube('tool', [p, p + d * size * 1.1], size * 1.15, mat or zinc, sides=6), rod(p - d * length, p, size * .62, mat or zinc, 12)]


def one(name, *pieces):
    """Several pieces as one object with one name."""
    flat = []
    stack = list(pieces)
    while stack:
        p = stack.pop(0)
        if isinstance(p, (list, tuple)):
            stack = list(p) + stack
        else:
            flat.append(p)
    if len(flat) == 1:
        flat[0].name = name
        return flat[0]
    with bpy.context.temp_override(active_object=flat[0], selected_objects=flat, selected_editable_objects=flat):
        bpy.ops.object.join()
    flat[0].name = name
    return flat[0]


# the engine and the transmission are drawn level, with the crank along z at x = y = 0 and the rear face of the block at z = 0,
# then tipped by ANGLE, nose up, with that point at ENGINE
ENGINE, ANGLE = V(0, 6.08, -3.75), math.radians(3.1)


def seat(p):
    """A point of the level engine, in the truck."""
    x, y, z = p
    return ENGINE + V(x, y * math.cos(ANGLE) + z * math.sin(ANGLE), z * math.cos(ANGLE) - y * math.sin(ANGLE))


def unseat(p):
    """The other way: a point of the truck, for the level engine."""
    x, y, z = V(*p) - ENGINE
    return V(x, y * math.cos(ANGLE) - z * math.sin(ANGLE), z * math.cos(ANGLE) + y * math.sin(ANGLE))


groups, now = {}, ['']                                       # one group for each 3D file, and the one that parts go to


def start(name):
    groups[name], now[0] = [], name


def put(name, *pieces, twin=True, level=False):
    """One part, in the group that `start` named. `twin`: the same on the right. `level`: drawn on the level engine."""
    o = one(name, *pieces)
    if level:
        for v in o.data.vertices:
            v.co = at(*seat((v.co.x, v.co.z, -v.co.y)))
    groups[now[0]].extend(both(o) if twin else [o])
    return o


def nut(at_, out, size=.1, thick=.13, stud=.12):
    """A nut that sits on a face at a point, with the end of its stud sticking out."""
    p, d = V(*at_), V(*out) / np.linalg.norm(out)
    return [tube('tool', [p, p + d * .03], size * 1.35, zinc, sides=20), tube('tool', [p, p + d * thick], size * 1.15, zinc, sides=6), rod(p - d * .1, p + d * (thick + stud), size * .62, zinc, 12)]


def helix(a, b, r, wire, turns, mat):
    a, b = V(*a), V(*b)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, V(0, 0, 1))
    s = s / np.linalg.norm(s)
    c = np.cross(d, s)
    return tube('tool', [a + (b - a) * t + r * (s * math.cos(2 * math.pi * turns * t) + c * math.sin(2 * math.pi * turns * t)) for t in np.linspace(0, 1, int(turns * 24))], wire, mat, sides=10, bend=False)


def eye(p, r, half, mat, axis=(0, 0, 1)):
    """A bushing in its eye: the metal ring and the rubber in it."""
    p, d = V(*p), V(*axis)
    return [rod(p - d * half, p + d * half, r, mat, 28), rod(p - d * (half + .04), p + d * (half + .04), r * .72, rubber, 24)]


def through(p, half, axis=(0, 0, 1), size=.12):
    """A bolt through a bracket: head on one side, nut on the other. `half` is from the middle to the bracket's outer face."""
    p, d = V(*p), V(*axis)
    return bolt(p - d * half, -d, size, half * 2) + nut(p + d * half, d, size)


def pack(path):
    """Makes a file about a quarter smaller: the directions of the surfaces take one byte a number, and two in the big shiny files. The shapes stay as they are."""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j, data = json.loads(b[20:20 + n]), b[28 + n:]
    if 'KHR_mesh_quantization' in j.get('extensionsUsed', []):
        return
    kind, step, code = (np.int16, 32767, 5122) if os.path.basename(path) in ('body.glb', 'wheels.glb') else (np.int8, 127, 5120)
    normal = {p['attributes']['NORMAL'] for o in j['meshes'] for p in o['primitives'] if 'NORMAL' in p['attributes']}
    views = {}
    for i, a in enumerate(j['accessors']):
        views.setdefault(a['bufferView'], []).append(i)
    parts = []
    for k, v in enumerate(j['bufferViews']):
        raw = data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        if k in views and set(views[k]) <= normal:
            q = np.frombuffer(raw, np.float32).reshape(-1, 3)
            raw = np.pad(np.round(np.clip(q, -1, 1) * step).astype(kind), ((0, 0), (0, 1))).tobytes()
            v['byteStride'] = 4 * kind().itemsize
            for i in views[k]:
                j['accessors'][i].update(componentType=code, normalized=True)
                for key in ('min', 'max'):
                    j['accessors'][i].pop(key, None)
        v['byteOffset'], v['byteLength'] = sum(map(len, parts)), len(raw)
        parts.append(raw + b'\0' * (-len(raw) % 4))
    out = b''.join(parts)
    j['buffers'][0]['byteLength'] = len(out)
    for key in ('extensionsUsed', 'extensionsRequired'):
        j[key] = j.get(key, []) + ['KHR_mesh_quantization']
    head = json.dumps(j, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(head) + len(out)) + struct.pack('<I4s', len(head), b'JSON') + head + struct.pack('<I4s', len(out), b'BIN\0') + out)


# ================ ride height: the scripts work at the height of the drawings. The Off-Road Group raises the truck on its springs by an inch.
# finish() lifts what the springs carry. The wheels, the hubs and the rear axle stay down, and what joins the two follows from one end to the other
LIFT = .254
DOWN = re.compile(r'(tire|rim|barrel|cap|lug_nuts)_(front|rear)|front_(adapter|banjo|caliper|hub|knuckle|pad|rotor|shield|lower_ball|upper_ball|halfshaft_outer|wheel_speed_sensor_bolt).*|steering_tie_rod_end_nut'
                  r'|rear_(adapter|axle_(?!vent)|banjo|caliper|pad|parking_brake|pinion|driveshaft_bolts|rotor|shield|shock_bolt|stabilizer_(?!link)|stabilizer_link_nut|track_bar_bolt_axle).*')
ramp = lambda v, down, up: np.clip((v - down) / (up - down), 0, 1)
low_arm = lambda x: ramp(abs(x), 7.85, 3.7)
BETWEEN = [  # (name, how far a point goes up, 0 to 1, from where it is)
    (r'front_lower_arm', lambda x, y, z: low_arm(x)), (r'front_shock_bolt', lambda x, y, z: 0 * x + low_arm(6.7)), (r'front_stabilizer_link.*', lambda x, y, z: 0 * x + low_arm(5.85)),
    (r'front_stabilizer_bar', lambda x, y, z: 1 - (1 - low_arm(5.85)) * ramp(z, -3.1, -.95)), (r'front_(shock|spring)', lambda x, y, z: low_arm(6.7) + (1 - low_arm(6.7)) * ramp(y, 5.1, 7.25)),
    (r'front_upper_arm', lambda x, y, z: ramp(abs(x), 6.85, 5.15)), (r'front_hose', lambda x, y, z: ramp(abs(x), 7.7, 4.95)), (r'front_wheel_speed_sensor', lambda x, y, z: ramp(abs(x), 7.5, 5.22)),
    (r'steering_(tie_rod_inner|tie_rod_nut|tie_rod_outer|boot)', lambda x, y, z: ramp(abs(x), 7.55, 3.3)), (r'front_halfshaft', lambda x, y, z: ramp(abs(x), 7.1, 3.3)),
    (r'rear_lower_arm(_bolts)?', lambda x, y, z: ramp(z, -35.8, -30.4)), (r'rear_upper_arm(_bolts)?', lambda x, y, z: ramp(z, -36.2, -32.2)), (r'rear_track_bar', lambda x, y, z: ramp(x, 4.9, -4.7)),
    (r'rear_(shock|spring)', lambda x, y, z: ramp(y, 4.8, 6.9)), (r'rear_stabilizer_link', lambda x, y, z: ramp(y, 4.0, 6.35)), (r'rear_hose', lambda x, y, z: ramp(y, 3.6, 6.2)),
    (r'rear_wheel_speed_sensor', lambda x, y, z: ramp(y, 4.3, 6.4)), (r'rear_axle_vent_hose', lambda x, y, z: ramp(y, 4.5, 7.4)), (r'rear_driveshaft', lambda x, y, z: ramp(z, -34.6, -19.1)),
]


def lift(group):
    seen = set()
    for o in group:
        name = re.sub(r'_r$', '', o.name)
        if DOWN.fullmatch(name) or o.data.name in seen:
            continue
        seen.add(o.data.name)
        way = next((f for n, f in BETWEEN if re.fullmatch(n, name)), lambda x, y, z: 0 * x + 1)
        A, here = np.array(o.matrix_world), np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get('co', here)
        p = here.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
        p[:, 2] += LIFT * way(p[:, 0], p[:, 2], -p[:, 1])
        o.data.vertices.foreach_set('co', ((p - A[:3, 3]) @ np.linalg.inv(A[:3, :3]).T).ravel())
        o.data.update()


def finish(path, group):
    """Soft normals where a surface bends, sharp ones at edges. Then the group goes into one file."""
    for o in group:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        for mod in list(o.modifiers):
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=mod.name)
    lift(group)
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_apply=True)
    pack(path)


# the big opening in the inner sheet of a door, (z, y): build.py cuts it, door_and_air.py closes it with a plate
DOOR_OPENING = {'front': [(-8.5, 12.7), (-15.3, 12.75), (-15.68, 12.4), (-15.72, 11.2), (-15.42, 10.75), (-15.45, 9.2), (-15.05, 7.2), (-14.75, 6.78), (-9.6, 6.78), (-8.65, 7.3), (-8, 8.3), (-7.88, 9.9), (-8.3, 10.9), (-7.95, 11.5), (-8.05, 12.4)],
                'rear': [(-18.25, 12.7), (-25.6, 12.75), (-25.95, 12.4), (-26, 11.4), (-25.75, 10.9), (-25.7, 9.8), (-25.1, 8.4), (-24.1, 6.8), (-23.8, 6.65), (-20.2, 6.65), (-19, 7.05), (-18.15, 7.6), (-18.02, 9.9), (-18.3, 10.9), (-18, 11.5), (-18.05, 12.4)]}
