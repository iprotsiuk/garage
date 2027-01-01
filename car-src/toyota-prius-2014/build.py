# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the 3D model of the 2014 Prius Two: the outer body, the glass, the lights, the wheels, and the floor. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/build.py OUT_FOLDER [--pictures]

Then compress its files and put them on the car, as README.md says.

It writes base.glb (wheels, floor) and body.glb (the outer body). The skin is one smooth solid from skin.py, given by curves for the side, the top, the nose,
and the tail. The panels, the glass and the lights are cut from it along outlines, so they follow it when a curve changes.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import ball, block, curve as spline, join, loft, pipe, rounded, turned
from skin import *
from skimage.measure import marching_cubes

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

STEP = .09
gx, gy, gz = np.arange(-9.6, 9.61, STEP), np.arange(.8, 15.8, STEP), np.arange(REAR - .8, FRONT + .8, STEP)
grid = skin(gx[:, None, None], gy[None, :, None], gz[None, None, :])
even = lambda v: v / np.clip(np.sqrt(sum(g * g for g in np.gradient(v, STEP))), .6, 1.6)
inside = field(gx[:, None, None], gy[None, :, None], gz[None, None, :])
inside = even(inside + np.maximum(grid - inside - .17, 0))                         # the panels are thinner where something is pressed in, to leave room for the door trim
grid = even(grid)


def layer(depth, grid=grid):
    """The skin, moved inward by `depth`: points and triangles."""
    v, f, _, _ = marching_cubes(grid, -depth, spacing=(STEP,) * 3)
    v = v + [gx[0], gy[0], gz[0]]
    if not depth:                                                                   # pull the points onto the exact shape
        for _ in range(3):
            g = np.stack([skin(*(v + d).T) - skin(*(v - d).T) for d in np.eye(3) * .02], 1) / .04
            v -= g * (skin(*v.T) / np.maximum((g * g).sum(1), .3))[:, None]
    return v, f


# ---- materials
paint, dark, trim = m.material('paint', (.82, .83, .83), 0, .22), m.material('dark', (.018, .018, .02), 0, .85), m.material('trim_black', (.012, .012, .014), 0, .18)
glass, lens, red = m.material('glass', (.03, .045, .05), 0, .05), m.material('lens', (.75, .8, .84), 0, .04), m.material('red_lens', (.42, .004, .008), 0, .12)
amber, chrome, silver = m.material('amber_lens', (.7, .1, .002), 0, .2), m.material('chrome', (.78, .79, .81), 1, .12), m.material('rim', (.56, .57, .59), .3, .35)
rubber, steel = m.material('tire', (.02, .02, .021), 0, .9), m.material('steel', (.45, .45, .46), .9, .4)
silver_bowl = m.material('headlight_bowl', (.62, .64, .67), .45, .2)
bowl, plate = m.material('lamp_bowl', (.78, .8, .82), .15, .25), m.material('plate', (.75, .76, .78), 0, .5)
turn = m.material('turn_lens', (.75, .2, .015), 0, .2)
brake_lens = m.material('brake_lens', (.5, .42, .42), 0, .15)
blue = m.material('badge_blue', (.008, .05, .32), .3, .2)
for mat, a in ((glass, .42), (lens, .14)):
    mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a
    mat.surface_render_method = 'BLENDED'


def solid(name, v, f, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([m.at(*p) for p in v], [], [tuple(int(i) for i in q) for q in f])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def shell(name, d0, d1, mat, back=grid):
    (a, fa), (b, fb) = layer(d0), layer(d1, back)
    f = np.vstack([fa, fb[:, ::-1] + len(a)])
    o = solid(name, np.vstack([a, b]), f, mat)
    vol = sum(p.center.dot(p.normal) * p.area for p in o.data.polygons)
    if vol < 0:
        o.data.flip_normals()
    return o


def boolean(o, tool, how, keep=False):
    before = len(o.data.vertices)
    b = o.modifiers.new('b', 'BOOLEAN')
    b.object, b.operation, b.solver = tool, how, 'MANIFOLD'
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=b.name)
    if o.modifiers or not len(o.data.polygons) or how != 'UNION' and len(o.data.vertices) == before:
        raise SystemExit(f'STOPPED: a cut of {o.name} failed, changed nothing, or left nothing')
    if not keep:
        bpy.data.objects.remove(tool)
    return o


def copy(o, name):
    c = o.copy()
    c.data = o.data.copy()
    c.name = c.data.name = name
    bpy.context.scene.collection.objects.link(c)
    return c


def recolor(o, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    return o


# ---- outlines
def inset(p, d):
    """The outline moved inward by d. A side that is too short for that is left out, so that the outline never crosses itself."""
    p = np.array(p, float)
    if not d:
        return p
    p = p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > 1e-4]
    area = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
    e = np.roll(p, -1, 0) - p
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    base = p + np.stack([-e[:, 1], e[:, 0]], 1) * np.sign(area) * d                    # every side as a line: a point and a direction
    while True:
        f, g = np.roll(e, 1, 0), np.roll(base, 1, 0)                                # where each side meets the one before it
        cross = f[:, 0] * e[:, 1] - f[:, 1] * e[:, 0]
        w = base - g
        t = np.where(np.abs(cross) > 1e-3, (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / np.where(np.abs(cross) > 1e-3, cross, 1), (w * f).sum(1))
        q = g + f * t[:, None]
        long = ((np.roll(q, -1, 0) - q) * e).sum(1)
        if long.min() > 1e-4:
            return q
        keep = np.arange(len(e)) != long.argmin()
        e, base = e[keep], base[keep]


class Cut:
    """An outline and the direction in which it is pushed through the skin. `gap` makes it smaller all around."""
    def __init__(self, outline, d, lo, hi, u=None):
        self.o, self.lo, self.hi = np.array(outline, float), lo, hi
        self.d = np.array(d, float) / np.linalg.norm(d)
        self.u = np.array(u if u is not None else np.cross((0, 1, 0), self.d), float)
        self.u /= np.linalg.norm(self.u)
        self.v = np.cross(self.d, self.u)

    def tool(self, gap=0, flip=False):
        q = inset(self.o, gap)
        n = len(q)
        v = np.vstack([q[:, :1] * self.u + q[:, 1:] * self.v + self.d * k for k in (self.lo, self.hi)])
        if flip:
            v = v * [-1, 1, 1]
        o = solid('tool', v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], dark)
        import bmesh
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(o.data)
        b.free()
        return o


side = lambda p, lo=3.5, hi=10.5: Cut([(-z, y) for z, y in p], (1, 0, 0), lo, hi, (0, 0, -1))
above = lambda p, lo, hi=20: Cut([(x, -z) for x, z in p], (0, 1, 0), lo, hi, (1, 0, 0))
ahead = lambda p, lo=5, hi=12: Cut(p, (0, 0, 1), lo, hi, (1, 0, 0))
behind = lambda p, lo=32.5, hi=40: Cut([(-x, y) for x, y in p], (0, 0, -1), lo, hi, (-1, 0, 0))


def slant(points, d, lo, hi, times=2):
    c = Cut([(0, 0)], d, lo, hi)
    c.o = rounded([(np.dot(p, c.u), np.dot(p, c.v)) for p in points], times)
    return c


along = lambda *p: [tuple(q) for q in spline(p, .3)]                                 # points on a smooth line
both = lambda p: p + [(-x, y) for x, y in p[::-1] if x > 0]
arc = lambda z, y, r, a, b, n=24: [(z + r * math.cos(t), y + r * math.sin(t)) for t in np.radians(np.linspace(a, b, n))]

WINDOWS = rounded([(-1.6, 9.24), (-1.8, 9.1), (-2.4, 9.15), (-5, 9.47), (-9.6, 9.85), (-15.4, 10.34), (-19.6, 10.7), (-24.7, 10.97), (-26, 11.08), (-26.3, 11.18), (-27.2, 12.15), (-27.33, 12.4), (-27.15, 12.68), (-26.3, 12.97), (-24.7, 13.38), (-23, 13.75), (-21, 14.07), (-18.3, 14.33), (-16.5, 14.38), (-15.3, 14.31), (-13.8, 14.12), (-12.4, 13.88), (-10.9, 13.52), (-9.45, 13.08), (-8, 12.52), (-6.58, 11.92), (-5.15, 11.27), (-3.35, 10.45), (-2.5, 9.97), (-1.87, 9.52)], 2, .14)
PILLAR = [(-15.63, 2.87), (-15.47, 3.75), (-15.27, 5.4), (-15.18, 7.6), (-15.2, 8.2), (-15.32, 9.26), (-15.48, 10.31), (-15.6, 11)]
DOOR_F = rounded([(-4.6, 9.9), (-4.55, 9.42), (-4.38, 8.45), (-4.33, 7.5), (-4.33, 5.85), (-4.43, 4.4), (-4.55, 3.5), (-4.7, 2.95), (-5.1, 2.72), (-9.7, 2.75), *PILLAR, (-14, 11), (-8, 10.4)], 1, .08)
DOOR_R = rounded([*PILLAR[::-1], (-18, 2.94), (-21.3, 3.04), (-22.1, 3.25), (-22.57, 3.72), (-22.72, 4.2), (-23.14, 5.25), (-23.95, 6.65), (-24.85, 7.95), (-25.2, 8.75), (-25.34, 9.5), (-25.25, 10.15), (-24.8, 10.95), (-24.5, 11.6), (-20, 11.5)], 1, .08)
PANES = {'front_quarter_glass': [(0, 8), (-6.15, 8), (-6.15, 9.4), (-6.5, 12.5), (0, 12.5)], 'front_door_glass': [(-6.55, 9.6), (-14.75, 10.4), (-15.38, 13.74), (-13.84, 13.65), (-12.4, 13.45), (-10.9, 13.15), (-8, 12.25), (-6.95, 11.8)],
         'rear_door_glass': [(-16.4, 10.5), (-23.2, 10.95), (-23.42, 12.8), (-22.9, 13.5), (-22.26, 13.72), (-19.66, 13.97), (-16.72, 14.03)], 'rear_quarter_glass': [(-25.05, 10.6), (-29, 10.6), (-29, 14), (-23.4, 14)]}
FRAME_GAPS = [[(-15.45, 10.1), (-15.5, 10.1), (-16.15, 14.6), (-16.1, 14.6)], [(-24.78, 10.8), (-24.83, 10.8), (-23.05, 14.2), (-23, 14.2)]]             # the edges of the doors in the black frames
EDGE = {'rear_quarter_glass': .1, 'front_quarter_glass': .3}                         # how wide the black border of a window is
HOOD_LINE = both([*along((0, 7.41), (1, 7.39), (2, 7.32), (3, 7.19), (4, 6.99), (4.81, 6.69), (5.22, 6.45)), (5.47, 5.97), (5.75, 5.41), (6.26, 4.62), (6.68, 3.97), *along((6.87, 3.56), (7.02, 2.0), (7.13, .7), (7.15, -.1), (7.08, -.42), (6.83, -.84)), *along((6.6, -.72), (5.4, -.2), (3.67, .22), (2, .45), (0, .54))])
COWL = both([(0, .54), (2, .45), (3.67, .22), (5.4, -.2), (6.83, -.84), (6.98, -1.05), (6.95, -1.5), (5.4, -.88), (3.6, -.48), (2, -.27), (0, -.2)])
SHIELD = both([(0, -.2), (2, -.27), (3.6, -.48), (5.4, -.88), (6.95, -1.5), (6.97, -2), (6.86, -3), (6.66, -4.9), (6.36, -6.9), (5.95, -9.2), (5.88, -9.5), (5.6, -9.42), (2.9, -9.62), (0, -9.75)])
HATCH_TOP = both([(0, -24.95), (2.5, -24.88), (4.4, -24.72), (5.5, -24.6), (5.62, -26.5), (5.68, -29), (5.7, -32), (5.68, -33), (5.68, -37), (0, -37)])
HATCH_GLASS = both([(0, -26.45), (3, -26.36), (5.38, -26.1), (5.46, -26.9), (5.5, -29.3), (5.52, -32.3), (3, -32.5), (0, -32.6)])
HATCH_BACK = both([(0, 13), (5.68, 13), (5.68, 7.4), (5.26, 7.15), (4.85, 6.92), (4.6, 6.79), (4.3, 6.73), (4, 6.71), (0, 6.72)])
LOW_GLASS = both([(0, 11.7), (5.6, 11.7), (5.62, 9.93), (3, 9.97), (1.6, 10), (.8, 10.12), (0, 10.16)])
HEADLIGHT = slant([(7.62, 8.54, 2.15), (7.5, 8.5, 2.65), (7.4, 8.4, 3.2), (7.3, 8.3, 3.63), (7.08, 8.25, 4.19), (6.9, 8.23, 4.49), (6.8, 8.27, 4.49), (6.86, 8.55, 3.63), (6.68, 8.5, 3.98), (6.26, 8.4, 4.62), (5.75, 8.22, 5.41), (5.47, 8.02, 5.97), (5.28, 7.82, 6.4), (5.16, 7.52, 6.82), (4.95, 7.01, 7.27), (4.74, 6.53, 7.6), (4.79, 6.43, 7.61), (4.87, 6.42, 7.58), (5.15, 6.47, 7.42), (5.75, 6.57, 7.02), (6.5, 6.65, 6.52), (7.15, 6.72, 6.04), (7.6, 6.8, 5.72), (7.93, 6.95, 5.13), (8.04, 7.26, 4.57), (8.02, 7.6, 3.8), (7.93, 8, 3), (7.75, 8.35, 2.35)], (.62, .3, .72), 7, 14, 1)
TAILLIGHT = slant([(5.7, 11.75, -32.93), (5.85, 11.68, -32.7), (6.46, 11.17, -32.02), (7.1, 10.5, -30.95), (7.25, 10.36, -31), (7.74, 9.17, -31.7), (7.73, 8.4, -32.5), (7.62, 7.79, -32.95), (7.45, 7.63, -33.02), (6.5, 7.48, -33.37), (5.7, 7.41, -33.74)], (.6, .05, -.8), 26.5, 36, 1)
# the bay's side of the headlight: its housing ends here, against the bay's inner panel
LAMP_END = [(6.77, 3.27), (6.37, 3.77), (5.87, 4.47), (5.32, 5.32), (4.92, 6.07), (4.72, 6.52), (4.6, 7.0), (3.0, 7.0), (3.0, 1.0), (6.77, 1.0)]
VALANCE = both([(0, 3.76), (3.3, 3.71), (5.6, 3.6), (6.24, 3.56), (6.7, 3.28), (7.34, 3.13), (7.9, 2.85), (8.25, 2.5), (9, 2.4), (9, 1), (0, 1)])
UPPER_GRILLE = rounded([(.8, 6.1), (1.1, 6.31), (1.46, 6.44), (2.44, 6.54), (3.43, 6.62), (3.94, 6.65), (3.68, 6.4), (3.29, 6.18), (2.43, 6.06), (1.33, 5.95), (.77, 5.93)], 1, .1)
LOWER_GRILLE = rounded(both([(0, 4.73), (3.87, 4.73), (4.85, 4.7), (5.05, 4.58), (5.32, 4.25), (5.66, 3.67), (5.92, 3.18), (6.11, 2.76), (6.26, 2.32), (6.36, 1.95), (6.4, 1), (0, 1)]), 1, .08)
GRILLE_HOLE = rounded(both([(0, 4.28), (4.55, 4.26), (4.9, 4.05), (5.35, 3.4), (5.62, 2.86), (5.5, 2.74), (3.8, 2.82), (0, 2.88)]), 2, .08)
FOG = slant([(x + .1, y, z - .075) for x, y, z in [(7.86, 5.14, 6.3), (7.45, 5.13, 6.65), (6.98, 5.05, 7.02), (7.08, 4.7, 7.12), (7.22, 4.03, 7.1), (7.3, 3.25, 7.05), (7.4, 3.13, 6.98), (7.67, 3.2, 6.74), (7.82, 3.48, 6.52), (7.9, 4.15, 6.42), (7.88, 4.7, 6.38)]], (.6, 0, .8), 6, 13, 1)
BUMPER_F = [(1, -1), (1, 5.4), (2.2, 6.13), (3.29, 6.69), (4.47, 7.22), (5.2, 7.5), (6.2, 7.95), (12, 8.2), (12, -1)]
BUMPER_R = [(-27.6, -1), (-27.6, 5.75), (-28.46, 6.62), (-28.96, 7), (-29.4, 7.22), (-31, 7.38), (-32.7, 7.53), (-40, 7.55), (-40, -1)]
FUEL = arc(-29.1, 8.68, .775, 0, 353, 48)
TOW = rounded([(4, 4.4), (4, 5.05), (4.06, 5.18), (4.2, 5.26), (4.5, 5.26), (4.7, 5.18), (4.8, 5.05), (4.86, 4.7), (4.87, 4.4)], 1, .2)      # the covers of the towing eye
STRIP = [(float(RAIL(z)) + d, z) for d, way in ((.15, 1), (-.15, -1)) for z in np.linspace(-9.5, -24.57, 24)[::way]]       # the black strip along the roof

# ---- the skin, cut into its parts. The gap between two panels is twice GAP
GAP = .022
rest = shell('body', 0, .22, paint, inside)
pane_skin, lens_skin, back_skin = shell('p', .06, .12, glass), shell('l', .0, .07, lens), shell('k', .75, .85, bowl)
tail_back, tail_wall = shell('k', .2, .26, bowl), shell('w', .08, .26, trim)          # the taillights are shallower
wall_skin, color_skin, tail_color = shell('w', .1, .9, trim), shell('c', .2, .27, red), shell('c', .11, .17, red)
for z, _ in WHEELS:                                                                # the wheel openings come first
    for flip in (False, True):
        ring = side(arc(z, HUB, ARCH, 0, 357, 120), 6.1, 11).tool(flip=flip)
        boolean(rest, ring, 'DIFFERENCE')


def take(name, cut, skin=None, flip=False, mat=None, gap=GAP):
    """The piece of the skin inside the outline, as a part of its own. The hole for it stays in the body."""
    global rest
    p = boolean(copy(skin or rest, name), cut.tool(gap, flip), 'INTERSECT')
    if skin is None or cut not in done:
        boolean(rest, cut.tool(0, flip), 'DIFFERENCE')
    if mat:
        p.data.materials.clear()
        p.data.materials.append(mat)
    return p


def housing(cut, flip, edge, mat=trim, back=None, side_walls=None):
    """The back of a light or a grille, with walls that reach forward to its edge. `edge`: how far the walls stand outside the outline."""
    walls = boolean(boolean(copy(side_walls or wall_skin, 'w'), cut.tool(-edge - .02, flip), 'INTERSECT'), cut.tool(.11 - edge, flip), 'DIFFERENCE')
    return boolean(copy(back or back_skin, 'k'), cut.tool(.03 - edge, flip), 'INTERSECT'), recolor(walls, mat)


def seal(cut, flip, mat, wide=.085):
    """The rubber edge around a lens."""
    return recolor(boolean(boolean(copy(lens_skin, 's'), cut.tool(GAP, flip), 'INTERSECT'), cut.tool(wide, flip), 'DIFFERENCE'), mat)


def inlay(outline, mat, under=None):
    """A colored piece just under the clear lens, on the left side."""
    return recolor(boolean(copy(under or color_skin, 'c'), outline.tool(), 'INTERSECT'), mat)


on_tail = lambda p, mat: inlay(behind(p, 32.42), mat, tail_color)
colors = {'headlight': [inlay(side([(2.84, 8.16), (4.18, 7.98), (4.82, 7.87), (5.02, 7.3), (4.71, 7.27), (4, 7.56)], 6.6), amber)],
          'taillight': [inlay(side([(-31.12, 10.36), (-31.5, 10.42), (-31.98, 10.05), (-32.25, 9.55), (-32.08, 9.45), (-31.5, 9.9)], 6.9), red, tail_color),
                        on_tail([(6, 11.05), (6.52, 10.79), (6.85, 10.43), (6.98, 10.12), (7.1, 9.71), (7.21, 9.16), (7.27, 8.47), (7.3, 7.93), (7.13, 7.93), (7.08, 8.48), (7.01, 9.17), (6.87, 9.88), (6.72, 10.22), (6.43, 10.53), (6, 10.73)], red),
                        on_tail([(6, 10.66), (6.39, 10.47), (6.67, 10.16), (6.81, 9.86), (6.95, 9.17), (7.02, 8.48), (7.07, 7.93), (6.86, 7.93), (6.86, 8.5), (6.79, 9.09), (6.71, 9.59), (6.57, 9.9), (6.3, 10.09), (6, 10.24)], red),
                        on_tail([(5.84, 7.9), (7.3, 7.9), (7.3, 7.73), (7.2, 7.6), (5.84, 7.52)], red),
                        on_tail([(5.88, 9.55), (6.6, 9.55), (6.68, 9.1), (6.72, 8.8), (5.88, 8.8)], turn)],
          'front_marker': [inlay(slant([(7.95, 5.2, 6.2), (6.9, 5.1, 7.1), (7.13, 4.33, 7.1), (7.95, 4.33, 6.3)], (.6, 0, .8), 6, 13, 0), turn)]}
done, parts = [], {}
parts['windshield'] = take('windshield', above(SHIELD, 9.4), pane_skin, gap=.01)
parts['cowl'] = take('cowl', above(COWL, 9), mat=dark, gap=.01)
lamp, wall, seals = {}, {}, {}
for flip, e in ((False, ''), (True, '_r')):
    rest_glass = side(WINDOWS)
    for n, slab in PANES.items():
        p = boolean(copy(pane_skin, n + e), rest_glass.tool(EDGE.get(n, .13), flip), 'INTERSECT')
        parts[n + e] = boolean(p, side(slab).tool(0, flip), 'INTERSECT')
    frame = boolean(copy(rest, 'window_trim' + e), rest_glass.tool(.01, flip), 'INTERSECT')
    for n, slab in PANES.items():
        t = boolean(rest_glass.tool(EDGE.get(n, .13), flip), side(slab).tool(0, flip), 'INTERSECT')
        boolean(frame, t, 'DIFFERENCE')
    for line in FRAME_GAPS:
        boolean(frame, side(line).tool(0, flip), 'DIFFERENCE')
    frame.data.materials.clear()
    frame.data.materials.append(trim)
    boolean(rest, rest_glass.tool(0, flip), 'DIFFERENCE')
    frame = join('window_trim' + e, [frame] + [recolor(boolean(copy(pane_skin, 'g'), side([(z + (.12 if k in (1, 2) else -.12) * (-1), y) for k, (z, y) in enumerate(line)]).tool(0, flip), 'INTERSECT'), dark) for line in FRAME_GAPS])
    parts['window_trim' + e] = frame
    for n, c in (('headlight', HEADLIGHT), ('taillight', TAILLIGHT)):
        parts[n + e] = take(n + e, c, lens_skin, flip, gap=.08)
        seals[n + e] = seal(c, flip, trim if n == 'headlight' else silver)
        if not flip:
            lamp[n], wall[n] = housing(c, False, 0, bowl if n == 'taillight' else silver_bowl, *((tail_back, tail_wall) if n == 'taillight' else ()))
            if n == 'headlight':
                for o in (lamp[n], wall[n]):
                    boolean(o, above(LAMP_END, 4).tool(), 'DIFFERENCE')
    parts['front_marker' + e] = take('front_marker' + e, FOG, lens_skin, flip, gap=.055)
    seals['front_marker' + e] = seal(FOG, flip, trim, .06)
    if not flip:
        lamp['front_marker'], wall['front_marker'] = housing(FOG, False, 0)
    parts['fuel_door' + e] = take('fuel_door', side(FUEL), flip=flip) if not flip else None
    ug = ahead(UPPER_GRILLE)
    lamp['ug' + e], wall['ug' + e] = housing(ug, flip, .08, dark)
    boolean(rest, ug.tool(0, flip), 'DIFFERENCE')
parts.pop('fuel_door_r')
parts['hood'] = take('hood', above(HOOD_LINE, 5.5))
hatch_glass, hatch_low = above(HATCH_GLASS, 11.2), behind(LOW_GLASS, 32.3)
parts['hatch_glass'] = take('hatch_glass', hatch_glass, pane_skin, gap=.01)
parts['hatch_low_glass'] = take('hatch_low_glass', hatch_low, pane_skin, gap=.01)
hatch = lambda g: boolean(above(HATCH_TOP, 11.0).tool(g), behind(HATCH_BACK, 32.3).tool(g), 'UNION')
p = boolean(copy(rest, 'tailgate'), hatch(GAP), 'INTERSECT')
boolean(rest, hatch(0), 'DIFFERENCE')
parts['tailgate'] = p
strips = [take('strip', above(STRIP, 12), flip=flip, mat=dark, gap=.004) for flip in (False, True)]
lg = ahead(LOWER_GRILLE)
grille_frame = take('grille_frame', lg, mat=trim)                                  # the black panel around the opening
hole = ahead(GRILLE_HOLE)
lamp['lg'], wall['lg'] = housing(hole, False, .08, dark)
boolean(grille_frame, hole.tool(0), 'DIFFERENCE')
tow = [take('tow', ahead(TOW), flip=flip, gap=.012) for flip in (False, True)]
finish_later = [grille_frame, *strips, *tow]
parts['rear_valance'] = take('rear_valance', behind(VALANCE, 30.3), mat=trim)
parts['front_bumper'] = take('front_bumper', side(BUMPER_F, -12, 12))
parts['rear_bumper'] = take('rear_bumper', side(BUMPER_R, -12, 12))
for flip, e in ((False, ''), (True, '_r')):
    parts['front_door' + e] = take('front_door' + e, side(DOOR_F), flip=flip)
    parts['rear_door' + e] = take('rear_door' + e, side(DOOR_R), flip=flip)
for o in (pane_skin, lens_skin, back_skin, wall_skin, color_skin, tail_color, tail_back, tail_wall):
    bpy.data.objects.remove(o)
parts['body'] = rest
# the skin is open below, where under.py puts the under covers, and between the side sills
for n, z in (('body', (-3.72, 7.4)), ('front_bumper', (-3.72, 7.4))):
    boolean(parts[n], block((-6.1, 6.1), (.5, 2.6), z, dark, .05), 'DIFFERENCE')
boolean(parts['body'], block((-7, 7), (.5, 2.1), (-22.7, -4.4), dark, .02), 'DIFFERENCE')



PRESSED = ('front_door', 'front_door_r', 'rear_door', 'rear_door_r', 'front_bumper', 'tailgate')
name = lambda o: o.name.split('.')[0]


def finish(o, ratio):
    """Fewer triangles where the skin is flat, and shading that follows the exact shape."""
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = ratio
    q = np.array([(p.co.x, p.co.z, -p.co.y) for p in o.data.vertices])
    deep = np.stack([pressed(*(q + e).T) for e in np.vstack([np.eye(3), -np.eye(3), np.zeros((1, 3))]) * .1])
    bend = np.ptp(deep, axis=0) > .002                                             # where something is pressed in, every point stays
    if bend.any() and name(o) in PRESSED:
        free = o.vertex_groups.new(name='free')
        free.add([int(i) for i in np.flatnonzero(~bend)], 1, 'REPLACE')
        d.vertex_group = 'free'
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=d.name)
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=.002)
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    b.to_mesh(o.data)
    b.free()
    me = o.data
    v = np.array([p.co for p in me.vertices])
    app = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    g = slope(app)
    g = np.stack([g[:, 0], -g[:, 2], g[:, 1]], 1)
    me.validate()
    normals = np.zeros((len(me.loops), 3))
    for p in me.polygons:
        p.use_smooth = True
        n = np.array(p.normal)
        for i in p.loop_indices:
            s = g[me.loops[i].vertex_index]
            k = float(n @ s)
            normals[i] = s if k > .35 else -s if k < -.35 else n
    me.normals_split_custom_set(normals.tolist())


for n, o in parts.items():
    finish(o, .4 if n == 'front_bumper' else .3 if n == 'body' else .25 if 'door' in n else .4 if n in ('rear_bumper', 'tailgate', 'taillight', 'taillight_r') else .2)
for o in [*lamp.values(), *wall.values(), *seals.values(), *sum(colors.values(), []), *finish_later]:
    finish(o, .6)


def on_skin(x, y=None, z=None, way=1):
    """The missing coordinate of a point on the skin: from the outside in, along y, or along z forward (way 1) or rearward (-1)."""
    t = np.linspace(20, 0, 8001) if z is not None else np.linspace(12, 0, 4801)
    if z is not None and y is None:
        v = skin(np.full_like(t, x), t, np.full_like(t, z))
        return float(t[np.argmax(v < 0)])
    if y is not None and x is None:
        v = skin(t, np.full_like(t, y), np.full_like(t, z))
        return float(t[np.argmax(v < 0)])
    t = np.linspace(12, -10, 4401) if way > 0 else np.linspace(-38, -20, 3601)
    v = skin(np.full_like(t, x), np.full_like(t, y), t)
    return float(t[np.argmax(v < 0)])


def mirrored(o, name):
    """The same part for the other side of the car."""
    a, me = o.data, bpy.data.meshes.new(name)
    faces = [list(p.vertices)[::-1] for p in a.polygons]
    me.from_pydata([(-v.co.x, v.co.y, v.co.z) for v in a.vertices], [], faces)
    for mat in a.materials:
        me.materials.append(mat)
    normals = []
    for p, q in zip(a.polygons, me.polygons):
        q.material_index, q.use_smooth = p.material_index, True
        normals += [(-n.x, n.y, n.z) for n in (a.corner_normals[i].vector for i in reversed(p.loop_indices))]
    me.normals_split_custom_set(normals)
    c = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(c)
    return c


# ---- lights: a clear lens, and behind it a housing with its lamps
look = np.array((.25, .05, 1))
seat = lambda x, y, deep: (x, y, on_skin(x, y) - deep)
lift = lambda p, h: (p[0], p[1], p[2] + h)


def round_part(p, profile, mat, d=look, n=48):
    """Something round that looks along `d`: (radius, how far forward) along its outline."""
    d = np.array(d, float) / np.linalg.norm(d)
    u = np.cross((0, 1, 0), d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return loft('r', [[tuple(np.array(p) + r * (u * math.cos(a) + v * math.sin(a)) + d * h) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)] for r, h in profile], mat, 40)


def studs(corners, rows, columns, deep, r, mat):
    """Rows of small bumps between four corners: x, y."""
    a, b, c, d = np.array(corners, float)
    spots = [(a + (b - a) * u) * (1 - v) + (d + (c - d) * u) * v for v in np.linspace(0, 1, rows) for u in np.linspace(0, 1, columns)]
    return [ball(seat(x, y, deep), r, mat, look, .7) for x, y in spots]


low, high = seat(6.91, 7.42, .5), seat(5.74, 7.2, .42)
fin = [(6.5, 8.36, .22), (6.47, 8.1, .3), (6.43, 7.7, .3), (6.38, 7.3, .3), (6.34, 6.95, .26), (6.31, 6.68, .16)]                      # stands between the two lamps
fin = loft('f', [[(x + a, y, on_skin(x, y) - d + b) for a, b in ((-.06, -.6), (-.04, .08), (.04, .08), (.06, -.6))] for x, y, d in fin], silver_bowl)
inner = [(x + .02, y, z + .02) for (x, z), y in zip(LAMP_END, (8.45, 8.4, 8.25, 7.95, 7.55, 7.2, 7.0))]                      # the wall on the bay's side
inner = loft('i', [[(x, y, z), (x + .03, y, z + .03), (x + .03, y - 1.3, z + .03), (x, y - 1.3, z)] for x, y, z in inner], silver_bowl)
shelf = [(x, y, on_skin(x, y) - .3) for x, y in ((6.3, 7.9), (6.05, 7.86), (5.75, 7.78), (5.5, 7.66), (5.36, 7.56))]                     # under the row of daytime lights
shelf = loft('s', [[(x, y - .03, z - .4), (x, y - .03, z + .08), (x, y + .03, z + .1), (x, y + .05, z - .4)] for x, y, z in shelf], silver_bowl)
parts['headlight_housing'] = join('headlight_housing', [recolor(lamp['headlight'], silver_bowl), wall['headlight'], *colors['headlight'], fin, inner, shelf,
    round_part(low, [(.02, -.3), (.66, -.3), (.67, -.1), (.63, .0), (.56, -.0), (.5, -.08), (.47, -.13), (.02, -.13)], silver_bowl), round_part(low, [(.02, -.15), (.47, -.15), (.485, -.05), (.44, -.05), (.42, -.11), (.02, -.11)], trim),
    ball(lift(low, -.08), .43, glass, look, .45),
    round_part(high, [(.02, -.5), (.58, -.5), (.58, .02), (.54, .04), (.5, -.04), (.43, -.18), (.31, -.3), (.17, -.37), (.02, -.38)], chrome), ball(lift(high, -.3), .12, lens, look, 2.2), ball(lift(high, -.06), .1, silver_bowl, look, .6)] +
    [round_part(seat(x, y, .22), [(.01, -.1), (.075, -.1), (.075, .02), (.05, .02), (.045, -.02), (.01, -.02)], trim, look, 4) for x, y in ((6.22, 8.02), (6.02, 7.99), (5.82, 7.93), (5.63, 7.83), (5.47, 7.7))] +
    studs([(6.38, 8.36), (5.95, 8.2), (5.68, 7.98), (6.3, 8.12)], 3, 6, .2, .05, lens))
clear = [(y, float(np.interp(y, [7.98, 8.5, 9, 9.5, 9.76, 9.96, 10.12], [6.79, 6.75, 6.7, 6.62, 6.5, 6.28, 5.95]))) for y in np.arange(8.02, 10.1, .065)]
clear = [loft('g', [[(x, y + a, on_skin(x, y, way=-1) + b) for a, b in ((-.032, .24), (-.03, .18), (0, .14), (.03, .18), (.032, .24))] for x in np.linspace(5.86, w, 7)], bowl) for y, w in clear if not 8.78 < y < 9.56]
parts['taillight_housing'] = join('taillight_housing', [lamp['taillight'], wall['taillight']] + colors['taillight'] + clear)
fx, fy = 7.55, 3.75
parts['front_marker_housing'] = join('front_marker_housing', [recolor(lamp['front_marker'], silver_bowl), wall['front_marker'], *colors['front_marker']] + [round_part((fx, y, on_skin(fx, y) - .5), [(.01, -.2), (.2, -.2), (.2, .06), (.17, .06), (.1, -.08), (.01, -.1)], silver_bowl, (.6, 0, .8), 24) for y in (4.05, 3.6)])
for n in ('headlight', 'taillight', 'front_marker'):
    parts[n + '_housing_r'] = mirrored(parts[n + '_housing'], n + '_housing_r')
    for e in ('', '_r'):
        parts[n + e] = join(n + e, [parts[n + e], seals[n + e]])

# ---- grilles, badges, spoiler, trim
bars = []
for y in (3.12, 3.4, 3.68, 3.96):
    w = float(np.interp(y, [2.8, 3.4, 4.05], [5.6, 5.3, 4.85]))
    bars.append(loft('g', [[(x, y + a, on_skin(abs(x), y) - .3 + b) for a, b in ((-.06, -.3), (-.07, .02), (-.03, .07), (.04, .03), (.05, -.3))] for x in np.linspace(-w, w, 41)], dark))
parts['lower_grille'] = join('lower_grille', [recolor(lamp['lg'], dark), wall['lg'], grille_frame] + bars)
parts['upper_grille'] = join('upper_grille', [recolor(lamp['ug'], dark), recolor(lamp['ug_r'], dark), wall['ug'], wall['ug_r']] +
                             [loft('g', [[(s * x, 6.2 + h + (x - 1) * .09 + a, on_skin(x, 6.25 + h) - .28 + b) for a, b in ((-.03, -.4), (-.035, .02), (.03, .02), (.035, -.4))] for x in np.linspace(.8, 3.75 + h, 14)], trim) for s in (1, -1) for h in (-.08, .1)])
parts['front_bumper'] = join('front_bumper', [parts['front_bumper'], *tow])
parts['body'] = join('body', [parts['body'], *strips])
lip_top, lip_low = curve((0, 2.77), (2, 2.76), (3.9, 2.69), (5, 2.55), (5.8, 2.4)), curve((0, 2.3), (3.9, 2.36), (5.8, 2.22))
lip = []                                                                           # the painted blade under the grille
for x in np.linspace(-5.78, 5.78, 61):
    a, b, z = float(lip_low(abs(x))), float(lip_top(abs(x))), on_skin(abs(x), 2.6)
    lip.append([(x, a + .02, z - .5), (x, a, z - .1), (x, a + .05, z + .07), (x, a + (b - a) * .35, z + .15), (x, a + (b - a) * .75, z + .13), (x, b - .02, z + .03), (x, b, z - .06), (x, b - .02, z - .4)])
parts['front_lip'] = loft('front_lip', lip, paint, 50)


def badge(name, x, y, way, r):
    """The oval maker's badge: a blue plate and three rings."""
    z, tilt = on_skin(x, y, way=way), (on_skin(x, y + .3, way=way) - on_skin(x, y - .3, way=way)) / .6
    spot = lambda a, b, h: (x + a * way, y + b, z + tilt * b + way * h)
    plate = loft('q', [[spot(r * k * math.cos(t), r * .7 * k * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for k, h in ((.95, -.12), (.97, .03), (.9, .05))], blue)
    oval = lambda a, b, cx, cy: loft('q', [[spot(cx + (a + c) * math.cos(t), cy + (b + c) * math.sin(t), h) for c, h in ((-.045, .03), (-.03, .1), (.03, .1), (.045, .03))] for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], chrome, closed=True)
    return join(name, [plate, oval(r, r * .7, 0, 0), oval(r * .36, r * .62, 0, 0), oval(r * .7, r * .2, 0, r * .28)])


parts['front_badge'] = badge('front_badge', 0, 6.44, 1, .78)
parts['rear_badge'] = badge('rear_badge', 0, 9.48, -1, .72)
START, LIP = -31.9, -35.25                                                         # where the black shelf leaves the sloped glass, and where its lip is in the middle
lip_z = lambda x: LIP + 1.95 * (abs(x) / 5.64) ** 2.3
lip_y = lambda x: 11.92 - .2 * (abs(x) / 5.64) ** 2.5
rows = []
for x in np.linspace(-5.64, 5.64, 61):                                             # at the glass the shelf follows the skin, and its lip hangs over the upright glass
    foot, top, edge, y = on_skin(abs(x), z=START), [], lip_z(x), lip_y(x)
    for u, h in ((0, -.1), (.03, .03), (.15, .03), (.3, .02), (.5, .01), (.7, 0), (.88, 0), (.97, -.02)):
        k = u ** .85
        top.append((x, foot + (y - foot) * k + h + .1 * math.sin(math.pi * k), START + (edge - START) * u))
    wall_z = float(TAIL_PLAN(abs(x))) + 1.52
    rows.append(top + [(x, y - .07, edge), (x, y - .2, edge + .03), (x, y - .27, edge + .1), (x, y - .3, edge + .3), (x, min(y - .42, 11.45), max(wall_z - .02, edge + .35)), (x, y - .5, wall_z + .35), (x, y - .15, wall_z + 1)])
parts['spoiler'] = loft('spoiler', rows, trim, 50)
brake = [(x, lip_y(x) - .31, lip_z(x) + .3) for x in np.linspace(-1.25, 1.25, 9)]
parts['high_brake_light'] = loft('high_brake_light', [[(x, y + a, z + b) for a, b in ((-.07, .2), (-.07, -.05), (.07, -.05), (.07, .2))] for x, y, z in brake], brake_lens)


# the lettering of the badges: the middle lines of the strokes, in a box of height 1. A third number rounds that corner
LOW, UP, MID = .12, .88, .5
GLYPHS = {'H': lambda l, r, c: [[(l, 0), (l, 1)], [(r, 0), (r, 1)], [(l, MID), (r, MID)]],
          'Y': lambda l, r, c: [[(l - .04, 1), (c, .42)], [(r + .04, 1), (c, .42)], [(c, .5), (c, 0)]],
          'B': lambda l, r, c: [[(l, MID), (l, UP), (r - .05, UP, .19), (r - .05, MID, .19), None], [(l, LOW), (l, MID), (r, MID, .19), (r, LOW, .19), None]],
          'R': lambda l, r, c: [[(l, 0), (l, UP), (r, UP, .22), (r, .42, .22), (l, .42)], [(r - .42, .42), (r, 0)]],
          'I': lambda l, r, c: [[(l, 0), (l, 1)]],
          'D': lambda l, r, c: [[(l, LOW), (l, UP), (r, UP, .3), (r, LOW, .3), None]],
          'S': lambda l, r, c: [[(r + LOW, UP), (l, UP, .2), (l, MID, .2), (r, MID, .2), (r, LOW, .2), (l - LOW, LOW)]],
          'N': lambda l, r, c: [[(l, 0), (l, 1)], [(l, 1), (r, 0)], [(r, 0), (r, 1)]],
          'E': lambda l, r, c: [[(r + LOW, UP), (l, UP), (l, LOW), (r + LOW, LOW)], [(l, MID), (r + .04, MID)]],
          'G': lambda l, r, c: [[(r + LOW, UP), (l, UP, .2), (l, LOW, .2), (r, LOW), (r, MID), (c, MID)]],
          'V': lambda l, r, c: [[(l, 1), (c, 0)], [(r, 1), (c, 0)]],
          'P': lambda l, r, c: [[(l, 0), (l, UP), (r, UP, .22), (r, .38, .22), (l, .38)]],
          'U': lambda l, r, c: [[(l, 1), (l, LOW, .2), (r, LOW, .2), (r, 1)]]}


def bent(path, closed):
    """The line with its marked corners cut round."""
    out, n = [], len(path)
    for i, q in enumerate(path):
        b = np.array(q[:2], float)
        if len(q) < 3:
            out.append(b)
            continue
        u, v = np.array(path[i - 1][:2]) - b, np.array(path[(i + 1) % n][:2]) - b
        u, v = (w / np.linalg.norm(w) * min(q[2], .49 * np.linalg.norm(w)) for w in (u, v))
        out += [b + u * (1 - t) ** 2 + v * t * t for t in np.linspace(0, 1, 7)]
    return np.array(out)


def stroke(path, half, place, mat, low, high, edge=.005):
    """A flat bar along a line, with its corners mitred. A slanted end is cut level."""
    closed = path[-1] is None
    p = bent(path[:-1] if closed else path, closed)
    n, rows = len(p), []
    for i in range(n):
        a = p[i] - p[i - 1] if closed or i else p[1] - p[0]
        b = p[(i + 1) % n] - p[i] if closed or i < n - 1 else a
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        side = np.array((-a[1] - b[1], a[0] + b[0]))
        side /= max(side @ (-a[1], a[0]), .3)
        if not closed and i in (0, n - 1) and min(abs(a[0]), abs(a[1])) > .05:
            side = np.array((-1 / a[1], 0))
        rows.append(place(np.array([(*(p[i] + side * w), h) for w, h in ((-half, low), (-half, high - edge), (edge - half, high), (half - edge, high), (half, high - edge), (half, low))])))
    return loft('k', [[tuple(q) for q in r] for r in rows], mat, 30, closed)


def lettering(text, x, y, high, place, mat, long, wide=1.3, gap=.22, heavy=.12, low=-.03, top=.03):
    """A word that starts at x, stands on y, and is `long`."""
    paths, at = [], 0
    for c in text:
        w = 2 * LOW if c == 'I' else wide
        paths += [(i, [q and (at + q[0], *q[1:]) for q in path]) for i, path in enumerate(GLYPHS[c](LOW, w - LOW, w / 2))]
        at += w + gap
    k = long / (at - gap)
    return join('k', [stroke([q and (x + q[0] * k, y + q[1] * high, *(r * high for r in q[2:])) for q in path], heavy * high, place, mat, low, top - .02 * high * i * heavy, min(.005, heavy * high * .3)) for i, path in paths])


def plaque(edge, place, mat, low, top, bevel=.012):
    """A flat piece with this outline and a bevelled edge."""
    p = np.array(edge, float)
    a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    a, b = (w / np.linalg.norm(w, axis=1, keepdims=True) for w in (a, b))
    m = np.stack([-a[:, 1] - b[:, 1], a[:, 0] + b[:, 0]], 1)
    m /= np.maximum((m * np.stack([-a[:, 1], a[:, 0]], 1)).sum(1), .4)[:, None]
    m *= np.sign((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum())
    return loft('q', [[tuple(q) for q in place(np.column_stack([p + m * d, np.full(len(p), h)]))] for d, h in ((0, low), (0, top - bevel), (bevel * .3, top - bevel * .3), (bevel, top))], mat, 40)


def on_body(face, a, b, n=9):
    """Puts flat things on the skin: `face` gives the point for a spot, right and up. Between a grid of such points it is a straight line, so `n` = 2 gives a flat piece."""
    from scipy.interpolate import RegularGridInterpolator
    us, vs = np.linspace(*a, n), np.linspace(*b, min(n, 5))
    lay = RegularGridInterpolator((us, vs), np.array([[face(u, v) for v in vs] for u in us]), bounds_error=False, fill_value=None)

    def place(q):
        e = q[:, :2]
        o, r, t = lay(e), lay(e + (.02, 0)) - lay(e - (.02, 0)), lay(e + (0, .02)) - lay(e - (0, .02))
        n = np.cross(r, t)
        return o + n / np.linalg.norm(n, axis=1, keepdims=True) * q[:, 2:]
    return place


rear = lambda u, v: (u, v, on_skin(abs(u), v, way=-1))
back = on_body(lambda a, b: rear(-a, b), (-5.4, -3.2), (8.98, 9.6))                 # the left half of the tailgate, seen from behind
right = on_body(lambda a, b: rear(-a, b), (4.28, 5.12), (9.11, 9.42), 2)
sign = bent([(4.28, 9.115, .03), (4.28, 9.42, .03), (4.49, 9.42), (4.505, 9.395), (4.575, 9.395), (4.59, 9.42), (5.115, 9.42, .13), (5.115, 9.115, .13), (4.59, 9.115), (4.575, 9.14), (4.505, 9.14), (4.49, 9.115)], True)
sway = lambda t: -.017 * math.sin(2 * math.pi * t) + .024 * (t - .5)                # the blue band: t from its upper to its lower end
band = lambda x, y, h, w: [(x + d * w + sway(t) * h / .305, y + h * (1 - t)) for d, way in ((-.5, 1), (.5, -1)) for t in np.linspace(0, 1, 21)[::way]]
parts['rear_letters'] = join('rear_letters', [lettering('PRIUS', -5.23, 9.17, .2, back, chrome, 1.8, 1.75, heavy=.13, top=.035), plaque(sign, right, silver, -.05, .042), plaque(band(4.885, 9.1155, .304, .095), right, blue, .0, .0445, .006)] +
                             [lettering(t, 4.35, y, .054, right, trim, n, heavy=.11, low=.03, top=.0455) for t, y, n in (('HYBRID', 9.324, .345), ('SYNERGY', 9.241, .43), ('DRIVE', 9.158, .275))])
for s, e in ((1, ''), (-1, '_r')):                                                  # level, on both sides
    flank = on_body(lambda a, b: (s * on_skin(None, b, -s * a), b, -s * a), (2.3, 4.2) if s > 0 else (-4.2, -2.3), (7.45, 7.95))
    x = 2.53 if s > 0 else -4.04
    tip = on_body(lambda a, b: (s * on_skin(None, b, -s * a), b, -s * a), (x + 1.32, x + 1.51), (7.6, 7.835), 2)
    drop = bent([(x + 1.32, 7.6, .02), (x + 1.32, 7.835, .02), (x + 1.51, 7.835, .1), (x + 1.51, 7.6, .1)], True)
    parts['side_letters' + e] = join('side_letters' + e, [lettering('HYBRID', x, 7.6, .2, flank, chrome, 1.27, top=.032), plaque(drop, tip, chrome, -.03, .034), plaque(band(x + 1.375, 7.6005, .234, .09), tip, blue, .0, .0365, .006)])
parts['plate_recess'] = join('plate_recess', [loft('q', [[(x * k, 8 + y * k, min(on_skin(0, 8.7, way=-1), on_skin(0, 7.3, way=-1)) + h + (y + .74) * .24) for x, y in rounded([(1.5, .74), (-1.5, .74), (-1.5, -.74), (1.5, -.74)], 1, .05)] for k, h in ((.98, .12), (1, .02), (1, -.02), (.98, -.03))], plate)])


# ---- mirrors, handles, antenna, wipers
egg = rounded([(8.02, 9.62), (7.98, 10.2), (8.01, 10.78), (8.25, 10.98), (8.75, 10.99), (9.3, 10.84), (9.8, 10.5), (10.04, 10.1), (9.98, 9.8), (9.62, 9.6), (8.8, 9.44), (8.2, 9.4)], 3, .2)
middle = np.array((8.85, 10.2))
ring = lambda k, z: [(x, y, z - .22 * (x - 8.9)) for x, y in middle + (egg - middle) * k]                      # the outer end stands further back
cap = loft('mirror', [ring(k, z) for k, z in ((.9, -6.62), (.955, -6.72), (.985, -6.72), (1, -6.66), (1, -6.4), (.985, -6.15), (.95, -5.93), (.88, -5.7), (.78, -5.52), (.64, -5.38), (.46, -5.29), (.25, -5.245), (.02, -5.235))], paint, 60)
rim = loft('q', [ring(k, z) for k, z in ((.5, -6.6), (.95, -6.6), (.95, -6.67), (.88, -6.67), (.87, -6.64), (.5, -6.64))], dark)
pane = loft('q', [ring(k, z) for k, z in ((.3, -6.62), (.87, -6.62), (.87, -6.655), (.3, -6.655))], chrome)
base = [(z, y, on_skin(None, y, z)) for z, y in rounded([(-4.95, 9.3), (-4.95, 8.95), (-5.15, 8.7), (-5.4, 8.66), (-5.62, 8.95), (-5.68, 9.3)], 1)]
foot = []                                                                          # from the door up into the housing
for k in np.linspace(0, 1, 9):
    c = k * k * (3 - 2 * k)
    foot.append([((x - .08) * (1 - c) + (8.55 + (y - 9) * .35 + .08) * c, y * (1 - c) + (9.72 + (y - 9) * .1) * c, z * (1 - c) + (-6 + (z + 5.3) * .95) * c) for z, y, x in base])
left = join('mirror', [cap, rim, pane, loft('q', foot, trim, 40)])
parts['mirror'], parts['mirror_r'] = left, mirrored(left, 'mirror_r')
for s, e in ((1, ''), (-1, '_r')):
    for n, (z, y) in zip(('front_door_handle', 'rear_door_handle'), HANDLES):
        face = max(float(on_skin(None, y, z + q)) for q in (-1.3, 1.3))
        grip = loft('h', [[(s * (face + u), y + a - .065 * q, z + q) for u, a in ((d - t, -w), (d - .02, -w), (d + .03, -w * .7), (d + .05, 0), (d + .03, w * .7), (d - .02, w), (d - t, w))] for q, d, w, t in ((1.17, -.02, .04, .1), (1.13, .06, .09, .15), (.95, .14, .12, .18), (.7, .18, .13, .1), (0, .22, .135, .1), (-.6, .2, .14, .1), (-.8, .19, .14, .24), (-1.08, .15, .13, .24), (-1.17, .06, .09, .15), (-1.2, -.02, .05, .1))], paint, 50)
        extra = [turned(s * (face + .16), y + .065 * 1.0, z - 1, [(.0, .001), (.045, .02), (.045, .06), (.02, .075), (-.04, .075)], steel, s, 20, False)] if n == 'front_door_handle' and s > 0 else []
        parts[n + e] = join(n + e, [grip] + extra)
r = on_skin(0, z=-23.5)
fin = [(-22.75, .03, .05), (-22.95, .16, .12), (-23.3, .2, .2), (-23.7, .2, .3), (-23.95, .17, .33), (-24.05, .1, .3)]
parts['antenna'] = join('antenna', [loft('n', [[(a * w, on_skin(0, z=z) + b * h - .05, z) for a, b in ((1, 0), (.85, .6), (.45, 1), (-.45, 1), (-.85, .6), (-1, 0))] for z, w, h in fin], trim, 60), pipe([(0, r + .2, -23.75), (0, r + .32, -23.95), (0, r + 1.62, -25.18)], [.09, .055, .05], trim)])
wipe = lambda pts, r: pipe([(x, on_skin(abs(x), z=z) + h, z) for x, z, h in pts], r, dark, 8)
sweep = []
for (px, pz), tip, a, b in (((.2, .12), (-3.9, -1.28), (-6.75, -2.0), (-1.1, -.75)), ((5.6, -.6), (.6, -1.12), (-2.4, -.95), (3.4, -1.3))):     # pivot, tip of the arm, both ends of the blade
    mix = lambda p, q, k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
    on = lambda q, h: (q[0], on_skin(abs(q[0]), z=q[1]) + h, q[1])
    line = [on(mix((px, pz), tip, k), .1 + .12 * math.sin(math.pi * k) ** .7) for k in np.linspace(0, 1, 12)]
    sweep += [loft('a', [[(x, y - .035, z - w), (x, y + .02, z - w), (x, y + .045, z), (x, y + .02, z + w), (x, y - .035, z + w)] for (x, y, z), w in zip(line, np.linspace(.1, .045, 12))], dark), pipe([on((px, pz), .0), on((px, pz), .16), on((px, pz), .18)], [.15, .14, .1], dark, 20)]
    ends = [on(mix(a, b, k), .035) for k in np.linspace(0, 1, 16)]
    sweep += [loft('b', [[(x, y - .03, z - .02), (x, y + .03, z - .045), (x, y + .055, z), (x, y + .03, z + .045), (x, y - .03, z + .02)] for x, y, z in ends], dark), pipe([line[-1], on(mix(a, b, .5), .08)], .05, dark, 8)]
parts['wipers'] = join('wipers', sweep)
arm = [on(q, h) for q, h in (((2.72, -32.3), .2), ((2.95, -32), .27), ((3.5, -31.2), .28), ((4.05, -29.9), .24), ((4.45, -28.4), .18), ((4.65, -27.4), .12))]
blade = [on((3.95 + .85 * k, -30.7 + 3.95 * k), .05) for k in np.linspace(0, 1, 14)]
parts['rear_wiper'] = join('rear_wiper', [pipe(arm, [.17, .2, .18, .13, .09, .06], trim, 14), pipe([on((2.72, -32.3), 0), on((2.72, -32.3), .2), on((2.72, -32.3), .3)], [.24, .23, .16], trim, 24), loft('b', [[(x - .07, y - .03, z), (x - .03, y + .07, z), (x + .03, y + .07, z), (x + .07, y - .03, z)] for x, y, z in blade], dark), pipe([arm[-1], blade[7]], .06, dark, 8)])

# ---- wheels: tire, rim with the five wide spokes of the cover, brake disc
def wheel(name, z, xc, s, e):
    x, w = xc + TIRE_W / 2, TIRE_W
    R, q = TIRE_R, RIM_R
    tread = [(-.12 * w, R - .03)]
    for g in (.3, .5, .7):
        tread += [(-(g - .025) * w, R), (-(g - .018) * w, R - .07), (-(g + .018) * w, R - .07), (-(g + .025) * w, R)]
    outline = [(-.14 * w, q - .02), (-.13 * w, q + .13), (-.03 * w, q + .2), (.0, q + .5), (-.02 * w, R - .4), (-.07 * w, R - .12)] + tread + [(-.88 * w, R - .03), (-.93 * w, R - .12), (-.98 * w, R - .4), (-w, q + .45), (-.97 * w, q + .1), (-.9 * w, q - .02)]
    tire = recolor(turned(x, HUB, z, outline, rubber, s, 72), rubber)
    tire.name = tire.data.name = name + '_tire' + e
    barrel = turned(x, HUB, z, [(-.26 * w, q), (-.2 * w, q + .03), (-.2 * w, q - .02), (-.27 * w, q - .07), (-.88 * w, q - .1), (-.93 * w, q + .05), (-.9 * w, q), (-.5 * w, q - .03)], dark, s, 72)
    q = 2.05                                                                       # the plastic cover: one disc with five openings that reach its edge, and a step behind them
    face = [(-.2 * w, .001), (-.2 * w, .5), (-.16 * w, 1.3), (-.1 * w, q - .06), (-.05 * w, q), (.0 * w, q), (.012 * w, q - .05), (-.0 * w, q - .14), (-.03 * w, 1.6), (-.055 * w, 1.1), (-.075 * w, .6), (-.08 * w, .3), (-.075 * w, .001)]
    cover = turned(x, HUB, z, face, silver, s, 90)
    step = turned(x, HUB, z, [(-.3 * w, 1.66), (-.3 * w, 1.72), (-.09 * w, 2.04), (-.035 * w, 2.045), (-.1 * w, 1.88), (-.2 * w, 1.66)], silver, s, 90)
    hole = np.array([(-13, 92), (-34, 104), (-52, 135), (-98, 210), (-155, 283), (-168, 316), (-166, 345), (-155, 429), (-60, 452), (36, 455), (72, 380), (86, 335), (72, 270), (47, 190), (24, 118), (8, 98)]) * .00443
    for k in range(5):
        c, d = math.cos(2 * math.pi * k / 5), math.sin(2 * math.pi * k / 5)
        ring = [(z - s * (a * c - b * d), HUB + a * d + b * c) for a, b in hole]      # seen from outside, both sides turn the same way
        boolean(cover, side(rounded(ring, 2, .2), x - 1, x + .5).tool(0, s < 0), 'DIFFERENCE')
    logo = turned(x, HUB, z, [(-.09 * w, .001), (-.09 * w, .25), (-.072 * w, .25), (-.066 * w, .22), (-.066 * w, .001)], silver, s, 40)
    ring = lambda a, b, dy: loft('q', [[(s * (x + u), HUB + dy + (b + c) * math.sin(t), z + (a + c) * math.cos(t)) for c, u in ((-.02, -.06 * w), (-.012, -.045 * w), (.012, -.045 * w), (.02, -.06 * w))] for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], chrome, closed=True)
    logo = [logo, ring(.2, .14, 0), ring(.07, .125, 0), ring(.14, .045, .055)]
    with bpy.context.temp_override(active_object=cover, object=cover, selected_objects=[cover], selected_editable_objects=[cover]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    nuts = [turned(x, HUB + .56 * math.sin(a), z + .56 * math.cos(a), [(-.4 * w, .001), (-.4 * w, .1), (-.2 * w, .1), (-.17 * w, .06), (-.165 * w, .001)], steel, s, 6) for a in [2 * math.pi * k / 5 + math.pi / 2 + s * .1 for k in range(5)]]
    hub = turned(x, HUB, z, [(-.45 * w, .001), (-.45 * w, .75), (-.36 * w, .75), (-.33 * w, .3), (-.18 * w, .28), (-.18 * w, .001)], dark, s, 40)
    join(name + '_rim' + e, [cover, step, barrel, hub, *logo] + nuts)
    disc = turned(x, HUB, z, [(-.52 * w, .001), (-.52 * w, 1.27), (-.63 * w, 1.27), (-.63 * w, .001)], steel, s, 48)
    a = np.radians(np.linspace(-35, 35, 9) + (180 if z == 0 else 0))
    cal = loft('c', [[(s * (x + u), HUB + r * math.sin(t), z + r * math.cos(t)) for u, r in ((-.42 * w, .85), (-.42 * w, 1.42), (-.76 * w, 1.42), (-.76 * w, .85))] for t in a], dark)
    axle = turned(x, HUB, z, [(-.38 * w, .001), (-.38 * w, .42), (-1.45 * w, .3), (-1.45 * w, .001)], dark, s, 24)
    join(name + '_brake' + e, [disc, cal, axle, turned(x, HUB, z, [(-.7 * w, .001), (-.7 * w, 1.5), (-.73 * w, 1.5), (-.73 * w, .001)], dark, s, 48)])


for name, (z, xc) in (('wheel_front', WHEELS[0]), ('wheel_rear', WHEELS[1])):
    for s, e in ((1, ''), (-1, '_r')):
        wheel(name, z, xc, s, e)

# ---- what is behind the wheels and under the car: liners, floor, axles. Estimates
liners = []
for z, _ in WHEELS:
    for s in (1, -1):
        a = np.radians(np.linspace(-19, 199, 44))
        liners.append(loft('l', [[(s * x, HUB + r * math.sin(t), z + r * math.cos(t)) for x, r in ((5.7, ARCH - .1), (8.44, ARCH - .1), (8.44, ARCH - .03), (5.62, ARCH - .03), (5.62, .001), (5.7, .001))] for t in a], dark))
join('wheel_liners', liners)
flat = lambda x0, x1, y0, y1, z0, z1, mat=dark, r=.12: block((x0, x1), (y0, y1), (z0, z1), mat, r)
join('floor', [flat(7.2, 7.8, 1.95, 2.2, -22, -5), flat(-7.8, -7.2, 1.95, 2.2, -22, -5), flat(-7.9, 7.9, 2.14, 2.35, -23.2, -3.75), flat(-5.62, 5.62, 2.7, 2.95, -33, -23), flat(-.9, .9, 2.3, 3.2, -21, -5), flat(-7.6, 7.6, 2.3, 9.1, -4.1, -3.8), flat(-6.9, 6.9, 2.3, 6.9, -24.4, -23.9), flat(-5.62, 5.62, 6.6, 6.9, -34, -24)] +
     [flat(-6.4, 6.4, HUB - .2, HUB + .25, -BASE - .3, -BASE + .3)])

BODY = [o.name for o in parts.values()]
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
if '--pictures' in sys.argv:
    for n, eye, look in (('front', (24, 13, 30), (0, 6, -11)), ('rear', (24, 14, -56), (0, 6, -15)), ('side', (75, 9, -13.2), (0, 7, -13.2))):
        m.picture(f'{out}/{n}.png', eye=eye, look=look, size=(700, 446))
for f, test in (('base', lambda n: n not in BODY), ('body', lambda n: n in BODY)):
    for o in bpy.context.scene.objects:
        o.select_set(o.type == 'MESH' and test(o.name))
    bpy.ops.export_scene.gltf(filepath=f'{out}/{f}.glb', use_selection=True, export_yup=True, export_apply=True)
    print(f, sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH' and test(o.name)), 'faces')
pts = np.array([v.co for k in ('body', 'front_bumper', 'rear_bumper') for v in parts[k].data.vertices])
print('body: width %.1f, height %.1f, length %.1f cm' % (np.ptp(pts[:, 0]) * 10, pts[:, 2].max() * 10, np.ptp(pts[:, 1]) * 10))
