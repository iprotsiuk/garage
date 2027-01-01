"""Builds what carries the 2021 Keystone Hideout 175BH: wheels, axle, springs and brakes (base.glb), and the frame, the tongue with its propane tank and battery, the tanks and the jacks (frame.glb).
Run from the repo's folder: python3 car-src/keystone-hideout-175bh-2021/frame.py OUT_FOLDER [--pictures]. No scan yet: README.md says what is an estimate."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
OUTER = 11.35                                                # outside of the tire
MID = OUTER - TIRE_W / 2                                     # the wheel sits on the hub here: its offset is 0
around = lambda r, a, x: (x, TIRE + r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))
turn = lambda prof, mat, k=72: lathe(prof, TIRE, 0, mat, k)

# ---- wheels: 15 inch steel, with ten round holes and five nuts
start('base')
R = RIM
rim = turn([(R - .02, MID + .78), (R + .13, MID + .86), (R + .13, MID + .78), (R + .05, MID + .7), (R - .1, MID + .45), (R - .3, MID + .2), (R - .3, MID - .3), (R - .08, MID - .6), (R + .05, MID - .7), (R + .13, MID - .78), (R + .13, MID - .86), (R - .02, MID - .8), (R - .16, MID - .62), (R - .38, MID - .3), (R - .38, MID + .2), (R - .18, MID + .5)], alloy)
disc = turn([(.43, MID - .02), (.43, MID + .06), (.8, MID + .06), (.95, MID + .16), (1.2, MID + .2), (1.45, MID + .12), (R - .375, MID - .12), (R - .375, MID - .2), (1.4, MID + .04), (1.15, MID + .12), (.95, MID + .08), (.82, MID - .02)], alloy)
for i in range(10):
    cut(disc, rod(around(1.3, 36 * i + 18, MID - .4), around(1.3, 36 * i + 18, MID + .5), .15, alloy, 20), first='MANIFOLD')
put('wheel', rim, disc)
nut_at = [around(.5715, 90 + 72 * i, MID) for i in range(5)]
put('lug_nuts', [[tube('tool', [V(*p) + V(.05, 0, 0), V(*p) + V(.12, 0, 0)], .13, zinc, sides=20), tube('tool', [V(*p) + V(.1, 0, 0), V(*p) + V(.27, 0, 0), V(*p) + V(.32, 0, 0)], [.12, .12, .08], zinc, sides=6, bend=False)] for p in nut_at])
k, prof = 160, [(R + .06, .1, 0), (R + .16, .0, 0), (R + .22, .0, 0), (R + .55, .06, 0), (TIRE - .62, .05, 0), (TIRE - .32, -.06, 1), (TIRE - .08, -.2, 1), (TIRE - .01, -.4, 1)]
for g in (-.68, -TIRE_W / 2, -TIRE_W + .68):
    prof += [(TIRE, g + .06, 0), (TIRE - .08, g + .04, 0), (TIRE - .08, g - .04, 0), (TIRE, g - .06, 0)]
prof += [(TIRE - .01, -TIRE_W + .4, 1), (TIRE - .08, -TIRE_W + .2, 1), (TIRE - .32, -TIRE_W + .06, 1), (TIRE - .62, -TIRE_W - .05, 0), (R + .55, -TIRE_W - .06, 0), (R + .22, -TIRE_W, 0), (R + .16, -TIRE_W, 0), (R + .06, -TIRE_W - .1, 0)]
n = len(prof)
squeeze = lambda u: u if u > -TIRE_W / 2 else u + .0
P = []
for i in range(k):
    a = 2 * math.pi * i / k
    for q, u, c in prof:
        q -= .06 if c and i % 5 == 0 else 0
        P.append(at(OUTER + (u - .18 if q < R + .3 and u > -1 else u + .18 if q < R + .3 else u), TIRE + q * math.sin(a), q * math.cos(a)))
put('tire', m.add('tool', P, [(i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j) for i in range(k) for j in range(n)], rubber))

# ---- hub, drum and brake
put('brake_drum', turn([(.38, MID - .02), (.38, MID + .0), (.95, MID + .0), (1.3, MID - .06), (1.42, MID - .2), (1.42, MID - .95), (1.35, MID - 1.0), (1.27, MID - 1.0), (1.27, MID - .18), (.6, MID - .12), (.6, MID - .8), (.38, MID - .8)], frame_black),
    [rod((MID - .15, p[1], p[2]), (MID + .4, p[1], p[2]), .0635, zinc, 12) for p in nut_at], turn([(.1, MID + .5), (.36, MID + .5), (.4, MID + .42), (.4, MID - .05), (.3, MID - .05), (.1, MID + .4)], zinc, 40))
IN = MID - 1.1
put('brake_backing_plate', turn([(.32, IN), (1.38, IN), (1.42, IN + .1), (1.38, IN + .12), (1.34, IN + .06), (.32, IN + .06)], frame_black), [nut((IN - .0, TIRE + y, z), (-1, 0, 0), .07) for y, z in ((.5, 0), (-.5, 0), (.25, .46), (.25, -.46))])
arc = lambda r0, r1, x0, x1, a0, a1, mat: loft('tool', [[around(q, a, x) for q, x in ((r0, x0), (r1, x0), (r1, x1), (r0, x1))] for a in np.linspace(a0, a1, 16)], mat)
put('brake_shoes', [[arc(1.05, 1.13, IN + .15, IN + .7, a, b, steel), arc(1.13, 1.22, IN + .15, IN + .7, a + 8, b - 8, dark), arc(.82, 1.06, IN + .4, IN + .45, a, b, steel)] for a, b in ((-62, 62), (118, 242))], [rod(around(.94, a, IN + .05), around(.94, a, IN + .48), .06, steel, 12) for a in (0, 180)])
magnet = V(*around(.95, 262, IN + .55))
put('brake_magnet', rod(magnet, magnet + V(.28, 0, 0), .3, steel, 28), rod(magnet + V(.05, 0, 0), magnet + V(.2, 0, 0), .33, zinc, 28))
put('brake_actuating_arm', tube('tool', [around(.98, 90, IN + .5), around(.3, 120, IN + .52), around(.55, 245, IN + .52), magnet], .07, steel, sides=10), rod(around(.98, 90, IN + .05), around(.98, 90, IN + .6), .12, steel))
put('brake_wires', tube('tool', [magnet + V(.02, .1, .1), around(.8, 300, IN + .2), around(.75, 320, IN), around(.7, 340, IN - .35), (8.0, TIRE + .6, .6), (7.5, 4.9, .9), (7.5, 5.76, 1.0)], .035, rubber, sides=8))

# ---- axle and springs. The springs sit on top of the axle
SX, RAIL = 8.45, (4.75, 5.75)                                # where the spring is, and the height of the main rails
seat = TIRE + .3
put('axle', rod((-IN, TIRE, 0), (IN, TIRE, 0), .3, frame_black, 32), [rod((s * IN, TIRE, 0), (s * (MID + .3), TIRE, 0), .2, steel, 20) for s in (-1, 1)], [turn([(.29, s * (IN - .1)), (.62, s * (IN - .1)), (.62, s * IN), (.29, s * IN)], frame_black, 32) for s in (-1, 1)],
    [box((s * SX - .24, seat - .2, -.5), (s * SX + .24, seat, .5), frame_black) for s in (-1, 1)], twin=False)
E1 = 3.2
leaf = lambda j, half: loft('tool', [[(SX + a, seat + .03 + j * .075 + b + .24 * (abs(z) / E1) ** 2 * (1 if z else 1), z) for a, b in ((-.22, 0), (.22, 0), (.22, .07), (-.22, .07))] for z in np.linspace(-half, half, 25)], frame_black)
eye = seat + .03 + .24 + 3 * .075 + .06
put('leaf_spring', [leaf(j, h) for j, h in ((0, 1.3), (1, 1.95), (2, 2.6), (3, E1))], [rod((SX - .22, eye, z), (SX + .22, eye, z), .13, frame_black, 20) for z in (-E1, E1)], [box((SX - .26, seat + .02, z - .06), (SX + .26, seat + .5, z + .06), frame_black) for z in (-1.1, 1.1)])
put('spring_u_bolts', [[tube('tool', [(SX - .3, seat - .75, z), (SX - .3, seat + .38, z), (SX - .28, seat + .44, z), (SX + .28, seat + .44, z), (SX + .3, seat + .38, z), (SX + .3, seat - .75, z)], .06, zinc, sides=10, bend=False), [nut((SX + s * .3, seat - .69, z), (0, -1, 0), .08, .1, .03) for s in (-1, 1)]] for z in (-.38, .38)],
    box((SX - .42, seat - .69, -.52), (SX + .42, seat - .6, .52), frame_black))
put('spring_hangers', [[prism([(z - .25, RAIL[0]), (z + .25, RAIL[0]), (z + .14, eye - .18), (z - .14, eye - .18)], 'x', x, x + .06, frame_black) for x in (SX - .31, SX + .25)] for z in (-E1, E1)], [box((SX - .31, RAIL[0] - .05, z - .25), (SX + .31, RAIL[0] + .01, z + .25), frame_black) for z in (-E1, E1)])
put('spring_bolts', [[bolt((SX + .31, eye, z), (1, 0, 0), .09, .75), nut((SX - .31, eye, z), (-1, 0, 0), .09)] for z in (-E1, E1)])

# ---- the frame: two rails, crossmembers, outriggers, and the floor on top
start('frame')
beam = lambda x0, x1, z0, z1, y=RAIL, t=.07: [box((min(x0, x1), y[0], z0), (max(x0, x1), y[0] + t, z1), frame_black), box((min(x0, x1), y[1] - t, z0), (max(x0, x1), y[1], z1), frame_black)]
FX, FRONT = SX, 33.6
put('frame_rails', beam(FX - .25, FX + .25, -21.1, FRONT), box((FX - .04, RAIL[0], -21.1), (FX + .04, RAIL[1], FRONT), frame_black))
CROSS = [-21.0, -15.8, -11.1, -5.2, 3.6, 11.2, 16.8, 22.4, 28.0, FRONT - .3]
put('frame_crossmembers', [[box((-FX + .04, RAIL[0] + .15, z - .03), (FX - .04, RAIL[1], z + .03), frame_black), box((-FX + .04, RAIL[1] - .07, z - .03), (FX - .04, RAIL[1], z + .3), frame_black)] for z in CROSS], twin=False)
put('frame_outriggers', [prism([(FX + .04, RAIL[0]), (FX + .04, RAIL[1]), (12.0, RAIL[1]), (12.0, RAIL[1] - .3)], 'z', z - .03, z + .03, frame_black) for z in (-20.9, -14, -7.2, 7.2, 14, 21, 27.5, FRONT - .2)])
floor = prism([(s * x, z) for s, row in ((1, 1), (-1, -1)) for x, z in [(HALF - .01, WALL_REAR + .02), (HALF - .01, -4.35), (9.0, -4.35), (9.0, 4.35), (HALF - .01, 4.35), (HALF - .01, 34.37)][::row]], 'y', RAIL[1], RAIL[1] + .45, deck)
for v in floor.data.vertices:
    if -v.co.y > 34:                                         # its front edge leans like the wall
        v.co.y = -(nose(v.co.z) - .03)
put('floor', floor, twin=False)

# ---- the tongue: two rails that meet at the coupler, under the front of the frame
LOW = (3.95, 4.75)
A, B = V(.72, 0, 40.9), V(8.3, 0, 29.9)
d = (B - A) / np.linalg.norm(B - A)
q = V(d[2], 0, -d[0]) * .16
side = lambda p, k: p + q * k
put('tongue_rails', loft('tool', [[(*((side(p, k))[:1]), y, side(p, k)[2]) for k, y in ((-1, LOW[0]), (1, LOW[0]), (1, LOW[1]), (-1, LOW[1]))] for p in (A, B)], frame_black))
put('tongue_crossmember', box((-4.5, LOW[0] + .1, 35.0), (4.5, LOW[1] - .02, 35.25), frame_black), prism([(-4.7, 35.0), (4.7, 35.0), (1.25, 40.0), (-1.25, 40.0)], 'y', LOW[1] - .01, LOW[1] + .05, frame_black), twin=False)
# the coupler: a socket over the ball, a latch on top, between the ends of the rails
cz = TIP - .55
form = [(40.0, .78, .85), (40.9, .62, .9), (41.5, .5, .97), (cz, .5, 1.0), (TIP - .2, .46, .93), (TIP - .05, .34, .75), (TIP, .2, .5)]
head = loft('tool', [[(x * w, LOW[0] - .05 + y, z) for x, y in round_off([(-1, 0), (1, 0), (1, h), (-1, h)], .38, 8)] for z in [*np.linspace(40, TIP - .2, 14), *np.linspace(TIP - .15, TIP, 6)] for w, h in [[float(np.interp(z, [f[0] for f in form], [f[i] for f in form])) for i in (1, 2)]]], frame_black)
cut(head, rod((0, LOW[0] - .3, cz), (0, LOW[0] + .42, cz), .33, frame_black, 32), first='MANIFOLD')
put('coupler', head, twin=False)
put('coupler_latch', box((-.1, LOW[1] + .1, 41.0), (.1, LOW[1] + .24, cz + .25), zinc), tube('tool', [(0, LOW[1] + .2, 41.05), (0, LOW[1] + .42, 40.9), (0, LOW[1] + .5, 40.45)], .09, zinc), rod((-.2, LOW[1] + .15, 41.3), (.2, LOW[1] + .15, 41.3), .05, zinc, 12), twin=False)
JZ = 40.35
HZ = JZ + .12                                                # the motor of the jack sits on top of its tube
block = lambda k, y: [(x * k, y, HZ + z * k) for x, z in round_off([(-.62, -.62), (.62, -.62), (.62, .78), (-.62, .78)], .25, 5)]
put('tongue_jack', rod((0, LOW[0] - .1, JZ), (0, 9.5, JZ), .29, frame_black, 28), box((-.6, LOW[1] + .03, JZ - .5), (.6, LOW[1] + .13, JZ + .5), frame_black), twin=False)
put('tongue_jack_motor', loft('tool', [block(.86, 9.4), block(1, 9.6), block(1, 11.5), block(.9, 11.75), block(.6, 11.85)], black), rod((0, 11.8, HZ), (0, 11.98, HZ), .2, rubber, 20),
    box((-.34, 10.75, HZ + .74), (.34, 11.2, HZ + .84), lamp), box((-.14, 10.1, HZ + .74), (.14, 10.45, HZ + .9), dark), twin=False)
put('tongue_jack_wire', tube('tool', [(-.45, 9.5, HZ - .45), (-.75, 9.0, JZ - .1), (-.55, 7.8, JZ + .05), (-.5, 6.4, JZ + .05), (-.75, 5.25, JZ - .1), (-1.9, 4.98, 39.0), (-2.15, 4.98, 37.6), (-2.05, 5.4, 36.7), (-1.65, 6.2, 36.5)], .05, rubber, sides=8), twin=False)
put('tongue_jack_leg', rod((0, .25, JZ), (0, LOW[0] + .4, JZ), .22, zinc, 24), loft('tool', [[(r * math.cos(a), y, JZ + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for y, r in ((.0, .7), (.07, .7), (.12, .3), (.3, .3))], zinc), twin=False)


def chain(points, r=.14, wire=.045):
    """Links along a path, each turned a quarter to the one before."""
    P, out = [V(*p) for p in points], []
    far = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])])
    spot = lambda s: V(*[np.interp(s, far, [p[i] for p in P]) for i in range(3)])
    step = 2 * (r * 1.35 - wire)
    for i in range(int(far[-1] / step)):
        a, b = spot(i * step), spot((i + 1) * step)
        t = (b - a) / np.linalg.norm(b - a)
        u = np.cross(t, V(1, 0, 0) if abs(t[0]) < .8 else V(0, 1, 0))
        u = u / np.linalg.norm(u)
        w = u if i % 2 else np.cross(t, u)
        c = (a + b) / 2
        out.append(tube('tool', [c + t * math.cos(q) * r * 1.35 + w * math.sin(q) * r * .8 for q in np.linspace(0, 2 * math.pi, 15)], wire, zinc, sides=7, bend=False))
    return out, spot(int(far[-1] / step) * step)


hook = lambda p: tube('tool', [V(*p), V(*p) + V(0, -.25, .02), V(*p) + V(0, -.55, .12), V(*p) + V(0, -.72, -.08), V(*p) + V(0, -.55, -.26), V(*p) + V(0, -.38, -.24)], .06, zinc, sides=9)
hang = [V(1.0, LOW[0] + .15, 40.1) + V(.35 * t, -3.0 * math.sin(math.pi * t * .5) ** .8, 1.1 * t) for t in np.linspace(0, 1, 9)]
links, end = chain([V(1.12, LOW[0] + .2, 40.25), *hang[1:]])
put('safety_chain', links, hook(end + V(0, .06, 0)), rod((1.05, LOW[0] + .2, 40.25), (1.3, LOW[0] + .2, 40.25), .1, zinc))

# ---- propane: the tank stands on the tongue, its regulator hangs on the wall behind it
TZ, TY = 38.55, LOW[1] + .05
ring = lambda y, r, k=40: [(r * math.cos(a), y, TZ + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]
put('propane_tank', loft('tool', [ring(TY + y, r) for y, r in ((.25, .8), (.35, 1.2), (.6, 1.45), (.9, 1.54), (2.6, 1.54), (2.95, 1.45), (3.2, 1.2), (3.35, .75), (3.42, .4))], tank_white),
    loft('tool', [ring(TY, .98), ring(TY + .5, .98), ring(TY + .5, .93), ring(TY, .93)], tank_white),
    [loft('tool', [[((r * math.cos(a)), y, TZ + r * math.sin(a)) for r, y in ((.95, TY + 3.1), (1.0, TY + 3.1), (1.0, TY + 4.45), (.95, TY + 4.45))] for a in np.radians(np.linspace(a0, a0 + 130, 22))], tank_white) for a0 in (115, 295)], twin=False)
put('propane_valve', rod((0, TY + 3.35, TZ), (0, TY + 4.0, TZ), .17, brass, 16), rod((0, TY + 3.75, TZ), (0, TY + 3.75, TZ - .5), .16, brass, 16), rod((0, TY + 4.0, TZ), (0, TY + 4.18, TZ), .32, black, 20), twin=False)
put('propane_hold_down', [loft('tool', [[(r * math.cos(a), y, TZ + r * math.sin(a)) for r, y in ((1.55, TY + 1.5), (1.6, TY + 1.5), (1.6, TY + 1.75), (1.55, TY + 1.75))] for a in np.linspace(0, 2 * math.pi, 49)], frame_black)], [box((s * 1.66 - .06, TY - .02, TZ - .12), (s * 1.66 + .06, TY + 1.75, TZ + .12), frame_black) for s in (-1, 1)], twin=False)
WALL = 35.45                                                 # the front wall at the height of the regulator
REG = V(.9, 9.3, WALL + .5)
put('propane_regulator', box((REG[0] - .3, 8.6, WALL - .02), (REG[0] + .3, 10.0, WALL + .12), zinc), rod(REG + V(0, 0, -.38), REG + V(0, 0, .18), .52, poly, 32), rod(REG + V(0, 0, .18), REG + V(0, 0, .5), .3, poly, 24), box(REG - V(.22, .75, .25), REG + V(.22, .75, .1), steel), rod(REG + V(0, .7, -.05), REG + V(0, 1.0, -.05), .14, brass, 12), twin=False)
put('propane_hose', tube('tool', [(0, TY + 3.75, TZ - .42), (0, TY + 3.85, TZ - .9), (.25, 9.6, TZ - 1.4), (.7, 10.6, TZ - 1.9), (REG[0], 10.85, REG[2] + .1), (REG[0], 10.2, REG[2] - .05)], .09, rubber, sides=12), rod((0, TY + 3.75, TZ - .68), (0, TY + 3.75, TZ - .4), .24, black, 20), twin=False)
put('propane_pipe', tube('tool', [(REG[0], REG[1] - .7, REG[2] - .05), (REG[0], 7.9, 35.3), (REG[0], 7.0, 35.02), (REG[0], 5.6, 34.55), (REG[0], 4.9, 34.25), (REG[0], 4.55, 33.9), (REG[0], 4.55, 32.9), (.2, 4.85, 31.6), (-3.5, 5.05, 30.6), (-7.2, 5.05, 29.4), (-7.7, 5.05, 27.5), (-7.7, 5.05, 20), (-7.7, 5.05, 12), (-7.7, 5.05, 10.6), (-7.7, 5.3, 10.1), (-7.7, 6.3, 10.0)], .1, black, sides=12), twin=False)

# ---- 12 volts: the battery in its box, the plug for the truck, and the switch that brakes the trailer if it breaks away
BX, BZ = (-1.7, 1.7), (35.5, 36.85)
put('battery_box', loft('tool', [[(x, y, z) for x, z in round_off([(BX[0] + k, BZ[0] + k), (BX[1] - k, BZ[0] + k), (BX[1] - k, BZ[1] - k), (BX[0] + k, BZ[1] - k)], .2, 4)] for y, k in ((LOW[1] + .05, .12), (6.7, .03))], black), twin=False)
put('battery', box((BX[0] + .3, LOW[1] + .1, BZ[0] + .16), (BX[1] - .5, 6.35, BZ[1] - .16), coal), [[rod((x, 6.3, 36.2), (x, 6.55, 36.2), .1, steel, 16), box((x - .2, 6.34, 36.0), (x + .2, 6.42, 36.4), c)] for x, c in ((-1.1, black), (.9, red))], twin=False)
put('battery_box_lid', loft('tool', [[(x, y, z) for x, z in round_off([(BX[0] + k, BZ[0] + k), (BX[1] - k, BZ[0] + k), (BX[1] - k, BZ[1] - k), (BX[0] + k, BZ[1] - k)], .2, 4)] for y, k in ((6.6, -.06), (7.15, -.06), (7.35, .1))], black), [box((x - .12, LOW[1] + .05, BZ[1] + .05), (x + .12, 7.2, BZ[1] + .11), frame_black) for x in (-.9,)], box((-1.02, 7.33, BZ[0] - .03), (-.78, 7.39, BZ[1] + .11), frame_black), twin=False)
put('battery_cables', tube('tool', [(-1.6, 6.4, 35.8), (-2.05, 6.1, 35.7), (-2.15, 5.3, 35.3), (-2.0, 4.85, 34.6), (-1.9, 4.65, 33.5), (-1.9, 4.9, 32.9), (-1.9, 5.76, 32.8)], .07, rubber, sides=10), tube('tool', [(-1.6, 6.4, 36.3), (-2.2, 6.0, 36.2), (-2.35, 5.2, 35.6), (-2.2, 4.85, 34.6), (-2.15, 4.65, 33.5), (-2.15, 4.9, 32.9), (-2.15, 5.76, 32.8)], .07, red, sides=10), twin=False)
put('trailer_plug', tube('tool', [(3.2, 5.76, 32.7), (3.2, 4.9, 32.85), (3.2, 4.62, 33.5), (3.4, 4.9, 35.0), (3.3, 4.95, 36.6), (2.4, 5.0, 38.0), (2.0, 5.15, 39.2), (1.6, 5.1, 40.1), (1.5, 5.1, 40.6)], .12, rubber, sides=12), rod((1.5, 5.1, 40.55), (1.42, 5.12, 41.15), .3, black, 24), rod((1.42, 5.12, 41.15), (1.4, 5.12, 41.25), .34, black, 24), twin=False)
put('breakaway_switch', box((-1.75, LOW[1] - .6, 39.62), (-1.35, LOW[1] + .1, 40.3), black), tube('tool', [(-1.5, 4.55, 40.3), (-1.2, 4.5, 40.9), (-.75, 4.75, 41.35), (-.2, 4.9, 41.3)], .035, zinc, sides=7), twin=False)

# ---- tanks under the floor: their volume is the published one, their shape and place is an estimate. The toilet stands right over the black one
tank = lambda z0, z1, y0=4.12: loft('tool', [[(x * (1 if y > 5 else .97), y, z) for x, z in round_off([(-6.9, z0), (6.9, z0), (6.9, z1), (-6.9, z1)], .4, 4)] for y in (y0, 5.0, RAIL[1] - .02)], poly)
put('tank_black', tank(-15.4, -11.4, 3.7), rod((1.15, RAIL[1] - .1, -13.6), (1.15, RAIL[1] + .5, -13.6), .45, black, 24), twin=False)
put('tank_gray', tank(-10.6, -6.1, 3.7), twin=False)
put('tank_fresh', tank(4.2, 8.5, 3.95), twin=False)
put('tank_straps', [[box((-7.19, y - .06, z - .2), (7.19, y, z + .2), zinc), [box((s * 7.15 - .04, y - .05, z - .2), (s * 7.15 + .04, RAIL[1] - .05, z + .2), zinc) for s in (-1, 1)]] for z, y in ((-14.4, 3.7), (-12.4, 3.7), (-9.5, 3.7), (-7.2, 3.7), (5.2, 3.95), (7.5, 3.95))], twin=False)
put('sewer_pipe', rod((8.5, 3.82, -14.6), (11.0, 3.72, -14.6), .42, black, 28), tube('tool', [(5.8, 4.15, -15.2), (5.8, 4.1, -16.7), (8.8, 3.95, -16.7), (8.8, 3.85, -14.4)], .4, black, sides=24), tube('tool', [(6.2, 4.2, -10.0), (8.8, 4.05, -10.0), (8.8, 3.85, -14.6)], .3, black, sides=24), twin=False)
put('sewer_cap', rod((10.95, 3.72, -14.6), (11.3, 3.71, -14.6), .55, black, 32), [box((11.0, 3.72 + s * .5 - .1, -14.7), (11.25, 3.72 + s * .5 + .1, -14.5), black) for s in (-1, 1)], twin=False)
put('dump_valve_black', box((8.3, 3.3, -15.75), (9.3, 4.5, -15.55), black), rod((9.2, 4.0, -15.65), (11.3, 4.05, -15.65), .05, zinc, 10), box((11.25, 3.95, -15.9), (11.4, 4.15, -15.4), black), twin=False)
put('dump_valve_gray', box((8.35, 3.35, -13.5), (9.25, 4.4, -13.3), black), rod((9.2, 3.9, -13.4), (11.3, 4.0, -13.4), .05, zinc, 10), box((11.25, 3.9, -13.65), (11.4, 4.1, -13.15), silver), twin=False)


# ---- jacks at the corners, folded up, and the bumper
def jack(z):
    """A scissor jack across the trailer, folded: a channel under the rail, two pairs of arms and the screw that lifts them."""
    a, b, y = 7.6, 11.3, 4.72
    mid = (a + b) / 2
    return [box((a, y - .08, z - .3), (b, y, z + .3), frame_black), box((mid - .55, y - .78, z - .45), (mid + .55, y - .7, z + .45), frame_black),
            [prism([(mid + s * .2, y - .1), (mid + s * .2, y - .28), (mid + s * 1.65, y - .48), (mid + s * 1.65, y - .32)], 'z', z + t * .24 - .03, z + t * .24 + .03, frame_black) for s in (-1, 1) for t in (-1, 1)],
            [prism([(mid + s * .2, y - .7), (mid + s * .2, y - .55), (mid + s * 1.65, y - .36), (mid + s * 1.65, y - .5)], 'z', z + t * .18 - .03, z + t * .18 + .03, frame_black) for s in (-1, 1) for t in (-1, 1)],
            rod((a - .1, y - .41, z), (b + .25, y - .41, z), .08, zinc, 12), tube('tool', [(b + .2, y - .41, z), (b + .42, y - .41, z)], .13, zinc, sides=6)]


put('stabilizer_rear', jack(-20.2))
put('stabilizer_front', jack(29.3))
BY = (4.1, 5.1)
bar = prism([(-11.9, BY[0]), (11.9, BY[0]), (11.9, BY[1]), (-11.9, BY[1])], 'z', REAR + .02, WALL_REAR - .42, frame_black)
put('bumper', bar, twin=False)
put('bumper_brackets', box((FX - .2, BY[0] + .1, WALL_REAR - .45), (FX + .2, BY[1], -20.9), frame_black))
put('bumper_caps', box((11.85, BY[0] - .04, REAR - .0), (12.05, BY[1] + .04, WALL_REAR - .38), black))

# ---- the spare tire on the bumper: the same tire, turned to the rear, on a black wheel
SX_, SY, SZ = 2.2, 8.0, REAR - 2.15                          # its middle, and its outside: read from photos, estimate


def spare(o, mats=None):
    """A copy of a left part of the wheel, turned so that its outside faces the rear."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    for v in c.data.vertices:
        x, y, z = v.co.x, v.co.z, -v.co.y
        v.co = at(SX_ + z, y - TIRE + SY, SZ + OUTER - x)
    if mats:
        for i in range(len(c.data.materials)):
            c.data.materials[i] = mats
    return c


put('spare_tire', spare(bpy.data.objects['tire']), twin=False)
put('spare_wheel', spare(bpy.data.objects['wheel'], frame_black), twin=False)
face_z = SZ + OUTER - (MID - .02)                            # where the wheel rests on its carrier
put('spare_carrier', box((SX_ - .45, 5.08, REAR - .1), (SX_ + .45, SY + .75, REAR + .03), frame_black), rod((SX_, SY, REAR), (SX_, SY, face_z), .42, frame_black, 32), box((SX_ - .85, SY - .5, face_z - .02), (SX_ + .85, SY + .5, face_z + .1), frame_black),
    [box((SX_ - .45, y, REAR - .1), (SX_ + .45, y + .1, WALL_REAR - .3), frame_black) for y in (5.08, 4.02)], box((SX_ - .45, 4.02, REAR - .1), (SX_ + .45, 5.15, REAR + .03), frame_black), box((SX_ - .45, 4.02, WALL_REAR - .44), (SX_ + .45, 5.15, WALL_REAR - .32), frame_black), twin=False)
put('spare_nuts', [[rod((SX_ + .5715 * math.cos(a), SY + .5715 * math.sin(a), face_z + .05), (SX_ + .5715 * math.cos(a), SY + .5715 * math.sin(a), face_z - .35), .0635, zinc, 12),
    tube('tool', [(SX_ + .5715 * math.cos(a), SY + .5715 * math.sin(a), face_z - .06), (SX_ + .5715 * math.cos(a), SY + .5715 * math.sin(a), face_z - .26)], .13, zinc, sides=6)] for a in np.radians((90, 234, 306))], twin=False)

left = [o.name for o in bpy.data.objects if o.name.startswith('tool')]
assert not left, left
for g in groups:
    finish(f'{OUT}/{g}.glb', groups[g])
if '--pictures' in sys.argv:
    m.picture(f'{OUT}/f_all.png', eye=(50, 34, 62), look=(0, 4, 10), size=(1300, 850))
    m.picture(f'{OUT}/f_tongue.png', eye=(-9, 15, 56), look=(0, 6, 37.5), size=(1300, 900))
    m.picture(f'{OUT}/f_axle.png', eye=(30, -3, -17), look=(8, 4, -2), size=(1300, 900))
    m.picture(f'{OUT}/f_wheel.png', eye=(24, 8, 8), look=(10, 3.5, 0), size=(900, 800))
