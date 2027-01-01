"""Builds the engine of the 2023 Ram 1500: the 5.7L HEMI with eTorque, and what its belts drive.
No scan yet: README.md says what is read off a drawing or a photo and what is an estimate.
Run from the repo's folder: python3 car-src/ram-1500-2023/engine.py OUT_FOLDER [--pictures]
It writes engine.glb, engine_front.glb, engine_wiring.glb and engine_inside.glb, and with --pictures a few pictures of them."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
S45 = math.sqrt(.5)
LONG = 5.3                                                   # length of the block
DECK, HEAD, COVER = 2.35, 3.5, 4.12                          # along a bank from the crank: where the head starts, where its cover starts and ends
CYL = [4.55 - 1.133 * i for i in range(4)]                   # z of the cylinders of a bank, front to rear
BACK = .24                                                   # the right bank sits this much further back

plastic = m.material('engine_plastic', (.03, .03, .032), 0, .55)
iron = m.material('iron', (.2, .2, .21), .6, .6)
belt_mat = m.material('belt', (.018, .018, .018), 0, .8)
orange = m.material('high_voltage', (.75, .2, .01), 0, .5)
hose = m.material('hose', (.025, .025, .027), 0, .7)


def bank(u, v):
    """A point of the left bank, looking at the engine from the front: u from the crank along the cylinders, v across them, outward and down."""
    return (u + v) * S45, (u - v) * S45


B = lambda u, v, z: V(*bank(u, v), z)
ALONG, OUTSIDE = V(S45, S45, 0), V(S45, -S45, 0)             # along the cylinders, and out of the exhaust side
part = lambda name, *a, twin=False: put(name, *a, twin=twin, level=True)


def twins(name, make):
    """A part of the left bank and its twin on the right one, which sits further back. `make` gets 0 for left and 1 for right."""
    for right in (0, 1):
        o = one(name, make(right))
        for v in o.data.vertices:
            v.co.y += BACK * right                           # Blender's y is the truck's -z
        if right:
            left, o.name = o, 'tool'
            o = both(left)[1]
            bpy.data.objects.remove(left)
        part(name + '_r' * right, o)


def slab(corners, mat):
    """A plate or block between two outlines of the same number of points."""
    return loft('tool', [[tuple(p) for p in r] for r in corners], mat)


def pad(u0, u1, v, z, hv, hz, mat, taper=1.0):
    """A block on a bank, standing along the cylinders."""
    return slab([[B(u, v + a * hv * w, z + b * hz * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for u, w in ((u0, 1), (u1, taper))], mat)


def turn(profile, c, mat, sides=56):
    """A ring turned around a line along the engine. profile: a closed outline of (radius, z)."""
    n = len(profile)
    P = [at(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False) for q, z in profile]
    return m.add('tool', P, [(i * n + j, i * n + (j + 1) % n, (i + 1) % sides * n + (j + 1) % n, (i + 1) % sides * n + j) for i in range(sides) for j in range(n)], mat)


def pulley(c, r, z0, z1, mat=steel, grooves=6, hub=.16):
    """A pulley that faces forward: a grooved rim, a dished web and a hub."""
    rim = [(r - .1, z0), (r, z0)]
    if grooves:
        w = (z1 - z0) / grooves
        for i in range(grooves):
            rim += [(r, z0 + w * i + w * .15), (r - .035, z0 + w * (i + .5)), (r, z0 + w * (i + 1) - w * .15)]
    rim += [(r, z1), (r - .1, z1)]
    zm = (z0 + z1) / 2
    return [turn(rim, c, mat), turn([(hub * .3, zm - .06), (r - .05, zm - .06), (r - .05, zm + .02), (hub * .3, zm + .02)], c, mat), rod((*c, z0), (*c, z1 - .02), hub, mat, 28)]


def cut_ring(wheel, c):
    """An idler: three small marks on its web, as on the pressed ones."""
    for q in np.radians((90, 210, 330)):
        cut(wheel[1], rod((c[0] + .225 * math.cos(q), c[1] + .225 * math.sin(q), 0), (c[0] + .225 * math.cos(q), c[1] + .225 * math.sin(q), 99), .04, steel, 14))
    return wheel


def windows(wheel, c, r0, r1, n, z):
    """Openings in the web of a pulley, as round slots between r0 and r1."""
    mid, half = (r0 + r1) / 2, (r1 - r0) / 2
    for q in np.radians(np.arange(n) * 360 / n + 90):
        cut(wheel[1], rod((c[0] + mid * math.cos(q), c[1] + mid * math.sin(q), z - 1), (c[0] + mid * math.cos(q), c[1] + mid * math.sin(q), z + 1), half, steel, 24))
    return wheel


def loop(pulleys, z0, z1, thick=.055):
    """A belt around pulleys (x, y, radius, 1 for counterclockwise as seen from the front or -1), in order."""
    n, line = len(pulleys), []
    legs = []
    for i in range(n):
        (ax, ay, ar, a), (bx, by, br, b) = pulleys[i], pulleys[(i + 1) % n]
        d = math.hypot(bx - ax, by - ay)
        legs.append(math.atan2(by - ay, bx - ax) + math.asin((a * ar - b * br) / d))
    for i, (x, y, r, s) in enumerate(pulleys):
        t0, t1 = legs[i - 1], legs[i]
        sweep_ = (t1 - t0) * s % (2 * math.pi)
        for t in np.linspace(0, sweep_, max(3, int(sweep_ / .12))):
            q = t0 + s * t - math.pi / 2 if s > 0 else t0 + s * t + math.pi / 2
            line.append((x + r * math.cos(q), y + r * math.sin(q), t0 + s * t))
    rings = []
    for x, y, t in line:
        nx, ny = math.sin(t) * thick, -math.cos(t) * thick       # outward for a belt that runs counterclockwise
        rings.append([(x, y, z0), (x + nx, y + ny, z0), (x + nx, y + ny, z1), (x, y, z1)])
    k = len(rings)
    return m.add('tool', [at(*p) for r in rings for p in r], [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % k * 4 + (j + 1) % 4, (i + 1) % k * 4 + j) for i in range(k) for j in range(4)], belt_mat)


# ================ engine
start('engine')
MOUNT = unseat((3.55, 5.8, -.185))                           # middle of the bolts that hold the engine to a mount
EAR = .68                                                    # half the distance between the two ears of a bracket
FEET = [(MOUNT[2] - .5, -.22), (MOUNT[2] - .5, .2), (MOUNT[2] + .62, -.22), (MOUNT[2] + .62, .2)]   # z and y of the bracket's bolts
MAINS = [5.0, 3.93, 2.82, 1.72, .62]                         # z of the main bearings
AC = V(2.2, 0)
AC_FIX = [(2.42, .7, 5.55), (2.42, -.7, 5.55), (2.35, .2, 4.62)]   # nuts at the front, bolt at the rear: they face out to the left
FILTER = V(-2.2, 0, 5.05)

# ---- block
side = [(1.35, -.62), (1.42, .35), bank(DECK, 1.0), bank(DECK, -1.0), (.62, 1.72)]
block = [prism(round_off(side + [(-a, b) for a, b in side[::-1]], .08), 'z', .1, LONG, iron), prism(circle(0, 0, 1.92, 64), 'z', 0, .22, iron)]
for s in (-1, 1):
    block += [rod((s * 1.36, .05, z), (s * 1.46, .05, z), .24, iron, 28) for z in CYL]
    block += [box((min(s * 1.3, s * 1.45), -.62, .1), (max(s * 1.3, s * 1.45), -.5, LONG), iron)]
    block += [rod((s * 1.3, y, z), (s * 1.5, y, z), .13, iron, 16) for z, y in FEET] + [rod((s * 1.3, -.43, z), (s * 1.48, -.43, z), .11, iron, 16) for z in MAINS]
    block += [box((min(s * 1.3, s * 1.74), -.64, z - .12), (max(s * 1.3, s * 1.74), -.44, z + .12), iron) for z in (.6, 1.15)]    # for the cover under the bell housing
    block += [rod((s * 1.3, .02, 2.45), (s * 1.5, .02, 2.45), .15, iron, 18), rod((s * 1.85, -.72, 0), (s * 1.85, -.72, .22), .2, iron, 20), rod((s * .95, 1.62, 0), (s * .95, 1.62, .22), .2, iron, 20), rod((s * 1.5, 1.2, 0), (s * 1.5, 1.2, .22), .2, iron, 20)]
block += [rod((1.3, y, z), (x - .5, y, z), .15, iron, 16) for x, y, z in AC_FIX]
block += [box((-2.5, .28, 4.78), (-1.3, .62, 5.28), iron), rod((FILTER[0], .28, FILTER[2]), (FILTER[0], .5, FILTER[2]), .36, iron, 32)]   # where the oil filter hangs
THROWS = [[(MAINS[i + 1] + .14, MAINS[i] - .14), math.radians(q)] for i, q in enumerate((45, 315, 135, 225))]   # z between two main bearings, and where each crank pin points
CAM = (0, 1.35)                                              # an estimate, like the length of the connecting rods
BORE, STROKE, ROD = .995, .909, 1.58             # bore and stroke are the manual's
cut(block[0], box((-1.0, -2, .25), (1.0, 0, LONG - .1), iron))                                # room for the crankshaft and its caps
for (a, b), _ in THROWS:
    cut(block[0], rod((0, 0, a), (0, 0, b), .98, iron, 48))
cut(block[0], rod((0, 0, .3), (0, 0, LONG + .1), .345, iron, 40))
cut(block[0], rod((*CAM, .3), (*CAM, LONG + .1), .33, iron, 40))
for right in (0, 1):
    for z in CYL:
        cut(block[0], rod(B(.8, 0, z - BACK * right) * V(1 - 2 * right, 1, 1), B(2.6, 0, z - BACK * right) * V(1 - 2 * right, 1, 1), BORE / 2 + .004, iron, 48))
for s in (-1, 1):                                            # ribs of the casting
    block += [box((min(s * 1.36, s * 1.44), -.5, (a + b) / 2 - .035), (max(s * 1.36, s * 1.44), .5, (a + b) / 2 + .035), iron) for a, b in zip(CYL, CYL[1:])]
    block += [box((min(s * 1.34, s * 1.42), -.3, .3), (max(s * 1.34, s * 1.42), -.24, LONG - .2), iron)]
part('engine_block', block)
part('main_cap_side_bolts', [bolt((s * 1.48, -.43, z), (s, 0, 0), .07, .3) for s in (-1, 1) for z in MAINS])


# ---- heads, their covers, coils and plugs
def head(right):
    o = [prism(round_off([bank(DECK, -1.0), bank(DECK, 1.0), bank(HEAD - .25, 1.0), bank(HEAD, .92), bank(HEAD, -.92), bank(HEAD - .25, -1.0)], .06), 'z', .15, LONG - .1, cast)]
    for z in CYL:                                            # wells for the plugs
        cut(o[0], pad(2.62, 3.7, 0, z, .15, .31, cast))
        for v in (-.43, .48):                                # pockets for the valve springs
            cut(o[0], rod(B(3.12, v + (.055 if v < 0 else -.055), z), B(3.7, v * 1.13, z), .185, cast, 28))
    return o + [prism(round_off([bank(DECK + .32, -1.14), bank(DECK + .32, -.9), bank(DECK + .95, -.9), bank(DECK + .95, -1.14)], .08), 'z', z - .32, z + .32, cast) for z in CYL]


C0, C1 = .16, LONG - .11                                     # ends of a cover
SCREWS = [C0 + (C1 - C0) * f for f in (.03, .29, .51, .72, .97)]


def head_cover(right):
    o = [prism(round_off([bank(HEAD, -.76), bank(HEAD, .76), bank(HEAD + .28, .76), bank(COVER, .5), bank(COVER, -.5), bank(HEAD + .28, -.76)], .16), 'z', C0 + .06, C1 - .06, black)]
    o += [prism([bank(HEAD, -.92), bank(HEAD, .92), bank(HEAD + .1, .92), bank(HEAD + .1, -.92)], 'z', C0, C1, black)]
    o += [rod(B(HEAD, s * .88, z), B(HEAD + .22, s * .88, z), .13, black, 18) for s in (-1, 1) for z in SCREWS]
    cut(o[0], prism([bank(HEAD - .1, -.7), bank(HEAD - .1, .7), bank(HEAD + .26, .7), bank(COVER - .06, .45), bank(COVER - .06, -.45), bank(HEAD + .26, -.7)], 'z', C0 + .12, C1 - .12, black))
    cut(o[1], prism([bank(HEAD - .2, -.7), bank(HEAD - .2, .7), bank(HEAD + .2, .7), bank(HEAD + .2, -.7)], 'z', C0 + .12, C1 - .12, black))
    top = [pad(COVER - .12, COVER + .06, 0, z, .36, .4, black, .95) for z in CYL]
    for z, q in zip(CYL, top):
        cut(o[0], pad(3.3, 4.6, 0, z, .14, .3, black))
        cut(q, pad(3.3, 4.6, 0, z, .14, .3, black))
    o += [pad(HEAD + .2, COVER + .035, 0, (a + b) / 2, .5, .03, black, .92) for a, b in zip(CYL, CYL[1:])] + [prism([bank(HEAD + .3, s * .62), bank(HEAD + .3, s * .68), bank(COVER - .05, s * .5), bank(COVER - .05, s * .44)], 'z', C0 + .2, C1 - .2, black) for s in (-1, 1)]
    return o + top + [pad(COVER - .35, COVER + .06, *q, .1, .1, black) for z in CYL for q in corners(z, right)]


def corners(z, right):
    """Where a coil's two screws are: at opposite corners, the other way around on the right bank."""
    s = -1 if right else 1
    return [(-.24, z - s * .43), (.24, z + s * .43)]


twins('cylinder_head', head)
twins('valve_cover', head_cover)
twins('valve_cover_bolts', lambda right: [bolt(B(HEAD + .22, s * .88, z), ALONG, .075, .4) for s in (-1, 1) for z in SCREWS])
twins('ignition_coils', lambda right: [[pad(COVER + .06, COVER + .24, 0, z, .3, .34, plastic), pad(COVER + .24, COVER + .34, 0, z, .24, .28, plastic, .9), pad(COVER + .1, COVER + .28, -.4, z, .12, .13, plastic),
                                         [pad(COVER + .06, COVER + .13, *q, .1, .1, plastic) for q in corners(z, right)], [rod(B(3.2, 0, z + d), B(COVER + .07, 0, z + d), .1, rubber, 16) for d in (-.16, .16)], plug(B(COVER + .19, -.48, z), -OUTSIDE, tuple(ALONG), .2, .13, .24)] for z in CYL])
twins('ignition_coil_bolts', lambda right: [bolt(B(COVER + .13, *q), ALONG, .055, .3) for z in CYL for q in corners(z, right)])
twins('spark_plugs', lambda right: [[rod(B(2.42, 0, z + d), B(2.6, 0, z + d), .055, steel, 12), tube('tool', [B(2.6, 0, z + d), B(2.72, 0, z + d)], .09, zinc, sides=6), rod(B(2.72, 0, z + d), B(3.22, 0, z + d), .05, m.material('ceramic', (.85, .85, .82), 0, .3), 14)] for z in CYL for d in (-.16, .16)])

# ---- oil pan: shallow over the front axle, deep behind it
rail = [(1.4, .12), (1.4, LONG - .1), (1.12, LONG + .32), (-1.12, LONG + .32), (-1.4, LONG - .1), (-1.4, .12)]
SUMP = ((-.7, 1.0, .3, 2.05), (-1.3, .95, .34, 1.9), (-1.72, .86, .42, 1.75), (-1.8, .78, .52, 1.64))
tray = lambda *rows, g=0: loft('tool', [[(x * w, y, .3 + g + (z - .12) * (.9 - g / 2.6)) for x, z in rail] for y, w in rows], black)
deep = lambda rows, g=0: loft('tool', [[(a * (w - g), y, z) for a, z in ((1.12, lo + g), (1.12, hi - g), (-1.12, hi - g), (-1.12, lo + g))] for y, w, lo, hi in rows], black)
pan = [prism(rail, 'y', -.7, -.62, black), tray((-.68, .8), (-.86, .74)), deep(SUMP)]
for q in pan:                                                # hollow, open to the crankshaft
    cut(q, tray((-.5, .8), (-.82, .7), g=.04))
    cut(q, deep([(y + (.04 if i == 3 else 0), w, lo, hi) for i, (y, w, lo, hi) in enumerate(((-.6, *SUMP[0][1:]),) + SUMP[1:])], .04))
part('oil_pan', pan,
     tube('tool', [(-.4, -.84, 1.9), (-.4, -.88, 3.2), (-.35, -.84, 4.7)], .16, black), [box((x - .02, -1.83, .6), (x + .02, -1.7, 1.6), black) for x in (-.4, -.15, .1, .35, .6)], [box((-.98, -.9, z - .02), (.98, -.82, z + .02), black) for z in (2.5, 3.0, 3.5, 4.0, 4.5)])
PL, PR = [.01, .15, .28, .40, .53, .66, .78, .91], [.01, .13, .24, .37, .49, .61, .76, .91]
pz = lambda f: .22 + f * (LONG - .05)
part('oil_pan_bolts', [bolt((1.28, -.7, pz(f)), (0, -1, 0), .065, .2) for f in PL], [bolt((-1.28, -.7, pz(f)), (0, -1, 0), .065, .2) for f in PR], [bolt((s * .53, -.7, .2), (0, -1, 0), .065, .2) for s in (-1, 1)],
     [bolt((x, -.7, LONG + .22), (0, -1, 0), .065, .2) for x in (-.82, 0, .82)])
part('oil_drain_plug', bolt((-.62, -1.8, .78), (0, -1, 0), .12, .25))

# ---- oil filter, cooler and sensors on the right, at the front
f = lambda y: V(FILTER[0], y, FILTER[2])
part('oil_cooler', rod(f(.02), f(.28), .41, cast, 40), rod(f(-.03), f(.02), .36, cast, 40), tube('tool', [f(.16) + V(-.3, 0, -.2), f(.16) + V(-.45, 0, -.45), f(.16) + V(-.45, .1, -.75)], .08, steel), tube('tool', [f(.16) + V(-.1, 0, .3), f(.16) + V(-.1, .02, .44), f(.16) + V(-.05, .2, .5)], .08, steel))
part('oil_filter', tube('tool', [f(-.03), f(-.08), f(-.72), f(-.8)], [.36, .38, .38, .33], m.material('filter', (.85, .5, .05), .1, .4), sides=40, bend=False), tube('tool', [f(-.8), f(-.95)], [.33, .3], m.material('filter', (.85, .5, .05), .1, .4), sides=14))
part('oil_temperature_sensor', tube('tool', [(-2.5, .45, 5.0), (-2.62, .45, 5.0)], .12, zinc, sides=6), rod((-2.62, .45, 5.0), (-2.72, .45, 5.0), .08, plastic), plug((-2.7, .45, 5.0), (-1, 0, 0), w=.15, h=.15), rod((-2.3, .45, 5.0), (-2.5, .45, 5.0), .07, zinc))
part('oil_pressure_sensor', tube('tool', [(-1.75, .5, 5.28), (-1.75, .5, 5.4)], .12, zinc, sides=6), rod((-1.75, .5, 5.4), (-1.75, .5, 5.5), .09, plastic), plug((-1.75, .5, 5.48), (0, 0, 1), w=.15, h=.15, length=.2), rod((-1.75, .5, 5.1), (-1.75, .5, 5.28), .07, zinc))

# ---- knock and crankshaft sensors
part('knock_sensor', tube('tool', [(1.5, .02, 2.45), (1.72, .02, 2.45)], .16, plastic, sides=28), tube('tool', [(1.62, -.08, 2.45), (1.62, -.24, 2.42)], .08, plastic), plug((1.62, -.2, 2.43), (0, -1, -.1), (1, 0, 0), .14, .12, .2), twin=True)
part('knock_sensor_bolt', bolt((1.72, .02, 2.45), (1, 0, 0), .075, .4), twin=True)
part('crankshaft_sensor', box((-1.62, -.3, .32), (-1.4, -.02, .56), plastic), box((-1.56, -.44, .36), (-1.4, -.26, .52), plastic), plug((-1.62, -.12, .44), (-1, 0, 0), w=.15, h=.13, length=.2))
part('crankshaft_sensor_bolt', bolt((-1.56, -.37, .44), (-1, 0, 0), .05, .22))

# ---- exhaust manifolds, with the outlet where the converters are bolted on
OUTLET = unseat((2.86, 6.02, -3.29))
F0, F1 = LONG - .28, .3                                      # front and rear end of the flange
fz = lambda f: F0 + (F1 - F0) * f
UPPER, LOWER = [fz(f) for f in (.05, .32, .58, .85, .97)], [fz(f) for f in (.05, .17, .44, .70, .86)]
UU, UL = HEAD - .22, DECK + .23                              # height of the two rows of bolts


def manifold(right):
    e = OUTLET + V(0, 0, BACK * right)
    o = [prism([bank(UL - .13, 1.0), bank(UL - .13, 1.1), bank(UU + .13, 1.1), bank(UU + .13, 1.0)], 'z', F1, F0, rust)]
    o += [tube('tool', [B(2.95, 1.44, LONG - .72), B(2.95, 1.5, 3.4), B(2.95, 1.52, 2.0), B(2.85, 1.6, 1.15), e + V(.12, .52, .36), e], (.17, .22, .25, .28, .3, .31), rust, sides=24)]
    return o + [tube('tool', [B(2.95, 1.0, z), B(2.95, 1.2, z - .05), B(2.95, 1.46, z - .14)], .2, rust, sides=20) for z in CYL]


def manifold_bolts(right):
    studs = {(UU, UPPER[0]), (UU, UPPER[4]), (UL, LOWER[1]), (UL, LOWER[4])}
    return [bolt(B(u, 1.1, z), OUTSIDE, .075, .4) + ([rod(B(u, 1.1, z), B(u, 1.5, z), .045, zinc, 12)] if (u, z) in studs else []) for u, row in ((UU, UPPER), (UL, LOWER)) for z in row]


def manifold_shield(right):
    """A bent sheet over the middle of the manifold with a foot on each of its four studs."""
    line = [(3.36, 1.3), (3.36, 1.62), (3.22, 1.84), (2.68, 1.84), (2.54, 1.62), (2.54, 1.3)]
    sheet = [slab([[B(a[0], a[1], z), B(b[0], b[1], z), B(b[0] * .985 + .044, b[1] - .035, z), B(a[0] * .985 + .044, a[1] - .035, z)] for z in (1.6, 4.4)], steel) for a, b in zip(line, line[1:])]
    feet = [(UU, UPPER[0], 3.36, 4.4), (UU, UPPER[4], 3.36, 1.6), (UL, LOWER[1], 2.54, 4.4), (UL, LOWER[4], 2.54, 1.6)]
    for u, z, e, near in feet:
        lo, hi = min(u, e) - .1, max(u, e) + .1
        z0, z1 = min(z - .11, near), max(z + .11, near)
        sheet.append(slab([[B(lo, v, z0), B(hi, v, z0), B(hi, v, z1), B(lo, v, z1)] for v in (1.27, 1.31)], steel))
    return sheet


twins('exhaust_manifold', manifold)
twins('exhaust_manifold_head_bolts', manifold_bolts)
twins('exhaust_manifold_shield', manifold_shield)
twins('exhaust_manifold_shield_nuts', lambda right: [nut(B(u, 1.31, z), OUTSIDE, .06, .1, .05) for u, z in ([(UU, UPPER[0])] if right else []) + [(UU, UPPER[4]), (UL, LOWER[1]), (UL, LOWER[4])]])

# ---- dipstick, on the left
top = B(UU, 1.36, UPPER[0])
part('dipstick', tube('tool', [(1.35, -.3, 2.12), (1.62, -.28, 2.14), (2.6, -.05, 2.3), (3.45, .45, 2.75), (3.72, 1.2, 3.3), (3.62, 2.3, 3.95), (3.25, 3.4, 4.5), (3.0, 4.0, 4.75)], .055, steel, sides=12), rod((3.0, 4.0, 4.75), (2.93, 4.16, 4.82), .08, plastic),
     slab([[V(*p) for p in ((2.72, 4.14, 4.8), (3.14, 4.14, 4.8), (3.14, 4.14, 4.86), (2.72, 4.14, 4.86))], [V(*p) for p in ((2.7, 4.3, 4.86), (3.1, 4.3, 4.86), (3.1, 4.3, 4.92), (2.7, 4.3, 4.92))]], m.material('handle', (.85, .6, .02), 0, .5)),
     tube('tool', [top, top + V(.35, .2, -.35), (3.64, 1.9, 3.72)], .05, steel, sides=8, bend=False), slab([[B(UU + a * .12, v, UPPER[0] + b * .12) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v in (1.31, 1.36)], steel),
     box((1.44, -.26, 2.1), (1.49, -.14, 2.74), steel), rod((1.3, -.2, 2.66), (1.44, -.2, 2.66), .1, steel, 16))
part('dipstick_bolt', bolt((1.49, -.2, 2.66), (1, 0, 0), .055, .3))
part('dipstick_nut', nut(top, OUTSIDE, .06, .1, .05))

# ---- intake manifold
RAIL_Y = 3.24
FIX = [(1, 1.2), (1, 3.4), (-1, 2.08), (-1, 4.18)]            # side and z of the rails' bolts
runners, feet = [], []
for s in (-1, 1):
    for z in CYL:
        q = z - BACK * (s < 0)
        runners.append(tube('tool', [(s * a, b, c) for a, b, c in (B(2.97, -1.12, q), B(3.2, -1.45, q), V(.82, 3.4, q * .93 + .2), V(.55, 3.85, q * .93 + .2))], (.27, .27, .3, .3), plastic, sides=20))
    runners.append(prism([(s * a, b) for a, b in (bank(3.42, -1.14), bank(3.42, -1.36), bank(2.62, -1.36), bank(2.62, -1.14))], 'z', .45 - BACK * (s < 0), 5.0 - BACK * (s < 0), plastic))
MZ = [.62, 1.72, 2.85, 3.98, 4.88]                           # z of its bolts on the left, front bolt last
plenum = loft('tool', [[(x * w, 3.7 + (y - 3.7) * w, z) for x, y in round_off([(-1.15, 3.2), (1.15, 3.2), (1.35, 3.75), (1.0, 4.32), (-1.0, 4.32), (-1.35, 3.75)], .25)] for z, w in ((.72, .85), (.9, 1), (4.1, 1), (4.3, .88))], plastic)
ribs = [loft('tool', [[(x * 1.03, 3.7 + (y - 3.7) * 1.06, q) for x, y in round_off([(-1.15, 3.2), (1.15, 3.2), (1.35, 3.75), (1.0, 4.32), (-1.0, 4.32), (-1.35, 3.75)], .25)] for q in (z - .13, z + .13)], plastic) for z in np.linspace(1.15, 3.85, 8)]
TB = V(-.45, 4.42, 5.4)                                      # middle of the throttle's bore, on the manifold's neck
neck = [tube('tool', [(-.4, 3.82, 4.0), (-.42, 3.82, 4.75), (-.45, 3.98, 5.32), TB], (.48, .47, .47, .47), plastic, sides=28), prism([(TB[0] + a * .56, TB[2] + b * .56) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'y', TB[1] - .1, TB[1], plastic)]
POSTS = [V(-1.32, 4.72, 3.3), V(1.42, 4.72, 4.18)]           # what the engine cover is bolted to
stand = [tube('tool', [p * V(.7, 0, 1) + V(0, 3.9, -.12), p * V(1, 0, 1) + V(0, 4.25, 0), p], .1, plastic, sides=14, bend=False) for p in POSTS]
pegs = [rod((x, 4.2, 1.0), (x, 4.62, 1.0), .13, rubber) for x in (-.32, .4)]
part('intake_manifold', runners, plenum, ribs, neck, stand, pegs, [rod((s * 1.4, 3.05, z), (s * 1.6, 3.05, z), .08, plastic, 12) for s, z in FIX], [rod((s * 1.5, 3.1, z - BACK * (s < 0)), (s * 1.5, 3.36, z - BACK * (s < 0)), .1, plastic, 16) for s in (-1, 1) for z in MZ], box((-.6, 4.32, 5.9), (-.4, 4.42, 6.22), plastic))
part('intake_manifold_bolts', [bolt((s * 1.5, 3.36, z - BACK * (s < 0)), (0, 1, 0), .06, .7) for s in (-1, 1) for z in MZ])

# ---- fuel rails and injectors
rails = [box((min(s * 1.61, s * 1.79), RAIL_Y + .05, .55 - BACK * (s < 0)), (max(s * 1.61, s * 1.79), RAIL_Y + .22, 4.95 - BACK * (s < 0)), steel) for s in (-1, 1)]
rails += [tube('tool', [(-1.7, 3.42, 2.95), (-1.55, 3.85, 2.9), (-1.0, 4.5, 2.8), (0, 4.56, 2.7), (1.0, 4.5, 2.62), (1.55, 3.85, 2.5), (1.7, 3.42, 2.4)], .055, steel, sides=12), tube('tool', [(1.79, 3.38, 1.6), (1.98, 3.52, 1.45)], .06, steel, sides=12)]
rails += [box((min(s * 1.42, s * 1.65), 3.12, z - .1), (max(s * 1.42, s * 1.65), RAIL_Y + .1, z + .1), steel) for s, z in FIX]
part('fuel_rail', rails)
part('fuel_rail_bolts', [bolt((s * 1.52, RAIL_Y + .1, z), (0, 1, 0), .055, .35) for s, z in FIX], rod((-1.52, RAIL_Y + .1, 4.18), (-1.52, RAIL_Y + .32, 4.18), .035, zinc, 12))
part('fuel_injectors', [[rod((s * 1.7, RAIL_Y + .08, z), (s * 1.55, 3.0, z), .075, plastic, 16), rod((s * 1.58, 3.05, z), (s * 1.42, 2.8, z), .055, steel, 14), box((min(s * 1.6, s * 1.77), 3.08, z - .07), (max(s * 1.6, s * 1.77), 3.22, z + .07), plastic), plug((s * 1.685, 3.15, z + .06), (0, 0, 1), w=.11, h=.1, length=.17)]
                        for s in (-1, 1) for z in [c - BACK * (s < 0) for c in CYL]])

# ---- throttle body, what is on the back of the manifold, oil filler, engine cover
b = TB
part('throttle_body', [prism([(b[0] + a * .56, b[2] + c * .56) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'y', b[1], b[1] + .1, cast)], cut(rod(b, b + V(0, .5, 0), .52, cast, 40), rod(b + V(0, .1, 0), b + V(0, .7, 0), .44, dark, 40)),
     rod(b + V(0, .14, 0), b + V(0, .17, 0), .445, steel, 36), rod(b + V(-.5, .28, 0), b + V(.6, .28, 0), .08, cast), box(b + V(-.95, .02, -.45), b + V(-.5, .5, .5), plastic), rod(b + V(-.72, .22, .1), b + V(-.72, .22, .95), .2, plastic, 24), plug(b + V(-.92, .3, -.15), (-1, 0, 0), w=.26, h=.15))
part('throttle_body_bolts', [bolt(b + V(s * .49, .1, c * .49), (0, 1, 0), .055, .4) for s in (-1, 1) for c in (-1, 1)])
part('intake_valve_actuator', prism(round_off([(-.55, 3.45), (.55, 3.45), (.55, 4.0), (-.55, 4.0)], .12), 'z', .5, .76, plastic), [rod((x, y, .62), (x, y, .76), .11, plastic) for x, y in ((0, 4.08), (-.62, 3.45), (.62, 3.45))], box((-.12, 3.2, .52), (.12, 3.46, .68), plastic))
part('intake_valve_actuator_bolts', [bolt((x, y, .62), (0, 0, -1), .05, .3) for x, y in ((0, 4.08), (-.62, 3.45), (.62, 3.45))])
part('pcv_valve', rod((-1.0, 4.18, 1.55), (-1.0, 4.44, 1.55), .24, plastic, 32), box((-1.2, 4.44, 1.5), (-.8, 4.5, 1.6), plastic), tube('tool', [(-1.1, 4.3, 1.55), (-1.45, 4.3, 1.58), (-1.85, 4.1, 1.75), (-1.97, 3.76, 2.2), (-1.92, 3.74, 3.6), (-1.35, 3.8, 4.6), (-.88, 3.85, 5.0)], .08, hose, sides=12))
part('map_sensor', box((-1.05, 4.2, .98), (-.72, 4.36, 1.22), plastic), plug((-1.05, 4.28, 1.1), (-1, 0, 0), w=.15, h=.12, length=.2))
CAP = V(1.8, 4.3, 3.62)
part('oil_filler', box((1.52, 3.62, 3.25), (2.3, 4.3, 3.98), plastic), slab([[V(1.72, 3.7, 3.35), V(2.28, 3.7, 3.35), V(2.28, 3.7, 3.9), V(1.72, 3.7, 3.9)], [V(2.02, 3.2, 3.35), V(2.4, 3.3, 3.35), V(2.4, 3.3, 3.9), V(2.02, 3.2, 3.9)]], plastic), rod(CAP - V(0, .05, 0), CAP + V(0, .16, 0), .22, plastic, 32),
     tube('tool', [(1.6, 4.1, 3.3), (1.3, 4.46, 3.35), (.6, 4.51, 4.1), (.12, 4.51, 4.62), (-.05, 5.15, 4.75), (-.4, 5.62, 5.0)], .1, hose, sides=14))
part('oil_filler_cap', rod(CAP + V(0, .16, 0), CAP + V(0, .3, 0), .27, plastic, 36), box(CAP + V(-.25, .3, -.05), CAP + V(.25, .5, .05), plastic))
wide = lambda z: 1.88 + .3 * max(0, (z - 2.4) / 1.9)
outline = round_off([(-wide(.75), .75), (wide(.75), .75), (wide(2.4), 2.4), (wide(4.4), 3.9), (wide(4.4), 4.42), (-wide(4.4), 4.42), (-wide(4.4), 3.9), (-wide(2.4), 2.4)], .3)
lid = loft('tool', [[(x * w, y, 2.6 + (z - 2.6) * w) for x, z in outline] for y, w in ((4.6, 1), (4.92, .98), (5.02, .9))], plastic)
cut(lid, prism([(x * .93, 2.6 + (z - 2.6) * .93) for x, z in outline], 'y', 4.4, 4.72, plastic))
for p in POSTS:
    cut(lid, rod(p + V(0, .06, 0), p + V(0, .8, 0), .2, plastic, 28))
cut(lid, rod(CAP - V(0, .2, 0), CAP + V(0, 1.2, 0), .34, plastic, 32))
part('engine_cover', lid, prism([(x, z) for x, z in round_off([(-1.0, 3.72), (1.0, 3.72), (1.0, 4.16), (-1.0, 4.16)], .08)], 'y', 5.0, 5.03, plastic), word('HEMI', lambda u, v: (u, 3.94 - v), .3, .28, .06, 'y', 5.0, 5.055, .35, cast), [box((-1.1, 5.0, z), (1.1, 5.06, z + .09), plastic) for z in np.linspace(1.1, 3.5, 6)], [rod((x, 4.6, 1.0), (x, 4.76, 1.0), .16, plastic) for x in (-.32, .4)])
part('engine_cover_bolts', [bolt(p + V(0, .06, 0), (0, 1, 0), .07, .35) for p in POSTS])

# ---- brackets for the engine mounts
def bracket(z):
    """An ear from the block out to the mount."""
    y = MOUNT[1]
    return prism([(1.5, -.24), (1.5, .26), (1.75, .26), (3.3, y + .22), (3.95, y + .2), (3.95, y - .1), (3.5, y - .14), (3.1, y - .16)], 'z', z - .04, z + .04, black)


M2 = MOUNT[2]
part('engine_bracket', prism(round_off([(M2 - EAR - .04, -.34), (M2 + .78, -.34), (M2 + .78, .32), (M2 - EAR - .04, .32)], .1), 'x', 1.5, 1.57, black), bracket(M2 - EAR), bracket(M2 + EAR), box((1.5, .18, M2 - EAR), (1.95, .25, M2 + EAR), black), twin=True)
part('engine_bracket_bolts', [bolt((1.57, y, z), (1, 0, 0), .085, .5) for z, y in FEET], twin=True)
for s, name in ((1, 'engine_mount_bolts_left'), (-1, 'engine_mount_bolts_right')):    # on the left the heads face forward, on the right backward
    part(name, [through((s * (MOUNT[0] + d), MOUNT[1] + e, M2), EAR + .04, (0, 0, -s), .1) for d, e in ((-.2, -.02), (.2, .04))])

# ---- starter, on the left at the back
ST = V(1.9, -.12, 0)
part('starter', rod(ST + V(0, 0, .22), ST + V(0, 0, .5), .36, cast, 32), rod(ST + V(0, 0, .5), ST + V(0, 0, 1.75), .33, steel, 36), rod(ST + V(0, 0, 1.75), ST + V(0, 0, 1.92), .28, cast, 32), rod(ST + V(-.02, .46, .4), ST + V(-.02, .46, 1.3), .18, steel, 28), rod(ST + V(-.02, .46, 1.3), ST + V(-.02, .46, 1.42), .15, plastic, 24),
     box(ST + V(-.2, .1, .22), ST + V(.18, .6, .42), cast), box(ST + V(-.35, -.42, .02), ST + V(.35, .5, .24), cast), rod(ST + V(-.02, .46, 1.42), ST + V(-.02, .46, 1.55), .05, zinc))
part('starter_bolts', [bolt((x, y, -.24), (0, 0, -1), .1, .6) for x, y in ((1.9, .3), (2.05, -.46))])
part('starter_shield', prism([(ST[0] + a, b) for a, b in ((.1, .68), (.28, .68), (.38, .3), (.38, -.38), (.34, -.38), (.34, .28), (.25, .64), (.1, .64))], 'z', .45, 1.4, steel), box((2.0, .17, .55), (2.24, .31, .69), steel), box((2.1, -.17, .61), (2.24, -.03, .75), steel))
part('starter_shield_bolts', [bolt((ST[0] + .38, y, z), (1, 0, 0), .05, .2) for y, z in ((.24, .62), (-.1, .68))])

# ================ front of the engine
start('engine_front')
Z = LONG + .4                                                # front face of the timing cover
CRANK, PUMP, ARM, AC, SPRING, MGU = (0, 0), (-.1, 1.92), (1.1, 1.03), (2.2, 0), (2.25, 3.0), (1.45, 4.35)
RC, RP, RT, RA, RS, RM = .94, .68, .35, .7, .37, .28
PIVOT, BASE_S = V(2.05, 1.13), V(2.25, 1.9)
REAR, FRONT = (Z + .42, Z + .68), (Z + .72, Z + .94)         # the two belts: z of each
M10, M8 = [(.5, 3.68), (2.34, 3.5)], [(1.12, 3.12), (1.7, 2.93)]
PUMP_BOLTS = [(-.95, 3.0), (-.1, 2.98), (.45, 2.75), (.85, 2.4), (1.25, 2.14), (.62, 1.36), (-.1, 1.22), (-1.22, .68), (-1.1, 1.42), (-1.2, 2.15)]
PUMP_STUDS = [(-1.55, 1.8), (-.5, 2.75)]
COVER_BOLTS = [(-1.28, -.42), (1.3, -.42), (1.36, .5), (1.95, 1.5)]
SLIDE = (1.43, 2.8)                                          # its head sits in a pocket, behind the motor generator's foot

cover = prism([(-1.42, -.62), (1.45, -.62), (1.5, .32), (2.2, .82), (2.62, 1.6), (2.66, 2.4), (2.6, 3.68), (2.1, 3.68), (1.92, 3.5), (.95, 3.5), (.78, 3.88), (.28, 3.88), (.2, 3.16), (-1.05, 3.18), (-1.84, 2.66), (-1.88, 1.95), (-1.7, 1.6), (-1.42, 1.3), (-1.4, .5)], 'z', LONG, Z, cast)
cut(cover, rod((1.3, .7, 5.55), (2.7, .7, 5.55), .18, cast, 24))   # room for the compressor's upper boss
cut(cover, rod((*SLIDE, Z - .05), (*SLIDE, Z + .2), .14, cast, 24))
cut(cover, prism(round_off([(-.72, -.45), (.72, -.45), (.85, 1.3), (.72, 2.08), (-.72, 2.08), (-.85, 1.3)], .15), 'z', LONG - .1, LONG + .33, cast))   # room for the timing chain
part('timing_cover', cover, rod((0, 0, LONG + .33), (0, 0, Z + .1), .42, cast, 40), [rod((x, y, LONG), (x, y, Z + .04), .15, cast) for x, y in COVER_BOLTS + M10 + M8], box((-1.4, -.62, LONG - .02), (1.4, -.5, LONG + .36), cast), box((2.2, .9, Z - .02), (2.3, 3.4, Z + .1), cast), box((1.62, 3.47, 4.56), (1.94, 3.72, LONG + .05), cast))
part('timing_cover_bolts', [bolt((x, y, Z + .04), (0, 0, 1), .08, .6) for x, y in COVER_BOLTS])
part('timing_cover_slide_bolt', bolt((*SLIDE, Z - .05), (0, 0, 1), .08, .68))
part('camshaft_sensor', rod((-1.68, 2.42, Z - .1), (-1.68, 2.42, Z + .1), .1, plastic), box((-1.84, 2.36, Z), (-1.6, 2.52, Z + .2), plastic), plug((-1.82, 2.44, Z + .1), (-1, 0, 0), w=.14, h=.12, length=.18), box((-1.79, 2.12, Z), (-1.63, 2.4, Z + .05), plastic))
part('camshaft_sensor_bolt', bolt((-1.71, 2.2, Z + .05), (0, 0, 1), .05, .3))

# ---- crank pulley
damper = pulley(CRANK, RC, REAR[0] - .04, FRONT[1] + .02, steel, 0, .3)
damper += [turn([(RC - .02, a), (RC, a)] + [q for i in range(n) for q in ((RC, a + w * (i + .15)), (RC - .035, a + w * (i + .5)), (RC, a + w * (i + .85)))] + [(RC, b_), (RC - .02, b_)], CRANK, black) for (a, b_), n in ((REAR, 7), (FRONT, 6)) for w in [(b_ - a) / n]]
for k in range(3):
    cut(damper[1], prism([(.56 * math.cos(q) * w, .56 * math.sin(q) * w) for w, d in ((.78, 1), (1.24, -1)) for q in np.radians(120 * k + 90 + d * np.linspace(-32, 32, 9))], 'z', Z, Z + 2))
part('crank_pulley', damper, rod((0, 0, Z + .02), (0, 0, REAR[0]), .3, steel, 32))
part('crank_pulley_bolt', bolt((0, 0, FRONT[1]), (0, 0, 1), .15, .8), rod((0, 0, FRONT[1]), (0, 0, FRONT[1] + .04), .24, zinc, 28))

# ---- water pump
hull = [(-1.1, 3.14), (-.05, 3.14), (.55, 2.9), (1.0, 2.52), (1.42, 2.2), (1.3, 1.98), (.82, 1.36), (.6, 1.18), (-.1, 1.06), (-.7, 1.06), (-1.12, .52), (-1.38, .62), (-1.3, 1.3), (-1.7, 1.68), (-1.7, 1.92), (-1.36, 2.2), (-1.25, 2.6)]
part('water_pump', prism(hull, 'z', Z, Z + .2, cast), [slab([[V(PUMP[0] + math.cos(q) * r_ + math.sin(q) * k, PUMP[1] + math.sin(q) * r_ - math.cos(q) * k, z) for r_, k in ((.4, -.03), (.4, .03), (.75, .03), (.75, -.03))] for z in (Z + .15, Z + .3)], cast) for q in np.radians((20, 75, 130, 250, 305))], [rod((x, y, Z), (x, y, Z + .28), .14, cast) for x, y in PUMP_BOLTS + PUMP_STUDS], rod((*PUMP, Z + .18), (*PUMP, Z + .5), .45, cast, 36), rod((*PUMP, Z + .5), (*PUMP, FRONT[0] + .05), .16, steel),
     tube('tool', [(.0, 1.7, Z + .2), (.3, 2.05, Z + .2), (.5, 2.3, Z + .2)], (.3, .28, .2), cast), tube('tool', [(-.5, 1.6, Z + .3), (-1.0, .98, Z + .5), (-2.0, -.02, Z + .55)], (.34, .3, .29), cast, sides=24),
     tube('tool', [(-.55, 2.2, Z + .2), (-.95, 2.45, Z + .32), (-1.22, 2.66, Z + .42)], (.3, .3, .3), cast, sides=24), [tube('tool', [(-1.1, y, Z + .16), (-1.5, y + .1, Z + .3), (-1.95, y + .14, Z + .3)], .1, steel, sides=14) for y in (1.62, 2.02)])
part('water_pump_pulley', windows(pulley(PUMP, RP, *FRONT, steel, 6, .2), PUMP, .3, .54, 5, FRONT[0]))
part('water_pump_bolts', [bolt((x, y, Z + .28), (0, 0, 1), .08, .34) for x, y in PUMP_BOLTS])
part('water_pump_studs', [[bolt((x, y, Z + .28), (0, 0, 1), .08, .7), rod((x, y, Z + .3), (x, y, Z + .66), .045, zinc, 12)] for x, y in PUMP_STUDS])
T, N = V(-1.22, 2.66, Z + .42), V(-.8, .5, .2)
N = N / np.linalg.norm(N)
SIDE = np.cross(N, V(0, 0, 1))
SIDE = SIDE / np.linalg.norm(SIDE)
UPW = np.cross(SIDE, N)
foot = lambda p, r, h, mat: slab([[p + SIDE * a * r + UPW * b_ * r + N * k for a, b_ in ((-1.2, -.5), (-.5, -1.2), (.5, -1), (1.2, .5), (.5, 1.2), (-.5, 1))] for k in (0, h)], mat)
part('thermostat_housing', foot(T, .34, .1, cast), tube('tool', [T, T + N * .3, T + N * .75], (.31, .27, .27), cast, sides=28), rod(T + N * .42, T + N * .42 + V(-.2, -.42, .02), .08, cast, 14))
part('thermostat_housing_bolts', [bolt(T + N * .1 + (SIDE * .85 + UPW * .85) * .34 * s * 1.12, N, .07, .4) for s in (-1, 1)])
part('coolant_temperature_sensor', tube('tool', [(-1.18, 3.05, Z + .15), (-1.18, 3.24, Z + .15)], .11, zinc, sides=6), rod((-1.02, 2.9, Z + .12), (-1.18, 3.08, Z + .15), .07, zinc), rod((-1.18, 3.24, Z + .15), (-1.18, 3.34, Z + .15), .08, plastic), plug((-1.18, 3.32, Z + .15), (0, 1, 0), (0, 0, 1), .14, .14, .18))
part('throttle_bracket', box((-.6, 2.64, Z + .4), (-.4, 4.32, Z + .45), steel), box((-.6, 4.27, 5.95), (-.4, 4.32, Z + .45), steel))
part('throttle_bracket_bolt', bolt((-.5, 4.42, 6.02), (0, 1, 0), .06, .25))
part('throttle_bracket_nut', nut((-.5, 2.75, Z + .45), (0, 0, 1), .06, .1, .05))

# ---- belts and what keeps them tight
main = [(*MGU, RM, 1), (*ARM, RT, -1), (*CRANK, RC, 1), (*AC, RA, 1), (*SPRING, RS, -1)]
part('accessory_belt', loop(main, REAR[0] + .02, REAR[1] - .02))
part('water_pump_belt', loop([(*CRANK, RC, 1), (*PUMP, RP, 1)][::-1], FRONT[0] + .02, FRONT[1] - .02))
SHOCK = V(.78, 2.98)
A3 = lambda p, z: V(p[0], p[1], z)
part('belt_tensioner_hydraulic', prism(round_off([(.98, .28), (1.24, .28), (1.4, .6), (2.2, .98), (2.24, 1.28), (1.9, 1.32), (1.25, 1.42), (1.12, 1.95), (.9, 1.95), (.86, 1.4), (.78, .95)], .1), 'z', Z + .22, Z + .36, iron), box((1.05, .36, Z + .3), (1.17, .48, Z + .364), dark), rod(A3(ARM, Z + .3), A3(ARM, REAR[1] + .01), .09, steel, 20), rod(A3(PIVOT, Z), A3(PIVOT, Z + .4), .2, cast, 28), rod(A3((1.0, 1.85), Z + .3), A3((1.0, 1.85), Z + .56), .14, cast, 24))
part('belt_tensioner_hydraulic_pulley', cut_ring(pulley(ARM, RT, *REAR, steel, 0, .14), ARM))
part('belt_tensioner_strut', rod(A3((1.0, 1.85), Z + .46), A3(SHOCK, Z + .46) * .45 + A3((1.0, 1.85), Z + .46) * .55, .13, cast, 24), rod(A3((1.0, 1.85), Z + .46), A3(SHOCK, Z + .46), .085, steel, 20), rod(A3(SHOCK, Z), A3(SHOCK, Z + .58), .14, cast, 24))
part('belt_tensioner_pivot_bolt', bolt(A3(PIVOT, Z + .4), (0, 0, 1), .13, .8))
part('belt_tensioner_strut_bolt', bolt(A3(SHOCK, Z + .58), (0, 0, 1), .1, .9))
part('belt_tensioner_stop', prism([(1.5, 2.72), (1.78, 2.72), (1.78, 2.2), (1.66, 1.56), (1.44, 1.56), (1.5, 2.1)], 'z', Z, Z + .2, iron), prism([(1.44, 1.56), (1.66, 1.56), (1.68, 1.68), (1.45, 1.68)], 'z', Z + .2, Z + .4, iron),
     prism([(1.71, 2.12), (1.76, 2.12), (1.68, 1.6), (1.62, 1.6)], 'z', Z + .2, Z + .36, iron), prism([(1.5, 2.12), (1.54, 2.12), (1.49, 1.6), (1.44, 1.6)], 'z', Z + .2, Z + .36, iron))
part('belt_tensioner_stop_bolts', [bolt((x, y, Z + .2), (0, 0, 1), .07, .5) for x, y in ((1.63, 2.58), (1.65, 2.28))])
part('belt_tensioner_spring', rod(A3(BASE_S, Z), A3(BASE_S, Z + .27), .4, iron, 40), box((2.2, 1.4, Z + .1), (2.42, 1.56, Z + .27), iron), rod(A3((2.31, 1.46), Z + .2), A3((2.31, 1.46), Z + .274), .035, dark, 16), slab([[V(1.98, 1.95, z), V(2.52, 1.95, z), V(2.4, 3.05, z), V(2.1, 3.05, z)] for z in (Z + .24, Z + .38)], iron), rod(A3(SPRING, Z + .3), A3(SPRING, REAR[1] + .01), .09, steel, 20))
part('belt_tensioner_spring_pulley', cut_ring(pulley(SPRING, RS, *REAR, plastic, 0, .14), SPRING))
part('belt_tensioner_spring_bolt', bolt(A3(BASE_S, Z + .27), (0, 0, 1), .1, .62))

# ---- motor generator
G0, G1 = 4.55, Z + .36                                       # its rear and front end
part('motor_generator', rod((*MGU, G0 + .1), (*MGU, G1 - .08), .74, cast, 48), [turn([(.7, z), (.78, z), (.78, z + .04), (.7, z + .04)], MGU, cast) for z in np.linspace(G0 + .3, G1 - .4, 6)],
     loft('tool', [[(x, y, z) for x, z in round_off([(.36, G0), (2.54, G0), (2.54, G1), (.36, G1)], .1)] for y in (4.9, 5.75)], cast), loft('tool', [[(1.45 + (x - 1.45) * w, y, 5.3 + (z - 5.3) * w) for x, z in round_off([(.32, G0 - .04), (2.58, G0 - .04), (2.58, G1 + .04), (.32, G1 + .04)], .1)] for y, w in ((5.75, 1), (5.88, .98))], plastic),
     [box((x, 5.86, G0 + .15), (x + .05, 5.98, G1 - .5), cast) for x in np.linspace(.55, 2.3, 14)], prism(round_off([(.36, 4.95), (2.54, 4.95), (2.5, 3.3), (2.0, 3.3), (1.9, 2.76), (1.5, 2.76), (.95, 2.95), (.92, 3.5), (.34, 3.5)], .08), 'z', Z + .05, G1 - .1, cast),
     rod((*MGU, G1 - .1), (*MGU, REAR[0] - .01), .1, steel), rod((.36, 5.35, 5.2), (.12, 5.35, 5.2), .13, plastic), rod((2.54, 5.3, 5.2), (2.72, 5.3, 5.2), .2, plastic), box((1.95, 3.5, G0 + .02), (2.25, 4.3, G0 + .2), cast), rod((2.1, 4.72, G0 + .24), (2.56, 4.72, G0 + .24), .13, cast))
part('motor_generator_pulley', pulley(MGU, RM, *REAR, steel, 7, .12), prism([(MGU[0] + .085 * math.cos(q), MGU[1] + .085 * math.sin(q)) for q in np.radians(np.arange(6) * 60)], 'z', REAR[1] - .02, REAR[1] + .05, zinc))
part('motor_generator_bolts_large', [bolt((x, y, G1 - .1), (0, 0, 1), .1, .75) for x, y in M10])
part('motor_generator_bolts_small', [bolt((x, y, G1 - .1), (0, 0, 1), .08, .7) for x, y in M8])
part('motor_generator_bolt_rear', bolt((2.25, 3.6, G0 + .11), (1, 0, 0), .08, .5))
part('motor_generator_cable', rod((2.72, 5.3, 5.2), (2.86, 5.3, 5.2), .19, plastic), tube('tool', [(2.8, 5.3, 5.2), (2.98, 5.28, 4.9), (2.56, 5.0, 4.3), (2.44, 4.62, 3.6), (2.42, 4.45, 2.9), (2.15, 4.25, 1.6), (1.7, 4.0, .75), (.9, 4.0, .36), (-.6, 3.95, .34), (-1.7, 3.95, .3), (-2.3, 4.3, .2), tuple(unseat((-2.95, 10.6, -3.35))), tuple(unseat((-3.1, 10.4, -3.75))), tuple(unseat((-3.1, 10.4, -4.1)))], .11, orange, sides=16),
     rod(unseat((-3.1, 10.4, -3.96)), unseat((-3.1, 10.4, -3.74)), .17, plastic, 24),
     rod(unseat((-3.1, 10.4, -4.18)), unseat((-3.1, 10.4, -3.95)), .3, plastic, 32))
part('motor_generator_cable_nut', nut((2.86, 5.3, 5.2), (1, 0, 0), .08, .1, .06))

# ---- the brace from the motor generator to the left valve cover
S3 = [B(HEAD + .34, -.88, SCREWS[1]), B(HEAD + .34, -.88, SCREWS[2]), B(HEAD + .34, .88, SCREWS[1])]
BRACE = [B(COVER + .68, -.18, z) for z in (SCREWS[1] + .05, SCREWS[2] - .05)]
part('generator_bridge', slab([[B(u, v, z) for v, z in ((-.35, SCREWS[1] - .15), (.2, SCREWS[1] - .15), (.2, SCREWS[2] + .15), (-.35, SCREWS[2] + .15))] for u in (COVER + .58, COVER + .68)], cast), [tube('tool', [B(COVER + .62, -.3, z), B(COVER + .55, -.66, z), S3[i]], .09, cast, sides=12) for i, z in ((0, SCREWS[1]), (1, SCREWS[2]))],
     tube('tool', [B(COVER + .62, .15, S3[2][2]), B(COVER + .5, .62, S3[2][2]), S3[2]], .1, cast, sides=12), [rod(p - ALONG * .06, p + ALONG * .04, .13, cast) for p in S3])
part('generator_bridge_nuts', [nut(p + ALONG * .04, ALONG, .065, .1, .05) for p in S3])
part('generator_brace', tube('tool', [(2.62, 4.72, G0 + .24), (2.8, 4.7, G0 - .1), BRACE[1] + ALONG * .06 + V(0, 0, .35), BRACE[1] + ALONG * .06, BRACE[0] + ALONG * .06], .065, steel, sides=12), rod((2.56, 4.72, G0 + .24), (2.66, 4.72, G0 + .24), .12, steel), [rod(p, p + ALONG * .13, .11, steel) for p in BRACE])
part('generator_brace_bolt_front', bolt((2.66, 4.72, G0 + .24), (1, 0, 0), .075, .4))
part('generator_brace_bolts_rear', [bolt(p + ALONG * .13, ALONG, .075, .3) for p in BRACE])

# ---- air conditioning compressor
x, y = AC
part('ac_compressor', rod((x, y, 4.75), (x, y, Z + .36), .52, cast, 40), rod((x, y, 4.9), (x, y, 5.5), .56, cast, 40), [rod((a - .5, b_, c), (a, b_, c), .14, cast) for a, b_, c in AC_FIX], [box((x - .1, min(b_, 0), c - .1), (x + .1, max(b_, 0), c + .1), cast) for a, b_, c in AC_FIX[:2]],
     box((x - .15, .05, 4.55), (x + .1, .3, 4.9), cast), box((x - .15, .45, 4.95), (x + .15, .68, 5.3), cast))
part('ac_compressor_pulley', windows(pulley(AC, RA, *REAR, steel, 7, .24), AC, .47, .6, 9, REAR[0]))
# the clutch plate in front of the pulley: it stands still until the air conditioning runs
part('ac_compressor_clutch', prism([(x + r_ * math.cos(q), y + r_ * math.sin(q)) for k in range(3) for r_, d in ((.44, -44), (.44, -22), (.44, 0), (.44, 22), (.44, 44), (.27, 60)) for q in [math.radians(120 * k + 90 + d)]], 'z', REAR[1] + .01, REAR[1] + .05, steel), rod((x, y, REAR[1] - .02), (x, y, REAR[1] + .09), .15, steel, 28), [rod((x + .35 * math.cos(q), y + .35 * math.sin(q), REAR[1] + .04), (x + .35 * math.cos(q), y + .35 * math.sin(q), REAR[1] + .07), .035, zinc, 12) for q in np.radians((90, 210, 330))])
part('ac_compressor_nuts', [nut(p, (1, 0, 0), .08) for p in AC_FIX[:2]], [rod((p[0] - .55, p[1], p[2]), p, .05, zinc, 12) for p in AC_FIX[:2]])
part('ac_compressor_bolt', bolt(AC_FIX[2], (1, 0, 0), .08, .9))

# ================ the engine's wiring: a trunk along each valve cover, with a branch to each coil, injector and sensor on top
start('engine_wiring')
conduit = m.material('conduit', (.02, .02, .021), 0, .75)
wire = lambda *path, r=.03: tube('tool', path, r, conduit, sides=8)
cable = lambda *path, r=.1: tube('tool', path, r, conduit, sides=14)


def trunk(s, z):
    """Where the trunk of a bank runs: between the coils and the intake, and around the oil filler on the left."""
    return V(s * (2.24 + (curve(z, [(2.7, 0), (3.1, .32), (4.1, .32), (4.35, .1)]) if s > 0 else 0)), 3.92 + (curve(z, [(2.7, 0), (3.1, .1), (4.1, .1), (4.35, 0)]) if s > 0 else 0), z)


for s, name in ((1, 'engine_harness_left'), (-1, 'engine_harness_right')):
    back = BACK * (s < 0)
    o = [cable(*[trunk(s, z - back) for z in (.9, 1.4, 2.0, 2.6, 3.1, 3.6, 4.1)], r=.075)]
    for i, z in enumerate(np.array(CYL) - back):
        o.append(wire(trunk(s, min(z, 4.05)), B(COVER + .3, -.86, z) * V(s, 1, 1), B(COVER + .19, -.78, z) * V(s, 1, 1)))
        by = {(1, 0): [(4.05, 2.3, 3.55, 4.3), (0, 2.02, 3.3, 4.68)], (1, 1): [(2.85, 2.2, 3.62, 2.95), (0, 1.68, 3.55, 3.4)]}.get((s, i), [(z + .3, 2.14, 3.5, z + .3), (0, 1.9, 3.42, z + .33)])
        o.append(wire(trunk(s, by[0][0]), *[(s * x, y, q) for _, x, y, q in by], (s * 1.71, 3.16, z + .3)))
    if s > 0:
        o += [cable(trunk(1, 1.9), (2.7, 4.2, 1.8), (3.4, 4.25, 1.85), (4.1, 3.95, 2.2), tuple(unseat((4.5, 9.6, -1.35))))]
    else:
        o += [cable(trunk(-1, .7), (-2.26, 3.85, .1), (-1.95, 3.45, -.1), (-1.5, 3.2, -.1), (0, 3.02, -.1), (1.5, 3.2, -.1), (1.95, 3.45, -.1), (2.26, 3.88, .02), (2.28, 4.04, .4), trunk(1, .95)), wire(trunk(-1, 4.1), (-2.1, 4.35, 4.7), (-1.95, 4.75, 5.1), (-1.72, 4.72, 5.25)), wire(trunk(-1, 1.2), (-1.8, 4.3, 1.1), (-1.34, 4.28, 1.1)),
              wire(trunk(-1, 4.1), (-2.3, 3.6, 5.0), (-2.3, 2.8, 5.75), (-2.08, 2.45, 5.8)), wire(trunk(-1, 4.1), (-2.1, 3.9, 5.2), (-1.5, 3.75, 5.8), (-1.18, 3.58, 5.85))]
    part(name, o)

# ================ inside the engine, with cylinder 1 at the top of its stroke
start('engine_inside')
FIRES = {1: 0, 8: 90, 4: 180, 3: 270, 6: 360, 5: 450, 7: 540, 2: 630}   # firing order 1-8-4-3-6-5-7-2: degrees of the crank
shiny, alloy = m.material('machined', (.62, .62, .6), .9, .25), m.material('piston', (.66, .66, .66), .7, .4)
steel_dark = m.material('spring', (.12, .12, .13), .7, .4)

# ---- crankshaft: journals, pins, and webs with their counterweights
crank = [rod((0, 0, z - .14), (0, 0, z + .14), .325, shiny, 40) for z in MAINS]
crank += [rod((0, 0, MAINS[0] + .1), (0, 0, LONG + .32), .24, shiny, 32), rod((0, 0, .02), (0, 0, MAINS[-1] - .1), .42, iron, 40)]
for (a, b), q in THROWS:
    e = V(math.cos(q), math.sin(q), 0) * STROKE / 2
    crank.append(rod(e + V(0, 0, a + .14), e + V(0, 0, b - .14), .27, shiny, 40))
    web = [(e[0] + .33 * math.cos(t), e[1] + .33 * math.sin(t)) for t in q + np.radians(np.linspace(-80, 80, 11))] + [(.66 * math.cos(t), .66 * math.sin(t)) for t in q + math.pi + np.radians(np.linspace(-62, 62, 13))]
    crank += [prism(web, 'z', *z, iron) for z in ((a, a + .15), (b - .15, b))]
part('crankshaft', crank)
caps = [prism([(-.98, -.6), (.98, -.6), (.98, -.02), (.4, -.02), (.4, -.02), (-.98, -.02)], 'z', z - .13, z + .13, iron) for z in MAINS]
for z, q in zip(MAINS, caps):
    cut(q, rod((0, 0, z - 1), (0, 0, z + 1), .335, iron, 40))
part('main_bearing_caps', caps)
part('main_cap_bolts', [bolt((s * .52, -.6, z), (0, -1, 0), .08, .9) for s in (-1, 1) for z in MAINS])

# ---- pistons and connecting rods
for n, fires in FIRES.items():                               # each cylinder by itself, so that it can move
    right, i = n % 2 == 0, (n - 1) // 2
    side, z, q = V(1 - 2 * right, 1, 1), CYL[i] - BACK * right, THROWS[i][1]
    up = V(S45, S45, 0) * side
    e = V(math.cos(q), math.sin(q), 0) * STROKE / 2 + V(0, 0, z)
    along = e @ up
    top = up * (along + math.sqrt(ROD ** 2 - np.linalg.norm(e - V(0, 0, z) - up * along) ** 2)) + V(0, 0, z)
    d = (top - e) / ROD
    w = np.cross(d, V(0, 0, 1))
    t = V(0, 0, .1)
    big = rod(e - t, e + t, .34, iron, 40)
    cut(big, rod(e - t * 2, e + t * 2, .275, iron, 40))
    rods = [big, loft('tool', [[tuple(p + w * a * k + V(0, 0, c * .06)) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, k in ((e + d * .33, .2), (top - d * .15, .11))], iron), rod(top - t * 1.2, top + t * 1.2, .18, iron, 28)]
    rods += [slab([[p + w * s * a + V(0, 0, c) for a, c in ((.28, -.09), (.42, -.09), (.42, .09), (.28, .09))] for p in (e - d * .16, e + d * .16)], iron) for s in (-1, 1)]
    rod_bolts = [bolt(e - d * .16 + w * s * .35, -d, .045, .3) for s in (-1, 1)]
    crown = top + up * .315
    body = rod(crown - up * .533, crown, BORE / 2, alloy, 56)
    cut(body, rod(crown - up * .7, crown - up * .12, .41, alloy, 40))
    pistons = [body] + [rod(top + V(0, 0, s * .17), top + V(0, 0, s * .4), .19, alloy, 24) for s in (-1, 1)]
    rings = [rod(crown - up * (h + .012), crown - up * h, BORE / 2 + .003, dark, 56) for h in (.05, .1)] + [rod(crown - up * .165, crown - up * .145, BORE / 2 + .003, steel_dark, 56)]
    for name, o in (('connecting_rods', rods), ('connecting_rod_bolts', rod_bolts), ('pistons', pistons), ('piston_rings', rings), ('piston_pins', rod(top - V(0, 0, .375), top + V(0, 0, .375), .12, shiny, 28))):
        part(f'{name}_{n}', o)

# ---- camshaft, and on each cylinder what it moves: lifter, pushrod, rocker arm, spring and valve
cam = [rod((*CAM, z - .1), (*CAM, z + .1), q / 2, shiny, 40) for z, q in zip(MAINS, (.617, .578, .574, .57, .436))] + [rod((*CAM, .55), (*CAM, LONG + .06), .15, iron, 28)]
for n, fires in FIRES.items():
    right, i = n % 2 == 0, (n - 1) // 2
    side, z0 = V(1 - 2 * right, 1, 1), CYL[i] - BACK * right
    b_ = lambda u, v, z: B(u, v, z) * side
    for kind, peak, dz, s, r_head, high in (('intake', 466, .42, -1, .26, .086), ('exhaust', 254, -.42, 1, .197, .079)):
        axis = np.array([1, .2]) / math.hypot(1, .2)          # a lifter's direction on the bank
        c = np.array([S45 * CAM[1], -S45 * CAM[1]])
        out = (b_(*(c + axis), 0) - b_(*c, 0))
        turned = (fires + peak) % 720                         # how far the crank turns until this valve is wide open
        off = min(turned, 720 - turned)
        lift = high * max(0, math.cos(math.radians(off * .67))) ** 1.5 if off < 134 else 0
        way = math.atan2(out[1], out[0]) + math.radians(turned / 2)
        nose, z = V(math.cos(way), math.sin(way), 0) * (.12 + high) + V(*CAM, 0), z0 + dz
        half = math.acos((.2 - .08) / (.12 + high))
        lobe = [(CAM[0] + .2 * math.cos(t), CAM[1] + .2 * math.sin(t)) for t in way + np.linspace(half, 2 * math.pi - half, 24)] + [(nose[0] + .08 * math.cos(t), nose[1] + .08 * math.sin(t)) for t in way + np.linspace(-half, half, 9)]
        cam.append(prism(lobe, 'z', z - .07, z + .07, shiny))
        foot = c + axis * (.2 + lift)
        part(f'lifters_{n}{kind[0]}', [rod(b_(*(foot + axis * .12), z), b_(*(foot + axis * .62), z), .107, steel, 24), rod(b_(*(foot + axis * .1), z - .06), b_(*(foot + axis * .1), z + .06), .1, shiny, 20)])
        lean = np.array([1, s * .22]) / math.hypot(1, .22)
        seat = np.array([2.42, s * (.22 if s < 0 else .27)])
        head = seat - lean * lift * 1.6                       # the arm moves the valve 1.6 times as far as the cam moves the lifter
        cup, end = foot + axis * .58, np.array([3.7 + lift, s * (.27 - (abs((seat + lean * 1.31)[1]) - .27) / 1.6)])
        part(f'pushrods_{n}{kind[0]}', rod(b_(*cup, z), b_(*end, z), .04, steel, 12))
        tip = head + lean * 1.31
        part(f'{kind}_valves_{n}', tube('tool', [b_(*(head + lean * k), z0) for k in (0, .03, .1, .25, 1.31)], [r_head, r_head, .1, .04, .04], steel, sides=28, bend=False))
        part(f'valve_springs_{n}{kind[0]}', helix(b_(*(seat + lean * .72), z0), b_(*(tip - lean * .09), z0), .125, .026, 6, steel_dark), rod(b_(*(tip - lean * .08), z0), b_(*(tip - lean * .03), z0), .15, steel, 24))
        pivot = b_(3.78, s * .27, 0)
        part(f'rocker_arms_{n}{kind[0]}', tube('tool', [b_(*(end + np.array([.03, 0])), z), pivot + V(0, 0, z0 + dz * .62), b_(*(tip + lean * .03), z0)], [.055, .1, .055], steel, bend=False))
part('camshaft', cam)
SHAFT = [C0 + .2 + (C1 - C0 - .4) * f for f in (0, .25, .5, .75, 1)]
part('rocker_shafts', [rod(B(3.78, s * .27, C0 + .15 - BACK * right) * V(1 - 2 * right, 1, 1), B(3.78, s * .27, C1 - .15 - BACK * right) * V(1 - 2 * right, 1, 1), .075, shiny, 24) for s in (-1, 1) for right in (0, 1)])
part('rocker_shaft_bolts', [bolt(B(3.84, s * .27, z - BACK * right) * V(1 - 2 * right, 1, 1), ALONG * V(1 - 2 * right, 1, 1), .045, .45) for s in (-1, 1) for right in (0, 1) for z in SHAFT])

# ---- timing chain, what it runs on, and the oil pump
part('cam_phaser', rod((*CAM, LONG + .19), (*CAM, LONG + .27), .57, steel, 48), turn([(.2, LONG + .05), (.6, LONG + .05), (.6, LONG + .17), (.2, LONG + .17)], CAM, iron), [rod((CAM[0] + .62 * math.cos(q), CAM[1] + .62 * math.sin(q), LONG + .08), (CAM[0] + .62 * math.cos(q), CAM[1] + .62 * math.sin(q), LONG + .14), .035, iron, 8) for q in np.linspace(0, 2 * math.pi, 48, endpoint=False)])
part('cam_phaser_bolt', bolt((*CAM, LONG + .27), (0, 0, 1), .08, .5))
part('crank_sprocket', turn([(.24, LONG + .03), (.3, LONG + .03), (.3, LONG + .17), (.24, LONG + .17)], CRANK, iron), [rod((.32 * math.cos(q), .32 * math.sin(q), LONG + .08), (.32 * math.cos(q), .32 * math.sin(q), LONG + .14), .035, iron, 8) for q in np.linspace(0, 2 * math.pi, 24, endpoint=False)])
part('timing_chain', loop([(*CRANK, .345, 1), (*CAM, .645, 1)][::-1], LONG + .07, LONG + .15))
part('timing_chain_tensioner', prism([(-.76, .42), (-.6, .36), (-.5, .6), (-.6, .95), (-.76, .9)], 'z', LONG, LONG + .16, plastic))
part('timing_chain_guide', prism([(.5, .42), (.6, .4), (.72, .95), (.64, 1.0)], 'z', LONG, LONG + .16, m.material('guide', (.7, .5, .08), 0, .5)))
part('oil_pump', turn([(.25, LONG + .2), (.46, LONG + .2), (.46, LONG + .31), (.25, LONG + .31)], CRANK, cast), box((-.7, -.4, LONG + .2), (-.3, .1, LONG + .31), cast))
part('oil_pump_bolts', [bolt((.4 * math.cos(q), .4 * math.sin(q), LONG + .31), (0, 0, 1), .035, .25) for q in np.radians((35, 125, 215, 305))])

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
if '--pictures' in sys.argv:
    for name, view, target in (('front_left', (9, 12, 10), (0, 7.9, -.6)), ('front_right', (-9, 12, 10), (0, 7.9, -.6)), ('front', (0, 8.4, 16), (0, 8.4, 0)), ('left', (14, 7, -1), (0, 8, -1)), ('under', (-9, -4, -8), (0, 6.5, -1.2)), ('top', (.5, 24, -1), (0, 8, -1.05))):
        m.picture(f'{OUT}/engine_{name}.png', eye=view, look=target)
