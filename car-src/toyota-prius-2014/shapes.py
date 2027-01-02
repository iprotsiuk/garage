"""Simple solids that the build scripts share. Points are x, y, z in app units: 1 = 10 cm, x to the car's left, y up, z forward."""
import math
import model as m  # first: it brings bpy
import bpy
import numpy as np

V = np.array
unit = lambda d: V(d, float) / np.linalg.norm(d)


def join(name, parts):
    if len(parts) > 1:
        with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts):
            bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name
    return parts[0]


def rounded(p, times=3, r=.18):
    """The outline with its corners cut round, by at most `r` of each side."""
    p = np.array(p, float)
    for _ in range(times):
        a, b = p, np.roll(p, -1, 0)
        p = np.stack([a + (b - a) * r, b - (b - a) * r], 1).reshape(-1, 2)
        r = .25
    return p


def loft(name, rings, mat, angle=35, closed=False):
    n, k = len(rings[0]), len(rings)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j) for i in range(k if closed else k - 1) for j in range(n)]
    o = m.add(name, [m.at(*p) for r in rings for p in r], f + ([] if closed else [tuple(range(n)), tuple(range((k - 1) * n, k * n))]), mat)
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o


def block(x, y, z, mat, r=.15, lean=0):
    """A box with rounded upright and level edges. `lean` moves its top back."""
    w = min(1.4 * r, .49 * (x[1] - x[0]), .49 * (z[1] - z[0]))
    def ring(d):
        e, corners = max(w - d, .002), ((1, 1, 0), (0, 1, 90), (0, 0, 180), (1, 0, 270))
        return [(x[a] + (-1 if a else 1) * (d + e) + e * math.cos(t), z[b] + (-1 if b else 1) * (d + e) + e * math.sin(t)) for a, b, g in corners for t in np.radians(np.linspace(g, g + 90, 5))]
    t = lambda h: lean * (h - y[0]) / (y[1] - y[0])
    k = min(r, .49 * (y[1] - y[0]))
    return loft('b', [[(a, h, b - t(h)) for a, b in ring(d)] for h, d in ((y[0], r * .7), (y[0] + k * .3, r * .2), (y[0] + k, 0), (y[1] - k, 0), (y[1] - k * .3, r * .2), (y[1], r * .7))], mat)


def turned(x, y, z, profile, mat, s=1, n=48, closed=True):
    """Something round on an axis across the car: (outward, radius) along its outline."""
    return loft('t', [[(s * (x + u), y + r * math.sin(a), z + r * math.cos(a)) for u, r in profile] for a in np.linspace(0, 2 * math.pi, n, endpoint=False)], mat, closed=closed)


def lathe(c, d, profile, mat, n=48, flutes=0, deep=0, angle=35):
    """Something round on the line d from c: (along, radius) along its outline. `flutes` cuts that many flats into it, where `deep` is above 0."""
    d = np.array(d, float) / np.linalg.norm(d)
    u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .9 else np.cross(d, (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    n = flutes * 8 if flutes else n
    cut = lambda i: deep * abs(math.sin(math.pi * i / 8)) if flutes else 0
    return loft('l', [[tuple(np.array(c) + d * p[0] + (u * math.cos(t) + v * math.sin(t)) * max(p[1] - (cut(i) if len(p) > 2 else 0), .001)) for i, t in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False))] for p in profile], mat, angle)


def pipe(path, r, mat, n=12, angle=None):
    """A round solid along points, with one radius or one for each point. Along a curve it looks round with few sides too. A straight one can be a hexagon, and one with sharp corners is a bent wire: they keep their edges unless `angle` is given."""
    p, rings, a = np.array(path, float), [], None
    rad = r if hasattr(r, '__len__') else [r] * len(p)
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)) if a is None else a - d * (a @ d)
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        rings.append([tuple(p[i] + rad[i] * (a * math.cos(t) + b * math.sin(t))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    way = np.diff(p, axis=0) / np.maximum(np.linalg.norm(np.diff(p, axis=0), axis=1, keepdims=True), 1e-9)
    turns = np.degrees(np.arccos(np.clip((way[1:] * way[:-1]).sum(1), -1, 1)))
    bent = len(p) > 2 and .5 < turns.max() < 40
    return loft('p', rings, mat, angle or (360 / n + 4 if 4 < n < 11 and bent else 35))


def curve(points, step=.12):
    """Points along a smooth line through the given ones, about `step` apart."""
    q = np.array(points, float)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        k = max(2, int(np.linalg.norm(c - b) / step))
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(k) / k]
    return out + [q[-2]]


def ribbed(points, r, mat, pitch=.07, depth=.02, n=14):
    """Corrugated tube along a smooth line."""
    p = curve(points, pitch / 2)
    return pipe(p, [r - (depth if i % 2 else 0) for i in range(len(p))], mat, n)


def slab(top, down, mat, r=.1, bevel=.04, taper=0):
    """A solid under a flat outline in space. Its corners are round by `r`, its upper edge by `bevel`, and its foot is wider by `taper`. `down`: how far it reaches down."""
    p, k, out = np.array(top, float), len(top), []
    for i in range(k):
        a, b, c = p[i - 1], p[i], p[(i + 1) % k]
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        q = min(r, .45 * lu, .45 * lv)
        for t in np.linspace(0, 1, 5):
            out.append((1 - t) ** 2 * (b + u / lu * q) + 2 * t * (1 - t) * b + t * t * (b + v / lv * q))
    out = np.array(out)
    mid = out.mean(0)
    size = np.linalg.norm(out - mid, axis=1, keepdims=True)
    ring = lambda grow, y: [tuple(v) for v in out + (out - mid) / size * grow + (0, y, 0)]
    return loft('s', [ring(taper, -down), ring(0, -bevel), ring(-bevel * .3, -bevel * .3), ring(-bevel, 0)], mat)


def bolt(p, r, mat, up=(0, 1, 0), washer=1.45):
    """A hex bolt head with its flange at a point, pointing along `up`."""
    p, d, r = np.array(p, float), np.array(up, float) / np.linalg.norm(up), r * .72
    return join('n', [pipe([p - d * r * .3, p + d * r * .25], r * washer, mat, 18), pipe([p + d * r * .2, p + d * r * .95, p + d * r * 1.05], [r, r, r * .85], mat, 6)])


def tilt(objects, pivot, deg):
    """Turns objects around a line across the car through `pivot`: their front goes down."""
    a, c, s = np.array(pivot, float), math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for o in objects:
        for v in o.data.vertices:
            y, z = v.co.z - a[1], -v.co.y - a[2]
            v.co.z, v.co.y = a[1] + y * c - z * s, -(a[2] + y * s + z * c)
    return objects


def ball(p, r, mat, d=(0, 0, 1), flat=.6):
    d = np.array(d, float) / np.linalg.norm(d)
    u = np.cross((0, 1, 0), d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return loft('o', [[tuple(np.array(p) + r * math.cos(b) * (u * math.cos(a) + v * math.sin(a)) + d * r * flat * math.sin(b)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for b in np.radians([-88, -60, -30, 0, 25, 50, 70, 88])], mat, 60)


def smax(a, b, k=.05):
    """The larger of two distances, with a round edge of about `k` where they meet: what is inside both solids."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k / 4


def smin(a, b, k=.05):
    """What is inside either of two solids, with a hollow of about `k` where they meet."""
    return -smax(-a, -b, k)


def step(v, a, b):
    """0 before a, 1 after b, and smooth between them."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def outline(points, times=2, r=.18):
    """The distance to a flat outline as a function of its two directions, below 0 inside."""
    p = rounded(points, times, r) if times else np.array(points, float)
    q = np.roll(p, -1, 0)

    def far(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        shape, u, v = u.shape, u.ravel(), v.ravel()
        best, inside = np.full(len(u), 1e9), np.zeros(len(u), bool)
        for (ax, ay), (bx, by) in zip(p, q):
            ex, ey = bx - ax, by - ay
            t = np.clip(((u - ax) * ex + (v - ay) * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
            best = np.minimum(best, (u - ax - t * ex) ** 2 + (v - ay - t * ey) ** 2)
            if ay != by:
                inside ^= ((ay > v) != (by > v)) & (u < ex * (v - ay) / ey + ax)
        return (np.sqrt(best) * np.where(inside, -1, 1)).reshape(shape)
    far.points = p
    return far


def grown(edge, by):
    """The points of an outline moved outward by `by`."""
    p = edge.points
    way = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    out = np.stack([way[:, 1], -way[:, 0]], 1) / np.linalg.norm(way, axis=1)[:, None]
    return p + out * by * np.sign(((p - p.mean(0)) * out).sum())


def box(u, v, r=.05):
    """The outline of a rectangle, from its left and right and its low and high edge."""
    a, b, c, d = sum(u) / 2, sum(v) / 2, abs(u[1] - u[0]) / 2, abs(v[1] - v[0]) / 2
    r = min(r, c, d)

    def far(x, y):
        p, q = np.abs(x - a) - c + r, np.abs(y - b) - d + r
        return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
    far.points = np.array([(a + s * (c - r) + r * math.cos(g), b + t * (d - r) + r * math.sin(g)) for s, t, w in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for g in np.radians(np.linspace(w, w + 90, 5))])
    return far


def line(points):
    """The distance to a line through points, in the two directions of a surface."""
    p = np.array(points, float)

    def far(u, v):
        best = 1e9
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            t = np.clip(((u - ax) * (bx - ax) + (v - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            best = np.minimum(best, np.hypot(u - ax - t * (bx - ax), v - ay - t * (by - ay)))
        return best
    far.points = p
    return far


def prism(points, axis, lo, hi):
    """An outline pushed along x, y, or z. Its points are in the other two directions, in the order x, y, z."""
    import bmesh
    p, n, k = np.array(points, float), len(points), 'xyz'.index(axis)
    v = [m.at(*np.insert(q, k, h)) for h in (lo, hi) for q in p]
    me = bpy.data.meshes.new('cut')
    me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    o = bpy.data.objects.new('cut', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def carve(o, tool, how):
    """Cuts with the fast solver, and with the exact one where that can't work on the shape."""
    was = o.data.copy()
    for solver in ('MANIFOLD', 'EXACT'):
        c = o.modifiers.new('b', 'BOOLEAN')
        c.object, c.operation, c.solver = tool, how, solver
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=c.name)
        if len(o.data.polygons) and len(o.data.vertices) != len(was.vertices) and not o.modifiers:
            return
        o.modifiers.clear()
        o.data = was.copy()
    raise ValueError(f'a cut of {o.name} failed, or changed nothing')


# the left corner of the cargo area behind the wheel, from the front to the rear: x and z of the edge of the lid there. seats.py and trunk.py share it
CORNER = [(4.6, -29.5), (5.6, -30.34), (6.3, -30.83), (6.84, -31.24), (6.99, -31.6), (6.95, -32.5), (6.78, -32.76), (5.7, -33.18), (5.3, -33.35), (4.6, -33.35)]


REAR_TURN, REAR_LEAN = .5, .43                                                      # how much further forward the wall behind them is, outward and up


def rear_wall(x, y):
    """The flat wall behind those corners, in front of the taillights: how far forward it is. It leans in toward the top."""
    return -32.4 + REAR_TURN * (x - 5.72) + REAR_LEAN * (y - 9.1)


def seam(f, points, axis, lo, hi, mat, r=.011, place=None, closed=False, sink=.4):
    """A thin cord on the surface of f along points in two directions, found from `lo` toward `hi` along the third."""
    p = np.array(points, float)
    if closed:
        p = np.vstack([p, p[:1]])
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, way[-1], max(6, int(way[-1] / .13)))
    p = np.stack([np.interp(t, way, p[:, i]) for i in (0, 1)], 1)
    k, h = 'xyz'.index(axis), np.linspace(lo, hi, 900)
    q = np.insert(np.repeat(p, len(h), 0), k, np.tile(h, len(p)), 1)
    v = np.asarray(f(*q.T)).reshape(len(p), len(h)) < 0
    q = np.insert(p, k, h[v.argmax(1)] - math.copysign(r * (1 - sink), hi - lo), 1)[v.any(1)]
    return pipe(place(q) if place else q, r, mat, 6)


def sculpt(name, f, x, y, z, mat, cell=.06, keep=.3, place=None, cuts=()):
    """The solid where f(x, y, z) is below 0, inside a box. Its shading follows f, so that few triangles look round. `place` moves the finished points.
    `cuts`: (outline, axis, from, to, material) gives the piece inside an outline another material, or takes it out if that is None. With 'only' the rest goes."""
    from skimage.measure import marching_cubes
    ax = [np.arange(a - 2 * cell, b + 2.01 * cell, cell) for a, b in (x, y, z)]
    v = np.array(np.broadcast_to(f(ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]), [len(a) for a in ax]), float)
    for i in range(3):
        for j in (0, -1):
            np.moveaxis(v, i, 0)[j] = np.maximum(np.moveaxis(v, i, 0)[j], cell)
    if v.min() >= 0:
        raise ValueError(f'nothing is left of {name}')
    p, faces, _, _ = marching_cubes(v, 0, spacing=(cell,) * 3)
    p += [a[0] for a in ax]
    e = np.eye(3) * cell * .2
    slope = lambda q: np.stack([f(*(q + d).T) - f(*(q - d).T) for d in e], 1) / (.4 * cell)
    for _ in range(3):
        g = slope(p)
        p -= np.clip(g * (f(*p.T) / np.maximum((g * g).sum(1), .2))[:, None], -cell * .5, cell * .5)
    for i, (a, b) in enumerate((x, y, z)):
        p[:, i] = np.clip(p[:, i], a - 1.2 * cell, b + 1.2 * cell)
    me = bpy.data.meshes.new(name)
    me.from_pydata([m.at(*q) for q in p], [], [tuple(int(i) for i in t) for t in faces])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if sum(t.center.dot(t.normal) * t.area for t in me.polygons) < 0:
        me.flip_normals()
    if keep < 1:
        d = o.modifiers.new('d', 'DECIMATE')
        d.ratio = keep
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=d.name)
    pieces = [o]
    for edge, axis, lo, hi, stuff in cuts:
        tool = prism(getattr(edge, 'points', edge), axis, lo, hi)
        if stuff == 'only':
            carve(o, tool, 'INTERSECT')
            bpy.data.objects.remove(tool)
            continue
        if stuff:
            c = o.copy()
            c.data = o.data.copy()
            bpy.context.scene.collection.objects.link(c)
            carve(c, tool, 'INTERSECT')
            c.data.materials.clear()
            c.data.materials.append(stuff)
            pieces.append(c)
        carve(o, tool, 'DIFFERENCE')
        bpy.data.objects.remove(tool)
    for q in pieces:
        smooth(q, slope, place)
    return join(name, pieces)


def smooth(o, slope, place):
    """Moves the points with `place`, and gives them the shading of the exact shape."""
    if any(len(t.vertices) > 3 for t in o.data.polygons):
        d = o.modifiers.new('t', 'TRIANGULATE')
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=d.name)
    me = o.data
    me.validate()
    c = np.array([tuple(q.co) for q in me.vertices])
    app = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)
    g = slope(app)
    g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    if place:
        new = np.array(place(app))
        g = np.array(place(app + g * .01)) - new
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
        for q, r in zip(me.vertices, new):
            q.co = m.at(*r)
        me.update()
    g = np.stack([g[:, 0], -g[:, 2], g[:, 1]], 1)
    normals = np.zeros((len(me.loops), 3))
    for t in me.polygons:
        t.use_smooth, n = True, np.array(t.normal)
        for i in t.loop_indices:
            s = g[me.loops[i].vertex_index]
            normals[i] = s if n @ s > .6 else n
    me.normals_split_custom_set(normals.tolist())


def moved(o, by, name=None, flip=False):
    """A copy of an object, moved, and mirrored left to right with `flip`."""
    a, me = o.data, bpy.data.meshes.new(name or o.name)
    k = -1 if flip else 1
    me.from_pydata([m.at(k * v.co.x + by[0], v.co.z + by[1], -v.co.y + by[2]) for v in a.vertices], [], [list(p.vertices)[::k] for p in a.polygons])
    for mat in a.materials:
        me.materials.append(mat)
    normals = []
    for p, q in zip(a.polygons, me.polygons):
        q.material_index, q.use_smooth = p.material_index, True
        normals += [(k * n.x, n.y, n.z) for n in (a.corner_normals[i].vector for i in list(p.loop_indices)[::k])]
    me.normals_split_custom_set(normals)
    c = bpy.data.objects.new(name or o.name, me)
    bpy.context.scene.collection.objects.link(c)
    return c


def both(name, parts):
    """Joins the pieces for the car's left, and makes the same for the right."""
    moved(join(name, parts), (0, 0, 0), name + '_r', True)


def text(words, size, place, mat, thick=.006, wide=1.0):
    """Letters on a surface. `place` turns a spot, right and up from their middle, and a height into a point."""
    c = bpy.data.curves.new('k', 'FONT')
    c.body, c.size, c.align_x, c.align_y, c.extrude, c.resolution_u = words, size, 'CENTER', 'CENTER', thick, 2
    o = bpy.data.objects.new('k', c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    for v in me.vertices:
        v.co = m.at(*place(v.co.x * wide, v.co.y, v.co.z))
    me.materials.clear()
    me.materials.append(mat)
    o = bpy.data.objects.new('k', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def crate(c, x, y, z, mat, r=.1):
    """A block around the point c: each side is given as a distance from it."""
    return block((c[0] + x[0], c[0] + x[1]), (c[1] + y[0], c[1] + y[1]), (c[2] + z[0], c[2] + z[1]), mat, r)


def upright(x, z, profile, mat, n=36):
    """Something round that stands: (height, radius) along its outline."""
    return loft('u', [[(x + r * math.cos(a), y, z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)] for y, r in profile], mat)


def ring(c, r, d, mat, wide=.05, thick=.025, n=40):
    """A band around the line d."""
    d = V(d, float) / np.linalg.norm(d)
    u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .9 else np.cross(d, (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return loft('r', [[tuple(V(c) + d * a + (u * math.cos(t) + v * math.sin(t)) * (r + b)) for a, b in ((-wide, 0), (-wide, thick), (wide, thick), (wide, 0))] for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], mat, 30, True)


def cut(o, tool):
    b = o.modifiers.new('b', 'BOOLEAN')
    b.object, b.operation, b.solver = tool, 'DIFFERENCE', 'EXACT'
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=b.name)
    bpy.data.objects.remove(tool)


def frame_of(d):
    """Right and up for something that looks along d, with right level."""
    d = np.array(d, float) / np.linalg.norm(d)
    u = np.cross((0, 1, 0), d)
    u /= np.linalg.norm(u)
    return u, np.cross(d, u)


# the inner edge of the left headlight, and the height of the white panel that its mounts are bolted to
LAMP = [(6.83, 8.44, 3.33), (6.43, 8.42, 3.83), (5.93, 8.27, 4.53), (5.38, 8.0, 5.38), (4.98, 7.6, 6.13), (4.78, 7.26, 6.58)]
LAMP_BOLTS = [(6.42, 3.68), (5.64, 4.5)]
lamp_panel = lambda z: float(np.interp(z, (3.3, 3.83, 4.53, 5.3, 5.7, 5.95, 6.6), (8.04, 8.0, 7.86, 7.5, 7.1, 6.88, 6.84)))
