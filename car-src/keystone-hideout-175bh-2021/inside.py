"""Builds the inside of the 2021 Keystone Hideout 175BH: walls, beds, dinette, kitchen, bathroom and the window air conditioner (inside.glb).
Run from the repo's folder: python3 car-src/keystone-hideout-175bh-2021/inside.py OUT_FOLDER [--pictures]. The layout is the one of the floor plan, sizes and heights are estimates: README.md."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
wood = m.material('cabinet_wood', (.175, .14, .105), 0, .6)
wood_low = m.material('cabinet_wood_dark', (.12, .095, .073), 0, .65)
handle_black = m.material('handle_black', (.02, .02, .02), .3, .4)
leather = m.material('seat_brown', (.035, .027, .022), 0, .42)
table_top = m.material('table_dark', (.06, .05, .045), 0, .35)
marble = m.material('counter_white', (.78, .77, .76), 0, .25)
vein = m.material('counter_grey', (.42, .41, .4), 0, .3)
cloth = m.material('mattress', (.74, .73, .71), 0, .95)
carpet = m.material('carpet_grey', (.16, .155, .135), 0, 1)
ceramic = m.material('ceramic_white', (.85, .85, .84), 0, .18)
gloss = m.material('black_gloss', (.012, .012, .014), .1, .12)
tile = m.material('backsplash', (.55, .58, .59), .35, .3)
curtain = m.material('curtain', (.8, .79, .77), 0, .9)
mirror = m.material('mirror', (.75, .78, .8), 1, .04)
knob_red = m.material('knob_red', (.5, .015, .015), 0, .35)
planks = [m.material(f'floor_plank_{i}', c, 0, .6) for i, c in enumerate(((.14, .115, .092), (.085, .071, .06), (.185, .158, .13), (.055, .047, .042)))]
boards = [m.material(f'wall_plank_{i}', c, 0, .75) for i, c in enumerate(((.11, .08, .056), (.16, .12, .085), (.075, .055, .04), (.13, .1, .075)))]
start('inside')
W = SKIN - .02                                               # the side walls
alone = lambda name, *a: put(name, *a, twin=False)


# ---- tools
def on(axis, sign, base):
    """Boxes on a front: u along it, v up, w out of it."""
    def spot(lo, hi, mat):
        a, b = [(base + sign * p[2], p[1], p[0]) if axis == 'x' else (p[0], p[1], base + sign * p[2]) for p in (lo, hi)]
        return box(tuple(map(min, a, b)), tuple(map(max, a, b)), mat)
    return spot


def pull(f, u, v, long, mat=handle_black, up=True):
    """A bar handle: its middle, and its length."""
    k = long / 2
    bar = ((u - .07, v - k, .28), (u + .07, v + k, .4)) if up else ((u - k, v - .07, .28), (u + k, v + .07, .4))
    feet = [(u, v + s * (k - .12)) if up else (u + s * (k - .12), v) for s in (-1, 1)]
    return [f(*bar, mat), [f((a - .07, b - .07, .1), (a + .07, b + .07, .3), mat) for a, b in feet]]


def door(f, u0, u1, v0, v1, mat=wood, edge=.62):
    """A cabinet door: a flat panel in a frame."""
    return [f((u0, v0, .02), (u1, v1, .1), mat), [f((u0, a, .1), (u1, b, .2), mat) for a, b in ((v0, v0 + edge), (v1 - edge, v1))], [f((a, v0 + edge, .1), (b, v1 - edge, .2), mat) for a, b in ((u0, u0 + edge), (u1 - edge, u1))]]


def case(lo, hi, side, mat=wood, t=.14, shelves=()):
    """A box of boards that is open on one side, such as '+x' or '-z'. Shelves: their heights."""
    faces = {'-x': (lo, (lo[0] + t, hi[1], hi[2])), '+x': ((hi[0] - t, lo[1], lo[2]), hi), '-y': (lo, (hi[0], lo[1] + t, hi[2])), '+y': ((lo[0], hi[1] - t, lo[2]), hi), '-z': (lo, (hi[0], hi[1], lo[2] + t)), '+z': ((lo[0], lo[1], hi[2] - t), hi)}
    e = {k: .004 * i for i, k in enumerate(faces)}
    return [box(tuple(a + e[k] for a in v[0]), tuple(b - e[k] for b in v[1]), mat) for k, v in faces.items() if k != side] + [box((lo[0] + t, y, lo[2] + t), (hi[0] - t, y + t, hi[2] - t), mat) for y in shelves]


def flat_ring(x, z, w, d, r, y, n=6):
    return [(x + a, y, z + b) for a, b in round_off([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], r, n)]


def pad(lo, hi, mat, r=.45, soft=.22):
    """A mattress or a cushion: a box with rounded corners and edges."""
    x, z, w, d = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, hi[0] - lo[0], hi[2] - lo[2]
    return loft('tool', [flat_ring(x, z, w - 2 * k, d - 2 * k, r, y) for y, k in ((lo[1], soft), (lo[1] + soft * .3, soft * .3), (lo[1] + soft, 0), (hi[1] - soft, 0), (hi[1] - soft * .3, soft * .3), (hi[1], soft))], mat)


def basin(x, z, w, d, top, deep, mat, rim=.28, r=.5):
    """A sink that hangs in a counter."""
    rings = [(w - rim * 2 - .6, d - rim * 2 - .6, top - deep - .08), (w - rim * 2 + .12, d - rim * 2 + .12, top - .3), (w - rim * 2 + .12, d - rim * 2 + .12, top - .01), (w, d, top - .01), (w - .04, d - .04, top + .07), (w - rim * 2 + .04, d - rim * 2 + .04, top + .07), (w - rim * 2, d - rim * 2, top - .05), (w - rim * 2 - .7, d - rim * 2 - .7, top - deep)]
    return [loft('tool', [flat_ring(x, z, a, b, r, y) for a, b, y in rings], mat), rod((x, top - deep - .05, z), (x, top - deep + .03, z), .3, steel, 24)]


# ---- the floor covering: planks along the trailer, around the wheel wells
pieces, wide, k = [], 1.52, 0
for i in range(int(2 * W / wide) + 1):
    x0, x1 = -W + i * wide, min(-W + (i + 1) * wide, W)
    z, ends = WALL_REAR + .55 - (i * 3.7) % 8, 34.1
    while z < ends and x1 - x0 > .05:
        a, b = max(z, WALL_REAR + .55), min(z + 8.9, ends)
        k += 1
        for p, q in (((a, min(b, -4.45)), (max(a, 4.45), b)) if max(abs(x0), abs(x1)) > 8.95 else ((a, b),)):
            if q - p > .05:
                pieces.append(box((x0 + .015, DECK - .02, p + .015), (x1 - .015, DECK + .07, q - .015), planks[(i * 2 + k * 3 + k // 3) % 4]))
        z += 8.9
alone('floor_covering', pieces)
F = DECK + .02                                               # what stands on the floor

# ---- walls between the rooms
TV, BATH, SIDE = (-1.8, -1.38), (-9.4, -9.05), (3.62, 4.0)
alone('wall_dinette', box((3.4, F, TV[0]), (9.0, CEILING - .02, TV[1]), liner), box((9.0, 7.1, TV[0]), (W, CEILING - .02, TV[1]), liner), box((3.32, F, TV[0] - .04), (3.44, CEILING - .02, TV[1] + .04), black))
GAP = (-4.9, 1.75, 25.2)                                     # the opening of the bathroom door: right, left, top
alone('wall_bathroom', box((GAP[1], F, BATH[0]), (SIDE[1], CEILING - .02, BATH[1]), liner), box((GAP[0] - .01, GAP[2], BATH[0]), (GAP[1] + .01, CEILING - .02, BATH[1]), liner), box((-W, F, BATH[0]), (GAP[0], CEILING - .02, BATH[1]), liner), box((SIDE[0], F, WALL_REAR + .55), (SIDE[1], CEILING - .02, BATH[0] + .01), liner),
      [box((a, F, BATH[0] - .05), (b, GAP[2] + .1, BATH[1] + .05), black) for a, b in ((GAP[0] - .1, GAP[0] + .06), (GAP[1] - .06, GAP[1] + .1))], box((GAP[0], GAP[2] - .06, BATH[0] - .05), (GAP[1], GAP[2] + .1, BATH[1] + .05), black))
alone('bathroom_door', box((GAP[0] + .12, F + .15, BATH[0] + .08), (GAP[1] - .1, GAP[2] - .12, BATH[1] - .07), liner), [box((a, F + .15, BATH[0] + .06), (b, GAP[2] - .12, BATH[1] - .05), black) for a, b in ((GAP[0] + .1, GAP[0] + .2), (GAP[1] - .2, GAP[1] - .08))])
alone('bathroom_door_knob', [[rod((-4.35, 15.0, BATH[0] + .1), (-4.35, 15.0, z), .1, handle_black, 16), rod((-4.35, 15.0, z - .1), (-4.35, 15.0, z + .1), .26, handle_black, 24)] for z in (BATH[1] + .4, BATH[0] - .4)])

# ---- the bunks, 30 x 74 inches
B0, B1 = WALL_REAR + .55, TV[0]
alone('bunk_lower', box((SIDE[1] + .02, F, B0), (SIDE[1] + .2, 10.3, B1), wood_low), box((SIDE[1] + .02, 10.15, B0), (W, 10.4, B1), wood_low), [box((W - .25, F + (1.0 if abs(z) < 4.3 else 0), z - .15), (W, 10.2, z + .15), wood_low) for z in (B0 + .15, -11, B1 - .15)])
alone('bunk_upper', box((SIDE[1] + .02, 18.35, B0), (W, 18.65, B1), wood_low), box((SIDE[1] - .0, 18.25, BATH[1]), (SIDE[1] + .2, 20.3, B1), wood_low))
alone('bunk_mattress_lower', pad((SIDE[1] + .08, 10.38, B0 + .03), (W - .02, 11.6, B1 - .03), cloth))
alone('bunk_mattress_upper', pad((SIDE[1] + .22, 18.63, B0 + .03), (W - .02, 19.6, B1 - .03), cloth))

# ---- the queen bed, with the storage that goes through from side to side under its front
Q0, EDGE = 18.3, -5.6
alone('bed_base', box((EDGE, F, Q0), (W, 12.5, Q0 + .18), wood_low), box((EDGE, F, Q0), (EDGE + .18, 12.5, 25.7), wood_low), box((EDGE - 1.4, 12.45, Q0 - .05), (W, 12.7, 35.0), wood_low), box((EDGE, F, 25.6), (W, 12.5, 25.78), wood_low))
alone('bed_ledge', box((-W, F, 25.55), (EDGE + .05, 12.0, 25.75), carpet), box((-W, 11.8, 25.55), (EDGE + .1, 12.0, nose(11.9) - .56), carpet), box((EDGE - .05, 11.8, 25.55), (EDGE + .1, 12.5, 34.9), carpet))
alone('bed_mattress', pad((-7.3, 12.68, 18.95), (W - .05, 14.25, 34.25), cloth, .9, .32))
rows = np.linspace(12.0, 26.0, 9)
skins = []
for i, (a, b) in enumerate(zip(rows, rows[1:])):
    for j, (p, q) in enumerate(((-W, -W + 9 + (i * 5) % 11), (-W + 9 + (i * 5) % 11, W))):
        skins.append(loft('tool', [[(p + .015, y, nose(y) - .48), (q - .015, y, nose(y) - .48), (q - .015, y, nose(y) - .62), (p + .015, y, nose(y) - .62)] for y in np.linspace(a + .02, b - .02, 5)], boards[(i * 3 + j * 2 + i // 3) % 4]))
alone('bed_wall', skins)

# the closet hangs in the right front corner, and its front side follows the wall
C0, CX = 27.9, (-W, -7.3)
lean = lambda k: [(C0 + k, 16.6 + k)] + [(nose(y) - .64 - k, y) for y in np.linspace(16.6 + k, 26.1 - k, 12)] + [(C0 + k, 26.1 - k)]
body = prism(lean(0), 'x', *CX, wood)
cut(body, prism([(z - (.6 if i in (0, 13) else 0), y) for i, (z, y) in enumerate(lean(.15))], 'x', CX[0] + .15, CX[1] - .15, wood), first='MANIFOLD')
alone('closet', body, rod((CX[0] + .1, 25.0, 29.4), (CX[1] - .1, 25.0, 29.4), .12, zinc, 16))
f = on('z', -1, C0)
alone('closet_door', door(f, CX[0] + .2, CX[1] - .1, 16.8, 25.9), pull(f, CX[1] - .5, 20.4, 1.3))

# ---- the dinette
D0, D1, DX = TV[1] + .02, 17.6, 1.4                          # its ends and its edge at the aisle
MIDDLE = (D0 + D1) / 2
seats, cushions = [], []
for s, end in ((1, D0), (-1, D1)):
    span = lambda a, b: (min(end + s * a, end + s * b), max(end + s * a, end + s * b))
    bx = lambda x0, x1, y0, y1, a, b, mat: box((x0, y0, span(a, b)[0]), (x1, y1, span(a, b)[1]), mat)
    seats += [bx(DX + .25, DX + .42, F, 9.6, .25, 5.0, wood), bx(DX + .25, 9.0, F, 9.6, 4.85, 5.0, wood), bx(9.0, W, 7.3, 9.6, 4.85, 5.0, wood), bx(DX + .25, W, 9.4, 9.6, .2, 5.0, wood), bx(DX + .1, DX + .26, 9.1, 9.75, .2, 5.05, leather)]
    seats += [bx(DX + .1, 9.0, F, 14.7, 0, .28, leather), bx(9.0, W, 7.3, 14.7, 0, .28, leather), bx(DX + .1, W, 14.6, 14.85, 0, .75, leather)]
    a, b = span(.3, 5.15)
    cushions.append(pad((DX + .15, 9.58, a), (W - .03, 10.85, b), leather, .5, .25))
    back = pad((DX + .15, 0, 0), (W - .03, 1.15, 3.75), leather, .4, .28)
    for v in back.data.vertices:                             # the cushion is built lying down: stand it up against the back
        x, y, z = v.co.x, v.co.z, -v.co.y
        v.co = at(x, 10.82 + z, end + s * (.29 + y + (3.75 - z) * .09 * min(y, 1)))
    if s < 0:
        back.data.flip_normals()
    cushions.append(back)
alone('dinette_seats', seats)
alone('dinette_cushions', cushions)
alone('dinette_table', loft('tool', [flat_ring((1.9 + W - .1) / 2, MIDDLE, W - .1 - 1.9 - k, 6.2 - k, .7, y) for y, k in ((13.15, .1), (13.2, 0), (13.4, 0), (13.45, .1))], table_top))
alone('dinette_table_legs', [[rod((x, F, MIDDLE), (x, 13.2, MIDDLE), .22, black, 24), rod((x, F, MIDDLE), (x, F + .18, MIDDLE), .65, black, 32), rod((x, 13.0, MIDDLE), (x, 13.17, MIDDLE), .6, black, 32)] for x in (4.0, 9.2)])
OX, A0 = 8.1, 12.2                                           # the cabinet over the table, and where the air conditioner begins
alone('dinette_cabinet', case((OX, 22.1, D0), (W, CEILING - .02, A0), '-x', shelves=()), case((OX, 20.55, D0), (W, 22.11, A0), '-x', wood_low), box((OX + .1, 20.6, 5.35), (W, 26.2, 5.5), wood), box((OX, 22.1, 5.2), (OX + .14, 26.3, 5.65), wood))
f = on('x', -1, OX)
alone('dinette_cabinet_door_rear', door(f, D0 + .1, 5.3, 22.25, 26.15), pull(f, 4.95, 24.1, 1.3))
alone('dinette_cabinet_door_front', door(f, 5.55, A0 - .1, 22.25, 26.15), pull(f, 5.9, 24.1, 1.3))

# ---- the window air conditioner, in its frame over the seat of the dinette next to the bed
c = COOLER
alone('air_conditioner_frame', case((9.2, c[2] - .35, A0), (W, CEILING - .02, c[1] + .25), '-x', wood_low, .2), box((W - .1, c[2] - .1, c[0] - .05), (W + .6, c[2] + .02, c[1] + .05), black))
U0, U1, V0, V1, UX = c[0] + .5, c[1] - .5, c[2] + .0, c[3] - .5, 8.3
shell_ = box((UX + .25, V0, U0), (HALF - .1, V1, U1), plastic)
f = on('x', -1, UX + .25)
slots = [f((U0 + 1.25, y, .2), (U1 - .2, y + .07, .27), dark) for y in np.linspace(V0 + .35, V1 - 1.15, 10)] + [f((U0 + .3, y, .2), (U1 - .3, y + .1, .27), dark) for y in (V1 - .72, V1 - .5, V1 - .28)]
alone('air_conditioner', shell_, f((U0 + .02, V0 + .05, 0), (U1 - .02, V1 - .03, .22), plastic), slots, f((U0 + .25, V0 + .7, .2), (U0 + 1.0, V0 + 2.1, .26), lamp), f((U0 + .38, V0 + 1.7, .25), (U0 + .87, V0 + 1.95, .29), gloss), [f((U0 + .4 + .28 * i, V0 + .85 + .25 * j, .25), (U0 + .55 + .28 * i, V0 + .98 + .25 * j, .29), steel) for i in range(2) for j in range(3)])

# ---- the kitchen: cabinet, fridge and furnace
K0, K1, KX = -5.3, 10.9, -6.05                               # its ends and its front
TOP = 14.15
front = box((KX - .18, F, K0), (KX, TOP - .28, K1), wood)
FR, FU = (5.0, 10.4, 6.35, 13.65), (1.95, 4.65, 6.65, 9.25)  # the openings of the fridge and the furnace: (rear, front, low, high)
for q in (FR, FU):
    cut(front, box((KX - 1, q[2], q[0]), (KX + 1, q[3], q[1]), wood), first='MANIFOLD')
f = on('x', 1, KX - .03)
alone('kitchen_cabinet', front, door(f, 1.95, 4.65, 9.6, 13.6, edge=.4), door(f, -3.7, 1.55, 12.1, 13.6, edge=.35), box((-W, F, K1 - .18), (KX - .1, TOP - .28, K1), wood), box((-9.0, F, 4.75), (KX - .1, TOP - .28, 4.9), wood_low))
f = on('x', 1, KX)
alone('kitchen_drawers', [[f((-3.7, y, .02), (1.55, y + 1.6, .2), wood), pull(f, -1.05, y + .8, 1.3, up=False)] for y in (6.6, 8.4, 10.2)])
slab = loft('tool', [[(x, y, z) for x, z in round_off([(-W, K0 + .02), (KX + .3, K0 + .02), (KX + .3, K1 + .15), (-W, K1 + .15)], .5, 6)] for y in (TOP - .3, TOP)], marble)
SX, SZ = -8.75, 2.7
cut(slab, box((SX - 1.85, 13, SZ - 1.55), (SX + 1.85, 15, SZ + 1.55), marble), first='MANIFOLD')
veins = [[(-11.2, 10.2), (-10.1, 9.0), (-9.8, 7.9), (-8.3, 6.6), (-7.6, 5.0)], [(-9.0, 10.9), (-8.2, 9.3), (-6.9, 8.6), (-6.2, 7.2)], [(-11.3, 6.2), (-10.4, 5.5), (-9.9, 4.9)], [(-7.0, 1.0), (-6.5, -.2), (-6.1, -2.4)], [(-11.0, .6), (-10.9, -.1), (-11.3, -1.2)]]
alone('countertop', slab, [loft('tool', [[(x - r, TOP - .01, z), (x, TOP - .01, z + r), (x + r, TOP - .01, z), (x + r * .6, TOP + .004, z), (x, TOP + .004, z + r * .6), (x - r * .6, TOP + .004, z)] for (x, z), r in zip(v, (.02, .05, .035, .05, .015))], vein) for v in veins])
alone('kitchen_sink', basin(SX, SZ, 4.1, 3.5, TOP, 1.9, ceramic))
alone('kitchen_faucet', rod((-11.05, TOP - .02, 3.3), (-11.05, TOP + .12, 3.3), .36, handle_black, 24), rod((-11.05, TOP, 3.3), (-11.05, TOP + 1.3, 3.3), .22, handle_black, 24), tube('tool', [(-11.05, TOP + 1.2, 3.3), (-11.05, TOP + 3.3, 3.3), (-10.7, TOP + 4.15, 3.25), (-9.9, TOP + 4.3, 3.1), (-9.25, TOP + 3.9, 3.0), (-9.1, TOP + 3.0, 2.98)], .13, zinc, sides=14), tube('tool', [(-10.9, TOP + .8, 3.35), (-10.6, TOP + .9, 3.9), (-10.45, TOP + 1.05, 4.3)], .07, zinc, sides=10))
CZ = -2.3
burners = [(-10.05, CZ + .35, .72), (-7.95, CZ - .55, .92)]
alone('cooktop', loft('tool', [flat_ring(-8.95, CZ, 4.7 - k, 3.7 - k, .6, y) for y, k in ((TOP - .01, .1), (TOP + .12, 0), (TOP + .2, .15))], gloss), [[rod((x, TOP + .15, z), (x, TOP + .23, z), r, handle_black, 36), rod((x, TOP + .2, z), (x, TOP + .42, z), r * .48, zinc, 28), rod((x, TOP + .4, z), (x, TOP + .48, z), r * .38, steel, 28)] for x, z, r in burners])
alone('cooktop_grates', [[tube('tool', [(x + r * 1.2 * math.cos(a), TOP + .16, z + r * 1.2 * math.sin(a)), (x + r * 1.15 * math.cos(a), TOP + .6, z + r * 1.15 * math.sin(a)), (x + r * .35 * math.cos(a), TOP + .62, z + r * .35 * math.sin(a))], .05, handle_black, sides=8, bend=False) for a in np.radians(np.arange(0, 360, 72) + 20)] for x, z, r in burners])
alone('cooktop_knobs', [[rod((x, TOP + .18, CZ + 1.35), (x, TOP + .3, CZ + 1.35), .27, knob_red, 28), rod((x, TOP + .3, CZ + 1.35), (x, TOP + .52, CZ + 1.35), .22, handle_black, 28)] for x in (-8.0, -7.25)])
tiles = [box((-W + .03, TOP + .02 + 1.55 * j + .03, -5.05 + 1.44 * i + .03), (-W + .1, TOP + .02 + 1.55 * (j + 1) - .03, -5.05 + 1.44 * (i + 1) - .03), tile) for i in range(6) for j in range(3)]
tiles += [box((-W + .1 + 1.3 * i + .03, TOP + .02 + 1.55 * j + .03, K0 + .03), (-W + .1 + 1.3 * (i + 1) - .03, TOP + .02 + 1.55 * (j + 1) - .03, K0 + .1), tile) for i in range(4) for j in range(3)]
alone('kitchen_backsplash', box((-W - .02, TOP - .02, K0), (-W + .05, TOP + 4.75, 3.6), plastic), box((-W, TOP - .02, K0 - .02), (-6.1, TOP + 4.75, K0 + .05), plastic), tiles)
# the fridge: a white case, and a black door with a wooden panel
inner = FR[0] + .1, FR[1] - .1
alone('fridge', case((-11.2, FR[2] + .05, inner[0]), (KX - .02, FR[3] - .05, inner[1]), '+x', plastic, .35, (8.6, 10.6)), box((KX - .25, 12.55, inner[0]), (KX + .25, FR[3] - .05, inner[1]), handle_black), box((KX + .2, 12.7, inner[0] + .9), (KX + .32, 13.5, inner[1] - .9), gloss), box((-11.3, 7.2, 5.6), (-11.15, 13.0, 9.6), steel))
alone('fridge_door', box((KX + .02, FR[2] + .05, inner[0]), (KX + .3, 12.5, inner[1]), handle_black), box((KX + .28, FR[2] + .3, inner[0] + .28), (KX + .34, 12.25, inner[1] - .28), wood), box((KX + .28, 12.3, 7.3), (KX + .42, 12.5, 8.1), gloss))
alone('furnace', box((-9.0, FU[2] + .05, FU[0] + .1), (KX - .15, FU[3] - .05, FU[1] - .1), steel))
f = on('x', 1, KX)
alone('furnace_grille', [f((a, FU[2] - .1, 0), (b, FU[3] + .1, .2), handle_black) for a, b in ((FU[0] - .1, FU[0] + .2), (FU[1] - .2, FU[1] + .1))], [f((FU[0], a, 0), (FU[1], b, .2), handle_black) for a, b in ((FU[2] - .1, FU[2] + .15), (FU[3] - .15, FU[3] + .1))], [f((FU[0] + .1, y, -.1), (FU[1] - .1, y + .1, .15), handle_black) for y in np.linspace(FU[2] + .3, FU[3] - .4, 9)], f((FU[0], FU[2], -.17), (FU[1], FU[3], -.12), dark))

# over the counter: cabinet, microwave and range hood
HX, H0, MW = -7.7, 19.65, (-5.05, .75, 21.0, 26.0)
alone('kitchen_overhead', case((-W, H0, K0 + .02), (HX, CEILING - .02, K1 - .2), '+x'), box((-W, H0, .8), (HX, CEILING - .1, .95), wood), box((-W, MW[2] - .2, K0 + .1), (HX, MW[2] - .02, .85), wood), box((HX - .14, H0, K0 + .1), (HX, MW[2] - .1, .85), wood), box((HX - .14, H0, 5.6), (HX, CEILING - .1, 5.95), wood))
f = on('x', 1, HX)
alone('kitchen_overhead_door_rear', door(f, 1.0, 5.72, 19.8, 26.15), pull(f, 5.35, 21.4, 1.5))
alone('kitchen_overhead_door_front', door(f, 5.82, K1 - .32, 19.8, 26.15), pull(f, 6.2, 21.4, 1.5))
alone('microwave', box((-11.3, MW[2], MW[0] + .2), (HX + .02, MW[3] - .15, MW[1] - .1), handle_black), f((MW[0] + .05, MW[2], 0), (MW[1], MW[3] + .2, .1), handle_black), f((MW[0] + 1.6, MW[2] + .55, .08), (MW[1] - .45, MW[3] - .7, .2), gloss), f((MW[0] + .4, MW[2] + .55, .08), (MW[0] + 1.5, MW[3] - .7, .18), gloss),
      rod((HX + .15, 23.9, MW[0] + .95), (HX + .32, 23.9, MW[0] + .95), .35, steel, 28), [f((MW[0] + .6 + .25 * i, 21.9 + .25 * j, .16), (MW[0] + .75 + .25 * i, 22.03 + .25 * j, .2), lamp) for i in range(3) for j in range(4)], [f((MW[0] + .4, y, .08), (MW[1] - .4, y + .07, .13), dark) for y in (25.55, 25.75, 25.95)])
alone('range_hood', prism([(-W, H0 + .02), (HX + .1, H0 + .02), (HX + .45, H0 - .35), (HX + .45, H0 - .7), (-W, H0 - .7)], 'z', -5.0, .6, handle_black), box((-9.9, H0 - .75, -3.2), (-8.3, H0 - .68, -1.2), lamp))
alone('kitchen_switches', on('z', 1, K1 - .2)((-10.9, 21.0, 0), (-8.3, 22.2, .1), handle_black), [on('z', 1, K1 - .2)((x - w, 21.25, .08), (x + w, 21.95, .2), gloss) for x, w in ((-10.3, .22), (-9.7, .14), (-9.3, .14), (-8.75, .24))])

# the pantry: a tall cabinet with two open shelves
P0, P1, PX = -9.03, K0 - .02, -5.9
alone('pantry', case((-W, F, P0), (PX, CEILING - .02, P1), '+x', shelves=(9.4, 12.0, 14.5, 17.2, 19.9, 22.6)), box((PX - .14, F, P0), (PX, 9.5, P1), wood), [box((PX - .14, F, a), (PX, CEILING - .02, b), wood) for a, b in ((P0, P0 + .35), (P1 - .35, P1))])
f = on('x', 1, PX)
alone('pantry_door', door(f, P0 + .25, P1 - .2, 14.7, 26.0), pull(f, P1 - .6, 18.5, 1.6))

# ---- the bathroom: shower, toilet and sink
S0, S1, SHX = WALL_REAR + .56, -11.05, -5.6                  # the shower is 38 inches long
pan = [(0, 6.25), (0, 7.3), (.25, 7.3), (.45, 6.75)]
alone('shower_pan', loft('tool', [flat_ring((-W + SHX) / 2, (S0 + S1) / 2, SHX + W - 2 * k, S1 - S0 - 2 * k, .35, y) for k, y in pan], ceramic), rod((-8.6, 6.7, -18.4), (-8.6, 6.79, -18.4), .35, steel, 24))
alone('shower_walls', box((-W - .02, 7.2, S0), (-W + .12, 24.2, S1), ceramic), box((-W, 7.2, S0 - .03), (SHX - .1, 24.2, S0 + .12), ceramic), box((-W, 7.2, S1 - .12), (SHX - .1, 24.2, S1 + .02), ceramic), box((-W, F, S1), (SHX - .1, CEILING - .02, BATH[0] + .02), liner),
      prism([(-W, S0 + 3.6), (-W + .9, S0 + 4.1), (-W + .9, S0 + 5.5), (-W, S0 + 6.0)], 'y', 13.6, 13.85, ceramic))
alone('shower_faucet', box((-9.7, 11.0, S1 - .5), (-7.7, 11.6, S1 - .1), ceramic), [rod((x, 11.3, S1 - .45), (x, 11.3, S1 - .95), .3, glass, 12) for x in (-9.3, -8.1)], tube('tool', [(-8.7, 11.55, S1 - .3), (-8.5, 9.6, S1 - .7), (-7.9, 9.0, S1 - .7), (-7.5, 12, S1 - .5), (-7.9, 17, S1 - .35), (-8.5, 20.2, S1 - .5)], .07, zinc, sides=10), rod((-8.5, 20.0, S1 - .55), (-8.6, 21.0, S1 - .95), .16, ceramic, 16), rod((-8.6, 20.85, S1 - .8), (-8.55, 20.6, S1 - 1.25), .42, ceramic, 24), box((-8.75, 19.9, S1 - .6), (-8.3, 20.3, S1 - .1), ceramic))


def gather(y, k):
    """A ring of the gathered curtain at a height."""
    return [(SHX + .05 + (.42 + .13 * math.sin(9 * a)) * k * math.cos(a), y, S0 + 1.3 + (.95 + .2 * math.sin(9 * a + 1)) * k * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]


alone('shower_curtain', loft('tool', [gather(y, k) for y, k in ((7.6, 1.1), (10, .95), (12.5, .62), (13.2, .5), (14, .62), (18, 1.0), (23.9, 1.2))], curtain), rod((SHX + .05, 24.3, S0 - .02), (SHX + .05, 24.3, S1 + .05), .11, zinc, 16), [rod((SHX + .05, 23.85, z), (SHX + .05, 24.45, z), .05, zinc, 8) for z in np.linspace(S0 + .4, S0 + 2.2, 6)])
TX, TZ = .55, -13.6
oval = lambda y, a, b, dx=0: [(TX + dx + a * math.cos(q), y, TZ + b * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
alone('toilet', loft('tool', [oval(F, 1.55, 1.15, .6), oval(F + .25, 1.5, 1.1, .6), oval(7.6, 1.15, .85, .6), oval(8.8, 1.5, 1.2, .3), oval(9.9, 2.15, 1.7), oval(10.3, 2.25, 1.75)], ceramic), pad((TX + 1.4, 8.6, TZ - 1.6), (SIDE[0] - .02, 11.0, TZ + 1.6), ceramic, .5, .3), rod((TX + 1.5, 6.9, TZ - 1.0), (TX + 1.3, 6.8, TZ - 1.75), .17, ceramic, 16))
alone('toilet_seat', loft('tool', [oval(10.3, 2.3, 1.8), oval(10.5, 2.32, 1.82), oval(10.55, 2.25, 1.75), oval(10.75, 2.2, 1.7), oval(10.85, 1.9, 1.45)], ceramic), rod((TX + 2.0, 10.6, TZ - .9), (TX + 2.0, 10.6, TZ + .9), .16, ceramic, 16))
VX, V2 = -.1, -16.3                                          # the cabinet with the sink, in the corner
alone('bathroom_cabinet', case((VX, F, S0), (SIDE[0] - .01, 13.75, V2), '+y', wood_low), door(on('x', -1, VX), S0 + .25, V2 - .2, 6.8, 13.4, wood_low, .5), pull(on('x', -1, VX), V2 - .5, 9.6, .9))
top = box((VX - .15, 13.73, S0 - .02), (SIDE[0] - .01, 14.0, V2 + .15), marble)
cut(top, box((.35, 13, S0 + .75), (2.75, 15, V2 - .55), marble), first='MANIFOLD')
alone('bathroom_counter', top)
alone('bathroom_sink', basin(1.55, (S0 + V2) / 2 + .1, 2.9, 3.5, 14.0, 1.1, ceramic, .22, .4))
alone('bathroom_faucet', box((2.85, 13.98, (S0 + V2) / 2 - .7), (3.35, 14.2, (S0 + V2) / 2 + .9), ceramic), tube('tool', [(3.1, 14.1, (S0 + V2) / 2 + .1), (3.0, 14.75, (S0 + V2) / 2 + .1), (2.4, 14.9, (S0 + V2) / 2 + .1), (1.9, 14.65, (S0 + V2) / 2 + .1)], .14, ceramic, sides=12), [rod((3.1, 14.15, (S0 + V2) / 2 + d), (3.1, 14.55, (S0 + V2) / 2 + d), .22, glass, 12) for d in (-.5, .7)])
M0, M1 = -19.6, -15.2
alone('medicine_cabinet', box((2.65, 17.3, M0), (SIDE[0] + .01, 24.6, M1), wood_low), box((2.55, 18.5, M0 + .2), (2.66, 24.4, M1 - .2), plastic), box((2.52, 18.65, M0 + .35), (2.57, 24.25, M1 - .35), mirror), box((2.35, 17.25, M0), (2.7, 17.7, M1), wood_low))

# ---- under the lower bunk
alone('water_heater', box((7.9, 6.5, -19.3), (HALF - .02, 9.8, -16.2), alloy), rod((8.0, 8.9, -17.2), (7.55, 8.9, -17.2), .12, brass, 12), rod((8.0, 7.3, -17.2), (7.55, 7.3, -17.2), .12, brass, 12), [box((9.0, F, z - .15), (11.5, 6.55, z + .15), wood_low) for z in (-18.7, -16.8)])

# ---- on the walls and the ceiling
HOLES = (('bed', 1, (22.4, 29.3, 16.4, 20.8), .5), ('dinette', 1, (3.5, 13.2, 14.1, 20.2), .55), ('bunk', 1, (-12.6, -6.0, 13.3, 17.55), .5), ('kitchen', -1, (3.9, 9.6, 14.7, 18.9), .6))
blinds = []
for _, s, q, part in HOLES:
    low, n = q[3] - (q[3] - q[2]) * part, 9
    zig = [(s * (W - (.12 if i % 2 else .32)), y) for i, y in enumerate(np.linspace(q[3] + .15, low, 2 * n + 1))]
    blinds += [prism(zig + [(x + s * .05, y) for x, y in zig[::-1]], 'z', q[0] - .1, q[1] + .1, black), box((min(s * (W - .4), s * (W + .03)), q[3] + .1, q[0] - .2), (max(s * (W - .4), s * (W + .03)), q[3] + .35, q[1] + .2), black), box((min(s * (W - .34), s * (W - .1)), low - .15, q[0] - .1), (max(s * (W - .34), s * (W - .1)), low + .05, q[1] + .1), black)]
alone('window_blinds', blinds)
alone('ceiling_lights', [[rod((x, CEILING - .1, z), (x, CEILING + .01, z), .75, plastic, 36), loft('tool', [[(x + r * math.cos(a), y, z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)] for y, r in ((CEILING - .1, .66), (CEILING - .2, .6), (CEILING - .27, .35))], lamp)] for x, z in ((6, 24.5), (-4, 24.5), (3.5, 15), (-1.5, 11), (-2, -3.5), (-1.5, -14), (6, -6))])
alone('smoke_alarm', rod((-5.5, CEILING - .32, 21.0), (-5.5, CEILING + .01, 21.0), .62, plastic, 36))

left = [o.name for o in bpy.data.objects if o.name.startswith('tool')]
assert not left, left
finish(f'{OUT}/inside.glb', groups['inside'])
if '--pictures' in sys.argv:
    hide = [bpy.data.objects[n] for n in ('ceiling_lights', 'smoke_alarm')]
    for o in hide:
        bpy.data.objects.remove(o)
    m.picture(f'{OUT}/i_top.png', eye=(-34, 58, 46), look=(0, 10, 7), size=(1400, 950))
    m.picture(f'{OUT}/i_rear.png', eye=(-1.5, 22, 25), look=(0, 13, 0), size=(1300, 900))
    m.picture(f'{OUT}/i_front.png', eye=(-1, 22, -2), look=(1, 13, 25), size=(1300, 900))
    m.picture(f'{OUT}/i_bath.png', eye=(-20, 46, -38), look=(-1, 10, -13), size=(1300, 900))
