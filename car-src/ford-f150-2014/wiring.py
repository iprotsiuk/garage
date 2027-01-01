"""The wiring: battery, fuse boxes, engine computer, ground straps, harnesses and their connectors. Places and routes follow the drawings of Ford's manual by eye, see README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403
from mathutils import Matrix, Vector  # noqa: E402

IN_Y, COIL, TOP = CRANK + 3.87, 4.18, 4.1                    # from engine.py, like the fuel pump
PUMP, pu = bank(1, TOP + .04, -.5, -2.12), bank_dir(1, 1, 0)
tinned = m.material('tinned', (.55, .5, .44), .8, .45)
tape = m.material('tape', (.11, .11, .12), 0, .45)
clear = m.material('fuse_clear', (.8, .8, .76), 0, .2)
COLOR = {5: (.72, .5, .3), 7.5: (.35, .17, .07), 10: (.7, .03, .03), 15: (.05, .25, .7), 20: (.85, .65, .02), 25: (.8, .8, .76), 30: (.05, .5, .15), 48: (.05, .5, .15)}      # blade fuses
BIG = {20: (.05, .25, .7), 25: (.8, .8, .76), 30: (.85, .4, .5), 40: (.05, .5, .15), 50: (.7, .03, .03), 60: (.85, .65, .02)}                                                     # cartridge fuses
fuse_mat = lambda amps, table, kind: m.material(f'fuse_{kind}{str(amps).replace(".", "_")}', table[amps], 0, .35)


def wire(path, r, mat=black, sides=14):
    return tube('tool', path, r, mat, sides=sides)


def harness(path, r, every=1.3):
    """A wrapped bundle of wires, with a band of tape now and then."""
    P = [V(*p) for p in path]
    o, gone = [tube('tool', P, r, black, sides=16)], 0
    for a, b in zip(P[1:-1], P[2:]):
        gone += np.linalg.norm(b - a)
        if gone > every:
            d, gone = (b - a) / np.linalg.norm(b - a), 0
            o.append(rod(a - d * .05, a + d * .05, r + .015, tape, 16))
    return o


def ring(p, out, r=.13):
    """A ring terminal under its bolt."""
    d = V(*out) / np.linalg.norm(V(*out))
    return [rod(V(*p), V(*p) + d * .035, r, tinned, 18), *bolt(V(*p) + d * .035, d, .065, .2)]


def braid(path, w, t=.045):
    """A flat braided strap with a lug at each end."""
    P = [V(*p) for p in path]
    return [tube('tool', P, w, tinned, ry=t, sides=14)]


# ---- battery
start('electrics')
# behind the radiator support, turned so that the rear end is closer to the engine. Both posts are on the engine side: positive in front, negative behind. Group 65, 30.6 x 19 cm
MID, TURN = V(-5.98, 0, 2.45), math.radians(20)
def by_battery(x, y, z):                                    # x toward the engine, z to the front, from the middle of the battery
    return V(MID[0] + x * math.cos(TURN) - z * math.sin(TURN), y, MID[2] + x * math.sin(TURN) + z * math.cos(TURN))
def turned(*things):                                        # built square around 0, 0, then set in place
    spin = Matrix.Translation(Vector(at(*MID))) @ Matrix.Rotation(-TURN, 4, 'Z')
    for o in things:
        o.data.transform(spin)
    return things
BX, ZP, ZN = .62, 1.2, -1.2
put('battery', *turned(soft_box((-.9, 9.5, -1.48), (.9, 10.9, 1.48), .08, black), soft_box((-.95, 10.8, -1.53), (.95, 11.08, 1.53), .06, black), *[soft_box((-.55, 11.05, z - .45), (-.05, 11.15, z + .45), .04, black) for z in (-.62, .62)], *[box((s * .88 - .09, 9.5, -1.3), (s * .88 + .09, 9.66, 1.3), black) for s in (-1, 1)], *[rod((BX, 11.06, z), (BX, 11.3, z), .1, steel, 18) for z in (ZP, ZN)]), twin=False)
wall = lambda a, c: soft_box(a, c, .03, black)
put('battery_tray', *turned(soft_box((-1.3, 9.35, -1.68), (1.1, 9.5, 1.68), .05, black), wall((1.02, 9.4, -1.68), (1.1, 10.15, 1.68)), wall((-1.3, 9.4, 1.6), (1.1, 10.15, 1.68)), wall((-1.3, 9.4, -1.68), (1.1, 10.15, -1.6)), *[box((1.08, 9.45, z - .03), (1.16, 10.1, z + .03), black) for z in np.linspace(-1.5, 1.5, 9)]), twin=False)
put('battery_clamp', *turned(soft_box((-1.25, 9.52, -.35), (-.9, 9.85, .35), .05, black), *bolt((-1.12, 9.86, 0), (0, 1, 0), .07, .34)), twin=False)
term = lambda z: turned(soft_box((BX - .2, 11.08, z - .2), (BX + .2, 11.26, z + .2), .05, zinc), *bolt((BX - .1, 11.18, z + .18), (0, 0, 1), .06, .3))
G0 = V(-7.98, 10.3, .3)                                     # the ground on the inner fender
N, P = by_battery(BX, 11.18, ZN), by_battery(BX, 11.18, ZP)
side = lambda y, z, x=1.36: by_battery(x, y, z)               # down the side of the tray that faces the engine
DOWN = V(-4.55, 9.5, 3.0)                                       # where the cables of both posts meet
put('battery_cable_negative', *term(ZN), tube('tool', [N + V(.1, 0, 0), by_battery(1.1, 11.12, ZN), side(10.6, -1.15), side(9.9, -.8), side(9.7, -.2), DOWN], .1, black, sides=14), tube('tool', [side(10.1, -.95), side(10.0, -1.5), (-5.2, 10.15, .35), (-6.4, 10.25, .1), (-7.4, 10.3, .2), (-7.85, 10.3, .3)], .08, black, sides=14), *ring(G0, (1, 0, 0)),
    wire([(-4.2, 8.55, 2.65), (-4.25, 7.6, 2.3), (-4.2, 6.9, 2.1), (-4.0, 6.42, 2.0)], .06), rod((-4.0, 6.1, 2.0), (-4.0, 6.38, 2.0), .13, zinc, 18), twin=False)
# the current sensor: a ring around the negative cable
c, d = side(10.25, -.98), by_battery(0, 1, .1) - by_battery(0, 0, -.1)
d = d / np.linalg.norm(d)
put('battery_current_sensor', rod(c - d * .16, c + d * .16, .2, plug_black, 24), *plug(c + V(.12, 0, .05), (.9, 0, -.3), d, .2, .14, .22), twin=False)
# the big fuses on the positive post, one for each of its two studs
lay = lambda *b: turned(*b)
STUD = [(1.28, .62), (1.28, 1.42)]
put('high_current_fuses', *term(ZP), *lay(soft_box((1.0, 10.8, .3), (1.62, 11.08, 1.75), .05, black), soft_box((.5, 11.2, 1.05), (1.15, 11.25, 1.3), .02, tinned), box((1.02, 11.07, .35), (1.12, 11.12, 1.7), tinned),
    *[q for x, z in STUD for q in (soft_box((x - .22, 11.06, z - .16), (x + .2, 11.18, z + .16), .04, clear), box((x - .2, 11.1, z - .04), (x + .18, 11.15, z + .04), zinc), *bolt((x + .24, 11.12, z), (0, 1, 0), .075, .3))]), twin=False)
put('battery_terminal_cover', *lay(soft_box((.4, 11.3, .95), (1.1, 11.44, 1.5), .05, red), soft_box((.96, 11.24, .25), (1.68, 11.42, 1.8), .06, red), *[box((1.0, 11.4, z - .02), (1.64, 11.45, z + .02), red) for z in (.55, .85, 1.15, 1.45)]), twin=False)
put('battery_cable_positive', *[q for x, z in STUD for q in lay(rod((x + .24, 11.08, z), (x + .24, 11.12, z), .12, tinned, 18))], tube('tool', [by_battery(1.52, 11.1, .62), side(10.95, .62, 1.72), side(10.6, .55, 1.74), side(10.1, .45, 1.55), DOWN], .1, red, sides=14), tube('tool', [by_battery(1.52, 11.1, 1.42), side(10.95, 1.42, 1.72), side(10.55, 1.3, 1.76), side(10.05, .85, 1.58), DOWN], .1, red, sides=14), twin=False)
# from there down past the frame, under the compressor to the starter
ST = STARTER                                                 # and its big terminal, from turbos.py
TERM = ST + V(-.1, .55, 1.25)
LOW = [DOWN, (-4.25, 9.0, 2.72), (-4.15, 8.3, 2.55), (-3.6, 7.45, 2.0), (-3.35, 6.6, 1.3), (-3.3, 5.75, .9), (-2.95, 5.2, .55), (-3.1, 5.35, -.1), (-3.1, 5.8, -.65)]
put('starter_wires', soft_box(TERM + V(-.16, -.12, 0), TERM + V(.16, .14, .18), .04, red), *harness(LOW[:7], .14), tube('tool', [LOW[5], LOW[6], LOW[7], LOW[8], (-2.62, 6.3, -1.2), (-2.7, 6.18, -2.1), TERM + V(-.05, .08, .4), TERM + V(0, 0, .15)], .1, red, sides=12), twin=False)
LOWER = ST + V(.2, -.5, .25)                                 # the lower bolt of the starter
put('engine_ground_cable', tube('tool', [LOW[7], LOW[8], (-2.9, 6.0, -1.25), (-2.85, 5.55, -1.85), (-2.8, 5.3, -2.7), LOWER + V(-.46, -.22, .7), LOWER + V(-.16, -.17, .4), LOWER + V(0, 0, .03)], .08, black, sides=12), rod(LOWER, LOWER + V(0, 0, .05), .17, tinned, 18), twin=False)
GEN = V(3.0, 7.72, .1)                                       # the big terminal on the back of the alternator
put('generator_cable', tube('tool', [LOW[5], LOW[6], (-2.1, 5.25, .45), (-1.55, 5.15, .45), (-1.2, 4.74, .45), (1.1, 4.74, .45), (1.95, 6.15, .4), (2.6, 6.8, -.12), (3.05, 7.45, -.12), GEN], .07, black, sides=12), soft_box(GEN + V(-.14, -.13, -.12), GEN + V(.14, .13, .06), .04, red), *plug((2.95, 7.3, .12), (0, 0, -1), (0, 1, 0), .18, .14, .18), twin=False)

# ---- ground straps: right head to the firewall, cab to frame behind the second cab mount
A, B_ = V(-2.06, 8.98, -3.66), V(-3.2, 9.3, -4.84)
put('ground_strap', *braid([A + V(0, 0, -.06), A + V(-.25, .0, -.35), (-2.7, 8.98, -4.4), B_ + V(.1, -.1, .07)], .17), *ring(A, (0, 0, -1), .2), *ring(B_, (0, 0, 1), .2), twin=False)
con = []
for y in (7.5, 8.1):
    con += [soft_box((5.3, y - .2, -4.5), (5.75, y + .2, -3.95), .05, plug_black), soft_box((5.32, y - .18, -3.95), (5.73, y + .18, -3.6), .05, plug_grey)]
put('harness_connectors', *con, tube('tool', [(5.5, 8.1, -4.45), (5.6, 8.4, -4.75), (5.7, 8.9, -4.9)], .12, black), tube('tool', [(5.5, 7.5, -4.45), (5.6, 7.9, -4.8), (5.75, 8.7, -4.9)], .12, black), tube('tool', [(5.5, 8.1, -3.65), (5.2, 7.8, -3.2), (4.9, 6.9, -2.2), (4.3, 6.28, -1.9)], .12, black), tube('tool', [(5.5, 7.5, -3.65), (5.1, 7.0, -3.3), (4.45, 6.1, -3.7), (4.5, 6.1, -4.8)], .12, black), twin=False)

A, B_ = V(-4.81, 5.55, -17.2), V(-5.7, 6.58, -17.5)
put('cab_ground_strap', *braid([A + V(-.06, 0, 0), A + V(-.3, -.12, -.05), A + V(-.62, .2, -.2), B_ + V(0, -.3, .05), B_ + V(0, -.06, 0)], .14), *ring(A, (-1, 0, 0), .17), *ring(B_, (0, -1, 0), .17), twin=False)

# ---- the fuse box above the radiator. Its slots follow the manual's layout: pixels of that drawing times K
K, BY = .00327, 11.2
at_slot = lambda px, py: (.1 + (px - 527) * K, 4.56 + (py - 352) * K)
def slot(px, py, w, h, lo, hi, mat):
    (x, z), w, h = at_slot(px, py), w * K / 2, h * K / 2
    return box((x - w, lo, z - h), (x + w, hi, z + h), mat)
X0, X1, Z0, Z1 = -1.34, 1.54, 4.08, 5.01
body = [soft_box((X0, 10.95, Z0), (X1, BY, Z1), .05, black), *[box(a, b, black) for a, b in (((X0, BY - .05, Z0), (X1, BY + .2, Z0 + .04)), ((X0, BY - .05, Z1 - .04), (X1, BY + .2, Z1)), ((X0, BY - .05, Z0), (X0 + .04, BY + .2, Z1)), ((X1 - .04, BY - .05, Z0), (X1, BY + .2, Z1)))]]
body += [box((x - .12, 10.85, z), (x + .12, 11.1, z + .1), black) for x in (-1.0, 1.2) for z in (Z0 - .05, Z1 - .05)]
x, z = at_slot(235, 384)
body += [box((x - .17, BY - .01, z - .13), (x + .17, BY + .02, z + .13), tinned), *bolt((x, BY + .02, z), (0, 1, 0), .07, .1)]
ROWS = {**{11 + i: (140 + 41.6 * i, 308) for i in range(12)}, **{32 + i: (448 + 42.5 * i, 357) for i in range(5)}, **{47 + i: (448 + 42.5 * i, 411) for i in range(5)}, **{63 + i: (140 + 42 * i, 460) for i in range(12)}}
SMALL = {**{26 + i: (302 + 22 * i, 357) for i in range(6)}, **{41 + i: (302 + 22 * i, 407) for i in range(6)}, **{52 + i: (646 + 22.8 * i, 418) for i in range(8)}, **{75 + i: (646 + 22.8 * i, 461) for i in range(9)}}
AMPS = {11: 30, 12: 40, 13: 30, 14: 30, 15: 40, 16: 20, 17: 30, 18: 30, 19: 30, 20: 20, 21: 30, 22: 20, 26: 10, 27: 20, 28: 10, 29: 10, 30: 10, 31: 15, 32: 40, 33: 40, 34: 50, 35: 20, 36: 30, 41: 15, 42: 5, 43: 15, 44: 15, 45: 10, 46: 10, 47: 60, 48: 20, 49: 30, 51: 40, 52: 5, 53: 5, 54: 5, 56: 15, 63: 25, 65: 20, 66: 20, 67: 20, 68: 25, 69: 30, 71: 20, 72: 20, 73: 20, 74: 30, 75: 25, 76: 20, 77: 10, 78: 15, 79: 5}
RELAYS = [(145 + 81 * i, 243, 74, 54) for i in range(9)] + [(887, 256, 86, 74), (890, 340, 90, 78), (667, 367, 56, 46), (729, 367, 56, 46), (791, 367, 56, 46), (655, 300, 56, 46), (717, 300, 56, 46), (788, 300, 76, 44), (905, 408, 76, 44), (905, 457, 76, 44)]
pieces = []
for n, (px, py) in {**ROWS, **SMALL}.items():
    w, h = (36, 38) if n in ROWS else (15, 36)
    body.append(slot(px, py, w + 3, h + 3, BY - .01, BY + .015, dark))
    if n in AMPS:
        pieces += [slot(px, py, w, h, BY, BY + (.17 if n in ROWS else .1), fuse_mat(AMPS[n], BIG if n in ROWS else COLOR, 'big_' if n in ROWS else ''))]
        if n in ROWS:
            pieces.append(slot(px, py, w * .55, h * .55, BY + .165, BY + .175, clear))
pieces += [soft_box((at_slot(px, 0)[0] - w * K / 2, BY - .01, at_slot(0, py)[1] - h * K / 2), (at_slot(px, 0)[0] + w * K / 2, BY + .24, at_slot(0, py)[1] + h * K / 2), .02, plug_black) for px, py, w, h in RELAYS]
put('fuse_box', *body, twin=False)
put('fuse_box_fuses', *pieces, twin=False)
put('fuse_box_lid', soft_box((X0 - .04, BY + .1, Z0 - .04), (X1 + .04, BY + .4, Z1 + .04), .09, plastic), *[box((X0 + .15, BY + .39, z - .02), (X1 - .15, BY + .425, z + .02), plastic) for z in np.linspace(Z0 + .2, Z1 - .2, 4)], *[soft_box((x - .12, BY - .1, z - .03), (x + .12, BY + .3, z + .05), .02, black) for x in (-.8, 1.0) for z in (Z0 - .06, Z1 + .03)], twin=False)
put('fuse_box_cable', tube('tool', [by_battery(1.35, 11.12, 1.02), by_battery(1.85, 11.22, 1.1), (-3.9, 11.38, 4.3), (-2.3, 11.32, 4.35), (X0 - .05, 11.12, 4.4)], .07, red, sides=12), twin=False)

# ---- the engine computer on the firewall, right side, in its bracket. Two plugs: body and engine
start('wiring')
PX, PZ, PY = (-6.85, -4.9), (-4.55, -3.0), 10.35
put('pcm_bracket', box((PX[0] - .08, PY - .14, PZ[0]), (PX[1] + .08, PY - .08, PZ[1] + .1), plastic), *[box((x - .04, PY - .14, PZ[0]), (x + .04, PY + .2, PZ[1] + .05), plastic) for x in (PX[0] - .06, PX[1] + .06)], *[q for x in (PX[0] - .2, PX[1] + .2) for q in (box((x - .16, PY - .2, -4.88), (x + .16, PY + .15, -4.82), plastic), box((x - .03, PY - .14, -4.85), (x + .03, PY - .02, -4.3), plastic), *bolt((x, PY, -4.82), (0, 0, 1), .07, .1))], twin=False)
put('pcm', soft_box((PX[0], PY - .08, PZ[0]), (PX[1], PY + .2, PZ[1]), .05, alu), *[box((PX[0] + .15 + .13 * i, PY + .19, PZ[0] + .1), (PX[0] + .19 + .13 * i, PY + .26, PZ[1] - .35), alu) for i in range(14)], *[soft_box((x - .44, PY - .08, PZ[1] - .05), (x + .44, PY + .22, PZ[1] + .2), .03, plug_black) for x in (-6.36, -5.38)], twin=False)
put('pcm_bolts', *[bolt((x, PY + .24, -3.25), (0, 1, 0), .06, .35) for x in (PX[0] + .1, PX[1] - .1)], twin=False)
put('pcm_cover', soft_box((PX[0] - .1, PY + .3, PZ[0] - .15), (PX[1] + .1, PY + .4, PZ[1] + .02), .04, plastic), box((PX[0] - .3, PY + .36, -4.84), (PX[1] + .3, PY + .46, -4.62), rubber), *[box((PX[0] + .1, PY + .39, z), (PX[1] - .1, PY + .43, z + .05), plastic) for z in (-4.2, -3.8, -3.4)], twin=False)


def big_plug(x):
    """A wide plug of the engine computer, with the lever that locks it. The wires leave downward."""
    z = PZ[1] + .18
    return [soft_box((x - .47, PY - .12, z), (x + .47, PY + .25, z + .34), .05, plug_black), soft_box((x - .42, PY + .22, z + .02), (x + .42, PY + .3, z + .2), .03, plug_grey), *[box((x + s * .48 - .02, PY - .02, z + .05), (x + s * .48 + .02, PY + .28, z + .15), plug_grey) for s in (1, -1)], soft_box((x - .25, PY - .3, z + .08), (x + .25, PY - .05, z + .32), .05, plug_black)]


# the harness of the body: cab, engine computer, battery, across the radiator to the fuse box, left fender, cab
RIGHT = [(-7.55, 10.9, -4.9), (-7.65, 10.6, -4.2), (-7.66, 10.2, -2.8), (-7.6, 9.95, -1.4), (-7.0, 9.8, -.6), (-5.9, 9.75, -.25), (-4.75, 9.85, .0), (-4.05, 10.0, 1.0), (-3.85, 10.3, 2.3), (-3.95, 10.8, 3.8), (-3.6, 11.1, 4.6), (-2.6, 11.1, 4.75), (-1.3, 11.1, 4.7)]
LEFT = [(1.5, 11.1, 4.7), (3.0, 11.1, 4.75), (4.4, 10.8, 4.7), (6.4, 10.55, 4.45), (7.45, 10.5, 3.9), (7.8, 10.5, 2.8), (7.8, 10.5, -.5), (7.75, 10.5, -2.6), (7.65, 10.7, -4.2), (7.6, 10.9, -4.9)]
grommet = lambda p: disc(V(*p), (0, 0, 1), [(.0, .3), (.08, .3), (.1, .26), (.3, .2)], rubber, 28)
JOINT = V(-6.5, 9.75, -1.55)                                 # where the harness of the engine plugs in
put('body_harness', *harness(RIGHT, .17), *harness(LEFT, .15), grommet(RIGHT[0]), grommet(LEFT[-1]), wire([(-6.36, PY - .28, -2.62), (-6.7, 9.85, -2.5), (-7.2, 9.85, -2.0), RIGHT[3]], .13, sides=14), wire([JOINT + V(-.3, 0, 0), (-7.15, 9.8, -1.45), RIGHT[3]], .09, sides=12),
    # to the fans, the ABS unit, the brake fluid switch, the sensor in the air box and the current sensor
    *[wire([(x, 11.0, 4.5), *[lean(x, h, k) for h, k in ((10.7, 4.42), (10.4, 4.42), (10.15, 4.5))]], .05) for x in (-.9, 1.1)], wire([(5.08, 6.5, -2.2), (5.12, 7.0, -2.0), (5.1, 8.3, -2.05), (4.93, 9.3, -2.12), (5.3, 9.75, -2.25), (6.75, 9.75, -2.25), (7.7, 10.3, -2.4)], .07), wire([(5.72, 11.42, -3.0), (6.6, 11.2, -3.0), (7.7, 10.65, -3.1)], .04), wire([(4.45, 11.38, 2.5), (4.5, 11.5, 3.0), (4.4, 11.3, 4.1), LEFT[2]], .04), wire([c + V(.42, 0, -.06), c + V(.45, -.15, .25), RIGHT[8]], .035), twin=False)
put('body_connectors', *big_plug(-6.36), *[q for x in (-.9, 1.1) for q in plug(lean(x, 10.0, 4.6), (0, .8, -.6), (0, .6, .8), .2, .15, .26)], *plug((5.08, 6.5, -2.56), (0, 0, 1), (0, 1, 0), .5, .36, .32), *plug((5.33, 11.45, -3.0), (1, 0, 0), (0, 1, 0), .17, .13, .26), twin=False)
put('engine_harness_joint', soft_box(JOINT + V(-.32, -.2, -.22), JOINT + V(0, .2, .22), .04, plug_black), soft_box(JOINT + V(-.02, -.17, -.19), JOINT + V(.34, .17, .19), .04, plug_grey), box(JOINT + V(-.2, .18, -.06), JOINT + V(.2, .25, .06), plug_black), twin=False)

# ---- the harness of the engine: behind the plastic cover from the right to the left, with a branch along each bank
TRUNK = [(-5.38, PY - .2, -2.62), (-5.32, 9.95, -2.58), (-4.95, 9.95, -2.4), (-4.2, 10.35, -2.5), (-3.3, 10.75, -3.05), (-2.3, 10.85, -3.3), (-1.0, 10.95, -3.3), (.6, 10.95, -3.32), (1.9, 10.5, -3.42), (2.7, 9.9, -3.42), tuple(bank(1, 3.86, 1.03, -3.35))]
ends = lambda s: tuple(bank(s, 3.86, 1.02, -.45))             # the front of the wires along a bank
pair = lambda s: tuple(bank(s, 4.3, .72, .62)) if s > 0 else (-2.68, 10.1, .72)
timing = lambda s: [wire([ends(s), bank(s, 4.1, 1.02, .1), pair(s)] if s > 0 else [ends(s), (-2.98, 9.5, -.1), (-3.02, 10.0, .3), pair(s)], .05), *[wire([pair(s), bank(s, 4.4, n + .14, .78), bank(s, 4.4, n, .72)], .03, sides=8) for n in (-.22, .22)]]
put('engine_harness', *harness(TRUNK, .15, 1.0), wire([(-4.9, 10.0, -2.3), (-5.5, 9.85, -1.9), JOINT + V(.3, 0, 0)], .1, sides=12), wire([(-3.0, 10.82, -3.15), (-3.0, 10.2, -3.45), bank(-1, 3.86, 1.03, -3.35)], .07), *timing(1), *timing(-1),
    wire([pair(1), (2.3, 9.95, .9), (1.65, 10.05, 1.45), (1.15, 10.12, 1.4), (.86, 9.9, 1.1), (.76, IN_Y - .5, .8)], .045),                                     # throttle
    wire([(.34, IN_Y + .57, -2.58), (.7, 10.88, -2.65), (.78, 10.86, -2.9), (.8, 10.92, -3.25)], .035), wire([PUMP + pu * .26 + V(0, 0, -.42), (1.62, 10.42, -2.95), (1.6, 10.6, -3.35)], .035),       # pressure sensor, fuel pump
    *[wire([bank(-1, TOP + .13, n, -3.3) + bank_dir(-1, 0, .3), bank(-1, TOP + .35, n + .4, -3.35), (-2.3 + .3 * (n < 0), 10.85, -3.3)], .03, sides=8) for n in (-.5, .45)],     # camshaft sensors
    wire([ends(1), (3.0, 8.95, -.62), (3.22, 8.6, -.4), (3.25, 7.95, -.3), (2.9, 7.45, -.5), (2.45, 7.12, -.5), (2.3, 7.02, -.6)], .05),                                        # oil pressure
    wire([(-2.95, 10.8, -3.2), (-2.75, 10.35, -3.75), (-2.5, 9.9, -4.05), (-2.0, 9.3, -4.5), (-2.12, 7.3, -4.65), (-2.0, 6.45, -5.4), (-1.85, 6.1, -6.45), (-1.5, 5.95, -6.6)], .1, sides=12), twin=False)         # transmission
side_plugs = lambda s: [q for n in (-.22, .22) for q in plug(bank(s, 4.4, n, .42), (0, 0, 1), bank_dir(s, 1, 0), .19, .14, .24)]
put('cam_timing_connectors_left', *side_plugs(1), twin=False)
put('cam_timing_connectors_right', *side_plugs(-1), twin=False)
put('oil_pressure_connector', rod((2.1, 6.3, -.6), (2.3, 6.78, -.6), .11, zinc, 12), *plug((2.3, 6.74, -.6), (0, 1, 0), (0, 0, 1), .19, .17, .22), twin=False)
put('transmission_connector', disc((-1.1, 5.95, -6.6), (-1, 0, 0), [(0, .26), (.25, .26), (.27, .3), (.4, .3), (.42, .2), (.5, .14)], plug_black, 26), twin=False)
put('pcm_engine_connector', *big_plug(-5.38), twin=False)

# ---- the fuse panel in the cab: upright on the side wall of the passenger's footwell, its fuses facing inward
start('fuse_panel')
Q, WX = .0034, -8.65
along = lambda px, py: (-5.1 - (px - 100) * Q, 9.15 - (py - 770) * Q)
def face(px, py, w, h, lo, hi, mat):
    (z, y), w, h = along(px, py), w * Q / 2, h * Q / 2
    return box((WX + lo, y - h, z - w), (WX + hi, y + h, z + w), mat)
CAB = {**{1 + i: (145, 915 + 17.2 * i) for i in range(7)}, **{8 + i: (154, 1035 + 17.3 * i) for i in range(5)}, **{13 + i: (145, 1164 + 17.3 * i) for i in range(6)}, **{19 + i: (188, 982 + 17.8 * i) for i in range(3)}, 22: (196, 1087), 23: (196, 1104), **{24 + i: (188, 1164 + 17.3 * i) for i in range(6)},
       **{30 + i: (232, 982 + 17.8 * i) for i in range(3)}, 33: (238, 1087), 34: (238, 1104), 35: (232, 1164), 36: (232, 1181), 37: (232, 1198), 38: (232, 1233), 39: (232, 1250), 40: (278, 1052), 41: (278, 1087), 42: (278, 1104), 43: (278, 1164), 44: (278, 1181), 45: (278, 1198), 46: (278, 1233), 47: (278, 1250)}
CAB_AMPS = [30, 15, 30, 10, 20, 5, 7.5, 10, 10, 10, 10, 15, 15, 15, 15, 10, 10, 10, 20, 20, 10, 20, 15, 15, 15, 5, 20, 15, 20, 15, 5, 15, 10, 10, 5, 10, 10, 10, 15, 10, 7.5, 5, 10, 10, 5, 10, 15]
put('cab_fuse_panel', face(295, 1030, 380, 530, 0, .3, black), face(220, 1120, 190, 330, .28, .36, black), face(252, 862, 124, 146, .28, .5, plug_grey), *[face(*q, .28, .46, plug_black) for q in ((152, 826, 56, 96), (410, 802, 110, 44), (358, 938, 60, 80), (354, 1137, 52, 76), (395, 1228, 110, 64), (342, 738, 88, 44))], face(428, 1000, 76, 340, .28, .42, black),
    *[face(px, py, 30, 14, .35, .37, dark) for px, py in CAB.values()], *[box((x, y - .1, z - .12), (WX + .1, y + .1, z + .12), steel) for x, (z, y) in ((-9.85, along(110, 1310)), (-9.4, along(330, 1310)))], twin=False)
put('cab_fuses', *[face(px, py, 27, 11, .36, .44, fuse_mat(a, COLOR, '')) for (px, py), a in zip(CAB.values(), [CAB_AMPS[n - 1] for n in CAB])], face(213, 1055, 78, 42, .35, .6, plug_black), face(280, 998, 28, 28, .35, .5, fuse_mat(30, COLOR, '')), twin=False)
put('cab_fuse_wires', *[wire([(WX + .44, *along(px, py)[::-1]), (WX + .75, along(px, py)[1] + .05, along(px, py)[0]), (WX + .55, 9.3, along(px, py)[0] - .05), (WX + .1, 10.3, -5.4)], r) for px, py, r in ((252, 830, .11), (358, 938, .07), (395, 1228, .08), (410, 802, .07))], twin=False)
trim = m.material('trim_grey', (.17, .17, .175), 0, .75)
put('cab_fuse_cover', soft_box((WX + .95, 7.15, -6.7), (WX + 1.05, 9.3, -5.1), .04, trim), soft_box((WX + 1.02, 7.5, -6.2), (WX + 1.1, 8.9, -5.3), .03, trim), *[box((-9.45, y, -5.95), (WX + 1.0, y + .08, -5.65), trim) for y in (7.16, 9.2)], twin=False)

print({k: len(v) for k, v in groups.items()})
for g in groups:
    finish(g)
