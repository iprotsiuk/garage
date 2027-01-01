"""Builds the transmission and the cooling of the 2023 Ram 1500 (8HP75, 4x4, 5.7L eTorque), with the air intake and the 12 V battery.
No scan yet: README.md says what is read off a drawing or a photo and what is an estimate.
Run from the repo's folder: python3 car-src/ram-1500-2023/transmission.py OUT_FOLDER [--pictures]
It writes transmission.glb and cooling.glb, and with --pictures a few pictures of them."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
plastic = m.material('engine_plastic', (.03, .03, .032), 0, .55)
hose = m.material('hose', (.025, .025, .027), 0, .7)
fins = m.material('fins', (.22, .23, .24), .6, .6)
part = lambda name, *a, twin=False: put(name, *a, twin=twin, level=True)
ring = lambda r, n, at_=0: [(r * math.cos(math.radians(at_ + 360 / n * i)), r * math.sin(math.radians(at_ + 360 / n * i))) for i in range(n)]

# ================ transmission: drawn level behind the engine, z = 0 is the joint, back is negative
start('transmission')
END, ADAPTER = -9.0, -10.5                                   # rear face of the case, and of the part that joins it to the transfer case
PAN = (-2.5, -8.75, 1.5)                                     # front end, rear end and half the width of the oil pan
RIM = -.92                                                   # height of the pan's joint
SHELL = [(0, 1.86, 0), (-.5, 1.8, 0), (-1.3, 1.62, 0), (-2.4, 1.36, 0), (-3.4, 1.18, 0), (-6.8, 1.12, 0), (-8.2, 1.0, 0), (END, .95, 0)]


def section(z, r):
    """The case is round, with flat sides that go down to the pan behind the bell housing."""
    w = min(1, max(0, (-z - 1.4) / 1.2))                      # 0: round, 1: with the pan's joint below
    out = []
    for q in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        x, y = r * math.cos(q), r * math.sin(q)
        k = max(abs(math.cos(q)) / 1.36, abs(math.sin(q)) / .92)
        bx, by = math.cos(q) / k, math.sin(q) / k
        out.append((x + (bx - x) * w, y + (by - y) * w, z) if y < 0 else (x + (np.sign(x) * min(abs(x), 1.36) - x) * w, y, z))
    return out


UPPER_BOLTS, UPPER_STUDS = [(-1.5, 1.2), (1.5, 1.2)], [(-.95, 1.62), (.95, 1.62)]
LOWER_BOLTS = [(-1.85, -.72), (1.85, -.72)]
case = loft('tool', [section(z, r) for z, r, _ in SHELL], cast)
low = prism([(-3, -1.5), (3, -1.5), (3, -3), (-3, -3)], 'z', -1.0, .1, cast)        # the bell housing is open at the bottom: the cover closes it
cut(case, low)
case = [case, cut(prism(circle(0, 0, 1.92, 64), 'z', -.24, 0, cast), prism([(-3, -1.5), (3, -1.5), (3, -3), (-3, -3)], 'z', -1.0, .1, cast))]
for o in case:                                               # and hollow, for the torque converter
    cut(o, tube('tool', [(0, 0, .1), (0, 0, -.6), (0, 0, -1.25), (0, 0, -1.6)], [1.62, 1.62, 1.4, .6], cast, sides=64, bend=False))
case += [rod((x, y, -.24), (x, y, 0), .2, cast, 24) for x, y in UPPER_BOLTS + UPPER_STUDS + LOWER_BOLTS + [(1.9, .3), (2.05, -.46)]]
case += [box((1.5, -.5, -.24), (2.1, .36, 0), cast)]
case += [box((-.95, -1.72, -.5), (.95, -1.44, -.3), cast), box((-1.66, -1.5, -.24), (-1.4, -1.1, 0), cast), box((1.4, -1.5, -.24), (1.66, -1.1, 0), cast)]
case += [prism([(-1.52, RIM + .08), (1.52, RIM + .08), (1.52, RIM), (-1.52, RIM)], 'z', PAN[1] - .02, PAN[0] + .02, cast)]
case += [box((-.05, 1.0, z0), (.05, 1.26 + (.12 if z0 > -4 else 0), z0 + 1.2), cast) for z0 in (-4.4, -6.2)] + [prism(circle(0, 0, 1.22, 48), 'z', z - .07, z + .07, cast) for z in (-3.5, -5.2, -6.9)]
case += [box((1.0, y - .12, z - .12), (1.42, y + .12, z + .12), cast) for y, z in ((.32, -6.3), (-.6, -6.3), (-.6, -4.0))]       # for the fluid heater


def on_case(z, deg):
    """A point on the outside of the case. deg: 270 is straight down."""
    i = max(k for k, s in enumerate(SHELL) if s[0] >= z)
    (z0, r0, _), (z1, r1, _) = SHELL[i], SHELL[i + 1]
    A, B = section(z0, r0), section(z1, r1)
    j, f = divmod((deg % 360) / 7.5, 1)
    at_ = lambda ring_: V(*ring_[int(j) % 48]) * (1 - f) + V(*ring_[(int(j) + 1) % 48]) * f
    k = (z0 - z) / (z0 - z1)
    return at_(A) * (1 - k) + at_(B) * k


# thin ribs that cross each other, on the underside between the bell housing and the oil pan
for s in (-1, 1):
    for q0 in range(150, 391, 14):
        path = [(z, q0 + s * (z + 1.7) * 38) for z in np.linspace(-1.05, -2.42, 12)]
        path = [on_case(z, q) + V(0, -.004, 0) for z, q in path if 196 < q < 344]
        if len(path) > 2:
            case.append(tube('tool', path, .022, cast, sides=5, bend=False))
part('transmission_case', case)
part('transmission_bolts_upper', [bolt((x, y, -.24), (0, 0, -1), .09, .44) for x, y in UPPER_BOLTS])
part('transmission_studs_upper', [[bolt((x, y, -.24), (0, 0, -1), .09, .44), rod((x, y, -.3), (x, y, -.52), .05, zinc, 12)] for x, y in UPPER_STUDS])
part('transmission_bolts_lower', [bolt((x, y, .22), (0, 0, 1), .09, .44) for x, y in LOWER_BOLTS])

# ---- what turns inside the bell housing
plate = rod((0, 0, -.12), (0, 0, -.09), 1.5, steel, 72)
for k in range(3):
    cut(plate, prism([(w * math.cos(q), w * math.sin(q)) for w, d in ((.66, 1), (1.02, -1)) for q in np.radians(120 * k + d * np.linspace(-34, 34, 9))], 'z', -1, 1))
teeth = [prism([(1.5 * math.cos(q - .018), 1.5 * math.sin(q - .018)), (1.5 * math.cos(q + .018), 1.5 * math.sin(q + .018)), (1.55 * math.cos(q + .01), 1.55 * math.sin(q + .01)), (1.55 * math.cos(q - .01), 1.55 * math.sin(q - .01))], 'z', -.16, -.05, steel) for q in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
part('flexplate', plate, teeth, rod((0, 0, -.12), (0, 0, .08), .3, steel, 32))
part('flexplate_bolts', [bolt((x, y, -.12), (0, 0, -1), .07, .3) for x, y in ring(.45, 8, 22.5)])
PAIRS = [(1.24 * math.cos(math.radians(120 * k + 60 + d)), 1.24 * math.sin(math.radians(120 * k + 60 + d))) for k in range(3) for d in (-8, 8)]
part('torque_converter', tube('tool', [(0, 0, -.2), (0, 0, -.32), (0, 0, -.75), (0, 0, -1.15), (0, 0, -1.4)], [1.3, 1.38, 1.38, 1.1, .5], steel, sides=64, bend=False), rod((0, 0, -1.4), (0, 0, -1.8), .28, steel, 32), [rod((x, y, -.24), (x, y, -.12), .13, steel, 16) for x, y in PAIRS])
part('torque_converter_bolts', [bolt((x, y, -.09), (0, 0, 1), .055, .2) for x, y in PAIRS])

# ---- cover under the bell housing, around the back of the engine's oil pan
sill = cut(prism([(-1.62, -1.2), (1.62, -1.2), (1.62, -1.5), (1.2, -1.98), (-1.2, -1.98), (-1.62, -1.5)], 'z', -.3, .1, cast), rod((0, 0, -1), (0, 0, 1), 1.62, cast, 64))
part('transmission_cover', sill, box((-1.0, -1.9, -.32), (1.0, -1.5, -.28), cast),
     [prism([(0, -1.56), (.1, -1.56), (.35, -1.45), (1.3, -.84), (1.3, -.64), (.42, -.64), (.1, -1.0), (0, -1.0)], 'x', *sorted((s * 1.48, s * 1.62)), cast) for s in (-1, 1)], [box((min(s * 1.48, s * 1.76), -.76, z - .12), (max(s * 1.48, s * 1.76), -.64, z + .12), cast) for s in (-1, 1) for z in (.6, 1.15)],
     [box((min(s * 1.36, s * 1.62), -1.5, 0), (max(s * 1.36, s * 1.62), -1.1, .1), cast) for s in (-1, 1)])
part('transmission_cover_bolts_rear', [bolt((x, -1.6, -.5), (0, 0, -1), .08, .45) for x in (-.55, .55)])
part('transmission_cover_bolts_front', [bolt((x, -1.3, .1), (0, 0, 1), .08, .32) for x in (-1.51, 1.51)])
part('transmission_cover_bolts_engine', [bolt((s * 1.7, -.76, z), (0, -1, 0), .07, .3) for s in (-1, 1) for z in (.6, 1.15)])

# ---- oil pan
a, b, w = PAN
pan = [prism(round_off([(-w, a), (w, a), (w, b), (-w, b)], .3), 'y', RIM - .1, RIM, plastic)]
tray, N = [], 27                                             # its lower part has fine ribs along the bottom that turn up at both ends
for z, rise in [(a - .2 - .3 * (1 - math.cos(t)), .3 * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, 6)] + [(a - 3.0 - .1 * i, 0) for i in range(7)] + [(b + .2 + .3 * (1 - math.cos(t)), .3 * (1 - math.sin(t))) for t in np.linspace(math.pi / 2, 0, 6)]:
    jog = .07 * (1 - math.cos(math.pi * min(1, max(0, (a - 3.0 - z) / .6)))) / 2      # the ribs step aside behind the middle
    edge = [(1.29, RIM - .05, z), (-1.29, RIM - .05, z)]
    for i in range(N * 4 + 1):
        x = -1.24 + 2.48 * i / (N * 4)
        side = max(0, abs(x) - 1.04) / .2
        edge.append((x + jog * (1 - side), min(RIM - .1, -1.43 + rise + (.045 if i % 4 in (0, 1) else 0) + .3 * (1 - math.sqrt(max(0, 1 - side * side)))), z))
    tray.append(edge)
pan += [loft('tool', tray, plastic)]
pan += [box((min(s * 1.2, s * 1.33), -1.2, z - .02), (max(s * 1.2, s * 1.33), RIM - .05, z + .02), plastic) for s in (-1, 1) for z in np.arange(a - .5, b + .4, -.36)]
part('transmission_pan', pan)
LEFT, RIGHT = [a - .3 - (a - b - .6) * i / 4 for i in range(5)], [a - .55 - (a - b - 1.1) * i / 3 for i in range(4)]
part('transmission_pan_bolts', [bolt((x, RIM - .1, z), (0, -1, 0), .055, .3) for x, z in [(w - .1, z) for z in LEFT] + [(.1 - w, z) for z in RIGHT] + [(s * .55, z) for s in (-1, 1) for z in (a - .1, b + .1)]])
DZ = b + .2 * (a - b)
part('transmission_drain_plug', rod((-w * .6, -1.52, DZ), (-w * .6, -1.3, DZ), .14, zinc, 28), tube('tool', [(-w * .6, -1.53, DZ), (-w * .6, -1.5, DZ)], .06, dark, sides=6))
part('transmission_fill_plug', rod((-1.3, -.62, -7.7), (-1.44, -.62, -7.7), .16, zinc, 28), tube('tool', [(-1.43, -.62, -7.7), (-1.45, -.62, -7.7)], .07, dark, sides=6))
part('transmission_connector', rod((-1.3, -.55, -6.7), (-1.5, -.55, -6.7), .27, plastic, 32), rod((-1.5, -.55, -6.7), (-1.62, -.55, -6.7), .22, plastic, 32))

# ---- fluid heater on the left, its coolant hoses and the fluid lines
H0, H1 = -3.7, -6.55
part('transmission_heater', prism(round_off([(H0 - .1, -.62), (H1 + .1, -.62), (H1 + .1, .2), (H0 - .1, .2)], .1), 'x', 1.46, 1.8, cast), prism(round_off([(H0 - .25, -.5), (H1 + .25, -.5), (H1 + .25, .1), (H0 - .25, .1)], .1), 'x', 1.8, 1.86, cast),
     [box((1.42, y - .13, z - .13), (1.5, y + .13, z + .13), cast) for y, z in ((.32, -6.3), (-.6, -6.3), (-.6, -4.0))], box((1.42, .1, -6.43), (1.6, .45, -6.17), cast), [rod((1.62, .18, z), (1.62, .42, z), .1, steel, 16) for z in (-4.1, -4.75, -5.4, -6.0)])
part('transmission_heater_nuts', nut((1.6, .33, -6.3), (1, 0, 0), .07, .1, .05), [nut((1.86, y, z), (1, 0, 0), .07, .1, .05) for y, z in ((-.5, -6.25), (-.5, -4.05))])
lines = []
for i, z in enumerate((-4.1, -5.4)):
    d = .24 * i
    lines.append(tube('tool', [(1.62, .4, z), (1.62, .62, z), (1.66 + d * .75, .72 - d * .5, z + .3 + d * .3), (1.8 - d * .2, .5, -2.95 - d), (1.84 - d * .1, -.1, -2.55 - d), (1.75, -.9, -2.2 - d), (1.4, -1.32, -1.95 - d * .8), (.4, -1.5, -1.55 - d), (-.9, -1.48, -1.45 - d), (-1.75, -1.2, -1.1 - d), (-2.0 - d * .3, -1.0, -.3), (-1.98 - d * .3, -1.0, 1.2), (-1.8 - d, -1.05, 3.2), (-1.8 - d, -1.13, 4.4), (-1.8 - d, -1.13, 5.5), (-1.85 - d, -1.06, 5.95)], .075, steel, sides=12))
for i in (0, 1):                                              # a piece of rubber hose in each line, crimped at both ends
    d = .24 * i
    p, q = V(.36, -1.499, -1.547 - d), V(-.86, -1.481, -1.453 - d)
    e = (q - p) / np.linalg.norm(q - p)
    lines += [rod(p + e * (.2 + .3 * i), p + e * (.4 + .3 * i), .108, steel, 20), rod(p + e * (.74 + .3 * i), p + e * (.92 + .3 * i), .108, steel, 20),
              tube('tool', [p + e * (.38 + .3 * i + .02 * j) for j in range(20)], [.092 if j % 2 else .102 for j in range(20)], hose, sides=16, bend=False)]
part('transmission_cooler_lines', lines, box((1.5, -.32, -2.95), (2.0, -.22, -2.5), steel), box((1.36, -.36, -3.3), (1.42, -.18, -2.85), steel), box((1.36, -.32, -2.95), (1.52, -.22, -2.85), steel), box((-2.1, -1.1, 5.32), (-1.05, -1.03, 5.5), steel), box((-1.18, -1.05, 5.34), (-1.05, -.7, 5.48), steel))
part('transmission_cooler_line_bolt', bolt((1.42, -.27, -3.2), (1, 0, 0), .055, .25))
hoses = []
for i, z in enumerate((-4.75, -6.0)):
    d = .26 * i
    hoses.append(tube('tool', [(1.62, .38, z), (1.6, .75, z + .02), (1.25, 1.22, z + .2), (.2, 1.5, -4.2 - d * 2), (-1.0, 1.4, -3.8 - d * 2), (-1.7, .8, -3.3 - d), (-1.93, .1, -2.6 - d)], .11, hose, sides=14))
    front = [(-1.9, -.62, 5.72), (-2.42, -.3, 5.76), (-2.5, .5, 5.82), (-2.48, 1.4, 6.02), (-2.2, 2.1, 6.2), (-1.78, 2.42, 6.23)] if not i else [(-1.75, -.78, 6.05), (-2.1, -.52, 6.35)]
    hoses.append(tube('tool', [(-1.93, .1, -2.6 - d), (-2.02, -.1 - d * .6, -1.2), (-2.12, -.15 - d, .5), (-2.02, -.35 - d * .8, 1.45), (-1.7, -.58 - d * .8, 2.1), (-1.68, -.6 - d * .8, 3.0), (-1.68, -.6 - d * .8, 4.4), (-1.68, -.62 - d * .8, 5.45)] + front, .08, steel, sides=12))
part('transmission_heater_hoses', hoses)

# ---- the part between the case and the transfer case, and the bracket on the mount
AD = ring(1.12, 7, 90)
adapter = [tube('tool', [(0, 0, END - .1), (0, 0, END - .5), (0, 0, ADAPTER)], [.92, .86, .95], cast, sides=48, bend=False), rod((0, 0, ADAPTER + .14), (0, 0, ADAPTER), 1.05, cast, 48)]
adapter += [box((math.cos(q) * .95 - .04, math.sin(q) * .95 - .04, ADAPTER), (math.cos(q) * .95 + .04, math.sin(q) * .95 + .04, END), cast) for q in np.radians((-15, 15, 60, 120, 165, 195))]
for o in adapter:                                            # flat where the bracket is bolted on
    cut(o, box((-2, -2, ADAPTER - .1), (2, -.66, END - .28), cast))
part('transmission_adapter', rod((0, 0, END), (0, 0, END - .16), 1.24, cast, 48), adapter, box((-.9, -.72, ADAPTER + .02), (.9, -.6, END - .4), cast))
part('transmission_adapter_bolts', [bolt((x, y, END - .16), (0, 0, -1), .08, .34) for x, y in AD])
put('transmission_mount_bracket', prism([(-1.02, -15.0), (-.7, -15.0), (-.64, -14.18), (.64, -14.18), (.7, -15.0), (1.02, -15.0), (1.05, -13.75), (1.56, -13.55), (1.56, -13.18), (-1.56, -13.18), (-1.56, -13.55), (-1.05, -13.75)], 'y', 4.72, 4.82, frame_black), [box((min(s * .95, s * 1.05), 4.72, -14.2), (max(s * .95, s * 1.05), 5.0, -13.2), frame_black) for s in (-1, 1)], twin=False)
put('transmission_mount_bracket_bolts', [bolt((x, 4.72, -13.75), (0, -1, 0), .1, .4) for x in (-.6, .6)], twin=False)
put('transmission_mount_bolts', [bolt((s * x, 4.6, z), (0, -1, 0), .09, .28) for s in (-1, 1) for x, z in ((1.4, -13.35), (.85, -14.85))], twin=False)
put('transmission_mount_nuts', [nut((x, 3.73, -14.2), (0, -1, 0), .08) + [rod((x, 3.7, -14.2), (x, 4.05, -14.2), .05, zinc, 12)] for x in (-.55, 0, .55)], twin=False)

# ================ cooling, air intake and the 12 V battery: drawn in the truck
start('cooling')
R0, R1, RY0, RY1 = 4.75, 5.15, 6.45, 11.45                   # radiator: rear and front, bottom and top
HALF = 3.55                                                  # half the width of its core
put('radiator_support', [box((min(s * 4.55, s * 4.95), 6.1, 4.85), (max(s * 4.55, s * 4.95), 11.75, 5.2), frame_black) for s in (-1, 1)], box((-4.95, 11.55, 5.15), (4.95, 11.8, 5.6), frame_black), [box((x - .03, 11.62, 5.58), (x + .03, 11.78, 5.68), frame_black) for x in np.linspace(-4.5, 4.5, 13)], [rod((x, 11.78, 5.38), (x, 11.83, 5.38), .09, dark, 20) for x in np.linspace(-4.2, 4.2, 7)], box((-4.95, 6.1, 4.85), (4.95, 6.35, 5.5), frame_black),
    [box((min(s * 4.0, s * 4.6), 6.0, 4.75), (max(s * 4.0, s * 4.6), 6.15, 5.35), rubber) for s in (-1, 1)], twin=False)
core = [box((-HALF, RY0 + .15, R0 + .08), (HALF, RY1 - .15, R1 - .08), fins)]
core += [box((-HALF, y, R0 + .06), (HALF, y + .02, R1 - .06), cast) for y in np.linspace(RY0 + .3, RY1 - .3, 26)]
core += [prism(round_off([(s * HALF - s * .05, R0), (s * (HALF + .5), R0), (s * (HALF + .5), R1), (s * HALF - s * .05, R1)], .1), 'y', RY0, RY1, plastic) for s in (-1, 1)]
core += [rod((s * 3.85, RY0 - .1, 4.95), (s * 3.85, RY0 + .02, 4.95), .14, rubber) for s in (-1, 1)]
INLET, OUTLET = V(3.87, 10.0, R0), V(-3.87, 6.95, R0)
core += [rod(p + V(0, 0, .1), p - V(0, 0, .4), .19, plastic, 28) for p in (INLET, OUTLET)] + [rod((-3.8, RY1, 4.95), (-3.8, RY1 + .16, 4.95), .2, plastic, 28), box((-4.6, 11.05, 4.78), (-4.0, 11.25, 4.84), plastic), box((4.0, 11.05, 4.78), (4.6, 11.25, 4.84), plastic)]
for s in (-1, 1):                                            # the tanks have ribs, and a crimped edge along the core
    core += [box((min(s * (HALF + .04), s * (HALF + .53)), y - .025, R0 - .03), (max(s * (HALF + .04), s * (HALF + .53)), y + .025, R1 + .03), plastic) for y in np.linspace(RY0 + .35, RY1 - .35, 11)]
    core += [box((min(s * (HALF - .07), s * (HALF + .03)), RY0, R0 - .02), (max(s * (HALF - .07), s * (HALF + .03)), RY1, R1 + .02), cast)]
put('radiator', core, rod((3.85, RY0 + .12, R0 + .1), (3.85, RY0 + .12, R0 - .12), .09, plastic), twin=False)
put('radiator_cap', rod((-3.8, RY1 + .16, 4.95), (-3.8, RY1 + .3, 4.95), .3, black, 32), [rod(V(-3.8 + .3 * math.cos(q), RY1 + .17, 4.95 + .3 * math.sin(q)), V(-3.8 + .3 * math.cos(q), RY1 + .29, 4.95 + .3 * math.sin(q)), .03, black, 8) for q in np.radians(np.arange(0, 360, 24))], box((-4.08, RY1 + .3, 4.9), (-3.52, RY1 + .38, 5.0), black), twin=False)
put('radiator_bolts', [bolt((s * 4.4, 11.15, 4.78), (0, 0, -1), .08, .4) for s in (-1, 1)] + [box((min(s * 4.3, s * 4.6), 11.05, 4.84), (max(s * 4.3, s * 4.6), 11.25, 4.9), zinc) for s in (-1, 1)], twin=False)

# ---- fan
FC = V(0, 8.95, 4.35)
shroud = prism(round_off([(-3.5, RY0 + .2), (3.5, RY0 + .2), (3.5, RY1 - .2), (-3.5, RY1 - .2)], .2), 'z', 4.32, R0 - .02, plastic)
cut(shroud, prism(circle(FC[0], FC[1], 2.25, 64), 'z', 4, 5, plastic))
hollow = prism(round_off([(-3.4, RY0 + .3), (3.4, RY0 + .3), (3.4, RY1 - .3), (-3.4, RY1 - .3)], .2), 'z', 4.4, 5, plastic)
cut(shroud, hollow)
arms = [tube('tool', [FC + V(.4 * math.cos(q), .4 * math.sin(q), -.02), FC + V(2.3 * math.cos(q + .15), 2.3 * math.sin(q + .15), 0)], .05, plastic, ry=.09, sides=8) for q in np.radians(np.arange(9) * 40)]
blades = [loft('tool', [[tuple(FC + V(r * math.cos(q + d) , r * math.sin(q + d), z)) for d, z in ((-w_, .1), (w_, .24), (w_, .27), (-w_, .13))] for r, w_ in ((.45, .3), (1.3, .2), (2.12, .16))], plastic) for q in np.radians(np.arange(7) * 360 / 7)]
put('cooling_fan', shroud, [box((x - .02, y0, 4.27), (x + .02, y1, 4.34), plastic) for x in (-3.0, -2.6, 2.6, 3.0) for y0, y1 in ((RY0 + .35, RY1 - .35),)], [tube('tool', [FC + V(2.3 * math.cos(q), 2.3 * math.sin(q), -.01) for q in np.linspace(0, 2 * math.pi, 49)][:-1] + [FC + V(2.3, -.01, -.01)], .05, plastic, sides=8, bend=False)], plug(FC + V(-.35, -.35, -.1), (-1, -1, 0), (0, 0, 1), .16, .12, .22), arms, [box((min(s * 3.45, s * 3.75), 10.6, 4.62), (max(s * 3.45, s * 3.75), 10.9, 4.75), plastic) for s in (-1, 1)], twin=False)
put('cooling_fan_blades', blades, rod(FC - V(0, 0, .12), FC + V(0, 0, .3), .5, plastic, 40), twin=False)
put('cooling_fan_bolts', [bolt((s * 3.62, 10.75, 4.62), (0, 0, -1), .06, .3) for s in (-1, 1)], twin=False)

# ---- condenser with the transmission cooler in it, and the coolant bottle
cond = [box((-2.95, 6.9, 5.4), (2.95, 10.9, 5.55), fins)] + [box((-2.95, y, 5.38), (2.95, y + .02, 5.57), cast) for y in np.linspace(7.05, 10.75, 20)] + [rod((s * 3.02, 6.85, 5.47), (s * 3.02, 10.95, 5.47), .11, cast, 20) for s in (-1, 1)] + [rod((3.28, 7.1, 5.47), (3.28, 9.3, 5.47), .13, cast, 20), box((3.1, 7.4, 5.42), (3.2, 7.6, 5.52), cast), box((3.1, 8.8, 5.42), (3.2, 9.0, 5.52), cast)]
cond += [box((3.05, 8.1, 5.12), (3.3, 8.3, 5.45), cast)]
FEET3 = [(-3.8, 9.75), (-3.8, 8.4), (-3.8, 9.1)]
cond += [box((-3.95, y - .12, R1), (-3.0, y + .12, R1 + .05), cast) for _, y in FEET3] + [box((-3.12, y - .12, R1), (-3.0, y + .12, 5.45), cast) for _, y in FEET3]
put('condenser', cond, [rod((-3.02, y, 5.47), (-3.45, y, 5.47), .08, cast, 14) for y in (10.1, 10.55)], twin=False)
put('condenser_bolts', [bolt((x, y, R1 + .05), (0, 0, 1), .06, .25) for x, y in FEET3], twin=False)
put('coolant_bottle', [box((-4.78, y, 5.52), (-4.12, y + .05, 6.18), m.material('bottle', (.75, .76, .72), 0, .5)) for y in (9.1,)], [box((-4.6, y, 6.14), (-4.35, y + .025, 6.165), black) for y in (8.6, 9.7)], [rod((-4.45 + .2 * math.cos(q), 10.62, 5.85 + .2 * math.sin(q)), (-4.45 + .2 * math.cos(q), 10.84, 5.85 + .2 * math.sin(q)), .025, black, 8) for q in np.radians(np.arange(0, 360, 30))], loft('tool', [[(x, y, z) for x, z in round_off([(-4.75, 5.55), (-4.15, 5.55), (-4.15, 6.15), (-4.75, 6.15)], .15)] for y in (7.6, 10.6)], m.material('bottle', (.75, .76, .72), 0, .5)), box((-4.3, 7.6, 5.55), (-3.55, 7.85, 5.85), m.material('bottle', (.75, .76, .72), 0, .5)), rod((-4.45, 10.6, 5.85), (-4.45, 10.85, 5.85), .2, black, 28),
    box((-4.95, 10.15, 5.2), (-4.66, 10.45, 5.26), black), box((-4.76, 10.15, 5.2), (-4.66, 10.45, 5.75), black), box((-3.75, 6.14, 5.5), (-3.6, 7.75, 5.58), black), box((-4.2, 10.4, 5.6), (-3.93, 11.75, 5.66), black), tube('tool', [(-4.45, 10.75, 5.7), (-4.4, 11.2, 5.35), (-4.1, 11.52, 5.0), (-3.95, 11.52, 4.95)], .05, hose, sides=10), twin=False)
put('coolant_bottle_bolts', bolt((-3.67, 6.23, 5.58), (0, 0, 1), .06, .25), bolt((-4.04, 11.66, 5.66), (0, 0, 1), .06, .25), twin=False)

# ---- hoses between the engine and the radiator
E = lambda *p: seat(p)
N = V(-.8, .5, .2) / np.linalg.norm(V(-.8, .5, .2))
T = V(-1.22, 2.66, 6.12) + N * .6
Z = 5.7                                                      # as in engine.py: front face of the timing cover
upper = [E(*T), E(*(T + N * .4)), E(*(T + N * .75 + V(.1, .2, .4))), V(-1.7, 10.15, 3.45), V(0, 10.0, 3.7), V(2.2, 9.95, 3.75), V(3.5, 9.9, 3.85), INLET - V(0, 0, .5), INLET - V(0, 0, .12)]
lower = [E(-1.9, .08, Z + .55), E(-2.2, -.22, Z + .57), E(-2.55, -.5, Z + .8), V(-3.1, 6.05, 3.6), V(-3.75, 6.5, 4.0), OUTLET - V(0, 0, .45), OUTLET - V(0, 0, .12)]
clip = clamp
put('radiator_hose_upper', tube('tool', upper, .3, hose, sides=24), clip(upper[1] - (upper[1] - upper[0]) * .5, upper[1] - upper[0], .33), clip(INLET - V(0, 0, .28), (0, 0, 1), .32), twin=False)
put('radiator_hose_lower', tube('tool', lower, .3, hose, sides=24), clip(lower[0] + (lower[1] - lower[0]) * .4, lower[1] - lower[0], .33), clip(OUTLET - V(0, 0, .28), (0, 0, 1), .32), twin=False)
heat = []
for i, y in enumerate((1.76, 2.16)):
    p = E(-1.7, y, Z + .3)
    heat.append(tube('tool', [p, p - V(.35, 0, 0), p + V(-1.0, .1 + .3 * i, -.5), V(-3.2 - .1 * i, 8.5 + .35 * i, 1.5), V(-3.72 - .25 * i, 8.9 + .35 * i, .7), V(-3.9 - .3 * i, 9.2 + .4 * i, -1.4), V(-3.9 - .3 * i, 9.3 + .4 * i, -4.25)], .13, hose, sides=14))
put('heater_hoses', heat, twin=False)

put('transmission_cooler_lines_upper', [tube('tool', [E(-1.85 - .24 * i, -1.06, 5.95), V(-2.3 - .2 * i, 5.42, 2.95), V(-3.0 - .15 * i, 5.55, 3.8), V(-3.45, 5.8 + .08 * i, 4.36 - .18 * i), V(-3.9, 6.27 + .06 * i, 4.55 - .18 * i), V(-4.4, 6.65, 4.55 - .18 * i), V(-4.42, 7.3, 4.55 - .18 * i), V(-4.32, 9.9 + .45 * i, 4.75), V(-4.3, 10.1 + .45 * i, 5.2), V(-4.05, 10.1 + .45 * i, 5.47), V(-3.4, 10.1 + .45 * i, 5.47)], .07, steel, sides=12) for i in (0, 1)], [clip(E(-1.85 - .24 * i, -1.06, 5.95), (0, -.1, 1), .1) for i in (0, 1)], twin=False)

# ---- air box, filter and intake tube, on the right
def slab4(corners, d):
    """A thin rib on a side wall: its outer edge, and the same edge pushed into the wall."""
    return loft('tool', [corners, [(x - d * .1, y, z) for x, y, z in corners]], plastic)


A0, A1, AY = V(-8.0, 9.2, -1.6), V(-5.2, 10.7, 1.9), 10.7
o4 = lambda g: round_off([(A0[0] - g, A0[2] - g), (A1[0] + g, A0[2] - g), (A1[0] + g, A1[2] + g), (A0[0] - g, A1[2] + g)], .25)
base = loft('tool', [[(x, y, z) for x, z in o4(g)] for y, g in ((A0[1], -.2), (AY - .08, 0))], plastic)
cut(base, loft('tool', [[(x, y, z) for x, z in o4(g)] for y, g in ((A0[1] + .1, -.28), (AY + .1, -.1))], plastic))
for x, d in ((A0[0], -1), (A1[0], 1)):                       # ribs on the sides, and the clips of the lid
    ribs = [slab4([(x - d * .22, A0[1] + .05, z - .02), (x - d * .22, A0[1] + .05, z + .02), (x + d * .04, AY - .12, z + .02), (x + d * .04, AY - .12, z - .02)], d) for z in np.linspace(A0[2] + .4, A1[2] - .4, 6)] if x == A0[0] else []
    base = one('tool', base, ribs)
put('air_box', base, cut(prism(o4(.16), 'y', AY - .1, AY, plastic), prism(o4(-.1), 'y', AY - .2, AY + .1, plastic)), tube('tool', [(-5.9, 9.5, 1.7), (-5.6, 9.5, 2.5), (-5.4, 9.6, 3.4), (-5.3, 9.7, 4.2)], .42, plastic, ry=.26, sides=24), tube('tool', [(-5.31, 9.695, 4.15), (-5.3, 9.7, 4.21)], .37, dark, ry=.21, sides=24), [rod((x, A0[1] - .1, z), (x, A0[1] + .05, z), .14, rubber) for x in (-7.5, -5.7) for z in (-1.1, 1.4)], twin=False)
put('air_filter', prism(o4(-.12), 'y', AY - .3, AY - .02, m.material('filter_paper', (.75, .7, .55), 0, .9)), [box((A0[0] + .3, AY - .34, z), (A1[0] - .3, AY - .3, z + .03), m.material('filter_paper', (.75, .7, .55), 0, .9)) for z in np.linspace(A0[2] + .3, A1[2] - .3, 22)], twin=False)
TOP = V(-5.35, 11.25, -.2)
lid = loft('tool', [[(x, y, z) for x, z in o4(g)] for y, g in ((AY + .1, 0), (11.6, -.08), (11.85, -.35))], plastic)
put('air_box_lid', prism(o4(.16), 'y', AY, AY + .1, plastic), lid, rod(TOP, TOP + V(.62, 0, 0), .4, plastic, 32), [box((A0[0] + .5, 11.84, z), (A1[0] - .5, 11.9, z + .06), plastic) for z in np.linspace(A0[2] + .6, A1[2] - .6, 6)], twin=False)
g = .1
put('air_box_lid_bolts', [bolt((x, AY + .1, z), (0, 1, 0), .055, .3) for x in (A0[0] - g, A1[0] + g) for z in (A0[2] + .25, (A0[2] + A1[2]) / 2 + (.25 if x > -6 else -.0) + .35, A1[2] - .2)], twin=False)
put('air_box_bracket', box((-7.8, 9.02, -1.3), (-5.4, 9.1, 1.6), frame_black), [box((-5.6, 6.0, z - .1), (-5.45, 9.05, z + .1), frame_black) for z in (-2.8, 2.0)], [box((-5.6, 8.95, min(z, 0)), (-5.45, 9.05, max(z, 0)), frame_black) for z in (-2.8, 2.0)], [box((-5.6, 6.0, z - .2), (-4.35, 6.08, z + .2), frame_black) for z in (-2.8, 2.0)], twin=False)
TBODY = E(-.45, 5.12, 5.4)
duct = [TOP + V(.45, 0, 0), V(-4.0, 11.5, .3), V(-3.0, 11.9, .9), V(-1.9, 12.35, 1.45), V(-1.0, 12.45, 1.62), TBODY + V(-.08, .3, 0), TBODY - V(0, .12, 0)]
a, b, c = duct[:3]
bend_at = lambda t: .5 * (2 * a + (b - a) * t + (4 * b - 3 * a - c) * t * t + (2 * a - 3 * b + c) * t ** 3)      # the curve that tube() draws between the first two points
bell = []
for t in np.linspace(.35, .97, 7):                           # the folds of the bellows, square to the hose
    p, d = bend_at(t), bend_at(t + .01) - bend_at(t - .01)
    d = d / np.linalg.norm(d)
    bell.append(tube('tool', [p + d * k for k in (-.05, -.015, .015, .05)], [.45, .545, .545, .45], plastic, sides=36, bend=False))
put('air_intake_tube', tube('tool', duct, [.46, .48, .5, .5, .5, .53, .54], plastic, sides=32), bell, rod(V(-2.2, 12.6, 1.3), V(-2.2, 13.0, 1.3), .1, plastic), twin=False)
put('air_intake_clamps', rod(TOP + V(.52, 0, 0), TOP + V(.62, 0, 0), .5, zinc, 40), box(TOP + V(.5, .46, -.1), TOP + V(.64, .6, .12), zinc), rod(TBODY - V(0, .06, 0), TBODY + V(0, .04, 0), .58, zinc, 40), box(TBODY + V(-.1, -.08, .54), TBODY + V(.12, .06, .7), zinc), twin=False)

# ---- 12 V battery and its tray, on the left
B0, B1 = V(5.6, 9.6, -2.0), V(7.35, 11.5, .75)
ribs = [box((x, B0[1] + .12, z - .02), (x + .03, B0[1] + 1.4, z + .02), plastic) for x in (B0[0] - .03, B1[0]) for z in np.linspace(B0[2] + .2, B1[2] - .2, 14)]
ribs += [box((x - .02, B0[1] + .12, z), (x + .02, B0[1] + 1.4, z + .03), plastic) for z in (B0[2] - .03, B1[2]) for x in np.linspace(B0[0] + .2, B1[0] - .2, 9)]
ribs += [box((6.45, 11.52, -1.55), (6.95, 11.6, .3), black), box((6.5, 11.6, -1.5), (6.9, 11.615, .25), m.material('label', (.75, .75, .72), 0, .6)), box((B0[0] + .1, B0[1] + .5, B1[2] + .03), (B1[0] - .1, B0[1] + 1.2, B1[2] + .05), m.material('label', (.75, .75, .72), 0, .6))]
ribs += [tube('tool', [(5.72, 11.35, z), (5.52, 11.42, z), (5.52, 11.42, z - .5), (5.72, 11.35, z - .5)], .03, black, sides=8) for z in (-.4,)]
put('battery', box(B0, B1, plastic), ribs, box(B0 + V(-.04, 1.55, -.04), V(B1[0] + .04, B1[1] + .02, B1[2] + .04), black), rod((5.95, 11.5, .35), (5.95, 11.68, .35), .09, cast), rod((5.95, 11.5, -1.6), (5.95, 11.68, -1.6), .09, cast), box((5.8, 11.52, .2), (6.1, 11.56, .5), red), twin=False)
put('battery_tray', box((5.3, 9.48, -2.3), (7.65, 9.6, 1.05), frame_black), [box((5.3, 9.5, z), (7.65, 9.75, z + .08), frame_black) for z in (-2.3, .97)], [box((x, 9.4, -2.2), (x + .06, 9.49, .95), frame_black) for x in (5.7, 6.2, 6.7, 7.2)], [box((min(x, x + .1), 9.5, -2.3), (max(x, x + .1), 9.85, 1.05), frame_black) for x in (5.3, 7.55)], [box((7.6, 9.48, z - .3), (8.17, 9.58, z + .3), frame_black) for z in (-1.7, .5)], twin=False)
put('battery_hold_down', box((5.42, 9.6, -.85), (5.62, 9.8, -.35), zinc), twin=False)
put('battery_hold_down_bolt', bolt((5.5, 9.8, -.6), (0, 1, 0), .07, .3), twin=False)
for name, z, color in (('battery_clamp_positive', .35, red), ('battery_clamp_negative', -1.6, black)):
    put(name, tube('tool', [(5.95, 11.58, z), (5.95, 11.66, z)], .17, cast, sides=20), box((5.6, 11.56, z - .1), (5.95, 11.68, z + .1), cast), box((5.62, 11.68, z - .08), (5.78, 11.74, z + .08), color), twin=False)

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
if '--pictures' in sys.argv:
    for name, view, target in (('left', (13, 9, -4), (0, 5.8, -8.6)), ('under', (-9, -5, -4), (0, 5.4, -8.6)), ('cooling', (-10, 18, -10), (0, 9.5, 1.5)), ('cooling_front', (10, 13, 17), (0, 9.5, 2))):
        m.picture(f'{OUT}/transmission_{name}.png', eye=view, look=target)
