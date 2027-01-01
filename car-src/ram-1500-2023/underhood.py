"""The small parts under the hood and at the front: grille shutters, horns, washer system, wiper drive, hood props and release cable,
vacuum pump of the brakes, battery sensor, ignition capacitors, oil cooler tube, transmission vent and parking release cable,
refrigerant lines, plugs and bolts of the lights, tow hooks, sensors, ground points, and the bolts of some brackets.

    python car-src/ram-1500-2023/underhood.py OUT_FOLDER       (from the root of the repo)

No drawing in the service information has sizes for these parts. Shapes, counts of fasteners and what is fixed to what are read off the
drawings; every size and place is an estimate, fitted to the parts that are already drawn. Where a line runs between its two ends
is chosen so that it stays clear of its neighbours.
"""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
plastic = m.material('engine_plastic', (.03, .03, .032), 0, .55)
hose = m.material('hose', (.025, .025, .027), 0, .7)
conduit = m.material('conduit', (.02, .02, .021), 0, .75)
bottle = clear('washer_bottle', (.72, .82, .9), .62, .35)
yellow = m.material('cap_yellow', (.85, .6, .02), 0, .5)
white = m.material('plug_white', (.75, .75, .72), 0, .5)
seal = m.material('seal_green', (.05, .3, .12), 0, .6)
alone = lambda name, *a: put(name, *a, twin=False)
unit = lambda v: V(*v) / np.linalg.norm(V(*v))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
UP = .15                                                     # as in build.py: the body stands this much higher than the drawing it came from


def line(path, r, mat, sides=10, ry=None):
    """A pipe, hose or cable through points, bent smoothly, with rings only where it bends."""
    P, Q = [V(*p) for p in path], []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        Q += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, 9)[:-1]]
    Q.append(P[-1])

    def thin_out(i, j):
        d = Q[j] - Q[i]
        far = [np.linalg.norm(np.cross(q - Q[i], d)) / np.linalg.norm(d) for q in Q[i + 1:j]]
        if not far or max(far) < max(.009, r * .1):
            return [i]
        k = i + 1 + int(np.argmax(far))
        return thin_out(i, k) + thin_out(k, j)
    return tube('tool', [Q[k] for k in thin_out(0, len(Q) - 1) + [len(Q) - 1]], r, mat, ry, sides, False)


def hexbolt(p, out, size=.075, length=.2, mat=None):
    """A flange bolt: the hex head on its wide flange, and the shank."""
    p, d = V(*p), unit(out)
    return [tube('tool', [p, p + d * .03], size * 1.6, mat or zinc, sides=12), tube('tool', [p + d * .03, p + d * size * 1.3], size * 1.15, mat or zinc, sides=6), rod(p - d * length, p, size * .6, mat or zinc, 6)]


def hexnut(p, out, size=.075, stud=.1):
    """A flange nut on a stud."""
    p, d = V(*p), unit(out)
    return [tube('tool', [p, p + d * .03], size * 1.7, zinc, sides=12), tube('tool', [p + d * .03, p + d * size * 1.4], size * 1.18, zinc, sides=6), rod(p - d * .06, p + d * (size * 1.4 + stud), size * .62, zinc, 8)]


def pin(p, out, r=.11):
    """A push pin: the wide head, and the center that is pulled up to free it."""
    p, d = V(*p), unit(out)
    return tube('tool', [p - d * .1, p - d * .001, p, p + d * .03, p + d * .04, p + d * .041, p + d * .075], [r * .45, r * .45, r, r, r * .8, r * .55, r * .5], plug_grey, sides=12, bend=False)


def band(p, along, r, w=.09, mat=None):
    """A clip around a tube."""
    p, d = V(*p), unit(along)
    return rod(p - d * w / 2, p + d * w / 2, r, mat or zinc, 14)


def strap(p, along, r, to, w=.12, mat=None):
    """A clip around a tube and its flat arm to a point."""
    p, d, q = V(*p), unit(along), V(*to)
    out = q - p
    n = np.cross(d, unit(out))
    return [band(p, d, r + .025, w, mat), loft('tool', [[tuple(c + d * a * w / 2 + n * b * .016) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (p + unit(out) * r * .9, q + unit(out) * .08)], mat or zinc)]


def grommet(p, d, r):
    """Rubber where something goes through the bulkhead: a wide rim on both sides and a neck."""
    p, d = V(*p), unit(d)
    return tube('tool', [p - d * .34, p - d * .15, p - d * .13, p - d * .1, p - d * .095, p + d * .095, p + d * .1, p + d * .13, p + d * .16, p + d * .4], [r * .45, r * .6, r, r, r * .8, r * .8, r, r, r * .7, r * .42], rubber, sides=20, bend=False)


def bellows(a, b, r0, r1, n, mat):
    """A tube with ridges, such as a spring boot or a hose that bends."""
    a, b = V(*a), V(*b)
    return tube('tool', [a + (b - a) * t for t in np.linspace(0, 1, 2 * n + 1)], [r0 if i % 2 else r1 for i in range(2 * n + 1)], mat, sides=14, bend=False)


def eyelet(p, out, way, r=.12, wire=.045, length=.35):
    """A ring terminal under a bolt, with its crimp and the start of its wire."""
    p, d, w = V(*p), unit(out), unit(way)
    return [rod(p, p + d * .025, r, zinc, 16), brick(p + w * r * .8 + d * .015, w, d, r * .9, .03, r * .7, zinc), rod(p + w * r * 1.3 + d * .025, p + w * r * 2.6 + d * .025, wire * 1.25, zinc, 10),
            line([p + w * r * 2.4 + d * .025, p + w * (r * 2.4 + length * .5) + d * .03, p + w * (r * 2.4 + length) + d * .08], wire, black, 8)]


for name in ('underhood', 'front_end', 'wipers_and_hood', 'air_conditioning'):    # four files, so that each stays small
    start(name)
now[0] = 'front_end'

# ================ grille shutters: a deep frame in front of the condenser, two banks of vanes, and the motor in the post between them
W0, Y0, Y1, F0, F1 = 3.42, 7.24, 10.93, 5.7, 6.5
frame = prism(round_off([(-W0, Y0), (W0, Y0), (W0, Y1 - .35), (W0 - .5, Y1), (-W0 + .5, Y1), (-W0, Y1 - .35)], .12, 4), 'z', F0, F1, plastic)
cut(frame, prism([(-W0 + .07, Y0 + .07), (W0 - .07, Y0 + .07), (W0 - .07, Y1 - .38), (W0 - .53, Y1 - .07), (-W0 + .53, Y1 - .07), (-W0 + .07, Y1 - .38)], 'z', 5, 7, plastic))
LOW = 8.0                                                    # below the vanes the frame is open
body = [frame, box((-W0 + .03, LOW - .06, F0 + .1), (W0 - .03, LOW + .02, F1 - .1), plastic), box((-W0, Y0 - .24, F0), (W0, Y0 + .03, F0 + .06), plastic),
        prism(round_off([(-.24, Y0 + .02), (.24, Y0 + .02), (.24, Y1 - .02), (-.24, Y1 - .02)], .08, 4), 'z', F0 + .05, F1 - .04, plastic)]
body += [prism(ribbon([(F1 - .08, Y0 + .02), (F1 - .16, Y0 + .3), (F0 + .3, LOW - .12), (F0 + .26, LOW)], .06), 'x', x - .025, x + .025, plastic) for x in (-2.75, -1.95, -1.1, 1.1, 1.95, 2.75)]
body += [box((min(s * .24, s * 3.36), Y0 + .36, F0 + .28), (max(s * .24, s * 3.36), Y0 + .41, F0 + .33), plastic) for s in (-1, 1)]
body += [box((min(s * 1.79, s * 1.83), LOW, F0 + .08), (max(s * 1.79, s * 1.83), Y1 - .05, F0 + .34), plastic) for s in (-1, 1)]
for s in (-1, 1):                                            # ears: two up to the top of the radiator support, two down to its lower bar
    body += [box((s * 2.62 - .2, Y1 - .04, F0), (s * 2.62 + .2, 11.5, F0 + .05), plastic), box((s * 2.62 - .2, 11.45, 5.61), (s * 2.62 + .2, 11.78, 5.67), plastic), box((s * 2.62 - .2, 11.45, 5.61), (s * 2.62 + .2, 11.5, F0 + .05), plastic)]
    body += [box((s * 3.1 - .17, 6.12, 5.51), (s * 3.1 + .17, 6.34, 5.56), plastic), box((s * 3.1 - .17, 6.29, 5.51), (s * 3.1 + .17, 6.34, F0 + .05), plastic), box((s * 3.1 - .17, 6.3, F0), (s * 3.1 + .17, Y0, F0 + .05), plastic)]
    body += [box((min(s * W0, s * (W0 + .14)), y - .16, F0 + .02), (max(s * W0, s * (W0 + .14)), y + .16, F0 + .07), plastic) for y in (8.1, 9.2, 10.2)]      # where the side air guides are pinned
alone('grille_shutter_frame', body)
vanes = []
for s in (-1, 1):                                            # drawn closed: each vane laps over the next one, and turns on a pin at both ends
    for y in np.linspace(LOW + .27, Y1 - .42, 7):
        x0, x1 = sorted((s * .27, s * (W0 - .1 - .42 * (y > 10.3))))
        vanes.append(prism([(F0 + .47, y - .2), (F0 + .52, y - .19), (F0 + .55, y + .02), (F0 + .47, y + .19), (F0 + .42, y + .2), (F0 + .47, y + .02)], 'x', x0, x1, black))
        vanes.append(rod((x0 - .03, y, F0 + .5), (x1 + .03, y, F0 + .5), .035, black, 8))
alone('grille_shutter_vanes', vanes)
alone('grille_shutter_motor', prism(round_off([(-.2, 9.0), (.2, 9.0), (.2, 9.95), (-.2, 9.95)], .06, 3), 'z', F1 - .04, F1 + .14, plastic), rod((0, 9.68, F1 + .1), (0, 9.68, F1 + .19), .15, plastic, 20), rod((0, 9.68, F1 + .18), (0, 9.68, F1 + .21), .06, zinc, 10),
      [rod((s * .13, y, F1 + .13), (s * .13, y, F1 + .16), .035, zinc, 8) for s in (-1, 1) for y in (9.07, 9.88)], [box((x - .012, 9.12, F1 + .13), (x + .012, 9.45, F1 + .155), plastic) for x in (-.08, 0, .08)], plug((0, 9.02, F1 + .05), (0, -1, 0), (0, 0, 1), .22, .12, .24),
      line([(0, 8.7, F1 + .05), (0, 8.2, F1 + .03), (.03, 7.75, F1 + .02), (.1, 7.4, F1 + .03), (.5, 7.33, F1 + .05), (2.6, 7.33, F1 + .05)], .04, conduit, 8))
alone('grille_shutter_screws', [hexbolt((s * 2.62, 11.66, 5.67), Z, .06, .2) for s in (-1, 1)], [hexbolt((s * 3.1, 6.22, 5.56), Z, .06, .2) for s in (-1, 1)])

# ---- the cover below the radiator: from the lower edge of the shutters down and back under the radiator
GUARD = [(5.8, 7.2), (5.84, 6.62), (6.28, 6.42), (6.32, 6.12), (6.22, 5.96), (5.72, 5.9), (5.66, 5.82), (5.2, 5.8), (5.14, 5.72), (4.8, 5.7)]
guard = prism([(z, y) for z, y in GUARD] + [(z + dz, y + dy) for (z, y), (dz, dy) in list(zip(GUARD, [(-.035, -.01), (-.035, -.03), (-.04, -.04), (-.045, 0), (-.02, .04), (0, .045), (0, .045), (0, .045), (0, .045), (0, .045)]))[::-1]], 'x', -3.7, 3.7, plastic)
GUARD_PINS = [(x, 5.7, 4.94) for x in (-2.9, 0, 2.9)] + [(x, 5.8, 5.42) for x in (-1.1, .7)]
for x, y, z in GUARD_PINS[:3]:
    cut(guard, box((x - .2, y - .5, 4.6), (x + .2, y + .5, 4.72), plastic))
cups = [prism(ribbon([(x - .2, 5.7), (x - .2, 4.86 if z < 5.2 else z - .16), (x + .2, 4.86 if z < 5.2 else z - .16), (x + .2, 5.7)], .035), 'y', y - .05, y + .02, plastic) for x, y, z in GUARD_PINS]      # the raised edge around each pin
ribs = [prism([(6.26, 6.4), (6.29, 6.12), (6.2, 6.0), (5.9, 5.96), (5.85, 6.55)], 'x', x - .02, x + .02, plastic) for x in np.linspace(-3.4, 3.4, 9)]
alone('radiator_lower_seal', guard, cups, ribs, [box((min(s * 3.66, s * 3.74), 5.72, 4.85), (max(s * 3.66, s * 3.74), 5.98, 6.2), plastic) for s in (-1, 1)])
alone('radiator_lower_seal_pins', [pin((x, 7.09, 5.8), Z, .085) for x in (-2.9, -1.0, 1.0, 2.9)], [pin(p, -Y, .11) for p in GUARD_PINS])

# ================ horns: two on one bracket at the top of the radiator support, their trumpets coiled inside the housing
HORNS = [V(4.17, 10.25, 6.12), V(5.12, 10.25, 6.12)]
horns, d = [], unit((0, -.18, .98))
for i, c in enumerate(HORNS):
    horns.append(tube('tool', [c + d * k for k in (-.2, -.18, -.1, -.03, -.01, .01, .03, .05, .13, .2, .22)], [.2, .3, .36, .4, .435, .435, .4, .36, .3, .16, .06], black, sides=28, bend=False))
    horns.append(tube('tool', [c - d * .2, c - d * .3, c - d * .32], [.13, .13, .09], black, sides=16, bend=False))
    horns.append(tube('tool', [c + d * .1 + V(-.28 * math.cos(a), -.28 * math.sin(a), 0) * k for a, k in ((0, 1), (.8, 1.05), (1.7, 1.15), (2.6, 1.3), (3.0, 1.45))], [.05, .07, .09, .12, .14], black, sides=12))      # the trumpet
    horns += [rod(c + d * .2, c + d * .26, .045, zinc, 8), [brick(c + V(.33 * math.cos(a), .33 * math.sin(a), 0) - d * .1, d, Y, .06, .06, .2, black) for a in np.radians((60, 180, 300))]]
    horns.append(brick(c + V(0, -.02, -.32), -Y, Z, .16, .1, .42, black))
alone('horns', horns)
alone('horn_bracket', prism(round_off([(3.95, 11.35), (4.35, 11.35), (4.35, 11.05), (5.3, 10.78), (5.3, 10.3), (4.95, 10.3), (4.95, 10.55), (4.35, 10.72), (4.35, 10.3), (3.99, 10.3), (3.99, 11.0)], .06, 3), 'z', 5.72, 5.77, frame_black), box((3.95, 11.3, 5.6), (4.35, 11.35, 5.77), frame_black), box((3.95, 11.3, 5.6), (4.35, 11.79, 5.65), frame_black),
      box((4.27, 11.3, 5.6), (4.31, 11.42, 5.75), frame_black), [rod(c + V(0, 0, -.36), c + V(0, 0, -.32), .1, zinc, 12) for c in HORNS])
alone('horn_bracket_bolt', hexbolt((4.13, 11.62, 5.65), Z, .065, .2))
alone('horn_wiring', [plug(c + V(0, -.42, -.27), (0, -1, 0), (0, 0, 1), .16, .13, .22) for c in HORNS], line([HORNS[0] + V(0, -.68, -.27), HORNS[0] + V(.12, -.86, -.27), HORNS[0] + V(.7, -.9, -.27), HORNS[1] + V(-.08, -.8, -.27), HORNS[1] + V(0, -.68, -.27)], .035, conduit, 8), line([HORNS[1] + V(-.2, -.88, -.27), HORNS[1] + V(.35, -.95, -.35), (5.75, 9.35, 5.45), (6.15, 9.72, 5.05)], .045, conduit, 8))

now[0] = 'wipers_and_hood'
# ================ washer: the bottle in front of the left wheel, pump and level switch in its lower part, a hose to two nozzles in the hood
def slab_ring(y, x0, x1, z0, z1, r=.22):
    return [(x, y, z) for x, z in round_off([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], r, 5)]


tank = loft('tool', [slab_ring(*q) for q in ((6.3, 5.3, 6.95, 5.14, 5.87), (6.36, 5.22, 7.03, 5.08, 5.94), (7.0, 5.18, 7.12, 4.95, 5.95), (7.04, 5.12, 7.18, 4.88, 6.0), (7.55, 5.12, 7.28, 4.68, 6.3), (7.6, 5.17, 7.24, 4.72, 6.26), (8.2, 5.17, 7.24, 4.5, 6.24), (8.55, 5.22, 7.1, 4.45, 6.1), (8.78, 5.32, 6.5, 4.6, 5.8), (8.86, 5.4, 6.2, 4.7, 5.6))], bottle)
cut(tank, prism([(5.5, 5.9), (6.4, 5.9), (6.4, 6.98), (5.5, 6.98)], 'x', 6.72, 7.5, bottle))      # the recess for the pump
neck = tube('tool', [(5.75, 8.8, 5.1), (5.72, 9.3, 5.08), (5.62, 10.0, 5.14), (5.58, 10.6, 5.28), (5.58, 11.12, 5.32)], [.32, .25, .2, .2, .22], bottle, sides=20)
alone('washer_bottle', tank, neck, rod((5.58, 11.08, 5.32), (5.58, 11.14, 5.32), .27, bottle, 20), box((5.2, 9.9, 5.1), (5.5, 10.2, 5.24), bottle), box((4.68, 9.86, 5.205), (5.24, 10.24, 5.25), bottle), box((5.0, 7.7, 5.24), (5.2, 8.05, 5.3), bottle), box((4.68, 6.7, 5.205), (5.24, 7.02, 5.25), bottle),
      [box((x, 7.62, 6.2), (x + .05, 8.3, 6.31), bottle) for x in (5.7, 6.3)], [box((5.5, y, 6.2), (5.8, y + .02, 6.275), bottle) for y in (7.8, 8.0, 8.2)])
cap = V(5.58, 11.14, 5.32)
alone('washer_cap', tube('tool', [cap, cap + Y * .02, cap + Y * .1, cap + Y * .13], [.29, .3, .3, .24], yellow, sides=24, bend=False), brick(cap + V(.22, .06, 0), X, Y, .2, .05, .2, yellow, .8), [brick(cap + V(.1 * k, .13, -.02), Y, Z, .025, .16 - .05 * abs(k), .012, black) for k in (-1, 0, 1)], brick(cap + V(0, .13, .09), Y, Z, .28, .025, .012, black))
alone('washer_bottle_bolts', hexbolt((4.82, 10.05, 5.25), Z, .06, .15), hexbolt((4.82, 6.86, 5.25), Z, .06, .15))
pump = V(6.92, 6.42, 5.72)
alone('washer_pump', tube('tool', [pump - Y * .2, pump - Y * .18, pump, pump + Y * .02, pump + Y * .42, pump + Y * .46], [.1, .135, .135, .15, .15, .11], plastic, sides=20, bend=False), rod(pump - V(.05, .1, 0), pump - V(.26, .1, 0), .055, plastic, 12), rod(pump - V(.1, .1, 0), pump - V(.17, .1, 0), .09, rubber, 14),
      rod(pump - V(0, .1, -.1), pump - V(0, .1, -.28), .04, plastic, 10), rod(pump - V(0, .1, -.2), pump - V(0, .1, -.23), .052, plastic, 10), plug(pump + Y * .44, (0, 1, 0), (0, 0, 1), .19, .14, .24))
alone('washer_level_switch', rod((5.17, 6.6, 5.4), (5.1, 6.6, 5.4), .17, white, 20), box((5.08, 6.52, 5.32), (5.14, 6.74, 5.6), white), rod((5.16, 6.6, 5.4), (5.42, 6.6, 5.4), .07, white, 12), plug((5.09, 6.6, 5.4), (-1, 0, 0), (0, 1, 0), .16, .12, .2))
wash = [tuple(pump + V(0, -.1, .22)), (6.94, 6.29, 6.14), (7.02, 6.34, 6.33), (7.16, 6.52, 6.44), (7.28, 6.85, 6.4), (7.4, 7.35, 6.17), (7.45, 8.2, 5.6), (7.42, 8.9, 4.7), (7.6, 9.9, 4.25), (8.3, 10.75, 3.5), (8.85, 10.85, 2.3), (8.98, 10.75, 0), (8.98, 10.8, -2.4), (8.75, 11.2, -3.5), (8.35, 11.9, -3.88), (8.0, 12.35, -3.93), (7.2, 12.3, -3.95), (5.6, 12.7, -3.95), (4.2, 13.0, -3.85), (3.5, 13.08, -3.75)]
wash2 = [(3.42, 13.08, -3.75), (2.4, 13.02, -3.8), (0, 13.0, -3.82), (-2.4, 13.02, -3.8), (-3.4, 13.08, -3.75)]
alone('washer_hose', line(wash, .042, hose, 8), line(wash2, .042, hose, 8), [band(wash[i], V(*wash[i + 1]) - V(*wash[i - 1]), .062, .1, plastic) for i in (6, 10, 11, 12, 16)], [rod((x, 13.02, -3.75), (x, 13.15, -3.75), .055, plastic, 10) for x in (3.46, -3.4)],
      [strap(wash[i], (0, 0, 1), .05, (9.12, wash[i][1], wash[i][2]), .1, plastic) for i in (11, 12)])
alone('washer_nozzles', [[tube('tool', [(x, 13.14, -3.75), (x, 13.42, -3.75), (x, 13.43, -3.75), (x, 13.52, -3.75)], [.05, .05, .1, .1], plastic, sides=12, bend=False), brick((x, 13.5, -3.72), Y, Z, .34, .2, .14, plastic, .92), brick((x, 13.6, -3.83), -Z, Y, .26, .1, .08, plastic, .8),
      [rod((x + q, 13.6, -3.9), (x + q, 13.61, -3.93), .022, zinc, 8) for q in (-.07, .07)]] for x in (3.46, -3.4)])

# ================ wiper drive below the cowl cover: a tube frame, the motor under its cast center, the crank and two links on top, and the pivots
TILT = unit((0, .66, .75))                                   # the pivots lean forward, to the arms
PIV = [V(6.6, 13.62, -4.92), V(-1.0, 13.66, -4.92)]
HUB = V(2.4, 13.52, -5.2)                                    # the shaft of the motor, at the top of the cast center
MOUNT = V(2.4, 13.47, -4.66)                                 # the bolt in front of it
module = [line([(7.3, 13.52, -5.02), (6.9, 13.52, -5.02), (5.4, 13.5, -5.08), (3.7, 13.52, -5.3), (2.74, 13.53, -5.37)], .075, steel, 12), line([(2.06, 13.53, -5.37), (1.1, 13.52, -5.3), (0, 13.54, -5.05), (-1.4, 13.54, -5.03), (-1.75, 13.54, -5.03)], .075, steel, 12)]
module += [tube('tool', [HUB + V(s * k, .01, -.17) for k in (.36, .38, .62, .64)], [.09, .11, .1, .08], cast, sides=16, bend=False) for s in (-1, 1)]      # the sockets for both tubes
for p, k_ in zip(PIV, (.88, 1.13)):                          # the shafts end in the heads of the wiper arms, above the cowl cover
    module += [tube('tool', [p + TILT * k for k in (0, .02, .2, .22, .3, .32)], [.11, .13, .13, .1, .1, .06], cast, sides=16, bend=False), rod(p + TILT * .3, p + TILT * k_, .055, steel, 10), rod(p + TILT * .46, p + TILT * .54, .075, steel, 12), brick(p + TILT * .1, (0, -.35, -1), Y, .22, .14, .2, cast, .8)]
module += [brick((7.25, 13.52, -5.02), X, Y, .24, .05, .3, steel), rod((-1.7, 13.54, -5.03), (-2.05, 13.54, -5.03), .1, rubber, 14)]
half = [(.46, -.3), (.46, -.12), (.3, .1), (.2, .26), (.17, .56), (.1, .64)]      # wide at the tubes, narrow at the bolt
plate = prism(round_off([(HUB[0] + x, HUB[2] + z) for x, z in half] + [(HUB[0] - x, HUB[2] + z) for x, z in half[::-1]], .07, 4), 'y', 13.46, 13.52, cast)
cut(plate, prism(round_off([(2.3, -4.91), (2.5, -4.91), (2.48, -4.79), (2.32, -4.79)], .03, 3), 'y', 13, 14, cast))      # the window between its two legs
cut(plate, rod(HUB - Y, HUB + Y, .16, cast, 24))             # the neck of the motor comes up through it
rim = [box((1.98, 13.45, -5.52), (2.82, 13.57, -5.49), cast)] + [prism([(z, 13.4), (z1, 13.4), (z1, 13.56), (z, 13.56)], 'x', *sorted((HUB[0] + s * a, HUB[0] + s * (a + .03))), cast) for s in (-1, 1) for a, z, z1 in ((.145, -4.92, -4.7),)]
module += [plate, rim, tube('tool', [MOUNT - Y * k for k in (.175, .165, .11, .1, .04, .03, 0)], [.09, .1, .1, .08, .08, .1, .1], rubber, sides=18, bend=False)]
alone('wiper_linkage', module)
PIN = HUB + V(.27, .135, .21)                                # the pin that both links turn on, at the end of the crank
c_ = unit((.27, 0, .21))
CRANK = [brick(HUB + Y * .11 - c_ * .09, c_, Y, .17, .05, np.linalg.norm(V(.27, 0, .21)) + .17, steel, .85)]
tips = [p - TILT * .1 + V(.16, -.24, .211) for p in PIV]
levers = [[brick(p - TILT * .1 - unit(q_ - p + TILT * .1) * .08, q_ - p + TILT * .1, TILT, .15, .045, .36 + .15, steel, .8), rod(p - TILT * .15, p + TILT * .004, .045, steel, 12)] for p, q_ in zip(PIV, tips)]
ends = [(PIN + Y * .07, t + TILT * .06) for t in tips]
links = [[line([a, b], .042, steel, 10), [rod(e + unit(o - e) * k, e + unit(o - e) * (k + .025), .055, white, 10) for e, o in ((a, b), (b, a)) for k in (.13, .175, .22)]] for a, b in ends]
alone('wiper_links', CRANK, levers, links, [tube('tool', [t + TILT * k for k in (.01, .02, .09, .11)], [.06, .08, .08, .045], white, sides=14, bend=False) for t in tips], tube('tool', [PIN + Y * k for k in (.02, .03, .11, .14)], [.07, .1, .1, .055], white, sides=16, bend=False))
M0 = V(2.16, 13.215, -5.16)                                  # the motor lies under the center and reaches to the right, just above the air duct of the windshield
alone('wiper_motor', tube('tool', [M0 - X * k for k in (0, .06, .08, .14, .16, .78, .86, .87, .98, 1.02)], [.2, .236, .236, .236, .225, .225, .17, .1, .1, .065], cast, sides=28, bend=False),
      tube('tool', [HUB - Y * k for k in (.42, .4, .3, .29, .1, .07)], [.2, .25, .25, .27, .27, .2], cast, sides=24, bend=False), rod(HUB - Y * .08, HUB + Y * .06, .135, cast, 24), rod(HUB, HUB + Y * .25, .04, zinc, 12), brick(HUB + V(-.3, -.3, .03), X, Y, .36, .21, .34, cast),
      [brick(HUB + V(x, -.1, z), Y, X, .12, .12, .04, cast) for x, z in ((-.3, -.18), (.3, -.18))], brick(HUB + V(0, -.1, .2), Y, X, .12, .12, .04, cast), [rod(M0 + V(-.02, .215 * math.sin(a), .215 * math.cos(a)), M0 + V(-.18, .215 * math.sin(a), .215 * math.cos(a)), .035, zinc, 8) for a in np.radians((-35, 145, 235))],
      brick(HUB + V(.2, -.29, .0), X, Y, .3, .2, .2, plastic), plug(HUB + V(.4, -.29, .0), X, Y, .24, .16, .26), line([HUB + V(.72, -.29, 0), HUB + V(.95, -.33, .04), (3.7, 12.98, -5.0), (4.05, 12.96, -4.78), (4.1, 12.95, -4.6)], .045, conduit, 8), rod((4.1, 12.95, -4.66), (4.1, 12.95, -4.54), .11, rubber, 16))
alone('wiper_motor_screws', [hexbolt(HUB + V(x, 0, z), Y, .042, .14) for x, z in ((-.3, -.18), (.3, -.18), (0, .2))])
alone('wiper_crank_nut', hexnut(HUB + Y * .135, Y, .055, .03))
alone('wiper_linkage_bolts', hexbolt((7.43, 13.545, -5.02), Y, .055, .12), hexbolt(MOUNT, Y, .055, .12))

# ================ hood: a gas prop on each side, and the release cable
low_, high_ = V(8.72, 11.42, 2.35), V(7.84, 12.78, -2.2)
q = unit(low_ - high_)
socket = lambda p, s: [tube('tool', [p - q * s * .17, p - q * s * .08, p + q * s * .1, p + q * s * .24, p + q * s * .28], [.05, .12, .12, .075, .06], plastic, sides=14, bend=False), brick(p + Y * .1 - q * .07, q, Y, .2, .035, .14, zinc)]
put('hood_prop', tube('tool', [high_ + q * .26, high_ + q * .3, high_ + q * 3.85, high_ + q * 3.9, high_ + q * 3.92, high_ + q * 3.97], [.06, .105, .105, .09, .06, .06], black, sides=18, bend=False), rod(high_ + q * 3.9, low_ - q * .22, .042, chrome, 12), socket(high_, 1), socket(low_, -1))
put('hood_prop_ball_studs', [[tube('tool', [b, b + d_ * .1, b + d_ * .11, b + d_ * .16], [.09, .09, .045, .045], zinc, sides=6, bend=False), rod(b, a, .045, zinc, 10), tube('tool', [a + d_ * k for k in (-.075, -.055, 0, .055, .075)], [.02, .05, .072, .05, .02], zinc, sides=12, bend=False)] for a, b, d_ in ((low_, V(9.12, 11.42, 2.35), -X), (high_, V(7.52, 12.78, -2.2), X))])
put('hood_prop_bracket', prism(round_off([(2.0, 11.2), (2.7, 11.2), (2.7, 11.64), (2.0, 11.64)], .1, 4), 'x', 9.12, 9.19, frame_black), [rod((9.07, y, z), (9.13, y, z), .06, zinc, 8) for y, z in ((11.32, 2.12), (11.32, 2.58))], twin=True)
pull = [(.62, 11.36, 8.02), (.95, 11.35, 7.85), (1.4, 11.33, 7.2), (1.9, 11.42, 6.35), (2.5, 11.5, 5.9), (3.2, 11.5, 5.86), (4.9, 11.5, 5.78), (6.0, 11.42, 5.3), (7.2, 11.28, 4.5), (8.3, 11.12, 3.5), (8.85, 11.05, 2.2), (8.98, 11.0, 0), (8.92, 11.0, -2.3), (8.4, 11.0, -3.4), (7.3, 10.98, -3.82), (6.2, 11.0, -3.88), (5.5, 11.02, -4.02), (5.36, 11.02, -4.6), (5.35, 10.6, -5.0), (5.42, 9.7, -5.3), (5.62, 9.15, -5.62), (6.3, 8.95, -6.0), (6.95, 8.96, -6.4), (7.14, 9.02, -6.85), (7.15, 9.04, -7.1)]
alone('hood_release_cable', line(pull, .038, black, 8), rod((.5, 11.36, 8.06), (.66, 11.36, 8.01), .06, plastic, 10), grommet((5.42, 11.02, -4.27), (-.05, 0, 1), .2), [band(pull[i], V(*pull[i + 1]) - V(*pull[i - 1]), .06, .1, plastic) for i in (4, 6, 7, 10, 11, 12, 14)],
      [strap(pull[i], (0, 0, 1), .045, (9.12, pull[i][1], pull[i][2]), .1, plastic) for i in (10, 11, 12)])
D = V(7.15, 9.17, -7.35)                                     # the bottom of the dash: the housing of the handle is clipped to it
alone('hood_release_handle', box(D + V(-.2, -.07, -.33), D + V(.2, .0, .27), plastic), [box((D[0] + a, 8.95, -7.6), (D[0] + a + .035, 9.12, -7.1), plastic) for a in (-.2, .165)], box((6.95, 8.95, -7.13), (7.35, 9.12, -7.09), plastic), rod((6.95, 9.03, -7.52), (7.35, 9.03, -7.52), .035, zinc, 10),
      [box(D + V(a, -.02, z), D + V(a + .06, .1, z + .1), plastic) for a in (-.14, .08) for z in (-.2, .1)],      # the hooks that go into the dash
      prism(round_off([(6.97, -7.2), (7.33, -7.2), (7.33, -7.55), (7.46, -7.68), (7.46, -7.95), (6.84, -7.95), (6.84, -7.68), (6.97, -7.55)], .06, 4), 'y', 8.93, 9.0, plastic), prism([(-7.95, 9.0), (-7.9, 8.93), (-7.93, 8.8), (-7.99, 8.8), (-8.0, 8.97)], 'x', 6.88, 7.42, plastic), [box((6.94, 8.915, z), (7.36, 8.935, z + .025), plastic) for z in (-7.88, -7.82, -7.76)])

now[0] = 'underhood'
# ================ brakes: the electric vacuum pump at the front of the engine, its hose and the check valve in the booster
E = V(3.5, 8.72, 1.98)
lobes = lambda y, r: [tuple(E + V(r * k * math.cos(a), y, r * k * math.sin(a))) for k, a in [(1 - .13 * max(0, math.cos(6 * a_)) ** 4, a_) for a_ in np.linspace(0, 2 * math.pi, 60, endpoint=False)]]      # the cap has a notch for each of its six screws
alone('vacuum_pump', tube('tool', [E + Y * k for k in (-.82, -.8, -.7, -.69, .1, .11, .22)], [.24, .29, .29, .31, .31, .38, .38], cast, sides=28, bend=False), rod(E - Y * .88, E - Y * .8, .16, plastic, 16),
      loft('tool', [lobes(*q_) for q_ in ((.2, .4), (.24, .42), (.6, .4), (.7, .36), (.74, .27))], black), rod(E + Y * .73, E + Y * .77, .06, black, 14), [rod(E + V(.385 * math.cos(a), .2, .385 * math.sin(a)), E + V(.385 * math.cos(a), .28, .385 * math.sin(a)), .035, zinc, 8) for a in np.radians(np.arange(0, 360, 60))],
      [brick(E + V(0, -.02, 0), (0, 0, s), Y, .24, .14, .52, cast, .8) for s in (-1, 1)], [tube('tool', [E + V(0, k, s * .5) for k in (-.12, -.1, -.03, .0, .05, .08)], [.1, .13, .13, .1, .13, .11], rubber, sides=16, bend=False) for s in (-1, 1)],
      rod(E + V(.18, .14, -.25), E + V(.3, .14, -.4), .06, black, 12), line([E + V(.33, .12, .1), E + V(.46, .1, .14), E + V(.48, -.15, .16)], .045, conduit, 8), tube('tool', [E + V(.48, k, .16) for k in (-.12, -.14, -.6, -.62)], [.05, .075, .075, .05], conduit, sides=12, bend=False), plug(E + V(.48, -.6, .16), -Y, X, .18, .14, .22))
alone('vacuum_pump_bracket', [box((3.36, E[1] - .19, z - .14), (3.64, E[1] - .13, z + .14), steel) for z in (1.48, 2.48)], box((3.08, 8.22, 2.4), (3.64, 8.59, 2.45), steel), box((3.08, 8.1, 1.52), (3.13, 8.75, 2.45), steel), box((3.08, 8.22, 1.48), (3.64, 8.59, 1.53), steel),
      [box((2.72, y, 1.6), (3.11, y + .04, 1.95), steel) for y in (8.18, 8.62)], box((2.66, 8.06, 1.58), (2.72, 8.82, 1.92), steel), box((2.7, 8.22, 1.72), (3.1, 8.63, 1.76), steel))
alone('vacuum_pump_bolts', [hexbolt(E + V(0, .08, s * .5), Y, .055, .35) for s in (-1, 1)])
alone('vacuum_pump_bracket_bolts', [hexbolt((2.72, y, 1.76), X, .055, .15) for y in (8.12, 8.74)])
V0 = E + V(.28, .14, -.38)
vac = [tuple(V0), (3.94, 8.95, 1.36), (4.02, 9.4, 1.05), (4.02, 9.8, .85), (3.98, 10.3, .62), (4.15, 11.2, .2), (4.42, 11.75, -.5), (4.46, 11.95, -1.4), (4.4, 11.86, -2.05), (4.28, 11.72, -2.32)]
alone('brake_booster_hose', line(vac, .075, hose, 12), band(vac[0], V(.12, 0, -.17), .1, .16, plastic), band(vac[5], V(.1, .5, -.4), .095, .22, plastic), [band(vac[i], V(*vac[i + 1]) - V(*vac[i - 1]), .09, .07) for i in (4, 7)])
C = V(4.2, 11.62, -2.5)
n = unit((.18, .18, 1))
alone('brake_booster_check_valve', tube('tool', [C - n * .06, C, C + n * .01, C + n * .08], [.12, .12, .17, .17], rubber, sides=18, bend=False), tube('tool', [C + n * .08, C + n * .16, C + n * .17, C + n * .24], [.11, .11, .08, .08], plastic, sides=14, bend=False), plug(C + n * .13 + X * .08, (1, -.2, .1), (0, 0, 1), .15, .12, .2))

# ================ battery: the sensor on the negative clamp, the bolts and one arm of the tray
alone('battery_sensor', prism(round_off([(5.56, -1.36), (6.02, -1.36), (6.02, -.78), (5.56, -.78)], .05, 3), 'y', 11.56, 11.74, plastic), box((5.6, 11.74, -1.3), (5.98, 11.76, -.98), plastic), box((5.62, 11.6, -1.5), (5.82, 11.66, -1.3), zinc), box((5.62, 11.6, -1.52), (5.82, 11.73, -1.47), zinc),
      rod((5.79, 11.74, -1.14), (5.79, 11.77, -1.14), .1, zinc, 16), tube('tool', [(5.79, 11.65, -.8), (5.79, 11.65, -.74), (5.79, 11.65, -.72), (5.79, 11.65, -.56)], [.085, .085, .065, .065], plastic, sides=14, bend=False), plug((5.79, 11.65, -.58), Z, Y, .13, .13, .2), line([(5.79, 11.65, -.32), (5.77, 11.66, -.2), (5.6, 11.6, -.05), (5.38, 11.35, .02), (5.3, 10.9, 0)], .03, conduit, 8))
alone('battery_ground_terminal', rod((5.79, 11.768, -1.14), (5.79, 11.795, -1.14), .125, zinc, 20), loft('tool', [[(x + a * w, y + b * .011, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, z, w in ((5.785, 11.7815, -1.18, .1), (5.72, 11.7815, -1.42, .085), (5.65, 11.7815, -1.64, .08), (5.63, 11.74, -1.72, .08))], zinc),
      tube('tool', [(5.632, 11.745, -1.69), (5.63, 11.74, -1.705), (5.6, 11.725, -1.8), (5.57, 11.7, -1.89), (5.565, 11.695, -1.905)], [.09, .11, .115, .11, .095], zinc, sides=16, bend=False))      # one lug on the ends of both ground cables
alone('battery_sensor_nut', hexnut((5.79, 11.795, -1.14), Y, .06, .05))
alone('battery_tray_arm', prism(round_off([(5.42, 1.05), (5.98, 1.05), (5.88, 1.36), (5.52, 1.36)], .06, 3), 'y', 9.5, 9.56, frame_black), [prism([(1.05, 9.55), (1.3, 9.55), (1.05, 9.72)], 'x', x, x + .03, frame_black) for x in (5.46, 5.91)])
alone('battery_tray_bolts', [hexbolt((x, 9.58, z), Y, .065, .07) for x, z in ((7.8, -1.86), (8.06, -1.55), (7.8, .34), (8.06, .62))], hexbolt((5.7, 9.56, 1.2), Y, .065, .25), [hexbolt((7.45, 9.48, z), -Y, .065, .08) for z in (-1.9, .5)])
alone('air_box_bracket_bolts', [hexbolt((-4.52, 6.08, z), Y, .075, .25) for z in (-2.8, 2.0)], [hexbolt((-5.6, 8.55, z), -X, .075, .25) for z in (-2.8, 2.0)])

# ================ engine
# ignition capacitors at the back of both cylinder heads
for p, s, name in ((V(2.02, 8.02, -3.755), 1, ''), (V(-1.6, 8.45, -3.975), -1, '_r')):      # the right one sits higher, clear of the high-voltage cable
    alone('ignition_capacitor' + name, rod(p, p - Z * .03, .13, zinc, 16), brick(p + V(-s * .1, -.04, -.015), (-s, -.42, 0), Z, .14, .03, .14, zinc), tube('tool', [p + V(-s * k * .92, -k * .39, -.09) for k in (.17, .2, .44, .47)], [.075, .1, .1, .07], plastic, sides=14, bend=False), plug(p + V(-s * .43, -.183, -.09), (-s * .8, -.6, 0), Z, .13, .11, .16))
    alone('ignition_capacitor_nut' + name, hexnut(p - Z * .03, -Z, .05, .02), rod(p + Z * .12, p - Z * .02, .035, zinc, 8))
# engine oil cooler: a hose and a metal tube up to the water pump, a short hose to the lower radiator hose
F = V(-2.2, 0, 5.05)
a, b = seat(F + V(-.05, .36, .5)), seat(F + V(-.45, .26, -.75))
up_ = [a - V(0, .1, 0), a, a + V(.02, .2, .02), (-2.12, 7.2, 1.7), (-2.1, 7.6, 1.62), (-2.1, 8.4, 1.62), (-2.1, 9.2, 1.62), (-2.02, 9.65, 1.64), (-1.75, 9.92, 1.68), (-1.3, 10.02, 1.75), (-.9, 9.98, 1.95), (-.78, 9.72, 2.07), (-.71, 9.45, 2.08), (-.7, 9.0, 2.08)]
alone('oil_cooler_tube', line(up_[:5], .1, hose, 12), line(up_[4:-2], .07, steel, 12), line(up_[-3:-1], .11, hose, 12), rod(up_[-2], up_[-1], .075, steel, 12), clamp(a, (0, 1, .1), .115), clamp((-2.1, 7.52, 1.63), (0, 1, -.1), .115), clamp((-.74, 9.58, 2.08), (0, -1, 0), .125),
      band((-2.1, 7.78, 1.62), Y, .1, .16, steel), box((-2.12, 7.7, 1.68), (-2.08, 7.86, 2.36), steel), box((-2.12, 7.7, 2.32), (-1.47, 7.86, 2.36), steel), box((-1.65, 7.7, 2.32), (-1.45, 8.3, 2.36), steel))
alone('oil_cooler_tube_nut', hexnut((-1.55, 8.2, 2.36), Z, .065, .04))
alone('oil_cooler_hose', line([b + V(0, -.02, .15), b + V(0, .05, -.1), b + V(-.12, .06, -.22), b + V(-.32, -.04, -.12), b + V(-.38, -.16, .15), (-3.05, 6.25, 1.3), (-3.0, 6.2, 1.9), (-2.8, 6.2, 2.3), (-2.68, 6.15, 2.5)], .11, hose, 12), clamp(b + V(0, .0, .04), (0, .1, -1), .13), clamp((-2.8, 6.2, 2.3), (.3, -.1, .7), .13))
# starter: the nut and cable at its solenoid
s0 = V(1.88, .34, 1.42)
put('starter_cable', rod(s0 + Z * .01, s0 + Z * .04, .11, zinc, 16), line([s0 + V(.06, .03, .025), s0 + V(.12, .05, .06), s0 + V(.16, .06, .18)], .06, zinc, 10), line([s0 + V(.15, .06, .14), s0 + V(.28, .06, .28), s0 + V(.44, -.04, .36), s0 + V(.5, -.35, .36), s0 + V(.5, -.9, .3)], .08, red, 10), band(s0 + V(.17, .06, .24), (.1, 0, 1), .1, .12, black),
    plug(s0 + V(-.02, .1, -.06), (0, .35, 1), (1, 0, 0), .13, .1, .15), twin=False, level=True)
put('starter_cable_nut', hexnut(s0 + Z * .04, Z, .06, .03), twin=False, level=True)

# ================ transmission: vent tube, parking release cable, fasteners of the cooler lines
vent = [(.55, 7.92, -4.6), (.58, 8.07, -4.3), (.68, 8.15, -4.08), (.85, 8.42, -3.97), (1.2, 8.72, -3.96), (1.7, 9.0, -3.95), (1.95, 9.35, -3.92), (1.92, 9.75, -3.8), (1.88, 10.15, -3.6), (1.84, 10.42, -3.2), (1.8, 10.42, -2.8)]
alone('transmission_vent_tube', rod((.55, 7.62, -4.66), (.55, 7.9, -4.66), .05, plastic, 10), rod((.55, 7.84, -4.68), (.55, 7.96, -4.5), .075, plastic, 12), line(vent, .045, hose, 8), tube('tool', [vent[-1], V(*vent[-1]) + V(.0, 0, .02), V(*vent[-1]) + V(0, 0, .2), V(*vent[-1]) + V(0, 0, .23)], [.06, .095, .095, .07], plastic, sides=14, bend=False),
      [[band(vent[i], V(*vent[i + 1]) - V(*vent[i - 1]), .07, .12, plastic), brick(vent[i], (-.25, 1, 0), Z, .1, .06, .3, plastic)] for i in (3, 4, 5)])
K = V(1.42, 6.74, -6.0)                                      # the end of the lever on the transmission
park = [tuple(K + V(.1, .02, .75)), (1.72, 6.9, -4.95), (1.98, 7.15, -4.4), (2.2, 7.35, -4.02), (2.75, 7.3, -3.98), (3.2, 7.3, -3.8), (3.4, 7.42, -3.68), (3.52, 7.52, -3.62)]
J0, J1 = V(3.52, 7.52, -3.62), V(3.94, 7.76, -3.62)          # the union of the two cables
j = unit(J1 - J0)
over_ = [tuple(J1 + j * .1), (4.5, 7.95, -3.7), (5.0, 8.3, -3.8), (5.28, 8.7, -4.0), (5.36, 8.87, -4.25), (5.36, 8.9, -4.7), (5.28, 8.98, -5.1), (5.2, 9.05, -5.5)]
alone('park_release_cable', line(park, .045, conduit, 8), line([K, K + V(.1, .02, .8)], .02, steel, 8), bellows(K + V(.03, .005, .25), K + V(.095, .02, .72), .05, .07, 7, rubber), rod(K - V(.05, 0, 0), K + V(.07, 0, 0), .075, steel, 14), tube('tool', [K + V(.1, .02, .7), K + V(.1, .02, .74), K + V(.1, .02, .75), K + V(.11, .04, .95)], [.1, .1, .07, .06], plastic, sides=14, bend=False),
      tube('tool', [J0 - j * .16, J0 - j * .02, J0, J0 + j * .16, J0 + j * .17, J0 + j * .5, J0 + j * .56, J0 + j * .7], [.05, .06, .13, .13, .095, .095, .06, .05], plastic, sides=16, bend=False), [brick(J0 + j * .02 + V(s * .12, 0, 0), j, X, .1, .04, .16, plug_grey) for s in (-1, 1)],
      line(over_, .045, conduit, 8), grommet((5.37, 8.87, -4.27), (0, 0, 1), .19))
alone('park_release_lever', box((1.37, 6.42, -6.07), (1.41, 6.84, -5.93), steel), rod((1.2, 6.47, -6.0), (1.46, 6.47, -6.0), .09, steel, 14), rod(K - V(.06, 0, 0), K + V(.1, 0, 0), .035, steel, 10))
alone('park_release_bracket', prism(round_off([(1.36, 6.45), (1.72, 6.45), (1.72, 6.98), (1.36, 6.98)], .08, 4), 'z', -5.3, -5.25, steel), box((1.33, 6.2, -5.3), (1.38, 6.98, -4.98), steel), box((1.33, 6.2, -5.7), (1.38, 6.42, -5.25), steel))
alone('park_release_bracket_bolts', hexbolt((1.38, 6.32, -5.5), X, .055, .15), hexbolt((1.38, 6.75, -5.12), X, .055, .15))
put('transmission_cooler_line_nut', hexnut((-1.115, -.86, 5.48), Z, .055, .08), twin=False, level=True)
clamps, tabs = [], []
for z, p in ((-4.25, V(-1.9, 4.97, -4.25)), (-4.8, V(-1.8, 4.86, -4.8))):     # one clamp around both lines, bolted to the case
    r_ = unit((-.82, -.57, 0))
    s_ = V(0, 6.0 + (z + 4.5) * .05, z) + r_ * (1.765 if z > -4.5 else 1.66)
    clamps += [tube('tool', [p - Z * .07, p + Z * .07], .2, steel, .12, 16), brick(s_ + r_ * .025 + V(.03, .04, 0), p + V(0, .09, 0) - s_, r_, .14, .04, np.linalg.norm(p - s_) - .05, steel), brick(s_, r_, Z, .24, .16, .045, steel)]
    tabs += hexbolt(s_ + r_ * .045, r_, .05, .15)
alone('transmission_cooler_line_clamps', clamps)
alone('transmission_cooler_line_clamp_bolts', tabs)

# ================ refrigerant: pipes from the compressor across the front of the engine to the condenser, and along the right fender to the bulkhead
alu = cast
disc = [(2.43, 7.04, 1.4), (2.66, 7.06, 1.41), (2.92, 7.15, 1.45), (3.08, 7.3, 1.8), (3.1, 7.6, 2.5), (2.85, 7.95, 3.15), (2.2, 8.12, 3.38), (0, 8.12, 3.42), (-2.6, 8.12, 3.42), (-4.4, 8.2, 3.72), (-5.12, 8.35, 4.35), (-5.22, 8.6, 5.0), (-5.0, 8.74, 5.34), (-4.5, 8.75, 5.37), (-3.3, 8.75, 5.38)]
suct = [(2.2, 6.74, .95), (2.5, 6.8, .95), (2.8, 7.0, 1.0), (3.28, 7.1, 1.5), (3.42, 7.2, 2.4), (3.1, 7.55, 3.15), (2.3, 7.72, 3.55), (0, 7.72, 3.6), (-2.6, 7.75, 3.6), (-4.4, 7.8, 3.66), (-5.3, 8.0, 4.0), (-5.75, 8.35, 4.35)]
now[0] = 'air_conditioning'
alone('ac_discharge_line', line(disc[:8], .062, alu, 10), line([(1.9, 8.13, 3.39), (0, 8.12, 3.42), (-2.7, 8.12, 3.43)], .105, hose, 12), line(disc[8:], .062, alu, 10), [rod((x, y, z), (x + w, y, z), .118, alu, 14) for x, y, z, w in ((1.7, 8.13, 3.39, .3), (-2.5, 8.12, 3.43, -.3))],
      box((2.02, 6.99, 1.23), (2.52, 7.08, 1.5), alu), box((-3.32, 8.56, 5.3), (-3.1, 8.95, 5.5), alu),
      rod((-5.17, 8.42, 4.55), (-5.17, 8.66, 4.55), .06, alu, 10))
alone('ac_suction_jumper', line(suct, .085, alu, 12), line([(2.1, 7.73, 3.56), (0, 7.72, 3.6), (-2.6, 7.75, 3.62)], .13, hose, 12), [rod((x, y, z), (x + w, y, z), .145, alu, 14) for x, y, z, w in ((1.9, 7.73, 3.56, .3), (-2.4, 7.75, 3.62, -.3))], brick((2.17, 6.64, .95), Y, X, .24, .4, .15, alu), brick((-5.72, 8.33, 4.33), (-.75, .6, .55), Y, .24, .34, .1, alu))
G = unit((-.75, .6, .55))
big = [tuple(V(-5.79, 8.39, 4.38)), (-6.1, 8.6, 4.6), (-6.9, 8.78, 4.75), (-7.9, 9.3, 4.35), (-8.55, 10.1, 3.6), (-8.72, 10.5, 2.6), (-8.72, 10.55, .8), (-8.72, 10.55, -2.2), (-8.5, 10.65, -3.0), (-7.7, 10.8, -3.6), (-6.4, 10.85, -3.72), (-5.5, 10.85, -3.74), (-5.2, 10.85, -3.82), (-5.17, 10.85, -3.98)]
thin = [(-3.3, 7.25, 5.38), (-4.4, 7.22, 5.38), (-5.0, 7.3, 5.36), (-5.35, 7.6, 5.2), (-5.8, 8.05, 5.02), (-6.9, 8.5, 5.02), (-7.9, 8.95, 4.7), (-8.6, 9.9, 4.02), (-8.92, 10.6, 3.0), (-8.9, 10.85, 1.9), (-8.75, 10.75, 1.15)]
thin2 = [(-8.75, 10.75, -1.9), (-8.85, 10.95, -2.4), (-8.6, 11.0, -3.05), (-7.7, 11.12, -3.72), (-6.4, 11.16, -3.8), (-5.5, 11.16, -3.8), (-5.18, 11.15, -3.86), (-5.17, 11.15, -3.98)]
alone('ac_suction_liquid_line', line(big, .095, alu, 12), line(thin, .05, alu, 10), line(thin2, .05, alu, 10), bellows((-4.05, 7.23, 5.38), (-4.85, 7.27, 5.37), .072, .092, 11, hose), [band(p, (-1, .05, 0), .1, .12, alu) for p in ((-3.95, 7.23, 5.38), (-4.92, 7.28, 5.365))],
      tube('tool', [(-8.72, 10.57, z) for z in (1.35, 1.25, 1.1, -1.85, -2.0, -2.1)], [.1, .165, .165, .165, .165, .1], alu, sides=16, bend=False), brick(V(*big[0]) + G * .01, G, Y, .24, .34, .09, alu), box((-3.32, 7.08, 5.3), (-3.1, 7.42, 5.5), alu), box((-5.36, 10.68, -4.04), (-4.98, 11.3, -3.96), alu),
      [strap(p, w, r, (-9.15, p[1] + dy, p[2]), .16) for p, w, r, dy in ((big[5], Z, .1, -.25), ((-8.72, 10.57, -.4), Z, .165, -.28), (big[7], Z, .1, -.3))], rod((-8.72, 10.5, 2.35), (-8.72, 10.78, 2.35), .05, alu, 10), rod((-5.5, 7.78, 5.13), (-5.5, 8.05, 5.2), .045, alu, 10))
alone('ac_expansion_valve', box((-5.38, 10.66, -4.17), (-4.96, 11.32, -4.05), alu), box((-5.33, 10.7, -4.06), (-5.0, 10.74, -4.04), alu))
alone('ac_line_nuts', hexnut((-5.06, 11.0, -3.96), Z, .06, .04), hexnut((-3.22, 8.88, 5.5), Z, .055, .03), hexnut((-3.22, 7.36, 5.5), Z, .055, .03), hexbolt(V(2.52, 7.035, 1.3), X, .04, .1), hexbolt(V(2.03, 6.79, .95), Y, .05, .1), hexbolt(V(*big[0]) + G * .1 + V(0, .1, 0), G, .05, .15))
alone('ac_line_bracket_bolts', [hexbolt((-9.13, y, z), X, .06, .07) for y, z in ((10.25, 2.6), (10.29, -.4), (10.25, -2.2))])
ports = [((-8.72, 10.78, 2.35), Y, .1, black), ((-5.5, 8.05, 5.2), unit((0, 1, .25)), .12, black)]
alone('ac_service_port_caps', [[tube('tool', [V(*p) - d * .04, V(*p) + d * .12, V(*p) + d * .15], [r, r, r * .75], mat, sides=16, bend=False), [brick(V(*p) + unit(np.cross(d, V(math.cos(q_), 0, math.sin(q_)))) * r * .96 + d * .0, d, unit(np.cross(d, V(math.cos(q_), 0, math.sin(q_)))), .02, .03, .11, mat) for q_ in np.radians(np.arange(0, 360, 45))]] for p, d, r, mat in ports])
t = V(-5.17, 8.64, 4.55)
alone('ac_pressure_sensor', tube('tool', [t, t + Y * .1], .1, zinc, sides=6), tube('tool', [t + Y * k for k in (.1, .11, .2, .21, .24)], [.08, .13, .13, .1, .1], zinc, sides=18, bend=False), tube('tool', [t + Y * .23, t + Y * .42], .1, black, ry=.075, sides=14), plug(t + Y * .4, Y, Z, .17, .12, .2))
r0 = V(3.28, 7.1, 5.47)
alone('ac_receiver_plug', tube('tool', [r0 - Y * .1, r0 - Y * .08, r0 + Y * .01], [.09, .115, .115], alu, sides=16, bend=False), tube('tool', [r0 - Y * .13, r0 - Y * .09], .05, dark, sides=6))

# ================ LED lamps: no bulbs, only plugs and bolts
now[0] = 'front_end'
aim = unit((.69, 0, .72))                                    # square to the back of the housing
H = V(7.6, 9.46, 6.88) - aim * .76                          # the main connector of the lamp
put('headlight_connector', tube('tool', [H + aim * .03, H - aim * .04, H - aim * .045, H - aim * .1], [.15, .15, .125, .125], plug_grey, sides=20, bend=False), brick(H - aim * .1, -aim, Y, .2, .15, .16, plug_black), brick(H - aim * .14 + Y * .085, -aim, Y, .09, .03, .1, plug_grey),
    line([H - aim * .25, H - aim * .34 - Y * .01, H - aim * .42 - Y * .09, H - aim * .46 - Y * .3], .055, conduit, 8))
put('headlight_bolts', [hexbolt((x, 11.06, z), Y, .07, .02) for x, z in ((7.62, 6.25), (7.2, 6.45))], [box((x - .17, 11.035, z - .17), (x + .17, 11.06, z + .17), black) for x, z in ((7.62, 6.25), (7.2, 6.45))])
put('headlight_side_bolt', hexbolt((8.68, 9.62, 4.65), (-.69, 0, -.72), .07, .03), brick((8.68, 9.62, 4.65), (.69, 0, .72), Y, .3, .3, .035, black))
# fog lamp: the body behind the flat lens, its plug, and a screw at each corner
F, d = V(8.15, 5.9, 6.75), unit((.2, 0, .98))
side = unit(np.cross(d, Y))
put('fog_light_body', brick(F - d * .1, -d, Y, 1.3, .44, .4, plastic, .85), [brick(F - d * .1 + side * a_ * .72 + Y * b_ * .24, d, Y, .2, .2, .06, black) for a_ in (-1, 1) for b_ in (-1, 1)])
put('fog_light_connector', plug(F - d * .5 - Y * .05, -d, Y, .2, .15, .22), line([F - d * .72 - Y * .05, F - d * .84 - Y * .12, F - d * .9 - Y * .4], .04, conduit, 8))
put('fog_light_screws', [hexbolt(F - d * .11 + side * a_ * .72 + Y * b_ * .24, -d, .045, .1) for a_ in (-1, 1) for b_ in (-1, 1)])

# ================ tow hooks: a forged loop under the end of each rail, out through the opening in the bumper, held by two bolts from below
now[0] = 'front_end'
T0 = 4.67
loop = [(4.34, 7.05), (4.52, 7.5), (4.72, 8.1), (4.86, 8.6), (5.02, 8.95), (5.32, 9.12), (5.62, 8.95), (5.7, 8.6), (5.42, 8.0), (5.0, 7.4), (4.62, 6.95)]
put('tow_hook', tube('tool', [(x, T0, z) for x, z in loop], .125, frame_black, ry=.095, sides=14), prism(round_off([(4.1, 6.55), (4.62, 6.55), (4.78, 7.0), (4.72, 7.5), (4.36, 7.55), (4.05, 7.9), (4.02, 7.0)], .1), 'y', T0 - .1, T0 + .1, frame_black))
put('tow_hook_bolts', hexbolt((4.4, T0 - .1, 6.95), -Y, .13, .3), hexbolt((4.18, T0 - .1, 7.55), -Y, .1, .3))

# ================ sensors
q0 = V(4.75, 7.5, 4.85)
put('front_impact_sensor', prism(round_off([(4.56, 7.2), (4.94, 7.2), (4.94, 7.72), (4.56, 7.72)], .08, 4), 'z', 4.68, 4.85, plastic), [box((x - .012, 7.24, 4.655), (x + .012, 7.46, 4.69), plastic) for x in (4.64, 4.72, 4.8, 4.88)], rod(q0 + V(0, .12, -.21), q0 + V(0, .12, 0), .09, zinc, 14), plug((4.75, 7.22, 4.77), -Y, Z, .19, .13, .22), rod((4.62, 7.3, 4.84), (4.62, 7.3, 4.9), .03, plastic, 8), line([(4.75, 6.9, 4.77), (4.75, 6.75, 4.74), (4.8, 6.6, 4.66), (4.98, 6.55, 4.6)], .035, conduit, 8))
put('front_impact_sensor_nut', hexnut(q0 + V(0, .12, -.21), -Z, .06, .06))
now[0] = 'underhood'
s1 = V(10.6, 13.84, -7.8)                                    # in the lower side of the left mirror
alone('outside_temperature_sensor', tube('tool', [s1 + Y * k for k in (-.13, -.11, -.02, -.015, .02, .03, .2, .21, .34)], [.025, .045, .045, .12, .12, .075, .075, .06, .06], plastic, sides=16, bend=False), brick(s1 + Y * .1 + X * .07, X, Y, .05, .05, .04, plastic), plug(s1 + Y * .3, Y, Z, .13, .11, .18))

# ================ ground points: a bolt through one or two ring terminals. Front and rear of the left fender, left side of the radiator support, rear of the right fender
grounds = [(V(9.19, 10.3, 3.1), -X, [(0, -1, .15), (0, -.8, -.6)]), (V(9.19, 10.2, -2.9), -X, [(0, -1, .1)]), (V(4.75, 9.0, 4.85), -Z, [(.3, -1, 0), (-.3, -1, 0)]), (V(-9.19, 10.1, -2.9), X, [(0, -1, .1)])]
alone('ground_wires', [eyelet(p + n_ * .026 * i, n_, w) for p, n_, ways in grounds for i, w in enumerate(ways)])
alone('ground_bolts', [hexbolt(p + n_ * .026 * len(ways), n_, .06, .12) for p, n_, ways in grounds])

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
