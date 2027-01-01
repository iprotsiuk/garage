"""The dash with what sits behind it, steering wheel and column, pedals, console, seat belts and the airbag computer.
The order of the panels follows the exploded views of Ford's manual by eye, see README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

grey = m.material('trim_grey', (.17, .17, .175), 0, .75)
dark = m.material('trim_dark', (.045, .045, .05), 0, .6)
silver_ = m.material('trim_silver', (.42, .43, .45), .5, .4)
dial = m.material('dial', (.015, .016, .02), 0, .35)
mark = m.material('mark', (.75, .77, .8), 0, .5)
needle = m.material('needle', (.75, .2, .05), 0, .5)
screen = m.material('screen', (.03, .06, .12), .1, .12)
web = m.material('belt_web', (.09, .09, .095), 0, .9)
tape = m.material('tape', (.11, .11, .12), 0, .45)
red_ = m.material('belt_button', (.55, .05, .04), 0, .5)
wire = lambda path, r=.035, mat=black, sides=8: tube('tool', path, r, mat, sides=sides)
unit = lambda v: V(*v) / np.linalg.norm(V(*v))
disc = turned

# ---- the front of the dash leans: the lower, the farther from you
TOP_, LEAN = 12.35, .2
face = lambda x, y, t=0: (x, y, -9.3 + (TOP_ - y) * LEAN - t)      # a point of the front, t out of it
OUT_ = unit((0, LEAN * -1, -1))                              # out of the front


def plate(pts, t0, t1, mat, r=.1, edge=.04):
    """A panel of the front: an outline of (x, y), from depth t0 to t1, with a soft edge."""
    P = round_off(pts, r) if r else pts
    c = np.mean(P, 0)
    k = lambda q, e: [(x + (c[0] - x) * e / max(.3, math.hypot(x - c[0], y - c[1])), y + (c[1] - y) * e / max(.3, math.hypot(x - c[0], y - c[1]))) for x, y in q]
    return loft('tool', [[face(x, y, t) for x, y in k(P, e)] for t, e in ((t0, 0), (t1 - edge, 0), (t1, edge))], mat)


def round_(x, y, profile, mat, sides=40):
    """Something turned around a line square to the front: profile of (out of the front, radius)."""
    return disc(face(x, y), OUT_, profile, mat, sides)


def vent(x, y, r=.5):
    """A round vent: its barrel, its ring, the cross of its louvres."""
    o = [hoop(face(x, y), OUT_, [(-.3, r * .9), (.0, r * .95), (.06, r * 1.04), (.1, r), (.09, r * .88), (-.3, r * .82)], silver_), hoop(face(x, y), OUT_, [(-.8, r * .8), (-.3, r * .88), (-.3, r * .82), (-.8, r * .74)], dark), round_(x, y, [(-.34, r * .84), (-.3, r * .84)], dark)]
    p = V(*face(x, y, .03))
    u = unit(np.cross(OUT_, V(1, 0, 0)))
    for k in np.linspace(-.6, .6, 5):
        h = math.sqrt(1 - k * k) * r * .82
        o.append(beam([tuple(p + u * k * r - V(h, 0, 0)), tuple(p + u * k * r + V(h, 0, 0))], .05, .03, black, 'x'))
    o.append(soft_box(tuple(p - V(.12, .2, .05)), tuple(p + V(.12, .2, .05)), .03, dark))
    return o


def vented(pts, t, x, y, r=.5):
    """A panel with a hole for its vent."""
    o, p = plate(pts, -.12, t, grey), V(*face(x, y))
    cut(o, rod(p - OUT_ * .5, p + OUT_ * .5, r * .93, grey, 40), first='MANIFOLD')
    return [o, *vent(x, y, r)]


def knob(x, y, r=.2):
    return [round_(x, y, [(.0, r * 1.25), (.05, r * 1.25), (.06, r), (.2, r * .92), (.22, r * .8), (.22, .01)], dark, 32), round_(x, y, [(.05, r * 1.28), (.07, r * 1.28)], silver_, 32)]


start('dash')
# ---- the pad on top, from the windshield to the front edge, and the frame of the panels below
side = lambda x: .1 * (abs(x) / 8.35) ** 2 * 1.5
strip = [(-5.0, 12.9), (-5.35, 12.98), (-6.2, 13.12), (-7.4, 13.16), (-8.5, 13.02), (-9.05, 12.75), (-9.38, 12.42), (-9.25, 12.3), (-8.9, 12.6), (-8.4, 12.84), (-7.4, 12.98), (-6.2, 12.96), (-5.35, 12.86), (-5.0, 12.84)]
xs = np.linspace(-8.35, 8.35, 23)
pad = loft('tool', [[(x, y - side(x), z - max(0, (z + 7.4) / 2.4) * 1.7 * max(0, (abs(x) - 6.2) / 2.15) ** 1.5) for z, y in strip] for x in xs], grey)
frame_ = [plate(rect(a, b, c, d), -.24, -.14, dark, 0, .01) for a, b, c, d in ((-8.3, 2.84, 12.2, 12.32), (5.86, 8.3, 12.2, 12.32), (-8.3, 8.3, 9.0, 9.12), (-8.3, -8.18, 9.1, 12.25), (8.18, 8.3, 9.1, 12.25), (2.72, 2.84, 9.1, 12.25), (.98, 1.1, 9.1, 12.25), (-1.46, -1.34, 9.1, 12.25), (-3.1, -2.98, 9.1, 12.25), (-6.72, -6.6, 9.1, 12.25), (5.8, 5.92, 9.1, 12.25), (-6.65, -3.05, 10.92, 11.02))]
HOOD = round_off([(2.85, 11.0), (5.85, 11.0), (5.85, 12.3), (5.6, 13.0), (5.0, 13.25), (3.7, 13.25), (3.1, 13.0), (2.85, 12.3)], .2)
cut(pad, loft('tool', [[face(x, y, t) for x, y in HOOD] for t in (-1.05, .5)], dark))
put('dash', pad, *frame_, twin=False)
put('dash_end_caps', *[loft('tool', [[(x, y, z) for z, y in round_off([(-6.9, 12.8), (-8.4, 12.75), (-9.1, 12.3), (-8.62, 9.15), (-7.6, 9.0), (-6.9, 9.8)], .25)] for x in (s * 8.33, s * 8.4)], grey) for s in (1, -1)], twin=False)

# ---- the panels of the front, left to right
panel_left = [(5.9, 9.15), (8.28, 9.15), (8.28, 12.25), (5.9, 12.25)]
put('dash_panel_left', *vented(panel_left, .05, 7.35, 11.55), *knob(7.35, 10.6, .24), plate(rect(6.55, 8.1, 9.75, 10.15), .04, .1, dark), *[plate(rect(x, x + .28, 9.84, 10.06), .09, .13, black, .03, .02) for x in (6.75, 7.2, 7.65)], twin=False)
col = [(2.86, 8.95), (5.84, 8.95), (5.84, 10.92), (5.2, 10.92), (5.0, 10.0), (3.6, 10.0), (3.4, 10.92), (2.86, 10.92)]
put('steering_column_panel', plate(col, -.12, .05, grey, .06), *[q for x in (3.2, 4.3, 5.5) for q in (round_(x, 9.1, [(.03, .07), (.08, .07), (.09, .05), (.09, .01)], black, 16),)], twin=False)
put('dash_panel_center_left', *vented(rect(1.12, 2.7, 9.0, 12.25), .06, 1.9, 11.5), *knob(1.9, 10.55, .26), plate(rect(1.35, 2.5, 9.5, 9.95), .05, .1, dark), *[plate(rect(x, x + .1, 9.56, 9.88), .09, .14, silver_, .02, .02) for x in np.linspace(1.45, 2.3, 5)], twin=False)
put('dash_panel_center_right', *vented(rect(-2.96, -1.48, 9.0, 12.25), .06, -2.22, 11.5), *[round_(-2.22, 10.55, [(.0, .3), (.06, .3), (.08, .27), (.08, .2), (.05, .2), (.05, .01)], dark, 32)], plate(rect(-2.75, -1.7, 9.5, 9.95), .05, .1, dark), twin=False)
put('dash_panel_right', *vented(rect(-8.28, -6.68, 9.15, 12.25), .05, -7.5, 11.55), plate(rect(-6.6, -3.08, 10.86, 11.04), -.1, .07, silver_, .04), twin=False)
put('airbag_cover', plate(rect(-6.58, -3.1, 11.1, 12.25), -.1, .07, grey), plate(rect(-4.2, -3.4, 11.2, 11.3), .06, .08, mark, .02, .01), twin=False)
put('glove_box', plate(rect(-6.58, -3.1, 9.12, 10.82), -.1, .07, grey), plate(rect(-5.2, -4.5, 10.3, 10.6), .06, .12, dark, .06), plate(rect(-5.08, -4.62, 10.33, 10.45), .11, .15, silver_, .04, .02), *[box((x - .04, 9.25, -8.72), (x + .04, 10.45, -8.0), dark) for x in (-6.4, -3.3)], box((-6.4, 9.2, -8.72), (-3.3, 9.28, -7.98), dark), box((-6.4, 9.2, -8.04), (-3.3, 10.45, -7.97), dark), twin=False)

# ---- gauges under their hood
H_ = HOOD
cen = V(4.35, 12.12)
ring2 = lambda t, e: [face(x + (cen[0] - x) * e, y + (cen[1] - y) * e, t) for x, y in H_]
sec = [ring2(t, e) for t, e in ((-.75, .04), (.28, .0), (.34, .03), (.28, .085), (-.3, .14), (-.75, .15))]
N_ = len(H_)
shade = m.add('tool', [at(*q) for r_ in sec for q in r_], [(k * N_ + i, k * N_ + (i + 1) % N_, (k + 1) % 6 * N_ + (i + 1) % N_, (k + 1) % 6 * N_ + i) for k in range(6) for i in range(N_)], grey)
put('gauge_hood', shade, twin=False)


def gauge(x, y, r, a0, a1, n, a):
    """A round gauge: rim, marks, needle."""
    t, u = V(1, 0, 0), unit(np.cross(OUT_, V(1, 0, 0)))
    u = u if u[1] > 0 else -u
    at_ = lambda q, k, d: tuple(V(*face(x, y, d)) + (-t * math.cos(q) + u * math.sin(q)) * k)
    o = [round_(x, y, [(-.35, r), (-.29, r * 1.05), (-.27, r * 1.02), (-.3, r * .96)], silver_, 48)]
    for q in np.radians(np.linspace(a0, a1, n)):
        o.append(beam([at_(q, r * .78, -.285), at_(q, r * .93, -.285)], .018 if r < .3 else .025, .008, mark, 'z'))
    return o + [beam([at_(np.radians(a), -r * .12, -.27), at_(np.radians(a), r * .8, -.27)], .03, .012, needle, 'z'), round_(x, y, [(-.29, r * .14), (-.25, r * .13), (-.25, .01)], black, 20)]


k_ = lambda e: [(x + (cen[0] - x) * e, y + (cen[1] - y) * e) for x, y in H_]
cl = [loft('tool', [[face(x, y, t) for x, y in k_(.17)] for t in (-.65, -.34)], black), loft('tool', [[face(x, y, t) for x, y in k_(.175)] for t in (-.34, -.33)], dial), *gauge(3.6, 11.72, .46, -40, 220, 15, 20), *gauge(5.1, 11.72, .46, -40, 220, 17, 205), plate(rect(4.14, 4.56, 11.35, 12.05), -.34, -.3, screen, .04, .01)]
cl += [q for i, x in enumerate((3.62, 4.1, 4.6, 5.08)) for q in gauge(x, 12.52, .165, 20, 160, 5, (60, 90, 100, 75)[i])] + [*plug(tuple(V(*face(4.35, 12.2, -.65))), tuple(-OUT_), (0, 1, 0), .34, .18, .2)]
put('gauges', *cl, twin=False)

# ---- the middle: radio with its screen, and the controls of the heater
rad = [plate(rect(-1.34, .98, 10.66, 12.25), -.1, .09, dark), plate(rect(-.92, .56, 11.2, 11.98), .08, .11, screen, .05, .02), *knob(-1.1, 11.0, .13), *knob(.74, 11.0, .13), box((-1.12, 10.95, -8.95), (.76, 12.1, -8.15), zinc), *[plate(rect(x, x + .17, 11.25 + .24 * k, 11.42 + .24 * k), .08, .12, silver_, .03, .02) for x in (-1.24, .66) for k in range(3)], *[plate(rect(-.8 + .24 * k, -.62 + .24 * k, 10.84, 10.98), .08, .12, silver_, .03, .02) for k in range(6)], *[rib for rib in (plate(rect(-.35, .0, 12.06, 12.15), .08, .1, mark, .02, .01),)]]
put('radio', *rad, *plug((-.6, 11.6, -8.15), (0, 0, 1), (0, 1, 0), .4, .2, .22), *plug((.3, 11.6, -8.15), (0, 0, 1), (0, 1, 0), .24, .16, .22), twin=False)
put('climate_controls', plate(rect(-1.34, .98, 8.95, 10.6), -.1, .09, dark), *knob(-.95, 10.2, .22), *knob(.59, 10.2, .22), *knob(-.95, 9.5, .22), *knob(.59, 9.5, .22), *[plate(rect(-.6 + .3 * k, -.36 + .3 * k, 9.32 + .3 * j, 9.54 + .3 * j), .08, .13, black, .03, .02) for k in range(3) for j in range(4)], box((-1.1, 9.15, -8.85), (.74, 10.45, -8.5), black), *plug((-.18, 9.8, -8.5), (0, 0, 1), (0, 1, 0), .3, .16, .2), twin=False)
put('dash_tray', loft('tool', [[(x, 13.1 + h, z) for x, z in round_off(rect(-1.25, .95, -8.3, -7.1), .15)] for h in (.02, .1)], dark), *[box((x, 13.19, -8.2), (x + .05, 13.215, -7.2), black) for x in np.linspace(-1.05, .7, 9)], twin=False)

# ---- the beam across the cab, with its feet, and the passenger's airbag
BY, BZ = 10.72, -8.0
way = [(8.2, BY, BZ), (6.5, BY, BZ), (5.9, 11.1, BZ), (5.4, 11.3, -7.95), (3.3, 11.3, -7.95), (2.8, 11.1, BZ), (2.3, BY, BZ), (-8.2, BY, BZ)]
foot = lambda s, x: [beam([(x, BY - .1, BZ), (x + s * .05, 9.4, BZ - .05), (x + s * .25, 8.7, -8.25), (x + s * .3, 7.9, -8.3), (x + s * .3, 7.55, -8.3)], .28, .07, zinc, 'z'), *[q for y in (7.7, 8.0) for q in bolt((x + s * .33, y, -8.34), (0, 0, -1), .055, .15, zinc)], *[q for y in (BY - .15, BY - .5) for q in bolt((x, y, BZ - .05 - .0), (0, 0, -1), .055, .15, zinc)]]
put('dash_beam', tube('tool', way, .2, zinc, sides=20), *[box((min(s * 8.14, s * 8.35), 9.3, -8.45), (max(s * 8.14, s * 8.35), 12.1, -7.3), zinc) for s in (1, -1)], *[beam([(x, 11.3 if 2.8 < x < 5.9 else BY, -7.95), (x, 12.3, -7.6), (x, 12.85, -6.7)], .2, .06, zinc, 'x') for x in (6.1, 2.55, -6.3)], twin=False)
put('dash_beam_feet', *foot(1, 1.55), *foot(-1, -1.75), twin=False)
put('dash_beam_bolts', *[q for s, ys in ((1, ((9.6, -7.6), (10.3, -7.5), (11.6, -7.5))), (-1, ((9.8, -7.5), (11.4, -7.5)))) for y, z in ys for q in bolt((s * 8.14, y, z), (-s, 0, 0), .07, .35, zinc)], twin=False)
put('passenger_airbag', rounded((-6.3, 11.25, -9.0), (-3.4, 12.1, -8.35), .15, zinc, 'x'), *[box((x, 11.0, -8.6), (x + .2, 11.3, -8.3), zinc) for x in (-6.0, -4.95, -3.9)], rod((-5.6, 11.68, -8.3), (-4.1, 11.68, -8.3), .24, zinc, 24), *[q for x in (-5.9, -4.85, -3.8) for q in bolt((x, 11.06, -8.6), (0, 0, -1), .05, .15, zinc)], *[q for x in (-5.75, -3.95) for q in plug((x, 11.68, -8.3), (1 if x > -5 else -1, 0, 0), (0, 1, 0), .12, .1, .16)], twin=False)

# ---- the wiring of the dash
trunk = [(8.05, 8.55, -6.5), (8.0, 9.3, -7.2), (7.8, 10.1, -7.85), (6.9, 10.35, -8.1), (5.6, 10.25, -8.1), (5.05, 9.88, -8.1), (3.55, 9.88, -8.1), (3.0, 10.3, -8.15), (1.4, 10.4, -8.2), (-1.6, 10.42, -8.2), (-3.2, 10.48, -8.33), (-6.6, 10.48, -8.33), (-7.75, 10.0, -7.95), (-7.95, 9.2, -7.3), (-8.0, 8.7, -6.7), (-7.95, 8.5, -6.3)]
L_ = face(4.35, 12.2, -.9)
har = [tube('tool', trunk, .11, black, sides=14), *[rod(V(*a) + (V(*b) - V(*a)) * .5, V(*a) + (V(*b) - V(*a)) * .5 + unit(V(*b) - V(*a)) * .09, .13, tape, 14) for a, b in zip(trunk[2:-3], trunk[3:-2])], wire([(2.55, 10.4, -8.16), (2.5, 11.4, -8.35), (2.75, 12.1, -8.3), (3.8, 12.3, -8.25), L_], .05), wire([(-.9, 10.42, -8.2), (-.8, 10.9, -7.75), (-.6, 11.6, -7.75), (-.6, 11.6, -7.9)], .06), wire([(.9, 10.4, -8.2), (.95, 11.0, -7.8), (.4, 11.6, -7.75), (.3, 11.6, -7.9)], .05), wire([(.3, 10.4, -8.2), (.1, 10.1, -8.15), (-.18, 9.8, -8.22)], .05), wire([(-3.5, 10.58, -8.28), (-3.3, 11.1, -8.1), (-3.5, 11.68, -8.25), (-3.72, 11.68, -8.3)], .03), wire([(-6.5, 10.58, -8.28), (-6.45, 11.2, -8.0), (-6.25, 11.68, -8.2), (-5.98, 11.68, -8.3)], .03), wire([(7.35, 10.25, -7.98), (7.35, 10.4, -8.4), face(7.35, 10.6, -.3), face(7.35, 10.6, .0)], .04), wire([(1.9, 10.4, -8.2), (1.9, 10.45, -8.5), face(1.9, 10.55, .0)], .04), wire([(3.3, 10.38, -8.15), (3.15, 9.6, -8.2), (3.2, 9.15, -8.42), (3.2, 9.06, -8.5)], .05)]
har += [soft_box((7.9, 8.2, -6.75), (8.2, 8.6, -6.3), .04, plug_black), soft_box((7.9, 7.85, -6.7), (8.15, 8.18, -6.35), .04, plug_grey), soft_box((-8.1, 8.2, -6.45), (-7.8, 8.55, -6.1), .04, plug_grey)]
put('dash_harness', *har, twin=False)
put('obd_connector', prism([(2.88, 8.72), (3.52, 8.72), (3.44, 9.0), (2.96, 9.0)], 'z', -8.78, -8.45, plug_black), prism([(2.95, 8.77), (3.45, 8.77), (3.39, 8.95), (3.01, 8.95)], 'z', -8.79, -8.7, dark), box((2.8, 8.98, -8.62), (3.6, 9.03, -8.45), zinc), twin=False)

# ---- steering wheel and column
WH = V(4.3, 11.65, -11.05)
tilt = unit((0, .5, -1))
a_, b_ = V(1, 0, 0), np.cross(tilt, V(1, 0, 0))
b_ = b_ if b_[1] > 0 else -b_
on = lambda x, y, t=0: tuple(WH + a_ * x + b_ * y + tilt * t)
ringw = [on(1.9 * math.cos(q), 1.9 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 56, endpoint=False)]
verts, faces = [], []
for i, p in enumerate(ringw):
    e = (V(*p) - WH) / 1.9
    for k in range(12):
        q = 2 * math.pi * k / 12
        verts.append(at(*(V(*p) + e * math.cos(q) * .165 + tilt * math.sin(q) * .19)))
        faces.append((i * 12 + k, i * 12 + (k + 1) % 12, (i + 1) % 56 * 12 + (k + 1) % 12, (i + 1) % 56 * 12 + k))
spoke = lambda P, w: beam([on(*q) for q in P], w, .14, dark, 'x')
slab = lambda P, t0, t1, mat, r=.1: loft('tool', [[on(x, y, t) for x, y in round_off(P, r)] for t in (t0, t1)], mat)
wheel_ = [m.add('tool', verts, faces, black)] + [slab([(s * .6, .25), (s * 1.8, .2), (s * 1.82, -.2), (s * 1.5, -.55), (s * .6, -.55)][::s], -.2, -.06, dark) for s in (1, -1)] + [slab([(s * .25, -.5), (s * .6, -.5), (s * 1.05, -1.5), (s * .8, -1.68)][::s], -.2, -.06, silver_, .06) for s in (1, -1)]
wheel_ += [slab(rect(s * 1.12 - .17, s * 1.12 + .17, -.36 + .17 * k, -.22 + .17 * k), -.07, -.01, black, .03) for s in (1, -1) for k in range(3)]
wheel_ += [disc(WH - tilt * .3, tilt, [(0, .5), (.05, .72), (.14, .72)], dark, 36)]
put('steering_wheel', *wheel_, twin=False)
bag = [(-.72, .5), (.72, .5), (.82, .1), (.62, -.55), (.3, -.8), (-.3, -.8), (-.62, -.55), (-.82, .1)]
put('driver_airbag', loft('tool', [[on(x * k, y * k, t) for x, y in round_off(bag, .15)] for t, k in ((-.16, .96), (.02, 1), (.1, .96), (.15, .8))], black), loft('tool', [[on(.24 * math.cos(q), .1 * math.sin(q), t) for q in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for t in (.14, .165)], silver_), twin=False)
put('steering_wheel_bolt', *bolt(WH - tilt * .2, tilt, .11, .4, steel), twin=False)
put('clockspring', disc(WH - tilt * .62, tilt, [(0, .62), (.2, .62), (.22, .5), (.3, .5), (.31, .2)], black, 40), *plug(WH - tilt * .5 + V(-.35, -.5, 0), tuple(-b_), (1, 0, 0), .2, .12, .18), twin=False)
CO = WH - tilt * .6
put('column_cover', loft('tool', [[tuple(CO - tilt * t + a_ * x * k + b_ * y * k) for x, y in round_off([(-.72, .55), (.72, .55), (.78, -.3), (.5, -.62), (-.5, -.62), (-.78, -.3)], .18)] for t, k in ((0, 1), (.9, .98), (1.3, .84))], dark), twin=False)
put('wiper_lever', tube('tool', [CO - tilt * .35 + a_ * .7, CO - tilt * .3 + a_ * 1.2 + b_ * .05, CO - tilt * .2 + a_ * 1.9 + b_ * .15], [.07, .075, .1], black), rod(CO - tilt * .2 + a_ * 1.86 + b_ * .15, CO - tilt * .17 + a_ * 2.05 + b_ * .17, .12, dark, 20), twin=False)
put('ignition_lock', disc(CO - tilt * .75 - a_ * .72 - b_ * .05, -a_, [(0, .24), (.14, .22), (.16, .17), (.2, .17), (.21, .01)], silver_, 28), box(tuple(CO - tilt * .75 - a_ * .95 - b_ * .05 - V(.0, .1, .02)), tuple(CO - tilt * .75 - a_ * .9 - b_ * .05 + V(.02, .1, .02)), steel), twin=False)
E0, E1 = CO - tilt * 1.4, V(4.74, 8.97, -5.06)
mid = CO - tilt * 3.3
put('steering_column', rod(WH - tilt * .55, WH - tilt * .2, .13, steel, 24), tube('tool', [CO - tilt * .2, E0, mid], [.3, .3, .26], zinc, sides=24), box(mid + tilt * 1.5 + V(-.5, .2, -.2), mid + tilt * 1.5 + V(.5, .42, .5), zinc), box(mid + tilt * 1.5 + V(-.3, .15, .45), mid + tilt * 1.5 + V(.3, .95, 1.1), zinc), *[q for x in (-.4, .4) for z in (-.08, .38) for q in nut(mid + tilt * 1.5 + V(x, .2, z), (0, -1, 0), .05, .09, .09)], tube('tool', [mid + tilt * .1, mid - tilt * .35, E1 + unit(mid - E1) * .5, E1], [.12, .12, .1, .14], steel, .15, sides=18), disc(mid - tilt * .25, tilt, [(-.18, .17), (.18, .17)], steel, 20), twin=False)

# ---- pedals
put('brake_pedal', soft_box((3.5, 8.1, -7.35), (4.3, 8.7, -7.15), .06, rubber), *[box((3.56, 8.2 + .12 * k, -7.38), (4.24, 8.25 + .12 * k, -7.34), rubber) for k in range(4)], tube('tool', [(3.9, 8.45, -7.1), (3.85, 9.0, -6.75), (3.82, 9.8, -6.35), (3.95, 11.0, -5.9)], .08, steel, .2), *[box((x, 10.55, -6.2), (x + .05, 11.25, -5.02), zinc) for x in (3.68, 4.95)], box((3.63, 10.5, -5.08), (5.05, 11.3, -5.02), zinc), rod((3.66, 11.0, -5.9), (5.04, 11.0, -5.9), .06, steel, 16), rod((3.9, 10.5, -6.08), (4.7, 10.72, -5.0), .06, steel, 12), *plug((5.0, 10.75, -5.9), (1, 0, 0), (0, 1, 0), .15, .12, .2), twin=False)
put('accelerator_pedal', soft_box((2.68, 7.6, -7.3), (3.16, 8.7, -7.1), .06, rubber), *[box((2.72, 7.72 + .12 * k, -7.33), (3.12, 7.76 + .12 * k, -7.29), rubber) for k in range(8)], tube('tool', [(2.92, 8.2, -7.1), (2.9, 8.9, -6.7), (2.85, 9.5, -6.2), (2.8, 9.9, -5.7)], .08, black, .2), loft('tool', [[(x, y, z) for z, y in round_off([(-5.05, 9.35), (-5.95, 9.45), (-6.1, 10.0), (-5.7, 10.4), (-5.05, 10.45)], .12)] for x in (2.62, 3.05)], black), box((2.4, 9.3, -5.1), (3.25, 10.5, -5.03), black), *plug((2.85, 10.3, -5.75), (0, .6, -.8), (1, 0, 0), .2, .14, .22), twin=False)
put('accelerator_pedal_bolts', *[q for x, y in ((2.5, 10.38), (3.15, 10.38), (2.5, 9.42)) for q in bolt((x, y, -5.1), (0, 0, -1), .07, .25, zinc)], twin=False)

# ---- console: tray and cup holders in front, the shifter beside them, the box with the armrest behind
base_ = soft_box((-1.5, 8.3, -17.4), (1.5, 10.5, -12.6), .15, grey)
mid_ = loft('tool', [[(x, y, z) for z, y in round_off([(-8.75, 7.9), (-12.7, 7.9), (-12.7, 9.95), (-11.6, 9.8), (-9.2, 9.35), (-8.75, 9.2)], .12)] for x in (-1.3, 1.3)], grey)
cups = [(-.62, -10.35), (-.62, -11.5)]
slope = lambda z: 9.35 + (-9.2 - z) * .19
for x, z in cups:
    cut(mid_, rod((x, 8.9, z), (x, 11, z), .46, dark, 32), first='MANIFOLD')
put('console', base_, mid_, *[hoop((x, slope(z) + .02, z), (0, 1, 0), [(-.14, .47), (.05, .52), (.09, .5), (.07, .45), (-.14, .44)], silver_) for x, z in cups], *[disc((x, 8.9, z), (0, 1, 0), [(0, .46), (.03, .46)], dark, 32) for x, z in cups], loft('tool', [[(x, slope(z) + h, z) for x, z in round_off(rect(-1.1, 1.1, -9.75, -9.0), .12)] for h in (.0, .06)], dark), twin=False)
put('armrest', loft('tool', [[(x * k, y, -15 + (z + 15) * k) for x, z in round_off(rect(-1.52, 1.52, -17.45, -12.55), .25)] for y, k in ((10.52, 1), (10.85, 1), (11.0, .95))], dark), box((-.3, 10.5, -12.6), (.3, 10.75, -12.45), black), twin=False)
SH = V(.65, slope(-10.9), -10.9)
put('shift_lever', loft('tool', [[(x, slope(z) + h, z) for x, z in round_off(rect(.25, 1.05, -11.75, -10.05), .1)] for h in (.0, .05)], silver_), loft('tool', [[(x, slope(z) + h, z) for x, z in round_off(rect(.4, .9, -11.6, -10.2), .08)] for h in (.03, .07)], black), rod(SH + V(0, -.8, .1), SH + V(0, .6, -.05), .09, steel, 18), loft('tool', [[tuple(SH + V(x * k, h, -.05 + z * k)) for x, z in round_off(rect(-.22, .22, -.38, .3), .14)] for h, k in ((.45, .55), (.6, .9), (.85, 1), (1.0, .9), (1.06, .6))], black), box(SH + V(-.25, -1.2, -.5), SH + V(.3, -.75, .5), black), box(SH + V(-.02, -1.1, -.75), SH + V(.2, -.85, -.45), zinc), twin=False)
RC = V(0, 8.62, -14.7)
put('airbag_computer', rounded(tuple(RC + V(-.55, .03, -.6)), tuple(RC + V(.55, .4, .6)), .08, alu), box(RC + V(-.75, .0, -.55), RC + V(.75, .05, .55), alu), *[q for x, z in ((-.66, -.45), (.66, -.45), (-.66, .45)) for q in bolt(RC + V(x, .05, z), (0, 1, 0), .06, .2, zinc)], *plug(RC + V(-.25, .2, .6), (0, 0, 1), (0, 1, 0), .4, .22, .3), *plug(RC + V(.28, .2, .6), (0, 0, 1), (0, 1, 0), .3, .22, .3), twin=False)
wires = [RC + V(0, .2, 1.05), RC + V(0, .15, 2.2), (.2, 8.75, -11.9), (.15, 8.68, -9.2), (-.2, 8.75, -8.5), (-.5, 9.4, -8.3), (-.5, 10.35, -8.2)]
put('airbag_computer_wires', wire(wires, .07, black, 12), *[wire([RC + V(x, .2, .98), RC + V(x * .5, .2, 1.15), RC + V(0, .18, 1.5)], .05) for x in (-.25, .28)], twin=False)

# ---- seat belts
strap = lambda P, w=.46: ribbon(P, w, .035, web)
put('front_seat_belt', soft_box((8.54, 7.25, -17.3), (8.88, 8.15, -16.7), .06, black), rod((8.71, 7.7, -17.42), (8.71, 7.7, -16.58), .16, zinc, 24), *bolt((8.54, 7.35, -17.0), (-1, 0, 0), .07, .3, zinc), strap([(8.66, 8.1, -17.0), (8.66, 10.5, -17.0), (8.38, 11.2, -17.0), (8.3, 12.9, -17.05), (8.02, 15.2, -17.15)]), strap([(7.98, 15.15, -17.13), (8.22, 12.5, -16.95), (8.3, 9.5, -16.6), (8.34, 7.6, -16.1)]), soft_box((7.92, 15.05, -17.42), (8.1, 15.4, -16.88), .05, black), rod((8.0, 15.3, -17.15), (8.3, 15.32, -17.15), .09, steel, 16), box((8.28, 10.3, -16.85), (8.42, 10.75, -16.55), steel), soft_box((8.24, 10.7, -16.95), (8.44, 11.0, -16.5), .04, black), *bolt((8.35, 7.5, -16.1), (-1, 0, 0), .07, .1, zinc))
put('front_belt_buckle', tube('tool', [(1.82, 9.0, -16.6), (1.78, 9.45, -16.55), (1.75, 9.9, -16.4)], .07, black, .15), soft_box((1.62, 9.85, -16.62), (1.86, 10.7, -16.22), .06, black), box((1.66, 10.68, -16.55), (1.82, 10.73, -16.3), red_), *bolt((1.84, 9.0, -16.6), (-1, 0, 0), .07, .25, zinc), box((1.84, 8.85, -16.75), (2.1, 9.15, -16.45), zinc))
put('rear_belt_buckles', *[q for x in (-3.4, -1.0, 1.0, 3.4) for q in (tube('tool', [(x, 9.9, -25.3), (x, 10.35, -25.15), (x, 10.6, -25.0)], .07, black, .15), soft_box((x - .18, 10.5, -25.15), (x + .18, 11.2, -24.9), .05, black), box((x - .13, 11.18, -25.1), (x + .13, 11.23, -24.95), red_))], twin=False)

# ---- at the roof
put('inside_mirror', disc((0, 16.9, -9.52), (0, -.5, -1), [(0, .2), (.08, .2), (.1, .12)], black, 24), tube('tool', [(0, 16.85, -9.6), (0, 16.6, -9.95), (0, 16.3, -10.05)], .06, black, .1), soft_box((-1.2, 15.95, -10.25), (1.2, 16.65, -10.02), .1, black), box((-1.1, 16.03, -10.27), (1.1, 16.57, -10.24), m.material('mirror_glass', (.7, .74, .78), .9, .08)), twin=False)
print({k: len(v) for k, v in groups.items()})
for g in groups:
    finish(g)
