"""Builds what holds the 2023 Ram 1500 together from below: a frame with its real outline, the mounts of the cab and the box,
the hitch, the spare tire and its winch, the skid plate of the transfer case, and small parts that the other scripts left out.
Shapes and counts are read off drawings. Every size and place is an estimate in proportion to the parts around it, except the
published sizes in shapes.py and the size of the spare tire (275/65R18, not confirmed for the spare).
Run from the repo's folder: python3 car-src/ram-1500-2023/underbody.py OUT_FOLDER
It writes frame.glb, underbody.glb, body_mounts.glb and hitch_spare.glb. The two crossmembers that are bolted in are parts of underbody.glb."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
AXLE = -BASE
orange = m.material('high_voltage', (.8, .25, .02), 0, .5)
S2 = (-1, 1)


def two(name, *pieces):
    """A part on the left and its twin on the right, as one node."""
    o = one(name + '_l', *pieces)
    o = one(name, *both(o))
    groups[now[0]].append(o)
    return o


def ring_plate(outline, axis, lo, hi, mat, *holes):
    """A plate with round holes. holes: (a, b, r) in the outline's coordinates."""
    o = prism(outline, axis, lo, hi, mat)
    for a, b, r in holes:
        cut(o, prism(circle(a, b, r, 20), axis, lo - .1, hi + .1, mat))
    return o


def slot(a, b, half, r, n=8):
    """The outline of a long hole: `half` to each side along the first coordinate."""
    q = np.linspace(-math.pi / 2, math.pi / 2, n)
    return [(a + half + r * math.cos(t), b + r * math.sin(t)) for t in q] + [(a - half - r * math.cos(t), b - r * math.sin(t)) for t in q]


def turn(profile, x, y, z, mat, sides=72, wave=None):
    """A ring turned around an upright line. profile: a closed outline of (radius, height). wave(i, j) changes a radius."""
    n = len(profile)
    P = [at(x + (q + (wave(i, j) if wave else 0)) * math.cos(a), y + h, z + (q + (wave(i, j) if wave else 0)) * math.sin(a)) for i, a in enumerate(np.linspace(0, 2 * math.pi, sides, endpoint=False)) for j, (q, h) in enumerate(profile)]
    return m.add('tool', P, [(i * n + j, i * n + (j + 1) % n, (i + 1) % sides * n + (j + 1) % n, (i + 1) % sides * n + j) for i in range(sides) for j in range(n)], mat)


def trough(path, w, h, t, mat, bend=True):
    """A stamped channel along a path, open at the top: w wide, its sides h high. w and h may be lists. The bottom follows the path."""
    P = [V(*p) for p in path]
    W, H = (list(q) if np.ndim(q) else [q] * len(P) for q in (w, h))
    if bend:
        k = np.linspace(0, len(P) - 1, (len(P) - 1) * 5 + 1)
        soft = lambda q: [float(np.mean([np.interp(min(max(a + d, 0), len(P) - 1), range(len(P)), q) for d in (-.35, -.2, 0, .2, .35)])) if 0 < a < len(P) - 1 else float(np.interp(a, range(len(P)), q)) for a in k]
        P, W, H = [V(*q) for q in zip(*(soft([p[i] for p in P]) for i in range(3)))], soft(W), soft(H)
    rings = []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        s = np.cross(d, V(0, 1, 0) if abs(d[1]) < .95 else V(0, 0, 1))
        s = s / np.linalg.norm(s)
        u = np.cross(s, d)
        a, b = W[i] / 2, H[i]
        rings.append([tuple(p + s * x + u * y) for x, y in ((-a, b), (-a, .05), (-a + .05, 0), (a - .05, 0), (a, .05), (a, b), (a - t, b), (a - t, t + .04), (a - t - .04, t), (-a + t + .04, t), (-a + t, t + .04), (-a + t, b))])
    return loft('tool', rings, mat)


def bends(path, slack=.0015):
    """Points of a smooth curve through a path, only as many as its bends need."""
    P, Q = [V(*p) for p in path], []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        Q += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, 7)[:-1]]
    Q.append(P[-1])

    def thin(i, j):
        d = (Q[j] - Q[i]) / np.linalg.norm(Q[j] - Q[i])
        off = [np.linalg.norm(np.cross(q - Q[i], d)) for q in Q[i + 1:j]]
        if not off or max(off) < slack:
            return [Q[i]]
        k = i + 1 + int(np.argmax(off))
        return thin(i, k) + thin(k, j)
    return thin(0, len(Q) - 1) + [Q[-1]]


def pit(o, a, b, r, sides=16):
    """A round hole into a part, from a to b."""
    return cut(o, rod(a, b, r, frame_black, sides))


# ================ the frame
start('frame')
# the rail, front to back: height of its top and its bottom, its middle across the truck, its width
TOP = [(8.7, 5.68), (4.4, 5.68), (3.5, 6.03), (1.8, 6.0), (-2.75, 6.0), (-6, 5.25), (-27.5, 5.25), (-31, 6.15), (-34.2, 7.3), (-38.4, 7.3), (-41.5, 6.95), (-48, 6.95)]
LOW = [(8.7, 4.78), (4.4, 4.75), (3.2, 4.95), (1.8, 4.9), (-2.7, 4.85), (-6, 3.75), (-26.6, 3.75), (-28.6, 4.15), (-31, 5.0), (-34.2, 6.2), (-38.4, 6.2), (-41.5, 5.85), (-48, 5.85)]
MID = [(8.7, 4.3), (3.3, 4.3), (1.8, 4.55), (-2.7, 4.55), (-6, 5.03), (-27.5, 5.03), (-31, 4.7), (-48, 4.7)]
WIDE = [(8.7, .7), (-2.7, .7), (-6, .76), (-27.5, .76), (-31, .7), (-48, .7)]
REAR_END = -47.2                                             # as in chassis.py, clear of the step of the rear bumper


def rail_ring(z, w=.45):
    t, b, c, k = (smooth(z, q, w) for q in (TOP, LOW, MID, WIDE))
    return [(a, h, z) for a, h in round_off([(c - k / 2, b), (c + k / 2, b), (c + k / 2, t), (c - k / 2, t)], .13, 4)]


def rail():
    zs = [8.68, 6.5] + list(np.arange(5.2, 1.2, -.4)) + [0, -1.4] + list(np.arange(-2.2, -7.0, -.5)) + [-10, -14, -18, -22, -25.6] + list(np.arange(-26.2, -43, -.6)) + [-45, REAR_END]
    o = loft('tool', [rail_ring(z) for z in zs], frame_black)
    side = lambda z: smooth(z, MID, .45) + smooth(z, WIDE, .45) / 2
    inner = lambda z: smooth(z, MID, .45) - smooth(z, WIDE, .45) / 2
    for z, y, half, r in ((6.6, 5.2, .1, .13), (-7.9, 4.5, .12, .12), (-10.1, 4.8, 0, .1), (-12.2, 4.35, .16, .1), (-18.6, 4.5, .14, .12), (-20.6, 4.85, 0, .1), (-22.4, 4.2, .16, .1), (-28.2, 4.75, .12, .14), (-40.6, 6.45, 0, .16), (-44.3, 6.4, .2, .12)):
        cut(o, prism(slot(z, y, half, r), 'x', side(z) - .14, side(z) + .2, frame_black))
    for z, y, r in ((5.9, 5.2, .1), (-8.4, 4.95, .07), (-11.2, 3.98, .08), (-19.2, 3.98, .08), (-25.0, 4.6, .12), (-41.8, 6.4, .14), (-45.3, 6.4, .12)):
        cut(o, prism(circle(z, y, r, 16), 'x', inner(z) - .2, inner(z) + .14, frame_black))
    for z, half, r in ((-9.2, .16, .13), (-17.2, .16, .13), (-21.4, 0, .1), (-24.6, .14, .12)):      # drain and tool holes in the bottom
        cut(o, prism([(b, a) for a, b in slot(z, 5.03, half, r)], 'y', 3.6, 3.88, frame_black))
    cut(o, box((4.43, 5.93, REAR_END - .2), (4.97, 6.87, REAR_END + .6), frame_black))           # the rear end is an open box
    return o


# mounting places, the same as in chassis.py
LOWER = [V(3.7, 2.75, 2.2), V(3.7, 2.75, -2.15)]
UPPER = [V(5.15, 7.15, 1.25), V(5.15, 7.15, -1.25)]
BAR = V(4.3, 3.95, -3.1)
LCA, UCA = V(4.92, 3.7, AXLE + 6.3), V(4.6, 4.75, AXLE + 4.5)
SPRING, SPRING_TOP = V(5.75, 4.6, AXLE - .1), 7.0
DAMPER, REAR_LINK, TRACK_BAR = V(6.1, 7.2, AXLE + 2.1), V(6.05, 6.35, AXLE - 2.5), V(-4.7, 5.25, AXLE - 1.35)
MOUNTS = dict(a=V(6.15, 4.7, -6.75), b=V(6.15, 4.7, -16.4), c=V(6.15, 4.7, -25.5))                # top of each bracket, where the cab's rubber sits
HORN = V(4.3, 5.68, 5.1)
BOX_BOLTS = [V(5.72, 7.35, -29.86), V(5.36, 7.35, -42.9), V(5.36, 7.35, -46.6)]                     # the box sits on these

left = [rail()]
# the front end: a square plate for the bumper, with a big hole into the rail
left.append(ring_plate(round_off([(3.75, 4.72), (4.85, 4.72), (4.85, 6.28), (3.75, 6.28)], .12), 'z', 8.64, 8.72, frame_black, (4.3, 5.3, .27), (3.92, 4.9, .06), (4.68, 4.9, .06), (3.92, 6.08, .06), (4.68, 6.08, .06), (4.12, 6.08, .05), (4.48, 6.08, .05)))
left += [prism([(8.66, 5.6), (8.66, 6.15), (8.1, 5.6)], 'x', q - .04, q + .04, frame_black) for q in (4.05, 4.55)]
# the arms down to the lower control arms: two plates each, with a web between them on the inner side
for p, top in ((LOWER[0], 3.85), (LOWER[1], 4.75)):
    for s in S2:
        o = prism(round_off([(2.8, 2.72), (3.2, 2.4), (4.0, 2.33), (4.15, 2.75), (4.35, 3.9), (4.95, 5.1), (4.2, 5.2), (3.45, 4.0), (2.8, 3.38)], .12), 'z', p[2] + s * .43 - .05, p[2] + s * .43 + .05, frame_black)
        left.append(o)
    web = [(3.22, 3.28), (3.3, 3.24), (3.85, 4.1), (4.5, 5.0), (4.4, 5.05), (3.75, 4.15)]
    k = [q for q in web if q[1] <= top]
    left.append(prism([(3.22, 3.28), (3.3, 3.24), (3.3 + (top - 3.24) * .68, top), (3.22 + (top - 3.28) * .68, top)], 'z', p[2] - .42, p[2] + .42, frame_black))
# the shock tower: a stamped wall on the rail, a cap, and a rib at each end of the cap
left.append(ring_plate(round_off([(-1.75, 5.7), (1.85, 5.7), (1.7, 7.35), (1.32, 7.84), (-.62, 7.84), (-1.6, 7.35)], .15), 'x', 4.62, 4.89, frame_black, (.35, 6.75, .3), (-.95, 6.55, .12), (1.3, 6.45, .1)))
left.append(prism(round_off([(4.59, -.64), (6.1, -.64), (6.62, -.25), (6.62, .95), (6.1, 1.34), (4.59, 1.34)], .2), 'y', 7.77, 7.87, frame_black))
left += [prism([(4.8, 7.35), (4.8, 7.83), (6.1, 7.83), (6.1, 7.72), (5.5, 7.6)], 'z', q - .04, q + .04, frame_black) for q in (-.57, 1.27)]
for p in UPPER:
    left += [prism(round_off([(4.85, 6.85), (5.32, 6.88), (5.42, 7.15), (5.32, 7.42), (4.85, 7.45)], .12), 'z', p[2] + s * .25 - .04, p[2] + s * .25 + .04, frame_black) for s in S2]
# the front stabilizer bar hangs from a block under the rail
left += [prism(round_off([(BAR[0] - .28, 4.17), (BAR[0] + .28, 4.17), (BAR[0] + .34, 5.1), (BAR[0] - .2, 5.1)], .05), 'z', BAR[2] - .4, BAR[2] + .4, frame_black)]
# brackets of the rear control arms
for p, top in ((LCA, 5.4), (UCA, 6.1)):
    side = round_off([(p[2] - .3, p[1] - .42), (p[2] + .3, p[1] - .42), (p[2] + .48, p[1] + .1), (p[2] + .85, top), (p[2] - .85, top), (p[2] - .48, p[1] + .1)], .18)
    left += [prism(side, 'x', p[0] + s * .33 - .05, p[0] + s * .33 + .05, frame_black) for s in S2]
    left.append(box((p[0] - .33, p[1] + .45, p[2] + .42), (p[0] + .33, top - .1, p[2] + .5), frame_black))
# the seat of the rear spring, with a rim and a rib
cup = [(4.85, SPRING[2] - .78), (SPRING[0], SPRING[2] - .78)] + [(SPRING[0] + .78 * math.sin(a), SPRING[2] - .78 * math.cos(a)) for a in np.linspace(.2, math.pi - .2, 14)] + [(SPRING[0], SPRING[2] + .78), (4.85, SPRING[2] + .78)]
left.append(prism(cup, 'y', SPRING_TOP, SPRING_TOP + .12, frame_black))
rim = prism([(x if x < 5 else SPRING[0] + (x - SPRING[0]) * 1.02, SPRING[2] + (z - SPRING[2]) * 1.02) for x, z in cup], 'y', SPRING_TOP + .02, SPRING_TOP + .24, frame_black)
left.append(cut(rim, prism([(x - .02 if x < 5 else SPRING[0] + (x - SPRING[0]) * .92, SPRING[2] + (z - SPRING[2]) * .92) for x, z in cup], 'y', SPRING_TOP, SPRING_TOP + .4, frame_black)))
left += [prism([(5.0, 6.35), (5.0, 7.05), (5.6, 7.05)], 'z', SPRING[2] + s * .72 - .04, SPRING[2] + s * .72 + .04, frame_black) for s in S2]
# the upper end of the rear shock, and the link of the rear bar
left.append(prism(round_off([(4.87, DAMPER[2] - .42), (6.2, DAMPER[2] - .35), (6.47, DAMPER[2] - .2), (6.47, DAMPER[2] + .2), (6.2, DAMPER[2] + .35), (4.87, DAMPER[2] + .42)], .1), 'y', DAMPER[1], DAMPER[1] + .1, frame_black))
left += [prism([(4.95, 7.28), (6.2, 7.28), (4.95, 7.52)], 'z', DAMPER[2] + s * .3 - .035, DAMPER[2] + s * .3 + .035, frame_black) for s in S2]
left.append(loft('tool', [[(x, REAR_LINK[1] + h * a, REAR_LINK[2] + h * b) for a, b in ((-.3, -.25), (-.3, .25), (.3, .25), (.3, -.25))] for x, h in ((4.95, 1.25), (5.5, 1), (5.85, 1))], frame_black))
# brackets for the cab, on the outer side of the rail
side = 5.38
p = MOUNTS['a']
o = fuse(loft('tool', [[(x, h, p[2] + q) for q, h in ((-w, lo), (w, lo), (w, 4.7), (-w, 4.7))] for x, w, lo in ((side, .8, 4.0), (5.75, .5, 4.22), (6.1, .44, 4.42))], frame_black), turn([(.02, -.28), (.42, -.28), (.47, -.24), (.47, 0), (.02, 0)], *p, frame_black, 36))
cut(o, box((side - .1, 3.9, p[2] - .53), (5.62, 4.55, p[2] + .53), frame_black))
left += [pit(o, p - V(0, 1, 0), p + V(0, .1, 0), .2, 24)]
p = MOUNTS['b']
o = fuse(loft('tool', [[(x, h, p[2] + q) for q, h in ((-w, lo), (w, lo), (w, 4.7), (-w, 4.7))] for x, w, lo in ((side, .72, 3.85), (5.66, .55, 4.24), (6.15, .44, 4.42))], frame_black), turn([(.02, -.3), (.42, -.3), (.47, -.26), (.47, 0), (.02, 0)], *p, frame_black, 36))
cut(o, loft('tool', [[(x, h, p[2] + q) for q, h in ((-w, 3.5), (w, 3.5), (w, 4.58), (-w, 4.58))] for x, w in ((side - .1, .62), (5.7, .42))], frame_black))
left += [pit(o, p - V(0, 1, 0), p + V(0, .1, 0), .2, 24)]
p = MOUNTS['c']
o = prism(round_off([(p[2] - .72, 3.85), (p[2] + .72, 3.85), (p[2] + .72, 4.7), (p[2] - .72, 4.7)], .1), 'x', side, 6.62, frame_black)
cut(o, box((side - .1, 3.7, p[2] - .64), (6.54, 4.58, p[2] + .64), frame_black))                 # open below
cut(o, prism(circle(p[2], 4.2, .2, 20), 'x', 6.4, 6.8, frame_black))
left += [pit(o, p - V(0, 1, 0), p + V(0, .1, 0), .2, 24)]
# brackets for the box: a tall one behind the cab, low ones behind the axle and at the end
p = BOX_BOLTS[0]
o = loft('tool', [[(x + q, h, p[2] + r) for q, r in ((-.2, -.17), (.2, -.17), (.2, .17), (-.2, .17))] for h, x in ((4.75, 5.4), (5.6, 5.55), (6.6, p[0]), (7.35, p[0]))], frame_black)
cut(o, loft('tool', [[(x + q, h, p[2] + r) for q, r in ((-.13, -.3), (.13, -.3), (.13, .1), (-.13, .1))] for h, x in ((5.7, 5.57), (6.6, p[0]), (7.27, p[0]))], frame_black))
left += [pit(o, p - V(0, .3, 0), p + V(0, .1, 0), .075), box((5.0, 4.9, p[2] - .3), (5.45, 5.35, p[2] + .3), frame_black)]
for p in BOX_BOLTS[1:]:
    o = prism([(4.95, 6.3), (5.1, 6.3), (5.1, 6.95), (5.6, 7.27), (5.6, 7.35), (4.45, 7.35), (4.45, 6.9), (4.95, 6.9)], 'z', p[2] - .24, p[2] + .24, frame_black)
    left += [pit(o, p - V(0, .4, 0), p + V(0, .1, 0), .075)]
    left += [prism([(5.02, 6.4), (5.6, 7.3), (5.02, 7.3)], 'z', p[2] + s * .19 - .03, p[2] + s * .19 + .03, frame_black) for s in S2]
# the cup of the transmission crossmember, and the ears that hold the engine mount's long bolt
BAR_T = -14.2
left += [prism(round_off([(4.0, 3.7), (4.75, 3.7), (4.75, 4.08), (4.0, 4.08)], .06), 'z', BAR_T + s * .36 - .04, BAR_T + s * .36 + .04, frame_black) for s in S2]
LONG = V(3.57, 5.564, -.2)                                   # between the engine bracket and the lug of the front axle's right end
EARS = (-1.05, .63)
for z in EARS:
    left.append(ring_plate(round_off([(4.3, 5.0), (4.3, 5.75), (4.15, 5.75), (4.0, 5.66), (3.42, 5.66), (3.38, 5.45), (3.98, 5.42)], .06), 'z', z - .03, z + .03, frame_black, (LONG[0], LONG[1], .058)))
    left.append(box((4.17, 4.98, z - .16), (4.24, 5.74, z + .16), frame_black))
halves = [q for o in left for q in both(o)]

# ---- crossmembers that are welded in
cross = []
o = prism(round_off([(1.79, 2.74), (2.57, 2.74), (2.57, 3.3), (1.79, 3.3)], .06), 'x', -3.3, 3.3, frame_black)     # under the steering gear
for x in np.arange(-2.4, 2.41, .6):
    cut(o, prism(slot(x, 3.02, .1, .1), 'z', 2.4, 2.7, frame_black))
cross.append(o)
# the arch in front of the fuel tank, with room for the driveshaft under it
o = beam([(-4.8, 4.92, -23.5), (-4.05, 5.2, -23.5), (-3.65, 5.67, -23.5), (-3.3, 5.875, -23.5), (3.3, 5.875, -23.5), (3.65, 5.67, -23.5), (4.05, 5.2, -23.5), (4.8, 4.92, -23.5)], .6, .28, frame_black, 'x')
for x in (-2.6, -1.6, 1.6, 2.6):
    cut(o, prism(slot(x, -23.5, .22, .11), 'y', 5.9, 6.2, frame_black))
cross.append(o)
# the one at the front of the box, and the one over the axle: channels that are open to the rear
for z, y, w, h, half in ((-31.3, 5.9, 4.6, .4, .3), (-34.0, 6.75, 4.5, .7, .3)):
    o = prism(round_off([(z - half, y - h / 2), (z + half, y - h / 2), (z + half, y + h / 2), (z - half, y + h / 2)], .06), 'x', -w, w, frame_black)
    cut(o, box((-w + .5, y - h / 2 + .07, z - half - .1), (w - .5, y + h / 2 - .07, z + half - .08), frame_black))
    cross.append(o)
# behind the axle: one that the exhaust shields hang from, and one with the winch of the spare tire
WINCH = V(0, 6.3, -43.9)
for z in (-40.3, WINCH[2]):
    o = prism(round_off([(z - .3, 6.3), (z + .3, 6.3), (z + .3, 6.9), (z - .3, 6.9)], .07), 'x', -4.5, 4.5, frame_black)
    for x in (-3.2, -2.1, 2.1, 3.2):
        cut(o, prism(slot(x, z, .2, .13), 'y', 6.2, 6.42, frame_black))
        cut(o, prism(slot(x, 6.6, .18, .13), 'z', z - .4, z - .2, frame_black))
    cross.append(o)
# two braces between them
cross += [beam([(s * 3.9, 6.62, -40.5), (s * .75, 6.62, -43.7)], .34, .16, frame_black) for s in S2]
# the bracket of the track bar, on the right rail
for s in S2:
    cross.append(prism(round_off([(-5.02, 6.5), (-4.35, 6.5), (-4.28, 5.8), (-4.4, 4.98), (-4.7, 4.88), (-5.0, 4.98), (-5.1, 5.8)], .14), 'z', TRACK_BAR[2] + s * .3 - .04, TRACK_BAR[2] + s * .3 + .04, frame_black))
cross.append(prism([(-4.42, 5.75), (-4.36, 5.75), (-4.36, 6.4), (-4.42, 6.4)], 'z', TRACK_BAR[2] - .3, TRACK_BAR[2] + .3, frame_black))
groups['frame'].append(one('frame', halves, cross))

# the skid plate under the front axle: flat below both crossmembers, lower in between, its front turned up in front of the steering gear and full of small holes
SKID = [(-2.6, 2.66, 1.5), (-1.75, 2.66, 1.5), (-.9, 2.58, 1.45), (.2, 2.46, 1.5), (1.1, 2.47, 1.6), (1.8, 2.66, 1.85), (2.65, 2.66, 2.2), (2.92, 2.7, 2.3), (3.06, 2.85, 2.35), (3.12, 3.05, 2.35), (3.22, 3.8, 2.25), (3.3, 4.5, 1.95)]   # z, y and half the width


def skid(rows=72, cols=49):
    P = [np.array(p) for p in SKID]
    s = np.cumsum([0] + [np.linalg.norm((b - a)[:2]) for a, b in zip(P, P[1:])])
    t = np.linspace(0, s[-1], rows)
    z, y, w = (np.convolve(np.pad(np.interp(np.linspace(0, s[-1], rows), s, [p[i] for p in P]), 2, 'edge'), np.ones(5) / 5, 'valid') for i in range(3))
    dz, dy = np.gradient(z, t), np.gradient(y, t)
    soft = lambda q: max(0., min(1., q)) ** 2 * (3 - 2 * max(0., min(1., q)))
    top, low = [], []
    for i in range(rows):
        n = V(0, dz[i], -dy[i]) / math.hypot(dz[i], dy[i])     # up, and to the rear where it is turned up
        for u in np.linspace(-1, 1, cols):
            x, d = u * w[i], 0
            for k, (z0, z1) in ((-.95, (-1.5, 1.35)), (0, (-.75, 1.7)), (.95, (-1.5, 1.35))):          # three ribs, pressed down
                d -= .11 * soft((.17 - abs(x - k)) / .09) * soft((z[i] - z0) / .2) * soft((z1 - z[i]) / .2) * (y[i] < 2.7)
            d += .09 * soft((.42 - math.hypot(x + .5, z[i] - 1.15)) / .14)                               # round pocket with a hole
            d += .06 * soft((abs(u) - .95) / .05)
            for v, q in ((top, .025), (low, -.025)):
                v.append(at(*(V(x, y[i], z[i]) + n * (d + q))))
    N = rows * cols
    grid = [(i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j) for i in range(rows - 1) for j in range(cols - 1)]
    rim = list(range(cols)) + [i * cols + cols - 1 for i in range(1, rows)] + [(rows - 1) * cols + j for j in range(cols - 2, -1, -1)] + [i * cols for i in range(rows - 2, 0, -1)]
    o = m.add('tool', top + low, [f[::-1] for f in grid] + [tuple(N + q for q in f) for f in grid] + [(a, b, N + b, N + a) for a, b in zip(rim, rim[1:] + rim[:1])], frame_black)
    for x, z_, r in ((-.5, 1.15, .2), (.48, .3, .05), (-.48, -.2, .05), (.48, -.9, .05)):
        cut(o, rod((x, 2, z_), (x, 3, z_), r, frame_black, 24 if r > .1 else 10))
    cut(o, prism([(q * .3 + .28 * math.cos(a), -1.5 + .16 * math.sin(a)) for q, a in [(1, a) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)] + [(-1, a) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 9)]], 'y', 2.2, 3, frame_black))
    holes = [rod((x, h, 2.7), (x, h, 3.6), .062, frame_black, 8) for k, h in enumerate(np.linspace(3.2, 4.2, 6)) for x in np.arange(-1.65 + k % 2 * .11, 1.68, .22)]
    return cut(o, one('holes', holes))


put('front_suspension_skid_plate', skid(), twin=False)
put('front_suspension_skid_plate_bolts', [bolt((x, 2.635, z), (0, -1, 0), .08, .35) for x in (-1.2, 1.2) for z in (-2.15, 2.15)], twin=False)

# ================ everything else
start('underbody')
# ---- the two crossmembers that are bolted in
o = prism(round_off([(BAR_T - .31, 3.74), (BAR_T + .31, 3.74), (BAR_T + .31, 4.04), (BAR_T - .31, 4.04)], .06), 'x', -4.6, 4.6, frame_black)
for x in (-3.6, -2.5, -1.5, 1.4, 2.5, 3.6):
    cut(o, prism(slot(x, BAR_T, .22, .14), 'y', 3.6, 3.95, frame_black))
    cut(o, prism(slot(x + .5, 3.89, .14, .07), 'z', BAR_T - .4, BAR_T - .22, frame_black))
for s in S2:
    cut(o, box((min(s * 4.1, s * 4.7), 3.8, BAR_T - .25), (max(s * 4.1, s * 4.7), 3.98, BAR_T + .25), frame_black))
put('transmission_crossmember', o, twin=False)
two('transmission_crossmember_bolts', [bolt((x, 3.89, BAR_T - .4), (0, 0, -1), .085, .9) + [rod((x, 3.89, BAR_T - .43), (x, 3.89, BAR_T - .4), .13, zinc)] for x in (4.2, 4.47)])
two('transmission_crossmember_nuts', [nut((x, 3.89, BAR_T + .4), (0, 0, 1), .085, .1, .08) for x in (4.2, 4.47)])
z = LOWER[1][2]
o = prism(round_off([(z - .38, 2.7), (z + .38, 2.7), (z + .38, 3.3), (z - .38, 3.3)], .07), 'x', -3.25, 3.25, frame_black)
for x in (-2.1, -.7, .7, 2.1):
    cut(o, prism(slot(x, 3.0, .24, .13), 'z', z - .5, z - .28, frame_black))
    cut(o, prism(slot(x, z, .2, .16), 'y', 3.2, 3.4, frame_black))
put('front_lower_arm_crossmember', o, twin=False)
LEG = ((3.02, 2.92), (3.02, 3.2))
two('front_lower_arm_crossmember_bolts', [bolt((x, y, z - .48), (0, 0, -1), .08, 1.0) for x, y in LEG])
two('front_lower_arm_crossmember_nuts', [nut((x, y, z + .48), (0, 0, 1), .08, .1, .08) for x, y in LEG])


# ---- the skid plate of the transfer case
edge = [(-1.25, -13.98), (-.8, -13.98), (-.72, -14.5), (1.35, -14.5), (1.5, -13.98), (2.25, -13.98), (2.5, -14.7), (3.2, -15.2), (4.2, -15.35), (5.36, -15.35), (5.36, -16.75), (4.3, -16.75), (3.5, -17.0), (3.2, -17.7), (-.8, -17.7), (-1.25, -17.0)]
PLATE = [(-1.0, BAR_T), (1.88, BAR_T)]
RAIL_BOLTS = [(5.05, -15.65), (5.05, -16.45)]
o = ring_plate(round_off(edge, .16), 'y', 3.68, 3.74, frame_black, (4.0, -16.0, .12), (.2, -17.35, .1), (1.9, -17.35, .1))
beads = [tube('tool', [(x, 3.715, a), (x, 3.715, a - .12), (x, 3.715, b + .12), (x, 3.715, b)], [.06, .13, .13, .06], frame_black, [.03, .075, .075, .03], sides=16, bend=False) for x, a, b in ((-.75, -14.7, -17.0), (-.1, -14.75, -17.1), (.55, -14.75, -17.1), (1.2, -14.75, -17.1), (1.85, -14.75, -17.1), (2.5, -15.1, -17.1))]
beads.append(tube('tool', [(3.0, 3.715, -15.62), (3.12, 3.715, -15.62), (4.5, 3.715, -15.7), (4.62, 3.715, -15.7)], [.06, .11, .11, .06], frame_black, [.03, .07, .07, .03], sides=16, bend=False))
lip = [prism([(-17.72, 3.69), (-17.64, 3.69), (-17.74, 3.9), (-17.8, 3.9)], 'x', -.75, 3.15, frame_black)]
put('transfer_case_skid_plate', o, beads, lip, twin=False)
put('transfer_case_skid_plate_bolts', [[bolt((x, 3.68, z), (0, -1, 0), .09, .3), rod((x, 3.65, z), (x, 3.68, z), .15, zinc)] for x, z in PLATE + RAIL_BOLTS], twin=False)

# ---- between transfer case and transmission: drawn on the level engine, like the adapter
put('transfer_case_nuts', [rod((.985 * math.cos(q), .985 * math.sin(q), -10.6), (.985 * math.cos(q), .985 * math.sin(q), -10.4), .04, zinc, 8) for q in np.radians((-34, 38, 76, 104, 142, 214))], [nut((.985 * math.cos(q), .985 * math.sin(q), -10.36), (0, 0, 1), .062, .1, .08) for q in np.radians((-34, 38, 76, 104, 142, 214))], twin=False, level=True)

# ---- vent hoses of the axles
# the front one is short. Its cap points up and to the right side of the truck: half past ten, seen from the front
d, cap = V(-math.sin(math.radians(45)), math.cos(math.radians(45)), 0), V(1.8, 5.56, .3)
put('front_axle_vent_hose', tube('tool', [(1.93, 5.24, .3), (1.93, 5.36, .3), (1.89, 5.46, .3), cap, cap + d * .06], .055, rubber, sides=12), rod((1.93, 5.05, .3), (1.93, 5.26, .3), .06, steel, 14), tube('tool', [(1.93, 5.2, .3), (1.93, 5.26, .3)], .095, steel, sides=6),
    clamp((1.93, 5.33, .3), (0, 1, 0), .068), rod(cap + d * .03, cap + d * .2, .1, plug_black, 20), [rod(cap + d * h, cap + d * (h + .02), .115, plug_black, 20) for h in (.06, .11, .16)], twin=False)
path = [(4.12, 4.45, AXLE + .1), (4.12, 4.75, AXLE + .12), (4.1, 5.3, AXLE + .3), (4.0, 6.0, AXLE + .75), (3.98, 6.5, AXLE + 1.0), (4.14, 6.86, AXLE + 1.1), (4.22, 7.1, AXLE + 1.1), (4.22, 7.42, AXLE + 1.1)]
put('rear_axle_vent_hose', tube('tool', bends(path), .06, rubber, sides=10, bend=False), rod((4.12, 4.35, AXLE + .1), (4.12, 4.62, AXLE + .1), .08, steel, 14), clamp((4.12, 4.72, AXLE + .12), (0, 1, .1), .075), clamp((4.2, 7.0, AXLE + 1.1), (.2, 1, 0), .075),
    box((4.24, 6.93, AXLE + 1.04), (4.37, 7.07, AXLE + 1.16), steel), rod((4.22, 7.4, AXLE + 1.1), (4.22, 7.6, AXLE + 1.1), .11, plug_black, 20), [rod((4.22, h, AXLE + 1.1), (4.22, h + .025, AXLE + 1.1), .125, plug_black, 20) for h in (7.43, 7.49, 7.55)], twin=False)

# ---- the arm of the left engine bracket: from the bracket over the pinion nose of the front axle, back to the transmission
arm = [(1.98, 5.72, -1.0), (1.96, 5.35, -1.08), (1.94, 4.9, -1.22), (1.92, 4.83, -1.42), (1.92, 4.83, -1.85), (1.97, 4.88, -2.4), (2.06, 4.92, -3.1), (2.12, 4.86, -3.65), (2.1, 4.9, -4.1), (2.08, 4.95, -4.65)]
o = trough(arm, [.9, .86, .82, .82, .78, .66, .62, .56, .56, .56], [.05, .1, .2, .22, .22, .24, .24, .2, .2, .16], .05, frame_black)
top = ring_plate(round_off([(1.64, 5.62), (2.45, 5.62), (2.7, 5.9), (2.55, 6.25), (1.64, 6.35)], .1), 'z', -1.02, -.935, frame_black, (2.2, 6.0, .08))
PIN = [(1.7, -1.42), (2.14, -1.42), (1.92, -1.76)]
SIDE = [(5.42, -4.15), (5.06, -4.6)]
end = prism(round_off([(-3.98, 4.93), (-4.82, 4.93), (-4.86, 5.25), (-4.3, 5.62), (-3.98, 5.62)], .1), 'x', 1.8, 1.86, frame_black)
spacers = [rod((x, 4.55, z), (x, 4.86, z), .13, frame_black, 20) for x, z in PIN] + [rod((1.4, y, z), (1.83, y, z), .11, frame_black, 20) for y, z in SIDE]
put('engine_bracket_arm', o, top, end, spacers, tube('tool', [(1.97, 4.9, -2.3), (1.98, 4.91, -2.45), (2.03, 4.95, -2.95), (2.04, 4.95, -3.1)], [.05, .1, .1, .05], frame_black, [.03, .06, .06, .03], sides=12, bend=False), twin=False)
put('engine_bracket_arm_axle_bolts', [[bolt((x, 4.88, z), (0, 1, 0), .085, .55), rod((x, 4.87, z), (x, 4.91, z), .13, zinc)] for x, z in PIN], twin=False)
put('engine_bracket_arm_transmission_bolts', [[bolt((1.86, y, z), (1, 0, 0), .085, .6), rod((1.85, y, z), (1.89, y, z), .13, zinc)] for y, z in SIDE], twin=False)

# ---- the right end of the front axle on its engine mount (heads in front, the ends come out of the lug behind it), and the long bolt of each mount
put('front_axle_mount_bolts_right', [[bolt((x, 5.41, .38), (0, 0, 1), .085, 1.31), rod((x, 5.41, .35), (x, 5.41, .38), .11, zinc)] for x in (-3.4, -3.77)], twin=False)
two('engine_mount_frame_bolts', bolt((LONG[0], LONG[1], EARS[1] + .03), (0, 0, 1), .08, 1.98), rod((LONG[0], LONG[1], EARS[1] + .03), (LONG[0], LONG[1], EARS[1] + .06), .12, zinc))
back = EARS[0] - .03
two('engine_mount_frame_nuts', nut((LONG[0], LONG[1], back), (0, 0, -1), .088, .1, .02))
hood = back - .13
o = [ring_plate(round_off([(3.12, 5.0), (3.95, 4.95), (4.05, 5.2), (4.05, 5.7), (3.12, 5.76)], .05), 'z', hood - .04, hood, steel, (LONG[0], LONG[1], .066)), prism([(hood, 5.68), (hood, 5.74), (hood - .3, 5.68), (hood - .3, 5.63)], 'x', 3.14, 4.03, steel),
     tube('tool', [(3.25, 5.12, hood - .04), (3.32, 5.15, hood - .04), (3.75, 5.33, hood - .04), (3.82, 5.36, hood - .04)], [.02, .055, .055, .02], steel, sides=12, bend=False)]
put('engine_mount_shield_left', o, twin=False)
o = [ring_plate(round_off([(-3.1, 5.15), (-3.3, 4.85), (-3.85, 4.8), (-4.1, 5.2), (-4.0, 5.74), (-3.25, 5.78)], .04), 'z', hood - .04, hood, steel, (-LONG[0], LONG[1], .066)),
     tube('tool', [(-3.35, 4.98, hood - .04), (-3.4, 5.02, hood - .04), (-3.78, 5.32, hood - .04), (-3.83, 5.36, hood - .04)], [.02, .055, .055, .02], steel, sides=12, bend=False)]
put('engine_mount_shield_right', o, twin=False)
two('engine_mount_shield_nuts', nut((LONG[0], LONG[1], hood - .04), (0, 0, -1), .088, .1, .1))

# ---- the ground strap across the front rubber of the exhaust: a flat braid from the pin of the pipe to the pin of the frame
H = V(-3.95, 4.6, -22.6)
a, b = V(H[0] - .02, 4.5, -22.33), V(H[0], 4.7, -22.36)
line = [a, a + V(.02, -.13, .05), a + V(.16, -.2, .11), a + V(.3, -.08, .13), a + V(.32, .12, .12), a + V(.2, .3, .08), b + V(.04, .08, .03), b]
strap = tube('tool', line, .05, zinc, .018, sides=12)
put('exhaust_ground_strap', strap, [rod(p - V(0, 0, .02), p + V(0, 0, .03), .085, zinc, 20) for p in (a, b)], twin=False)

# ---- the 48 V cable under the floor: down through the floor beside the battery, over the driveshaft, along the transmission, up the bulkhead
IN = V(-5.0, 6.1, -28.02)
run = [(-5.0, 6.93, -28.02), (-5.0, 6.3, -28.02), (-4.98, 5.92, -28.0), (-4.6, 5.68, -27.95), (-3.6, 5.62, -27.9), (-2.2, 5.62, -27.8), (-1.2, 5.68, -27.6), (-.72, 5.92, -27.2), (-.6, 6.12, -26.7), (-.6, 6.17, -26.0), (-.6, 6.17, -23.5), (-.6, 6.17, -21.0), (-.6, 6.17, -20.2), (-.6, 6.17, -19.75), (-.61, 6.36, -19.46), (-.65, 7.0, -19.25), (-.69, 7.5, -18.95),
       (-.7, 7.69, -18.4), (-.7, 7.7, -17.9), (-.7, 7.7, -15.0), (-.7, 7.7, -12.0), (-.8, 7.71, -11.4), (-1.18, 7.76, -10.7), (-1.34, 7.775, -10.2), (-1.48, 7.775, -8.2), (-1.62, 7.775, -6.2), (-1.74, 7.69, -5.4), (-1.88, 7.5, -4.7), (-1.94, 7.43, -4.33), (-2.05, 7.42, -4.12), (-2.28, 7.5, -4.096), (-2.65, 7.83, -4.096), (-3.1, 8.3, -4.096), (-3.4, 8.64, -4.085), (-3.48, 8.95, -4.07), (-3.48, 9.35, -4.07), (-3.48, 9.75, -4.07), (-3.42, 10.0, -4.07), (-3.27, 10.19, -4.08)]
put('high_voltage_cable_under_floor', tube('tool', bends(run), .078, orange, sides=10, bend=False), rod((-5.0, 6.62, -28.02), (-5.0, 6.9, -28.02), .16, plug_black, 24), [rod(V(*p) - V(0, 0, .12), V(*p) + V(0, 0, .12), .125, plug_black, 16) for p in ((-.6, 6.17, -21.6), (-.7, 7.7, -13.0))], twin=False)
o = ring_plate(round_off([(IN[0] - .34, IN[2] - .3), (IN[0] + .34, IN[2] - .3), (IN[0] + .34, IN[2] + .3), (IN[0] - .34, IN[2] + .3)], .1), 'y', 6.02, 6.1, plug_black, (IN[0], IN[2], .095))
put('high_voltage_pass_through', o, turn([(.1, -.06), (.17, -.06), (.2, -.2), (.13, -.32), (.1, -.32)], *IN, rubber, 24), twin=False)
put('high_voltage_pass_through_nuts', [nut((IN[0] + x, 6.02, IN[2] + z), (0, -1, 0), .05, .07, .05) for x, z in ((-.25, -.2), (.25, -.2), (0, .24))], twin=False)
TROUGHS = [([(-.6, 6.045, -26.2), (-.6, 6.045, -24.0), (-.6, 6.045, -21.0)], 6.3, (-25.6, -21.9)), ([(-.7, 7.54, -18.2), (-.7, 7.54, -15.0), (-.7, 7.54, -11.9)], 7.9, (-17.4, -12.6)), ([(-1.34, 7.62, -10.2), (-1.48, 7.62, -8.2), (-1.62, 7.62, -6.2)], 8.222, (-9.5, -6.9))]
tray, screws = [], []


def stud(p, d, deep, end=.05):
    """A small nut on a stud that reaches `deep` into what it holds."""
    p, d = V(*p), V(*d)
    return [rod(p, p + d * .025, .0675, zinc, 16), tube('tool', [p, p + d * .07], .0575, zinc, sides=6), rod(p - d * deep, p + d * (.07 + end), .031, zinc, 10)]


for path, roof, spots in TROUGHS:
    y = path[0][1]
    tray.append(trough(path, .3, .2, .03, plug_black, bend=False))
    for z in spots:
        x = float(np.interp(z, [q[2] for q in path], [q[0] for q in path]))
        tray += [box((x + .135, y + .16, z - .13), (x + .19, roof - .02, z + .13), plug_black), box((x + .13, roof - .05, z - .14), (x + .55, roof, z + .14), plug_black)]
        screws.append(stud((x + .4, roof - .05, z), (0, -1, 0), .045 if roof > 8 else .1))
put('high_voltage_cable_trough', tray, twin=False)
put('high_voltage_cable_trough_nuts', screws, twin=False)
# the upright channel on the bulkhead, with its tab on the engine's side
x, wall = -3.48, -4.18
put('high_voltage_cable_holder', prism([(x - .14, wall), (x + .14, wall), (x + .14, -4.02), (x + .11, -4.02), (x + .11, wall + .03), (x - .11, wall + .03), (x - .11, -4.02), (x - .14, -4.02)], 'y', 8.98, 9.86, plug_black),
    ring_plate(round_off([(x + .12, 9.6), (x + .46, 9.63), (x + .46, 9.83), (x + .12, 9.86)], .05), 'z', wall, wall + .03, plug_black, (x + .34, 9.73, .036)), [box((x - .17, h, wall), (x - .13, h + .06, -4.0), plug_black) for h in (9.05, 9.4, 9.74)],
    [prism([(x + .13, h), (x + .3, h), (x + .13, h + s * .1)], 'z', wall + .02, wall + .05, plug_black) for h, s in ((9.63, -1),)], twin=False)
put('high_voltage_cable_holder_nut', stud((x + .34, 9.73, wall + .03), (0, 0, 1), .045, .03), twin=False)

# ---- rear brakes: the bolts of the dust shield, and the screws of the parking brake motor
put('rear_shield_bolts', [bolt((7.84, TIRE + 1.0 * math.sin(q), AXLE + 1.0 * math.cos(q)), (-1, 0, 0), .06, .09) for q in np.radians((35, 110, 250, 325))])
put('rear_parking_brake_screws', [[bolt((7.43, 3.6 + q, -38.42 + w), (-1, 0, 0), .05, .22), rod((7.4, 3.6 + q, -38.42 + w), (7.43, 3.6 + q, -38.42 + w), .085, zinc)] for q, w in ((-.02, .27), (-.02, -.27))])

# ---- mounts of the cab. Each rubber has a steel cup, the bolt comes from below with a wide washer
start('body_mounts')


def cushion(p, up, r, h, mat=rubber):
    """A rubber with waists and a steel plate at each end. up: 1 stands on p, -1 hangs from it."""
    k = [(.07, h * .04), (r * .95, h * .04), (r * .95, h * .1), (r, h * .16), (r, h * .4), (r * .84, h * .5), (r * .94, h * .62), (r * .94, h * .86), (r * .8, h * .96), (.07, h * .96)]
    return [turn([(q, up * w) for q, w in k], *p, mat, 20), turn([(.07, up * h * .9), (r * .86, up * h * .9), (r * .86, up * h), (.07, up * h)], *p, steel, 20), turn([(.07, 0), (r * 1.02, 0), (r * 1.02, up * h * .09), (.07, up * h * .09)], *p, steel, 20)]


def cab_bolt(p, up, mat=zinc):
    """p: the lower face that the washer sits on. up: how far the bolt reaches."""
    return [turn([(.05, 0), (.4, 0), (.42, -.02), (.42, -.05), (.05, -.06)], *p, mat, 24), bolt(p - V(0, .05, 0), (0, -1, 0), .13, up + .05, mat), tube('tool', [p + V(0, up - .02, 0), p + V(0, up + .12, 0)], [.08, .045], mat, sides=12)]


two('cab_mount_front', cushion(HORN, 1, .33, .32), cushion(HORN - V(0, .93, 0), -1, .3, .16))
two('cab_mount_front_bolts', cab_bolt(HORN - V(0, 1.09, 0), 1.5))
two('cab_mount_front_nuts', [nut(HORN + V(q, .32 + .15, w), (0, 1, 0), .07, .1, .05) for q, w in ((-.02, .3), (-.02, -.27))])
for name, long in (('a', 1.75), ('b', 1.75), ('c', 1.75)):
    p, full = MOUNTS[name], f'cab_mount_{name}_pillar'
    extra = [ring_plate(round_off([(p[0] - .3, p[2] - .62), (p[0] + .3, p[2] - .62), (p[0] + .3, p[2] + .62), (p[0] - .3, p[2] + .62)], .28), 'y', 4.7, 4.76, steel, (p[0], p[2], .1))] if name == 'c' else []
    two(full, cushion(p, 1, .42, .6), cushion(p - V(0, .28 if name == 'a' else .3 if name == 'b' else .12, 0), -1, .36, .24), extra)
    two(full + '_bolts', cab_bolt(p - V(0, dict(a=.52, b=.54, c=.36)[name], 0), long))
p = MOUNTS['c']
two('cab_mount_c_pillar_nuts', [nut(p + V(0, -.12, q), (0, -1, 0), .075, .1, .06) for q in (-.5, .5)])

# ---- the box: the hats under its floor, and the six bolts that come up from below
SILL = [(-.3, 7.35), (.3, 7.35), (.36, 8.1), (.52, 8.12), (.52, 8.2), (-.52, 8.2), (-.52, 8.12), (-.36, 8.1)]
hats = []
for z, w in ((BOX_BOLTS[0][2] - .04, 6.1), (-33.2, 5.0), (-37.0, 5.0), (BOX_BOLTS[1][2], 5.75), (BOX_BOLTS[2][2], 5.75)):
    o = prism([(z + a * (.42 if z > -30 else 1), h) for a, h in SILL], 'x', -w, w, frame_black)
    for x in np.arange(-4.2, 4.21, 1.4):
        cut(o, prism(slot(x, 7.75, .3, .16), 'z', z - .6, z - .2 * (.42 if z > -30 else 1), frame_black))
    hats.append(o)
put('box_cross_sills', hats, twin=False)
two('box_bolts', [[turn([(.04, -.08), (.17, -.08), (.17, -.12), (.12, -.15), (.04, -.15)], *p, zinc, 24), bolt(p - V(0, .13, 0), (0, -1, 0), .11, .75), tube('tool', [p + V(0, .6, 0), p + V(0, .72, 0)], [.068, .035], zinc, sides=12)] for p in BOX_BOLTS])

# ---- the hitch: an arm on each rail end, a tube with an S bend that dips under the bumper, and the receiver in the middle
start('hitch_spare')
TUBE = [(5.24, 5.42, -46.95), (4.3, 5.42, -46.95), (3.85, 5.3, -46.98), (3.3, 4.82, -47.27), (2.7, 4.68, -47.75), (2.1, 4.7, -48.12), (1.4, 4.7, -48.28), (0, 4.7, -48.31)]
PLATE_Z = -47.32                                             # the front of the bumper's wall
outer = [(-45.55, 6.1), (-45.55, 6.65), (-46.1, 6.98), (PLATE_Z + .02, 6.98), (PLATE_Z + .02, 5.02), (-46.6, 5.02), (-46.25, 5.6)]
inner = [(-46.88, 5.02), (-46.88, 6.98), (PLATE_Z + .02, 6.98), (PLATE_Z + .02, 5.02)]
o = tube('tool', TUBE, .3, frame_black, sides=20)
collar = rod((4.98, 5.42, -46.95), (5.22, 5.42, -46.95), .34, frame_black, 24)
for q in (o, collar):
    cut(q, rod((4.8, 5.42, -46.95), (5.5, 5.42, -46.95), .24, frame_black, 20))
half = [o, collar, ring_plate(round_off(outer, .1), 'x', 5.05, 5.12, frame_black, (-46.2, 6.75, .07)), prism(round_off(inner, .06), 'x', 4.28, 4.35, frame_black), box((4.36, 5.77, -46.62), (5.1, 5.85, -46.05), frame_black),
        ring_plate(round_off([(4.24, 5.84), (5.6, 5.84), (5.6, 6.3), (5.45, 7.0), (4.24, 7.0)], .1), 'z', PLATE_Z, PLATE_Z + .06, frame_black, (4.7, 6.4, .2), (5.36, 6.1, .06), (5.3, 6.65, .06))]
halves = [q for o in half for q in both(o)]
Y = 4.05                                                     # the middle of the receiver, below the tube
face = ring_plate(round_off([(-.8, 5.06), (.8, 5.06), (.95, 4.6), (1.32, 4.1), (1.1, 3.66), (-1.1, 3.66), (-1.32, 4.1), (-.95, 4.6)], .08), 'z', -48.75, -48.68, frame_black, (-1.02, 3.98, .14), (1.02, 3.98, .14), (-.58, 4.78, .06), (.58, 4.78, .06))
cut(face, box((-.26, Y - .26, -49), (.26, Y + .26, -48.4), frame_black))
cheeks = [prism(round_off([(-48.05, 4.95), (-48.7, 5.0), (-48.7, 3.7), (-48.1, 3.7), (-48.03, 4.0)], .05), 'x', s * .72 - .035, s * .72 + .035, frame_black) for s in S2]
receiver, rim = box((-.33, Y - .33, -49.2), (.33, Y + .33, -48.05), frame_black), box((-.385, Y - .385, -49.26), (.385, Y + .385, -49.12), frame_black)
for o, q in ((receiver, .255), (rim, .27)):
    cut(o, box((-q, Y - q, -49.6), (q, Y + q, -48.2), frame_black))
cut(receiver, rod((-1, Y, -48.92), (1, Y, -48.92), .08, frame_black, 16))
upper = prism(round_off([(-.62, 5.08), (.62, 5.08), (.62, 6.95), (-.62, 6.95)], .06), 'z', PLATE_Z, PLATE_Z + .05, frame_black)
cut(upper, box((-.2, 6.28, PLATE_Z - .2), (.2, 6.68, PLATE_Z + .2), frame_black))
put('trailer_hitch', halves, face, cheeks, receiver, rim, upper, box((-.6, 5.08, -48.35), (.6, 5.12, PLATE_Z + .04), frame_black), box((-.72, 5.0, -48.7), (.72, 5.05, -48.1), frame_black), box((-.74, 3.68, -48.7), (.74, 3.73, -48.08), frame_black), twin=False)
two('hitch_front_bolts', bolt((5.12, 6.4, -45.9), (1, 0, 0), .1, .42), rod((5.12, 6.4, -45.9), (5.15, 6.4, -45.9), .15, zinc, 16))
two('hitch_side_bolts', [bolt((5.12, h, -47.02), (1, 0, 0), .1, .98) + [rod((5.12, h, -47.02), (5.15, h, -47.02), .15, zinc, 16)] for h in (6.15, 6.68)])
two('hitch_side_nuts', [nut((4.28, h, -47.02), (-1, 0, 0), .1, .12, .06) for h in (6.15, 6.68)])
two('hitch_lower_bolts', bolt((4.7, 5.77, -46.33), (0, -1, 0), .1, .4), rod((4.7, 5.77, -46.33), (4.7, 5.74, -46.33), .15, zinc, 16))
two('rear_bumper_nuts', [nut((x, y, PLATE_Z + .06), (0, 0, 1), .08, .1, .08) for x, y in ((5.36, 6.1), (5.3, 6.65))])
put('rear_bumper_bolts', [bolt((x, 5.7, -47.71), (0, 0, -1), .08, .42) for x in (-.45, .45)], twin=False)

# ---- the spare tire: 275/65R18 lies flat between the axle and the bumper
SPARE = V(0, 3.7, WINCH[2])
R, W, RIM18 = 9 * .254 + 2.75 * .65, 2.75, 9 * .254
tread = [(R, -.34), (R - .1, -.36), (R - .1, -.46), (R, -.48), (R - .01, -.84), (R - .11, -.86), (R - .11, -.96), (R - .03, -.98), (R - .09, -1.14), (R - .3, -1.28), (R - .75, -1.36), (R - 1.15, -1.33), (RIM18 + .28, -1.12), (RIM18 + .12, -1.05), (RIM18 + .02, -.99), (RIM18 + .02, -.8), (RIM18 + .2, -.75), (R - .8, -.95), (R - .35, -.8)]
tire = tread[::-1] + [(q, -h) for q, h in tread]
N = len(tire)
outer = {j for j, (q, h) in enumerate(tire) if q > R - .12 and .96 < abs(h)}
middle = {j for j, (q, h) in enumerate(tire) if q >= R - .02 and abs(h) < .85}
put('spare_tire', turn(tire, *SPARE, rubber, 108, lambda i, j: -.09 if j in outer and i % 3 == 0 else -.05 if j in middle and (i + (1 if tire[j][1] > 0 else 3)) % 6 == 0 else 0), twin=False)
well = [(2.42, -1.12), (2.44, -1.08), (2.44, -1.02), (2.28, -.98), (2.27, -.72), (2.12, -.62), (2.0, -.4), (2.0, .3), (2.14, .55), (2.27, .72), (2.28, .98), (2.44, 1.02), (2.44, 1.08), (2.42, 1.12), (2.36, 1.12), (2.22, 1.0), (2.2, .75), (2.07, .58), (1.93, .32), (1.93, -.42), (2.05, -.66), (2.2, -.77), (2.22, -1.0), (2.36, -1.12)]
disc = [(.4, .3), (.95, .3), (1.15, .42), (1.7, .5), (1.98, .3), (1.98, .5), (1.75, .68), (1.12, .6), (.92, .47), (.4, .47)]
o = turn(disc, *SPARE, cast, 60)
for i in range(6):
    a = math.radians(i * 60 + 30)
    w = [(1.18, -.17), (1.32, -.3), (1.74, -.44), (1.84, -.3), (1.86, 0), (1.84, .3), (1.74, .44), (1.32, .3), (1.18, .17)]
    cut(o, prism([(SPARE[0] + r * math.cos(a) - q * math.sin(a), SPARE[2] + r * math.sin(a) + q * math.cos(a)) for r, q in round_off(w, .08, 4)], 'y', SPARE[1], SPARE[1] + 1.2, cast))
    b = math.radians(i * 60)
    cut(o, rod(SPARE + V(.7 * math.cos(b), 0, .7 * math.sin(b)), SPARE + V(.7 * math.cos(b), 1, .7 * math.sin(b)), .1, cast, 16))
stem = SPARE + V(0, -.72, -2.1)
put('spare_wheel', turn(well, *SPARE, cast, 64), o, tube('tool', [stem, stem + V(0, -.12, .12), stem + V(0, -.3, .16)], .045, rubber, sides=10), twin=False)
# its winch: a drum in a housing under the crossmember, the cable, the plate under the wheel, and the tube for the crank
w = WINCH
o = turn([(.05, -.52), (.4, -.52), (.46, -.47), (.46, -.12), (.4, -.07), (.05, -.07)], *w, frame_black, 40)
put('spare_tire_winch', o, prism(round_off([(-.85, w[2] - .24), (.85, w[2] - .24), (.85, w[2] + .24), (-.85, w[2] + .24)], .15), 'y', 6.22, 6.3, steel), rod(w - V(0, .6, 0), w - V(0, .5, 0), .2, steel, 24),
    [box((w[0] + s * .5 - .03, 5.95, w[2] - .2), (w[0] + s * .5 + .03, 6.24, w[2] + .2), steel) for s in S2], box((-.16, 5.86, w[2] - .62), (.16, 6.16, w[2] - .3), frame_black),
    [rod(w + V(.36 * math.cos(a), -.54, .36 * math.sin(a)), w + V(.36 * math.cos(a), -.5, .36 * math.sin(a)), .04, zinc, 8) for a in np.radians(np.arange(30, 390, 60))], twin=False)
put('spare_tire_winch_bolts', [bolt((s * .7, 6.22, w[2]), (0, -1, 0), .075, .3) for s in S2], twin=False)
drop = SPARE + V(0, .3, 0)
put('spare_tire_winch_cable', rod(w - V(0, .55, 0), drop - V(0, .05, 0), .04, zinc, 12), [rod(w - V(0, h, 0), w - V(0, h + .02, 0), .05, zinc, 10) for h in np.arange(.75, 2.05, .13)], rod(drop + V(0, -.1, 0), drop + V(0, .3, 0), .07, steel, 16),
    ring_plate(round_off([(-.52, w[2] - .16), (.52, w[2] - .16), (.52, w[2] + .16), (-.52, w[2] + .16)], .12), 'y', drop[1] - .1, drop[1], steel), twin=False)
A, B = V(0, 6.02, w[2] - .6), V(0, 6.48, PLATE_Z + .01)
o = tube('tool', [A, A + (B - A) * .5, A + (B - A) * .93, B], [.085, .085, .085, .16], frame_black, sides=20, bend=False)
cut(o, tube('tool', [A + (B - A) * .2, A + (B - A) * .93, B + (B - A) * .02], [.055, .055, .135], frame_black, sides=16, bend=False))
put('spare_tire_crank_tube', o, twin=False)

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
