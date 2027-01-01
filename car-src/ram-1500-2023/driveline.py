"""Builds the driveline and the exhaust of the 2023 Ram 1500 (4x4, 5.7L, dual exhaust).
No scan yet: README.md says what is read off a drawing or a photo and what is an estimate.
Run from the repo's folder: python3 car-src/ram-1500-2023/driveline.py OUT_FOLDER [--pictures]
It writes driveline.glb and exhaust.glb, and with --pictures a few pictures of them."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
AXLE = -BASE                                                 # z of the rear axle

# ---- points
DIFF = V(1.9, 4.15, 0)                                       # middle of the front differential, left of the middle
CV = 3.0                                                     # x of the inner joints, the same on both sides
CASE_REAR = V(0, 5.5, -17.2)                                 # transfer case: its rear output is in the middle, the front one on the left
CASE_FRONT = V(2.35, 4.95, -15.0)
PINION = V(0, TIRE, AXLE + 2.0)                              # where the housing of the rear axle ends
EXH = V(-2.9, 4.6, -15.4)                                    # flange behind the transmission crossmember, on the right
MUFFLER = (-24.6, -30.4)                                     # z of its ends
SPLIT = V(-2.9, 4.6, -32.1)                                  # behind the muffler, where the pipe parts in two
CLAMP = V(-2.96, 5.2, -33.85)                                # where the right resonator's pipe is clamped on, ahead of the axle
TAIL = V(5.45, 4.95, -44.25)                                 # where a tailpipe is clamped on, the same on both sides
TIP = V(6.5, 4.84, -49.1)                                    # the end of a tailpipe, just below the chrome: PIPES in build.py


def yoke(p, d, r, turn, mat):
    """One half of a universal joint: two ears at `turn` degrees around the shaft. The joint's middle is p, d points to the shaft."""
    p, d = V(*p), V(*d) / np.linalg.norm(d)
    a = np.cross(d, V(0, 1, 0))
    a = a / np.linalg.norm(a)
    b = np.cross(a, d)
    e = a * math.cos(math.radians(turn)) + b * math.sin(math.radians(turn))
    f = np.cross(d, e)
    out = []
    arc = [f * r * .4 * math.cos(q) - d * r * .4 * math.sin(q) for q in np.radians(np.linspace(0, 180, 13))]
    ear = [f * r * .5 + d * r * 1.05, f * r * .47 + d * r * .5, *arc, -f * r * .47 + d * r * .5, -f * r * .5 + d * r * 1.05]
    for s in (-1, 1):
        out.append(loft('tool', [[tuple(p + s * e * (r * k) + q) for q in ear] for k in (.6, .94)], mat))
        out += [rod(p, p + s * e * r * .55, r * .2, steel, 20), rod(p + s * e * r * .5, p + s * e * r * .9, r * .27, steel, 24), rod(p + s * e * r * .92, p + s * e * r * .97, r * .29, steel, 24)]      # the cross, its cap and the ring that holds it
    out.append(tube('tool', [p + d * r * q for q in (.8, .9, 1.05, 1.25)], [r * .5, r * .82, r * .8, r * .55], mat, sides=32, bend=False))                          # joins both ears
    return out


def flange(p, d, r, thick, mat, corners=0):
    """A round flange, or one with four ears. p is on its face, d points into it."""
    p, d = V(*p), V(*d) / np.linalg.norm(d)
    if not corners:
        return [rod(p, p + d * thick, r, mat, 40)]
    a, b = V(1, 0, 0), np.cross(d, V(1, 0, 0))
    o = [p + (a * math.cos(q) + b * math.sin(q)) * r * (1.16 if i % 4 in (1, 2) else .72) for i, q in enumerate(np.radians(np.arange(16) * 22.5 + 11.25))]
    return [loft('tool', [[tuple(q) for q in o], [tuple(q + d * thick) for q in o]], mat)]


def ring(p, d, r, n, start_at=45):
    """n points on a circle around p, across d."""
    d = V(*d) / np.linalg.norm(d)
    a = V(1, 0, 0) - d * d[0]
    a = a / np.linalg.norm(a)
    b = np.cross(d, a)
    return [V(*p) + r * (a * math.cos(q) + b * math.sin(q)) for q in np.radians(start_at + np.arange(n) * 360 / n)]


def fin(p, d, out, line, h, w, mat):
    """A thin rib that stands on a round casting. The casting's middle line starts at p and points along d, out is the rib's direction. line: how far along, and the casting's radius there."""
    p, d, out = V(*p), V(*d), V(*out)
    n = np.cross(d, out)
    n = n / np.linalg.norm(n) * w / 2
    edge = [p + d * s + out * (r - .04) for s, r in line] + [p + d * s + out * (r + h) for s, r in reversed(line)]
    return loft('tool', [[tuple(q + n * k) for q in edge] for k in (-1, 1)], mat)


# ---- front axle
start('driveline')
x, y, z = DIFF
housing = [tube('tool', [(x + t, y, z) for t in (-.95, -.6, -.3, .3, .62, .9)], [.55, .98, 1.1, 1.1, .85, .5], cast, sides=40, bend=False),
           rod((x + .85, y, 0), (CV - .02, y, 0), .36, cast, 28),
           tube('tool', [(x, y, t) for t in (-.6, -1.2, -1.75, -1.95)], [.85, .6, .46, .4], cast, sides=28, bend=False),
           rod((x + .1, y, .9), (x + .1, y, 1.17), .8, cast, 32),
           loft('tool', [[(u, y - .04 + v * k, w * k) for w, v in round_off([(-.56, -.47), (.56, -.47), (.56, .46), (-.56, .46)], .14, 4)] for u, k in ((x - 2.1, .8), (x - 1.7, .95), (x - .85, 1))], cast),      # the box of the disconnect
           prism(round_off([(-.62, y - .57), (.62, y - .57), (.62, y + .48), (-.62, y + .48)], .16, 4), 'x', x - 1.16, x - 1.06, cast)]                                                                         # and the edge where it is bolted together
SNOUT, BELLY = [(.62, .85), (1.2, .6), (1.75, .46), (1.9, .42)], [(-.9, .63), (-.6, .98), (-.3, 1.1), (.3, 1.1), (.62, .85), (.86, .54)]
housing += [fin((x, y, 0), (0, 0, -1), (math.cos(q), math.sin(q), 0), SNOUT, .07, .06, cast) for q in np.radians(np.arange(180, 361, 30))]      # ribs along the housing, and across it
housing += [rod((x, y, -u - .03), (x, y, -u + .03), np.interp(u, *zip(*SNOUT)) + .06, cast, 36) for u in (1.0, 1.38)]
housing += [fin((x, y, 0), (1, 0, 0), (0, math.sin(q), math.cos(q)), BELLY, .07, .06, cast) for q in np.radians((-160, -135, -110, -85, -60, -35))]
housing += [fin((x - 1.15, y - .04, 0), (1, 0, 0), (0, math.sin(q), math.cos(q)), [(0, .56 if abs(math.sin(q)) < .5 else .47), (.4, .8)], .03, .05, cast) for q in np.radians((-110, -90, -70, 180, 165))]
housing += [sweep([(1.02, x + t - .04), (1.2, x + t - .04), (1.2, x + t + .04), (1.02, x + t + .04)], y, 0, -120, 120, cast, 24) for t in (-.25, .25)]   # ribs
LUGS = ((-.5, 5.5), (.15, 5.62))                              # z and y of the two lugs that are bolted to the left engine mount
housing += [prism([(x - .1, y + .85), (x + .75, y + .6), (3.15, 5.2), (3.15, h + .2), (3.0, h + .2), (2.6, 5.35)], 'z', q - .07, q + .07, cast) for q, h in LUGS]
housing += [prism([(q - .2, 5.2), (q + .2, 5.2), (q + .2, h + .2), (q - .2, h + .2)], 'x', 3.0, 3.15, cast) for q, h in LUGS]
put('front_axle_housing', housing, twin=False)
put('front_axle_tube', rod((-CV + .02, y, 0), (x - 2.1, y, 0), .3, cast, 28), rod((x - 2.25, y, 0), (x - 2.08, y, 0), .47, cast, 32), rod((-CV + .02, y, 0), (-CV + .3, y, 0), .42, cast, 28),
    [rod((u - .025, y, 0), (u + .025, y, 0), .36, cast, 28) for u in np.arange(x - 2.45, x - 3.3, -.2)], [fin((x - 2.2, y, 0), (-1, 0, 0), (0, math.sin(q), math.cos(q)), [(0, .3), (1.05, .3)], .055, .05, cast) for q in np.radians(np.arange(0, 360, 45))],
    prism([(-2.4, y + .2), (-3.0, y + .3), (-3.95, 5.2), (-4.0, 5.5), (-3.2, 5.5), (-2.85, 5.1)], 'z', -.86, -.72, cast), box((-2.95, y - .1, -.8), (-2.45, y + .35, 0), cast), twin=False)
c = V(x - 1.48, y - .04, .55)                                # on the front of its box
put('front_axle_disconnect', box(c + V(-.58, -.46, 0), c + V(.58, .46, .16), cast), rod(c + V(-1.5, 0, .4), c + V(.4, 0, .4), .24, dark, 24), box(c + V(-.4, -.3, .14), c + V(.4, .3, .4), cast), twin=False)
put('front_axle_disconnect_bolts', [bolt(c + V(p * .48, q * .38, .16), (0, 0, 1), .06, .35) for p in (-1, 1) for q in (-1, 1)], twin=False)
put('front_axle_drain_plug', bolt((x + .1, y - .62, 1.17), (0, 0, 1), .1, .25, steel), twin=False)
put('front_axle_fill_plug', bolt((x + .62, y - .1, 1.17), (0, 0, 1), .1, .25, steel), twin=False)
put('front_axle_mount_bolts', [bolt((3.0, h, q), (-1, 0, 0), .1, .5) for q, h in LUGS], twin=False)
put('engine_mount', box((3.15, 5.3, -.72), (3.95, 5.85, .35), rubber), box((3.2, 5.24, -.6), (4.25, 5.32, .3), frame_black), box((3.15, 5.83, -.6), (3.95, 5.92, .3), frame_black), [rod((x, y - .035, -.824), (x, y + .035, .454), .13, steel, 24) for x, y in ((3.35, 5.78), (3.75, 5.84))])
P1 = V(x, y, -2.0)
put('front_axle_flange', flange(P1 + V(0, 0, .02), (0, 0, -1), .52, .12, steel, 4), rod(P1 + V(0, 0, .15), P1, .3, steel), twin=False)

# ---- halfshafts, the same on both sides
hub = HUB[0]
put('front_halfshaft', tube('tool', [(t, y - (t - CV) * .016, 0) for t in (CV, CV + .08, CV + .75, CV + .85)], [.38, .45, .45, .38], steel, sides=36, bend=False),
    tube('tool', [(CV + .8 + i * .075, y - .013, 0) for i in range(12)], [(.43 if i % 2 else .35) - i * .017 for i in range(12)], rubber, sides=32, bend=False),
    rod((CV + .7, y - .01, 0), (6.9, TIRE + .02, 0), .14, steel),
    tube('tool', [(6.6 + i * .05, TIRE + .01, 0) for i in range(10)], [(.22 if i % 2 else .16) + i * .026 for i in range(10)], rubber, sides=32, bend=False))
put('front_halfshaft_outer', tube('tool', [(t, TIRE, 0) for t in (7.05, 7.12, 7.45, 7.68, 7.76)], [.42, .48, .5, .42, .29], steel, sides=36, bend=False), rod((7.7, TIRE, 0), (hub + .355, TIRE, 0), .285, steel, 28))   # turns with the wheel
put('front_hub_nut', tube('tool', [(hub + .125, TIRE, 0), (hub + .16, TIRE, 0)], .43, zinc, sides=32), tube('tool', [(hub + .125, TIRE, 0), (hub + .34, TIRE, 0)], .38, zinc, sides=6))

# ---- front driveshaft
a, b = P1 + V(0, 0, -.72), CASE_FRONT + V(0, 0, 1.25)
d = (b - a) / np.linalg.norm(b - a)
put('front_driveshaft', flange(P1 - V(0, 0, .11), (0, 0, -1), .52, .12, frame_black, 4), yoke(a, (0, 0, 1), .46, 0, frame_black), rod(P1 - V(0, 0, .2), P1 - V(0, 0, .35), .3, frame_black),
    yoke(a, d, .46, 90, frame_black), tube('tool', [a + d * .42, a + d * .7, a + d * .85, b - d * 1.1, b - d * .9, b - d * .3], [.3, .33, .37, .37, .3, .26], frame_black, sides=32, bend=False),
    rod(b - d * .4, b + d * .1, .4, frame_black, 32), rod(b, CASE_FRONT + V(0, 0, .2), .24, steel), twin=False)
put('front_driveshaft_bolts', [bolt(p, (0, 0, -1), .08, .3) for p in ring(P1 - V(0, 0, .23), (0, 0, 1), .48, 4)], twin=False)

# ---- transfer case, and the mount under the end of the transmission
r0, r1, f, g = 1.02, .72, CASE_FRONT, CASE_REAR
outline = []
v = V(f[0] - g[0], f[1] - g[1])
lean, tip = math.degrees(math.atan2(v[1], v[0])), math.degrees(math.acos((r0 - r1) / np.linalg.norm(v)))
outline += [(f[0] + r1 * math.cos(q), f[1] + r1 * math.sin(q)) for q in np.radians(np.linspace(lean - tip, lean + tip, 14))]
outline += [(g[0] + r0 * math.cos(q), g[1] + r0 * math.sin(q)) for q in np.radians(np.linspace(lean + tip, lean + 360 - tip, 26))]
mid = np.mean(outline, axis=0)
grow = lambda k: [tuple(mid + (np.array(p) - mid) * k) for p in outline]
case = [prism(outline, 'z', -16.9, f[2], cast), prism(grow(1.05), 'z', -16.05, -15.9, cast), prism(grow(.88), 'z', -17.15, -16.8, cast),
        rod((0, g[1], f[2] - .1), (0, g[1], f[2] + .75), .95, cast, 40), rod(f - V(0, 0, .1), f + V(0, 0, .5), .42, cast, 32),
        tube('tool', [(0, g[1], t) for t in (-17.0, -17.6, -18.6, -19.3)], [.85, .68, .46, .42], cast, sides=36, bend=False)]
case.append(prism([(-16.95, g[1] + .3), (-16.95, g[1] + .95), (-18.9, g[1] + .44), (-18.9, g[1] + .3)], 'x', -.05, .05, cast))
M = V(1.2, 6.64, 0)                                          # the shift motor, above the front output
ear = prism([(.68, 5.85), (1.72, 5.85), (1.72, 7.0), (.68, 7.0)], 'z', -16.95, -16.6, cast)
cut(ear, rod(M + V(0, 0, -17.2), M + V(0, 0, -16.4), .29, dark, 28))
case += [ear, box((.8, 6.0, -15.3), (1.6, 6.34, -15.05), cast)]
put('transfer_case', case, twin=False)
s = M + V(0, 0, -16.95)
put('transfer_case_shift_motor', rod(s - V(0, 0, .1), s + V(0, 0, 1.6), .27, dark, 28), box(s + V(-.5, -.75, -.4), s + V(.5, .34, 0), cast), rod(s + V(0, -.2, -.6), s + V(0, -.2, -.38), .36, cast, 32),
    box(s + V(-.36, -.55, 1.6), s + V(.36, .1, 1.65), steel), twin=False)
put('transfer_case_shift_motor_bolts', [bolt(s + V(q, w, -.4), (0, 0, -1), .05, .6) for q, w in ((-.4, -.64), (.4, -.64), (.4, .25))] + bolt(s + V(-.25, -.42, 1.6), (0, 0, -1), .05, .25), twin=False)
put('transfer_case_fill_plug', bolt((1.35, 5.45, -17.15), (0, 0, -1), .1, .25, steel), twin=False)
put('transfer_case_drain_plug', bolt((2.15, 4.55, -17.15), (0, 0, -1), .1, .25, steel), twin=False)
put('transmission_mount', box((-.75, 4.02, -14.55), (.75, 4.25, -13.9), frame_black), box((-.55, 4.24, -14.5), (.55, 4.5, -13.95), rubber), box((-.6, 4.4, -14.18), (.6, 4.62, -13.95), cast), prism([(-1.0, -14.98), (-.72, -14.98), (-.64, -14.18), (.64, -14.18), (.72, -14.98), (1.0, -14.98), (1.02, -13.85), (1.55, -13.5), (1.55, -13.2), (1.25, -13.2), (.9, -13.6), (.88, -13.96), (-.88, -13.96), (-.9, -13.6), (-1.25, -13.2), (-1.55, -13.2), (-1.55, -13.5), (-1.02, -13.85)], 'y', 4.6, 4.72, cast), twin=False)

# ---- rear driveshaft and the rear axle's cover
a, b = CASE_REAR + V(0, 0, -3.25), PINION + V(0, 0, 1.0)
d = (b - a) / np.linalg.norm(b - a)
put('rear_driveshaft', rod(CASE_REAR - V(0, 0, 1.9), a + V(0, 0, .3), .27, steel, 28), rod(a + V(0, 0, .55), a + V(0, 0, .35), .36, frame_black, 28), yoke(a, (0, 0, 1), .52, 0, frame_black), yoke(a, d, .52, 90, frame_black),
    tube('tool', [a + d * .48, a + d * .75, a + d * .95, b - d * .95, b - d * .75, b - d * .48], [.36, .4, .5, .5, .4, .36], cast, sides=36, bend=False),
    yoke(b, -d, .52, 90, frame_black), yoke(b, (0, 0, -1), .52, 0, frame_black), rod(b - V(0, 0, .5), b - V(0, 0, .73), .34, frame_black), flange(PINION + V(0, 0, .15), (0, 0, 1), .68, .13, frame_black), twin=False)
put('rear_driveshaft_bolts', [bolt(p, (0, 0, 1), .08, .3) for p in ring(PINION + V(0, 0, .28), (0, 0, 1), .53, 4)], twin=False)
put('rear_pinion_flange', flange(PINION + V(0, 0, .02), (0, 0, 1), .68, .12, steel), rod(PINION - V(0, 0, .15), PINION + V(0, 0, .1), .33, steel, 28), twin=False)
R, zc = 1.16, AXLE - .725                                    # the same corner as COVER_R in chassis.py
eight = lambda r, k=1: [(q * k, w) for q, w in ((r * math.cos(t), TIRE + r * math.sin(t)) for t in np.radians(np.arange(22.5, 360, 45)))]
bulge = [[(q, w, z) for q, w in eight(r)] for r, z in ((.86, zc - .03), (.8, zc - .16), (.6, zc - .27), (.4, zc - .3))]
put('rear_axle_cover', prism(eight(R), 'z', zc - .05, zc, frame_black), loft('tool', bulge, frame_black), prism([(q * .62 + .16, w) for q, w in eight(.8)], 'z', zc - .38, zc - .1, frame_black), twin=False)
put('rear_axle_cover_bolts', [bolt((.985 * math.cos(q), TIRE + .985 * math.sin(q), zc - .05), (0, 0, -1), .055, .3) for q in np.radians(np.arange(15, 360, 30))], twin=False)
for name, p, out in (('fill', V(-.98, TIRE + .1, AXLE + .3), V(-.9, .1, .45)), ('drain', V(-.5, TIRE - .84, AXLE + .3), V(-.4, -.7, .6))):
    out = out / np.linalg.norm(out)
    put(f'rear_axle_{name}_plug', bolt(p + out * .08, out, .1, .3, steel), rod(p - out * .2, p + out * .08, .17, frame_black), twin=False)

# ---- exhaust. The left bank's pipe crosses behind the transmission's pan and joins the right one
start('exhaust')
RP = .3                                                      # radius of the pipe


def ears(p, d, r, reach, thick, mat):
    """A flange with a bolt at each end of its longer side, which is along `reach`."""
    p, d, e = V(*p), V(*d) / np.linalg.norm(d), V(*reach)
    e = e - d * e.dot(d)
    w = np.linalg.norm(e)
    e, u = e / w, np.cross(d, e / w)
    o = []
    for s in (1, -1):
        o += [p + s * e * (w + .13 * math.cos(q)) + s * u * .13 * math.sin(q) for q in np.radians((-60, -30, 0, 30, 60))]
        o += [p + s * u * r + s * e * k for k in (r * .5, 0, -r * .5)]
    return loft('tool', [[tuple(q - d * thick / 2) for q in o], [tuple(q + d * thick / 2) for q in o]], mat)


def on_round(p, d, r, a0, a1, s0, s1, thick, mat, up=(0, 1, 0)):
    """A plate that lies on a round can. The can starts at p and points along d. a0, a1: degrees around it, 0 is up. s0, s1: along it."""
    p, d = V(*p), V(*d) / np.linalg.norm(d)
    u = V(*up) - d * d.dot(V(*up))
    u = u / np.linalg.norm(u)
    w = np.cross(d, u)
    rings = []
    for a in np.radians(np.linspace(a0, a1, max(3, int(abs(a1 - a0) / 9)))):
        n = u * math.cos(a) + w * math.sin(a)
        rings.append([tuple(p + d * s + n * q) for s, q in ((s0, r - .02), (s1, r - .02), (s1, r + thick), (s0, r + thick))])
    return loft('tool', rings, mat)


shield = m.material('exhaust_shield', (.33, .27, .19), .6, .5)
conv, bolts = [], []
for s in (1, -1):
    M = V(s, 1, 1)
    p0, a, b = V(2.85, 6.0, -3.3), V(3.3, 4.4, -5.0), V(3.6, 4.12, -8.5)
    d = (b - a) / np.linalg.norm(b - a)
    n = V(.1, -.9, -.45)
    conv += [ears(p0 * M, n * M, .4, V(.42, 0, .25) * M, .12, rust), tube('tool', [p * M for p in (p0, V(2.9, 5.6, -3.5), V(3.05, 5.0, -4.05), a - d * .35, a)], [.27, .27, .27, .27, .3], rust),
             tube('tool', [(a + d * q) * M for q in (-.12, 0, .08, .16, .26, .38, 1.0)] + [(b + d * q) * M for q in (-1.95, -1.9, -.62, -.56, -.08, 0, .06, .12)],     # the can with its round front and the cone behind
                  [.32, .34, .44, .5, .535, .55, .55, .55, .565, .565, .55, .36, .34, .35, .32], rust, sides=44, bend=False),
             tube('tool', [(a + d * q) * M for q in (.95, .955, 1.0, 1.04, 1.1, 1.14, 1.5, 1.54, 1.6, 1.64, 1.7, 1.705)], [.54, .575, .575, .592, .592, .575, .575, .592, .592, .575, .585, .54], shield, sides=44, bend=False),        # a sleeve with two beads around the middle
             on_round(a * M, d * M, .57, *((150, 185) if s > 0 else (175, 210)), 1.18, 1.46, .035, rust)]
    bolts += [bolt((p0 + V(.42, 0, .25) * t + n * .06) * M, n * M, .07, .35) for t in (-.9, .9)]
right = [V(-3.6, 4.12, -8.5), V(-3.6, 4.1, -8.9), V(-3.45, 4.2, -9.7), V(-3.1, 4.4, -11.2), V(-2.9, 4.55, -12.6), V(-2.9, 4.6, -13.8), EXH + V(0, 0, .04)]
cross = [V(3.6, 4.12, -8.5), V(3.6, 4.05, -9.1), V(3.42, 3.92, -10.0), V(2.8, 3.8, -10.65), V(1.8, 3.78, -10.8), V(-1.2, 3.8, -10.85), V(-2.1, 3.95, -11.05), V(-2.7, 4.25, -11.6), V(-2.9, 4.5, -12.4)]
put('exhaust_converters', conv, tube('tool', right, RP, rust, sides=28), tube('tool', cross, RP * .97, rust, sides=28), ears(EXH + V(0, 0, .06), (0, 0, 1), .4, (.46, .2, 0), .12, rust), twin=False)
put('exhaust_manifold_bolts', bolts, twin=False)
END = V(EXH[0], EXH[1], -21.8)
put('exhaust_pipe', rod(EXH, END + V(0, 0, .0), RP, rust, 32), ears(EXH - V(0, 0, .06), (0, 0, 1), .4, (.46, .2, 0), .11, rust), ears(END + V(0, 0, .06), (0, 0, 1), .4, (.46, .2, 0), .11, rust), twin=False)
put('exhaust_pipe_nuts', [nut(EXH + V(t * .46, t * .2, -.115), (0, 0, -1), .07) for t in (-1, 1)], twin=False)
put('exhaust_muffler_bolts', [through(END + V(t * .46, t * .2, 0), .12, (0, 0, -1), .07) for t in (-1, 1)], twin=False)
z0, z1 = MUFFLER
oval = lambda k, z: [(EXH[0] + .95 * k * math.cos(q), 4.42 + .56 * k * math.sin(q), z) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
res = [V(3.95, 5.18, -41.5), V(5.05, 4.95, -43.3)]          # ends of the left resonator
RIGHT = V(-1, 1, 1)
along = (res[1] - res[0]) / np.linalg.norm(res[1] - res[0])
OVER = [V(3.0, 5.93, -37.0), V(3.0, 5.92, -37.8), V(3.0, 5.84, -38.6), V(3.02, 5.74, -39.3), V(3.25, 5.5, -40.4), res[0] - along * .3, res[0]]   # over the axle and the track bar
HOOKS = [V(-3.75, 5.38, -31.3), V(-2.05, 5.38, -31.3)]                                                    # rubbers behind the muffler, under a crossmember
HOOK_F = V(-3.95, 4.6, -22.6)
HOOK_R = V(4.62, 5.6, -42.55)


def resonator(side):
    """A resonator with its hook and the short pipe behind it. side: 1, 1, 1 on the left."""
    return [tube('tool', [p * side for p in (res[0] - along * .08, res[0], res[1], res[1] + along * .08)], [.32, .46, .46, .32], rust, sides=36, bend=False),
            tube('tool', [p * side for p in (res[1] - along * .1, res[1] + along * .3, TAIL)], RP * .9, rust, sides=28),
            tube('tool', [p * side for p in (res[1] - along * .3 + V(-.05, .35, 0), V(4.7, 5.5, -42.9), HOOK_R + V(0, -.11, -.25), HOOK_R + V(0, -.11, .25))], .055, steel)]


def hanger(p):
    """A rubber block with a pin of the frame's side in one hole and a hook of the pipe's in the other."""
    return box(V(*p) - V(.16, .22, .13), V(*p) + V(.16, .22, .13), rubber)


put('exhaust_muffler', rod(END - V(0, 0, .02), (EXH[0], 4.55, z0 - .1), RP, rust, 32), ears(END - V(0, 0, .06), (0, 0, 1), .4, (.46, .2, 0), .12, rust),
    loft('tool', [oval(k, z) for k, z in ((.45, z0 + .12), (.92, z0), (1, z0 - .12), (1, z1 + .12), (.92, z1), (.45, z1 - .1))], rust), tube('tool', [V(EXH[0], 4.5, z1 + .3), V(-2.9, 4.5, -31.2), SPLIT, V(-2.93, 4.85, -33.0), CLAMP], RP * .95, rust, sides=28),
    tube('tool', [SPLIT + V(0, -.04, .4), SPLIT, V(-2.3, 4.95, -32.75), V(-1.2, 5.38, -33.35), V(0, 5.6, -33.8), V(1.2, 5.66, -34.3), V(2.3, 5.68, -35.0), V(2.9, 5.8, -36.0)] + OVER, RP * .92, rust, sides=28), resonator(V(1, 1, 1)),
    [tube('tool', [(EXH[0] + t * .55, 4.5, z1 + .05), (EXH[0] + t * .8, 4.7, z1 - .35), (h[0], h[1] - .11, h[2] + .5), (h[0], h[1] - .11, h[2] - .22)], .055, steel) for h, t in zip(HOOKS, (-1, 1))],
    tube('tool', [(EXH[0] - .28, 4.6, -23.3), (EXH[0] - .55, 4.6, -23.25), (HOOK_F[0] + .4, 4.5, -22.75), (HOOK_F[0] - .02, 4.5, -22.85), (HOOK_F[0] - .02, 4.5, -22.35)], .055, steel), twin=False)
put('exhaust_isolator_front', hanger(HOOK_F), tube('tool', [HOOK_F + V(0, .1, .2), HOOK_F + V(0, .1, -.2), HOOK_F + V(-.3, .1, -.3), (-4.75, 4.7, -22.9)], .05, steel), twin=False)
put('exhaust_isolators_muffler', [[hanger(h), tube('tool', [h + V(0, .1, .22), h + V(0, .1, -.2), h + V(0, .25, -.27), (h[0], 5.75, h[2] - .1)], .05, steel)] for h in HOOKS], twin=False)
d = V(-.03, .4, -1.45) / np.linalg.norm(V(-.03, .4, -1.45))
put('exhaust_resonator', tube('tool', [CLAMP - d * .05, CLAMP + d * .5, V(-3.0, 5.72, -35.8)] + [p * RIGHT for p in OVER], [RP] + [RP * .92] * (len(OVER) + 2), rust, sides=28), resonator(RIGHT), twin=False)
put('exhaust_isolator_resonator', hanger(HOOK_R), tube('tool', [HOOK_R + V(0, .1, .22), HOOK_R + V(0, .1, -.2), (HOOK_R[0], 5.98, HOOK_R[2] - .1)], .05, steel))


def clamp(name, p, d, side, twin):
    """A band around the pipe at p, along d, with its bolt across the lugs on one side. The nut points to `side`."""
    out = V(0, -d[2], d[1])                                  # up, across the pipe
    lug = p + out * .4
    put(name, rod(p + d * .09, p - d * .09, RP * 1.12, zinc, 36), box(lug - V(.1, .1, .08), lug + V(.1, .1, .08), zinc), twin=twin)
    put(name + '_nut', nut(lug + V(side * .1, 0, 0), (side, 0, 0), .06), rod(lug - V(side * .18, 0, 0), lug + V(side * .1, 0, 0), .04, zinc), twin=twin)


clamp('exhaust_clamp', CLAMP, d, -1, False)
clamp('exhaust_tailpipe_clamp', TAIL + V(0, 0, .02), V(0, 0, -1), 1, True)
tip = tube('tool', [TIP + V(0, 0, t) for t in (1.75, 1.6, 1.25, .95, 0)], [RP * .95, RP * 1.02, .42, .56, .6], chrome, sides=40, bend=False)
cut(tip, rod(TIP + V(0, 0, 1.0), TIP - V(0, 0, .1), .52, dark, 40))
put('exhaust_tailpipe', tube('tool', [TAIL + V(0, 0, .1), TAIL - V(0, 0, .3), V(5.65, 4.95, -45.4), V(6.2, 4.9, -46.4), TIP + V(0, 0, 1.9), TIP + V(0, 0, 1.6)], RP, rust, sides=28), tip)
# heat shields: thin plates between the exhaust and the floor
# x, z and the height of the floor above each fastener
FRONT = [(-2.75, -4.75, 5.95), (-3.85, -4.75, 5.95), (-4.05, -7.4, 5.3), (-3.8, -9.6, 5.3), (-3.45, -13.9, 5.3)]
MIDDLE = [(-3.5, -16.0, 5.3), (-3.4, -18.2, 5.3), (-2.6, -20.6, 5.3), (-3.3, -22.4, 5.3), (-2.3, -26.4, 5.3), (-3.5, -26.4, 5.3)]


def plate(path, w, y):
    """A pressed plate with turned-down edges, along the truck. path: (x, z) of its middle."""
    return loft('tool', [[(x + w * p, y + q, z) for p, q in ((-1, -.16), (-.8, 0), (.8, 0), (1, -.16), (1, -.12), (.8, .04), (-.8, .04), (-1, -.12))] for x, z in path], steel)


put('exhaust_shield_front', plate([(-3.3, -4.6), (-3.45, -6.5), (-3.5, -8.6), (-3.2, -10.6), (-2.95, -12.6), (-2.9, -14.4)], .8, 5.12), [rod((q, 5.13, z), (q, h, z), .1, steel) for q, z, h in FRONT], twin=False)
put('exhaust_shield_front_nuts', [bolt((q, 5.12, z), (0, -1, 0), .05, h - 5.02) for q, z, h in FRONT], twin=False)
put('exhaust_shield_middle', plate([(-2.9, -14.7), (-2.9, -28.9)], .95, 5.14), [rod((q, 5.15, z), (q, h, z), .1, steel) for q, z, h in MIDDLE], twin=False)
put('exhaust_shield_middle_bolts', [bolt((q, 5.14, z), (0, -1, 0), .05, h - 5.04) for q, z, h in MIDDLE], twin=False)
line = [(4.13 * math.sin(a), -43.9 + 4.13 * math.cos(a)) for a in np.radians((1.7, 11, 20, 29, 38, 47, 56, 65, 74, 83, 91))]     # around the spare tire
curve = [np.array(q, float) for q in line]
for _ in range(3):                                           # rounds the corners of the line
    curve = [curve[0]] + [q for a, b in zip(curve, curve[1:]) for q in (a * .75 + b * .25, a * .25 + b * .75)] + [curve[-1]]
edge = [np.array((b[1] - a[1], a[0] - b[0])) / np.hypot(*(b - a)) for a, b in zip([curve[0]] + curve[:-2] + [curve[-2]], curve[1:2] + curve[2:] + [curve[-1]])]
wave = [(4.72, .06), (4.76, 0), (5.02, 0), (5.07, .035), (5.12, 0), (5.45, 0), (5.5, .035), (5.55, 0), (5.84, 0), (5.88, .06)]      # turned edges and two beads
put('exhaust_shield_rear', loft('tool', [[(q[0] + n[0] * o, h, q[1] + n[1] * o) for h, o in wave] + [(q[0] + n[0] * (o + .03), h, q[1] + n[1] * (o + .03)) for h, o in reversed(wave)] for q, n in zip(curve, edge)], steel),
    prism([(.12, 5.7), (.42, 5.7), (.42, 6.3), (.12, 6.3)], 'z', -39.8, -39.76, steel), box((.12, 6.26, -40.45), (.42, 6.3, -39.76), steel),
    [prism([(q, z), (4.6, z), (4.6, z + .3), (q, z + .3)], 'y', 5.8, 5.85, steel) for q, z in ((4.06, -43.35), (4.1, -44.05))])
put('exhaust_shield_rear_bolt_center', bolt((.27, 6.26, -40.25), (0, -1, 0), .055, .25))
put('exhaust_shield_rear_bolts', [bolt((4.45, 5.8, z), (0, -1, 0), .055, .25) for z in (-43.2, -43.9)])

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
if '--pictures' in sys.argv:
    for name, view, target in (('front', (12, 9, 12), (0, 4.4, -1)), ('front_under', (9, -6, -13), (.4, 4.5, -5)), ('case', (10, 1, -27), (0, 5, -16)), ('rear', (-13, 8, AXLE - 14), (-2, 4.8, AXLE)), ('top', (22, 30, -4), (0, 4, -20)), ('all', (-24, -5, -10), (-1, 4.5, -22))):
        m.picture(f'{OUT}/driveline_{name}.png', eye=view, look=target)
