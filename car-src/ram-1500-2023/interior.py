"""Builds the inside of the cab of the 2023 Ram 1500 Big Horn crew cab: dash, seats, 48 V battery and trim.
No scan yet: README.md says what is read off a drawing and what is an estimate. The seats are the split bench with the fold-down middle.
Run from the repo's folder: python3 car-src/ram-1500-2023/interior.py OUT_FOLDER
It writes dash.glb, seats.glb, cabin.glb and cab_trim.glb."""
import functools

import shapes
from shapes import *  # noqa: F403

cut = functools.partial(shapes.cut, first='MANIFOLD')
OUT = sys.argv[1]
FLOOR = 6.55                                                 # the same as in build.py, and its tunnel
soft = m.material('dash', (.03, .03, .033), 0, .75)
hard = m.material('dash_lower', (.055, .055, .06), 0, .7)
piano = m.material('dash_gloss', (.012, .012, .014), 0, .15)
silver = m.material('dash_silver', (.55, .56, .58), .7, .35)
cloth = m.material('seat_cloth', (.075, .075, .082), 0, .95)
insert = m.material('seat_insert', (.13, .13, .14), 0, .95)
carpet = m.material('carpet', (.035, .035, .037), 0, 1)
grey = m.material('headliner', (.52, .51, .49), 0, .95)
screen = m.material('screen', (.01, .014, .02), .1, .08)
white = m.material('marks', (.8, .82, .85), 0, .5)
belt = m.material('belt_web', (.05, .05, .055), 0, .8)
orange = m.material('high_voltage', (.8, .25, .02), 0, .5)
blue = m.material('marks_blue', (.05, .3, .75), 0, .4)
alone = lambda name, *a: put(name, *a, twin=False)
unit = lambda d: V(*d) / np.linalg.norm(V(*d))
E = (0, 0, -1)                                               # toward the rear, to the driver


def slab(outline, z, thick, mat, tilt=0.0, y0=None):
    """An outline (x, y) as a plate that faces the driver at z and leans forward by `tilt` for each unit up from y0."""
    y0 = outline[0][1] if y0 is None else y0
    lean = lambda y: (y - y0) * tilt
    return loft('tool', [[(x, y, z + d + lean(y)) for x, y in outline] for d in (0, thick)], mat)


def rect(x0, x1, y0, y1, r=.1):
    return round_off([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)


def ringed(r0, r1, p, d, depth, mat, n=40):
    """A flat ring around a point, facing d."""
    p, d = V(*p), unit(d)
    s = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1)))
    c = np.cross(d, s)
    circle_ = lambda r, k: [tuple(p + d * k + r * (s * math.cos(a) + c * math.sin(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    R = [circle_(r0, 0), circle_(r0, depth), circle_(r1, depth), circle_(r1, 0)]
    faces = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 4) * n + (j + 1) % n, ((i + 1) % 4) * n + j) for i in range(4) for j in range(n)]
    return m.add('tool', [at(*q) for r in R for q in r], faces, mat)


def knob(p, d, r, depth, mat=piano, rim=silver):
    p, d = V(*p), unit(d)
    return [rod(p, p + d * depth, r, mat, 36), ringed(r * .97, r * 1.06, p + d * depth * .75, d, depth * .3, rim), rod(p + d * depth, p + d * (depth + .012), r * .1, white, 8)]


def pillow(sections, across, front, mat, n=44):
    """A cushion: (point on its middle line, half width, half thickness, how much the sides stand up) from one end to the other."""
    a, f, rings = unit(across), unit(front), []
    for p, w, h, side in sections:
        r = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            u, v = math.copysign(abs(c) ** .45, c), math.copysign(abs(s) ** .55, s)
            r.append(tuple(V(*p) + a * w * u + f * (h * v + (side * abs(u) ** 4 if s > 0 else 0))))
        rings.append(r)
    return loft('tool', rings, mat)


def web(path, w=.24, flat=.012, across=(1, 0, 0)):
    """Belt webbing along a path."""
    out = []
    for p, q in zip(path, path[1:]):
        d = V(*q) - V(*p)
        out.append(brick(V(*p) - unit(d) * .01, d, np.cross(unit(d), unit(across)), w, flat * 2, np.linalg.norm(d) + .02, belt))
    return out


# ================ dash
start('dash')
LINE = [(-5.75, 13.55), (-7.4, 13.72), (-8.5, 13.55), (-8.95, 13.2), (-8.8, 12.6), (-8.45, 12.1), (-8.75, 11.7), (-8.85, 11.2), (-8.5, 10.4), (-8.15, 9.5), (-7.75, 9.2), (-7.1, 9.15), (-5.9, 9.9), (-5.5, 11.5)]


def pad_ring(x, d=0):
    """The dash seen from the side at x. Its ends step back, and it has a hood over the instruments."""
    back = max(0, abs(x) - 6.2) ** 2 * .1
    hood = max(0, 1 - (abs(x - 4.2) / 2.35) ** 4)
    r = []
    for z, y in inset(LINE, d) if d else LINE:
        k = 1 if z < -7 else 0
        top = max(0, min(1, (y - 12.9) / .5))
        r.append((x, y + hood * .38 * top * k, z + back * k - hood * .55 * top * k))
    return r


X = np.concatenate([np.linspace(-8.12, -6, 6), np.linspace(-5, 1.2, 8), np.linspace(1.75, 6.65, 15), np.linspace(7.0, 8.12, 4)])
pad = loft('tool', [pad_ring(x) for x in X], soft)
cut(pad, loft('tool', [pad_ring(x, .16) for x in np.concatenate([[-7.98], X[1:-1], [7.98]])], hard))
WHEEL, AXIS = V(4.2, 12.55, -11.35), unit((0, .47, -.88))    # the middle of the steering wheel, and the column's way up to it
holes = [box((2.34, 11.95, -10.5), (6.06, 13.45, -7.2), hard), box((-1.72, 9.0, -10), (1.72, 13.3, -7.4), hard), box((-1.77, 13.1, -10), (1.77, 13.9, -7.72), hard), box((-2.04, 8.5, -10), (2.04, 10.76, -7.9), hard),             # instruments, middle
         box((-7.25, 9.25, -10), (-2.1, 12.45, -7.6), hard), box((2.0, 9.0, -10), (6.6, 11.3, -7.4), hard),                  # glove boxes, knee panel
         box((6.75, 11.35, -10), (7.55, 12.05, -7.7), hard), box((1.71, 11.29, -10), (2.8, 11.99, -7.7), hard),                 # light switch, shifter
         box((-7.95, 8.9, -6.62), (7.95, 13.0, -5.2), hard), box((-1.9, 8.9, -7.3), (1.9, 10.8, -6.5), hard)]                   # open toward the bulkhead, and for the legs of the beam
for h in holes:
    cut(pad, h)
for x in (-7.65, 7.65):
    cut(pad, box((x - .38, 12.25, -10), (x + .38, 13.15, -7.6), hard))
cut(pad, box((-6.4, 13.4, -6.15), (6.4, 14, -5.9), hard))
cut(pad, shell(cab, .02, .5, hard))                          # room for the foot of the windshield pillars
alone('instrument_panel', pad)
alone('defroster_grille', box((-6.38, 13.5, -6.14), (6.38, 13.6, -5.91), hard), [box((x, 13.59, -6.12), (x + .05, 13.63, -5.93), soft) for x in np.linspace(-6.2, 6.15, 60)])
put('dash_end_cover', prism(inset([(z, y) for _, y, z in pad_ring(8.12)], .12), 'x', 8.13, 8.21, hard))


def vent(x, y, w, h, z, bars, upright=False):
    o = [cut(slab(rect(x - w, x + w, y - h, y + h, .08), z, .25, piano), box((x - w + .06, y - h + .06, z - .1), (x + w - .06, y + h - .06, z + .5), piano)), slab(rect(x - w + .05, x + w - .05, y - h + .05, y + h - .05), z + .2, .05, dark)]
    if upright:
        o += [box((q - .02, y - h + .05, z + .04), (q + .02, y + h - .05, z + .2), hard) for q in np.linspace(x - w + .14, x + w - .14, bars)]
    else:
        o += [box((x - w + .05, q - .02, z + .04), (x + w - .05, q + .02, z + .2), hard) for q in np.linspace(y - h + .14, y + h - .14, bars)]
    return o + [box((x - .06, y - .1, z - .02), (x + .06, y + .1, z + .1), silver)]


put('dash_vent_outer', vent(7.65, 12.7, .36, .43, -8.42, 6))
# the beam behind it, from pillar to pillar, with two legs down to the tunnel
BEAM = V(0, 11.75, -6.75)
alone('dash_beam', rod(BEAM + V(-8.02, 0, 0), BEAM + V(8.02, 0, 0), .3, steel, 32), [box((s * 8.04 - .05, 10.6, -7.1), (s * 8.04 + .05, 13.1, -6.1), steel) for s in (1, -1)],
      [beam([BEAM + V(s * 1.45, -.2, 0), V(s * 1.45, 10.2, -6.7), V(s * 1.45, 8.72, -6.75)], .5, .07, steel, 'x') for s in (1, -1)], [box((s * 1.45 - .35, 8.57, -7.05), (s * 1.45 + .35, 8.64, -6.45), steel) for s in (1, -1)],
      box((3.55, 11.35, -7.15), (4.85, 11.6, -6.4), steel))
alone('dash_beam_bolts', [bolt((s * 1.45 + q, 8.64, -6.75), (0, 1, 0), .08, .3) for s in (1, -1) for q in (-.2, .2)])
put('dash_side_bolts', [bolt((7.96, y, -6.6), (-1, 0, 0), .09, .13) for y in (10.9, 12.8)])
alone('dash_top_bolts', [bolt((x, 13.42, -5.98), (0, 1, 0), .06, .3) for x in (-4.6, 4.6)])
# instruments: two dials and the screen between them
C = V(4.2, 12.72, -8.15)
dials = [slab(rect(C[0] - 1.66, C[0] + 1.66, 12.04, 13.38, .3), C[2], .35, piano)]
for s, name in ((1, 'tachometer_needle'), (-1, 'speedometer_needle')):
    p = C + V(s * 1.05, 0, 0)
    dials += [ringed(.54, .6, p, E, .07, silver), ringed(.0001, .52, p, E, .012, hard, 40)]
    for i in range(25):
        t = math.radians(225 - i * 270 / 24)
        d = V(-math.cos(t), math.sin(t), 0)                   # seen from the driver's seat, left is the truck's left
        dials.append(brick(p + d * (.42 if i % 3 else .37) + V(0, 0, -.014), d, E, .02 if i % 3 else .035, .012, .09 if i % 3 else .14, white))
    t = math.radians(225)                                     # at zero
    d = V(-math.cos(t), math.sin(t), 0)
    alone(name, brick(p + V(0, 0, -.04), d, E, .035, .02, .4, red), rod(p, p + V(0, 0, -.06), .07, hard))
dials += [slab(rect(C[0] - .4, C[0] + .4, 12.25, 13.2, .05), C[2] - .012, .02, screen), slab(rect(C[0] - .22, C[0] + .22, 12.62, 12.9, .05), C[2] - .018, .01, blue)]
alone('instrument_cluster', dials)
alone('instrument_cluster_screws', [bolt((x, 12.12, -8.16), E, .05, .25) for x in (2.68, 5.72)])
hoop = round_off([(2.38, 12.0), (6.02, 12.0), (6.02, 13.42), (2.38, 13.42)], .5)
alone('cluster_bezel', cut(slab(hoop, -8.95, .75, hard, .12), slab(inset(hoop, .17), -9.3, 1.6, hard, .12)))
# the middle: bezel, screen, vents, climate controls, switches, storage
FACE = -9.25
mid = round_off([(-1.95, 10.75), (1.95, 10.75), (1.7, 11.5), (1.72, 13.55), (-1.72, 13.55), (-1.7, 11.5)], .2)
frame = slab(mid, FACE, 1.0, hard, .16, 10.75)
for x0, x1, y0, y1 in ((-1.02, 1.02, 11.62, 13.35), (1.1, 1.6, 11.95, 13.25), (-1.6, -1.1, 11.95, 13.25), (-1.4, 1.4, 11.08, 11.52), (-1.25, 1.25, 10.8, 11.02)):
    cut(frame, box((x0, y0, FACE - .5), (x1, y1, FACE + 2), hard))
alone('center_bezel', frame)
lean = lambda y: FACE + (y - 10.75) * .16
put('center_vent', vent(1.35, 12.6, .24, .64, lean(12.6) + .02, 9))
alone('radio', slab(rect(-1.0, 1.0, 11.64, 13.33, .08), lean(11.64) - .02, .45, piano, .16), slab(rect(-.9, .9, 12.02, 13.25, .05), lean(12.02) - .03, .02, screen, .16),
      [slab(rect(-.86 + .29 * i, -.62 + .29 * i, 12.06, 12.22, .03), lean(12.06) - .036, .01, (blue if i == 2 else hard), .16) for i in range(6)], slab(rect(-.8, .1, 12.35, 13.1, .04), lean(12.35) - .036, .01, hard, .16), slab(rect(.18, .8, 12.35, 13.1, .04), lean(12.35) - .036, .01, hard, .16),
      [knob((s * .8, 11.82, lean(11.82) - .02), E, .12, .12) for s in (1, -1)], [slab(rect(x - .1, x + .1, 11.74, 11.88, .02), lean(11.74) - .04, .03, hard, .16) for x in (-.45, -.15, .15, .45)], box((-.95, 11.8, lean(12) + .4), (.95, 13.1, lean(12) + 1.35), cast))
alone('radio_screws', [bolt((x, y, lean(y) + .55), (0, 0, 1), .04, .2) for x in (-.9, .9) for y in (11.85, 13.15)])
alone('climate_controls', slab(rect(-1.38, 1.38, 11.1, 11.5, .05), lean(11.1) + .02, .35, piano, .16), [knob((x, 11.3, lean(11.3) + .03), E, .17, .17) for x in (-.9, 0, .9)])
alone('switch_panel', slab(rect(-1.23, 1.23, 10.82, 11.0, .04), lean(10.82) + .02, .4, piano, .16), [slab(rect(x - .13, x + .13, 10.84, 10.98, .02), lean(10.84) - .02, .06, hard, .16) for x in np.linspace(-.95, .55, 6)], slab(rect(.8, 1.15, 10.84, 10.98, .03), lean(10.84) - .05, .08, hard, .16))
low = round_off([(-1.95, 10.68), (1.95, 10.68), (2.0, 9.9), (1.75, 8.75), (-1.75, 8.75), (-2.0, 9.9)], .25)
pocket = slab(low, FACE - .02, .95, hard, -.1, 10.68)
cut(pocket, slab(rect(-1.15, 1.15, 9.5, 10.45, .15), FACE - .5, 1.25, hard))
alone('center_lower_bezel', pocket, slab(rect(-1.13, 1.13, 9.5, 9.75, .05), FACE + .1, .1, hard, -.1), [box((1.42, y, FACE - .01), (1.62, y + .11, FACE + .12), dark) for y in (9.85, 10.02, 10.25)])
alone('center_lower_bezel_screws', [bolt((x, 8.95, FACE + .13), E, .05, .25) for x in (-1.4, 1.4)])
# the shifter: a dial right of the steering wheel, with the four-wheel-drive buttons next to it
S0 = V(2.27, 11.64, -8.78)
alone('shifter', slab(rect(1.8, 2.72, 11.37, 11.91, .1), S0[2], .7, piano), knob((2.06, 11.62, S0[2]), E, .2, .24, hard), [slab(rect(x - .08, x + .08, y - .045, y + .045, .02), S0[2] - .02, .03, hard) for x in (2.4, 2.6) for y in (11.56, 11.68)],
      slab(rect(2.36, 2.64, 11.42, 11.49, .02), S0[2] - .02, .03, hard), [slab(rect(x - .025, x + .025, 11.82, 11.87, .01), S0[2] - .008, .01, white) for x in (2.6, 2.47, 2.34, 2.21)])
alone('shifter_bezel', cut(slab(rect(1.75, 2.77, 11.32, 11.96, .12), S0[2] - .05, .16, silver), slab(rect(1.81, 2.71, 11.38, 11.9, .09), S0[2] - .3, .6, silver)))
alone('shifter_bolts', [bolt((x, y, S0[2] + .7), (0, 0, 1), .04, .15) for x in (1.88, 2.64) for y in (11.44, 11.84)])
# the start button sits in a trim piece of its own, between the gauges and the middle, over the shifter
K0, B = V(2.1, 12.36, -8.84), V(0, 0, -1)
trim = slab(round_off([(1.74, 11.99), (2.52, 11.99), (2.44, 12.3), (2.44, 13.36), (1.76, 13.36)], .05), K0[2] - .02, .1, hard, .08, 12.36)
alone('start_button_trim', cut(trim, rod(K0 + B * .5, K0 - B * .5, .27, hard, 40)))
alone('start_button', rod(K0 + B * .035, K0 - B * .16, .165, piano, 36), ringed(.17, .262, K0, E, .05, silver), rod(K0 - B * .001, K0 - B * .3, .255, hard, 36),
      [slab(rect(K0[0] - w, K0[0] + w, K0[1] + y - .012, K0[1] + y + .012, .005), K0[2] - .042, .008, white) for y, w in ((.055, .065), (0, .08), (-.055, .055))])
alone('light_switch', slab(rect(6.8, 7.5, 11.4, 12.0, .1), -8.52, .5, hard), knob((7.12, 11.7, -8.52), E, .19, .16), box((7.38, 11.55, -8.56), (7.44, 11.85, -8.4), silver))
# knee panel below the column, glove boxes
knee = loft('tool', [[(2.05, 11.25, -8.98), (6.55, 11.25, -8.8), (6.55, 11.25, -8.62), (2.05, 11.25, -8.8)], [(2.05, 10.5, -9.05), (6.55, 10.5, -8.85), (6.55, 10.5, -8.67), (2.05, 10.5, -8.87)], [(2.15, 9.15, -8.3), (6.45, 9.15, -8.15), (6.45, 9.15, -7.97), (2.15, 9.15, -8.12)]], hard)
cut(knee, rod(WHEEL - AXIS * 6, WHEEL, .62, hard, 40))
alone('knee_panel', knee, [box((5.7, 9.75 + .13 * i, -8.72), (5.95, 9.8 + .13 * i, -8.35), dark) for i in range(3)])
alone('knee_panel_screws', [bolt((x, 9.3, z), (0, -.4, -1), .05, .25) for x, z in ((2.7, -8.36), (5.9, -8.25))])
upper = loft('tool', [[(x, y, z) for y, z in ((12.4, -8.45), (12.0, -8.62), (11.45, -9.1), (11.3, -9.0), (11.3, -8.2), (12.4, -8.1))] for x in (-7.2, -2.15)], hard)
alone('glove_box_upper', upper, slab(rect(-7.1, -2.25, 11.62, 11.72, .03), -9.03, .1, silver, .45), slab(rect(-3.2, -2.5, 11.95, 12.2, .05), -8.7, .1, silver, .35))
bin_ = cut(box((-7.1, 9.45, -8.6), (-2.25, 11.1, -7.35), hard), box((-7.0, 9.55, -8.55), (-2.35, 11.3, -7.45), hard))
alone('glove_box_lower', loft('tool', [[(x, y, z) for y, z in ((11.2, -9.0), (10.4, -8.88), (9.35, -8.4), (9.35, -8.25), (10.4, -8.7), (11.2, -8.8))] for x in (-7.2, -2.15)], hard), bin_, slab(rect(-3.5, -2.55, 10.75, 11.0, .06), -8.98, .08, piano, .1), rod((-3.35, 10.87, -8.95), (-3.35, 10.87, -9.02), .07, silver))
alone('passenger_airbag', box((-6.2, 12.72, -8.1), (-3.2, 13.35, -6.95), frame_black), [box((x, 12.62, -7.8), (x + .3, 12.72, -7.3), steel) for x in (-5.9, -3.8)])
# steering wheel and column
up = unit(np.cross((1, 0, 0), AXIS))
up = up if up[1] > 0 else -up
ON = lambda a, b, d=0: WHEEL + V(1, 0, 0) * a + up * b + AXIS * d
rim = m.add('tool', [at(*ON((1.76 + .14 * math.cos(q)) * math.cos(t), (1.76 + .14 * math.cos(q)) * math.sin(t), .17 * math.sin(q))) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)],
            [(i * 14 + j, i * 14 + (j + 1) % 14, ((i + 1) % 72) * 14 + (j + 1) % 14, ((i + 1) % 72) * 14 + j) for i in range(72) for j in range(14)], soft)
flat = lambda pts, d0, d1, mat: loft('tool', [[tuple(ON(a, b, d)) for a, b in pts] for d in (d0, d1)], mat)
hub = flat(round_off([(-.85, .5), (.85, .5), (.8, -.4), (.45, -.75), (-.45, -.75), (-.8, -.4)], .2), -.35, -.08, hard)
arms = [flat(round_off([(s * .75, .42), (s * 1.68, .3), (s * 1.72, -.12), (s * .75, -.28)], .06), -.22, -.02, hard) for s in (1, -1)] + [flat(round_off([(s * .28, -.6), (s * .5, -.6), (s * .72, -1.62), (s * .42, -1.7)], .05), -.2, -.04, silver) for s in (1, -1)]
alone('steering_wheel', rim, hub, arms, rod(ON(0, 0, -.6), ON(0, 0, -.3), .3, steel, 28))
alone('steering_wheel_nut', bolt(ON(0, 0, -.1), AXIS, .13, .3))
put_sw = lambda s: [flat(rect(*sorted((s * .92, s * 1.45)), -.12, .3, .06), -.03, .05, piano), [flat(rect(*sorted((s * a, s * (a + .2))), b, b + .13, .02), .04, .07, hard) for a in (.97, 1.2) for b in (-.07, .12)]]
alone('steering_wheel_switches', put_sw(1), put_sw(-1))
alone('driver_airbag', flat(round_off([(-.78, .46), (.78, .46), (.74, -.36), (.42, -.68), (-.42, -.68), (-.74, -.36)], .2), -.06, .12, soft), flat(round_off([(-.62, .34), (.62, .34), (.58, -.28), (.34, -.54), (-.34, -.54), (-.58, -.28)], .2), .11, .17, soft),
      [flat([(a + x * .12, b * .14) for x, b in ((0, 1), (1, .4), (.7, -.8), (0, -1), (-.7, -.8), (-1, .4))], .16, .18, silver) for a in (0,)])
column = ON(0, 0, -.62)
foot = column - AXIS * 4.05
alone('steering_column', rod(column, column - AXIS * .5, .14, steel), rod(column - AXIS * .75, foot + AXIS * .6, .3, cast, 32), rod(foot + AXIS * .6, foot, .11, steel), [box((s * .42 + 4.2 - .1, 10.95, -8.6), (s * .42 + 4.2 + .1, 11.34, -7.1), cast) for s in (1, -1)], rod((4.2, 10.75, -8.0), (4.2, 11.0, -8.0), .5, cast, 6))
alone('steering_column_nuts', [nut((4.2 + s * .42, 10.95, z), (0, -1, 0), .07, .1, .05) for s in (1, -1) for z in (-8.4, -7.3)])
alone('steering_column_module', rod(column - AXIS * .12, column - AXIS * .55, .42, plug_black, 36), tube('tool', [column - AXIS * .35 + V(.35, 0, 0), column - AXIS * .3 + V(.95, .08, 0), column - AXIS * .2 + V(1.5, .16, 0)], [.05, .06, .1], piano, sides=14))
sh = column - AXIS * .1
cover = loft('tool', [[tuple(sh - AXIS * d + V(1, 0, 0) * a + up * b) for a, b in round_off([(-w, -h), (w, -h), (w, h * .8), (-w, h * .8)], .2)] for d, w, h in ((0, .62, .58), (.9, .66, .62), (1.7, .6, .55))], hard)
cut(cover, loft('tool', [[tuple(sh - AXIS * d + V(1, 0, 0) * a + up * b) for a, b in round_off([(-w, -h), (w, -h), (w, h * .8), (-w, h * .8)], .2)] for d, w, h in ((-.1, .55, .51), (.9, .59, .55), (1.8, .53, .48))], hard))
alone('steering_column_shroud', cover)
low_end = V(4.5, 8.93, -4.24)                                             # meets the lower shaft of chassis.py in the bulkhead
alone('steering_shaft_upper', tube('tool', [foot + AXIS * .12, foot - AXIS * .12], .2, cast, sides=20), rod(foot, low_end, .1, steel), rod(low_end - unit(low_end - foot) * .3, low_end, .17, cast))
alone('steering_shaft_bearing', rod(low_end - V(0, 0, .21), low_end - V(0, 0, .11), .42, frame_black, 32), [nut(low_end + V(s * .33, 0, -.21), E, .06, .08, .05) for s in (1, -1)])
# pedals, on a carrier that hangs from the bulkhead
alone('brake_pedal', box((3.3, 10.15, -4.95), (4.05, 11.75, -4.62), plastic := m.material('engine_plastic', (.03, .03, .032), 0, .55)), [box((x, 10.45, -5.75), (x + .06, 11.6, -4.9), frame_black) for x in (3.35, 3.94)], rod((3.3, 11.2, -5.5), (4.05, 11.2, -5.5), .07, steel),
      beam([(3.68, 11.2, -5.5), (3.7, 10.2, -5.75), (3.78, 9.2, -6.2), (3.85, 8.55, -6.55)], .16, .3, frame_black), rod((3.68, 10.95, -5.55), (3.62, 10.98, -4.6), .05, steel), slab(rect(3.4, 4.35, 8.2, 8.75, .1), -6.78, .1, rubber, .35), [slab(rect(3.5, 4.25, y, y + .05, .01), -6.8, .02, dark, .35) for y in (8.3, 8.42, 8.54, 8.64)])
alone('brake_pedal_nuts', [nut((x, y, -4.95), E, .07, .1, .08) for x in (3.2 + .22, 3.93) for y in (10.3, 11.65)])
alone('accelerator_pedal', box((2.75, 9.0, -5.1), (3.15, 10.0, -4.75), plastic), rod((2.72, 9.6, -5.05), (3.18, 9.6, -5.05), .2, plastic, 28), beam([(2.95, 9.6, -5.15), (2.95, 9.0, -5.6), (2.95, 8.3, -6.0)], .12, .14, plastic), slab(rect(2.72, 3.18, 7.55, 8.65, .08), -6.35, .08, rubber, .3), plug((2.95, 9.97, -4.9), (0, 1, 0), (0, 0, 1), .22, .16, .24))
alone('accelerator_pedal_nuts', [nut((x, y, -5.1), E, .055, .08, .05) for x, y in ((2.82, 9.12), (3.08, 9.9))])
# body computer in the driver's footwell. The heater and A/C box is in door_and_air.py
alone('body_computer', box((5.75, 8.0, -5.05), (7.15, 10.3, -4.75), plug_black), [box((x, y, -5.35), (x + .45, y + .5, -5.04), c) for x, y, c in ((5.85, 9.65, plug_grey), (6.55, 9.65, white), (5.85, 8.95, plug_black), (6.55, 8.95, blue))], [tube('tool', [(x, 9.7, -5.3), (x, 9.95, -5.55), (x + .1, 10.6, -5.45), (6.6, 11.6, -5.75)], .09, plug_black, sides=10) for x in (6.1, 6.8)])
alone('body_computer_nuts', [nut((x, y, -5.05), E, .05, .07, .05) for x, y in ((5.85, 8.12), (7.05, 8.12), (6.45, 10.2))])

# ================ seats
start('seats')
R = lambda y0, z0, t, L: V(0, y0 + L * math.cos(t), z0 - L * math.sin(t))
LEAN = math.radians(20)
seat_x = 4.2


def chair(x, w, z0, z1, y0, h, side, insert_w, material=cloth):
    """A seat cushion from its front edge z0 to its back edge z1."""
    P = [((x, y0 - .55, z0 + .02), w * .86, .2, 0), ((x, y0 - .25, z0 + .12), w * .95, h * .75, side * .3), ((x, y0 + .05, z0 - .4), w, h, side * .6), ((x, y0 - .02, (z0 + z1) / 2), w, h, side), ((x, y0 - .15, z1 + .6), w, h, side), ((x, y0 - .15, z1), w * .94, h * .7, side * .5)]
    Q = [((x, q[0][1] + .06, q[0][2] - (.02 if i else -.02)), insert_w, q[2], 0) for i, q in enumerate(P[2:5])]
    return [pillow(P, (1, 0, 0), (0, 1, 0), material), pillow(Q, (1, 0, 0), (0, 1, 0), insert)]


def back(x, w, base, L, h, side, insert_w, lean=LEAN, top=.8, material=cloth):
    y0, z0 = base
    n = (0, math.sin(lean), math.cos(lean))
    S = [(-.05, .9, .7, .4), (.4, 1, 1, .8), (L * .45, 1, 1.05, 1), (L * .78, .96, .9, .6), (L * .94, top, .7, .1), (L, top * .85, .45, 0)]
    P = [(R(y0, z0, lean, L_) + V(x, 0, 0), w * a, h * b, side * c) for L_, a, b, c in S]
    Q = [(P[i][0] + V(*n) * .05, insert_w * k, P[i][2], 0) for i, k in ((1, 1), (2, 1), (3, .92))]
    return [pillow(P, (1, 0, 0), n, material), pillow(Q, (1, 0, 0), n, insert)]


def headrest(x, base, L, w, lean=LEAN, up_=.95):
    y0, z0 = base
    n = (0, math.sin(lean), math.cos(lean))
    pts = [(L + .22, .8, .28), (L + .38, 1, .42), (L + .38 + up_ * .5, 1, .46), (L + .38 + up_ * .85, .95, .36), (L + .38 + up_, .75, .2)]
    return [pillow([(R(y0, z0, lean, a) + V(x, 0, 0) + V(*n) * .06, w * b, c, 0) for a, b, c in pts], (1, 0, 0), n, cloth), [rod(R(y0, z0, lean, L - .25) + V(x + s * w * .5, 0, 0), R(y0, z0, lean, L + .5) + V(x + s * w * .5, 0, 0), .06, chrome) for s in (1, -1)]]


Z0, Z1, Y = -12.6, -17.6, 9.2                                 # front seats: front and back edge of the cushion, its height
HINGE = (9.35, -17.0)
put('front_seat_cushion', chair(seat_x, 2.45, Z0, Z1, Y, .55, .3, 1.5))
put('front_seat_back', back(seat_x, 2.4, HINGE, 6.0, .52, .38, 1.4))
put('front_seat_headrest', headrest(seat_x, HINGE, 6.0, 1.25))
put('front_seat_shield', loft('tool', [[(x, y, z) for z, y in round_off([(-12.9, 8.25), (-12.95, 8.85), (-14.5, 9.0), (-16.3, 9.15), (-17.2, 10.1), (-18.0, 9.9), (-18.1, 8.6), (-17.3, 8.1)], .25)] for x in (6.68, 6.95)], hard), prism(round_off([(-13.4, 8.4), (-13.5, 8.85), (-15.8, 8.9), (-15.6, 8.4)], .1), 'x', 6.95, 6.97, silver),
    prism(round_off([(-13.5, 8.45), (-13.6, 8.8), (-15.65, 8.85), (-15.5, 8.45)], .1), 'x', 6.97, 6.985, piano), box((6.98, 8.55, -14.4), (7.06, 8.68, -13.7), hard), rod((6.98, 8.63, -15.1), (7.06, 8.63, -15.1), .16, hard, 24))
rail = lambda x: [box((x - .17, 7.05, -18.0), (x + .17, 7.2, -12.9), steel), box((x - .11, 7.2, -17.8), (x + .11, 7.4, -13.2), frame_black), [box((x - .2, FLOOR + .2, z - .25), (x + .2, 7.07, z + .25), steel) for z in (-13.1, -17.75)]]
put('front_seat_track', rail(2.45), rail(5.95), [box((x - .06, 7.38, -17.4), (x + .06, 8.75, -13.3), frame_black) for x in (2.45, 5.95)], [box((2.45, 8.0, z - .15), (5.95, 8.2, z + .15), frame_black) for z in (-13.7, -17.1)], rod((2.6, 7.6, -15.5), (3.6, 7.6, -15.5), .18, steel), box((3.7, 7.35, -16.4), (5.2, 7.8, -15.2), cast))
put('front_seat_bolts', [bolt((x, 7.2, z), (0, 1, 0), .1, .5) for x in (2.45, 5.95) for z in (-13.05, -17.9)])
put('front_seat_track_cover', [cut(box((x - .28, FLOOR + .2, z0), (x + .28, 7.5, z1), hard), box((x - .21, FLOOR, z0 - .1), (x + .21, 7.42, z1 - .07 if z1 > -14 else z1 + .1), hard)) for x in (2.45, 5.95) for z0, z1 in ((-13.4, -12.75),)])
put('front_seat_buckle', brick((1.72, 8.55, -16.9), (-.1, 1, .1), (0, 0, 1), .22, .1, .55, belt), brick((1.68, 9.05, -16.85), (-.1, 1, .1), (0, 0, 1), .3, .16, .5, hard), brick((1.63, 9.53, -16.8), (-.1, 1, .1), (0, 0, 1), .22, .1, .06, red))
# the front belts: reel in the pillar, loop at its top, along the pillar to the floor
G = V(7.5, 16.4, -17.55)
put('front_seat_belt', web([(8.15, 8.4, -17.5), (8.1, 12.0, -17.55), G], .46, across=(0, 0, 1)), web([G + V(-.06, 0, 0), (7.95, 12, -17.35), (8.0, 7.6, -17.3)], .46, across=(0, 0, 1)), [brick(V(7.86, 11.4, -17.38), (0, -1, 0), (1, 0, 0), .5, .1, .3, chrome)], rod((8.25, 7.9, -17.5), (7.95, 7.9, -17.5), .42, steel, 32), box((7.98, 7.45, -17.9), (8.3, 8.4, -17.1), steel))
put('front_seat_belt_loop', brick(G + V(.02, -.12, 0), (0, 1, 0), (1, 0, 0), .62, .12, .42, hard), nut(G + V(-.05, .2, 0), (-1, 0, 0), .08, .1, .04))
put('front_seat_belt_bolt', bolt((7.98, 7.2, -17.3), (-1, 0, 0), .1, .35))
# the middle seat: cushion with a bin under its lid, and the fold-down armrest behind it
alone('center_seat', chair(0, 1.42, Z0 - .1, Z1 + .55, 9.3, .34, .02, 1.05), cut(box((-1.35, 8.62, Z1 + .4), (1.35, 9.05, Z0 - .5), hard), box((-1.25, 8.7, Z1 + .5), (1.25, 9.3, Z0 - .6), hard)), [box((x - .08, 8.62, -16.8), (x + .08, 8.66, -13.2), steel) for x in (-1.1, 1.1)])
arm = box((-1.4, 9.75, -17.0), (1.4, 11.0, -13.7), cloth)
cut(arm, box((-1.0, 10.72, -14.95), (1.0, 11.3, -13.85), hard))
alone('center_armrest', arm, [cut(rod((s * .5, 10.65, -14.4), (s * .5, 11.02, -14.4), .43, hard, 32), rod((s * .5, 10.7, -14.4), (s * .5, 11.2, -14.4), .38, hard, 32)) for s in (1, -1)], pillow([((0, 11.02, z), 1.36, h, 0) for z, h in ((-15.05, .08), (-15.2, .16), (-16.0, .18), (-16.85, .16), (-17.0, .08))], (1, 0, 0), (0, 1, 0), cloth), [box((s * 1.3 - .06, 8.64, -17.35), (s * 1.3 + .06, 10.0, -16.85), steel) for s in (1, -1)])
alone('center_seat_bolts', [bolt((s * 1.1, 8.66, z), (0, 1, 0), .1, .25) for s in (1, -1) for z in (-13.05, -16.95)])
alone('center_floor_bin', cut(loft('tool', [[(x, y, z) for x, y in rect(-1.35, 1.35, 8.74, t, .1)] for z, t in ((-12.45, 9.1), (-11.4, 9.15), (-10.95, 8.95))], hard), box((-1.22, 8.82, -12.35), (1.22, 9.4, -11.15), hard)), [box((x - .02, 8.8, -12.35), (x + .02, 9.0, -11.15), hard) for x in (-.6, .6)])
# rear seat: 60 percent on the left, 40 on the right. The cushions fold up, the backs hang on brackets on the rear wall
RH = (9.55, -25.85)
LEAN2 = math.radians(12)
for name, x0, x1, n in (('left', -1.45, 7.3, 2), ('right', -7.3, -1.55, 1)):
    x, w = (x0 + x1) / 2, (x1 - x0) / 2
    alone(f'rear_seat_cushion_{name}', chair(x, w, -20.7, -26.0, 9.35, .52, .08, w * .8))
    b = back(x, w, RH, 5.5, .42, .06, w * .8, LEAN2, .96)
    alone(f'rear_seat_back_{name}', b)
    legs = [x0 + .5, x1 - .5]
    alone(f'rear_seat_frame_{name}', box((x0 + .3, 8.45, -25.90), (x1 - .3, 8.6, -21.20), frame_black), [[box((q - .1, FLOOR + .35, -25.80), (q + .1, 8.5, -25.40), steel), box((q - .2, FLOOR + .22, -26.05), (q + .2, FLOOR + .36, -25.20), steel), beam([(q, FLOOR + .5, -25.50), (q, 8.45, -22.30)], .1, .2, steel, 'x')] for q in legs])
    alone(f'rear_seat_bolts_{name}', [bolt((q, FLOOR + .36, z), (0, 1, 0), .1, .4) for q in legs for z in (-25.92,)], [bolt((q, FLOOR + .36, -25.30), (0, 1, 0), .1, .4) for q in legs])
alone('rear_headrests', [headrest(x, RH, 5.5, 1.15, LEAN2, .8) for x in (4.9, 0, -4.9)])
put('rear_seat_belt', web([(7.3, 15.9, -27.0), (7.45, 12.0, -26.85), (7.5, 8.0, -26.55), (7.5, 7.2, -26.4)], .46, across=(0, 0, 1)), brick((7.39, 11.4, -26.83), (0, -1, 0), (1, 0, 0), .5, .1, .3, chrome), box((7.35, 6.8, -26.6), (7.6, 7.25, -26.2), steel))
put('rear_seat_belt_loop', brick(V(7.37, 15.8, -27.03), (0, 1, 0), (1, 0, 0), .6, .12, .4, hard), bolt((7.3, 16.05, -27.03), (-1, 0, 0), .08, .3))
alone('rear_seat_buckles', [[brick((x, 9.55, -25.3), (0, 1, .5), (1, 0, 0), .1, .24, .3, belt), brick((x, 9.8, -25.15), (0, 1, .5), (1, 0, 0), .16, .3, .4, hard), brick((x, 10.15, -24.97), (0, 1, .5), (1, 0, 0), .1, .22, .06, red)] for x in (1.9, -1.0, -2.1)])

# ================ cabin: carpet, 48 V battery, airbag computer
start('cabin')
def ground(t0, t1, mat):
    """A layer over the floor and the tunnel, from t0 to t1 above the metal."""
    o = box((-8.6 - t1 * .3, FLOOR + t0, -28.6), (8.6 + t1 * .3, FLOOR + t1, -4.75), mat)
    for z0, y, x in ((-11.4, 8.55, 2.5), (-20.1, 8.2, 2.2)):
        o = fuse(o, box((-x - t1, FLOOR + t0, z0 - t1), (x + t1, y + t1, -4.75), mat))
        cut(o, box((-x - t0, FLOOR - 1, z0 - t0), (x + t0, y + t0, -4), mat))
    return o


rug = ground(.03, .18, carpet)
cut(rug, rod((-5.0, 6.4, -28.02), (-5.0, 7.0, -28.02), .2, carpet))                                      # the 48 V cable goes down here
wall = box((-8.5, 6.6, -4.7), (8.5, 10.6, -4.585), carpet)                                              # up the front wall, behind the pedals and the glove box
cut(wall, rod((4.4, 9.0, -6), (4.4, 9.0, -4), .55, carpet))                                              # the steering shaft goes through here
cut(wall, box((-2.35, 6, -5), (2.35, 8.55, -4), carpet))                                                  # open at the tunnel
cut(wall, box((-5.9, 9.4, -5), (1.9, 11, -4), carpet))                                                   # the heater box sits against the metal
alone('carpet', rug, wall, slab(rect(5.0, 6.9, 7.0, 8.4, .15), -5.6, .25, carpet, .5))
kick = prism(round_off([(-6.55, 6.75), (-4.72, 6.75), (-4.72, 10.7), (-5.9, 10.7), (-6.3, 9.0)], .15), 'x', 8.4, 8.5, m.material('trim_dark', (.028, .028, .03), 0, .75))
put('kick_panel', kick)                                      # closes the side of the footwell in front of the door
W0, W1 = V(-6.1, 9.9, -28.6), V(-.9, 13.4, -27.78)            # the 48 V battery, on the rear wall
alone('battery_48v', box(W0 + V(0, 0, .12), W1, cast), [box((x, W0[1] + .55, W1[2]), (x + .16, W1[1] - .4, W1[2] + .06), cast) for x in np.linspace(-3.4, -1.3, 6)], cut(box((-5.9, 10.5, W1[2]), (-3.8, 12.6, W1[2] + .12), cast), box((-5.7, 10.7, W1[2] + .06), (-4.0, 12.4, W1[2] + .3), cast)),
      [rod((x, 13.0, W1[2]), (x, 13.0, W1[2] + .05), .09, zinc) for x in (-5.6, -4.3, -3.2, -1.2)], [box((x, 9.95, -27.9), (x + .35, 10.3, -27.6), plug_black) for x in (-5.65, -5.1)], [rod((x + .17, 10.12, -27.6), (x + .17, 10.12, -27.44), .06, zinc, 14) for x in (-5.65, -5.1)], plug((-6.1, 11.9, -28.0), (-1, 0, 0), (0, 1, 0), .24, .3, .2))
alone('battery_48v_brackets', [box((x - .3, 13.3, -28.62), (x + .3, 14.0, -28.5), steel) for x in (-5.4, -1.6)], [box((x - .3, 13.38, -28.6), (x + .3, 13.46, -27.8), steel) for x in (-5.4, -1.6)], [box((x - .45, 9.72, -28.5), (x + .45, 9.88, -27.6), steel) for x in (-4.4, -2.4)], [box((x - .45, 9.1, -28.62), (x + .45, 9.88, -28.5), steel) for x in (-4.4, -2.4)])
alone('battery_48v_bolts', [bolt((x, y, -28.5), (0, 0, 1), .1, .2) for x, y in ((-5.4, 13.85), (-1.6, 13.85), (-4.4, 9.3), (-2.4, 9.3))])
alone('battery_48v_nuts', [nut((x + .17, 10.12, -27.58), (0, 0, 1), .07, .09, .02) for x in (-5.65, -5.1)], nut((-3.4, 9.3, -28.5), (0, 0, 1), .07, .09, .06))
alone('battery_48v_cables', tube('tool', [(-5.48, 10.12, -27.54), (-5.7, 10.1, -27.52), (-6.35, 9.9, -27.75), (-6.9, 9.1, -28.0), (-6.95, 7.6, -28.2), (-6.6, 6.85, -28.1), (-5.0, 6.83, -27.9)], .1, red, sides=14), tube('tool', [(-4.93, 10.12, -27.54), (-5.05, 9.85, -27.52), (-5.9, 9.65, -27.7), (-6.6, 8.9, -28.0), (-6.68, 7.6, -28.25), (-6.4, 7.05, -28.3), (-5.0, 7.03, -28.2)], .1, orange, sides=14), tube('tool', [(-3.4, 9.3, -28.42), (-3.4, 8.7, -28.4), (-3.1, 7.2, -28.4), (-3.0, 6.75, -28.4)], .06, plug_black, sides=10))
alone('battery_48v_shield', cut(box((-5.85, 9.86, -27.7), (-4.6, 10.45, -27.26), hard), box((-5.95, 9.7, -27.8), (-4.68, 10.37, -27.33), hard)), [box((x, 10.4, -27.73), (x + .2, 10.65, -27.65), hard) for x in (-5.55, -4.95)])
alone('battery_48v_shield_nuts', [nut((x + .1, 10.55, -27.65), (0, 0, 1), .05, .07, .04) for x in (-5.55, -4.95)])
alone('airbag_computer', box((-.62, 8.75, -10.4), (.62, 9.02, -9.45), cast), box((-.5, 8.78, -10.65), (.5, 9.0, -10.4), m.material('airbag_plug', (.75, .5, .03), 0, .5)))
alone('airbag_computer_nuts', [nut((x, 8.79, z), (0, 1, 0), .05, .08, .05) for x, z in ((-.75, -9.6), (.75, -9.6), (0, -9.32))], [box((x - .12, 8.74, z - .12), (x + .12, 8.79, z + .12), cast) for x, z in ((-.72, -9.6), (.72, -9.6), (0, -9.35))])

# ================ trim: what covers the metal of the cab
start('cab_trim')
SIDE = 8.76                                                  # the inner sheet of the doors


def door_panel(outline, front):
    top = 13.57
    a = [p for p in inset(outline, .42)]
    # clip the outline at the belt line
    pts = []
    for p, q in zip(a, a[1:] + a[:1]):
        if p[1] <= top:
            pts.append(p)
        if (p[1] <= top) != (q[1] <= top):
            t = (top - p[1]) / (q[1] - p[1])
            pts.append((p[0] + (q[0] - p[0]) * t, top))
    pts = [(z, max(y, 6.76)) for z, y in pts]
    pts = [p for i, p in enumerate(pts) if np.linalg.norm(np.subtract(p, pts[i - 1])) > .02]
    zs = [p[0] for p in pts]
    f, r = (-8.75 if front else max(zs)), min(zs)                                   # its front and rear edge
    P = lambda t: f + (r - f) * t                             # 0 at the front, 1 at the rear
    low_, D = 6.76, lambda pts_, x0, x1, mat: prism(pts_, 'x', x0, x1, mat)
    k = 1 if front else 0
    panel = D(round_off(pts, .15), SIDE - .16, SIDE, hard)
    cut(panel, D([(-5, 13.0), (-7.7, 13.8), (-5, 14.5)] if front else [(-26.1, 13.8), (-28, 12.9), (-28, 14.5)], 5, 12, hard))      # the cab gets narrower at both ends
    roll = [D(round_off([(P(.03), 13.1), (P(.03), 13.7), (P(.94), 13.7), (P(.94), 13.1)], .15), SIDE - .42, SIDE - .1, soft)]
    inlay = [D(round_off([(P(.42), 12.15), (P(.42), 12.95), (P(.95), 12.95), (P(.95), 12.15)], .1), SIDE - .26, SIDE - .1, cloth)]
    rest = [D(round_off([(P(.1), 11.05), (P(.14), 11.65), (P(.5), 11.72), (P(.93), 11.72), (P(.93), 11.25), (P(.5), 11.1)], .15), SIDE - .72, SIDE - .1, soft)]
    pocket_ = cut(D(round_off([(P(.34), low_ + .35), (P(.3), 8.6), (P(.92), 8.6), (P(.94), low_ + .8)], .2), SIDE - .5, SIDE - .1, hard), D(round_off([(P(.37), low_ + .55), (P(.33), 8.9), (P(.89), 8.9), (P(.9), low_ + 1.0)], .15), SIDE - .42, SIDE - .2, hard))
    sp = round_off([(P(.05), 7.2), (P(.05), 9.9), (P(.2), 10.3), (P(.31), 8.9), (P(.27), 7.0)], .25)
    ring_ = cut(D(sp, SIDE - .3, SIDE - .1, hard), D(inset(sp, .09), SIDE - .5, SIDE - .22, hard))
    grid = [D(inset(sp, .1), SIDE - .24, SIDE - .2, dark)]
    pull = cut(D(round_off([(P(.13), 12.0), (P(.16), 12.95), (P(.38), 12.95), (P(.4), 12.0)], .15), SIDE - .3, SIDE - .1, piano), D(round_off([(P(.16), 12.12), (P(.19), 12.83), (P(.35), 12.83), (P(.37), 12.12)], .1), SIDE - .6, SIDE - .2, piano))
    name, back = ('front', .35) if front else ('rear', .26)
    put(f'door_trim_{name}', panel, roll, inlay, rest, pocket_, ring_, grid, pull)
    put(f'door_handle_inside_{name}', D(round_off([(P(.18), 12.3), (P(.19), 12.55), (P(.34), 12.6), (P(.34), 12.35)], .08), SIDE - .42, SIDE - .3, silver), rod((SIDE - .36, 12.42, P(.31)), (SIDE - .1, 12.42, P(.31)), .06, steel), D(rect(*sorted((P(.2), P(.25))), 12.65, 12.76, .02), SIDE - .3, SIDE - .18, red))
    put(f'door_switches_{name}', prism([(x, z) for z, x in round_off([(P(.15), SIDE - .66), (P(.15), SIDE - .2), (P(back), SIDE - .2), (P(back), SIDE - .66)], .05)], 'y', 11.66, 11.75, piano),
        [box((x, 11.74, P(t) - .12), (x + .13, 11.8, P(t) + .12), hard) for t in ((.19, .24, .29) if front else (.205,)) for x in ((SIDE - .58, SIDE - .4) if front else (SIDE - .5,))])
    put(f'door_trim_bolts_{name}', bolt((SIDE - .22, 12.2, P(.265)), (-1, 0, 0), .05, .2), [bolt((SIDE - .19, 10.95, P(t)), (-1, 0, 0), .05, .19) for t in (.55, .61)])


door_panel(DOOR_F, True)
door_panel(DOOR_R, False)
# headliner: the inner side of the roof, with holes for nothing but the glass
lining = shell(cab, -.42, .1, grey)
cut(lining, box((-12, 10, -40), (12, 18.12, 10), grey))
alone('headliner', lining)
alone('overhead_console', loft('tool', [[(x, y, z) for x, z in rect(-w, w, -15.5 + k, -12.95 - k, .3)] for y, w, k in ((18.48, .95, 0), (18.2, .9, .05), (18.05, .78, .18))], grey), [box((x, 18.02, -13.75), (x + .32, 18.07, -13.35), white) for x in (-.72, .4)], [box((x, 18.02, -14.15), (x + .2, 18.07, -13.95), piano) for x in (-.34, -.1, .14)], box((-.55, 18.02, -15.2), (.55, 18.07, -14.4), hard))
put('sun_visor', loft('tool', [[(x, y - .0, z) for x, z in ((1.1, -12.75), (5.9, -13.05), (5.9, -14.55), (5.6, -14.75), (1.3, -14.5), (1.1, -14.3))] for y in (17.78, 17.9)], grey), rod((5.95, 17.84, -12.95), (1.0, 17.84, -12.72), .05, grey, 12))
alone('rearview_mirror', rod((0, 17.75, -11.5), (0, 17.15, -12.0), .07, hard), pillow([((0, y, -12.1 - (y - 17.0) * .15), w, .12, 0) for y, w in ((16.75, 1.1), (16.85, 1.25), (17.1, 1.28), (17.3, 1.22), (17.38, 1.05))], (1, 0, 0), E, hard), slab(rect(-1.15, 1.15, 16.83, 17.3, .12), -12.26, .02, chrome, -.15))
# pillar trim follows the inner side of the cab
strip = lambda pts, mat: sheet(cab, pts, 'x', 5, 12, mat, -.42, .1)
put('a_pillar_trim', strip([(-5.3, 13.96), (-6.85, 13.96), (-8.05, 14.92), (-9.4, 15.8), (-10.7, 16.55), (-11.9, 17.1), (-13.1, 17.5), (-14.5, 17.75), (-16.35, 17.83), (-16.35, 18.1), (-11.2, 18.1), (-9.2, 17.0)], grey))
put('b_pillar_trim', strip([(-16.35, 13.96), (-17.95, 13.96), (-17.95, 18.1), (-16.35, 18.1)], grey), prism(round_off([(-16.35, 13.72), (-17.95, 13.72), (-17.95, 7.0), (-16.35, 7.0)], .1), 'x', 8.42, 8.5, hard), box((8.49, 7.0, -17.3), (8.6, 13.7, -16.9), hard))
put('c_pillar_trim', strip([(-26.2, 13.96), (-28.2, 13.96), (-27.9, 17.0), (-27.2, 18.1), (-25.6, 18.1), (-26.0, 17.3)], grey), prism(round_off([(-27.55, 13.72), (-28.55, 13.72), (-28.55, 7.0), (-27.5, 7.0)], .1), 'x', 8.62, 8.72, hard))
put('grab_handle', tube('tool', [(8.0, 15.15, -8.0), (7.45, 15.55, -8.3), (7.1, 16.6, -9.95), (7.45, 16.95, -10.5)], .11, grey, sides=12))
rear = slab(round_off([(-8.3, 7.0), (8.3, 7.0), (8.3, 12.6), (7.4, 14.2), (-7.4, 14.2), (-8.3, 12.6)], .3), -28.66, .06, hard)
hump = cut(slab(rect(-7.15, -.4, 9.0, 14.1, .25), -28.6, 1.42, hard), slab(rect(-7.07, -.48, 9.08, 14.02, .2), -28.8, 1.55, hard))
cut(rear, box((-7.05, 9.1, -29), (-.5, 14.0, -28), hard))
cut(rear, box((-7.05, 6.8, -29), (-2.8, 9.2, -28), hard))   # the way of the cables down to the floor
alone('cab_back_panel', rear, hump)

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
