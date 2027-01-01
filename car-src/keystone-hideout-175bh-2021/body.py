"""Builds the outside of the 2021 Keystone Hideout 175BH: siding, roof, windows, doors, awning and lights. No scan yet: README.md says what is an estimate.
Run from the repo's folder: python3 car-src/keystone-hideout-175bh-2021/body.py OUT_FOLDER [--pictures]"""
from shapes import *  # noqa: F403

OUT = sys.argv[1]


ARC = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(NOSE, axis=0), axis=1))])      # the way up the front wall


def front_at(s):
    """A point of the front wall, `s` up along it, and the direction out of it, both as (height, forward)."""
    p = V(np.interp(s, ARC, NOSE[:, 0]), np.interp(s, ARC, NOSE[:, 1]))
    a, b = np.clip(s - .2, 0, ARC[-1]), np.clip(s + .2, 0, ARC[-1])
    d = V(np.interp(b, ARC, NOSE[:, 0]) - np.interp(a, ARC, NOSE[:, 0]), np.interp(b, ARC, NOSE[:, 1]) - np.interp(a, ARC, NOSE[:, 1]))
    d = d / np.linalg.norm(d)
    return p, V(-d[1], d[0])


up = lambda y: float(np.interp(y, NOSE[:, 0], ARC))          # a height, as the way up the front wall


# ---- siding: a flat sheet with ribs, cut along the outlines of its openings and its graphics, then bent into place
PITCH, RIB = .74, [(0, 0), (.1, .028), (.2, .045), (.45, .045), (.55, .028), (.65, 0)]


def rib(v):
    t = (v / PITCH) % 1
    return float(np.interp(t, [a for a, _ in RIB] + [1], [b for _, b in RIB] + [0]))


def levels(lo, hi):
    marks = {lo, hi} | {(k + a) * PITCH for k in range(int(hi / PITCH) + 2) for a, _ in RIB}
    return sorted(v for v in marks if lo <= v <= hi)


def inside(p, poly):
    x, y, odd = p[0], p[1], False
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            odd = not odd
    return odd


def sheet(name, edges, vs, place, paint, holes=(), keep=None, back=None):
    """`edges(v)`: where the sheet begins and ends at the height v. `paint`: (material, outline, holes in it), a later one goes on top. `keep`: cut off what is outside of it."""
    b = bmesh.new()
    rows = [[b.verts.new((u, v, 0)) for u in edges(v)] for v in vs]
    for r, q in zip(rows, rows[1:]):
        b.faces.new((r[0], r[1], q[1], q[0]))
    outlines = [o for _, o, h in paint for o in (o, *h)] + list(holes) + ([keep] if keep else [])
    for poly in outlines:
        for p, q in zip(poly, poly[1:] + poly[:1]):
            p, q = V(*p), V(*q)
            d = q - p
            if np.linalg.norm(d) < 1e-5:
                continue
            lo, hi = np.minimum(p, q) - 1e-4, np.maximum(p, q) + 1e-4
            near = [f for f in b.faces if max(v.co.x for v in f.verts) > lo[0] and min(v.co.x for v in f.verts) < hi[0] and max(v.co.y for v in f.verts) > lo[1] and min(v.co.y for v in f.verts) < hi[1]]
            if near:
                geom = list({e for f in near for e in f.edges} | {v for f in near for v in f.verts}) + near
                bmesh.ops.bisect_plane(b, geom=geom, plane_co=(*p, 0), plane_no=(-d[1], d[0], 0), dist=1e-5)
    mats, gone = [white], []
    for f in b.faces:
        c = f.calc_center_median()
        if any(inside(c, h) for h in holes) or keep and not inside(c, keep):
            gone.append(f)
            continue
        for mat, poly, h in paint:
            if inside(c, poly) and not any(inside(c, k) for k in h):
                if mat not in mats:
                    mats.append(mat)
                f.material_index = mats.index(mat)
    bmesh.ops.delete(b, geom=gone, context='FACES')
    for v in b.verts:
        v.co = at(*place(v.co.x, v.co.y))
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    for mat in mats:
        me.materials.append(back or mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def face(o, out):
    """Turns the sheet so that it shows from outside."""
    d = at(*out)
    if sum(f.normal.dot(d) * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def lettering(text, place, w, h, stroke, mat, gap=.3):
    """The outlines of a word, for `paint`."""
    wide = [stroke if c == 'I' else w for c in text]
    out, total, r = [], sum(wide) + (len(text) - 1) * gap * w, .3 * min(w, h)
    for i, c in enumerate(text):
        x = -total / 2 + sum(wide[:i]) + i * gap * w
        spot = lambda a, b: (x + stroke / 2 + a * (wide[i] - stroke), -h / 2 + stroke / 2 + b * (h - stroke))
        for line in LETTERS[c]:
            if line == 'loop':
                hole, ring = stroke_sides([spot(*q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], stroke, r, [1] * 4, True)
                out.append((mat, [place(*q) for q in ring], [[place(*q) for q in hole]]))
            else:
                a, b = stroke_sides([spot(*q[:2]) for q in line], stroke, r, [len(q) > 2 for q in line])
                out.append((mat, [place(*q) for q in a + b[::-1]], []))
    return out


# ---- openings, as (rear, front, low, high)
WINDOWS = {'window_front': (22.4, 29.3, 16.4, 20.8), 'window_dinette': (3.5, 13.2, 14.1, 20.2), 'window_bunk': (-12.6, -6.0, 13.3, 17.55)}
KITCHEN = (3.9, 9.6, 14.7, 18.9)
DOOR = (11.9, 19.1, 5.5, 24.4)
STORAGE = (26.9, 33.1, 5.6, 9.45)
VENTS = {'vent_upper': (4.7, 10.0, 11.2, 14.0), 'vent_lower': (4.7, 10.0, 5.65, 8.25)}
HEATER = (-19.6, -15.9, 5.5, 9.4)
ARCH = [(4.15 * math.cos(a), 3.9 + 3.0 * math.sin(a)) for a in np.linspace(math.pi, 0, 25)]
ARCH = [(-4.15, 3)] + ARCH + [(4.15, 3)]

far = -23
stripes = [(coal, [(far, 0), (40, 0), (40, SPLIT), (far, SPLIT)], []), (coal, [(far, 23.3), (21.4, 23.3), (34.3, 19.8), (40, 18.2), (40, 30), (far, 30)], []),
           (coal, [(16.2, 21.55), (34.6, 15.9), (40, 14.2), (40, 16.7), (34.6, 18.2), (20.2, 21.4)], []), (coal, [(2.0, 17.65), (WALL_REAR, 20.0), (far, 20.2), (far, 22.4), (WALL_REAR, 22.1)], []),
           (coal, [(-4.8, 13.7), (16.6, SPLIT - .05), (23.4, SPLIT - .05)], [])]
side = lambda x: lambda z, y: (x + (rib(y) if x > 0 else -rib(y)), y, z)
vs = levels(SKIRT, EAVE)
edge = lambda y: (WALL_REAR, nose(max(y, SKIRT + .35)))
start('body')
left_words = lettering('HIDEOUT', lambda a, b: (26.0 - a, 14.0 + b), 1.15, 1.75, .25, coal)
right_words = lettering('HIDEOUT', lambda a, b: (-14.1 + a, 14.0 + b), 1.15, 1.75, .25, coal)
LEFT_HOLES = [frame_of(q) for q in WINDOWS.values()] + [frame_of(STORAGE, 0, .7), frame_of(HEATER, 0, .15), frame_of(COOLER, 0, .15), ARCH]
RIGHT_HOLES = [frame_of(KITCHEN), frame_of(DOOR, 0, 1.0), frame_of(STORAGE, 0, .7), ARCH] + [frame_of(q, 0, .15) for q in VENTS.values()]
put('siding_left', face(sheet('tool', edge, vs, side(HALF), stripes + left_words, LEFT_HOLES), (1, 0, 0)), twin=False)
put('siding_right', face(sheet('tool', edge, vs, side(-HALF), stripes + right_words, RIGHT_HOLES), (-1, 0, 0)), twin=False)


# ---- the front wall
def on_front(x, s):
    p, n = front_at(s)
    p = p + n * rib(s)
    return x, p[0], p[1]


S = lambda x, y: (x, up(y))
flip = lambda pts: [(-x, y) for x, y in pts]
art = [(coal, [(-14, -1), (14, -1), (14, up(SPLIT)), (-14, up(SPLIT))], []), (coal, [S(-14, 20.5), S(0, 17.2), S(14, 20.5), (14, 40), (-14, 40)], [])]
spike = [S(14, 19.1), S(4.9, 12.5), S(14, 16.0)]
art += [(coal, spike, []), (coal, flip(spike), [])]
feather = [[S(.75, 16.9), S(5.9, 18.0), S(3.4, 16.95), S(.95, 16.2)], [S(1.05, 16.0), S(4.6, 16.95), S(2.5, 15.95), S(1.2, 15.5)], [S(.9, 15.3), S(2.4, 15.85), S(.55, 14.8)]]
for f, mat in zip(feather, (silver, coal, silver)):
    art += [(mat, f, []), (mat, flip(f), [])]
art += [(coal, [S(-.62, 16.75), S(.62, 16.75), S(.5, 15.2), S(0, 14.8), S(-.5, 15.2)], [])] + lettering('H', lambda a, b: S(a, 15.95 + b), .62, .8, .17, white)
art += lettering('HIDEOUT', lambda a, b: (a, up(21.5) + b), 1.72, 1.85, .46, white, .25) + lettering('HIDEOUT', lambda a, b: (a, up(21.5) + b), 1.5, 1.58, .2, silver, .436)
put('siding_front', face(sheet('tool', lambda v: (-HALF, HALF), sorted(set(levels(0, ARC[-1])) | set(np.arange(0, ARC[-1], .25)) | {ARC[-1]}), on_front, art), (0, .3, 1)), twin=False)

# ---- the rear wall, rounded at the top like the roof
CROWN = .75
crown = lambda x, z=-20: EAVE + CROWN * (1 - (x / HALF) ** 2) * float(np.clip((30.2 - z) / 7, 0, 1) ** .7)
back = [(coal, [(-14, 0), (14, 0), (14, SPLIT), (-14, SPLIT)], [])] + lettering('HIDEOUT', lambda a, b: (-a, 21.5 + b), .9, 1.05, .2, coal)
outline = [(-HALF, 0), (HALF, 0)] + [(x, crown(x)) for x in np.linspace(HALF, -HALF, 25)]
put('siding_rear', face(sheet('tool', lambda v: (-HALF, HALF), levels(SKIRT, EAVE + CROWN), lambda x, y: (x, y, WALL_REAR - rib(y)), back, (), outline), (0, 0, -1)), twin=False)

# ---- the roof: one white sheet over a crowned deck
zs = [WALL_REAR - .05, *np.linspace(WALL_REAR + .5, 22, 8), *np.linspace(23, 30.24, 10)]
xs = np.linspace(-HALF, HALF, 25)
put('roof', loft('tool', [[(x, crown(x, z) + .06, z) for x in xs] + [(x, min(crown(x, z), max(crown(x, z) - .5, EAVE - .04)), z) for x in xs[::-1]] for z in zs], membrane), twin=False)


# ---- trim
def strip(points, x0, x1, a, b, mat):
    """A bar along the outline of the side. points: (height, forward). a and b: how far it goes inside and outside of the outline."""
    P, rings = [V(*p) for p in points], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = V(-d[1], d[0])
        rings.append([(x, *(p + n * k)) for x, k in ((x0, -a), (x1, -a), (x1, b), (x0, b))])
    return loft('tool', rings, mat)


along = [tuple(p) for p in NOSE[::3]] + [tuple(NOSE[-1])]
put('corner_trim_front', strip(along, HALF - .28, HALF + .16, .25, .16, black))
put('corner_trim_rear', box((HALF - .28, SKIRT - .02, WALL_REAR - .17), (HALF + .17, EAVE + .1, WALL_REAR + .3), black))
gutter = [(HALF + .05, EAVE - .18), (HALF + .42, EAVE - .1), (HALF + .42, EAVE + .1), (HALF + .34, EAVE + .1), (HALF + .34, EAVE), (HALF + .05, EAVE + .17), (HALF - .4, EAVE + .2), (HALF - .4, EAVE + .1)]
put('roof_gutter', prism(gutter, 'z', WALL_REAR - .2, 30.2, black), [prism([(HALF + .2, EAVE - .1), (HALF + .9, EAVE - .32), (HALF + .9, EAVE - .22), (HALF + .2, EAVE + .1)], 'z', z, z + .3, black) for z in (WALL_REAR - .15, 29.8)])
rear_top = [(x, crown(x) + .14) for x in xs]
put('roof_trim_rear', loft('tool', [[(x, y, WALL_REAR - .15), (x, y, WALL_REAR + .3), (x, y - .3, WALL_REAR + .3), (x, y - .3, WALL_REAR - .15)] for x, y in rear_top], black), twin=False)
put('roof_trim_front', strip([(EAVE - .28, 30.75), (EAVE + .02, 30.2), (EAVE + .1, 29.6)], -HALF, HALF, .02, .16, black), twin=False)


# ---- windows, doors and covers. `s`: 1 on the left, -1 on the right
def plate(outline, a, b, s, mat, holes=()):
    o = prism(outline, 'x', s * a, s * b, mat)
    for h in holes:
        cut(o, prism(h, 'x', s * (a - 1), s * (b + 1), mat), first='MANIFOLD')
    return o


turned = lambda q: [(z, y) for z, y in q]
X = HALF


def window(name, q, s, slider=True):
    """A black frame through the wall, and dark glass. A slider has two panes and a bar between them."""
    ring, hole = frame_of(q, .22), frame_of(q, -.22, .8)
    mid = (q[0] + q[1]) / 2
    frame = [plate(ring, X + .02, X + .24, s, black, [hole]), plate(frame_of(q, -.02), X - .42, X + .05, s, black, [hole])]
    if slider:
        frame.append(box(tuple(sorted((s * (X - .2), s * (X + .2)))[:1]) + (q[2], mid - .14), tuple(sorted((s * (X - .2), s * (X + .2)))[1:]) + (q[3], mid + .14), black))
    put(name, *frame, plate(frame_of(q, -.215, .8), X - .08, X + .02, s, glass), twin=False)


for name, q in WINDOWS.items():
    window(name, q, 1, name != 'window_dinette')
window('window_kitchen', KITCHEN, -1)

ring, hole = frame_of(DOOR, .28, 1.0), frame_of(DOOR, -.12, .9)
put('door_frame', plate(ring, X + .02, X + .2, -1, black, [hole]), plate(frame_of(DOOR, -.02, 1.0), X - .55, X + .05, -1, black, [hole]), twin=False)
put('door', plate(frame_of(DOOR, -.2, .85), X - .3, X + .1, -1, plastic), twin=False)
put('door_hinges', [[box((-X - .32, y, DOOR[1] - .35), (-X - .09, y + 1.0, DOOR[1] + .2), black), rod((-X - .3, y - .1, DOOR[1] + .02), (-X - .3, y + 1.1, DOOR[1] + .02), .09, black, 12)] for y in (7.2, 14.4, 21.6)], twin=False)
put('door_latch', plate(frame_of((DOOR[0] + .35, DOOR[0] + 1.25, 14.1, 15.5), 0, .2), X + .08, X + .25, -1, black), box((-X - .42, 14.3, DOOR[0] + .5), (-X - .2, 14.75, DOOR[0] + 1.1), black), rod((-X - .2, 15.15, DOOR[0] + .8), (-X - .29, 15.15, DOOR[0] + .8), .13, zinc), twin=False)
put('grab_handle', tube('tool', [(-X - .1, 13.0, 11.0), (-X - .75, 13.25, 11.0), (-X - .85, 14.0, 11.0), (-X - .85, 17.2, 11.0), (-X - .75, 17.95, 11.0), (-X - .1, 18.2, 11.0)], .15, black), [box((-X - .2, y, 10.65), (-X - .03, y + .9, 11.35), black) for y in (12.55, 17.75)], twin=False)

for s, end in ((1, ''), (-1, '_r')):
    ring, hole = frame_of(STORAGE, .22, .7), frame_of(STORAGE, -.18, .6)
    o = put('storage_frame', plate(ring, X + .02, X + .2, s, black, [hole]), plate(frame_of(STORAGE, -.02, .7), X - .4, X + .05, s, black, [hole]), twin=False)
    o.name = 'storage_frame' + end
    o = put('storage_door', plate(frame_of(STORAGE, -.24, .55), X - .25, X + .12, s, plastic), twin=False)
    o.name = 'storage_door' + end
    o = put('storage_latches', [[rod((s * (X + .1), 6.15, z), (s * (X + .2), 6.15, z), .22, black), rod((s * (X + .2), 6.15, z), (s * (X + .23), 6.15, z), .11, zinc)] for z in (28.0, 32.0)], twin=False)
    o.name = 'storage_latches' + end


def louver(name, q, s, n):
    """A cover with slots: a frame, and slats that lean."""
    slats = [prism([(s * (X + .06), y), (s * (X + .2), y - .1), (s * (X + .22), y - .02), (s * (X + .06), y + .12)], 'z', q[0] + .4, q[1] - .4, black) for y in np.linspace(q[2] + .6, q[3] - .45, n)]
    mid = (q[0] + q[1]) / 2
    return put(name, plate(frame_of(q, .2, .15), X + .02, X + .2, s, black, [frame_of(q, -.35, .1)]), plate(frame_of(q, -.02, .1), X - .1, X + .03, s, dark), slats, box((s * X - (.2 if s < 0 else -.05), q[2] + .3, mid - .12), (s * X + (.2 if s > 0 else -.05), q[3] - .3, mid + .12), black), twin=False)


for name, q in VENTS.items():
    louver(name, q, -1, 6)
put('heater_door', plate(frame_of(HEATER, .18, .15), X + .02, X + .17, 1, black, [frame_of(HEATER, -.1, .1)]), plate(frame_of(HEATER, -.16, .1), X - .05, X + .1, 1, coal), twin=False)
grid = (-19.2, -17.1, 6.9, 8.9)
put('heater_vent', plate(frame_of(grid, 0, .1), X + .08, X + .2, 1, zinc, [frame_of(grid, -.15, .05)]), [box((X + .1, grid[2] + .1, z - .03), (X + .17, grid[3] - .1, z + .03), zinc) for z in np.linspace(grid[0] + .3, grid[1] - .3, 7)], [box((X + .1, y - .03, grid[0] + .1), (X + .17, y + .03, grid[1] - .1), zinc) for y in np.linspace(grid[2] + .3, grid[3] - .3, 7)], twin=False)

# ---- water, power and sewer on the left
water = (-7.9, -5.3, 8.15, 9.65)
put('water_inlet', plate(frame_of(water, .1, .3), X + .06, X + .24, 1, black, [frame_of(water, -.2, .2)]), plate(frame_of(water, -.1, .2), X - .05, X + .1, 1, black), twin=False)
put('fresh_water_cap', rod((X + .08, 8.9, -5.95), (X + .32, 8.9, -5.95), .42, zinc, 32), tube('tool', [(X + .32, 8.9, -5.95), (X + .4, 8.5, -5.8), (X + .25, 8.25, -5.4)], .035, black, sides=8), twin=False)
put('city_water_cap', rod((X + .08, 8.9, -7.2), (X + .36, 8.9, -7.2), .4, black, 32), twin=False)
put('power_inlet', plate([(.35 + .75 * math.cos(a), 8.75 + .75 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], X + .05, X + .22, 1, black), rod((X + .2, 8.75, .35), (X + .4, 8.75, .35), .58, black, 32), box((X + .36, 9.2, .05), (X + .5, 9.4, .65), black), twin=False)
put('outlet_outside', plate(frame_of((1.3, 2.3, 7.7, 9.5), 0, .1), X + .05, X + .22, -1, plastic), [rod((-X - .2, y, 1.8), (-X - .25, y, 1.8), .33, plastic) for y in (8.15, 9.05)], [box((-X - .27, y - .1, z - .03), (-X - .24, y + .12, z + .03), dark) for y in (8.2, 9.1) for z in (1.67, 1.93)], twin=False)

# ---- lights
put('porch_light', plate(frame_of((-4.3, -.8, 19.2, 20.95), 0, .2), X + .05, X + .3, -1, black), box((-X - .55, 19.35, -4.1), (-X - .28, 20.7, -1.0), lamp), twin=False)


def light(p, out, w, h, mat, t=.28):
    """A small light: its base, and a lens with rounded edges."""
    p, n = V(*p), V(*out) / np.linalg.norm(out)
    u = V(0, 0, 1) if abs(n[0]) > .9 else V(1, 0, 0)
    v = np.cross(n, u)
    ring = lambda k, d: [tuple(p + n * d + u * a * k + v * b * k) for a, b in round_off([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .12, 4)]
    return [loft('tool', [ring(1.06, .02), ring(1.06, .12)], black), loft('tool', [ring(1, .1), ring(1, t - .06), ring(.9, t)], mat)]


put('side_marker_front', light((X + .05, 12.9, 33.1), (1, 0, 0), .95, .5, amber))
put('side_marker_rear', light((X + .05, 12.1, -19.5), (1, 0, 0), .95, .5, red))
p, n = front_at(up(25.0))
put('clearance_light_front', light((11.0, *(p + n * .05)), (0, *n), 1.0, .5, amber))
put('clearance_lights_rear', light((11.0, 25.3, WALL_REAR - .05), (0, 0, -1), 1.0, .5, red), light((3.1, 25.4, WALL_REAR - .05), (0, 0, -1), 1.0, .5, red))
put('clearance_light_middle', light((0, 25.45, WALL_REAR - .05), (0, 0, -1), 1.0, .5, red), twin=False)
put('tail_light', light((10.35, 9.25, WALL_REAR - .05), (0, 0, -1), 2.3, 1.05, red, .5), box((9.3, 8.6, WALL_REAR - .3), (11.4, 8.75, WALL_REAR - .05), lamp))
put('camera_bracket', box((-.5, 23.9, WALL_REAR - .2), (.5, 24.6, WALL_REAR - .03), black), rod((0, 24.1, WALL_REAR - .15), (0, 24.1, WALL_REAR - .8), .3, black), twin=False)
put('license_plate_bracket', box((8.8, 6.9, WALL_REAR - .2), (11.85, 8.45, WALL_REAR - .05), black), twin=False)

# ---- the awning, rolled up: a tube between two arms
A0, A1, AX = -6.0, 25.5, X + .62
put('awning_roller', rod((-AX - .25, 26.35, A0 + .5), (-AX - .25, 26.35, A1 - .5), .52, black, 40), [rod((-AX - .25, 26.35, a), (-AX - .25, 26.35, b), .36, steel, 24) for a, b in ((A0 + .47, A0 + .55), (A1 - .55, A1 - .47))], twin=False)
put('awning_arms', [[box((-X - .48, 10.4, z - .42), (-X - .03, 25.8, z + .42), black), box((-X - .62, 11.0, z - .28), (-X - .45, 25.5, z + .28), frame_black), prism(round_off([(-X - .12, 25.3), (-AX - .95, 25.3), (-AX - .95, 27.1), (-X - .6, 27.1), (-X - .12, 26.1)], .4), 'z', z - .48, z + .48, black), bolt((-X - .62, 10.75, z), (-1, 0, 0), .1, .4)] for z in (A0, A1)], twin=False)

# ---- the step, folded out
Z0, Z1 = 12.1, 18.7
foot = [(-X + .2, 5.35), (-X + .9, 5.35), (-X - 4.6, .05), (-X - 5.5, .05), (-X - .2, 5.35)]
runner = [(-X + .5, 5.3), (-X - .55, 5.3), (-X - 5.1, .1), (-X - 4.0, .1)]
put('step', [prism(runner, 'z', z, z + .16, black) for z in (Z0, Z1 - .16)], box((-X - .35, 4.4, Z0), (-X + .6, 5.3, Z1), black), rod((-X - 2.3, 2.35, Z0), (-X - 2.3, 2.35, Z1), .15, black),
    [[box((a - 2.5, y - .16, Z0 + .16), (a, y, Z1 - .16), alloy), [box((a - 2.25 + k, y - .01, Z0 + .8), (a - 2.05 + k, y + .03, Z1 - .8), black) for k in (0, 1.6)]] for a, y in ((-X - .35, 3.7), (-X - 2.75, 1.35))], twin=False)

# ---- the window air conditioner breathes through a box with a screen, high on the left
put('air_conditioner_cover', plate(frame_of(COOLER, .2, .15), X + .02, X + .85, 1, black, [frame_of(COOLER, -.3, .1)]), [box((X + .6, COOLER[2], z - .025), (X + .66, COOLER[3], z + .025), steel) for z in np.linspace(COOLER[0] + .45, COOLER[1] - .45, 22)],
    [box((X + .66, y - .025, COOLER[0]), (X + .72, y + .025, COOLER[1]), steel) for y in np.linspace(COOLER[2] + .45, COOLER[3] - .45, 15)], twin=False)

# ---- on the roof
x, z = -4.0, -15.5
y = crown(x, z)
put('roof_vent_bath', box((x - 2.1, y - .2, z - 2.1), (x + 2.1, y + .14, z + 2.1), plastic), loft('tool', [[(x + a * k, h, z + b * k) for a, b in round_off([(-1.9, -1.9), (1.9, -1.9), (1.9, 1.9), (-1.9, 1.9)], .4, 5)] for k, h in ((1, y + .1), (1, y + .45), (.9, y + .7), (.6, y + .8))], plastic), twin=False)
z = 16.0
y = crown(0, z)
ring = lambda k, h: [(a * k, h, z + b * (k + .06)) for a, b in round_off([(-2.5, -2.9), (2.5, -2.9), (2.5, 2.9), (-2.5, 2.9)], .6, 6)]
put('roof_vent', box((-2.2, y - .2, z - 2.2), (2.2, y + .16, z + 2.2), plastic), loft('tool', [ring(1, y + .08), ring(1, y + .5), ring(.95, y + 1.0), ring(.82, y + 1.35), ring(.6, y + 1.45)], plastic),
    [box((s * 2.5 - .04, y + .25 + .2 * i, z - 2.0), (s * 2.5 + .04, y + .33 + .2 * i, z + 2.0), dark) for s in (1, -1) for i in range(2)], [box((-1.7, y + .25 + .2 * i, z - 3.1), (1.7, y + .33 + .2 * i, z - 3.02), dark) for i in range(2)], twin=False)
put('plumbing_vents', [[rod((x, crown(x, z) - .1, z), (x, crown(x, z) + .9, z), .28, plastic, 20), rod((x, crown(x, z) + .8, z), (x, crown(x, z) + 1.0, z), .42, black, 20), rod((x, crown(x, z) - .05, z), (x, crown(x, z) + .12, z), .75, plastic, 24)] for x, z in ((-9.0, -12.9), (7.6, -13.4))], twin=False)

# ---- inside: bare walls, so that an open door or the glass doesn't show the back of the siding
flat = lambda x: lambda z, y: (x, y, z)
few = list(np.linspace(5.9, EAVE - .1, 24))
ends = lambda y: (WALL_REAR + .5, nose(y) - .5)
ring_of = lambda s, holes: face(sheet('tool', ends, few, flat(s * SKIN), [], holes, None, liner), (-s, 0, 0))
put('inner_walls', ring_of(1, LEFT_HOLES), ring_of(-1, RIGHT_HOLES), face(sheet('tool', lambda v: (-SKIN, SKIN), few, lambda x, y: (x, y, WALL_REAR + .5), [], (), None, liner), (0, 0, 1)),
    face(sheet('tool', lambda v: (-SKIN, SKIN), few, lambda x, y: (x, y, nose(y) - .5), [], (), None, liner), (0, 0, -1)), box((-SKIN, EAVE - .15, WALL_REAR + .5), (SKIN, EAVE - .05, 30.0), liner), twin=False)
well = [(4.35 * math.cos(a), 3.9 + 3.2 * math.sin(a)) for a in np.linspace(math.pi, 0, 25)]
arc = lambda a, b, way=1: [(a * math.cos(q), 3.9 + b * math.sin(q)) for q in np.linspace(math.pi, 0, 41)[::way] if 3.9 + b * math.sin(q) > SKIRT + .02]
put('wheel_arch', prism([(-4.52, SKIRT), *arc(4.55, 3.4), (4.52, SKIRT), (4.06, SKIRT), *arc(4.1, 2.95, -1), (-4.06, SKIRT)], 'x', HALF - .05, HALF + .22, black))
put('wheel_well', prism([(-4.35, 5.0)] + [p for p in well if p[1] > 5] + [(4.35, 5.0), (4.2, 5.0)] + [(4.2 * math.cos(a), 3.9 + 3.05 * math.sin(a)) for a in np.linspace(0, math.pi, 25) if 3.9 + 3.05 * math.sin(a) > 5] + [(-4.2, 5.0)], 'x', 9.05, HALF, dark), prism([(-4.35, 5.0)] + [p for p in well if p[1] > 5] + [(4.35, 5.0)], 'x', 9.0, 9.12, dark))

left = [o.name for o in bpy.data.objects if o.name.startswith('tool')]
assert not left, left
finish(f'{OUT}/body.glb', groups['body'])
if '--pictures' in sys.argv:
    m.picture(f'{OUT}/t_left.png', eye=(62, 20, 72), look=(0, 14, 8), size=(1300, 900))
    m.picture(f'{OUT}/t_right.png', eye=(-62, 20, 72), look=(0, 14, 8), size=(1300, 900))
    m.picture(f'{OUT}/t_rear.png', eye=(50, 26, -75), look=(0, 14, 2), size=(1300, 900))
