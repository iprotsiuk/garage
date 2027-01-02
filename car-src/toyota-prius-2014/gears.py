"""Gears, bearings, springs, and flat plates with holes that transaxle.py builds its parts from. All of them turn around a line across the car. App units: 1 = 10 cm, x to the car's left, y up, z forward."""
import math, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import loft, pipe

V = np.array
TAU = 2 * math.pi
spot = lambda c, x, r, t: (x, c[0] + r * math.cos(t), c[1] + r * math.sin(t))      # c: the axis as (y, z). An angle of 0 is up, a quarter turn is forward


def tube(c, profile, mat, n=64, angle=35):
    """Something round and hollow: (x, radius) around the edge of its section."""
    return loft('t', [[spot(c, x, r, t) for x, r in profile] for t in np.linspace(0, TAU, n, endpoint=False)], mat, angle, True)


def ring(c, x0, x1, r0, r1, mat, n=64, e=.006):
    """A round plate or sleeve with a hole, with broken edges."""
    e = min(e, (x1 - x0) / 4, (r1 - r0) / 4)
    return tube(c, [(x0, r0), (x1, r0), (x1, r1 - e), (x1 - e, r1), (x0 + e, r1), (x0, r1 - e)], mat, n)


def solid(c, profile, mat, n=48, angle=35):
    """Something round without a hole: (x, radius) from one end to the other."""
    return loft('s', [[spot(c, x, max(r, .0005), t) for t in np.linspace(0, TAU, n, endpoint=False)] for x, r in profile], mat, angle)


def circle(r, n=64, at=(0, 0)):
    return [(at[0] + r * math.cos(t), at[1] + r * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)]


def plate(c, x0, x1, loops, mat, angle=30):
    """A flat plate across the car. The first outline is its edge, the others are holes. Points are up and forward from c."""
    k = bpy.data.curves.new('k', 'CURVE')
    k.dimensions, k.fill_mode, k.extrude = '2D', 'BOTH', (x1 - x0) / 2
    for loop in loops:
        s = k.splines.new('POLY')
        s.points.add(len(loop) - 1)
        for p, (a, b) in zip(s.points, loop):
            p.co = (a, b, 0, 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new('k', k)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    o = m.add('k', [m.at((x0 + x1) / 2 + v.co.z, c[0] + v.co.x, c[1] + v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat)
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o


def teeth(z, mod, start=0, add=1.0, ded=1.25, slack=.02):
    """The outline of a gear with z involute teeth as (radius, angle). `slack` is the part of a tooth that is left free."""
    p, press = z * mod / 2, math.radians(20)
    base, top, root = p * math.cos(press), p + add * mod, p - ded * mod
    inv = lambda a: math.tan(a) - a
    half = lambda r: math.pi / (2 * z) + inv(press) - inv(math.acos(min(1, base / r))) - slack * math.pi / z
    side = [root] + list(np.linspace(max(base, root + .1 * mod), top, 4))
    wide = [half(max(r, base)) for r in side]
    one = [(root, -math.pi / z)] + [(r, -w) for r, w in zip(side, wide)] + [(r, w) for r, w in zip(side[::-1], wide[::-1])]
    return [(r, start + TAU * k / z + a) for k in range(z) for r, a in one]


def gear(c, x0, x1, z, mod, start, lean, other, mat, inside=False, slices=5):
    """A gear rim. `lean` is its helix angle, `other` the radius of its smooth side. A gear with its teeth inside has the same lean as the one that runs in it."""
    line = teeth(z, mod, start, 1.25, 1.0, -.02) if inside else teeth(z, mod, start)
    p, mid = z * mod / 2, (x0 + x1) / 2
    turn = lambda x: (x - mid) * math.tan(math.radians(lean)) / p
    xs = np.linspace(x0, x1, slices)
    cols = [[spot(c, x, r, a + turn(x)) for r, a in line] for x in xs] + [[spot(c, x, other, a + turn(x)) for _, a in line] for x in (x1, x0)]
    return loft('g', cols, mat, 28, True)


def mate(start, z, other, way):
    """Where a tooth of the second gear stands, so that it runs in a gear with z teeth. `way` is the direction from the first to the second."""
    return way + math.pi + (.5 - (start - way) * z / TAU) * TAU / other


def around(start, z, other, way):
    """The same for a gear with its teeth inside, around one with z teeth."""
    return way + (start - way) * z / other


def spline(c, x0, x1, r, n, mat, deep=.1):
    """The end of a shaft with n straight teeth."""
    line = [(r * (1 if k % 4 in (1, 2) else 1 - deep), TAU * k / (4 * n)) for k in range(4 * n)]
    return loft('s', [[spot(c, x, q * s, a) for q, a in line] for x, s in ((x0, .93), (x0 + .012, 1), (x1 - .012, 1), (x1, .93))], mat, 30)


def dot(p, r, mat, n=10):
    return loft('b', [[(p[0] + r * math.sin(b), p[1] + r * math.cos(b) * math.cos(t), p[2] + r * math.cos(b) * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)] for b in np.radians([-86, -55, -20, 20, 55, 86])], mat, 80)


def ball_bearing(c, x0, x1, r0, r1, n, steel, cage):
    """An inner and an outer race with a groove, balls, and their cage."""
    mid, high, b = (r0 + r1) / 2, (x1 - x0) / 2, min((r1 - r0) * .3, (x1 - x0) * .36)
    x, t, e = (x0 + x1) / 2, (r1 - r0) * .27, .006
    groove = [(x + b * .8 * k, .6 * b * (1 - abs(k))) for k in (-1, -.5, 0, .5, 1)]
    parts = [tube(c, [(x0, r0), (x1, r0), (x1, r0 + t)] + [(q, r0 + t - d * .6) for q, d in groove[::-1]] + [(x0, r0 + t)], steel, 72)]
    parts += [tube(c, [(x0, r1 - t), *[(q, r1 - t + d * .6) for q, d in groove], (x1, r1 - t), (x1, r1 - e), (x1 - e, r1), (x0 + e, r1), (x0, r1 - e)], steel, 72)]
    parts += [dot(spot(c, x, mid, TAU * k / n), b, steel) for k in range(n)]
    return parts + [ring(c, x - b * .75, x - b * .55, mid - b * .45, mid + b * .45, cage), ring(c, x + b * .55, x + b * .75, mid - b * .45, mid + b * .45, cage)]


def roller_bearing(c, x0, x1, r0, r1, n, steel, cage, s=1):
    """A tapered roller bearing. Its wide end is toward x1, or toward x0 with s = -1."""
    f = lambda u: x0 + u * (x1 - x0) if s > 0 else x1 - u * (x1 - x0)
    d = r1 - r0
    parts = [tube(c, [(f(0), r0), (f(1), r0), (f(1), r0 + .5 * d), (f(.93), r0 + .5 * d), (f(.93), r0 + .4 * d), (f(.07), r0 + .22 * d), (f(0), r0 + .22 * d)][::s], steel, 64)]
    parts += [tube(c, [(f(.1), r0 + .7 * d), (f(.85), r0 + .88 * d), (f(.85), r1), (f(.1), r1)][::s], steel, 64)]
    for k in range(n):
        t = TAU * k / n
        parts.append(pipe([spot(c, f(.12), r0 + .46 * d, t), spot(c, f(.88), r0 + .64 * d, t)], [.19 * d, .22 * d], steel, 10))
    return parts + [ring(c, *sorted((f(.9), f(.95))), r0 + .5 * d, r0 + .74 * d, cage), ring(c, *sorted((f(.02), f(.07))), r0 + .3 * d, r0 + .56 * d, cage)]


def coil(a, b, r, turns, wire, mat, n=6, step=12):
    """A coil spring from a to b."""
    a, b = V(a, float), V(b, float)
    d = b - a
    w = d / np.linalg.norm(d)
    u = np.cross(w, (1, 0, 0)) if abs(w[0]) < .8 else np.cross(w, (0, 1, 0))
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    return pipe([a + d * t + r * (u * math.cos(TAU * turns * t) + v * math.sin(TAU * turns * t)) for t in np.linspace(0, 1, int(turns * step))], wire, mat, n)


def bevel(o, d, z, r, far, mat, deep=.62, hub=(.0, .0), start=0):
    """A straight bevel gear on the line d from o, where the lines of its teeth meet. `far`: how far out its large end is, `hub`: how far it goes on behind that, and its bore."""
    o, d = V(o, float), V(d, float)
    u = V((0, 1, 0)) if abs(d[1]) < .5 else V((1, 0, 0))
    v = np.cross(d, u)
    line = teeth(z, 2 * r / z, start, .8, 1.0, .05)
    at = lambda s, q, a, h=0: tuple(o + d * (far * s + h) + (u * math.cos(a) + v * math.sin(a)) * q * s)
    low = r * .62
    bore = max(hub[1], .0005)
    return loft('v', [[at(deep, q, a) for q, a in line], [at(1, q, a) for q, a in line], [at(1, low, a, hub[0]) for _, a in line], [at(1, bore, a, hub[0]) for _, a in line], [at(1, bore, a, -far * (1 - deep)) for _, a in line]], mat, 28, True)
