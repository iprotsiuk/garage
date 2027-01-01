# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "numpy"]
# ///
"""Builds the engine bay of the 2014 Prius Two. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/bay.py OUT_FOLDER

Then bake its shade, compress it, and put it on the car, as README.md says.

The places of what can be seen from above are measured in photos from several sides. What is hidden there is an estimate.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
import fuses
from shapes import ball, block, bolt, curve, join, loft, pipe, ribbed, slab, tilt

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array

black, dark, soot = m.material('plastic', (.028, .028, .03), 0, .5), m.material('dark', (.014, .014, .015), 0, .85), m.material('plastic_gray', (.075, .078, .082), 0, .6)
alloy, rough, steel = m.material('cast_alloy', (.45, .45, .44), .35, .42), m.material('cast_rough', (.3, .295, .28), .2, .6), m.material('steel', (.52, .52, .53), .5, .34)
silver, white, chrome = m.material('cover_silver', (.36, .37, .385), .4, .36), m.material('body_white', (.62, .63, .63), 0, .3), m.material('chrome', (.72, .73, .75), .8, .16)
orange, orange_dark, yellow = m.material('high_voltage', (.72, .1, .008), 0, .5), m.material('high_voltage_boot', (.62, .085, .01), 0, .6), m.material('yellow', (.75, .5, .01), 0, .45)
pink, tank, brown = m.material('coolant', (.7, .07, .17), 0, .28), m.material('tank', (.52, .5, .43), 0, .38), m.material('hose_brown', (.075, .06, .05), 0, .7)
rubber, paper, label, green = m.material('rubber', (.02, .02, .021), 0, .7), m.material('filter_paper', (.46, .41, .29), 0, .9), m.material('label_white', (.6, .6, .58), 0, .5), m.material('green', (.02, .3, .1), 0, .5)

# ---- the points that the rest is measured from
ENGINE = V((-1.95, 5.2, 1.25))                                                     # the middle of the engine block
GEARS = ENGINE + (3.95, -.6, .1)                                                   # the transaxle, to the left of the engine
CASE = ENGINE + (2.0, 2.41, 3.17)                                                  # the middle of the seam between the filter's case and its cap
INVERTER = GEARS + (1.2, 2.72, 3.08)                                               # the middle of the inverter's upper face
LEAN = 14.5                                                                        # the filter box and the inverter slope toward the front


def box(c, x, y, z, mat, r=.1):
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


def words(text, size, corner, right, up, mat, high=.012):
    """Raised letters that start at a corner and run along `right`."""
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.extrude, c.resolution_u, c.space_line = text, size, high / 2, 2, .85
    o = bpy.data.objects.new('t', c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    r, u = V(right, float) / np.linalg.norm(right), V(up, float) / np.linalg.norm(up)
    n = np.cross(r, u)
    for v in me.vertices:
        v.co = m.at(*(V(corner) + r * v.co.x + u * v.co.y + n * (v.co.z + high / 2)))
    me.materials.clear()
    me.materials.append(mat)
    o = bpy.data.objects.new('t', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def sticker(corners, mat, lines=6, ink=dark):
    """A label with rows of print. Corners: rear left, rear right, front right, front left as they are seen from the front of the car."""
    a, b, c, d = (V(p, float) for p in corners)
    n = np.cross(d - a, b - a)
    n *= .012 / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
    quad = lambda s0, s1, t0, t1, h0, h1, mat: loft('q', [[tuple((a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t + n * h) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))] for h in (h0, h1)], mat)
    return [quad(0, 1, 0, 1, -1, 1, mat)] + [quad(.06, .94 - .11 * ((i * 7) % 3), (i + .35) / lines, (i + .62) / lines, .8, 1.35, ink) for i in range(lines)]


def cut(o, tool):
    b = o.modifiers.new('b', 'BOOLEAN')
    b.object, b.operation, b.solver = tool, 'DIFFERENCE', 'EXACT'
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=b.name)
    bpy.data.objects.remove(tool)


def over_arch(parts):
    """The parts with their lower side cut round where the wheel arches are."""
    for o in parts:
        p = V([v.co for v in o.data.vertices])
        x, y, z = p[:, 0], p[:, 2], -p[:, 1]
        if np.abs(x).max() > 5.2 and np.hypot(np.maximum(y.min() - 3.07, 0), np.clip(0, z.min(), z.max())) < 3.7:
            cut(o, pipe([(-8, 3.07, 0), (8, 3.07, 0)], 3.7, o.data.materials[0], 96))
    return parts


# ---- the body around the bay
walls = []
for s in (1, -1):
    side = lambda a, b: tuple(sorted((s * a, s * b)))
    arch = [(3.07 + 3.66 * math.sin(a), 3.66 * math.cos(a)) for a in np.radians(np.linspace(0, 180, 37))]
    walls += [loft('w', [[(s * x, y + h, z) for x, h in ((5.2, 0), (7.0, 0), (7.0, .08), (5.2, .08))] for y, z in arch], white), block(side(5.15, 5.3), (4.3, 6.5), (-3.85, 6.4), white, .05), block(side(3.95, 4.55), (4.2, 5.2), (-3.85, 7.0), white, .12), block(side(4.4, 5.25), (4.6, 5.0), (-3.6, 3), white, .1),
              block(side(3.7, 4.4), (2.6, 7.0), (6.7, 7.0), white, .08)]
    walls += over_arch([block(side(7.05, 7.11), (6.2, 8.55), (-3.8, 2.4), white, .03), block(side(5.2, 7.0), (6.55, 7.9), (-3.85, -1.35), white, .15),
              upright(s * 5.78, -.38, [(6.4, 1.12), (7.8, 1.08), (8.15, 1.02), (8.3, .9), (8.36, .7), (8.36, .001)], white, 48), upright(s * 5.78, -.38, [(8.34, .5), (8.42, .5), (8.44, .42), (8.38, .36), (8.38, .3), (8.52, .26), (8.54, .1), (8.54, .001)], rough, 40)])
    walls += [bolt((s * (5.78 + .72 * math.cos(a)), 8.3, -.38 + .72 * math.sin(a)), .09, steel) for a in (.5, 2.6, 4.7)]
join('bay_body', walls)
# the white panels between the headlights and the bay, with a black strip along the lamp and the bumper's clips
LAMP = [(6.83, 8.44, 3.33), (6.43, 8.42, 3.83), (5.93, 8.27, 4.53), (5.38, 8.0, 5.38), (4.98, 7.6, 6.13), (4.78, 7.26, 6.58)]     # the inner edge of the headlight
steep = lambda z: float(np.interp(z, (3.7, 4.7), (.12, 1)))
for s in (1, -1):
    line = curve(LAMP, .2)
    rows = [[(s * (x - a), y - b, z - c) for a, b, c in ((.1, .03, .08), (.2, .1, .14), (.42, .55, .36), (.6, 1.1, .5), (1.0, 1.25, .62), (1.02, 1.3, .66), (.64, 1.16, .54), (.46, .58, .4), (.22, .14, .18), (.12, .08, .1))] for x, y, z in line]
    if s < 0:                                                                      # beside the coolant tank the panel stands steeper
        rows = [[(-(lx + (-q[0] - lx) * k), q[1], q[2]) for q in row] for row, (lx, _, lz) in zip(rows, line) for k in (float(np.interp(lz, (4.0, 5.0), (.3, 1))),)]
    else:                                                                          # and so does it beside the fuse box
        rows = [[(lx + (q[0] - lx) * steep(lz), q[1], lz + (q[2] - lz) * steep(lz)) for q in row] for row, (lx, _, lz) in zip(rows, line)]
    panel = [loft('w', rows, white, 40), pipe([(s * (x - .1), y - .02, z - .08) for x, y, z in line], .055, dark, 10)]
    for t in (.12, .42, .7):                                                       # brackets that hold the lamp, and holes in the panel
        x, y, z = line[int(t * len(line))]
        w = steep(z) if s > 0 else 1
        panel += [bolt((s * (x - .33 * w), y - .3, z - .24 * w), .075, steel, (-s * .8, .5, -.4)), slab([(s * (x - .12 * w), y - .1, z - .22 * w), (s * (x - .36 * w), y - .26, z - .38 * w), (s * (x - .36 * w), y - .26, z - .12 * w), (s * (x - .12 * w), y - .1, z + .04)][::s], .05, black, .05, .01), pipe([(s * (x - .56 * w), y - .78, z - .2 * w), (s * (x - .53 * w), y - .74, z - .18 * w)], .1, dark, 20)]
    panel += [upright(s * x, z, [(y, .16), (y + .05, .16), (y + .06, .1), (y + .2, .1), (y + .2, .001)], dark, 20) for x, y, z in ((4.42, 6.95, 5.45), (4.3, 7.05, 5.95))]
    join('bay_side_panel' + ('' if s > 0 else '_r'), panel)

# ---- the cowl: a trough under the windshield, with the air intake on the car's right side and the cover of the wipers' pivot
LIP = [(-5.77, .33), (-4.4, .8), (-2.94, 1.15), (-.84, 1.35), (1.1, 1.36), (2.64, 1.13), (4.3, .77), (5.71, .42)]
xs = np.linspace(-5.77, 5.71, 90)
edge = lambda x: float(np.interp(x, *zip(*LIP)))


def trough(x, z):
    """The height of the cowl's surface."""
    d = edge(x) - z
    return float(np.interp(d, (0, .1, .25, .5, 1.3, 1.9, 2.4), (9.34, 9.34, 9.22, 9.22, 9.36, 9.66, 9.72)))


rows = []
for x in xs:
    e = edge(x)
    zs = [-3.85, -1.6] + [e - d for d in (1.9, 1.6, 1.3, .9, .5, .35, .25, .17, .1, .03, 0)]
    ys = [9.1, 9.4] + [trough(x, z) for z in zs[2:-1]] + [9.24]
    rows.append([(x, y, min(z, e)) for z, y in zip(zs, ys)] + [(x, y - .05, z) for z, y in list(zip(zs, ys))[:0:-1]])
cowl = [loft('c', rows, black, 30), pipe(curve([(x, 9.4, edge(x) - .06) for x in np.linspace(-5.75, 5.7, 24)], .15), .085, rubber, 12)]
skirt = [x for x in np.linspace(-5.35, 3.02, 90)]
lip = lambda x: .27 * min(1, max(.02, (3.05 - x) / .5)) ** .5 * min(1, max(.1, (x + 5.45) / .4))      # how far the shelf in front of the seal reaches
cowl += [loft('c', [[(x, y, edge(x) + z * lip(x) / .34) for z, y in ((-.06, 9.3), (.0, 9.27), (.03, 9.2), (.06, 9.04), (.1, 9.0), (.3, 8.97), (.34, 8.93), (.345, 8.82), (.31, 8.82), (.29, 8.9), (.08, 8.94), (-.02, 9.1), (-.08, 9.22))] for x in skirt], black, 25)]
for x in (-4.6, -3.51, -2.27, -.97, -.18, .03, .48, 1.67):                         # upright gussets
    cowl += [loft('g', [[(x + w, y, edge(x) + z) for z, y in ((.02, 8.98), (.02, 9.24), (.06, 9.22), (.27, 8.99))] for w in (-.014, .014)], black, 20)]
for x in (-3.75, -2.51, -.87, .67, 2.07):                                          # slots with their clips
    cowl += [block((x - .1, x + .1), (8.96, 8.995), (edge(x) + .13, edge(x) + .24), dark, .01), block((x - .13, x + .13), (8.97, 9.02), (edge(x) + .235, edge(x) + .26), black, .01), block((x - .13, x - .1), (8.97, 9.02), (edge(x) + .12, edge(x) + .26), black, .01), block((x + .1, x + .13), (8.97, 9.02), (edge(x) + .12, edge(x) + .26), black, .01)]
spot = lambda x, z, h=0: (x, trough(x, z) + h, z)


def quad(a, b, c, d, u, v):
    """A point inside four corners, u along the first side and v toward the last."""
    p = (V(a) * (1 - u) + V(b) * u) * (1 - v) + (V(d) * (1 - u) + V(c) * u) * v
    return float(p[0]), float(p[1])


Q = ((-5.65, -.62), (-2.45, .22), (-2.5, .98), (-5.4, .24))                        # the air intake
frame = [quad(*Q, u, v) for u, v in [(u, 0) for u in np.linspace(0, 1, 9)] + [(1, .5)] + [(u, 1) for u in np.linspace(1, 0, 9)] + [(0, .5)]]
cowl += [pipe([spot(x, z, .03) for x, z in frame + frame[:1]], .04, black, 8)]
for v0, v1 in ((.07, .3), (.36, .6), (.66, .93)):
    for u in np.linspace(.03, .97, 44):
        a, b = quad(*Q, u, v0), quad(*Q, u, v1)
        cowl.append(pipe([spot(*a, .012), spot(*b, .012)], .02, dark, 4))
    cowl.append(pipe([spot(*quad(*Q, u, v1 + .03), .03) for u in np.linspace(.02, .98, 12)], .028, black, 8))
hump = [(.35, -.6), (1.2, -.95), (2.55, -.55), (2.42, .1), (2.05, .5), (1.65, .92), (1.25, .98), (.85, .4)]
gloss = m.material('trim_black', (.012, .012, .014), 0, .2)
cowl += [slab([(x, trough(x, z) + .3 - .1 * (z + .85) / 2, z) for x, z in hump][::-1], .3, gloss, .3, .1, .05), slab([(1.5, trough(1.7, .75) + .12, 1.0), (2.1, trough(1.7, .75) + .12, 1.0), (2.2, trough(1.7, .5) + .16, .35), (1.7, trough(1.7, .5) + .16, .3)], .1, dark, .15, .02), upright(1.85, .84, [(9.3, .17), (9.44, .17), (9.45, .1), (9.55, .1), (9.55, .001)], rubber, 24), bolt((1.85, 9.56, .84), .09, steel), pipe(curve([spot(.95, .15, .03), spot(.85, .6, .03), spot(.4, 1.0, .03), spot(-.35, 1.16, .03), spot(-1.6, 1.0, .03), spot(-2.4, .85, .03)]), .045, black, 8), pipe(curve([spot(-2.35, .3, .03), spot(-1.2, .55, .03), spot(-.2, .5, .03), spot(.6, -.1, .03)]), .035, black, 8)]
for x, z in ((-.6, 1.12), (3.0, .82)):
    y = trough(x, z)
    cowl += [upright(x, z, [(y - .02, .15), (y + .05, .15), (y + .06, .09), (y + .13, .085), (y + .13, .001)], dark, 24)]
R2 = ((2.6, .1), (5.45, -.4), (5.3, .28), (2.55, .85))                              # the closed field on the car's left side
frame = [quad(*R2, u, v) for u, v in [(u, 0) for u in np.linspace(0, 1, 8)] + [(u, 1) for u in np.linspace(1, 0, 8)]]
cowl += [pipe([spot(x, z, .03) for x, z in frame + frame[:1]], .04, black, 8)] + [pipe([spot(*quad(*R2, u, v), .015) for u in np.linspace(.04, .96, 8)], .02, dark, 6) for v in (.3, .55, .8)]
join('cowl_tray', cowl)

# ---- the engine under its cover
E = ENGINE
CYLINDERS = (-2.62, -1.8, -.98, -.16)                                              # their middles across the car
parts = [block((-3.75, .75), (3.3, 6.5), (.45, 2.2), rough, .15), block((-3.72, .72), (6.4, 7.72), (.6, 2.66), alloy, .12)]
parts += [block((x - .03, x + .03), (3.6, 6.2), (2.15, 2.3), rough, .02) for x in np.linspace(-3.5, .5, 9)] + [block((-3.7, .7), (y - .03, y + .03), (2.15, 2.28), rough, .02) for y in (4.1, 4.9, 5.7)]
edge_ = [(-3.9, 2.45), (-3.72, 2.68), (-3.2, 2.68), (-2.95, 2.78), (-2.7, 2.66), (-2.25, 2.62), (-2.1, 2.7), (-1.9, 2.62), (-.95, 2.62), (-.72, 2.7), (-.5, 2.62), (-.02, 2.6), (.04, .82), (-3.65, .8), (-3.9, 1.3)]
parts += [slab([(x, 7.8, z) for x, z in edge_], .1, alloy, .08, .02), slab([(-1.93 + (x + 1.93) * .97, 7.98, 1.6 + (z - 1.6) * .82) for x, z in edge_], .24, alloy, .12, .08, .08)]     # the valve cover and its rim
parts += [slab([(-1.86, 8.2, 2.2), (-.72, 8.2, 2.2), (-.72, 8.2, 1.62), (-1.86, 8.2, 1.62)], .3, alloy, .14, .1, .05), slab([(-1.72, 8.215, 2.12), (-1.52, 8.215, 2.12), (-1.52, 8.215, 1.7), (-1.72, 8.215, 1.7)], .1, alloy, .06, .03, .03)]
parts += [pipe(curve([(-3.3, 8.0, 1.12), (-3.27, 8.09, 1.4), (-3.2, 8.08, 1.9), (-3.12, 7.98, 2.3), (-3.08, 7.8, 2.5)]), .15, alloy, 24), ring((-3.26, 8.09, 1.5), .15, (.06, 0, 1), alloy, .03, .02), pipe([(-3.33, 8.02, 1.1), (-3.38, 8.05, .9)], .11, soot, 16), block((-3.62, -3.48), (7.95, 8.1), (1.75, 2.05), alloy, .06)]
parts += [upright(-2.6, 1.6, [(7.9, .5), (8.0, .45), (8.04, .4), (8.04, .001)], alloy, 40)]
parts += [bolt((x, 7.84, z), .085, steel) for x, z in ((-3.72, 2.52), (-3.02, 2.64), (-2.1, 2.55), (-.72, 2.55), (-3.76, 1.5), (-.08, 2.45))]
for x, z in ((-2.92, 2.35), (.62, 2.1), (-.16, 1.0)):                              # round studs that hold the ribbed cover
    parts += [upright(x, z, [(7.75, .07), (7.92, .07), (7.92, .04), (8.0, .035), (8.03, .055), (8.08, .055), (8.11, .001)], steel, 16)]
parts += [slab([(.02, 7.72, 2.62), (.86, 7.72, 2.5), (.92, 7.72, 1.3), (.02, 7.72, 1.1)], .9, alloy, .12, .05), slab([(.12, 7.8, 2.3), (.8, 7.8, 2.2), (.8, 7.8, 1.6), (.12, 7.8, 1.6)], .15, alloy, .15, .04), upright(.45, 1.9, [(7.75, .12), (7.92, .12), (7.92, .09), (8.05, .09), (8.05, .001)], dark, 20), block((.38, .52), (7.98, 8.12), (1.68, 1.94), dark, .03)]
parts += [upright(.52, 2.48, [(7.4, .17), (7.72, .15), (7.8, .14), (7.8, .07), (7.5, .07), (7.5, .001)], alloy, 28), upright(.52, 2.48, [(7.52, .066), (7.53, .066), (7.53, .001)], dark, 20)]     # the boss that the air cleaner case's arm is bolted to
parts += [ring((.52, y, 2.48), .062, (0, 1, 0), steel, .006, .01, 20) for y in np.arange(7.56, 7.79, .035)]
parts += [bolt((x, 7.84, z), .09, steel) for x, z in ((.58, 1.72), (.8, 1.68), (.2, 2.42), (.74, 2.42))]
parts += [slab([(-3.72, 7.6, 2.98), (-3.05, 7.6, 2.98), (-3.05, 7.6, 2.6), (-3.72, 7.6, 2.6)][::1], .55, alloy, .08, .04), pipe([(-3.62, 7.42, 3.0), (-3.62, 7.42, 3.12)], .13, rough, 18), block((-3.3, -3.02), (7.2, 7.52), (2.95, 3.2), alloy, .06), bolt((-3.16, 7.36, 3.2), .07, steel, (0, 0, 1)), bolt((-3.62, 7.42, 3.12), .07, steel, (0, 0, 1))]     # the oil control valve's housing
parts += [slab([(-2.32, 7.6, 2.7), (-1.98, 7.6, 2.7), (-1.98, 7.54, 3.1), (-2.04, 7.38, 3.5), (-2.06, 7.02, 3.86), (-2.26, 7.02, 3.88), (-2.28, 7.38, 3.5), (-2.3, 7.54, 3.1)], .05, black, .04, .01), pipe([(-2.14, 7.45, 3.3), (-2.14, 7.49, 3.3)], .05, dark, 14)]
parts += [block((-4.18, -3.72), (3.2, 7.66), (.5, 2.55), alloy, .1), pipe([E + (-2.65, -1.3, -.1), E + (-2.4, -1.3, -.1)], .7, dark, 32)] + [bolt((-4.18, y, z), .06, steel, (-1, 0, 0)) for y in (3.7, 4.7, 5.8, 7.2) for z in (.7, 2.35)]
MOUNT = E + (-2.35, 1.85, 1.35)                                                    # engine mount on the right side rail
parts += [slab([tuple(MOUNT + p) for p in ((-.45, .1, -.7), (.35, .2, -.6), (.4, .15, .3), (-.1, -.05, .55), (-.55, -.05, .2))], .35, alloy, .15, .08), pipe([MOUNT + (-.35, -.1, .1), MOUNT + (-.35, -1.6, .1)], .5, dark, 28), box(MOUNT, (-1.0, .1), (-1.95, -1.55), (-.5, .6), rough, .08)] + [bolt(MOUNT + p, .12, steel) for p in ((.05, .17, -.3), (-.25, .06, .2), (.2, .15, .05))]
PUMP = V((-3.56, 5.55, 3.68))                                                      # the electric water pump
parts += [box(PUMP, (-.4, .22), (-.36, .36), (-.42, .42), alloy, .08), box(PUMP, (.2, .36), (-.32, .32), (-.38, .38), black, .05), box(PUMP, (.34, .56), (-.12, .12), (.05, .3), soot, .04), box(PUMP, (-.2, .1), (-.2, .2), (-1.5, -.4), rough, .06), pipe(curve([PUMP + (-.1, -.3, .1), PUMP + (-.1, -.8, .1), PUMP + (.3, -1.2, -.2)]), .17, rubber, 16)] + [bolt(PUMP + (x, .36, z), .06, steel) for x in (-.32, .14) for z in (-.34, .34)]
stadium = lambda x, y, z, a, b, n=28: [(x + (a - b) * (1 if math.cos(t) > 0 else -1) + b * math.cos(t), y + b * math.sin(t), z) for t in np.linspace(.01, 2 * math.pi + .01, n, endpoint=False)]
PORT, RAKE = (0, 6.9, 2.95), -35                                                    # the face of the intake ports looks forward and up
ports = [block((-3.0, .22), (6.7, 7.12), (2.25, 2.93), alloy, .05)]
for x in CYLINDERS:                                                                # the intake ports, with the rim that the manifold seals on
    ports += [loft('o', [stadium(x, 6.9, 2.3, .36, .27), stadium(x, 6.9, 2.95, .36, .27)], alloy), loft('o', [stadium(x, 6.9, 2.94, .29, .2), stadium(x, 6.9, 2.955, .29, .2)], dark)]
for x, y in ((-3.08, 6.86), (-2.21, 7.02), (-1.39, 6.76), (-.57, 7.02), (.27, 6.86)):
    ports += [pipe([(x, y, 2.3), (x, y, 2.95)], .11, alloy, 20)]
parts += tilt(ports, PORT, RAKE)
parts += [slab([(-1.48, 6.42, 2.44), (.08, 6.42, 2.44), (.08, 6.42, 2.2), (-1.48, 6.42, 2.2)], .96, alloy, .06, .03)] + [pipe([(a, b, 2.43), (c, d, 2.43)], .025, alloy, 8) for a, b, c, d in ((-1.42, 5.9, -.9, 5.5), (-1.42, 5.62, -.3, 6.38), (-.72, 6.38, .02, 5.66), (-.3, 5.5, .02, 5.8), (-1.2, 5.5, .02, 6.3), (-1.44, 6.38, .04, 6.38), (-1.44, 5.5, .04, 5.5), (-1.44, 5.5, -1.44, 6.38), (.04, 5.5, .04, 6.38))] + [bolt((x, y, 2.45), .06, steel, (0, 0, 1)) for x, y in ((-1.4, 6.34), (-.7, 6.36), (0, 6.34), (-1.42, 5.95), (-.02, 5.9), (-1.4, 5.54), (-.05, 5.54))] + [pipe([(-.68, 5.78, 2.43), (-.68, 5.78, 2.46)], .07, alloy, 20)]     # the cover on the block, with ribs that cross
parts += [loft('c', [stadium(-.97, 6.1, z, a, b) for z, a, b in ((2.42, .2, .17), (2.6, .19, .165), (2.68, .16, .14), (2.71, .1, .09))], alloy, 40), bolt((-1.7, 6.3, 2.36), .1, steel, (0, 0, 1)), block((-1.78, -1.62), (5.95, 6.2), (2.2, 2.42), dark, .03)]
for x in CYLINDERS:                                                                # the sockets for the injectors, above the ports
    parts += [pipe([(x, 6.86, 2.45), (x, 7.14, 2.73), (x, 7.185, 2.775)], [.16, .13, .115], alloy, 28), pipe([(x, 7.16, 2.75), (x, 7.19, 2.78)], .09, dark, 24)]
join('engine', parts)
# a cast block with a threaded hole at the front right corner of the head: bare metal for the negative jumper clamp
LUG = V((-3.21, 7.86, 2.83))
join('engine_lug', [slab([tuple(LUG + p) for p in ((-.17, .03, -.2), (.17, .03, -.2), (.17, -.02, .13), (-.17, -.02, .13))][::-1], .34, alloy, .04, .02), slab([tuple(LUG + p) for p in ((-.17, -.2, .1), (.17, -.2, .1), (.17, -.22, .36), (-.17, -.22, .36))][::-1], .22, alloy, .03, .02), pipe([LUG - (0, .1, 0), LUG + (0, .008, 0)], .062, dark, 20)])
wire_clip = lambda c, d, tail_, q: [ring(c, q, d, steel, .012, .014, 32), pipe([V(c) + V(tail_) * q, V(c) + V(tail_) * (q + .1), V(c) + V(tail_) * (q + .15) + V(d) * .035, V(c) + V(tail_) * (q + .19), V(c) + V(tail_) * (q + .15) - V(d) * .035, V(c) + V(tail_) * (q + .1)], .012, steel, 6)]
PCV = V((-.8, 6.1, 2.6))                                                           # the crankcase ventilation valve is screwed sideways into its housing
STUB = V((-.74, 5.6, 3.8))                                                         # the end of the pipe stub on the intake manifold
join('pcv_valve', [pipe([PCV - (.06, 0, 0), PCV + (.02, 0, 0)], .085, steel, 24), pipe([PCV + (.02, 0, 0), PCV + (.09, 0, 0)], .11, steel, 6), pipe([PCV + (.09, 0, 0), PCV + (.14, 0, 0)], .085, steel, 24), pipe([PCV + (.13, 0, 0), PCV + (.3, 0, 0)], .06, steel, 20)])
join('pcv_hose', [pipe(curve([PCV + (.15, 0, 0), PCV + (.32, 0, 0), PCV + (.5, -.02, .02), PCV + (.64, -.12, .1), PCV + (.67, -.28, .3), PCV + (.64, -.4, .6), PCV + (.58, -.47, .9), PCV + (.45, -.5, 1.12), STUB + (.16, 0, .0), STUB + (.0, 0, 0), STUB + (-.18, 0, 0)], .07), .092, brown, 20), pipe([STUB + (.06, 0, 0), STUB + (-.2, 0, 0)], .105, brown, 20)] + wire_clip(PCV + (.24, 0, 0), (1., 0, 0), (0, -.94, .34), .094) + wire_clip(STUB + (-.05, 0, 0), (1., 0, 0), (0, -.94, .34), .107))
coils = []
for x, z in ((-2.88, 1.3), (-2.09, 1.27), (-1.27, 1.23), (-.45, 1.25)):           # one coil over each spark plug, held by a bolt at its right end
    coils += [upright(x + .3, z - .02, [(7.6, .15), (7.98, .16), (8.0, .13), (8.0, .001)], black, 24), slab([(x - .1, 7.99, z + .1), (x + .12, 8.04, z + .13), (x + .5, 8.04, z + .1), (x + .56, 8.02, z - .1), (x + .1, 8.02, z - .14), (x - .1, 7.99, z - .1)], .13, black, .06, .03), bolt((x, 8.0, z), .075, steel)]
    coils += [block((x + .44, x + .62), (7.93, 8.08), (z - .36, z - .1), soot, .03), block((x + .5, x + .56), (8.07, 8.1), (z - .34, z - .16), soot, .01), pipe(curve([(x + .54, 8.0, z - .34), (x + .6, 8.0, z - .48), (x + .78, 7.92, z - .56)]), .045, dark, 8)]
join('ignition_coils', coils)
rail = [slab([(-2.9, 7.5, 3.09), (.03, 7.5, 3.09), (.03, 7.5, 2.86), (-2.9, 7.5, 2.86)], .19, chrome, .06, .05), slab([(-2.92, 7.34, 3.11), (.05, 7.34, 3.11), (.05, 7.34, 2.84), (-2.92, 7.34, 2.84)], .035, chrome, .06, .01), pipe(curve([(-.02, 7.42, 2.98), (.38, 7.42, 2.95), (.5, 7.36, 2.9), (.5, 7.1, 2.82), (.48, 6.6, 2.7)]), .04, steel, 12)]
for x in CYLINDERS:                                                                # the fuel rail across the front, and the injectors that lean from it into the head
    rail += [pipe([(x, 7.38, 2.97), (x, 7.27, 2.86)], .105, steel, 24), pipe([(x, 7.3, 2.89), (x, 7.2, 2.79), (x, 7.05, 2.64)], [.08, .08, .06], black, 24), ring((x, 7.225, 2.815), .08, (0, 1, 1), green, .022, .016), block((x + .05, x + .22), (7.16, 7.29), (2.83, 2.97), soot, .03), pipe(curve([(x + .17, 7.22, 2.95), (x + .27, 7.28, 3.06), (x + .32, 7.4, 3.12), (x + .3, 7.55, 3.02), (x + .28, 7.64, 2.86)]), .032, dark, 8)]
rail += [bolt((x, 7.51, 2.97), .075, steel) for x in (-2.35, -.3)]
rail += [block((x - .1, x + .1), (7.3, 7.46), (2.62, 2.9), chrome, .03) for x in (-2.21, -.57)]     # the feet that hold the rail to the head
join('fuel_rail', rail)
EGR = V((1.19, 7.88, 2.46))                                                        # the round face of the exhaust gas recirculation valve's motor
along = V((.05, .78, .62)) / np.linalg.norm((.05, .78, .62))
valve = [pipe([EGR - along * .42, EGR - along * .1, EGR - along * .06], [.2, .2, .18], black, 36), pipe([EGR - along * .08, EGR - along * .01, EGR + along * .01], [.12, .12, .09], black, 28), pipe([EGR, EGR + along * .035], .035, dark, 14), pipe([EGR - along * .36, EGR - along * .3], .235, black, 36)]
valve += [block((1.1, 1.36), (7.86, 8.12), (2.0, 2.28), black, .04), block((1.14, 1.32), (8.02, 8.2), (1.94, 2.12), soot, .03)] + [pipe(curve([(1.17 + k * .035, 8.12, 1.98), (1.16 + k * .03, 8.16, 1.88), (1.12 + k * .02, 8.12, 1.8)]), .012, c, 6) for k, c in enumerate((green, orange, yellow, label))]
valve += [slab([(.86, 7.56, 2.5), (1.5, 7.56, 2.42), (1.5, 7.56, 1.95), (.86, 7.56, 1.95)], .62, alloy, .12, .05), block((1.0, 1.2), (7.1, 7.5), (2.4, 2.8), alloy, .06), block((1.4, 1.62), (7.1, 7.42), (2.0, 2.35), alloy, .06)] + [bolt(q, .075, steel) for q in ((1.42, 7.6, 2.34), (1.04, 7.6, 2.06), (1.5, 7.45, 2.18))] + [bolt((1.36, 7.72, 2.5), .06, steel, along)]
INLET = V((.3, 6.93, 3.42))                                                        # where the exhaust gas enters the end of the intake manifold
two = lambda c, d, side_, a, b, thick, mat: loft('f', [[tuple(V(c) + V(d) * h + V(side_) * x + np.cross(d, side_) * y) for x, y, _ in stadium(0, 0, 0, a, b)] for h in (0, thick)], mat)
valve += [two((1.1, 7.3, 2.8), (0, 0, 1.), (1., 0, 0), .24, .13, .06, steel), two(INLET + (.06, 0, 0), (1., 0, 0), (0, .6, .8), .24, .13, .06, steel)] + [bolt((1.1 + k * .17, 7.3, 2.87), .065, steel, (0, 0, 1)) for k in (-1, 1)] + [bolt(INLET + (.13, .102 * k, .136 * k), .065, steel, (1, 0, 0)) for k in (-1, 1)]
valve += [pipe(curve([(1.1, 7.3, 2.84), (1.1, 7.29, 3.0), (1.05, 7.22, 3.18), (.92, 7.08, 3.34), (.72, 6.96, 3.41), (.52, 6.93, 3.42), (.38, 6.93, 3.42)]), .105, chrome, 24)]     # the polished pipe between the two
join('egr_valve', valve)
G = GEARS
parts = [box(G, (-1.85, -1.2), (-1.7, 1.5), (-1.2, 1.2), rough, .2), pipe([G + (-1.3, 0, .05), G + (.4, 0, .05)], 1.45, rough, 40), pipe([G + (.35, -.1, .05), G + (1.3, -.1, .05), G + (1.5, -.1, .05)], [1.3, 1.25, 1.0], rough, 40), box(G, (-.9, .9), (1.2, 1.62), (.3, 1.2), rough, .1)]
parts += [pipe([G + (x, -.05 + 1.35 * math.cos(a), .05 + 1.35 * math.sin(a)), G + (x + .5, -.05 + 1.35 * math.cos(a), .05 + 1.35 * math.sin(a))], .1, rough, 10) for x in (-.9, .1) for a in np.linspace(0, 6.28, 10, endpoint=False)]
parts += [box(G, (x - .15, x + .15), (1.1, 2.0), (z - .15, z + .15), rough, .05) for x, z in ((-.3, 2.35), (2.4, 2.4), (-.2, 3.7), (2.3, 3.6))] + [box(G, (-.5, 2.6), (1.0, 1.25), (.6, 3.9), rough, .06), box(G, (1.45, 2.0), (-.3, .2), (-.3, .3), dark, .1)]
parts += [block((1.0, 1.5), (5.6, 7.1), (1.9, 2.5), rough, .1)]
parts += [slab([(-.02, 5.9, 4.78), (.5, 5.9, 4.78), (.95, 5.86, 4.5), (1.75, 5.8, 4.3), (1.75, 5.8, 3.95), (.9, 5.86, 4.15), (.45, 5.9, 4.32), (-.02, 5.9, 4.36)], .05, black, .1, .01), upright(.24, 4.56, [(5.74, .1), (5.93, .1), (5.93, .055), (5.76, .055), (5.76, .001)], steel, 24)]     # the bracket under the air cleaner case, with its nut
join('transaxle', parts)

# ---- the intake manifold: one shell with four humps, a seam with ribs, and a neck down to the throttle body
OUTER = [(2.84, 7.1), (2.98, 7.19), (3.18, 7.22), (3.4, 7.17), (3.58, 7.03), (3.7, 6.84), (3.74, 6.64)]             # over a hump: z, y
INNER = [(3.0, 6.84), (3.08, 6.85), (3.18, 6.88), (3.34, 6.9), (3.52, 6.84), (3.66, 6.74), (3.72, 6.64)]         # between two humps
UNDER = [(3.72, 6.45), (3.68, 6.2), (3.5, 6.02), (3.27, 6.02), (3.18, 6.28), (3.12, 6.68)]
hump = lambda x: float(np.clip(max(1 - (abs(x - c) / .4) ** 3.2 for c in CYLINDERS), 0, 1)) ** .7


def section(x):
    """The manifold cut across at x."""
    end = float(np.clip(min(x + 3.2, .3 - x) / .22, 0, 1))
    k, small = hump(x) if -3.02 < x < .24 else .0, .55 + .45 * math.sqrt(1 - (1 - end) ** 2)
    line = [(a[0] * k + b[0] * (1 - k), a[1] * k + b[1] * (1 - k)) for a, b in zip(OUTER, INNER)] + UNDER
    return [(x, 6.6 + (y - 6.6) * small, 3.36 + (z - 3.36) * small) for z, y in line]


xs = np.linspace(-3.2, .3, 120)
shiny = m.material('manifold', (.026, .026, .029), 0, .24)
parts = [loft('m', [section(x) for x in xs], shiny, 40)]
parts += [slab([(-3.16, y, 3.8 - d), (-3.02, y, 3.84 - d), (.12, y, 3.84 - d), (.26, y, 3.8 - d), (.26, y, 3.6), (-3.16, y, 3.6)], .035, black, .05, .008) for y, d in ((6.65, 0), (6.38, .03))]     # the two edges of the seam
parts += [block((x - .012, x + .012), (6.3, 6.64), (3.6, 3.82), black, .005) for x in np.linspace(-3.02, .12, 21)]
for c in CYLINDERS:                                                                # three fins on each hump, and the rolled edge behind it
    for d, a in ((-.14, .55), (.02, .7), (.17, .6)):
        parts.append(loft('g', [[(c + d + w, 6.66, 3.72), (c + d + w, 6.66, 3.79), (c + d + w * .4, 6.66 + a * .6, 3.69), (c + d + w * .4, 6.66 + a * .62, 3.6)] for w in (-.014, .014)], black, 20))
edge_line = [section(x) for x in np.linspace(-3.02, .2, 90)]
parts.append(pipe([(q[1][0], q[1][1] + .012, q[1][2] - .02) for q in edge_line], .03, black, 8))
flange_ = [slab([(-3.2, 7.12, 3.0), (.36, 7.12, 3.0), (.36, 7.12, 2.945), (-3.2, 7.12, 2.945)], .46, black, .02, .01)]
for x, y in ((-3.1, 6.86), (-1.39, 6.98), (.28, 6.86)):                            # bolts and nuts that hold it to the head
    flange_ += [pipe([(x, y, 2.945), (x, y, 3.12)], .12, black, 20), bolt((x, y, 3.13), .1, steel, (0, 0, 1))]
for x in (-2.21, -.57):
    flange_ += [pipe([(x, 7.04, 2.945), (x, 7.04, 3.04)], .12, black, 20), bolt((x, 7.04, 3.05), .09, steel, (0, 0, 1)), pipe([(x, 7.04, 3.0), (x, 7.04, 3.22)], .035, steel, 10)]
parts += tilt(flange_, PORT, RAKE)
POST = V((-2.6, 7.46, 3.46))                                                       # the inlet air cleaner is bolted on this post
parts += [upright(POST[0], POST[2], [(6.9, .16), (7.3, .13), (POST[1], .12), (POST[1], .001)], black, 24), upright(POST[0], POST[2], [(POST[1] - .01, .085), (POST[1] + .012, .085), (POST[1] + .012, .05), (POST[1] - .1, .05), (POST[1] - .1, .001)], steel, 24)]
TAB = V((-.16, 6.49, 3.95))                                                        # and the filter's case on this tab
parts += [slab([tuple(TAB + p) for p in ((-.2, .04, -.32), (-.17, 0, .1), (0, -.02, .2), (.17, 0, .1), (.2, .04, -.32))], .07, black, .1, .01), upright(TAB[0], TAB[2], [(6.4, .1), (6.525, .1), (6.525, .05), (6.41, .05), (6.41, .001)], steel, 24)]
parts += [pipe([INLET + (-.35, 0, -.02), INLET + (.0, 0, 0)], .17, black, 24), two(INLET, (1., 0, 0), (0, .6, .8), .26, .15, .06, black), pipe([(.0, 6.45, 3.3), (.36, 6.45, 3.3)], .07, black, 14)]
NECK = [((-1.45, 6.32, 3.36), 1.62, .32, (0, -1, .05)), ((-1.47, 5.95, 3.36), 1.16, .31, (0, -1, .02)), ((-1.48, 5.58, 3.36), .78, .3, (0, -1, .08)), ((-1.47, 5.2, 3.42), .6, .29, (0, -.95, .3)), ((-1.46, 4.86, 3.62), .54, .29, (0, -.6, .8)), ((-1.46, 4.74, 3.95), .49, .3, (0, -.1, 1)), ((-1.46, 4.8, 4.28), .47, .32, (0, .35, .94)), ((-1.46, 5.02, 4.5), .45, .38, (0, .85, .5)), ((-1.46, 5.3, 4.58), .44, .42, (0, 1, .1))]


def around(c, wide_, thick, d, grow=0, n=36):
    """A rounded outline across the neck."""
    up_ = np.cross(V(d, float) / np.linalg.norm(d), (1, 0, 0))
    ring_ = []
    for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
        a, b = math.cos(t), math.sin(t)
        k = (abs(a) ** 3.5 + abs(b) ** 3.5) ** (-1 / 3.5)
        ring_.append(tuple(V(c) + V((1, 0, 0)) * a * k * (wide_ + grow) + up_ * b * k * (thick + grow)))
    return ring_


mix = lambda i, t: tuple(np.array(NECK[i][k]) * (1 - t) + np.array(NECK[i + 1][k]) * t for k in range(4))
steps = [mix(i, t) for i in range(len(NECK) - 1) for t in (0, .25, .5, .75)] + [NECK[-1]]
parts.append(loft('n', [around(*q) for q in steps], black, 40))
for q in steps[1:-2]:                                                              # the grid of ribs on the neck
    d = V(q[3], float) / np.linalg.norm(q[3]) * .011
    parts.append(loft('g', [around(V(q[0]) - d, q[1], q[2], q[3], .035), around(V(q[0]) + d, q[1], q[2], q[3], .035)], black, 30))
for u in np.linspace(-.82, .82, 9):
    for face_ in (-1, 1):
        parts.append(pipe([V(q[0]) + (q[1] * u, 0, 0) + np.cross(V(q[3], float) / np.linalg.norm(q[3]), (1, 0, 0)) * face_ * (q[2] + .012) for q in steps[1:-2]], .02, black, 6))
parts += [pipe([STUB + (-.62, 0, -.02), STUB + (-.2, 0, 0), STUB + (.05, 0, 0)], [.1, .085, .075], black, 20), ring(STUB + (-.24, 0, 0), .085, (1, 0, 0), black, .03, .02), slab([tuple(STUB + p) for p in ((-.6, .06, .05), (-.25, .06, .05), (-.25, .06, -.25), (-.6, .06, -.25))], .14, black, .03, .01)]
join('intake_manifold', parts)
THROTTLE = V((-1.46, 6.0, 4.62))                                                   # where the air hose ends
low = lambda x, y, z: THROTTLE + (x, y, z)
plate = lambda y, h, w, mat: slab([tuple(low(a * w, y, b * w)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], h, mat, .12, .02)
body = [plate(-.6, .1, .5, black), plate(-.48, .12, .47, alloy), loft('t', [[tuple(low(q * math.cos(a), y, q * math.sin(a))) for y, q in ((-.5, .41), (.1, .4), (.24, .4), (.24, .35), (-.5, .35))] for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], alloy, 35, True)]
body += [loft('v', [[tuple(low(.345 * math.cos(a), -.2 + .1 * math.sin(a) + h, .335 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for h in (0, .02)], chrome), pipe([low(-.42, -.19, 0), low(.42, -.19, 0)], .035, steel, 12)] + [bolt(low(x, -.17, 0), .035, steel) for x in (-.15, .15)]     # the throttle plate on its shaft
body += [box(THROTTLE, (-.78, -.42), (-.5, .02), (-.72, .38), alloy, .08), box(THROTTLE, (-.9, -.76), (-.54, .06), (-.76, .42), black, .04), box(THROTTLE, (-1.04, -.88), (-.3, .0), (-.6, -.2), soot, .04), pipe([low(-.6, -.12, -.72), low(.12, -.12, -.72)], .2, alloy, 28), box(THROTTLE, (-.3, .3), (-.4, .0), (-.72, -.36), alloy, .06)]
body += [pipe([low(.4, -.19, 0), low(.58, -.19, 0)], .12, alloy, 20), box(THROTTLE, (.54, .84), (-.32, -.06), (-.14, .16), soot, .04), box(THROTTLE, (.82, 1.04), (-.28, -.1), (-.09, .11), black, .03), pipe(curve([low(1.02, -.19, .01), low(1.3, -.28, .06), low(1.7, -.4, .02), low(2.0, -.5, -.1)]), .04, dark, 10)]
body += [bolt(low(a, -.46, b), .08, steel) for a in (-.38, .38) for b in (-.38, .38)] + [pipe(curve([low(.32, -.1, -.5), low(.4, .06, -.56), low(.7, .1, -.62), low(1.1, .02, -.72), low(1.6, 0, -.86), low(1.95, -.1, -1.1)]), .085, rubber, 16), pipe(curve([low(.36, -.24, -.4), low(.7, -.24, -.42), low(1.05, -.26, -.46), low(1.3, -.4, -.5)]), .07, rubber, 16), ring(low(.55, -.24, -.41), .07, (1, 0, 0), steel, .05, .014)]
join('throttle_body', body)

# ---- the ribbed cover, with an opening for the oil cap and one for the hose
TOP = 8.4
DROP = .5                                                                          # how steeply the front of the cover falls
fall = lambda z: max(0, z - 2.2) * DROP
rows, xs = [], [x + d for x in np.arange(-4.02, 1.55, .172) for d in (0, .108, .122, .158)]
for i, x in enumerate(xs):
    front = float(np.interp(x, (-3.2, -2.78), (2.5, 3.02)))
    h = .04 if i % 4 < 2 else 0
    end = max(0, 1 - min(i, len(xs) - 1 - i) / 4) * .16
    line = [(.98, TOP - .46), (1.0, TOP - .24), (1.1, TOP - .1), (1.36, TOP), (2.08, TOP), (2.26, TOP - .04), (front - .14, TOP - .02 - fall(front - .14)), (front - .02, TOP - .1 - fall(front)), (front, TOP - .24 - fall(front))]
    rows.append([(x, y + (h if 0 < k < 8 else 0) - end, z) for k, (z, y) in enumerate(line)] + [(x, y - end, z) for z, y in ((front - .05, TOP - .24 - fall(front)), (front - .17, TOP - .12 - fall(front - .1)), (2.2, TOP - .11), (1.38, TOP - .09), (1.12, TOP - .2), (1.03, TOP - .46))])
cover = loft('engine_cover', rows, silver, 25)


CAP = V((-2.56, 7.92, 1.64))
hole = [(-3.2, 1.12), (-1.9, 1.12), (-1.9, 2.3), (-3.2, 2.3)]                      # the opening for the oil cap: its sides slope down to a small floor
floor_ = [(-2.92, 1.24), (-2.16, 1.24), (-2.16, 2.02), (-2.92, 2.02)]
cut(cover, slab([(x, TOP + .3, z) for x, z in hole][::-1], 1.2, silver, .22, .01))


def bowl_line(q, y, k, out=0):
    """A line around the opening with round corners, at one height or at the height of the cover."""
    p, line = V(q, float), []
    mid = p.mean(0)
    for i in range(4):
        a, b, c = p[i - 1], p[i], p[(i + 1) % 4]
        u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        for t in np.linspace(0, 1, 9):
            line.append((1 - t) ** 2 * (b + u * k) + 2 * t * (1 - t) * b + t * t * (b + w * k))
    return [(float(x + np.sign(x - mid[0]) * out), (TOP - .02 - fall(z) + y if y > -1 else TOP + y + 1), float(z + np.sign(z - mid[1]) * out)) for x, z in line]


levels = [bowl_line(hole, -.12, .22, .02), bowl_line(hole, .05, .22, .03), bowl_line(hole, .05, .22, -.02)]
for t, y in ((.12, -.05), (.55, -.17), (.9, -.27), (1, -.29)):                        # from the rim down to the floor
    q = [(a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t) for a, b in zip(hole, floor_)]
    levels.append([(x, TOP + y - (0 if t > .5 else fall(z) * .6), z) for x, _, z in bowl_line(q, 0, .22 + .06 * t)])
basin = join('b', [loft('b', levels + [[(x, y - .05, z) for x, y, z in line] for line in levels[:2:-1]], silver, 50, True), slab([(x, TOP - .3, z) for x, z in floor_][::-1], .04, silver, .2, .005)])
SLOT = (-2.06, -1.56)                                                              # the hood over the ventilation hose
cut(cover, block(SLOT, (7.2, 8.6), (2.62, 3.3), silver, .05))
hood = [slab([(SLOT[0], TOP - .06, 2.98), (SLOT[1], TOP - .06, 2.98), (SLOT[1], TOP + .02, 2.3), (SLOT[0], TOP + .02, 2.3)], .1, silver, .05, .03)] + [slab([(x - .04, TOP - .09, 2.98), (x + .04, TOP - .09, 2.98), (x + .04, TOP - .04, 2.35), (x - .04, TOP - .04, 2.35)], .42, silver, .01, .005) for x in (SLOT[0] + .04, SLOT[1] - .04)]
n = V((0, 1, DROP)) / math.hypot(1, DROP)                                          # the front of the cover slopes
face = lambda x, z, h=.055: V((x, TOP - .02 - fall(z), z)) + n * h
right, down = V((1., 0, 0)), V((0, -DROP, 1.)) / math.hypot(1, DROP)
oval = lambda a, b, c, w=.032: loft('o', [[tuple(c + right * (a + q) * math.cos(t) - down * (b + q) * math.sin(t) + n * h) for q, h in ((-w, 0), (-w * .5, .05), (w * .5, .05), (w, 0))] for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], chrome, 50, True)
B = face(-.95, 2.64, .05)
badge = [oval(.34, .235, B), oval(.11, .215, B), oval(.23, .085, B - down * .11)]
corner = [face(-.5, 2.41), face(.56, 2.41), face(.56, 2.93), face(-.5, 2.93)]
sign = [loft('q', [[tuple(p + n * h) for p in corner] for h in (-.03, .02)], silver), loft('q', [[tuple(V(p) * .94 + sum(corner) / 4 * .06 + n * h) for p in corner] for h in (0, .035)], m.material('sign', (.42, .43, .44), .5, .35)), words('HYBRID\nSYNERGY\nDRIVE', .185, face(-.42, 2.56, .09), right, -down, soot)]
badge += hood
join('engine_cover', [cover, basin] + badge + sign + [block((x - .008, x + .008), (TOP + .03, TOP + .055), (1.4, 2.1), silver, .004) for x in np.linspace(.5, .85, 14)])
join('oil_cap', [upright(CAP[0], CAP[2], [(CAP[1] - .02, .3), (CAP[1] + .02, .32), (CAP[1] + .22, .32), (CAP[1] + .27, .28), (CAP[1] + .27, .001)], black, 40), block((CAP[0] - .27, CAP[0] + .27), (CAP[1] + .25, CAP[1] + .36), (CAP[2] - .05, CAP[2] + .05), black, .03)] + [pipe([CAP + (.325 * math.cos(a), .02, .325 * math.sin(a)), CAP + (.325 * math.cos(a), .22, .325 * math.sin(a))], .02, black, 6) for a in np.linspace(0, 6.28, 24, endpoint=False)])
STICK = V((-3.59, 7.5, 3.25))
join('dipstick', [pipe(curve([E + (-.9, .2, .8), E + (-1.0, 1.0, 1.35), STICK + (.25, -.35, -.2), STICK]), .055, rough, 10), pipe([STICK + (-.01, 0, 0), STICK + (-.03, .06, .02)], .08, yellow, 14), pipe([STICK + (-.03 + .17 * math.cos(a), .2 + .08 * math.sin(a), .05 + .13 * math.sin(a)) for a in np.linspace(-1.5, 4.7, 26)], .042, yellow, 10)])

# ---- the air cleaner, built level and then sloped
x0, x1, z0, z1 = -.86, .86, -1.0, 1.0
frame = lambda out, inn, y0, y1, mat, r=.03: [box(CASE, a, (y0, y1), b, mat, r) for a, b in (((x0 - out, x0 + inn), (z0 - out, z1 + out)), ((x1 - inn, x1 + out), (z0 - out, z1 + out)), ((x0 - out, x1 + out), (z0 - out, z0 + inn)), ((x0 - out, x1 + out), (z1 - inn, z1 + out)))]
port = CASE + (-.45, -.7, 1.3)
lay = lambda y, z: ((z - CASE[2]) * math.cos(math.radians(LEAN)) - (y - CASE[1]) * math.sin(math.radians(LEAN)), (y - CASE[1]) * math.cos(math.radians(LEAN)) + (z - CASE[2]) * math.sin(math.radians(LEAN)))     # a point of the sloped case where it is while the case is level: z, y
DOME = [(3.0, 7.36), (3.55, 7.36), (3.72, 7.31), (3.87, 7.2), (3.99, 7.03), (4.09, 6.78), (4.18, 6.48), (4.27, 6.16), (4.38, 5.8), (4.6, 5.0), (6, 0)]     # z, y of the dome over the intake manifold


def floor_at(x, z):
    """How high the case's floor lies: a dome at the rear, a deep compartment in front of it and to its left."""
    z += .4 * float(np.clip((x - .28) / .3, 0, 1)) ** 1.6                          # the dome's left end is round
    dome = float(np.interp(z, *zip(*DOME)))
    ease = lambda v, a, b: (lambda k: k * k * (3 - 2 * k))(float(np.clip((v - a) / (b - a), 0, 1)))
    deep = 5.96 + .36 * ease(-x, .16, .34) + .18 * ease(x, .48, .64) * ease(z, 4.5, 4.7)     # and two steps in its floor
    deep += (6.03 - deep) * (1 - ease(math.hypot(x - .24, z - 4.56), .17, .27))
    y = max(dome, deep) + max(0, .12 - abs(dome - deep)) ** 2 / .48                # a soft edge where the two meet
    pocket = 1 - ease(math.hypot((x - TAB[0]) / (1.1 + .5 * float(np.clip(z - 4.0, 0, .2)) / .2), z - 4.04), .17, .31)     # for the bolt into the manifold's tab
    return y * (1 - pocket) + 6.6 * pocket


def drop(x, dz):
    """The floor's height inside the case while the case is level."""
    a, b, c_, s_ = -2.2, .2, math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    for _ in range(26):
        q = (a + b) / 2
        if CASE[1] + q * c_ - dz * s_ < floor_at(x, CASE[2] + q * s_ + dz * c_):
            a = q
        else:
            b = q
    return b


def sheet(points, thick, mat, angle=35):
    """A plate that follows a grid of points."""
    rows, n = len(points), len(points[0])
    v = [tuple(q) for row in points for q in row] + [(q[0], q[1] - thick, q[2]) for row in points for q in row]
    at_, k = lambda i, j: i * n + j, rows * n
    f = [(at_(i, j), at_(i + 1, j), at_(i + 1, j + 1), at_(i, j + 1)) for i in range(rows - 1) for j in range(n - 1)]
    f += [tuple(k + q for q in reversed(face)) for face in f]
    rim = [at_(0, j) for j in range(n)] + [at_(i, n - 1) for i in range(1, rows)] + [at_(rows - 1, j) for j in range(n - 2, -1, -1)] + [at_(i, 0) for i in range(rows - 2, 0, -1)]
    f += [(a, b, b + k, a + k) for a, b in zip(rim, rim[1:] + rim[:1])]
    o = m.add('s', [m.at(*q) for q in v], f, mat)
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o


gx, gz = np.linspace(x0, x1, 58), np.linspace(z0, z1, 72)
deep_ = [[drop(x, z) for x in gx] for z in gz]
low_at = lambda x, z: deep_[int(round((z - z0) / (z1 - z0) * 71))][int(round((x - x0) / (x1 - x0) * 57))]
post = lambda line, wide: loft('w', [[tuple(CASE + (x + a * wide[0], y, z + a * wide[1])) for a, y in ((0, -.06), (1, -.06), (1, h - .035), (0, h - .035))] for x, z, h in line], black, 25)
case = [sheet([[CASE + (x, h, z) for x, h in zip(gx, row)] for z, row in zip(gz, deep_)], .035, black)]
case += [post([(x0, z, row[0]) for z, row in zip(gz, deep_)], (.055, 0)), post([(x1 - .055, z, row[-1]) for z, row in zip(gz, deep_)], (.055, 0)), post([(x, z0, h) for x, h in zip(gx, deep_[0])], (0, .055)), post([(x, z1 - .055, h) for x, h in zip(gx, deep_[-1])], (0, .055))]
for x, za, zb in ((.06, -.62, -.12), (.24, -.7, -.2)):                             # fins that run down the dome
    line = [z for z in gz if za < z < zb]
    case.append(loft('g', [[tuple(CASE + (x + w, low_at(x, z) + h, z)) for w, h in ((-.012, -.02), (-.012, .035), (.012, .035), (.012, -.02))] for z in line], black, 20))
for z in (.12, .42):                                                               # ribs across the floor
    case.append(loft('g', [[tuple(CASE + (x, low_at(x, z) + h, z + w)) for w, h in ((-.012, -.02), (-.012, .03), (.012, .03), (.012, -.02))] for x in gx[1:32]], black, 20))
grommet = lambda c: [upright(c[0], c[2], [(c[1] - .03, .15), (c[1] + .02, .15), (c[1] + .03, .12), (c[1] + .03, .001)], rubber, 28), upright(c[0], c[2], [(c[1] + .02, .1), (c[1] + .045, .1), (c[1] + .045, .001)], steel, 28), bolt((c[0], c[1] + .05, c[2]), .085, steel)]
fixings = grommet((TAB[0], 6.6, 4.02)) + grommet((.24, 6.03, 4.56))
case += frame(.1, .05, -.12, -.02, black) + frame(.12, -.09, -.2, -.04, black, .01)
case += [box(CASE, (x - .02, x + .02), (-.8, -.1), (z1 - .02, z1 + .07), black, .01) for x in np.linspace(-.7, .7, 8)] + [box(CASE, (q - .05, q + .05), (max(-.9, low_at(np.clip(q, x0, x1), z) + .03), -.1), (z - .02, z + .02), black, .01) for z in np.linspace(-.8, .8, 8) for q in (x0, x1)]
case = join('air_cleaner_case', case + [box(CASE, (x - .13, x + .13), (-.12, .03), (z0 - .22, z0 - .125), black, .03) for x in (-.5, .55)] + [box(CASE, (x - .13, x + .13), (-.12, -.05), (z0 - .2, z0 - .05), black, .02) for x in (-.5, .55)])
pleats = [(z, -.08 if i % 2 else -.18) for i, z in enumerate(np.linspace(z0 + .14, z1 - .14, 35))]
element = join('air_filter', [loft('p', [[(CASE[0] + x, CASE[1] + y, CASE[2] + z) for z, y in pleats] + [(CASE[0] + x, CASE[1] - .34, CASE[2] + z) for z in (z1 - .14, z0 + .14)] for x in (x0 + .14, x1 - .14)], paper, 10)] + frame(.04, .16, -.03, .02, rubber))
OUTLET = CASE + (-1.24, .22, -.72)                                                 # where the hose slips onto the cap
at = lambda x, y, z: tuple(CASE + (x, y, z))
ell = [at(-.98, .5, -1.0), at(.78, .5, -1.0), at(.78, .5, .82), at(-.7, .5, .82), at(-.7, .5, -.42), at(-.98, .5, -.42)]
lid = join('air_cleaner_cap', [box(CASE, (x0 - .1, x1 + .1), (.05, .14), (z0 - .1, z1 + .1), black, .04), slab(ell[::-1], .42, black, .16, .12, .05), pipe([CASE + (-.8, .22, -.72), OUTLET + (-.01, 0, 0), OUTLET + (-.02, 0, 0), OUTLET + (-.13, 0, 0)], [.31, .325, .326, .33], black, 36), ring(OUTLET + (.16, 0, 0), .33, (1, 0, 0), black, .03, .03)] +
           [box(CASE, (x - .013, x + .013), (.12, .32), (z1 - .2, z1 + .08), black, .008) for x in np.linspace(-.72, .72, 9)] + [box(CASE, (q - .1, q + .1), (.12, .32), (z - .013, z + .013), black, .008) for z in np.linspace(-.3, .42, 5) for q in (x0 + .02, x1 - .02)] + [box(CASE, (x1 - .08, x1 + .08), (.12, .32), (z - .013, z + .013), black, .008) for z in (-.8, -.55)])
clips = [join(n, [box(CASE, (x - .02, x + .02), (-.3, .2), (z1 - .42, z1 - .16), steel, .015), box(CASE, tuple(sorted((x, x - math.copysign(.2, x)))), (.145, .185), (z1 - .4, z1 - .18), steel, .015), box(CASE, tuple(sorted((x, x + math.copysign(.17, x)))), (.12, .16), (z1 - .4, z1 - .18), steel, .015), pipe([CASE + (x + math.copysign(.04, x), -.12, z1 - .44), CASE + (x + math.copysign(.04, x), -.12, z1 - .14)], .035, steel, 10)])
         for n, x in (('air_cleaner_clip_front_right', x0 - .13), ('air_cleaner_clip_front_left', x1 + .13))]
METER = OUTLET + (.42, .06, -.33)                                                  # on the rear side of the outlet, with its plug to the rear
meter = join('air_flow_meter', [box(METER, (-.17, .17), (-.17, .17), (-.05, .04), black, .03), box(METER, (-.11, .11), (-.1, .11), (-.2, 0), black, .03)] + [bolt(METER + (x, y, -.05), .035, steel, (0, 0, -1)) for x, y in ((-.13, .13), (.13, -.13))])
plug = join('air_flow_plug', [box(METER, (-.12, .12), (-.09, .13), (-.36, -.15), soot, .03), box(METER, (-.04, .04), (.12, .16), (-.34, -.16), soot, .01), pipe(curve([METER + (0, -.02, -.34), METER + (.02, -.1, -.42), METER + (.04, -.28, -.44)]), .045, dark, 10)])
loop = OUTLET + (.2, .33, .02)                                                     # the wire frame on top of the outlet
lid = join('air_cleaner_cap', [lid] + [box(loop, a, b, c, black, .01) for a, b, c in (((-.08, .08), (0, .05), (-.2, -.16)), ((-.08, .08), (0, .05), (.16, .2)), ((-.08, -.045), (0, .05), (-.2, .2)), ((.045, .08), (0, .05), (-.2, .2)), ((-.07, .07), (-.08, .1), (-.4, -.2)))])
for v in lid.data.vertices:                                                        # the outlet's underside is flat up to the hose, so that it passes over the filter
    if v.co.x > OUTLET[0] - .015:
        v.co.z = max(v.co.z, CASE[1] + .03)
tilt([case, element, lid, *clips, meter, plug], CASE, LEAN)
join('air_cleaner_case', [case, *fixings, slab([(.36, 7.9, 2.66), (.68, 7.9, 2.66), (.68, 7.9, 2.28), (.36, 7.9, 2.28)], .1, black, .04, .02), slab([(.34, 7.66, 3.34), (.64, 7.66, 3.34), (.68, 7.9, 2.62), (.36, 7.9, 2.62)], .09, black, .02, .01), slab([(.33, 7.78, 3.34), (.37, 7.78, 3.34), (.38, 7.97, 2.3), (.35, 7.97, 2.3)], .2, black, .005, .003), slab([(.63, 7.78, 3.34), (.67, 7.78, 3.34), (.7, 7.97, 2.3), (.67, 7.97, 2.3)], .2, black, .005, .003), bolt((.52, 7.92, 2.48), .1, steel)])      # with the arm that is bolted to the engine
turn = lambda p, c: V((p[0], c[1] + (p[1] - c[1]) * math.cos(math.radians(LEAN)) - (p[2] - c[2]) * math.sin(math.radians(LEAN)), c[2] + (p[1] - c[1]) * math.sin(math.radians(LEAN)) + (p[2] - c[2]) * math.cos(math.radians(LEAN))))
OUT = turn(OUTLET, CASE)
elbow = curve([OUT, OUT + (-.22, 0, .01), OUT + (-.42, -.05, .12), OUT + (-.5, -.24, .33), OUT + (-.47, -.5, .54)], .06)
down_ = curve([elbow[-1], (elbow[-1] + THROTTLE + (0, .25, 0)) / 2 + (0, -.05, .05), THROTTLE + (0, .22, 0)], .06)
hose = [pipe(elbow, [.4 - .02 * min(1, i / 5) for i in range(len(elbow))], gloss, 40), ring(elbow[-1] + (0, .03, -.03), .39, (0, -.75, .62), steel, .045, .02), ring(elbow[-1] + (0, .12, -.12), .385, (0, -.75, .62), gloss, .025, .03), bolt(elbow[-1] + (.42, .1, .1), .06, steel, (.3, 0, 1)), pipe(down_, [.37 - (.03 if (i // 2) % 2 and i > 4 else 0) for i in range(len(down_))], rubber, 36)] + [ring(OUT + (-.18 - k * .07, 0, 0), .39, (1, 0, 0), rubber, .02, .03) for k in (0, 1)]
SIDE = V((-1.24, 7.0, 4.58))                                                      # the small chamber on the hose
hose += [slab([tuple(SIDE + p) for p in ((-.27, .42, -.32), (.27, .42, -.32), (.27, .28, .3), (-.27, .28, .3))], .95, black, .12, .1), pipe([SIDE + (-.4, -.1, -.1), SIDE + (0, -.1, 0)], .25, rubber, 20)]
hose += [pipe([(-1.76, 7.97, 3.04), (-1.76, 7.97, 3.2), (-1.74, 7.95, 3.36), (-1.7, 7.92, 3.7)], [.125, .14, .17, .22], rubber, 24), ring((-1.76, 7.97, 3.18), .135, (0, 0, 1), rubber, .02, .02)]
join('air_hose', hose)


def clamp(name, c, r, d):
    """A band around a hose, with its screw."""
    ring(c, r, d, steel, .05, .02, 60).name = name
    s = c + V((0, 0, 1)) * (r + .06) + V((0, .12, 0))
    join(name + '_screw', [pipe([s - (0, .13, 0), s + (0, .1, 0)], .055, steel, 14), pipe([s + (0, .1, 0), s + (0, .17, 0)], .08, steel, 6)])


clamp('air_hose_clamp', OUT + (-.06, 0, 0), .4, (1, 0, 0))
clamp('air_hose_lower_clamp', THROTTLE + (0, .16, 0), .37, (0, 1, 0))
JOINT = V((-1.76, 7.97, 3.02))                                                     # where the ventilation hose meets the air hose
join('vent_hose', [pipe(curve([JOINT + (0, 0, .06), JOINT + (0, 0, -.12), JOINT + (.01, .01, -.3), (-1.6, 8.0, 2.5), (-1.2, 8.02, 2.4), (-.72, 8.03, 2.36), (-.44, 8.04, 2.24), (-.36, 8.05, 1.98), (-.37, 8.04, 1.78)]), .115, brown, 20), pipe([(-.37, 8.04, 1.85), (-.42, 8.0, 1.66), (-.7, 7.98, 1.66)], .1, alloy, 16)] + [ring(p, .115, d, steel, .025, .012) for p, d in ((JOINT + (0, 0, -.06), (0, 0, 1)), ((-.365, 8.05, 1.93), (0, 0, 1)))] +
     [pipe([V(p) + q for q in ((0, .12, 0), (.1, .16, .01), (.16, .13, .03), (.16, .13, -.03), (.1, .16, -.01), (0, .12, 0))], .012, steel, 6) for p in (JOINT + (.03, 0, -.06), (-.37, 8.05, 1.93))])
inlet = [(-4.85, 7.72, 3.48), (-3.75, 7.72, 3.48), (-2.62, 7.62, 3.72), (-2.2, 7.42, 4.22), (-2.28, 7.22, 4.68), (-2.9, 7.2, 4.72), (-4.72, 7.52, 4.05)]
core = np.mean(inlet, 0)
foot = [tuple(V(p) + (V(p) - core) * (.07, 0, .1) - (0, .28, 0)) for p in inlet]
join('air_inlet', [slab(inlet[::-1], .3, black, .2, .09, .04), slab(foot[::-1], .6, black, .16, .03), pipe(curve([(-4.75, 6.85, 4.15), (-3.69, 6.75, 4.5), (-2.59, 6.68, 4.8), (-1.7, 6.6, 5.05), (-1.12, 6.58, 5.36), tuple(turn(port, CASE) + (-.2, 0, .04)), tuple(turn(port, CASE))]), .27, black, 24)] +
     [ring(p, .27, d, black, .025, .02) for p, d in (((-3.2, 6.72, 4.64), (1, 0, .25)), ((-2.1, 6.64, 4.93), (1, 0, .28)))] + [bolt((x, 7.42, 3.42), .1, steel) for x in (-4.55, -3.1)] + [slab([(x - .22, 7.4, 3.6), (x + .22, 7.4, 3.6), (x + .22, 7.4, 3.3), (x - .22, 7.4, 3.3)][::-1], .06, black, .08, .01) for x in (-4.55, -3.1)] +
     [slab([(-2.8, 7.52, 3.8), (-2.4, 7.52, 3.8), (-2.42, 7.52, 3.3), (-2.78, 7.52, 3.3)], .05, steel, .06, .01), upright(POST[0], POST[2], [(7.5, .13), (7.56, .13), (7.56, .001)], label, 28), bolt((POST[0], 7.58, POST[2]), .11, steel)] + [pipe([(-4.45 + k * .1, 6.98 - k * .01, 4.4 + k * .035), (-4.38 + k * .1, 6.7, 4.52 + k * .035)], .02, soot, 6) for k in range(12)])

# ---- the inverter, built level and then sloped
I = INVERTER
up = lambda x, y, z: tuple(I + (x, y, z))
body = [slab([up(-1.72, 0, -1.02), up(1.62, 0, -1.02), up(1.72, 0, -.1), up(1.3, 0, 1.05), up(-1.6, 0, 1.05), up(-1.72, 0, .2)][::-1], 1.05, alloy, .12, .04, .03), slab([up(-1.6, .1, -1.04), up(1.62, .1, -1.04), up(1.62, .1, -.82), up(-1.6, .1, -.82)][::-1], .3, alloy, .06, .03)]
body += [box(I, (-1.7, 1.6), (y - .025, y + .025), (1.0, 1.1), alloy, .015) for y in (-.3, -.55, -.8)] + [box(I, (x - .025, x + .025), (-.95, -.1), (1.0, 1.1), alloy, .015) for x in np.linspace(-1.4, 1.2, 8)]
channel = [(-1.42, -.8), (1.6, -.8), (1.6, -.3), (-.72, -.3), (-.86, -.1), (-.86, .62), (-1.05, .78), (-1.22, .7), (-1.28, .1), (-1.42, -.1)]
body += [slab([up(x, .13, z) for x, z in channel][::-1], .15, black, .12, .025)]
ridge = [(-1.27, -.62), (-.55, -.62), (-.4, -.52), (-.2, -.52), (-.05, -.64), (.55, -.64), (.7, -.54), (.9, -.54), (1.05, -.65), (1.42, -.65), (1.46, -.5), (1.42, -.42), (.95, -.42), (.8, -.34), (.65, -.34), (.5, -.42), (-.1, -.42), (-.25, -.34), (-.45, -.34), (-.75, -.42), (-1.0, -.2), (-1.02, .5), (-1.1, .6), (-1.16, .45), (-1.27, -.2)]
body += [pipe([V(up(x, .125, z)) for x, z in ridge + ridge[:1]], .035, black, 8)]
body += [slab([up(-.72, .3, -.16), up(1.62, .3, -.16), up(1.66, .3, .4), up(1.28, .3, .88), up(-.78, .3, .84)][::-1], .32, black, .1, .06, .02), slab([up(-.75, .12, .9), up(1.1, .12, .92), up(1.02, .12, 1.12), up(-.65, .12, 1.12)][::-1], .1, black, .1, .02), pipe(curve([V(up(-.3, .1, 1.02)), V(up(-.1, .2, 1.05)), V(up(.3, .2, 1.06)), V(up(.5, .1, 1.02))]), .05, black, 10)]
body += [bolt(up(x, h, z), .085, steel) for x, h, z in ((-1.46, .13, -.7), (-.56, .13, -.72), (.44, .13, -.75), (1.52, .13, -.72), (-.52, .13, -.24), (.46, .13, -.24), (1.52, .13, -.34), (-1.36, .13, .08), (-.98, .13, .74), (-.62, .12, 1.02), (.92, .12, 1.03), (-1.5, .1, -.93), (-1.2, .1, -.93), (-.42, .1, -.93), (.1, .1, -.93), (.42, .1, -.93), (1.35, .1, -.93))]
body += sticker([up(-.6, .305, -.02), up(.14, .305, -.02), up(.14, .305, .3), up(-.6, .305, .3)], label, 7) + sticker([up(-.6, .315, -.02), up(.14, .315, -.02), up(.14, .315, .06), up(-.6, .315, .06)], orange, 1) + sticker([up(-1.42, .012, .72), up(-1.12, .012, .72), up(-1.12, .012, .98), up(-1.42, .012, .98)], label, 5)
body += [box(I, (-2.0, -1.62), (-.6, .06), (-1.0, -.45), black, .06), slab([up(-1.95, .16, -.12), up(-1.6, .16, -.12), up(-1.42, .16, .15), up(-1.5, .16, .42), up(-1.9, .16, .38)][::-1], .12, soot, .06, .01)] + [box(I, (x - .012, x + .012), (.12, .2), (-.1, .38), soot, .005) for x in (-1.85, -1.74, -1.63)] + [box(I, (-1.92, -1.52), (.12, .2), (z - .012, z + .012), soot, .005) for z in (0, .12, .25)]
collars = []
for x in (-.03, .95):                                                              # the metal collars of the motor cables
    collars += [box(I, (x - .33, x + .33), (-.22, .1), (-1.2, -1.0), alloy, .1), box(I, (x - .28, x + .28), (-.18, .07), (-1.42, -1.15), steel, .1)]
collars += [pipe([V(up(-.92, -.06, -1.0)), V(up(-.92, -.06, -1.22))], .34, alloy, 32), pipe([V(up(-.92, -.06, -1.18)), V(up(-.92, -.06, -1.4))], .36, black, 32), box(I, (-1.02, -.82), (.24, .36), (-1.42, -1.14), black, .03)]
body += collars + [slab([up(1.62, .14, -.98), up(1.95, .2, -.95), up(2.05, .1, -.45), up(1.9, .05, -.3), up(1.66, .12, -.6)][::-1], .05, steel, .1, .01), bolt(up(1.82, .16, -.7), .1, steel)]
tilt([join('inverter', body)], I, LEAN)

# ---- high-voltage cables. The one on the car's right side leaves the inverter to the rear, almost level
R = lambda x, y, z: turn(I + (x, y, z), I)
boot = [R(-.92, -.06, -1.38), R(-.92, -.05, -1.5), V((2.28, 7.62, 3.0)), V((2.29, 7.72, 2.8)), V((2.3, 7.78, 2.7))]
main = curve([(2.3, 7.78, 2.72), (2.42, 7.9, 2.2), (2.52, 7.98, 1.75), (2.53, 8.0, 1.45), (2.36, 7.95, 1.18), (2.0, 7.72, 1.1), (1.7, 7.2, 1.05), (1.6, 6.3, 1.1), (1.75, 5.4, 1.2)], .1)
wires = [pipe(boot, [.3, .33, .3, .27, .19], orange_dark, 32), pipe(main, [.165 if i < 11 else .13 for i in range(len(main))], orange, 20)]
saddle = V((2.53, 7.98, 1.62))
wires += [slab([(2.33, 8.18, 1.84), (2.72, 8.18, 1.86), (2.7, 8.22, 1.02), (2.36, 8.22, 1.02)], .34, black, .05, .05, .02), box(saddle, (.2, .3), (-1.1, .12), (-.12, .12), steel, .03)]
steel_wire = m.material('braid', (.4, .4, .38), .7, .45)
paths = [[R(-.03, -.06, -1.4), (3.17, 7.52, 3.0), (3.2, 7.56, 2.78), (3.08, 7.54, 2.62)], [R(.95, -.06, -1.4), (4.17, 7.45, 3.0), (4.15, 7.52, 2.74), (3.95, 7.55, 2.54)]]
for p in paths:                                                                    # shielding: crossed wires over an orange core
    c = curve(p, .05)
    wires.append(pipe(c, .15, orange, 16))
    for turnway in (1, -1):
        for k in range(13):
            line, a = [], None
            for i, q in enumerate(c):
                d = c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]
                d /= np.linalg.norm(d)
                a = np.cross(d, (0, 1, 0)) if a is None else a - d * (a @ d)
                a /= np.linalg.norm(a)
                t = turnway * i * .22 + 2 * math.pi * k / 13
                line.append(q + .165 * (a * math.cos(t) + np.cross(d, a) * math.sin(t)))
            wires.append(pipe(line, .012, steel_wire, 4))
tail = [[(3.08, 7.54, 2.62), (2.85, 7.42, 2.58), (2.5, 7.3, 2.55), (2.2, 7.33, 2.45), (2.02, 7.36, 2.13), (1.88, 7.32, 1.8), (1.9, 7.26, 1.55), (2.12, 7.15, 1.36), (2.42, 6.95, 1.3), (2.6, 6.5, 1.3), (2.6, 5.7, 1.35)],
        [(3.95, 7.55, 2.54), (3.6, 7.52, 2.48), (3.25, 7.4, 2.5), (2.9, 7.15, 2.45), (2.4, 7.02, 2.42), (2.0, 6.95, 2.25), (1.72, 6.85, 1.9), (1.75, 6.65, 1.55), (2.05, 6.3, 1.4), (2.2, 5.6, 1.4)]]
wires += [ribbed(p, .145, orange, .08, .022, 16) for p in tail] + [pipe(curve(p, .06), .15, dark, 16) for p in ([(2.0, 7.36, 2.1), (1.93, 7.34, 1.93)], [(2.3, 7.33, 2.49), (2.18, 7.33, 2.42)])]
join('high_voltage_cables', wires)
harness = [(5.5, 7.2, 1.72), (5.32, 7.32, 1.78), (5.17, 7.66, 1.98), (5.1, 7.95, 2.4), (5.03, 8.0, 2.75), (4.92, 7.96, 3.08), (4.7, 7.85, 3.22), (3.9, 7.82, 3.24), (3.0, 7.82, 3.24), (2.2, 7.82, 3.2), (1.75, 7.82, 3.2), (1.5, 7.78, 3.26), (1.34, 7.68, 3.46), (1.26, 7.55, 3.8), (1.22, 7.35, 4.2), (1.22, 7.1, 4.6), (1.32, 6.9, 4.85), (1.5, 6.78, 4.95)]
line = curve(harness, .07)
join('main_harness', [pipe(line, [.125 + .008 * math.sin(i * 1.7) for i in range(len(line))], dark, 16)] + [ring(p, .13, d, soot, .03, .015) for p, d in (((1.9, 7.82, 3.2), (1, 0, 0)), ((4.75, 7.85, 3.22), (1, 0, 0)), ((1.26, 7.55, 3.8), (0, -.5, 1)))] + [box((1.75, 7.68, 3.28), (-.13, .13), (-.18, .02), (-.08, .12), soot, .03)] +
     [pipe(curve([(1.4, 6.85, 4.9), (1.52 + k * .03, 6.8, 5.0), (1.62, 6.72 - k * .03, 5.02 + k * .03)]), .018, c, 6) for k, c in enumerate((green, label, yellow, orange, label))])
gray = m.material('conduit', (.15, .148, .14), 0, .65)
conduit = [ribbed([(.78, 8.02, 1.4), (.98, 8.02, 1.3), (1.3, 8.02, 1.36), (1.72, 7.99, 1.49), (2.1, 7.96, 1.6), (2.45, 7.92, 1.72), (2.75, 7.6, 1.85), (2.85, 6.8, 1.9)], .165, gray, .05, .016, 20), ring((1.72, 7.99, 1.49), .165, (1, -.08, .32), soot, .11, .014), ribbed([(.95, 8.04, 1.46), (1.08, 8.08, 1.6), (1.14, 8.12, 1.78)], .065, gray, .05, .012, 12),
           ribbed([(-3.7, 7.86, 1.6), (-3.98, 7.9, 1.72), (-4.16, 7.8, 1.95), (-4.2, 7.6, 2.4), (-4.12, 7.3, 2.85), (-4.1, 6.9, 3.05), (-4.2, 6.2, 3.2)], .075, dark, .06, .012, 12)]
conduit += [slab([(-.66, 8.24, 1.86), (.28, 8.24, 1.86), (.28, 8.24, 1.53), (-.66, 8.24, 1.53)], .17, black, .05, .03), slab([(-.6, 8.255, 1.8), (.0, 8.255, 1.8), (.0, 8.255, 1.6), (-.6, 8.255, 1.6)], .05, black, .04, .015), slab([(.26, 8.2, 1.82), (.8, 8.16, 1.66), (.82, 8.16, 1.3), (.3, 8.2, 1.34)], .24, black, .06, .04)]     # the wire channels on the cylinder head
conduit += [slab([(-.15, 8.1, 2.4), (.12, 8.1, 2.4), (.12, 8.14, 2.04), (-.15, 8.14, 2.04)], .3, black, .04, .04), slab([(-.17, 7.86, 2.8), (.14, 7.86, 2.8), (.13, 8.1, 2.36), (-.16, 8.1, 2.36)], .26, black, .04, .04), slab([(-.28, 7.8, 2.96), (.2, 7.8, 2.94), (.2, 7.86, 2.62), (-.18, 7.86, 2.62)], .24, black, .05, .04)]
conduit += [pipe(curve([(-.24, 7.7, 2.8), (-.6, 7.7, 2.81), (-1.05, 7.7, 2.82), (-1.2, 7.68, 2.82)]), .1, brown, 18), ribbed([(-1.18, 7.68, 2.82), (-1.4, 7.67, 2.82), (-1.62, 7.62, 2.86), (-1.7, 7.45, 3.0)], .055, gray, .05, .01, 12), ribbed([(-1.0, 7.66, 2.9), (-1.0, 7.64, 3.0), (-.92, 7.56, 3.12), (-.86, 7.4, 3.17)], .04, gray, .04, .008, 10)]
conduit += [ribbed([(-1.62, 7.95, 2.3), (-1.85, 8.04, 2.2), (-2.12, 8.04, 2.2), (-2.38, 8.03, 2.4), (-2.48, 7.94, 2.7), (-2.46, 7.72, 2.98), (-2.3, 7.56, 3.12)], .06, dark, .05, .012, 12), ribbed([(-1.6, 7.93, 2.36), (-1.88, 8.0, 2.3), (-2.1, 7.98, 2.32), (-2.28, 7.97, 2.46), (-2.36, 7.86, 2.74), (-2.35, 7.66, 2.98), (-2.24, 7.54, 3.08)], .045, gray, .05, .01, 12)]
conduit += [pipe(curve([(.05 * k - .02, 8.1, 1.88), (.05 * k - .06, 8.14, 1.98), (.05 * k - .08, 8.1, 2.08)]), .014, c, 6) for k, c in enumerate((orange, label, brown, green, yellow, label))]
conduit += [pipe(curve([(.88, 7.6, 1.2), (.86, 7.85, 1.45), (.83, 7.92, 1.8), (.84, 7.92, 2.2), (.91, 7.87, 2.6)]), .07, steel, 18), pipe(curve([(.9, 7.88, 2.54), (.95, 7.8, 2.8), (1.04, 7.66, 3.08), (1.14, 7.36, 3.4), (1.14, 6.9, 3.6), (1.08, 6.2, 3.6)]), .1, gray, 18), pipe(curve([(1.24, 6.9, 3.4), (1.32, 7.2, 3.2), (1.55, 7.32, 2.85), (1.74, 7.32, 2.5), (1.78, 7.26, 2.25), (1.7, 7.0, 2.1)]), .085, rubber, 18), ring((1.74, 7.32, 2.48), .085, (.2, 0, -1), label, .05, .014)]
conduit += [ribbed([(.16, 7.72, 2.74), (.4, 7.66, 2.72), (.6, 7.52, 2.8), (.68, 7.3, 2.95), (.68, 6.95, 3.04), (.72, 6.4, 3.1), (.8, 5.8, 3.2)], .075, dark, .05, .012, 12), ribbed([(-2.14, 7.06, 3.8), (-2.18, 6.86, 3.98), (-2.26, 6.5, 4.04), (-2.42, 5.9, 4.0), (-2.44, 5.72, 4.0)], .07, dark, .05, .012, 12)]
join('engine_harness', conduit)
silver_pipe = [(-4.0, 7.9, -.2), (-4.4, 7.95, .7), (-4.75, 7.85, 1.3), (-4.78, 7.65, 2.0), (-4.86, 7.3, 2.6), (-4.92, 6.6, 3.0), (-4.9, 5.6, 3.3)]
join('ac_pipes', [pipe(curve(silver_pipe), .075, steel, 14), pipe(curve([(x + .22, y - .02, z - .05) for x, y, z in silver_pipe[:5]] + [(-4.6, 6.4, 3.1), (-4.6, 5.6, 3.3)]), .11, rubber, 14), box((-4.62, 7.9, 1.15), (-.22, .22), (-.1, .14), (-.13, .13), alloy, .04), upright(-4.72, 1.15, [(8.0, .07), (8.2, .07), (8.2, .1), (8.32, .1), (8.33, .001)], dark, 18), box((-4.72, 7.62, 2.1), (-.13, .13), (-.12, .14), (-.18, .18), alloy, .04), bolt((-4.5, 8.04, 1.15), .07, steel), box((-4.75, 7.0, 2.2), (-.5, .1), (-.06, .06), (-.12, .12), steel, .02), box((-4.75, 7.0, 2.2), (-.06, .06), (-.06, .55), (-.12, .0), steel, .02), box((-5.1, 6.6, 2.2), (-.2, .0), (-.35, .45), (-.12, .12), steel, .02)])


# ---- tanks
def tank_cap(c, r, mark=True):
    parts = [upright(c[0], c[2], [(c[1] - .32, r * .8), (c[1] - .24, r * .8), (c[1] - .24, r), (c[1] - .03, r), (c[1], r * .9), (c[1], .001)], black, 40)] + [pipe([V(c) + (r * math.cos(a), -.23, r * math.sin(a)), V(c) + (r * math.cos(a), -.04, r * math.sin(a))], .016, black, 6) for a in np.linspace(0, 6.28, 28, endpoint=False)]
    if mark:
        parts += [upright(c[0], c[2], [(c[1] - .02, r * .72), (c[1] + .012, r * .72), (c[1] + .012, .001)], yellow, 32)] + [box(c, (-r * w, r * w), (.0, .018), (z - .015, z + .015), dark, .004) for z, w in ((-.12, .4), (-.06, .55), (0, .6), (.06, .55), (.12, .4))]
    return parts


clear = m.material('tank_clear', (.8, .79, .74), 0, .3)                            # a milky wall that shows the coolant inside
clear.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .48
clear.surface_render_method = 'BLENDED'
wide = lambda q, k, y: [(sum(p[0] for p in q) / 4 + (x - sum(p[0] for p in q) / 4) * k, h + y, sum(p[2] for p in q) / 4 + (z - sum(p[2] for p in q) / 4) * k) for x, h, z in q]
C1 = (3.36, 8.56, 1.66)
Q = [(2.97, 8.26, 2.14), (4.12, 8.26, 2.06), (4.08, 8.26, 1.06), (2.97, 8.26, 1.08)]
join('inverter_coolant_tank', [slab(Q, .82, clear, .24, .14, .05), slab(wide(Q, 1.1, -.8), .09, clear, .24, .03), slab(wide(Q, .98, -.89), .85, clear, .22, .02, -.06), slab(wide(Q, .97, -.52), .3, pink, .24, .02, .03), slab(wide(Q, .9, -.82), .86, pink, .2, .02, -.05)] +
     tank_cap(C1, .3) + [pipe([V(C1) - (0, .4, 0), V(C1) - (0, .2, 0)], .22, tank, 28), box((3.3, 7.05, 2.24), (-.16, .16), (-.2, .3), (-.06, .06), tank, .03), bolt((3.3, 7.0, 2.3), .095, steel, (0, .25, 1)), pipe([(3.98, 7.25, 2.05), (4.16, 7.25, 2.32)], .1, tank, 16), pipe(curve([(4.12, 7.25, 2.26), (4.3, 7.22, 2.56), (4.42, 7.12, 2.9), (4.5, 6.9, 3.25)]), .13, rubber, 18), ring((4.17, 7.25, 2.34), .13, (.55, 0, .84), steel, .05, .015)] +
     [slab([(2.72, 7.95, 1.4), (2.8, 7.95, 1.4), (2.8, 7.66, 2.24), (2.72, 7.66, 2.24)], 1.35, steel, .03, .01), box((3.1, 6.5, 2.0), (-.4, .6), (-.6, -.45), (-.7, .3), steel, .03), box((3.1, 6.2, 2.0), (-.1, .3), (-.75, -.3), (-.2, .3), rough, .05)])
C2 = (-5.86, 8.38, 1.66)
Q = [(-6.3, 7.86, 3.42), (-5.32, 7.86, 3.62), (-5.3, 8.14, 1.62), (-6.4, 8.14, 1.46)]
join('coolant_tank', over_arch([slab(Q, 1.05, clear, .26, .14, .03), slab(wide(Q, 1.06, -1.03), .08, clear, .26, .03), slab(wide(Q, .99, -1.1), 1.0, clear, .24, .02, -.06), slab(wide(Q, .96, -.72), .36, pink, .24, .02, .02), slab(wide(Q, .93, -1.06), 1.0, pink, .22, .02, -.05)] +
     tank_cap(C2, .3) + [pipe([V(C2) - (0, .4, 0), V(C2) - (0, .2, 0)], .22, tank, 28)] +
     [slab([(-5.72, 8.06, 1.4), (-5.42, 8.06, 1.4), (-5.42, 8.06, .84), (-5.72, 8.06, .84)], .1, tank, .08, .02), bolt((-5.57, 8.07, 1.0), .085, steel), pipe([(-5.36, 7.62, 3.3), (-5.32, 7.62, 3.74)], .1, tank, 18), pipe([(-5.4, 7.0, 3.5), (-5.34, 6.98, 3.98)], .11, tank, 18), pipe([(-6.05, 7.95, 1.5), (-6.08, 7.98, 1.22)], .05, tank, 12), box((-5.9, 6.95, 3.6), (-.16, .16), (-.12, .16), (-.03, .05), tank, .03), bolt((-5.9, 6.97, 3.66), .085, steel, (0, 0, 1)), box((-5.25, 6.7, 2.6), (-.1, .1), (-.35, .15), (-.4, .4), white, .03)]))
C3 = (3.68, 9.0, .8)
join('brake_fluid_tank', [slab([(3.2, 8.68, .5), (4.32, 8.68, .5), (4.18, 8.68, 1.36), (3.12, 8.68, 1.4)][::-1], .42, tank, .15, .07, .04), slab([(3.04, 8.3, .42), (4.42, 8.3, .42), (4.3, 8.3, 1.46), (2.96, 8.3, 1.5)][::-1], .28, tank, .12, .03), slab([(2.6, 8.2, .85), (3.0, 8.22, .7), (3.0, 8.22, 1.3), (2.65, 8.2, 1.3)][::-1], .08, tank, .05, .01)] + tank_cap(C3, .29, False) +
     sticker([(3.4, 8.69, 1.02), (3.95, 8.69, 1.0), (3.93, 8.69, 1.3), (3.38, 8.69, 1.32)], yellow, 5) + [box((3.65, 7.9, .5), (-.45, .45), (-.5, .15), (-4.35, .75), rough, .15), pipe([(3.65, 7.75, -3.4), (3.65, 7.75, -2.9)], .95, dark, 36), box((4.35, 7.85, -.6), (-.35, .35), (-.5, .3), (-.8, .6), alloy, .08)] +
     [pipe(curve([(4.4 - k * .16, 8.1, -.2), (4.45 - k * .16, 8.4, .1), (4.2 - k * .1, 8.35, -1.2), (3.9 - k * .1, 8.2, -3.4)]), .035, steel, 8) for k in range(3)])
join('fuse_box', over_arch(fuses.build() + [box((5.4, 7.0, 2.2), (-.12, .15), (-.12, .18), (-.15, .15), black, .02)] + [box((x, y, z), (-.09, .09), (-.18, .1), (-.03, .05), black, .02) for x, y, z in ((5.7, 7.0, 3.26), (6.3, 7.0, 3.26))] + [box((6.0, 6.6, z), (-.3, .3), (-.75, .4), (-.15, .15), white, .03) for z in (1.3, 2.6)]))
join('engine_computer', [slab([(4.36, 8.16, 1.42), (4.62, 8.16, 1.32), (5.14, 7.86, 2.88), (4.86, 7.86, 3.02)][::-1], 1.15, soot, .04, .02)] + [slab([tuple(V((4.4, 8.12, 1.5)) + V((.5, -.28, 1.5)) * t + p) for p in ((-.06, .03, -.02), (.0, .03, -.04), (.01, .03, .02), (-.05, .03, .04))][::-1], 1.0, soot, .01, .005) for t in np.linspace(.05, .95, 8)] +
     [slab([tuple(V((4.66, 8.2, 1.5)) + V((.5, -.28, 1.5)) * t + p) for p in ((0, 0, 0), (.2, 0, -.07), (.36, -.12, .42), (.16, -.12, .5))][::-1], .5, gray, .04, .02) for t in (.02, .55)] + [pipe(curve([(5.0, 7.95, 1.85), (5.05, 8.1, 1.6), (4.98, 8.12, 1.2), (4.8, 8.1, .9), (4.75, 7.9, .5), (4.8, 7.3, .2)]), .16, rubber, 18), ring((4.96, 8.12, 1.15), .16, (.1, 0, 1), dark, .05, .02), box((5.0, 7.0, 2.2), (-.1, .35), (-.3, .1), (-.5, .5), white, .03)])

# ---- the front: radiator, fans, the panel over them, latch, washer, hose
fans = []
for x in (-1.65, 1.65):
    fans += [loft('r', [[(x + r * math.cos(a), 4.5 + r * math.sin(a), z) for z, r in ((6.1, 1.5), (6.45, 1.5), (6.45, 1.42), (6.1, 1.42))] for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], black, 30, True), pipe([(x, 4.5, 6.02), (x, 4.5, 6.5)], .4, black, 28)]
    fans += [pipe([(x, 4.5, 6.04), (x + 1.5 * math.cos(a), 4.5 + 1.5 * math.sin(a), 6.06)], .05, black, 8) for a in (.5, 1.6, 2.7, 3.8, 4.9, 6.0)]
    for k in range(7):
        a = 2 * math.pi * k / 7
        fans.append(loft('b', [[(x + r * math.cos(a + w), 4.5 + r * math.sin(a + w), z) for w, z in ((-.18, 6.18), (.16, 6.34), (.16, 6.37), (-.18, 6.21))] for r in (.3, .8, 1.4)], black))
fans += [block(a, b, (6.42, 6.64), black, .03) for a, b in (((-3.35, 3.35), (5.95, 6.5)), ((-3.35, 3.35), (2.7, 3.1)), ((-3.35, -3.1), (2.7, 6.5)), ((3.1, 3.35), (2.7, 6.5)), ((-.2, .2), (2.7, 6.5)))]
join('radiator_fans', fans)
join('radiator', [block((-3.65, 3.65), (2.7, 6.55), (6.62, 6.85), dark, .04), block((-3.8, -3.45), (2.6, 6.65), (6.55, 6.95), black, .08), block((3.45, 3.8), (2.6, 6.65), (6.55, 6.95), black, .08), upright(-1.0, 6.72, [(6.4, .2), (6.72, .2), (6.72, .28), (6.86, .28), (6.88, .001)], dark, 28)] + [block((-3.45, 3.45), (y, y + .012), (6.84, 6.87), soot, .004) for y in np.linspace(2.8, 6.4, 26)])
BACK = [(-5.05, 5.4), (-2.7, 5.33), (-1.5, 5.52), (-.8, 5.84), (.65, 5.88), (1.15, 5.55), (2.5, 5.5), (4.95, 5.42)]
FRONT = [(-5.05, 6.2), (-3.0, 6.72), (0, 7.2), (1.8, 7.03), (3.2, 6.72), (4.95, 6.2)]
rows = []
for x in np.linspace(-5.0, 4.95, 80):
    b, f = float(np.interp(x, *zip(*BACK))), float(np.interp(x, *zip(*FRONT)))
    y0, swell = 7.02 - .015 * abs(x), .05 * math.exp(-((x - .7) / .9) ** 2)
    step = .5
    zs = [b, b + .02, b + .1, b + (f - b) * step - .05, b + (f - b) * step + .04, f - .1, f]
    ys = [y0 - .12, y0, y0 + .04, y0 + .09 + swell, y0 + .16 + swell, y0 + .3, y0 + .3]
    rows.append([(x, y, z) for y, z in zip(ys, zs)] + [(x, y - .05, z) for y, z in list(zip(ys, zs))[:0:-1]])
panel = [loft('p', rows, black, 30)]
over = lambda x, z: 7.02 - .015 * abs(x) + float(np.interp((z - float(np.interp(x, *zip(*BACK)))) / (float(np.interp(x, *zip(*FRONT))) - float(np.interp(x, *zip(*BACK)))), (0, .1, .45, .55, .95, 1), (.02, .04, .09, .16, .3, .3)))
for x, z in ((-3.6, 5.85), (-1.35, 5.95), (3.75, 5.8), (-4.55, 6.1), (4.6, 6.1)):   # push clips
    y = over(x, z)
    panel += [upright(x, z, [(y - .02, .17), (y + .03, .17), (y + .035, .12), (y + .02, .1), (y + .05, .09), (y + .05, .001)], dark, 24)]
for x in (-2.68, 2.45):                                                            # the rubber stops for the hood
    y = over(x, 5.92)
    panel += [upright(x, 5.92, [(y - .02, .21), (y + .025, .21), (y + .025, .001)], white, 28), upright(x, 5.92, [(y, .12), (y + .16, .12), (y + .18, .07), (y + .12, .05), (y + .12, .001)], dark, 24)]
for a, b, c, d in (((-2.4, 5.58), (-1.62, 5.7), (-1.66, 6.02), (-2.44, 5.9)), ((1.05, 5.78), (2.0, 5.62), (2.05, 6.15), (1.14, 6.3))):
    panel += sticker([(x, over(x, z) + .03, z) for x, z in (a, b, c, d)], yellow, 8)
panel += [slab([(.34, 7.36, 6.5), (1.12, 7.36, 6.5), (1.2, 7.4, 6.95), (.26, 7.4, 7.0)][::-1], .1, dark, .2, .03), ring((.73, 7.33, 6.74), .44, (0, 1, -.15), black, .03, .05)]
join('radiator_cover', panel)
L = V((0, 6.9, 5.62))
coil = [L + (-.05 + .62 * t / 150, .02 + .1 * math.sin(t * .5), .04 + .1 * math.cos(t * .5)) for t in range(150)]
join('hood_latch', [box(L, (-.55, .7), (-.35, -.12), (-.06, .3), steel, .03), box(L, (-.5, .55), (-.2, .03), (.12, .2), rough, .02), box(L, (-.12, .06), (-.1, .22), (.1, .28), steel, .02), pipe(coil, .018, chrome, 6), box(L, (.55, .85), (-.12, .02), (0, .12), label, .03), box(L, (-.3, .4), (-.6, -.3), (.15, 1.1), steel, .03), pipe(curve([L + (.8, -.05, .05), L + (1.3, 0, -.05), L + (2.2, .02, -.2), L + (3.8, 0, -.25), L + (5.1, .1, -.6)]), .03, dark, 8)] + [bolt(L + (x, -.12, .24), .06, steel) for x in (-.4, .3)])
W = V((-4.69, 7.24, 5.1))
join('washer_filler', [upright(W[0], W[2], [(6.95, .27), (7.12, .29), (7.14, .001)], tank, 32), upright(W[0], W[2], [(7.1, .31), (7.22, .31), (7.25, .27), (7.25, .001)], soot, 40), ring(W + (0, -.01, 0), .2, (0, 1, 0), dark, .02, .015), box(W, (-.12, .12), (0, .03), (-.02, .02), dark, .008), pipe(curve([W + (0, -.2, 0), W + (-.02, -.8, .02), W + (-.2, -1.5, -.05), W + (-.4, -1.9, -.1)]), .22, tank, 20)])
cool = [(-5.33, 7.62, 3.6), (-5.3, 7.6, 3.85), (-5.2, 7.4, 4.05), (-4.98, 7.1, 4.2), (-4.65, 6.82, 4.5), (-4.4, 6.78, 4.85), (-4.05, 6.78, 5.0), (-3.45, 6.8, 5.02), (-2.95, 6.8, 5.02), (-2.5, 6.85, 5.0), (-1.95, 6.86, 5.02), (-1.45, 6.76, 5.42), (-.9, 6.68, 5.66), (-.2, 6.65, 5.66), (.5, 6.65, 5.62), (1.05, 6.6, 5.45), (1.35, 6.45, 5.2), (1.5, 6.3, 5.0)]
join('coolant_hose', [pipe(curve(cool), .13, rubber, 18), ring((-3.05, 6.8, 5.02), .13, (1, 0, 0), steel, .06, .015), box((-3.62, 6.8, 5.02), (-.16, .16), (-.2, .2), (-.18, .18), black, .04), box((-3.62, 6.8, 5.2), (-.12, .12), (-.2, .18), (-.05, .3), black, .03), ring((-2.65, 6.83, 5.01), .13, (1, .1, 0), dark, .03, .012)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects), 'faces,', len(bpy.context.scene.objects), 'objects')
bpy.ops.export_scene.gltf(filepath=f'{out}/bay.glb', use_selection=True, export_yup=True, export_apply=True)
