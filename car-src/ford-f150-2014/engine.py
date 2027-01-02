"""The 3.5 EcoBoost: block, heads, covers, ignition, intake, lubrication and the front drive. Shapes and places: README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

SIDES = ((1, '_left'), (-1, '_right'))
Z0, Z1, BANK = .12 - PAN, .0, -3.4                           # rear and front face of the block, and the rear face of its banks
# the pickup in the oil pan: the middle of its mouth, its seat on the pump, and the end of its strap
BELL = V(-.04, RAIL - 1.61, -2.84)
INLET, TAB = V(BELL[0] - .18, RAIL - .34, BELL[2] + 2.36), V(BELL[0] + .6, RAIL - .3, BELL[2] - .21)
TUBE = .105
AC = (-2.5, CRANK - .25)                                      # the middle of the A/C compressor
start('engine')


def slab(s, h0, h1, n0, n1, z0, z1, mat, r=.06):
    """A block on a bank: between two heights along the cylinder and two distances from its middle."""
    P = round_off([(h0, n0), (h1, n0), (h1, n1), (h0, n1)], r)
    return loft('tool', [[tuple(bank(s, h, n, z)) for h, n in P] for z in (z0, z1)], mat)


def disc(p, axis, profile, mat, sides=40):  # noqa: F811
    """As in common.py, but the profile may also run back into the part, for a recess."""
    p, d = V(*p), V(*axis) / np.linalg.norm(V(*axis))
    u = np.cross(d, V(1, 0, 0) if abs(d[0]) < .9 else V(0, 1, 0))
    u = u / np.linalg.norm(u)
    w = np.cross(d, u)
    return loft('tool', [[tuple(p + d * a + (u * math.cos(q) + w * math.sin(q)) * max(r, .004)) for q in np.linspace(0, 2 * math.pi, sides, endpoint=False)] for a, r in profile], mat)


def head_bolt(s, h, n, z, size=.07, length=.3, mat=None):
    return bolt(bank(s, h, n, z), bank_dir(s, 1, 0), size, length, mat)


cast = m.material('cast_alu', (.47, .48, .49), .5, .6)        # sand-cast and matt, darker than machined aluminum
milled = m.material('milled_alu', (.72, .73, .75), .8, .3)    # a machined face of a casting


def boss(p, d, r, length, mat=cast, hole=.0):
    """A round boss whose face is at p: it stands `length` deep behind it, a little wider at its foot."""
    p, d = V(*p), V(*d) / np.linalg.norm(V(*d))
    o = tube('tool', [p - d * length, p - d * length * .3, p - d * .02, p], [r * 1.25, r * 1.04, r, r * .93], mat, sides=18, bend=False)
    return cut(o, rod(p - d * length * .6, p + d * .1, hole, dark, 14), first='MANIFOLD') if hole else o


def bar(a, b, w, z0, z1, mat):
    """An upright strip between two points (x, y), `w` wide, from z0 to z1."""
    return prism(shapes.ribbon([a, b], w), 'z', z0, z1, mat)


def wall_rib(s, x, a, b, r=.055):
    """A cast rib on the side of the block, between two points (y above the crank, z)."""
    return tube('tool', [(s * x, CRANK + a[0], a[1]), (s * x, CRANK + b[0], b[1])], r, cast, sides=10, bend=False)


def rail(points, z0, z1, mat=cast):
    return prism([(x, CRANK + y) for x, y in points], 'z', z0, z1, mat)


mirror = lambda half: half + [(-x, y) for x, y in half[::-1]]

# ---- the block: barrels and bolt columns under a deck, and a net of ribs and bosses on the skirt below
COLUMNS = (-3.2, -2.12, -1.08, -.1)                          # the head bolts stand between the cylinders
block = [rail(mirror([(1.4, RAIL - CRANK), (1.42, RAIL - CRANK + .09), (1.5, -.5), (1.56, -.3), (1.56, .5), (1.6, 1.45), (.9, 1.9), (.25, 1.3)]), Z0, Z1),
         *[slab(s, 1.0, 2.25, -.8, .74, BANK, Z1, cast) for s, _ in SIDES], *[slab(s, 2.08, 2.25, -.84, .9, BANK, Z1, cast, .03) for s, _ in SIDES],
         box((-.5, CRANK + 1.2, -3.1), (.5, CRANK + 1.75, -.2), cast)]
NET = [(.34, -3.05), (.3, -2.5), (.42, -1.72), (-.22, -2.72), (-.22, -1.45), (.36, -.12), (-.22, -.18)]
for s, _ in SIDES:
    block += [tube('tool', [(s * 1.2, CRANK + .25, z), (s * 1.24, CRANK + 1.5, z)], .46, cast, sides=26, bend=False) for z in CYL]                 # water jackets
    block += [tube('tool', [bank(s, 1.2, .42, z), bank(s, 2.1, .42, z)], .42, cast, sides=26, bend=False) for z in CYL]
    block += [tube('tool', [(s * 1.45, CRANK - .6, z), (s * 1.54, CRANK - .25, z), (s * 1.57, CRANK + .7, z), bank(s, 1.45, .74, z), bank(s, 2.1, .76, z)], [.1, .13, .14, .14, .15], cast, sides=16, bend=False) for z in COLUMNS]
    block += [wall_rib(s, 1.6, (1.12, Z0 + .1), (1.12, Z1 - .05), .05), *[wall_rib(s, 1.62, NET[a], NET[b]) for a, b in ((0, 1), (1, 2), (0, 3), (1, 3), (2, 3), (2, 4), (4, 6), (5, 6), (2, 5))]]
    block += [boss((s * 1.75, CRANK + y, z), (s, 0, 0), .1, .25, hole=.05) for y, z in NET]
    # what screws into the block: coolant and oil fittings, the drain of the turbo, the core plugs
    block += [boss((s * 1.79, CRANK + y, z), (s, 0, 0), r, .3) for y, z, r in ((.98, -.55, .2), (.5, -.9, .19), (-.1 if s > 0 else .02, -2.15, .2))]
    block += [boss((s * 1.74, CRANK + .75, z), (s, 0, 0), .26, .3) for z in (-2.85, -1.62)]
    block += [boss((s * 1.76, CRANK + y, -.38), (s, 0, 0), .09, .25) for y in (.5,)]
# the rear: the flange of the transmission around an open bell, its round ear for the starter, and the seal carrier in the middle
R = 2.1                                                      # the ring around the crank, on the block and on the pan
LOW = math.asin((CRANK - RAIL) / R)
arc = lambda r, a0, a1, n=40: [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, a1, n)]
bell = rail(arc(R, -LOW, math.pi + LOW), Z0 - .12, Z0 + .18)
cut(bell, rail([(1.3, -.55)] + arc(1.8, -.12, math.pi + .12) + [(-1.3, -.55)], Z0 - .3, Z0 + .02, dark), first='MANIFOLD')
ear = rod((-2.14, CRANK - .48, Z0 - .12), (-2.14, CRANK - .48, Z0 + .15), .58, cast, 40)
cheek = rail(round_off([(-1.88, .55), (-2.36, .08), (-2.71, -.4), (-2.62, -.84), (-2.2, -1.05), (-1.5, -.95), (-1.5, -.1), (-1.72, .3)], .15), Z0 - .12, Z0 + .1)      # runs from the ring into the ear
for o in (ear, bell, cheek):
    cut(o, rod((-2.14, CRANK - .48, Z0 - .4), (-2.14, CRANK - .48, Z0 + .6), .37, dark, 32), first='MANIFOLD')
for a in np.radians([-8, 14, 36, 60, 82, 104, 126, 150, 172]):
    c = (1.96 * math.cos(a), CRANK + 1.96 * math.sin(a))
    cut(bell, rod((*c, Z0 - .4), (*c, Z0 + .6), .06, dark, 14), first='MANIFOLD')
block += [bell, ear, cheek, *[beam([(1.86 * math.cos(a), CRANK + 1.86 * math.sin(a), Z0 + .1), (1.5 * math.cos(a), CRANK + .1 + 1.5 * math.sin(a), Z0 + .62)], .1, .07, cast) for a in np.radians([22, 48, 132, 158])]]
carrier = [(.95, -.73), (.98, .35), (.7, .82), (0, .98), (-.7, .82), (-.98, .35), (-.95, -.73)]
block += [rail(round_off(carrier, .15), Z0 - .06, Z0 + .05), *[bolt((x * .9, CRANK + .05 + y * .88, Z0 - .06), (0, 0, -1), .05, .25) for x, y in carrier],
          disc((0, CRANK, Z0 - .05), (0, 0, -1), [(0, .58), (.06, .58), (.06, .5), (.16, .5), (.17, .17), (.08, .16), (.08, .01)], steel, 40), *[rod((.34 * math.cos(a), CRANK + .34 * math.sin(a), Z0 - .2), (.34 * math.cos(a), CRANK + .34 * math.sin(a), Z0 - .225), .045, dark, 12) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]]
block.append(boss((-1.79, AC[1] + .1, -.62), (-1, 0, 0), .14, .35))      # for the rear bolt of the compressor
block.append(rod(TAB, (TAB[0], RAIL + .1, TAB[2]), .09, cast, 20))     # a post on a main cap, for the strap of the pickup
put('engine_block', *block, twin=False)
put('core_plugs', *[disc((s * 1.72, CRANK + .75, z), (s, 0, 0), [(-.1, .2), (.08, .2), (.09, .17), (.03, .15), (.03, .01)], zinc, 24) for s in (1, -1) for z in (-2.85, -1.62)], twin=False)

# ---- the oil pan, open on top: 18 in long, 14.19 wide across the ears at the rear, 6.875 deep at the front of the sump and 6.25 at its rear.
# A bolt stands in a groove of the wall, which bulges into the pan. 13 bolts along the sides, one behind the left rear corner and 2 at the rear
WALL = .06
ease = lambda a, b, v: (lambda u: u * u * (3 - 2 * u))(float(np.clip((v - a) / (b - a), 0, 1)))


def floor_line(x, t=0):
    """The pan cut along the engine at x, as (z, depth): `t` is how far inside its skin. In front it is shallow, and shallower still on the
    driver's side. The step down to the sump bows forward in the middle, and the edges along the sides are round."""
    bow = -.42 * max(0, (abs(x) - .35) / .95) ** 2           # the step lies further back towards the sides
    high = .14 * ease(.16, .4, x)
    P = [(0, .64, 0, .1), (-.14, .7, 0, .2), (-.34, .87 - high, 0, .36), (-1.1, .88 - high, 0, .36), (-1.5, .98 - high * .7, .4, .3), (-1.97, 1.2, 1, .2), (-2.3, 1.38, 1, .14), (-2.35, 1.66, 1, .14), (-2.45, 1.73, 1, .14), (-3.15, 1.73, 0, .14), (-4.0, 1.61, 0, .14), (-4.27, 1.5875, 0, .14)]
    out = []
    for z, d, k, r in P:
        r -= t
        out.append((z + k * bow, d - t - (r - math.sqrt(max(0, r * r - min(r, max(0, abs(x) - (1.335 - t - r))) ** 2)))))
    if t:                                                    # the walls in front, at the step and at the rear are as thick as the floor
        out[0], out[1] = (-.14, out[0][1] - .02), (-.24, out[1][1])
        for i in (6, 7, 8):
            out[i] = (out[i][0] - t, out[i][1])
        out[-1] = (-4.27 + t, out[-1][1])
    return out


def body(t=0, top=0.):
    """The solid above that floor, from side to side."""
    X = sorted({*np.linspace(-1.5, 1.5, 31).round(3), *np.linspace(-1.34, -1.1, 7).round(3), *np.linspace(1.1, 1.34, 7).round(3), *np.linspace(.16, .4, 7).round(3)})
    rings = []
    for x in X:
        L = floor_line(x, t)
        rings.append([(x, RAIL - d, z) for z, d in round_off([(L[0][0], top), *L, (L[-1][0], top)], .05, 4)])
    return loft('tool', rings, cast)


depth = lambda x, z, t=0: float(np.interp(-z, *zip(*[(-a, d) for a, d in floor_line(x, t)])))      # how deep the floor is at a place
PAN_BOLTS = [(-1.27, -.26), (-1.22, -.72), (-1.22, -1.45), (-1.22, -2.2), (-1.21, -2.92), (-1.24, -3.48), (-1.2, -4.06), (1.27, -.25), (1.18, -.71), (1.18, -1.42), (1.18, -2.13), (1.18, -2.88), (1.19, -3.68), (1.3, -4.42), (-.49, -4.42), (.47, -4.42)]


def trough(half, z0, z1, top, low):
    """The pan seen from above, a little narrower at the bottom."""
    return loft('tool', [[(x * k, y, z) for x, z in round_off(rect(-half, half, z0, z1), .12)] for y, k in ((top, 1), (low, .95))], cast)


def grooves(r, z0):
    """What stands around the bolts, from z0 down through the floor."""
    return [rod((x * 1.03, z0, z), (x * 1.0, RAIL - 2.2, z), r, cast, 20) for x, z in PAN_BOLTS]


pan = cut(trough(1.4, -4.27, 0, RAIL, RAIL - 1.9), body(), 'INTERSECT')
room = cut(trough(1.4 - WALL, -4.21, -.14, RAIL + .3, RAIL - 1.9), body(WALL, -.3), 'INTERSECT')
# hollows in the outside that bulge into the room: two pockets and a scoop on the driver's side, a slot at the rear, and a notch in the rail.
# The shallow bowl under the pickup is the other way around
pocket = lambda z0, z1, g: round_off([(.48 - g, z0 - g), (.64, z0 - g), (.88 + g, z0 + .1 - g), (.88 + g, z1 - .1 + g), (.64, z1 + g), (.48 - g, z1 + g)], .05)
SCOOP = V(1.34, 0, -.95)


def hollows(g):
    low = RAIL - 2.2
    return [*[prism(pocket(a, b, g), 'y', low, RAIL - .62 + g, cast) for a, b in ((-.9, -.34), (-1.58, -1.28))],
            loft('tool', [[(SCOOP[0] + (r_ + g) * math.cos(a), y, SCOOP[2] + (r_ + g) * 1.05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for y, r_ in ((low, .56), (RAIL - .72, .52), (RAIL - .4, .42), (RAIL - .24 + g, .26))], cast),
            prism(round_off([(-.09 - g, -4.6), (.09 + g, -4.6), (.09 + g, -4.04 + g), (-.09 - g, -4.04 + g)], .09), 'y', low, RAIL - 1.25 + g, cast),
            box((1.2 - g, low, -1.24 - g), (2, RAIL + g, -.86 + g), cast)]


drop = [BELL[[0, 2]] + np.array([math.cos(a), math.sin(a)]) * .35 for a in np.radians(np.linspace(-90, 180, 24))] + [BELL[[0, 2]] + np.array(q) for q in ((-.4, -.36), (-.36, -.45))]
fuse(pan, prism(drop, 'y', RAIL - 1.746, RAIL - 1.7, cast))
fuse(room, prism([tuple(BELL[[0, 2]] + (np.array(q) - BELL[[0, 2]]) * .93) for q in drop], 'y', RAIL - 1.686, RAIL - 1.5, cast))
for o in hollows(WALL):
    cut(room, o, first='MANIFOLD')
for o in hollows(0):
    cut(pan, o, first='MANIFOLD')
for s in (1, -1):                                            # the face under the block is wider than the wall
    cut(room, box((min(s * 1.25, s * 2), RAIL - .12, -4.3), (max(s * 1.25, s * 2), RAIL + 1, 0), cast), first='MANIFOLD')
for o in grooves(.155 + WALL, RAIL + .4):
    cut(room, o, first='MANIFOLD')
for o in grooves(.155, RAIL - .14):
    cut(pan, o, first='MANIFOLD')
for x, z in PAN_BOLTS:
    if z > -4.2:                                             # open to the side over its whole height
        cut(pan, box((min(x, x * 1.5), RAIL - 2.2, z - .155), (max(x, x * 1.5), RAIL - .14, z + .155), cast), first='MANIFOLD')
# the flange: bosses around the bolts, and at the rear a shelf under the block
flat = [prism(round_off(rect(-1.4, 1.4, .012 - PAN, -4.1), .03), 'y', RAIL - .14, RAIL, cast), *[rod((x, RAIL - .14, z), (x, RAIL, z), .15, cast, 24) for x, z in PAN_BOLTS]]
pan = fuse(pan, *flat)
cut(pan, room, first='MANIFOLD')
COVER_ENDS = ((-1.04, -1.03), (-.38, -1.25), (.38, -1.25), (1.04, -1.03))     # four bolts of the front cover go into the front of the pan
# the front is open above a flange in the shape of a U, and the front cover closes it
half_ = [(1.17, .2), (1.17, -.135), (.95, -.17), (.89, -.345), (.52, -.44), (.45, -.37), (.3, -.37), (.23, -.48)]
cut(pan, prism([(x, RAIL + y) for x, y in half_ + [(-x, y) for x, y in half_[::-1]]], 'z', -.145, .2, cast), first='MANIFOLD')
for x, y in COVER_ENDS:
    cut(pan, rod((x, CRANK + y, -.12), (x, CRANK + y, 1), .068, dark, 16), first='MANIFOLD')
# the lower half of the ring that the transmission bolts to, with an ear on each side and ribs to the sump. One bolt on the right, two on the left
low_arc = lambda r, n=40: [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi + LOW, 2 * math.pi - LOW, n)]
ring_ = rail(low_arc(R) + low_arc(R - .2)[::-1], -PAN, .1 - PAN)
ears_ = cut(rail([q for q in low_arc(R) if q[0] < 0 or q[1] < -1] + [(1.95, -.9), *[(x, RAIL - CRANK - d) for x, d in ((1.95, 0), (1.3, 0), (1.3, .78), (-1.3, .78), (-1.3, 0))]], .006 - PAN, .4 - PAN), box((-1.3, 0, -9), (1.3, RAIL - 1.1, 9), cast), first='MANIFOLD')
flank = [cut(o, box((k - 1.67, 0, -9), (1.934 - k, RAIL - .004 - k, 9), cast), 'INTERSECT') for o, k in ((ring_, 0), (ears_, .005))]
cut(flank[1], rod(STARTER - V(0, 0, 1), STARTER + V(0, 0, 1), .39, cast, 32), first='MANIFOLD')     # the nose of the starter
for o in flank:
    for a in np.radians([220, 307, 334]):     # the bolts of the transmission
        c = (1.97 * math.cos(a), CRANK + 1.97 * math.sin(a))
        cut(o, rod((*c, -9), (*c, 0), .055, dark, 14), first='MANIFOLD')
spokes = [box((x - .035, CRANK + .02 - math.sqrt((R - .05) ** 2 - x * x), .018 - PAN), (x + .035, RAIL - .05, -4.24), cast) for x in (-1.2, -.85, -.2, .16, .8, 1.2)]
# inside: gussets, and the edge of the shallow bowl under the pickup. Outside: pads with a threaded hole on the passenger's side, and the ends of the front cover's bolts
def gusset(x0, z0, x1, z1):
    """A rib on the floor of the room, 4 cm high at its first end and running out at the other."""
    return loft('tool', [[(x + u, RAIL - y, z + w) for u, w, y in ((-.025, -.025, d - h), (.025, .025, d - h), (.025, .025, d), (-.025, -.025, d))] for x, z, h in ((x0, z0, .4), (x1, z1, .05)) for d in [depth(x, z, WALL) + .03]], cast)


inner_ribs = [gusset(*q) for q in ((.45, -.4, .1, -1.0), (-1.02, -.68, -.66, -1.13), (-1.04, -1.5, -.76, -1.9), (.45, -1.83, .2, -2.2), (1.02, -2.85, .53, -3.1), (1.05, -3.35, .4, -3.55))]
pads = [box((-1.45, RAIL - 1.28, -2.68), (-1.3, RAIL - .05, -2.5), cast), box((-1.45, RAIL - .62, -1.95), (-1.3, RAIL - .05, -1.72), cast), box((-1.5, RAIL - .42, -1.11), (-1.3, RAIL - .08, -.95), cast)]
for o, (d, z) in zip(pads, ((1.0, -2.59), (.5, -1.84), (.27, -1.03))):
    cut(o, rod((-2, RAIL - d, z), (-1.35, RAIL - d, z), .035, dark, 12), first='MANIFOLD')
cover_ends = [rod((x, CRANK + y, -.24), (x, CRANK + y, -.1), .13, cast, 20) for x, y in COVER_ENDS]
DRAIN = V(-.89, RAIL - 1.43, -4.46)                          # low at the rear on the passenger's side, pointing back


def mill(o, *faces):
    """The flat faces that the machine shop cut: each is an axis (0 x, 1 y, 2 z), which way it looks, and where it lies."""
    o.data.materials.append(milled)
    for p in o.data.polygons:
        n, c = [(v[0], v[2], -v[1]) for v in (p.normal, p.center)]
        if any(n[a] * s > .99 and abs(c[a] - at_) < .0075 for a, s, at_ in faces):
            p.material_index = len(o.data.materials) - 1
    return o


mill(pan, (1, 1, RAIL), (2, 1, 0), (1, -1, RAIL - .14))      # under the block, behind the front cover, and where the bolts sit
for o in flank:
    mill(o, (2, -1, -PAN))                                   # against the transmission
put('oil_pan', pan, *flank, *spokes, *inner_ribs, *pads, *cover_ends, mill(boss(DRAIN, (0, 0, -1), .14, .22), (2, -1, DRAIN[2])), twin=False)
put('oil_pan_bolts', *[bolt((x, RAIL - .14, z), (0, -1, 0), .05, .34) for x, z in PAN_BOLTS], twin=False)
put('oil_drain_plug', disc(DRAIN, (0, 0, -1), [(-.18, .06), (.0, .06), (.0, .13), (.035, .13)], zinc, 24), tube('tool', [DRAIN - V(0, 0, .03), DRAIN - V(0, 0, .11)], .087, zinc, sides=6), twin=False)

# ---- the pickup: a tube of 0.75 in inside from the pump, just behind the front cover, back to a bell over the floor of the sump.
# Two bolts hold its flange and one the strap, on the left. Of the pump only the foot that carries the flange is there
FLAT = V(1, 0, .45) / math.hypot(1, .45)                     # the two bolts of the flange stand along this line
EAR = [(0, .2), (0, -.2), (0, 0)]
put('oil_pump', flange(INLET, (0, 1, 0), FLAT, EAR, .12, RAIL - INLET[1], cast, holes=EAR[:2], bore=.112), twin=False)
run = RAIL - .68                                             # how high the tube lies
path = [INLET + V(0, .1, 0), INLET, INLET - V(0, .1, 0), V(INLET[0] + .005, run + .09, INLET[2] - .03), V(INLET[0] + .02, run + .015, INLET[2] - .1), V(INLET[0] + .04, run, INLET[2] - .22),
        (BELL[0], run + .02, BELL[2] + 1.5), (BELL[0] + .03, run + .03, BELL[2] + 1.28), (BELL[0], run + .08, BELL[2] + .3), (BELL[0], run + .05, BELL[2] + .12), (BELL[0], run - .06, BELL[2] + .02), (BELL[0], run - .2, BELL[2]), BELL + V(0, .2, 0)]
bell_ = hoop(BELL, (0, 1, 0), [(.0, .31), (.0, .345), (.03, .345), (.04, .31), (.2, .11), (.22, .11), (.22, .09), (.19, .09), (.03, .29)], steel)
floor_ = cut(rod(BELL + V(0, .005, 0), BELL + V(0, .025, 0), .32, steel, 40), prism([(BELL[0] + x, BELL[2] + z) for x, z in round_off(rect(-.24, .24, -.06, .11), .08)], 'y', 0, 9, dark), first='MANIFOLD')
wire_ = m.material('screen_wire', (.1, .1, .1), .6, .5)
mesh = [rod(BELL + V(-.25, .03, z), BELL + V(.25, .03, z), .004, wire_, 5) for z in np.arange(-.07, .121, .024)] + [rod(BELL + V(x, .034, -.07), BELL + V(x, .034, .12), .004, wire_, 5) for x in np.arange(-.24, .25, .024)]
foot_ = BELL + V(.1, .5, -.035)
strap = [ribbon([foot_ + V(0, -.16, 0), foot_, TAB + V(-.1, -.02, .035)], .15, .02, steel, side=(-.33, 0, .944)), flange(TAB - V(0, .025, 0), (0, 1, 0), (1, 0, 0), [(0, .03), (0, -.1)], .09, .025, steel)]
put('oil_pickup', tube('tool', path, TUBE, steel, sides=24), flange(INLET - V(0, .05, 0), (0, 1, 0), FLAT, EAR, .12, .05, steel, holes=EAR[:2]), bell_, *strap, twin=False)
put('oil_pickup_seal', hoop(INLET + V(0, .06, 0), (0, 1, 0), [(.012, .1), (.012, .114), (-.012, .114), (-.012, .1)], orange), twin=False)
put('oil_pickup_screen', floor_, *mesh, twin=False)
put('oil_pickup_bolts', *[bolt(INLET + FLAT * x - V(0, .05, 0), (0, -1, 0), .05, .28) for x in (.2, -.2)], bolt(TAB - V(0, .025, 0), (0, -1, 0), .05, .25), twin=False)

# ---- the heads: a flat pad for the manifold, rails above and below it, webs and bosses between
SEAT, TOP = 3.5, 4.1                                        # where a cover sits on its head, and the middle of its top
COIL = TOP + .08                                             # the seat of a coil
# the bolts of the covers: 11 on the left and 12 on the right, as (out from the middle, z)
RIM_IN, RIM_OUT = -1.0, 1.08
COVER_BOLTS = {1: [(RIM_IN, z) for z in (.56, -.25, -1.45, -2.42, -3.42)] + [(.1, .87)] + [(RIM_OUT, z) for z in (.62, -.24, -1.29, -2.36, -3.42)],
               -1: [(RIM_IN, z) for z in (.58, -.14, -1.22, -2.3, -3.42)] + [(.1, .87), (.1, -3.56)] + [(RIM_OUT, z) for z in (.61, -.13, -1.24, -2.14, -3.42)]}
PUMP_N, PUMP_Z = -.5, -2.12                                  # the fuel pump on the left cover, between cylinders 5 and 6
VCT_N, VCT_Z, VCT_H = (-.22, .22), .36, 4.0                 # the camshaft timing solenoids, intake toward the valley: across the bank, forward, and the middle of their cans
CMP_N, CMP_Z = (-.5, .45), -3.3                              # the camshaft sensors at the rear of the right cover
CAM_H, CAM_N = 3.3, {'intake': -.45, 'exhaust': .45}          # the camshafts: height along the cylinder, and intake toward the valley
JOURNALS = (-.36, -1.08, -2.13, -3.2)                        # the bearing caps, between the cylinders, and a front one under the oil tube
JOURNAL, JOURNAL_1, BASE, LIFT = .13, .195, .15, .095           # the manual's journals of 26 and 39 mm, and its lobe lift of 9.49 mm. The base circle is an estimate
for s, side in SIDES:
    up, out = bank_dir(s, 1, 0), bank_dir(s, 0, 1)
    main = slab(s, 2.25, SEAT, -.86, .86, -3.6, .0, cast, .05)
    pad = slab(s, 2.36, 3.2, .8, 1.05, -3.56, -.06, cast, .03)
    for z in CYL:                                            # the three exhaust ports, wider than high
        for o in (main, pad):
            ring = lambda n: [tuple(bank(s, 2.78 + .13 * math.sin(a), n, z + .2 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
            cut(o, loft('tool', [ring(.45), ring(1.3)], dark), first='MANIFOLD')
    ports = []
    for z in CYL:                                            # the intake ports stand off on the side of the valley
        ports.append(loft('tool', [[tuple(bank(s, 2.95 + h, n, z + w)) for w, h in round_off(rect(-.4 * k, .4 * k, -.3 * k, .3 * k), .2)] for n, k in ((-.8, 1.1), (-.95, 1))], cast))
    webs = [slab(s, 3.18, 3.42, .84, 1.0, z - .03, z + .03, cast, .02) for z in np.arange(-3.3, -.1, .35)] + [slab(s, 2.3, 3.45, -.96, -.84, z - .035, z + .035, cast, .02) for z in (-3.35, -2.12, -1.08, -.12)]
    webs += [boss(bank(s, 3.3, 1.03, z), out, .09, .2, hole=.045) for z in (-2.95, -1.55, -.2)]
    rear = [slab(s, 2.3, 3.45, -.5, .6, -3.64, -3.58, cast), slab(s, 2.4, 3.3, .1, .18, -3.68, -3.6, cast, .02), boss(bank(s, 2.55, .3, -3.68), (0, 0, -1), .13, .1)]
    # the cap at the front of the camshafts carries the bores of the two timing solenoids
    carrier = slab(s, SEAT - .02, VCT_H + .12, -.45, .45, VCT_Z - .64, .0, cast, .04)
    for n in VCT_N:
        cut(carrier, rod(bank(s, VCT_H, n, VCT_Z - .1), bank(s, VCT_H, n, VCT_Z - .7), .088, cast, 20), first='MANIFOLD')
    deck = slab(s, 3.38, SEAT, -.95, 1.04, -3.6, .0, cast, .03)
    for n in CAM_N.values():                                 # an open channel along each camshaft, so that it shows with the cover off
        for o in (main, deck):
            cut(o, rod(bank(s, CAM_H, n, -3.52), bank(s, CAM_H, n, .2), BASE + LIFT + .02, cast, 24), first='MANIFOLD')
            cut(o, slab(s, CAM_H, SEAT + .1, n - .27, n + .27, -3.52, .2, cast, .02), first='MANIFOLD')
    caps = [slab(s, CAM_H + JOURNAL, SEAT + .06, n - .24, n + .24, z - .07, z + .07, milled, .02) for n in CAM_N.values() for z in JOURNALS]
    caps += [head_bolt(s, SEAT + .06, n + k, z, .045, .2) for n in CAM_N.values() for z in JOURNALS for k in (-.18, .18)]
    put('head' + side, main, pad, carrier, deck, *caps, slab(s, 2.25, 2.37, -.92, 1.04, -3.6, .0, cast, .03), *ports, *webs, *rear, twin=False)

    # ---- the cover: a low dome over the camshafts and a tall box in front, over the timing chain
    def dome(z0, z1, top, n0, n1, r, lean=.0):
        P = round_off([(n0, SEAT), (n0 + .07, top - .12), (n0 + .3, top), (n1 - .32, top), (n1 - .07, top - .16), (n1, SEAT)], r)
        k = lambda q: [(n * (1 - q * .05), SEAT + (h - SEAT) * (1 - q)) for n, h in P]
        rings = [(z0, .22), (z0 + .05, .07), (z0 + .14, 0), (z1 - .14 - lean, 0), (z1 - .05 - lean * .4, .07), (z1, .22)]
        return loft('tool', [[tuple(bank(s, h, n, z)) for n, h in k(q)] for z, q in rings], plastic)
    shell_ = [dome(-3.56, .1, TOP, -.9, .97, .12), dome(-.28, .84, 4.34, -.9, 1.0, .16, .06), slab(s, SEAT - .01, 3.6, -.95, 1.03, -3.58, .87, plastic, .03)]
    for z in CYL:                                            # a collar around each coil, and the channel its plug lies in
        shell_ += [rod(bank(s, 3.7, 0, z), bank(s, COIL, 0, z), .31, plastic, 32), slab(s, 3.7, COIL - .05, .0, .8, z - .21, z + .21, plastic, .08)]
    if s > 0:                                                # the seat of the fuel pump
        shell_.append(flange(bank(s, TOP - .1, PUMP_N, PUMP_Z), up, (0, 0, 1), [(0, .4), (0, -.4), (.14, 0), (-.14, 0)], .2, .12, plastic))
        for o in shell_:                                     # the bore of the pump's tappet
            cut(o, rod(bank(s, TOP - .6, PUMP_N, PUMP_Z), bank(s, TOP + .3, PUMP_N, PUMP_Z), .12, plastic, 24), first='MANIFOLD')
    for z in CYL:
        for o in shell_:
            cut(o, rod(bank(s, 3.0, 0, z), bank(s, 5, 0, z), .19, plastic, 24), first='MANIFOLD')
    for o in shell_:                                         # a shell over the camshafts, deeper over the solenoids, with a hole for each connector
        cut(o, slab(s, SEAT - .1, TOP - .08, -.82, .89, -3.3, .76, plastic, .04), first='MANIFOLD')           # solid at the rear, over the vacuum pump
        cut(o, slab(s, SEAT - .1, 4.22, -.47, .47, VCT_Z - .7, VCT_Z + .32, plastic, .02), first='MANIFOLD')
        for n in VCT_N:
            cut(o, rod(bank(s, 4.1, n, VCT_Z), bank(s, 4.7, n, VCT_Z), .095, plastic, 24), first='MANIFOLD')
    fine = [slab(s, 3.58, 3.78, *q, z - .018, z + .018, plastic, .01) for q in ((-1.0, -.84), (.9, 1.07)) for z in np.arange(-3.3, .8, .19)]
    fine += [slab(s, 3.58, 3.78, n - .018, n + .018, *q, plastic, .005) for q in ((.8, .88), (-3.6, -3.52)) for n in np.arange(-.7, .9, .22)]
    ears = [boss(bank(s, 3.66, n, z), up, .1, .17, plastic) for n, z in COVER_BOLTS[s]]
    CYL_BOLT = -.28 * s                                      # a coil's bolt is behind it on the left, in front of it on the right
    ears += [boss(bank(s, COIL + .1, .2, z + CYL_BOLT), up, .085, .35, plastic) for z in CYL]
    # the two solenoids of the camshaft timing: each connector stands up through a seal in its ring
    plugs_ = [flange(bank(s, 4.3, 0, VCT_Z), up, out, [(0, .22), (0, -.22)], .24, .1, plastic)]
    plugs_ += [disc(bank(s, 4.4, n, VCT_Z), up, [(0, .2), (.05, .2), (.05, .16), (-.0, .15), (-.0, .01)], black, 28) for n in VCT_N]
    for o in plugs_:
        for n in VCT_N:
            cut(o, rod(bank(s, 4.1, n, VCT_Z), bank(s, 4.7, n, VCT_Z), .095, plastic, 24), first='MANIFOLD')
    if s < 0:                                                # the oil separator of the right cover, and the bosses of its two camshaft sensors at the rear
        plugs_.append(dome(-.3, .12, 4.46, -.6, .68, .1))
        plugs_ += [boss(bank(s, TOP + .05, n, CMP_Z), up, .12, .2, plastic) for n in CMP_N]
    put('cam_cover' + side, *shell_, *fine, *ears, *plugs_, twin=False)
    put('cam_cover_bolts' + side, *[head_bolt(s, 3.66, n, z, .055, .3) for n, z in COVER_BOLTS[s]], twin=False)
    # the gasket sits in a groove of the cover, on the rim of the head
    put('cam_cover_gasket' + side, cut(slab(s, SEAT - .008, SEAT + .012, -.93, 1.01, -3.56, .85, rubber, .02), slab(s, SEAT - .1, SEAT + .1, -.85, .93, -3.48, .77, rubber, .02), first='MANIFOLD'), twin=False)
    # ---- the solenoids below: a can across the bank, its spool going back into its bore, and an ear with one bolt below it
    sol = []
    for n in VCT_N:
        sol += [rod(bank(s, VCT_H, n, VCT_Z + .16), bank(s, VCT_H, n, VCT_Z - .16), .15, steel, 28), rod(bank(s, VCT_H, n, VCT_Z - .16), bank(s, VCT_H, n, VCT_Z - .62), .085, zinc, 20),
                *[rod(bank(s, VCT_H, n, z - .02), bank(s, VCT_H, n, z + .02), .09, dark, 20) for z in (VCT_Z - .3, VCT_Z - .45)],
                rod(bank(s, VCT_H, n, VCT_Z), bank(s, 4.38, n, VCT_Z), .075, plug_black, 20), brick(bank(s, 4.38, n, VCT_Z), up, (0, 0, 1), .13, .1, .15, plug_grey),
                flange(bank(s, VCT_H - .2, n, VCT_Z + .1), (0, 0, 1), up, [(0, 0), (0, .12)], .06, .05, steel, holes=[(0, 0)])]
    put('vct_solenoids' + side, *sol, twin=False)
    put('vct_solenoid_bolts' + side, *[bolt(bank(s, VCT_H - .2, n, VCT_Z + .15), (0, 0, 1), .045, .53) for n in VCT_N], twin=False)
    if s < 0:                                                # the two camshaft sensors, each with one bolt in front of it
        put('cam_sensors', *[q for n in CMP_N for q in (brick(bank(s, TOP + .05, n, CMP_Z), up, out, .14, .14, .12, plug_black), brick(bank(s, TOP + .12, n, CMP_Z), out, up, .13, .11, .24, plug_black),
                                                        flange(bank(s, TOP + .1, n, CMP_Z + .07), up, (0, 0, 1), [(0, 0), (0, .09)], .05, .03, plug_black))], twin=False)
        put('cam_sensor_bolts', *[bolt(bank(s, TOP + .13, n, CMP_Z + .16), up, .04, .1) for n in CMP_N], twin=False)

# ---- the front cover: a ribbed plate with a boss at each of its 22 bolts, flat on top for the covers of the camshafts
TOPS = lambda h, n: tuple(bank(1, h, n, 0)[:2] - np.array([0, CRANK]))
EDGE = [(0, -1.39), (.5, -1.38), (1.0, -1.2), (1.18, -1.0), (1.27, -.55), (1.6, -.02), (1.84, .62), (1.74, 1.36), (2.02, 1.8), TOPS(3.38, 1.06), TOPS(SEAT, 1.05), TOPS(SEAT, -.97), TOPS(3.36, -.99), (.5, 2.72), (.26, 2.52), (0, 2.5)]
FACE_Z = .85                                                 # where pump, tensioner and thermostat housing bolt on
GEN = (2.85, CRANK + 1.05)                                   # the generator, on the driver's side
GEN_EAR = [(1.73, GEN[1] - .07), (2.25, GEN[1] - .07)]         # its stud and its bolt, through the ear at its foot
both_ways = lambda P: P + [(-x, y) for x, y in P[::-1]][1:-1]
inner = [(x * .93, .9 + (y - .9) * .95) for x, y in EDGE]
plate = [rail(round_off(both_ways(EDGE), .1), .0, .34), rail(round_off(both_ways(inner), .1), .2, .62)]
plate += [slab(s, 3.34, SEAT, -.97, 1.05, .0, .86, cast, .03) for s, _ in SIDES]
pocket = [(x * .9, .9 + (y - .9) * .92) for x, y in EDGE]          # hollow behind, where the timing chains run
for o in plate:
    cut(o, rail(round_off(both_ways(pocket), .1), -.05, .42, dark), first='MANIFOLD')
    for s, _ in SIDES:                                       # and round the big sprockets of the intake phasers, up at the heads
        cut(o, rod((*bank(s, CAM_H, CAM_N['intake'], 0)[:2], -.05), (*bank(s, CAM_H, CAM_N['intake'], 0)[:2], .42), .58, dark, 40), first='MANIFOLD')
HOLES = [TOPS(3.27, -.86), (.3, 2.66), TOPS(3.24, .96), (1.92, 1.86), (1.64, 1.36), (1.72, .62), (1.5, .06), (1.13, -.555), (1.04, -1.03), (.38, -1.25)]
HOLES = [(s * x, y) for s in (1, -1) for x, y in HOLES] + [(.42, .78), (-.98, 2.6)]
plate += [boss((x, CRANK + y, .74), (0, 0, 1), .125, .44) for x, y in HOLES]
web = lambda a, b, z=.66, w=.07: bar((a[0], CRANK + a[1]), (b[0], CRANK + b[1]), w, z - .1, z + .07, cast)
plate += [web(*q) for q in (((-.5, .55), (-1.55, 1.3)), ((-.42, .7), (-1.75, 2.2)), ((-.3, .78), (-.98, 2.6)), ((-1.64, 1.36), (-.98, 2.6)), ((-.98, 2.6), (-.86, 3.2)), ((-.6, .2), (-1.5, .06)), ((.6, .1), (1.5, .06)), ((.5, .5), (1.64, 1.36)), ((1.64, 1.36), (1.2, 2.7)), ((1.92, 1.86), (1.5, 2.85)), ((-.5, -.3), (-1.13, -.555)), ((.5, -.3), (1.13, -.555)))]
plate += [web((-.93, -.56), (.93, -.56), .69, .13)]           # the bar below the crankshaft
plate += [rod((0, CRANK, .3), (0, CRANK, .74), .78, cast, 48), rod((0, CRANK, .5), (0, CRANK, FACE_Z), .56, cast, 40)]
plate += [rail(round_off([(-.72, 1.05), (.72, 1.05), (.86, 1.9), (.7, 2.55), (.98, 2.62), (.98, 3.32), (-.52, 3.32), (-.52, 2.62), (-.7, 2.5), (-.86, 1.8)], .18), .3, FACE_Z - .1), rod((0, CRANK + 1.85, .4), (0, CRANK + 1.85, FACE_Z), .78, cast, 44)]
plate += [rod((1.6, CRANK + .7, .3), (1.6, CRANK + .7, .83), .36, cast, 30), disc((1.02, CRANK + .34, .62), (0, 0, 1), [(0, .3), (.06, .28), (.06, .01)], cast, 30)]
plate += [rod((*GEN_EAR[1], .0), (*GEN_EAR[1], .3), .12, cast, 20)]             # the boss of the generator bolt, outside the edge
put('front_cover', *plate, twin=False)
put('front_cover_bolts', *[bolt((x, CRANK + y, .74), (0, 0, 1), .065, .84) for x, y in HOLES], twin=False)        # through the cover, into the block and the heads
put('crank_seal', disc((0, CRANK, FACE_Z), (0, 0, 1), [(-.02, .46), (.01, .46), (.01, .37), (-.04, .36)], black, 36), twin=False)

# ---- ignition: a coil on each cylinder
for s, side in SIDES:
    coils, boots, screws, plugs, conns = [], [], [], [], []
    d = bank_dir(s, 1, 0)
    for z in CYL:
        p = bank(s, COIL, 0, z)
        a, b, e = d, bank_dir(s, 0, 1), V(0, 0, 1)
        k = -.28 * s
        coils += [disc(p, d, [(-.1, .17), (.01, .17), (.01, .27), (.1, .27), (.13, .24), (.13, .2), (.26, .19), (.29, .15), (.3, .01)], plastic, 32), flange(p + d * .1, d, b, [(0, 0), (0, .1)], .2, .1, plastic),
                  loft('tool', [[tuple(p + d * h + b * n + e * w) for w, h in round_off(rect(-.13, .13, .04, .22), .04)] for n in (.1, .46)], plastic), beam([p + d * .13, p + d * .13 + b * .2 + e * k], .18, .05, plastic), rod(p + d * .1 + b * .2 + e * k, p + d * .17 + b * .2 + e * k, .1, plastic, 20)]
        conns += [brick(p + d * .13 + b * .42, b, d, .2, .17, .28, plug_black), brick(p + d * .23 + b * .46, b, d, .09, .05, .18, plug_grey)]
        boots += [rod(p - d * .85, p - d * .08, .11, rubber, 20), rod(p - d * .92, p - d * .8, .13, rubber, 20)]
        screws += bolt(p + d * .17 + b * .2 + e * k, d, .055, .4)
        q = bank(s, 3.06, 0, z)
        plugs += [disc(q, d, [(-.42, .05), (-.4, .062), (-.02, .062), (0, .11), (.05, .11)], zinc, 20), tube('tool', [q + d * .05, q + d * .17], .1, zinc, sides=6), disc(q + d * .17, d, [(0, .075), (.05, .065), (.3, .05), (.31, .03)], white, 16), rod(q + d * .46, q + d * .53, .028, zinc, 10),
                  tube('tool', [q - d * .42 + b * .045, q - d * .48 + b * .045, q - d * .5 + b * .0], .012, zinc, sides=6)]
    put('coils' + side, *coils, twin=False)
    put('coil_boots' + side, *boots, twin=False)
    put('coil_bolts' + side, *screws, twin=False)
    put('spark_plugs' + side, *plugs, twin=False)
    loom = [tuple(bank(s, h, n, z)) for h, n, z in ((3.86, 1.0, -3.3), (3.97, .96, -2.9), (3.97, .96, -.75), (3.86, 1.02, -.45))]      # along the outside of the cover, as the plugs point that way
    put('coil_connectors' + side, *conns, tube('tool', loom, .055, plug_black, sides=10), *[tube('tool', [bank(s, COIL + .13, .68, z), bank(s, COIL + .08, .84, z), bank(s, 3.99, .95, z - .1)], .035, plug_black, sides=8) for z in CYL], twin=False)

# ---- intake manifold on top, its throttle at the front
IN_Y = CRANK + 3.87
# the chamber over the valley, and the long neck from it to the throttle
SECTION = [(-3.0, .8, .8), (-2.85, 1, 1), (-1.0, 1, 1), (-.72, .9, .97), (-.42, .64, .9), (-.1, .52, .86), (.15, .48, .84)]
hull_ = lambda k, q: [(x * k, IN_Y + .04 + (y - .04) * q) for x, y in round_off(rect(-1.0, 1.0, -.42, .5), .34, 8)]
size_at = lambda z: [np.interp(z, [a for a, *_ in SECTION], [q[i] for q in SECTION]) for i in (1, 2)]
plenum = loft('tool', [[(x, y, z) for x, y in hull_(k, q)] for z, k, q in SECTION], plastic)
runners = []
for s, side in SIDES:
    for z in CYL:                                            # each runner leaves the top of the chamber, bends over its edge and ends in a flange on its port
        z_ = min(z, -.92)
        way = [V(s * .4, IN_Y + .3, z_), V(s * .82, IN_Y + .33, z_), V(s * 1.15, IN_Y + .02, (z + z_) / 2), bank(s, 3.4, -1.12, z), bank(s, 2.97, -.95, z)]
        runners.append(tube('tool', way, [.24, .3, .3, .27, .25], plastic, sides=22))
        for i, t in ((0, .7), (1, .15), (1, .5), (1, .85), (2, .35)):      # ribs around the bend
            a, b = way[i], way[i + 1]
            runners.append(tube('tool', [a + (b - a) * t - (b - a) / np.linalg.norm(b - a) * .02, a + (b - a) * t + (b - a) / np.linalg.norm(b - a) * .02], .325, plastic, sides=22, bend=False))
INTAKE_BOLTS = [(s * x, z) for s in (1, -1) for x, z in ((.72, -2.93), (.72, -2.12), (.72, -1.26), (.66, -.3))]
fins = [loft('tool', [[(x, y, z + d) for x, y in hull_(size_at(z)[0] + .035, size_at(z)[1] + .07)] for d in (-.02, .02)], plastic) for z in (-2.8, -2.39, -2.12, -1.85, -1.34, -1.08, -.72, -.42, -.2, .02)]
for i in (18, 22, 24, 28):                                   # and the long ones that cross them, over the top
    fins.append(tube('tool', [(*hull_(k + .01, q + .02)[i], z) for z, k, q in SECTION[1:]], .035, plastic, sides=8))
fins += [rod((x, IN_Y - .2, z), (x, IN_Y + .52, z), .12, plastic, 18) for x, z in INTAKE_BOLTS]
for z in (-1.34, -2.12):                                     # the two deep wells on the middle line
    well = tube('tool', [(0, IN_Y + .3, z), (0, IN_Y + .58, z)], .19, plastic, sides=6)
    fins.append(cut(well, rod((0, IN_Y + .42, z), (0, IN_Y + .8, z), .1, dark, 20), first='MANIFOLD'))
fins += [soft_box((-.16, IN_Y + .5, -2.72), (.16, IN_Y + .62, -2.44), .04, plastic), *plug((.1, IN_Y + .57, -2.58), (1, 0, 0), (0, 1, 0), .15, .1, .18)]          # the pressure sensor
neck = [disc((0, IN_Y + .02, .1), (0, 0, 1), [(0, .42), (.3, .42), (.3, .48), (.42, .48)], plastic, 32), *[box((min(a, b), IN_Y - .55, .16), (max(a, b), IN_Y - .3, .42), plastic) for a, b in ((-.3, -.24), (.24, .3))]]
put('intake_manifold', plenum, *runners, *fins, *neck, twin=False)
put('intake_bolts', *[bolt((x, IN_Y + .52, z), (0, 1, 0), .06, .5) for x, z in INTAKE_BOLTS], twin=False)
ports = [(bank(s, 2.97, -.95, z), bank(s, 2.97, -.95, z) - bank(s, 3.4, -1.12, z)) for s, _ in SIDES for z in CYL]      # one gasket on each port, where its runner meets the head
put('intake_gaskets', *[disc(p, d, [(-.02, .27), (.0, .27), (.0, .19), (-.02, .19)], rubber, 24) for p, d in ports], twin=False)
LUGS = [(.38 * a, IN_Y + .02 + .38 * b) for a in (1, -1) for b in (1, -1)]
throttle = [disc((0, IN_Y + .02, .52), (0, 0, 1), [(0, .46), (.09, .46), (.1, .41), (.4, .41), (.42, .44), (.5, .44), (.5, .4), (.62, .4), (.62, .34), (.05, .33), (.04, .01)], alu, 36), *[rod((x, y, .52), (x, y, .66), .1, alu, 18) for x, y in LUGS], *[bolt((x, y, .66), (0, 0, 1), .05, .2) for x, y in LUGS],
            disc((0, IN_Y + .02, .74), (0, 0, 1), [(0, .325), (.02, .325)], m.material('throttle_plate', (.55, .47, .3), .8, .35), 32), rod((-.47, IN_Y + .02, .76), (.47, IN_Y + .02, .76), .035, steel, 12),
            soft_box((.38, IN_Y - .3, .56), (.56, IN_Y + .34, .98), .05, alu), soft_box((.54, IN_Y - .28, .58), (.8, IN_Y + .32, .96), .07, plastic), rod((.5, IN_Y - .36, .77), (.5, IN_Y - .08, .77), .17, alu, 22), *plug((.68, IN_Y - .26, .78), (.3, -1, 0), (0, 0, 1), .22, .13, .2)]
put('throttle_body', *throttle, twin=False)
put('fuel_rails', *[tube('tool', [bank(s, 3.2, -1.18, -3.2), bank(s, 3.2, -1.18, -.2)], .09, steel, sides=14) for s, _ in SIDES], *[q for s, _ in SIDES for z in CYL for k in (.12, .49) for q in (rod(bank(s, 2.8, -.98, z + k), bank(s, 3.18, -1.02, z + k), .065, steel, 12), *bolt(bank(s, 3.18, -1.02, z + k), bank_dir(s, 1, -.1), .05, .4))], *[rod(bank(s, 3.2, -1.18, z + .3) - bank_dir(s, .14, -.1), bank(s, 3.2, -1.18, z + .3) + bank_dir(s, .1, -.1), .12, steel, 16) for s, _ in SIDES for z in CYL],
    tube('tool', [bank(1, 3.2, -1.18, -3.2), (1.1, CRANK + 3.0, -3.55), (.0, CRANK + 2.95, -3.66), (-1.1, CRANK + 3.0, -3.55), bank(-1, 3.2, -1.18, -3.2)], .07, steel, sides=10), twin=False)
PUMP = bank(1, TOP + .04, PUMP_N, PUMP_Z)
pu, pn = bank_dir(1, 1, 0), bank_dir(1, 0, 1)
pump = [flange(PUMP, pu, (0, 0, 1), [(0, .38), (0, -.38), (.1, 0), (-.1, 0)], .15, .07, alu), disc(PUMP, pu, [(.05, .27), (.14, .27), (.15, .23), (.36, .23), (.37, .17), (.45, .16), (.46, .01)], alu, 32),
        rod(PUMP + pu * .24, PUMP + pu * .24 - pn * .36, .09, alu, 18), *plug(PUMP + pu * .26 + V(0, 0, -.2), (0, 0, -1), pu, .14, .11, .16)]
put('fuel_pump', *pump, twin=False)
put('fuel_pump_bolts', *[bolt(PUMP + pu * .07 + V(0, 0, z), pu, .06, .3) for z in (-.38, .38)], twin=False)
# the high-pressure tube from the pump down to the left rail, with its flare nut at the pump
put('hp_fuel_tube', tube('tool', [PUMP + pu * .24 - pn * .3, PUMP + pu * .24 - pn * .4], .1, zinc, sides=6),
    tube('tool', [PUMP + pu * .24 - pn * .36, PUMP + pu * .24 - pn * .5, bank(1, 3.7, -1.3, PUMP_Z + .05), bank(1, 3.22, -1.2, PUMP_Z + .1)], .05, steel, sides=10), twin=False)
# below the pump: a thin mounting plate with a bolt of its own, toward the valley, and the roller tappet in its bore
PLATE = PUMP - pu * .02
put('fuel_pump_plate', flange(PLATE, pu, (0, 0, 1), [(0, .38), (0, -.38), (.3, 0)], .14, .02, steel, holes=[(0, .38), (0, -.38)], bore=.12), twin=False)
put('fuel_pump_plate_bolt', bolt(spot(PLATE, pu, (0, 0, 1), .3, 0) + pu * .02, pu, .045, .25), twin=False)
put('fuel_pump_tappet', rod(PUMP - pu * .5, PUMP - pu * .05, .1, steel, 24), rod(PUMP - pu * .5, PUMP - pu * .56, .06, steel, 16), twin=False)
put('fuel_pump_shield', soft_box(PUMP + V(-.3, .1, -.3), PUMP + V(.42, .66, .3), .1, black), twin=False)
# the crankcase vent from the left cover to the air pipe, with a quick connector at each end
VENT = [bank(1, 4.2, .55, -.45), bank(1, 4.5, .6, -.35), (3.05, CRANK + 4.35, .8), (3.26, CRANK + 3.75, 2.15), (3.2, CRANK + 3.72, 2.35)]
put('vent_tube', tube('tool', VENT, .12, plastic), rod(VENT[0], VENT[1], .17, blue_clip, 18), rod(mean(VENT[2], VENT[3], .6), VENT[3], .17, blue_clip, 18), twin=False)
foot_ = bank(1, 4.3, -.42, -.06)                             # the filler stands upright on the back of the tall box
cap, uy = V(foot_[0], CRANK + 4.82, foot_[2]), V(0, 1, 0)
put('oil_filler_cap', disc(cap, uy, [(foot_[1] - .12 - cap[1], .19), (foot_[1] + .1 - cap[1], .17), (-.05, .17), (-.05, .2), (.1, .2), (.1, .28), (.13, .3), (.25, .3), (.29, .24), (.3, .01)], black, 32), brick(cap + uy * .28, uy, (.6, 0, 1), .1, .46, .1, black), *[rod(cap + V(.3 * math.cos(a), .11, .3 * math.sin(a)), cap + V(.3 * math.cos(a), .24, .3 * math.sin(a)), .022, black, 8) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], twin=False)
DIP = [V(1.75, CRANK - .32, -.35), V(1.95, CRANK - .3, -.35), V(2.1, CRANK + .5, -.2), V(2.35, CRANK + 1.25, .05), bank(1, 3.2, 1.32, .12), bank(1, 3.75, 1.3, -.3), bank(1, 4.35, 1.26, -.62)]
dip_yellow = m.material('dipstick', (.9, .6, .02), .05, .4)
dd = (DIP[-1] - DIP[-2]) / np.linalg.norm(DIP[-1] - DIP[-2])
put('dipstick', tube('tool', DIP, .06, steel, sides=10), disc(DIP[-1], dd, [(0, .1), (.1, .1), (.1, .13), (.2, .11)], dip_yellow, 16), tube('tool', [DIP[-1] + dd * (.3 + .15 * math.sin(a)) + V(0, 0, 1) * .13 * math.cos(a) * .9 + V(0, .4, 0) * 0 for a in np.linspace(-math.pi / 2, 1.42 * math.pi, 20)], .035, dip_yellow, sides=8), twin=False)
# the plastic cover: it hangs over both banks, with an arch for the throttle, a well for the oil filler and a notch beside it
lid_y = CRANK + 4.75
def lid(x_off, y_off, ends):
    half = [(0, .34), (1.25, .31), (1.5, .2), (2.42, -.3), (2.78, -.74), (2.86, -1.08)]
    P = round_off(half + [(-x, y) for x, y in half[::-1]][:-1], .2, 6)
    return loft('tool', [[(x * k * (1 - x_off / 2.8), lid_y + y * (1 if y < -.7 else k) - y_off - d, z) for x, y in P] for z, k, d in ends], plastic)
cover = lid(0, 0, [(-3.0, .9, .2), (-2.93, .96, .08), (-2.78, 1, 0), (.28, 1, 0), (.44, .97, .07), (.52, .92, .2)])
cut(cover, lid(.09, .08, [(-2.9, .95, .1), (-2.75, 1, 0), (.26, 1, 0), (.43, .95, .1)]))
cut(cover, lid(.09, .5, [(-2.9, 1, .2), (.43, 1, .2)]))                                  # open below
for a, b in [((min(s * 1.82, s * 2.66), 9.8, .36), (max(s * 1.82, s * 2.66), 10.42, .6)) for s in (1, -1)] + [((.55, 10.3, -3.1), (1.75, 11.0, -2.84))]:
    cut(cover, box(a, b, plastic), first='MANIFOLD')        # where the wires pass under its edge
arch_ = [(1.0, IN_Y - 1)] + [(1.0 * math.cos(a), IN_Y + .0 + .68 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(-1.0, IN_Y - 1)]
cut(cover, prism(arch_, 'z', .1, 1.2, plastic))
cut(cover, prism(round_off(rect(-.86, -.28, CRANK + 3, CRANK + 4.28), .12), 'x', 2.2, 4, plastic))
for x in (-.96, .96):                                        # three sunken windows on each side
    for z in (-2.2, -1.6, -1.0):
        cut(cover, prism(round_off(rect(x - .2, x + .2, z - .22, z + .22), .06), 'y', lid_y + .25, lid_y + 1, dark))
WELL = V(cap[0], 0, cap[2])
ring_ = cut(rod(WELL + V(0, lid_y - .72, 0), WELL + V(0, lid_y + .1, 0), .47, plastic, 40), rod(WELL + V(0, lid_y - 1, 0), WELL + V(0, lid_y + 1, 0), .4, plastic, 40), first='MANIFOLD')
cut(cover, rod(WELL + V(0, lid_y - 1.2, 0), WELL + V(0, lid_y + 1, 0), .44, plastic, 40))
crest = [soft_box((-.62, lid_y + .28, -2.6), (.62, lid_y + .385, -.3), .05, plastic)] + [soft_box((x - .03, lid_y + .36, -2.5), (x + .03, lid_y + .43, -1.25), .02, plastic) for x in np.linspace(-.48, .48, 9)]
posts = [rod((s * .72, IN_Y + .6, z), (s * .72, lid_y + .2, z), .1, rubber, 16) for s in (1, -1) for z in (-2.5, -.95)]
shapes.LETTERS.update({'C': [[(1, 1), (0, 1, 1), (0, 0, 1), (1, 0)]], 'B': [[(.1, .5), (1, .5, 1), (1, 1, 1), (0, 1), (0, 0), (1, 0, 1), (1, .42)]], 'S': [[(1, 1), (0, 1, 1), (0, .5, 1), (1, .5, 1), (1, 0, 1), (0, 0)]], 'L': [[(0, 1), (0, 0), (1, 0)]],
                       'V': [[(0, 1), (.5, 0), (1, 1)]], '6': [[(1, 1), (0, 1, 1), (0, 0, 1), (1, 0, 1), (1, .5, 1), (.1, .5)]], '3': [[(0, 1), (1, 1, 1), (1, 0, 1), (0, 0)], [(.3, .5), (.9, .5)]]})
letter_white = m.material('letter', (.8, .8, .8), .1, .4)


def lettering(text, p, up, out, w, h, stroke, gap=.3):
    """A word that reads from the front of the truck to the rear, on a face at p."""
    o = word(text, lambda a, b: (a, b), w, h, stroke, 'z', -.02, .012, gap, letter_white)
    up, out = V(*up) / np.linalg.norm(V(*up)), V(*out) / np.linalg.norm(V(*out))
    for v in o.data.vertices:                                # Blender's x, -z, y
        v.co = at(*(V(*p) + V(0, 0, -1) * v.co.x + up * v.co.z + out * -v.co.y))
    return recolor(o, letter_white)


slope = V(-.92, .5, 0)
text = [lettering('V6', (.18, lid_y + .387, -.72), (-1, 0, 0), (0, 1, 0), .24, .36, .075), lettering('3', (-.3, lid_y + .387, -.55), (-1, 0, 0), (0, 1, 0), .13, .2, .035), lettering('5L', (-.3, lid_y + .387, -.87), (-1, 0, 0), (0, 1, 0), .13, .2, .035), box((-.235, lid_y + .36, -.685), (-.2, lid_y + .4, -.65), letter_white),
        lettering('ECOBOOST', (1.86, lid_y + .005, -1.75), slope, (.5, .92, 0), .15, .2, .035)]
put('engine_cover', cover, ring_, *crest, *posts, *text, twin=False)

# ---- lubrication: the filter on its cooler, left front
FIL = V(2.24, CRANK - .62, -.5)                              # the filter screws on from the front
fd = V(.1, -.1, 1) / np.linalg.norm(V(.1, -.1, 1))
fu = V(0, 1, .1)
plate_ = lambda a, b, k, mat: flange(FIL + fd * a, fd, fu, [(-.2, .16), (.2, .16), (.2, -.16), (-.2, -.16)], .26 * k, b - a, mat)
put('oil_filter_adapter', soft_box((1.55, CRANK - .5, -1.15), (1.96, CRANK + .5, -.3), .08, cast), tube('tool', [(1.75, CRANK - .2, -.75), (2.05, CRANK - .5, -.68), FIL], [.26, .27, .3], cast, sides=20), plate_(-.08, .02, 1, cast), *[bolt((1.96, y, z), (1, 0, 0), .055, .4) for y, z in ((CRANK + .38, -1.0), (CRANK + .38, -.45), (CRANK - .38, -1.02))], twin=False)
stubs = [spot(FIL + fd * .3, fd, fu, .36 * 0 - .4, y) for y in (.18, -.18)]
side_ = V(1, 0, .25) / np.linalg.norm(V(1, 0, .25))
put('oil_cooler', *[plate_(.02 + k * .075, .02 + k * .075 + .05, 1, alu) for k in range(6)], plate_(.03, .44, .92, steel), plate_(.44, .5, .9, alu), rod(FIL + fd * .4, FIL + fd * .57, .3, alu, 32), *[rod(FIL + fd * .26 + V(0, y, 0) + side_ * .3, FIL + fd * .26 + V(0, y, 0) + side_ * .78, .085, black, 18) for y in (.17, -.17)], *[rod(FIL + fd * .26 + V(0, y, 0) + side_ * .7, FIL + fd * .26 + V(0, y, 0) + side_ * .75, .1, black, 18) for y in (.17, -.17)], twin=False)
F0 = FIL + fd * .57
put('oil_filter', disc(F0, fd, [(0, .3), (.03, .385), (.1, .39), (.78, .39), (.9, .36), (.96, .28), (.97, .01)], m.material('filter', (.75, .76, .78), .3, .35), 40), *[rod(F0 + fd * .8 + V(math.cos(a), math.sin(a), 0) * .375, F0 + fd * .93 + V(math.cos(a), math.sin(a), 0) * .345, .03, m.material('filter', (.75, .76, .78), .3, .35), 8) for a in np.linspace(0, 2 * math.pi, 15, endpoint=False)], twin=False)

# ---- the front drive
start('front')
BELT_Z, AC_Z = 1.72, 1.3
WP, TEN = (0, CRANK + 1.85), (1.98, CRANK + .18)
wheel = [pulley((0, CRANK, BELT_Z), .85, .5, black, 6, .3, .2), pulley((0, CRANK, AC_Z), .8, .3, black, 4)]
for k in range(3):                                           # three spokes: the windows between them go all the way through
    a = np.radians(90 + 120 * k + np.linspace(-42, 42, 12))
    window = round_off([(.56 * math.cos(q), .56 * math.sin(q)) for q in a] + [(.33 * math.cos(q), .33 * math.sin(q)) for q in a[::-1]], .03, 3)
    for o in wheel:
        cut(o, rail(window, 1.0, 2.2, dark), first='MANIFOLD')
put('crank_pulley', *wheel, rod((0, CRANK, .8), (0, CRANK, BELT_Z + .08), .28, steel, 32), twin=False)
put('crank_pulley_bolt', disc((0, CRANK, BELT_Z + .08), (0, 0, 1), [(0, .24), (.05, .24)], zinc, 28), bolt((0, CRANK, BELT_Z + .13), (0, 0, 1), .15, .6), twin=False)
put('accessory_belt', belt([(0, CRANK, .85, 1), (*TEN, .36, -1), (*GEN, .3, 1), (*WP, .72, 1)], BELT_Z, .42), twin=False)
put('ac_belt', belt([(0, CRANK, .8, 1), (*WP, .01, 1), (*AC, .58, 1)][::2], AC_Z, .26), twin=False)
ten = [pulley((*TEN, BELT_Z), .36, .44, black, 1, .12), bolt((*TEN, BELT_Z + .22), (0, 0, 1), .1, .3), tube('tool', [(*TEN, 1.3), (1.6, CRANK + .7, 1.28)], [.24, .3], alu, .14), disc((1.6, CRANK + .7, .83), (0, 0, 1), [(0, .32), (.52, .32), (.56, .25)], alu, 32)]
ten += [disc((*TEN, BELT_Z + .1), (0, 0, 1), [(0, .2), (.05, .2)], steel, 24), *[bar((TEN[0] + .2 * math.cos(a), TEN[1] + .2 * math.sin(a)), (TEN[0] + .31 * math.cos(a), TEN[1] + .31 * math.sin(a)), .03, BELT_Z + .09, BELT_Z + .15, black) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]]
put('belt_tensioner', *ten, twin=False)
put('tensioner_bolts', *[bolt((1.6 + dx, CRANK + .7 + dy, 1.0), (0, 0, 1), .07, .5) for dx, dy in ((-.42, -.1), (.1, .42))], twin=False)
bells = [disc((*GEN, .12), (0, 0, 1), [(0, .36), (.05, .5), (.14, .6), (.24, .63), (.5, .63)], alu, 48), disc((*GEN, .86), (0, 0, 1), [(0, .63), (.3, .63), (.4, .58), (.47, .46), (.5, .25), (.66, .16)], alu, 48)]
for k, o in enumerate(bells):                                # air slots all around both ends, and in the faces
    for i in range(20):
        a = 2 * math.pi * i / 20
        d, c = V(math.cos(a), math.sin(a), 0), V(*GEN, 0)
        cut(o, brick(c + d * .5 + V(0, 0, (.4, 1.0)[k]), d, (0, 0, 1), .085, .3, .3, dark), first='MANIFOLD')
        if not i % 2:
            cut(o, brick(c + d * .42 + V(0, 0, (.1, 1.2)[k]), (0, 0, 1), d, .09, .15, .25, dark), first='MANIFOLD')
gen = [*bells, disc((*GEN, .6), (0, 0, 1), [(0, .645), (.28, .645)], m.material('stator', (.05, .05, .055), .5, .5), 48), disc((*GEN, .3), (0, 0, 1), [(0, .5), (.95, .5)], copper, 32), pulley((*GEN, BELT_Z), .3, .44, black, 6, .12)]
gen += [rod((GEN[0] + .64 * math.cos(a), GEN[1] + .64 * math.sin(a), .5), (GEN[0] + .64 * math.cos(a), GEN[1] + .64 * math.sin(a), 1.02), .075, alu, 14) for a in np.radians([35, 125, 215, 305])]
put('generator', *gen, box((1.65, GEN[1] - .18, .3), (2.38, GEN[1] + .05, .8), alu), soft_box((GEN[0] - .2, GEN[1] + .5, .15), (GEN[0] + .25, GEN[1] + .8, .5), .05, plastic), twin=False)
put('generator_stud', rod((*GEN_EAR[0], .25), (*GEN_EAR[0], .95), .045, zinc, 12), tube('tool', [(*GEN_EAR[0], .8), (*GEN_EAR[0], .86)], .08, zinc, sides=6), twin=False)   # a hex collar at the ear
put('generator_bolt', bolt((*GEN_EAR[1], .8), (0, 0, 1), .08, .75), twin=False)
# the coolant pump, bolted to the front cover, and its pulley
wp = flange((*WP, .85), (0, 0, 1), (0, 1, 0), [(.62 * math.cos(a), .62 * math.sin(a)) for a in np.radians([20, 75, 130, 180, 235, 285, 335])], .15, .14, alu)
volute = [tube('tool', [(*(np.array(WP) + np.array([math.cos(a), math.sin(a)]) * (.44 - .03 * k)), 1.03) for k, a in enumerate(np.linspace(2.2, 7.4, 16))], list(np.linspace(.12, .2, 16)), alu, sides=14, bend=False), disc((*WP, .95), (0, 0, 1), [(0, .5), (.2, .48), (.32, .2), (.62, .18), (.63, .3), (.69, .3)], alu, 36),
          tube('tool', [(.45, CRANK + 2.15, 1.05), (.55, CRANK + 2.55, 1.05), (.42, CRANK + 2.95, 1.08)], [.2, .2, .22], alu)]
put('water_pump', wp, *volute, twin=False)
put('water_pump_gasket', tube('tool', [(WP[0] + .6 * math.cos(a), WP[1] + .6 * math.sin(a), .852) for a in np.linspace(0, 2 * math.pi - .05, 40)], .03, orange, sides=8, bend=False), twin=False)
put('water_pump_bolts', *[bolt((WP[0] + .66 * math.cos(a), WP[1] + .66 * math.sin(a), .99), (0, 0, 1), .06, .5) for a in np.radians([20, 75, 130, 180, 235, 285, 335])], twin=False)
pl = pulley((*WP, BELT_Z), .72, .44, black, 6, .3, .26)
put('water_pump_pulley', pl, twin=False)
put('water_pump_pulley_bolts', *[bolt((WP[0] + .3 * math.cos(a), WP[1] + .3 * math.sin(a), 1.68), (0, 0, 1), .07, .25) for a in np.radians([45, 135, 225, 315])], twin=False)
# the new pump of the repair kit has a pulley with three bolts. It only shows in the steps that fit it
put('water_pump_pulley_new', pulley((*WP, BELT_Z), .72, .44, zinc, 6, .3, .26), twin=False)
put('water_pump_pulley_bolts_new', *[bolt((WP[0] + .3 * math.cos(a), WP[1] + .3 * math.sin(a), 1.68), (0, 0, 1), .07, .25) for a in np.radians([90, 210, 330])], twin=False)
# the thermostat housing above it, with four necks, and the thermostat under its inlet on the left
TH = V(.35, CRANK + 2.98, 1.05)
body = [soft_box(TH + V(-.75, -.3, -.28), TH + V(.55, .3, .3), .12, alu), flange(TH + V(-.1, 0, -.3), (0, 0, 1), (0, 1, 0), [(-.72, .3), (.6, .3), (.6, -.3), (-.72, -.3)], .12, .1, alu)]
necks = [((-.5, .05, .1), (-1.2, .2, .55), .22), ((-.6, -.12, -.05), (-1.15, -.2, -.15), .13), ((.35, .2, .0), (.75, .62, .1), .1)]
for a, b, r in necks:                                        # upper radiator hose, heater, degas bottle
    d = V(*b) - V(*a)
    body += [rod(TH + V(*a), TH + V(*b), r, alu, 24), rod(TH + V(*b) - d * .16, TH + V(*b) - d * .05, r + .035, alu, 24)]
put('thermostat_housing', *body, rod(TH + V(-.1, 0, -.35), TH + V(-.1, 0, -.2), .25, alu, 24), twin=False)
put('thermostat_housing_bolts', *[bolt(TH + V(-.1 + x, y, -.2), (0, 0, 1), .06, .5) for x, y in ((-.72, .3), (.6, .3), (.6, -.3), (-.72, -.3))], twin=False)
put('thermostat_housing_gasket', tube('tool', [TH + V(-.1 + .3 * math.cos(a), .3 * math.sin(a), -.31) for a in np.linspace(0, 2 * math.pi - .05, 30)], .03, orange, sides=8, bend=False), twin=False)
TS = TH + V(.55, -.02, .02)                                  # the thermostat's seat, facing left
put('thermostat', disc(TS, (1, 0, 0), [(-.3, .1), (-.24, .16), (-.02, .2), (0, .29), (.03, .29), (.04, .2), (.14, .12), (.2, .04)], copper, 28), helix(TS + V(-.3, 0, 0), TS + V(-.02, 0, 0), .2, .018, 4, zinc), twin=False)
put('thermostat_seal', tube('tool', [TS + V(.02, .29 * math.cos(a), .29 * math.sin(a)) for a in np.linspace(0, 2 * math.pi - .08, 30)], .03, orange, sides=8, bend=False), twin=False)
put('coolant_inlet', flange(TS + V(.05, 0, 0), (1, 0, 0), (0, 1, 0), [(-.36, 0), (.36, 0)], .15, .1, alu), rod(TS + V(.06, 0, 0), TS + V(.25, 0, 0), .3, alu, 28), tube('tool', [TS + V(.2, 0, 0), TS + V(.5, -.03, .05), TS + V(.72, -.22, .15), TS + V(.85, -.5, .25)], [.27, .25, .23, .23], alu, sides=22), twin=False)
put('coolant_inlet_bolts', *[bolt(TS + V(.15, 0, z), (1, 0, 0), .06, .4) for z in (-.38, .38)], twin=False)
# a pipe through the valley to the crossover at the back of both heads
XO = V(0, CRANK + 2.15, -3.5)
put('coolant_inlet_pipe', tube('tool', [(.1, TH[1] - .1, .8), (.1, CRANK + 2.55, .4), (.05, CRANK + 2.3, -.5), (0, CRANK + 2.25, -3.3)], .17, alu, sides=20), twin=False)
xo = [tube('tool', [bank(1, 2.95, -.55, -3.66), (.75, XO[1] + .35, -3.72), (0, XO[1] + .2, -3.72), (-.75, XO[1] + .35, -3.72), bank(-1, 2.95, -.55, -3.66)], .2, alu, sides=20), rod((0, XO[1] + .15, -3.72), (0, XO[1] + .1, -3.25), .2, alu, 20)]
xo += [flange(bank(s, 2.95, -.55, -3.64), (0, 0, -1), (0, 1, 0), [(0, .28), (0, -.2)], .14, .1, alu) for s, _ in SIDES] + [rod((.35, XO[1] + .3, -3.75), (.45, XO[1] + .75, -3.95), .12, alu, 18)]
put('coolant_crossover', *xo, twin=False)
put('coolant_crossover_bolts', *[bolt(bank(s, 2.95, -.55, -3.74) + V(0, y, 0), (0, 0, -1), .06, .4) for s, y in ((1, .3), (-1, .3), (1, -.22))], twin=False)
# the A/C compressor, right front, low
ac = [disc((*AC, -.45), (0, 0, 1), [(0, .3), (.1, .5), (.25, .52), (1.2, .52), (1.35, .42), (1.5, .3)], alu, 36), pulley((*AC, AC_Z), .58, .3, black, 4, .3), disc((*AC, AC_Z + .1), (0, 0, 1), [(0, .3), (.1, .34), (.14, .2), (.15, .01)], steel, 24)]
AC_BOLTS = [(AC[0] + .1, AC[1] + .62, .75), (AC[0] + .1, AC[1] - .62, .75), (AC[0] - .05, AC[1] + .1, -.62)]
ac += [tube('tool', [(AC[0], AC[1], .6), AC_BOLTS[0]], [.3, .13], alu, .15), tube('tool', [(AC[0], AC[1], .6), AC_BOLTS[1]], [.3, .13], alu, .15), box((AC[0] - .2, AC[1] - .1, -.65), (AC[0] + .6, AC[1] + .25, -.4), alu), *[rod(V(*q) + V(.0, 0, -.05), (-1.6, q[1] * .4 + (CRANK - .2) * .6, .45 if q[2] > 0 else -.55), .12, alu, 14) for q in AC_BOLTS]]
ac += [disc((*AC, z), (0, 0, 1), [(0, .55), (.07, .55)], alu, 36) for z in (-.1, .36, .62)] + [rod((AC[0] + .5 * math.cos(a), AC[1] + .5 * math.sin(a), -.2), (AC[0] + .5 * math.cos(a), AC[1] + .5 * math.sin(a), .8), .06, alu, 12) for a in np.radians([30, 102, 174, 246, 318])]
ac += [bar(AC, (AC[0] + .36 * math.cos(a), AC[1] + .36 * math.sin(a)), .16, AC_Z + .17, AC_Z + .22, steel) for a in np.radians([90, 210, 330])]
put('ac_compressor', *ac, soft_box((-3.05, 6.28, -.42), (-2.62, 6.62, .4), .05, alu), twin=False)            # the block on top takes both lines, see climate.py
put('ac_compressor_bolts', *[bolt(V(*q) + V(-.1, 0, 0), (-1, 0, 0), .07, .9) for q in AC_BOLTS], twin=False)

# ---- the timing drive behind the front cover, after the manual's drawing: the primary chain from the crankshaft over both intake phasers
# and down around the timing chain gear between them, and on each bank a secondary chain from the intake phaser to the exhaust one
start('timing')
PRI_Z, SEC_Z = .2, .06                                       # the planes of the primary and the secondary chains
nylon = m.material('guide_nylon', (.72, .58, .36), 0, .5)
chain_steel = m.material('chain', (.36, .36, .38), .85, .5)
R_IN, R_EX, R_CRANK, R_GEAR = .48, .38, .22, .22            # pitch radii: the intake phaser's front sprocket, the secondary sprockets, crankshaft and gear
GEAR = (0, CRANK + 1.7)
cam_at = lambda s, kind: tuple(bank(s, CAM_H, CAM_N[kind], 0)[:2])


def sprocket(c, r, z0, z1, mat=steel, teeth=None):
    n = teeth or max(18, int(r * 90))
    pts = [(c[0] + (r + (.025 if i % 2 else -.02)) * math.cos(2 * math.pi * i / (2 * n)), c[1] + (r + (.025 if i % 2 else -.02)) * math.sin(2 * math.pi * i / (2 * n))) for i in range(2 * n)]
    return prism(pts, 'z', z0, z1, mat)


def contact(p0, r0, s0, p1, r1, s1, t=.06):
    """Where a chain leaves one sprocket for the next, as in belt(): the two points of its straight run."""
    d, a = math.hypot(p1[0] - p0[0], p1[1] - p0[1]), math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    k = a + math.asin((s0 * (r0 + t / 2) - s1 * (r1 + t / 2)) / d) - math.pi / 2
    e = lambda p, r, sd: (p[0] + (r + t / 2) * math.cos(k + (0 if sd > 0 else math.pi)), p[1] + (r + t / 2) * math.sin(k + (0 if sd > 0 else math.pi)))
    return e(p0, r0, s0), e(p1, r1, s1)


def along(a, b, t0, t1, off):
    """A piece of the run from a to b, between t0 and t1 of its length, moved `off` to its left."""
    d = V(b[0] - a[0], b[1] - a[1], 0)
    u = d / np.linalg.norm(d)
    q = V(-u[1], u[0], 0) * off
    return (a[0] + d[0] * t0 + q[0], a[1] + d[1] * t0 + q[1]), (a[0] + d[0] * t1 + q[0], a[1] + d[1] * t1 + q[1])


def guide(a, b, mat=nylon, w=.07):
    return [bar(a, b, w, PRI_Z - .07, PRI_Z + .07, mat), bar(a, b, w * .4, .0, PRI_Z - .07, steel)]          # a steel back down to the block


for s, side in SIDES:
    cams = []
    for kind, n in CAM_N.items():
        c = bank(s, CAM_H, n, 0)
        shaft = [rod(c + V(0, 0, .03), c + V(0, 0, -3.52), .1, steel, 24), rod(c + V(0, 0, -.04), c + V(0, 0, -.26), JOURNAL_1, milled, 32)]
        shaft += [rod(c + V(0, 0, z + .06), c + V(0, 0, z - .06), JOURNAL, milled, 28) for z in JOURNALS]
        turn = {'intake': 0, 'exhaust': 1.2}[kind] * s
        for i, z in enumerate(CYL):                          # two lobes for each cylinder, a third of a turn apart from one cylinder to the next
            for k, dz in enumerate((.13, -.13)):
                a = turn + i * 2.094 + k * .2
                pts = [(c[0] + (BASE + LIFT * max(0, math.cos(q - a)) ** 3) * math.cos(q), c[1] + (BASE + LIFT * max(0, math.cos(q - a)) ** 3) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
                shaft.append(prism(pts, 'z', z + dz - .045, z + dz + .045, milled))
        if s > 0 and kind == 'intake':                       # the lobe that drives the fuel pump, below it
            pts = [(c[0] + (.16 + .1 * max(0, math.cos(q - 2.6)) ** 2) * math.cos(q), c[1] + (.16 + .1 * max(0, math.cos(q - 2.6)) ** 2) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            shaft.append(prism(pts, 'z', PUMP_Z - .06, PUMP_Z + .06, milled))
        put(f'{kind}_cam{side}', *shaft, twin=False)
    ci, ce = cam_at(s, 'intake'), cam_at(s, 'exhaust')
    # the phasers: the intake one carries both chains, the exhaust one only the secondary; each on its cam with one bolt
    put('intake_vct' + side, rod((*ci, .0), (*ci, .15), .42, dark, 40), sprocket(ci, R_EX, .03, .09), sprocket(ci, R_IN, PRI_Z - .06, PRI_Z + .06),
        disc((*ci, PRI_Z + .06), (0, 0, 1), [(0, .3), (.03, .3), (.03, .12), (.0, .11)], steel, 32), rod((ci[0], ci[1] + R_IN - .06, PRI_Z + .06), (ci[0], ci[1] + R_IN - .06, PRI_Z + .065), .018, white, 10), twin=False)
    put('exhaust_vct' + side, sprocket(ce, R_EX, .03, .09), rod((*ce, .09), (*ce, .24), .34, dark, 36), disc((*ce, .24), (0, 0, 1), [(0, .2), (.02, .2), (.02, .1), (.0, .1)], steel, 28), twin=False)
    put('vct_bolts' + side, *bolt((*ci, PRI_Z + .09), (0, 0, 1), .075, .4), *bolt((*ce, .26), (0, 0, 1), .07, .4), twin=False)
    # the secondary chain, with its shoe below the lower run and the tensioner in the mega cap below that
    pair = [(*ci, R_EX, 1), (*ce, R_EX, 1)] if s > 0 else [(*ce, R_EX, 1), (*ci, R_EX, 1)]
    put('secondary_chain' + side, belt(pair, SEC_Z, .1, chain_steel, .06), twin=False)
    low = bank(s, CAM_H - R_EX - .1, 0, SEC_Z)
    put('secondary_shoe' + side, brick(low + bank_dir(s, 0, -.32), bank_dir(s, 0, 1), bank_dir(s, 1, 0), .1, .06, .64, nylon), twin=False)
    put('secondary_tensioner' + side, brick(low - bank_dir(s, .04, 0), bank_dir(s, -1, 0), (0, 0, 1), .18, .12, .42, alu), rod(low - bank_dir(s, .04, 0), low + bank_dir(s, .0, 0), .04, steel, 12), twin=False)
    # the valve train oil tube over the front caps, with 3 bolts
    ends = [bank(s, SEAT + .13, CAM_N['intake'], JOURNALS[0]), bank(s, SEAT + .13, 0, JOURNALS[0] + .03), bank(s, SEAT + .13, CAM_N['exhaust'], JOURNALS[0])]
    put('valvetrain_oil_tube' + side, tube('tool', ends, .025, steel, sides=10), *[disc(e - bank_dir(s, .05, 0), bank_dir(s, 1, 0), [(0, .07), (.03, .07), (.03, .01)], steel, 16) for e in ends], twin=False)
    put('valvetrain_oil_tube_bolts' + side, *[head_bolt(s, SEAT + .16, n, z, .04, .25) for n, z in ((CAM_N['intake'], JOURNALS[0]), (0, JOURNALS[0] + .03), (CAM_N['exhaust'], JOURNALS[0]))], twin=False)

LI, RI = cam_at(1, 'intake'), cam_at(-1, 'intake')
CR = (0, CRANK)
put('crank_sprocket', sprocket(CR, R_CRANK, PRI_Z - .06, PRI_Z + .06), rod((*CR, .0), (*CR, PRI_Z + .06), .14, steel, 28), rod((CR[0], CR[1] - R_CRANK + .05, PRI_Z + .06), (CR[0], CR[1] - R_CRANK + .05, PRI_Z + .065), .018, white, 10), twin=False)
put('primary_chain', belt([(*CR, R_CRANK, 1), (*LI, R_IN, 1), (*GEAR, R_GEAR, -1), (*RI, R_IN, 1)], PRI_Z, .12, chain_steel, .06), twin=False)
# the timing chain gear on its plate with 9 bolts, over a gasket, on the front of the block between the banks
GEAR_PLATE = round_off([(-.62, -.5), (.62, -.5), (.7, .45), (.35, .72), (-.35, .72), (-.7, .45)], .14)
GP = [(GEAR[0] + x, GEAR[1] + y) for x, y in GEAR_PLATE]
GEAR_BOLTS = [(GEAR[0] + x, GEAR[1] + y) for x, y in ((-.55, -.4), (0, -.42), (.55, -.4), (.62, .05), (.5, .45), (.2, .62), (-.2, .62), (-.5, .45), (-.62, .05))]
put('timing_gear_gasket', prism(GP, 'z', .0, .008, gasket), twin=False)
put('timing_gear', prism(GP, 'z', .008, .07, cast), rod((*GEAR, .07), (*GEAR, PRI_Z - .06), .1, steel, 24), sprocket(GEAR, R_GEAR, PRI_Z - .06, PRI_Z + .06), twin=False)
put('timing_gear_bolts', *[bolt((x, y, .07), (0, 0, 1), .045, .3) for x, y in GEAR_BOLTS], twin=False)
# the primary chain's guides and tensioner, each along its run: outside the loop on the long runs, inside it in the valley
runL = contact(CR, R_CRANK, 1, LI, R_IN, 1)                  # up the driver's side
runVL = contact(LI, R_IN, 1, GEAR, R_GEAR, -1)              # down into the valley
runVR = contact(GEAR, R_GEAR, -1, RI, R_IN, 1)              # up out of it
runR = contact(RI, R_IN, 1, CR, R_CRANK, 1)                 # down the passenger's side
gl = along(*runL, .08, .62, -.07)
put('primary_guide_left', *guide(*gl), twin=False)
gu = along(*runVL, .1, .7, .07)
put('primary_guide_upper', *guide(*gu), twin=False)
gr = along(*runVR, .3, .9, .07)
put('primary_guide_right', *guide(*gr), twin=False)
arm = along(*runR, .12, .88, -.07)
put('primary_tensioner_arm', *guide(*arm, w=.09), rod((*arm[0], .0), (*arm[0], PRI_Z + .07), .06, steel, 16), twin=False)
ta = along(*runR, .62, .78, -.3)
put('primary_tensioner', *[q for q in (box((min(ta[0][0], ta[1][0]) - .1, min(ta[0][1], ta[1][1]) - .05, .0), (max(ta[0][0], ta[1][0]) + .08, max(ta[0][1], ta[1][1]) + .05, PRI_Z + .04), alu),)], twin=False)
mid = lambda a, t=.5: (a[0][0] + (a[1][0] - a[0][0]) * t, a[0][1] + (a[1][1] - a[0][1]) * t)
for name, g, ts in (('left', gl, (.2, .8)), ('right', gr, (.25, .75)), ('upper', gu, (.5,))):       # each guide's own bolts, as they come off one by one
    put(f'primary_guide_{name}_bolts', *[bolt((*mid(g, t), PRI_Z + .07), (0, 0, 1), .045, .3) for t in ts], twin=False)
put('primary_tensioner_bolts', *[bolt((*mid(ta, t), PRI_Z + .04), (0, 0, 1), .045, .3) for t in (.0, 1.0)], twin=False)

# ---- engine mounts
start('engine_mounts')
put('engine_mount', soft_box((2.6, CRANK - 1.35, -1.5), (3.35, CRANK - .8, -.7), .12, rubber), box((1.7, CRANK - .8, -1.45), (3.3, CRANK - .68, -.75), steel), box((1.72, CRANK - .8, -1.4), (1.86, CRANK - .1, -.8), steel), box((2.5, CRANK - 1.45, -1.55), (3.75, CRANK - 1.33, -.65), steel), *bolt((3.0, CRANK - .68, -1.1), (0, 1, 0), .1, .3))

print({k: len(v) for k, v in groups.items()})
if '--open' in sys.argv:                                     # without what hides the rest
    for o in groups['engine']:
        if o.name.startswith(('engine_cover', 'fuel_pump_shield')):
            o.location.z = 500
pics('engine', ((9, 14, 8), (0, 8.2, -1)), ((-10, 10.5, 6), (0, 8, -1)), ((0, 9.5, 13), (0, 8, 0)), ((-7, 12, -11), (0, 8, -2)), ((2, 20, 2), (0, 8.2, -1.2)), ((10, 7, -3), (0, 7.5, -1.6)))
for o in groups['engine']:
    o.location.z = 0
for g in groups:
    finish(g)
