# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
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
import engine
import fuses
from engine import BORE, ENGINE, INVERTER, LEAN, LOW_PIPE, POST, TAB, TANK_LOW, TANK_TOP, THROTTLE
from shapes import LAMP, block, bolt, crate, curve, cut, join, lamp_panel, loft, pipe, prism, ribbed, ring, slab, tilt, upright
from skin import cowl_line, cowl_seal, cowl_strip, cowl_top, hood_rear, on_skin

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
CASE = ENGINE + (2.0, 2.41, 3.17)                                                  # the middle of the seam between the filter's case and its cap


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


def over_arch(parts):
    """The parts with their lower side cut round where the wheel arches are."""
    for o in parts:
        p = V([v.co for v in o.data.vertices])
        x, y, z = p[:, 0], p[:, 2], -p[:, 1]
        if np.abs(x).max() > 5.2 and np.hypot(np.maximum(y.min() - 3.07, 0), np.clip(0, z.min(), z.max())) < 3.7:
            cut(o, pipe([(-8, 3.07, 0), (8, 3.07, 0)], 3.7, o.data.materials[0], 96))
    return parts


# ---- the body around the bay
def tower(s):
    """What the front strut stands in: round, hollow, and open below and in the middle of its top."""
    edge = [(6.4, 1.12), (7.8, 1.08), (8.15, 1.02), (8.3, .9), (8.36, .7), (8.36, .44), (8.32, .44), (8.32, .69), (8.265, .87), (8.13, .97), (7.8, 1.03), (6.4, 1.07)]
    return loft('t', [[(s * 5.78 + r * math.cos(a), y, -.38 + r * math.sin(a)) for y, r in edge] for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], white, 35, True)


walls = []
for s in (1, -1):
    side = lambda a, b: tuple(sorted((s * a, s * b)))
    rail = 3.95 if s > 0 else 4.62                                                 # the engine reaches farther out than the transaxle
    arch = [(3.07 + 3.66 * math.sin(a), 3.66 * math.cos(a)) for a in np.radians(np.linspace(0, 180, 37))]
    walls += [loft('w', [[(s * x, y + h, z) for x, h in ((5.2, 0), (7.0, 0), (7.0, .08), (5.2, .08))] for y, z in arch], white), block(side(5.15, 5.3), (4.3, 6.5), (-3.85, 6.4), white, .05), block(side(rail, rail + .55), (4.2, 5.2), (-3.85, 6.1), white, .12), block(side(max(4.4, rail), 5.25), (4.6, 5.0), (-3.6, 3), white, .1),
              block(side(3.7, 3.9), (2.6, 7.0), (6.7, 7.0), white, .08)]
    walls += over_arch([block(side(7.05, 7.11), (6.2, 8.55), (-3.8, 2.4), white, .03), block(side(5.2, 7.0), (6.55, 7.9), (-3.85, -1.35), white, .15),
              tower(s), upright(s * 5.78, -.38, [(8.34, .5), (8.42, .5), (8.44, .42), (8.38, .36), (8.38, .3), (8.52, .26), (8.54, .1), (8.54, .001)], rough, 40)])
    walls += [bolt((s * (5.78 + .72 * math.cos(a)), 8.3, -.38 + .72 * math.sin(a)), .09, steel) for a in ((-.77,) if s > 0 else (-2.93, 1.3, -.77))]      # the other two on the left hold the brake fluid reservoir, and are in hydraulics.py
for s in (1, -1):                                                                  # the sheet over the wheel and the side wall are open below the towers
    for o in walls:
        p = V([v.co for v in o.data.vertices])
        if (p[:, 0] * s > 5.1).all() and np.abs(p[:, 0]).max() < 7.01 and np.ptp(p[:, 1]) > 7 and p[:, 2].min() < 4.4:
            cut(o, upright(s * 5.78, -.38, [(6.05, 1.06), (7.0, 1.06)], white, 48))
for s in (1, -1):                                                                  # the hoses of the inverter's radiator go through the front posts
    for o in walls:
        if all(3.6 < abs(v.co.x) < 4.5 and v.co.y < -6.6 for v in o.data.vertices) and o.data.vertices[0].co.x * s > 0:
            cut(o, pipe([(s * 4.05, 5.97, 6.5), (s * 4.05, 5.97, 7.2)], .21, white, 32))
for o in walls:                                                                    # and the lower hose of the engine's coolant tank through the right wall
    if all(-5.31 < v.co.x < -5.14 for v in o.data.vertices):
        cut(o, pipe([(-5.6, 6.3, 4.35), (-4.9, 6.1, 4.55)], .42, white, 32))
# the edges that the front fenders are bolted to, the sheet metal around the struts, the dark shields at the rear, and the hinges of the hood
FENDER = [(-.84, 6.83), (-.42, 7.08), (-.1, 7.15), (.7, 7.13), (2.0, 7.02), (3.56, 6.87)]                # z, x of the fender's inner edge
fender = lambda z: float(np.interp(z, *zip(*FENDER)))
ledge = lambda z: on_skin(fender(z), z=z) - .46
ledge_in = lambda z: float(np.interp(z, (-.6, .5, 2.5, 3.35), (6.74, 6.72, 6.64, 6.56)))
for s in (1, -1):
    rows, drop = [], .13 if s > 0 else .38                                         # the lip is short on the left, where the cover of the fuse box comes up beside it
    for z in np.linspace(-.6, 3.3, 40):
        x0, x1, y0, y1 = fender(z) - .012, ledge_in(z), on_skin(fender(z), z=z) - .08, ledge(z)
        rows.append([(s * x, y, z) for x, y in ((x0, y0), (x0, y1 + .03), (x0 - .03, y1), (x1 + .03, y1), (x1, y1 - .03), (x1 - .01, y1 - drop), (x1 + .03, y1 - drop), (x1 + .04, y1 - .06), (x0 + .04, y1 - .05), (x0 + .05, y0))])
    edge_of = loft('w', rows, white, 40)
    for z in (.3, 2.45):
        x = (fender(z) + ledge_in(z)) / 2
        cut(edge_of, upright(s * x, z, [(ledge(z) - .2, .06), (ledge(z) + .2, .06)], white, 20))
    walls += [edge_of] + [bolt((s * (fender(z) + ledge_in(z)) / 2, ledge(z), z), .1, white) for z in (-.1, 3.05)]
    walls.append(loft('w', [[(s * x, y, z) for z, y in ((-1.4, 8.0), (-.1, 8.0), (.38, 7.9), (.64, 7.66), (.74, 7.3), (.76, 6.5), (.7, 6.5), (.68, 7.3), (.58, 7.6), (.34, 7.84), (-.1, 7.93), (-1.4, 7.93))] for x in (5.3, 5.9, 6.5, 7.06)], white, 40))
    walls += [block(tuple(sorted((s * 6.58, s * 6.66))), (7.95, 8.75), (-.5, .62), dark, .03)]
    for o in walls[-2:]:                                                           # neither reaches into the tower
        cut(o, upright(s * 5.78, -.38, [(6.2, 1.05), (7.8, 1.05), (8.14, .99), (8.28, .88), (8.34, .69)], white, 48))
    walls += [loft('w', [[(s * (6.62 + a), y, z + b) for a, b in ((-.03, -w), (.03, -w), (.03, w), (-.03, w))] for y, z, w in ((8.9, -.75, .3), (9.5, -.95, .26), (10.0, -1.15, .18), (10.2, -1.2, .1))], white, 30), pipe([(s * 6.4, 10.1, -1.2), (s * 6.68, 10.1, -1.2)], .07, steel, 16)]
join('bay_body', walls)
# the white panels between the headlights and the bay: the headlights are bolted to them, and the stops for the hood stand on them
INNER = [(6.3, 3.42), (6.05, 3.85), (5.8, 4.1), (5.46, 4.42), (5.32, 4.78), (5.2, 5.12), (5.0, 5.48), (4.62, 5.74), (4.1, 5.9)]        # their edge toward the bay
for s in (1, -1):
    line = curve([(x, lamp_panel(z), z) for x, z in INNER], .12)
    outer = [(x + .03, z) for x, _, z in curve(LAMP, .2)]
    shape = [(s * x, lamp_panel(z), z) for x, z in [*outer, (4.1, 6.5)] + [(p[0], p[2]) for p in line[::-1]]]
    panel = [slab(shape[::-s], .05, white, .03, .015), loft('w', [[(s * (x + a), y - b, z + a) for a, b in ((.02, .01), (-.02, .03), (-.03, .1), (-.02, .42), (.01, .42), (.0, .1), (.03, .05))] for x, y, z in line], white, 40)]
    for x, z, r in ((5.37, 4.98, .055), (5.16, 5.55, .075)):
        cut(panel[0], upright(s * x, z, [(lamp_panel(z) - .3, r), (lamp_panel(z) + .3, r)], white, 24))
    y = lamp_panel(6.05)
    panel += [upright(s * 4.47, 6.03, [(y - .02, .2), (y + .04, .2), (y + .06, .15), (y + .42, .14), (y + .45, .12), (y + .45, .07), (y + .36, .06), (y + .36, .001)], dark, 28)]
    if s < 0:                                                                      # the socket for the hood's prop rod
        y = lamp_panel(5.22)
        panel += [upright(-5.33, 5.22, [(y - .02, .1), (y + .04, .1), (y + .06, .07), (y + .2, .065), (y + .2, .035), (y + .1, .001)], dark, 24)]
    join('bay_side_panel' + ('' if s > 0 else '_r'), panel)

# ---- the cowl: it rises from the hood's seal to the windshield, with the air intake on the car's right side
gloss = m.material('trim_black', (.012, .012, .014), 0, .2)
edge = cowl_seal
rows = []
for x in np.linspace(-5.77, 5.71, 100):
    line = [(-3.85, 9.1), (-1.6, 9.4), (cowl_strip(x) - .3, 9.6), *cowl_line(x), (edge(x), 9.24)]
    rows.append([(x, y, z) for z, y in line] + [(x, y - .05, z) for z, y in line[:0:-1]])
cowl = [loft('c', rows, black, 25), pipe(curve([(x, 9.4, edge(x) - .06) for x in np.linspace(-5.75, 5.7, 24)], .15), .085, rubber, 12)]
skirt = [x for x in np.linspace(-5.35, 3.02, 90)]
lip = lambda x: .27 * min(1, max(.02, (3.05 - x) / .5)) ** .5 * min(1, max(.1, (x + 5.45) / .4))      # how far the shelf in front of the seal reaches
cowl += [loft('c', [[(x, y, edge(x) + z * lip(x) / .34) for z, y in ((-.06, 9.3), (.0, 9.27), (.03, 9.2), (.06, 9.04), (.1, 9.0), (.3, 8.97), (.34, 8.93), (.345, 8.82), (.31, 8.82), (.29, 8.9), (.08, 8.94), (-.02, 9.1), (-.08, 9.22))] for x in skirt], black, 25)]
for x in (-4.6, -3.51, -2.27, -.97, -.18, .03, .48, 1.67):                         # upright gussets
    cowl += [loft('g', [[(x + w, y, edge(x) + z) for z, y in ((.02, 8.98), (.02, 9.24), (.06, 9.22), (.27, 8.99))] for w in (-.014, .014)], black, 20)]
for x in (-3.75, -2.51, -.87, .67, 2.07):                                          # slots with their clips
    cowl += [block((x - .1, x + .1), (8.96, 8.995), (edge(x) + .13, edge(x) + .24), dark, .01), block((x - .13, x + .13), (8.97, 9.02), (edge(x) + .235, edge(x) + .26), black, .01), block((x - .13, x - .1), (8.97, 9.02), (edge(x) + .12, edge(x) + .26), black, .01), block((x + .1, x + .13), (8.97, 9.02), (edge(x) + .12, edge(x) + .26), black, .01)]


def spot(x, k, h=0):
    """A point on the sloping front of the cowl, k from its foot to the line under the hood's edge, and h above it."""
    z0, z1 = edge(x) - .32, hood_rear(x)
    z = z0 + (z1 - z0) * k
    return x, cowl_top(x, z) + h * .7, z + h * .7


frame = lambda x0, x1, k0, k1, n=14: pipe([spot(x, k, .02) for x, k in [(x, k0) for x in np.linspace(x0, x1, n)] + [(x, k1) for x in np.linspace(x1, x0, n)] + [(x0, k0)]], .035, black, 8)
cowl.append(frame(-5.5, -2.1, .02, .66))                                            # the air intake: upright slats behind long bars, and a row of slots above
cowl += [pipe([spot(x, .05, .012), spot(x, .63, .012)], .02, dark, 4) for x in np.linspace(-5.42, -2.18, 76)]
cowl += [pipe([spot(x, k, .045) for x in np.linspace(-5.48, -1.35 - .25 * i, 16)], .026, black, 8) for i, k in enumerate((.18, .34, .5))]
cowl += [pipe([spot(x, .74, .012), spot(x + .03, .9, .012)], .024, dark, 4) for x in np.linspace(-5.5, -2.1, 46)]
cowl.append(pipe([spot(x, k, .015) for x, k in ((-1.9, .1), (-.9, .1), (.1, .14), (.45, .3), (.5, .6), (-.4, .62), (-1.3, .6))], .03, black, 8))
cowl += [frame(2.55, 5.2, .04, .7), pipe([spot(x, .3, .005) for x in np.linspace(2.65, 5.1, 12)], .03, dark, 6)]
cowl += [block((x - .05, x + .05), (spot(5.35, k)[1] - .03, spot(5.35, k)[1] + .04), (spot(5.35, k)[2] - .04, spot(5.35, k)[2] + .04), dark, .01) for x in (5.3, 5.43, 5.56) for k in (.35, .6)]
for s in (1, -1):                                                                  # its ends beside the hinges of the hood, and the brackets below them
    rows = []
    for x in np.linspace(5.66, 6.57, 12):
        r, top = cowl_strip(x), on_skin(x, z=cowl_strip(x))
        line = [(r - .14, top - .24), (r - .061, top - .24), (r - .06, top + .015), (r + .03, top - .015), (r + .14, 9.5), (r + .3, 9.38), (.0, 9.3), (.12, 9.2), (.16, 8.95)]
        rows.append([(s * x, y, z) for z, y in line] + [(s * x, y - .05, z - .03) for z, y in line[::-1]])
    cowl.append(loft('c', rows, black, 30))
    shape = [(5.1, .62), (5.75, .42), (6.35, .2), (6.5, .3), (6.5, .62), (6.0, .74), (5.9, .95), (5.2, 1.0)]
    cowl += [slab([(s * x, 8.97, z) for x, z in shape][::-s], .05, black, .05, .015), block(tuple(sorted((s * 5.7, s * 5.76))), (8.9, 9.3), (.25, .9), black, .02), block(tuple(sorted((s * 6.4, s * 6.46))), (8.9, 9.3), (.1, .6), black, .02), upright(s * 6.2, .48, [(8.96, .09), (8.99, .09), (8.99, .045), (8.95, .001)], dark, 20)]
join('cowl_tray', cowl)

# ---- the engine with its intake. The transaxle beside it is in transaxle.py
engine.build()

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
cut(cover, block((-2.98, .3), (7.5, 8.1), (.7, 1.24), black, .02))                                 # its rear edge passes over the coils and their connectors
join('engine_cover', [cover, basin] + badge + sign + [block((x - .008, x + .008), (TOP + .03, TOP + .055), (1.4, 2.1), silver, .004) for x in np.linspace(.5, .85, 14)])
join('oil_cap', [upright(CAP[0], CAP[2], [(CAP[1] - .02, .3), (CAP[1] + .02, .32), (CAP[1] + .22, .32), (CAP[1] + .27, .28), (CAP[1] + .27, .001)], black, 40), block((CAP[0] - .27, CAP[0] + .27), (CAP[1] + .25, CAP[1] + .36), (CAP[2] - .05, CAP[2] + .05), black, .03)] + [pipe([CAP + (.325 * math.cos(a), .02, .325 * math.sin(a)), CAP + (.325 * math.cos(a), .22, .325 * math.sin(a))], .02, black, 6) for a in np.linspace(0, 6.28, 24, endpoint=False)])

# ---- the air cleaner, built level and then sloped
x0, x1, z0, z1 = -.86, .86, -1.0, 1.0
frame = lambda out, inn, y0, y1, mat, r=.03: [crate(CASE, a, (y0, y1), b, mat, r) for a, b in (((x0 - out, x0 + inn), (z0 - out, z1 + out)), ((x1 - inn, x1 + out), (z0 - out, z1 + out)), ((x0 - out, x1 + out), (z0 - out, z0 + inn)), ((x0 - out, x1 + out), (z1 - inn, z1 + out)))]
port = CASE + (-.45, -.7, 1.3)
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
grommet = lambda c: [upright(c[0], c[2], [(c[1] - .03, .15), (c[1] + .02, .15), (c[1] + .03, .12), (c[1] + .03, .001)], rubber, 28), upright(c[0], c[2], [(c[1] + .02, .1), (c[1] + .045, .1), (c[1] + .045, .001)], steel, 28)]
fixings = grommet((TAB[0], 6.6, 4.02)) + grommet((.24, 6.03, 4.56))
case += frame(.1, .05, -.12, -.02, black) + frame(.12, -.09, -.2, -.04, black, .01)
case += [crate(CASE, (x - .02, x + .02), (-.8, -.1), (z1 - .02, z1 + .07), black, .01) for x in np.linspace(-.7, .7, 8)] + [crate(CASE, (q - .05, q + .05), (max(-.9, low_at(np.clip(q, x0, x1), z) + .03), -.1), (z - .02, z + .02), black, .01) for z in np.linspace(-.8, .8, 8) for q in (x0, x1)]
case = join('air_cleaner_case', case + [crate(CASE, (x - .13, x + .13), (-.12, .03), (z0 - .22, z0 - .125), black, .03) for x in (-.5, .55)] + [crate(CASE, (x - .13, x + .13), (-.12, -.05), (z0 - .2, z0 - .05), black, .02) for x in (-.5, .55)])
pleats = [(z, -.08 if i % 2 else -.18) for i, z in enumerate(np.linspace(z0 + .14, z1 - .14, 35))]
element = join('air_filter', [loft('p', [[(CASE[0] + x, CASE[1] + y, CASE[2] + z) for z, y in pleats] + [(CASE[0] + x, CASE[1] - .34, CASE[2] + z) for z in (z1 - .14, z0 + .14)] for x in (x0 + .14, x1 - .14)], paper, 10)] + frame(.04, .16, -.03, .02, rubber))
OUTLET = CASE + (-1.24, .22, -.72)                                                 # where the hose slips onto the cap
at = lambda x, y, z: tuple(CASE + (x, y, z))
ell = [at(-.98, .5, -1.0), at(.78, .5, -1.0), at(.78, .5, .82), at(-.7, .5, .82), at(-.7, .5, -.42), at(-.98, .5, -.42)]
lid = join('air_cleaner_cap', [crate(CASE, (x0 - .1, x1 + .1), (.035, .14), (z0 - .1, z1 + .1), black, .04), slab(ell[::-1], .42, black, .16, .12, .05), pipe([CASE + (-.8, .22, -.72), OUTLET + (-.01, 0, 0), OUTLET + (-.02, 0, 0), OUTLET + (-.13, 0, 0)], [.31, .325, .326, .33], black, 36), ring(OUTLET + (.16, 0, 0), .33, (1, 0, 0), black, .03, .03)] +
           [crate(CASE, (x - .013, x + .013), (.12, .32), (z1 - .2, z1 + .08), black, .008) for x in np.linspace(-.72, .72, 9)] + [crate(CASE, (q - .1, q + .1), (.12, .32), (z - .013, z + .013), black, .008) for z in np.linspace(-.3, .42, 5) for q in (x0 + .02, x1 - .02)] + [crate(CASE, (x1 - .08, x1 + .08), (.12, .32), (z - .013, z + .013), black, .008) for z in (-.8, -.55)])
clips = [join(n, [crate(CASE, (x - .02, x + .02), (-.3, .2), (z1 - .42, z1 - .16), steel, .015), crate(CASE, tuple(sorted((x, x - math.copysign(.2, x)))), (.145, .185), (z1 - .4, z1 - .18), steel, .015), crate(CASE, tuple(sorted((x, x + math.copysign(.17, x)))), (.12, .16), (z1 - .4, z1 - .18), steel, .015), pipe([CASE + (x + math.copysign(.04, x), -.12, z1 - .44), CASE + (x + math.copysign(.04, x), -.12, z1 - .14)], .035, steel, 10)])
         for n, x in (('air_cleaner_clip_front_right', x0 - .13), ('air_cleaner_clip_front_left', x1 + .13))]
METER = OUTLET + (.42, .06, -.33)                                                  # on the rear side of the outlet, with its plug to the rear
meter = join('air_flow_meter', [crate(METER, (-.17, .17), (-.17, .17), (-.05, .04), black, .03), crate(METER, (-.11, .11), (-.1, .11), (-.2, 0), black, .03)] + [bolt(METER + (x, y, -.05), .035, steel, (0, 0, -1)) for x, y in ((-.13, .13), (.13, -.13))])
plug = join('air_flow_plug', [crate(METER, (-.12, .12), (-.09, .13), (-.36, -.15), soot, .03), crate(METER, (-.04, .04), (.12, .16), (-.34, -.16), soot, .01), pipe(curve([METER + (0, -.02, -.34), METER + (.02, -.1, -.42), METER + (.04, -.28, -.44)]), .045, dark, 10)])
loop = OUTLET + (.2, .33, .02)                                                     # the wire frame on top of the outlet
lid = join('air_cleaner_cap', [lid] + [crate(loop, a, b, c, black, .01) for a, b, c in (((-.08, .08), (0, .05), (-.2, -.16)), ((-.08, .08), (0, .05), (.16, .2)), ((-.08, -.045), (0, .05), (-.2, .2)), ((.045, .08), (0, .05), (-.2, .2)), ((-.07, .07), (-.08, .1), (-.4, -.2)))])
for v in lid.data.vertices:                                                        # the outlet's underside is flat up to the hose, so that it passes over the filter
    if v.co.x > OUTLET[0] - .015:
        v.co.z = max(v.co.z, CASE[1] + .03)
tilt([case, element, lid, *clips, meter, plug], CASE, LEAN)
join('air_cleaner_case', [case, *fixings, slab([(.36, 7.9, 2.66), (.68, 7.9, 2.66), (.68, 7.9, 2.28), (.36, 7.9, 2.28)], .1, black, .04, .02), slab([(.34, 7.66, 3.34), (.64, 7.66, 3.34), (.68, 7.9, 2.62), (.36, 7.9, 2.62)], .09, black, .02, .01), slab([(.33, 7.78, 3.34), (.37, 7.78, 3.34), (.38, 7.97, 2.3), (.35, 7.97, 2.3)], .2, black, .005, .003), slab([(.63, 7.78, 3.34), (.67, 7.78, 3.34), (.7, 7.97, 2.3), (.67, 7.97, 2.3)], .2, black, .005, .003)])      # with the arm that is bolted to the engine
join('air_cleaner_case_bolts', [bolt((TAB[0], 6.65, 4.02), .085, steel), bolt((.24, 6.08, 4.56), .085, steel), bolt((.52, 7.92, 2.48), .1, steel)])
turn = lambda p, c: V((p[0], c[1] + (p[1] - c[1]) * math.cos(math.radians(LEAN)) - (p[2] - c[2]) * math.sin(math.radians(LEAN)), c[2] + (p[1] - c[1]) * math.sin(math.radians(LEAN)) + (p[2] - c[2]) * math.cos(math.radians(LEAN))))
OUT = turn(OUTLET, CASE)
elbow = curve([OUT, OUT + (-.22, 0, .01), OUT + (-.42, -.05, .12), OUT + (-.5, -.24, .33), OUT + (-.47, -.5, .54)], .06)
down_ = curve([elbow[-1], elbow[-1] + (0, -.2, .16), (elbow[-1] + THROTTLE + BORE * .5) / 2 + (0, -.05, .06), THROTTLE + BORE * .5, THROTTLE + BORE * .06], .06)
hose = [pipe(elbow, [.4 - .02 * min(1, i / 5) for i in range(len(elbow))], gloss, 40), ring(elbow[-1] + (0, .03, -.03), .39, (0, -.75, .62), steel, .045, .02), ring(elbow[-1] + (0, .12, -.12), .385, (0, -.75, .62), gloss, .025, .03), bolt(elbow[-1] + (.42, .1, .1), .06, steel, (.3, 0, 1)), pipe(down_, [.45 if (q - THROTTLE) @ BORE < .32 else .37 - (.03 if (i // 2) % 2 and i > 4 else 0) for i, q in enumerate(down_)], rubber, 36)] + [ring(OUT + (-.18 - k * .07, 0, 0), .39, (1, 0, 0), rubber, .02, .03) for k in (0, 1)]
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
clamp('air_hose_lower_clamp', THROTTLE + BORE * .16, .45, BORE)
JOINT = V((-1.76, 7.97, 3.02))                                                     # where the ventilation hose meets the air hose
join('vent_hose', [pipe(curve([JOINT + (0, 0, .06), JOINT + (0, 0, -.12), JOINT + (.01, .01, -.3), (-1.6, 8.0, 2.5), (-1.2, 8.02, 2.4), (-.72, 8.03, 2.36), (-.44, 8.04, 2.24), (-.36, 8.05, 1.98), (-.37, 8.04, 1.78)]), .115, brown, 20), pipe([(-.37, 8.04, 1.85), (-.42, 8.0, 1.66), (-.7, 7.98, 1.66)], .1, alloy, 16)] + [ring(p, .115, d, steel, .025, .012) for p, d in ((JOINT + (0, 0, -.06), (0, 0, 1)), ((-.365, 8.05, 1.93), (0, 0, 1)))] +
     [pipe([V(p) + q for q in ((0, .12, 0), (.1, .16, .01), (.16, .13, .03), (.16, .13, -.03), (.1, .16, -.01), (0, .12, 0))], .012, steel, 6) for p in (JOINT + (.03, 0, -.06), (-.37, 8.05, 1.93))])
inlet = [(-4.85, 7.72, 3.48), (-3.75, 7.72, 3.48), (-2.62, 7.62, 3.72), (-2.2, 7.42, 4.22), (-2.28, 7.22, 4.68), (-2.9, 7.2, 4.72), (-4.72, 7.52, 4.05)]
core = np.mean(inlet, 0)
foot = [tuple(V(p) + (V(p) - core) * (.07, 0, .1) - (0, .28, 0)) for p in inlet]
join('air_inlet', [slab(inlet[::-1], .3, black, .2, .09, .04), slab(foot[::-1], .6, black, .16, .03), pipe(curve([(-4.75, 6.85, 4.15), (-3.69, 6.75, 4.5), (-2.59, 6.68, 4.8), (-1.7, 6.6, 5.05), (-1.12, 6.58, 5.36), tuple(turn(port, CASE) + (-.2, 0, .04)), tuple(turn(port, CASE))]), .27, black, 24)] +
     [ring(p, .27, d, black, .025, .02) for p, d in (((-3.2, 6.72, 4.64), (1, 0, .25)), ((-2.1, 6.64, 4.93), (1, 0, .28)))] + [slab([(x - .22, 7.4, 3.6), (x + .22, 7.4, 3.6), (x + .22, 7.4, 3.3), (x - .22, 7.4, 3.3)][::-1], .06, black, .08, .01) for x in (-4.55, -3.1)] +
     [slab([(-2.8, 7.52, 3.8), (-2.4, 7.52, 3.8), (-2.42, 7.52, 3.3), (-2.78, 7.52, 3.3)], .05, steel, .06, .01), upright(POST[0], POST[2], [(7.5, .13), (7.56, .13), (7.56, .001)], label, 28)] + [pipe([(-4.45 + k * .1, 6.98 - k * .01, 4.4 + k * .035), (-4.38 + k * .1, 6.7, 4.52 + k * .035)], .02, soot, 6) for k in range(12)])
join('air_inlet_bolts', [bolt((-4.55, 7.42, 3.42), .1, steel), bolt((POST[0], 7.58, POST[2]), .11, steel)])

# ---- the inverter, built level and then sloped
I = INVERTER
up = lambda x, y, z: tuple(I + (x, y, z))
body = [slab([up(-1.72, 0, -1.02), up(1.62, 0, -1.02), up(1.72, 0, -.1), up(1.3, 0, 1.05), up(-1.6, 0, 1.05), up(-1.72, 0, .2)][::-1], 1.05, alloy, .12, .04, .03), slab([up(-1.6, .1, -1.04), up(1.62, .1, -1.04), up(1.62, .1, -.82), up(-1.6, .1, -.82)][::-1], .3, alloy, .06, .03)]
body += [crate(I, (-1.7, 1.6), (y - .025, y + .025), (1.0, 1.1), alloy, .015) for y in (-.3, -.55, -.8)] + [crate(I, (x - .025, x + .025), (-.95, -.1), (1.0, 1.1), alloy, .015) for x in np.linspace(-1.4, 1.2, 8)]
channel = [(-1.42, -.8), (1.6, -.8), (1.6, -.3), (-.72, -.3), (-.86, -.1), (-.86, .62), (-1.05, .78), (-1.22, .7), (-1.28, .1), (-1.42, -.1)]
body += [slab([up(x, .13, z) for x, z in channel][::-1], .15, black, .12, .025)]
ridge = [(-1.27, -.62), (-.55, -.62), (-.4, -.52), (-.2, -.52), (-.05, -.64), (.55, -.64), (.7, -.54), (.9, -.54), (1.05, -.65), (1.42, -.65), (1.46, -.5), (1.42, -.42), (.95, -.42), (.8, -.34), (.65, -.34), (.5, -.42), (-.1, -.42), (-.25, -.34), (-.45, -.34), (-.75, -.42), (-1.0, -.2), (-1.02, .5), (-1.1, .6), (-1.16, .45), (-1.27, -.2)]
body += [pipe([V(up(x, .125, z)) for x, z in ridge + ridge[:1]], .035, black, 8)]
body += [slab([up(-.72, .3, -.16), up(1.62, .3, -.16), up(1.66, .3, .4), up(1.28, .3, .88), up(-.78, .3, .84)][::-1], .32, black, .1, .06, .02), slab([up(-.75, .12, .9), up(1.1, .12, .92), up(1.02, .12, 1.12), up(-.65, .12, 1.12)][::-1], .1, black, .1, .02), pipe(curve([V(up(-.3, .1, 1.02)), V(up(-.1, .2, 1.05)), V(up(.3, .2, 1.06)), V(up(.5, .1, 1.02))]), .05, black, 10)]
body += [bolt(up(x, h, z), .085, steel) for x, h, z in ((-1.46, .13, -.7), (-.56, .13, -.72), (.44, .13, -.75), (1.52, .13, -.72), (-.52, .13, -.24), (.46, .13, -.24), (1.52, .13, -.34), (-1.36, .13, .08), (-.98, .13, .74), (-.62, .12, 1.02), (.92, .12, 1.03), (-1.5, .1, -.93), (-1.2, .1, -.93), (-.42, .1, -.93), (.1, .1, -.93), (.42, .1, -.93), (1.35, .1, -.93))]
body += sticker([up(-.6, .305, -.02), up(.14, .305, -.02), up(.14, .305, .3), up(-.6, .305, .3)], label, 7) + sticker([up(-.6, .315, -.02), up(.14, .315, -.02), up(.14, .315, .06), up(-.6, .315, .06)], orange, 1) + sticker([up(-1.42, .012, .72), up(-1.12, .012, .72), up(-1.12, .012, .98), up(-1.42, .012, .98)], label, 5)
body += [crate(I, (-2.0, -1.62), (-.6, .06), (-1.0, -.45), black, .06), slab([up(-1.95, .16, -.12), up(-1.6, .16, -.12), up(-1.42, .16, .15), up(-1.5, .16, .42), up(-1.9, .16, .38)][::-1], .12, soot, .06, .01)] + [crate(I, (x - .012, x + .012), (.12, .2), (-.1, .38), soot, .005) for x in (-1.85, -1.74, -1.63)] + [crate(I, (-1.92, -1.52), (.12, .2), (z - .012, z + .012), soot, .005) for z in (0, .12, .25)]
collars = []
for x in (-.03, .95):                                                              # the metal collars of the motor cables
    collars += [crate(I, (x - .33, x + .33), (-.22, .1), (-1.2, -1.0), alloy, .1), crate(I, (x - .28, x + .28), (-.18, .07), (-1.42, -1.15), steel, .1)]
collars += [pipe([V(up(-.92, -.06, -1.0)), V(up(-.92, -.06, -1.22))], .34, alloy, 32), pipe([V(up(-.92, -.06, -1.18)), V(up(-.92, -.06, -1.4))], .36, black, 32), crate(I, (-1.02, -.82), (.24, .36), (-1.42, -1.14), black, .03)]
body += collars + [slab([up(1.62, .14, -.98), up(1.95, .2, -.95), up(2.05, .1, -.45), up(1.9, .05, -.3), up(1.66, .12, -.6)][::-1], .05, steel, .1, .01), bolt(up(1.82, .16, -.7), .1, steel)]
tilt([join('inverter', body)], I, LEAN)

# ---- high-voltage cables. The one on the car's right side leaves the inverter to the rear, almost level
R = lambda x, y, z: turn(I + (x, y, z), I)
boot = [R(-.92, -.06, -1.38), R(-.92, -.05, -1.5), V((2.28, 7.62, 3.0)), V((2.29, 7.72, 2.8)), V((2.3, 7.78, 2.7))]
main = curve([(2.3, 7.78, 2.72), (2.42, 7.9, 2.2), (2.52, 7.98, 1.75), (2.53, 8.0, 1.45), (2.38, 7.95, 1.18), (2.3, 7.72, 1.1), (2.27, 7.2, 1.05), (2.3, 6.3, 1.1), (2.3, 5.4, 1.2)], .1)
wires = [pipe(boot, [.3, .33, .3, .27, .19], orange_dark, 32), pipe(main, [.165 if i < 11 else .13 for i in range(len(main))], orange, 20)]
saddle = V((2.53, 7.98, 1.62))
wires += [slab([(2.33, 8.18, 1.84), (2.72, 8.18, 1.86), (2.7, 8.22, 1.02), (2.36, 8.22, 1.02)], .34, black, .05, .05, .02), crate(saddle, (.2, .3), (-1.1, .12), (-.12, .12), steel, .03)]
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
tail = [[(3.08, 7.54, 2.62), (2.85, 7.42, 2.58), (2.5, 7.3, 2.6), (2.2, 7.3, 2.56), (1.98, 7.33, 2.42), (1.92, 7.34, 2.22), (1.97, 7.33, 2.05), (2.13, 7.27, 1.94), (2.36, 7.05, 1.82), (2.56, 6.6, 1.6), (2.6, 5.7, 1.35)],
        [(3.95, 7.55, 2.54), (3.6, 7.52, 2.48), (3.25, 7.4, 2.5), (2.9, 7.15, 2.58), (2.5, 6.95, 2.5), (2.22, 6.74, 2.25), (2.17, 6.4, 1.95), (2.2, 6.0, 1.65), (2.25, 5.6, 1.45)]]
wires += [ribbed(p, .145, orange, .08, .022, 16) for p in tail] + [pipe(curve(p, .06), .15, dark, 16) for p in ([(1.925, 7.338, 2.16), (1.96, 7.333, 2.065)], [(2.36, 7.3, 2.585), (2.24, 7.3, 2.57)])]
join('high_voltage_cables', wires)
harness = [(5.5, 7.2, 1.72), (5.32, 7.32, 1.78), (5.17, 7.66, 1.98), (5.1, 7.95, 2.4), (5.03, 8.0, 2.75), (4.92, 7.96, 3.08), (4.7, 7.85, 3.22), (3.9, 7.82, 3.24), (3.0, 7.82, 3.24), (2.2, 7.82, 3.2), (1.75, 7.82, 3.2), (1.5, 7.78, 3.26), (1.34, 7.68, 3.46), (1.26, 7.55, 3.8), (1.22, 7.35, 4.2), (1.22, 7.1, 4.6), (1.32, 6.9, 4.85), (1.5, 6.78, 4.95)]
line = curve(harness, .07)
join('main_harness', [pipe(line, [.125 + .008 * math.sin(i * 1.7) for i in range(len(line))], dark, 16)] + [ring(p, .13, d, soot, .03, .015) for p, d in (((1.9, 7.82, 3.2), (1, 0, 0)), ((4.75, 7.85, 3.22), (1, 0, 0)), ((1.26, 7.55, 3.8), (0, -.5, 1)))] + [crate((1.75, 7.68, 3.28), (-.13, .13), (-.18, .02), (-.08, .12), soot, .03)] +
     [pipe(curve([(1.4, 6.85, 4.9), (1.52 + k * .03, 6.8, 5.0), (1.62, 6.72 - k * .03, 5.02 + k * .03)]), .018, c, 6) for k, c in enumerate((green, label, yellow, orange, label))])
gray = m.material('conduit', (.15, .148, .14), 0, .65)
conduit = [ribbed([(.78, 8.02, 1.4), (.98, 8.02, 1.42), (1.2, 8.02, 1.52), (1.44, 8.01, 1.65), (1.92, 7.99, 1.92), (2.14, 7.85, 2.05), (2.38, 7.52, 2.14), (2.66, 7.1, 2.14), (2.85, 6.7, 1.98)], .165, gray, .05, .016, 20), ring((1.9, 7.99, 1.91), .165, (.48, -.03, .27), soot, .11, .014), ribbed([(.95, 8.04, 1.46), (1.08, 8.08, 1.6), (1.14, 8.12, 1.78)], .065, gray, .05, .012, 12),
           ribbed([(-3.7, 7.86, 1.6), (-3.98, 7.9, 1.72), (-4.16, 7.8, 1.95), (-4.2, 7.6, 2.4), (-4.12, 7.3, 2.85), (-4.1, 6.9, 3.05), (-4.2, 6.2, 3.2)], .075, dark, .06, .012, 12)]
conduit += [slab([(-.66, 8.24, 1.86), (.28, 8.24, 1.86), (.28, 8.24, 1.53), (-.66, 8.24, 1.53)], .17, black, .05, .03), slab([(-.6, 8.255, 1.8), (.0, 8.255, 1.8), (.0, 8.255, 1.6), (-.6, 8.255, 1.6)], .05, black, .04, .015), slab([(.26, 8.2, 1.82), (.8, 8.16, 1.66), (.82, 8.16, 1.3), (.3, 8.2, 1.34)], .24, black, .06, .04)]     # the wire channels on the cylinder head
conduit += [slab([(-.15, 8.1, 2.4), (.12, 8.1, 2.4), (.12, 8.14, 2.04), (-.15, 8.14, 2.04)], .3, black, .04, .04), slab([(-.17, 7.86, 2.8), (.14, 7.86, 2.8), (.13, 8.1, 2.36), (-.16, 8.1, 2.36)], .26, black, .04, .04), slab([(-.28, 7.8, 2.96), (.2, 7.8, 2.94), (.2, 7.86, 2.62), (-.18, 7.86, 2.62)], .24, black, .05, .04)]
conduit += [pipe(curve([(-.24, 7.7, 2.8), (-.6, 7.7, 2.81), (-1.05, 7.7, 2.82), (-1.2, 7.68, 2.82)]), .1, brown, 18), ribbed([(-1.18, 7.68, 2.82), (-1.4, 7.67, 2.82), (-1.62, 7.62, 2.86), (-1.7, 7.45, 3.0)], .055, gray, .05, .01, 12), ribbed([(-1.0, 7.66, 2.9), (-1.0, 7.64, 3.0), (-.92, 7.56, 3.12), (-.86, 7.4, 3.17)], .04, gray, .04, .008, 10)]
conduit += [ribbed([(-1.62, 7.95, 2.3), (-1.85, 8.04, 2.2), (-2.12, 8.04, 2.2), (-2.38, 8.03, 2.4), (-2.48, 7.94, 2.7), (-2.46, 7.72, 2.98), (-2.3, 7.56, 3.12)], .06, dark, .05, .012, 12), ribbed([(-1.6, 7.93, 2.36), (-1.88, 8.0, 2.3), (-2.1, 7.98, 2.32), (-2.28, 7.97, 2.46), (-2.36, 7.86, 2.74), (-2.35, 7.66, 2.98), (-2.24, 7.54, 3.08)], .045, gray, .05, .01, 12)]
conduit += [pipe(curve([(.05 * k - .02, 8.1, 1.88), (.05 * k - .06, 8.14, 1.98), (.05 * k - .08, 8.1, 2.08)]), .014, c, 6) for k, c in enumerate((orange, label, brown, green, yellow, label))]
conduit += [pipe(curve([(.88, 7.6, 1.2), (.86, 7.85, 1.45), (.83, 7.92, 1.8), (.84, 7.92, 2.2), (.91, 7.87, 2.6)]), .07, steel, 18), pipe(curve([(.9, 7.88, 2.54), (.95, 7.8, 2.8), (1.06, 7.66, 3.12), (1.2, 7.4, 3.44), (1.1, 6.9, 3.68), (.95, 6.2, 3.62)]), .1, gray, 18)]
conduit += [ribbed([(.16, 7.72, 2.74), (.4, 7.66, 2.72), (.6, 7.52, 2.8), (.68, 7.3, 2.95), (.68, 6.95, 3.04), (.72, 6.4, 3.1), (.8, 5.8, 3.2)], .075, dark, .05, .012, 12)]
for x, z in ((-1.84, 2.3), (-1.5, 2.26)):                                              # the two ground wires, bolted to the cover of the cylinder head
    conduit += [pipe([(x + .22, 7.965, z - .02), (x + .05, 7.95, z)], .035, brown, 8), pipe([(x, 7.925, z), (x, 7.95, z)], .075, steel, 14), bolt((x, 7.955, z), .07, steel)]
join('engine_harness', conduit)


# ---- tanks
def tank_cap(c, r, mark=True):
    parts = [upright(c[0], c[2], [(c[1] - .32, r * .8), (c[1] - .24, r * .8), (c[1] - .24, r), (c[1] - .03, r), (c[1], r * .9), (c[1], .001)], black, 40)] + [pipe([V(c) + (r * math.cos(a), -.23, r * math.sin(a)), V(c) + (r * math.cos(a), -.04, r * math.sin(a))], .016, black, 6) for a in np.linspace(0, 6.28, 28, endpoint=False)]
    if mark:
        parts += [upright(c[0], c[2], [(c[1] - .02, r * .72), (c[1] + .012, r * .72), (c[1] + .012, .001)], yellow, 32)] + [crate(c, (-r * w, r * w), (.0, .018), (z - .015, z + .015), dark, .004) for z, w in ((-.12, .4), (-.06, .55), (0, .6), (.06, .55), (.12, .4))]
    return parts


clear = m.material('tank_clear', (.8, .79, .74), 0, .3)                            # a milky wall that shows the coolant inside
clear.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .48
clear.surface_render_method = 'BLENDED'
wide = lambda q, k, y: [(sum(p[0] for p in q) / 4 + (x - sum(p[0] for p in q) / 4) * k, h + y, sum(p[2] for p in q) / 4 + (z - sum(p[2] for p in q) / 4) * k) for x, h, z in q]
C1 = (3.36, 8.56, 1.66)
Q = [(2.97, 8.26, 2.14), (4.12, 8.26, 2.06), (4.08, 8.26, 1.06), (2.97, 8.26, 1.08)]
join('inverter_coolant_tank', [slab(Q, .82, clear, .24, .14, .05), slab(wide(Q, 1.1, -.8), .09, clear, .24, .03), slab(wide(Q, .98, -.89), .85, clear, .22, .02, -.06), slab(wide(Q, .97, -.52), .3, pink, .24, .02, .03), slab(wide(Q, .9, -.82), .86, pink, .2, .02, -.05)] +
     tank_cap(C1, .3) + [pipe([V(C1) - (0, .4, 0), V(C1) - (0, .2, 0)], .22, tank, 28), crate((3.3, 7.05, 2.24), (-.16, .16), (-.2, .3), (-.06, .06), tank, .03), bolt((3.3, 7.0, 2.3), .095, steel, (0, .25, 1)), *[pipe([q - (.19, 0, .29), q], .1, tank, 16) for q in (TANK_TOP, TANK_LOW)]] +
     [slab([(2.72, 7.95, 1.4), (2.8, 7.95, 1.4), (2.8, 7.66, 2.24), (2.72, 7.66, 2.24)], 1.35, steel, .03, .01), crate((3.1, 6.5, 2.0), (-.4, .6), (-.6, -.45), (-.7, .3), steel, .03), crate((3.1, 6.2, 2.0), (-.1, .3), (-.75, -.3), (-.2, .3), rough, .05)])
C2 = (-5.86, 8.38, 1.66)
Q = [(-6.3, 7.86, 3.42), (-5.32, 7.86, 3.62), (-5.3, 8.14, 1.62), (-6.4, 8.14, 1.46)]
join('coolant_tank', over_arch([slab(Q, 1.05, clear, .26, .14, .03), slab(wide(Q, 1.06, -1.03), .08, clear, .26, .03), slab(wide(Q, .99, -1.1), 1.0, clear, .24, .02, -.06), slab(wide(Q, .96, -.72), .36, pink, .24, .02, .02), slab(wide(Q, .93, -1.06), 1.0, pink, .22, .02, -.05)] +
     tank_cap(C2, .3) + [pipe([V(C2) - (0, .4, 0), V(C2) - (0, .2, 0)], .22, tank, 28)] +
     [slab([(-5.72, 8.06, 1.4), (-5.42, 8.06, 1.4), (-5.42, 8.06, .84), (-5.72, 8.06, .84)], .1, tank, .08, .02), bolt((-5.57, 8.07, 1.0), .085, steel), pipe([(-5.36, 7.62, 3.3), (-5.32, 7.62, 3.74)], .1, tank, 18), pipe(LOW_PIPE, .088, tank, 18), pipe([(-6.05, 7.95, 1.5), (-6.08, 7.98, 1.22)], .05, tank, 12), crate((-5.9, 6.95, 3.6), (-.16, .16), (-.12, .16), (-.03, .05), tank, .03), bolt((-5.9, 6.97, 3.66), .085, steel, (0, 0, 1)), crate((-5.25, 6.7, 2.6), (-.1, .1), (-.35, .15), (-.4, .4), white, .03)]))
join('fuse_box', over_arch(fuses.build() + [crate((5.4, 7.0, 2.2), (-.12, .15), (-.12, .18), (-.15, .15), black, .02)] + [crate((x, y, z), (-.09, .09), (-.18, .1), (-.03, .05), black, .02) for x, y, z in ((5.7, 7.0, 3.26), (6.3, 7.0, 3.26))] + [crate((6.0, 6.6, z), (-.3, .3), (-.75, .4), (-.15, .15), white, .03) for z in (1.3, 2.6)]))
join('engine_computer', [slab([(4.36, 8.16, 1.42), (4.62, 8.16, 1.32), (5.14, 7.86, 2.88), (4.86, 7.86, 3.02)][::-1], 1.15, soot, .04, .02)] + [slab([tuple(V((4.4, 8.12, 1.5)) + V((.5, -.28, 1.5)) * t + p) for p in ((-.06, .03, -.02), (.0, .03, -.04), (.01, .03, .02), (-.05, .03, .04))][::-1], 1.0, soot, .01, .005) for t in np.linspace(.05, .95, 8)] +
     [slab([tuple(V((4.66, 8.2, 1.5)) + V((.5, -.28, 1.5)) * t + p) for p in ((0, 0, 0), (.2, 0, -.07), (.36, -.12, .42), (.16, -.12, .5))][::-1], .5, gray, .04, .02) for t in (.02, .55)] + [pipe(curve([(5.0, 7.95, 1.85), (5.05, 8.1, 1.6), (4.98, 8.12, 1.2), (4.8, 8.1, .9), (4.75, 7.9, .5), (4.8, 7.3, .2)]), .16, rubber, 18), ring((4.96, 8.12, 1.15), .16, (.1, 0, 1), dark, .05, .02), crate((5.0, 7.0, 2.2), (-.1, .35), (-.3, .1), (-.5, .5), white, .03)])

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
BACK = [(-5.05, 5.4), (-2.7, 5.33), (-1.5, 5.62), (-.8, 5.98), (-.3, 6.09), (-.19, 6.26), (.19, 6.26), (.3, 6.09), (.7, 6.0), (1.25, 5.62), (2.5, 5.5), (4.95, 5.42)]
FRONT = [(-5.05, 6.2), (-3.0, 6.68), (-1.5, 6.98), (0, 7.1), (.42, 7.1), (1.1, 6.96), (1.8, 6.92), (3.2, 6.66), (4.95, 6.2)]
rows = []
for x in np.linspace(-4.25, 4.25, 80):
    b, f = float(np.interp(x, *zip(*BACK))), float(np.interp(x, *zip(*FRONT)))
    y0, swell = 7.02 - .015 * abs(x), .05 * math.exp(-((x - .7) / .9) ** 2)
    step = .5
    zs = [b, b + .02, b + .1, b + (f - b) * step - .05, b + (f - b) * step + .04, f - .1, f]
    ys = [y0 - .12, y0, y0 + .04, y0 + .09 + swell, y0 + .16 + swell, y0 + .3, y0 + .3]
    rows.append([(x, y, z) for y, z in zip(ys, zs)] + [(x, y - .05, z) for y, z in list(zip(ys, zs))[:0:-1]])
panel = [loft('p', rows, black, 30)]
over = lambda x, z: 7.02 - .015 * abs(x) + float(np.interp((z - float(np.interp(x, *zip(*BACK)))) / (float(np.interp(x, *zip(*FRONT))) - float(np.interp(x, *zip(*BACK)))), (0, .1, .45, .55, .95, 1), (.02, .04, .09, .16, .3, .3)))
for x, z in ((-3.6, 5.85), (-1.35, 5.95), (3.75, 5.8)):   # push clips
    y = over(x, z)
    panel += [upright(x, z, [(y - .02, .17), (y + .03, .17), (y + .035, .12), (y + .02, .1), (y + .05, .09), (y + .05, .001)], dark, 24)]
for x in (-2.68, 2.45):                                                            # the rubber stops for the hood
    y = over(x, 5.92)
    panel += [upright(x, 5.92, [(y - .02, .21), (y + .025, .21), (y + .025, .001)], white, 28), upright(x, 5.92, [(y, .12), (y + .16, .12), (y + .18, .07), (y + .12, .05), (y + .12, .001)], dark, 24)]
for a, b, c, d in (((-2.4, 5.58), (-1.62, 5.7), (-1.66, 6.02), (-2.44, 5.9)), ((1.05, 5.78), (2.0, 5.62), (2.05, 6.15), (1.14, 6.3))):
    panel += sticker([(x, over(x, z) + .03, z) for x, z in (a, b, c, d)], yellow, 8)
# the opening in front, through which the outside temperature sensor can be seen: a hollow with a raised edge, open to the front
G = lambda p: [(.73 + (a - 692) * .00225, 7.13 + (b - 240) * .004) for a, b in p]   # from a picture of it, seen from above and in front
EDGE = G([(538, 245), (540, 170), (545, 120), (575, 80), (625, 62), (700, 59), (775, 64), (822, 94), (845, 130), (852, 185), (852, 245)])
FOOT = G([(592, 245), (592, 190), (598, 158), (618, 134), (650, 117), (692, 110), (724, 138), (738, 158), (772, 170), (835, 190), (843, 245)])
cut(panel[0], prism([*EDGE, (EDGE[-1][0], 7.6), (EDGE[0][0], 7.6)], 'y', 6.5, 7.9))
slot = [(-.54 + .13 * math.copysign(1, math.cos(t)) * (abs(math.cos(t)) > .01) * .5 + .065 * math.cos(t), 6.3 + .06 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
cut(panel[0], prism(slot, 'y', 6.5, 7.9))
line = lambda p: np.array(curve([(x, over(x, z), z) for x, z in p], .05))
o, i = line(EDGE), line(FOOT)
t = np.linspace(0, 1, 48)
o, i = (np.stack([np.interp(t, np.linspace(0, 1, len(q)), q[:, k]) for k in range(3)], 1) for q in (o, i))
hollow = [[tuple(a + (b - a) * u + (0, h, 0)) for u, h in ((0, -.01), (.25, -.05), (.6, -.16), (1, -.24), (1, -.27), (.6, -.19), (.25, -.085), (0, -.045))] for a, b in zip(o, i)]
panel += [loft('p', hollow, black, 40), pipe([tuple(q + (0, .012, 0)) for q in o], .05, black, 14)]
join('radiator_cover', panel)
# the strip that closes the gap between that cover and the front bumper, with the rubber seal for the hood along its front
LIP = [(0, 7.42), (1, 7.42), (1.5, 7.38), (2, 7.34), (2.5, 7.3), (3, 7.22), (3.5, 7.14), (4, 7.02), (4.5, 6.82), (4.95, 6.64)]   # the rear edge of the bumper
front, lip = (lambda x: float(np.interp(x, *zip(*FRONT)))), (lambda x: float(np.interp(abs(x), *zip(*LIP))))
low = lambda x: 7.2 - .015 * abs(x)
strip = [loft('s', [[(x, low(x) + h, z) for h, z in ((0, front(x) - .16), (0, lip(x) - .2), (.33, lip(x) - .15), (.5, lip(x) - .06), (.5, lip(x) + .02), (.46, lip(x) + .02), (.46, lip(x) - .05), (.3, lip(x) - .12), (-.03, lip(x) - .17), (-.03, front(x) - .16))] for x in np.linspace(-4.7, 4.7, 120)], black, 30)]
cut(strip[0], prism([(.42, 6.5), (1.07, 6.5), (1.07, lip(1.07) - .21), (.42, lip(.42) - .21)], 'y', 6.8, 7.45))
cut(strip[0], prism([(-.61, front(-.5) + .01), (-.37, front(-.4) + .01), (-.37, lip(.37) - .21), (-.61, lip(.61) - .21)], 'y', 6.8, 7.45))
clip = lambda x, z, y, r: upright(x, z, [(y - .02, r), (y + .03, r), (y + .045, r * .7), (y + .045, .001)], dark, 20)
strip += [pipe([(x, low(x) + .46, lip(x) - .1) for x in np.linspace(-4.7, 4.7, 80)], .085, soot, 14), clip(.04, lip(0) - .25, low(0), .04)]
strip += [slab([(1.11, low(1) + .03, 6.9), (1.37, low(1) + .03, 6.88), (1.37, low(1) + .03, 7.15), (1.11, low(1) + .03, 7.17)][::-1], .03, white, .04, .01), clip(1.24, 7.06, low(1) + .05, .09)]
strip += [clip(s * 4.36, lip(4.36) - .33, low(4.36), .09) for s in (1, -1)]
join('bumper_upper_seal', strip)
# the bracket in that opening, on the bar above the radiator: a foot with two bolts, and a blade that stands on it
foot = [(.47, 6.79), (.67, 6.79), (.67, 6.95), (.86, 6.95), (.86, 7.14), (.63, 7.14), (.63, 6.97), (.47, 6.97)]
blade = [(6.68, 7.08), (7.15, 7.08), (7.17, 7.2), (7.1, 7.31), (6.98, 7.35), (6.8, 7.3), (6.69, 7.18)]
join('front_support_bracket', [loft('b', [[(x, y, z) for x, z in foot] for y in (7.075, 7.105)], soot, 30), loft('b', [[(x, y, z) for z, y in blade] for x in (.675, .7)], soot, 30), bolt((.56, 7.105, 6.87), .085, steel), bolt((.77, 7.105, 7.05), .085, steel)])
# the latch, drawn from behind: a black plate with a notch for the hood's striker, the lever that holds it, the spring, and the cable from the inside handle
LZ = 6.0
X, Y = (lambda px: (660 - px) * .0016), (lambda py: 7.05 + (275 - py) * .0016)
flat = lambda p, z0, z1, mat: loft('f', [[(X(a), Y(b), z) for a, b in p] for z in (z0, z1)], mat, 30)
sheet = m.material('painted_metal', (.03, .031, .034), .2, .42)
latch = [flat([(200, 300), (310, 350), (440, 330), (490, 180), (510, 155), (575, 160), (602, 195), (625, 255), (660, 275), (695, 275), (722, 215), (735, 160), (825, 155), (832, 210), (890, 250), (960, 325), (1040, 300), (1115, 310), (1115, 400), (960, 390), (880, 520), (850, 640), (770, 700), (450, 690), (290, 725), (190, 650), (150, 520), (380, 490), (330, 440), (300, 400), (200, 400)], LZ - .025, LZ + .005, sheet)]
latch += [pipe(curve([(X(a), Y(b), LZ - .03) for a, b in p], .02), .024, sheet, 10) for p in ([(495, 175), (575, 162), (604, 200), (628, 258), (695, 275), (724, 215), (738, 162), (822, 160)], [(830, 205), (890, 255), (955, 325), (900, 480), (860, 610)])]
latch += [block(tuple(sorted((X(a), X(b)))), (Y(345), Y(300)), (LZ - .09, LZ), sheet, .015) for a, b in ((120, 215), (1110, 1195))]
latch += [flat([(480, 490), (700, 467), (727, 440), (735, 345), (780, 325), (890, 328), (935, 370), (905, 440), (740, 530), (560, 548), (450, 530), (442, 505)], LZ - .07, LZ - .04, black), flat([(440, 380), (470, 385), (560, 455), (520, 480), (450, 470)], LZ - .05, LZ - .03, sheet)]
latch += [pipe([(X(px), Y(py), LZ), (X(px), Y(py), LZ - .085), (X(px), Y(py), LZ - .1)], [r, r, r * .85], mat, 28) for px, py, r, mat in ((840, 395, .092, chrome), (530, 552, .07, sheet))]
latch += [ring((X(408), Y(458), LZ - .1), .05, (1, .1, 0), chrome, .012, .016), pipe([(X(435), Y(450), LZ - .1), (X(450), Y(450), LZ - .1), (X(470), Y(450), LZ - .1)], [.03, .052, .03], chrome, 16)]
c0, c1 = V((X(300), Y(660), LZ - .1)), V((X(785), Y(608), LZ - .1))
across = V((0, 1, 0))
latch.append(pipe([c0 + (c1 - c0) * (t / 272) + across * .1 * math.sin(t * math.pi / 8) + V((0, 0, .1)) * math.cos(t * math.pi / 8) for t in range(273)], .015, chrome, 6))
latch += [pipe([c0 + (.06, .0, .0), c0 + (-.02, 0, 0), c0 + (-.03, .08, .02)], .015, chrome, 8), pipe([c1 + (0, .06, .05), c1 + (-.06, .04, .08), c1 + (-.1, .03, .12)], .015, chrome, 8)]
sleeve = [V((X(px), Y(py), LZ - .1)) for px, py in ((420, 470), (262, 530), (240, 540), (175, 565), (165, 568), (78, 585))]
latch += [pipe(sleeve[:2], .012, steel, 8), pipe([sleeve[1], sleeve[2], sleeve[3]], [.02, .045, .05], black, 14), pipe(sleeve[4:], .045, label, 18)]
latch.append(pipe(curve([sleeve[5], sleeve[5] + (.2, -.01, 0), (1.6, 6.58, 5.8), (2.6, 6.7, 5.7), (4.0, 6.72, 5.68), (4.45, 6.68, 5.7)]), .03, dark, 8))
latch += [block((-1.3, 1.3), (6.72, 6.99), (LZ + .005, LZ + .04), white, .01), block((.14, 1.3), (6.95, 6.99), (LZ + .02, 6.35), white, .01), block((-1.3, -.14), (6.95, 6.99), (LZ + .02, 6.35), white, .01), block((-.3, .4), (6.3, 6.6), (LZ + .01, 6.72), steel, .03)]
latch += [bolt((X(px), Y(372), LZ - .03), .1, steel, (0, 0, -1)) for px in (245, 1075)]
join('hood_latch', latch)
W = V((-4.69, 7.24, 5.1))
join('washer_filler', [upright(W[0], W[2], [(6.95, .27), (7.12, .29), (7.14, .001)], tank, 32), upright(W[0], W[2], [(7.1, .31), (7.22, .31), (7.25, .27), (7.25, .001)], soot, 40), ring(W + (0, -.01, 0), .2, (0, 1, 0), dark, .02, .015), crate(W, (-.12, .12), (0, .03), (-.02, .02), dark, .008), pipe(curve([W + (0, -.2, 0), W + (-.02, -.8, .02), W + (-.2, -1.5, -.05), W + (-.4, -1.9, -.1)]), .22, tank, 20)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects), 'faces,', len(bpy.context.scene.objects), 'objects')
bpy.ops.export_scene.gltf(filepath=f'{out}/bay.glb', use_selection=True, export_yup=True, export_apply=True)
