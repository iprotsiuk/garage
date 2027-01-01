"""The insides of the doors: trim panels, handles and switches, speakers, window regulators, latches with their rods and cables, hinges and wires.
What sits where follows the exploded views of Ford's manual by eye, see README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

grey = m.material('trim_grey', (.17, .17, .175), 0, .75)
dark = m.material('trim_dark', (.045, .045, .05), 0, .6)
cloth = m.material('cloth', (.1, .1, .105), 0, .95)
silver_ = m.material('trim_silver', (.42, .43, .45), .5, .4)
film = m.material('watershield', (.5, .52, .54), 0, .6)
cone = m.material('speaker_cone', (.07, .07, .075), 0, .85)
mark = m.material('mark', (.75, .77, .8), 0, .5)
red_ = m.material('reflector', (.5, .03, .03), .1, .3)
cut = lambda a, b: shapes.cut(a, b, first='MANIFOLD')
wire = lambda path, r=.035, mat=black, sides=8: tube('tool', path, r, mat, sides=sides)
disc = turned
IN, OUT_ = (-1, 0, 0), (1, 0, 0)
ellipse = lambda c, a, b, n=40: [(c[0] + a * math.cos(q), c[1] + b * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def slab(outline, x0, x1, mat, edge=.07):
    """A panel toward the seats: from x0 at the door to x1, with a soft edge."""
    return loft('tool', [[(x, y, z) for z, y in P] for x, P in ((x0, outline), (x1 + edge, outline), (x1, inset(outline, edge)))], mat)


def ring(c, a, b, x0, x1, t, mat):
    """An oval ring on the trim panel."""
    o, n = [], 44
    for q in np.linspace(0, 2 * math.pi, n, endpoint=False):
        o.append([(x, c[1] + (b - d) * math.sin(q), c[0] + (a - d) * math.cos(q)) for x, d in ((x0, 0), (x1, 0), (x1, t), (x0, t))])
    return m.add('tool', [at(*p) for r in o for p in r], [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) % n * 4 + (k + 1) % 4, (i + 1) % n * 4 + k) for i in range(n) for k in range(4)], mat)


def door(w, hinge, rails, drum, handle, arm, pocket, outline, upper):
    """One door of the left side; `put` adds its twin. hinge: z of its front edge. rails: z of the regulator's two rails, drum: which one carries the motor.
    handle: z of the inner handle. arm, pocket: z from and to."""
    end, spk = DOOR_END[w], SPEAKER[w]
    front = w == 'front'
    n = lambda s: f'{s}_{w}'

    # ---- the trim panel with its armrest, map pocket and the grille of the speaker
    base = slab(outline, 8.9, 8.66, grey)
    cut(base, prism(ellipse(spk, .74, .98), 'x', 8, 9.5))
    cut(base, prism(round_off(rect(handle - .62, handle + .62, 11.42, 12.12), .15), 'x', 8, 9.5))
    rest = loft('tool', [[(x, y, z) for x, y in round_off([(8.7, 10.35), (8.7, 11.12), (8.32, 11.12), (8.26, 11.0), (8.32, 10.72), (8.55, 10.4)], .05)] for z in (arm[0], arm[1])], dark)
    cup = (arm[0] + .55, arm[0] + 1.75) if front else (arm[0] + .35, arm[0] + 1.35)
    cut(rest, box((8.38, 10.75, cup[0]), (8.62, 11.3, cup[1]), dark))
    bin_ = slab(round_off(rect(*pocket, 7.35, 8.75), .2), 8.68, 8.42, grey)
    cut(bin_, box((8.5, 7.5, pocket[0] + .12), (8.64, 9, pocket[1] - .12), grey))
    grille = [ring(spk, .8, 1.05, 8.68, 8.6, .07, silver_)]
    for k in np.linspace(-.82, .82, 13):
        h = .74 * math.sqrt(max(0, 1 - (k / .98) ** 2))
        grille.append(box((8.64, spk[1] + k - .022, spk[0] - h), (8.67, spk[1] + k + .022, spk[0] + h), dark))
    screws = [q for z in ((end + 2.2, hinge - 2.2) if front else (end + 1.6, (end + hinge) / 2, hinge - 1.2)) for q in (disc((8.66, 7.22, z), IN, [(0, .09), (.03, .08), (.04, .03)], black, 16),)]
    insert = slab(round_off(upper, .15), 8.68, 8.58, cloth, .06)
    cut(insert, prism(round_off(rect(handle - .72, handle + .72, 11.32, 12.22), .15), 'x', 8, 9.5))
    o = [base, rest, bin_, insert, *grille, *screws, box((8.63, 7.25, end + .95), (8.67, 7.5, end + 1.7), red_)]
    if front:
        cut(base, prism(ellipse((-7.35, 12.0), .24, .24, 28), 'x', 8, 9.5))
        o += [hoop((8.66, 12.0, -7.35), IN, [(-.02, .29), (.05, .27), (.05, .22), (-.02, .21)], silver_, 32), *[box((8.64, 12.0 + k - .012, -7.35 - h), (8.67, 12.0 + k + .012, -7.35 + h), dark) for k in np.linspace(-.17, .17, 7) for h in (math.sqrt(.24 ** 2 - k * k),)]]
    put(f'door_{w}_card', *o)

    # ---- the handle inside, and the switches in the armrest
    put(n('inside_handle'), *[box(a, b, silver_) for a, b in (((8.6, 11.38, handle - .68), (8.66, 11.46, handle + .68)), ((8.6, 12.08, handle - .68), (8.66, 12.16, handle + .68)), ((8.6, 11.46, handle - .68), (8.66, 12.08, handle - .6)), ((8.6, 11.46, handle + .6), (8.66, 12.08, handle + .68)))],
        box((8.84, 11.44, handle - .62), (8.89, 12.1, handle + .62), dark), soft_box((8.62, 11.62, handle - .5), (8.7, 11.96, handle + .42), .03, silver_), box((8.68, 11.7, handle + .2), (8.86, 11.86, handle + .4), dark), *bolt((8.84, 11.56, handle - .25), IN, .05, .1, zinc),
        soft_box((8.66, 11.5, handle - .55), (8.74, 11.64, handle - .35), .02, dark))
    for s, more in ((1, '') , (-1, '_r')):
        master = front and s > 0
        z1 = arm[1] - .2
        z0 = z1 - (1.9 if master else 1.35 if front else .8)
        X = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        bx = lambda a, b, mat: box((X(a[0], b[0])[0], a[1], a[2]), (X(a[0], b[0])[1], b[1], b[2]), mat)
        keys = [(z0 + .22 + .3 * k, x) for k in range(2) for x in (8.43, 8.57)] if master else [(z0 + .35, 8.5)]
        q = [bx((8.35, 11.11, z0), (8.67, 11.16, z1), dark), *[bx((x - .05, 11.15, z - .09), (x + .05, 11.2, z + .11), silver_) for z, x in keys], *[bx((x - .012, 11.2, z - .03), (x + .012, 11.205, z + .03), mark) for z, x in keys]]
        if front:                                            # the lock switch, and on the driver's side the one for the mirrors
            q += [bx((8.43, 11.15, z0 + .85), (8.57, 11.2, z0 + 1.05), silver_)]
        if master:
            q += [disc((s * 8.5, 11.15, z1 - .35), (0, 1, 0), [(0, .13), (.05, .12), (.06, .05)], silver_, 24)]
        q += [bx((8.42, 10.86, z0 + .1), (8.6, 11.11, z1 - .25), black), *plug((s * 8.51, 10.86, (z0 + z1) / 2), (0, -1, 0), (0, 0, 1), .2, .14, .2)]
        put(f'window_switch_{w}{more}', *q, twin=False)

    # ---- behind the trim panel
    sheet_ = prism(inset(outline, .25), 'x', 8.905, 8.92, film)
    cut(sheet_, prism(ellipse(spk, .85, 1.1), 'x', 8, 9.5))
    cut(sheet_, prism(round_off(rect(handle - .5, handle + .5, 11.45, 12.1), .1), 'x', 8, 9.5))
    put(n('watershield'), sheet_)
    cy, cz = spk[1], spk[0]
    oval = lambda x, k: [(x, cy + 1.0 * k * math.sin(a), cz + .76 * k * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
    put(n('door_speaker'), ring(spk, .88, 1.12, 9.0, 8.94, .2, black), loft('tool', [oval(x, k) for x, k in ((8.96, .9), (8.97, .8), (9.12, .42), (9.13, .02))], cone), loft('tool', [oval(x, k) for x, k in ((8.985, .94), (9.0, .92), (9.2, .5), (9.21, .4))], black), disc((9.2, cy, cz), OUT_, [(0, .36), (.16, .36), (.18, .3)], steel, 32),
        disc((9.1, cy, cz), IN, [(0, .2), (.05, .15), (.08, .02)], black, 24), *[q for a, b in ((-.58, -.8), (.58, -.8), (.58, .8), (-.58, .8)) for q in bolt((8.94, cy + b, cz + a), IN, .045, .15, zinc)])
    if front:
        put('door_tweeter', disc((8.72, 12.0, -7.35), OUT_, [(0, .21), (.1, .2), (.14, .12)], black, 28), disc((8.72, 12.0, -7.35), IN, [(0, .12), (.03, .08), (.04, .01)], cone, 20), box((8.74, 11.66, -7.43), (8.79, 12.34, -7.27), black), *[q for y in (11.71, 12.29) for q in bolt((8.79, y, -7.35), OUT_, .035, .1, zinc)], wire([(8.84, 11.9, -7.35), (8.87, 11.6, -7.5), (8.87, 11.3, -7.7)], .02))

    # ---- the window regulator: two rails, a cable around both, a drum with the motor on one of them
    R, Y = [], (6.45, 12.35)
    for z in rails:
        R += [ribbon([(9.28, Y[0], z), (9.27, 9.4, z), (9.28, Y[1], z)], .3, .035, steel), *[box((9.24, Y[0], z + a), (9.33, Y[1], z + a + .035), steel) for a in (-.17, .135)]]
        R += [q for y in Y for q in (disc((9.24, y, z), OUT_, [(0, .2), (.03, .2), (.05, .16), (.08, .16), (.1, .2), (.13, .2)], white, 28), box((9.25, y - .16, z - .22), (9.27, y + .16, z + .22), steel))]
        R += [box((9.22, 11.62, z - .2), (9.56, 11.85, z + .2), white), box((9.36, 11.58, z - .24), (9.41, 11.95, z + .24), steel), box((9.51, 11.58, z - .24), (9.56, 11.95, z + .24), steel), *bolt((9.36, 11.75, z), IN, .055, .22, zinc)]      # holds the glass, here with the window up
        R += [ribbon([(9.27, y, z), (9.2, y, z), (9.11, y, z)], .26, .05, steel) for y in (11.2, 6.75)]
    D = V(9.24, 9.95, drum)
    f = 1 if drum < sum(rails) / 2 else -1                   # the side the other rail is on
    other = rails[1] if drum == rails[0] else rails[0]
    R += [disc(D, IN, [(-.02, .36), (0, .36), (.1, .34), (.12, .2)], black, 36), box(D + V(-.06, -.5, -.3), D + V(0, .5, .3), black)]
    R += [wire([D + V(.02, k * .36, 0), (9.3, 9.95 + k * 1.2, drum), (9.3, 9.95 + k * 2.2 + (.05 if k > 0 else -1.1), drum)], .022, steel, 6) for k in (1, -1)]
    R += [wire([D + V(.0, .2, f * .34), D + V(.02, .95, f * .8), (9.28, 12.0, (drum + other) / 2), (9.27, 12.35, other - f * .6), (9.27, 12.5, other - f * .05)], .04, black, 10)]
    R += [wire([D + V(.0, -.25, f * .33), D + V(.02, -1.2, f * .9), (9.28, 7.0, (drum + other) / 2), (9.27, 6.45, other - f * .7), (9.27, 6.3, other - f * .05)], .04, black, 10)]
    R += [wire([(9.3, 12.3, other), (9.3, 6.5, other)], .022, steel, 6)]
    put(n('window_regulator'), *R)
    M = D + V(-.02, 0, f * .5)
    put(n('window_motor'), rod(M + V(0, .12, 0), M + V(0, -.95, 0), .19, steel, 28), rod(M + V(0, -.95, 0), M + V(0, -1.02, 0), .1, steel, 20), soft_box(M + V(-.14, .05, -.72), M + V(.1, .5, .24), .05, black), soft_box(M + V(-.13, .2, .16), M + V(.13, .62, .5), .04, black), *plug(M + V(0, .42, .5), (0, 0, 1), (1, 0, 0), .2, .15, .2),
        *[q for a, b in ((.22, -.66), (.42, -.4), (.1, .12)) for q in bolt(M + V(.1, a, b), OUT_, .035, .2, zinc)])
    face = [(11.2, rails[0]), (11.2, rails[1]), *(() if front else ((6.75, rails[0]),)), (10.55, drum)]
    nuts = [(6.75, z) for z in rails if (6.75, z) not in face]
    put(n('regulator_bolts'), *[q for y, z in face for q in bolt((8.99, y, z), IN, .065, .2, zinc)], *[q for y, z in nuts for q in (tube('tool', [(8.99, y, z), (8.9, y, z)], .085, zinc, sides=6), rod((9.12, y, z), (8.87, y, z), .04, zinc, 12))])

    # ---- the latch at the rear edge, what pulls it, and its catch on the post
    e = end + .25
    body = soft_box((9.14, 9.72, e), (9.62, 11.12, e + .5), .05, black)
    cut(body, box((9.0, 10.3, e - .1), (9.5, 10.6, e + .3), black))
    put(n('door_latch'), body, box((9.6, 9.72, e - .02), (9.66, 11.12, e + .25), steel), soft_box((9.2, 9.35, e + .1), (9.5, 9.75, e + .55), .04, black), disc((9.42, 10.28, e + .18), (0, 0, 1), [(-.05, .14), (.03, .14)], steel, 20), *plug((9.3, 9.9, e + .5), (0, 0, 1), (1, 0, 0), .2, .15, .2),
        box((9.55, 11.05, e + .28), (9.66, 11.2, e + .42), plastic))
    put(n('latch_bolts'), *[q for x, y in ((9.3, 10.98), (9.55, 10.98), (9.45, 9.9)) for q in bolt((x, y, end + .03), (0, 0, -1), .055, .3, zinc)])
    hz = end + 1.35
    put(n('latch_rods'), wire([(9.72, 11.86, hz - .65), (9.66, 11.7, hz - .65), (9.64, 11.4, hz - .68), (9.6, 11.1, e + .36)], .025, zinc), wire([(9.2, 10.95, e + .42), (9.2, 11.6, e + .5), (9.12, 12.3, e + .62), (8.86, 12.9, e + .7), (8.82, 13.25, e + .7)], .028, zinc), rod((8.82, 13.2, e + .7), (8.82, 13.62, e + .7), .055, black, 14), *[box((9.57, y - .05, z - .05), (9.67, y + .05, z + .05), blue_clip) for y, z in ((11.14, e + .36),)])
    C = [(8.955, 11.78, handle - .35), (8.955, 11.85, handle - 1.1), (8.955, 11.75, e + 2.2), (8.955, 11.2, e + 1.35), (8.97, 10.3, e + 1.0), (9.1, 9.7, e + .75), (9.3, 9.5, e + .5)]
    put(n('latch_cable'), wire(C, .035, black, 10), rod((8.95, 11.78, handle - .32), (8.95, 11.78, handle - .62), .055, black, 14), wire([(8.95, 11.78, handle - .32), (8.9, 11.78, handle + .1)], .015, steel), *[box((8.92, y - .07, z - .05), (9.0, y + .07, z + .05), blue_clip) for y, z in ((11.2, e + 1.35), (11.75, e + 2.2))])
    zs = end + .36
    put(n('door_striker'), loft('tool', [[(x, y, z) for z, y in round_off([(zs - .22, 10.45), (zs, 10.98), (zs + .22, 10.45), (zs, 9.92)], .1)] for x in (8.98, 9.02)], zinc), wire([(9.0, 10.45, zs - .1), (9.3, 10.45, zs - .1), (9.38, 10.45, zs), (9.3, 10.45, zs + .1), (9.0, 10.45, zs + .1)], .045, zinc, 12), *[q for y in (10.2, 10.72) for q in (disc((9.02, y, zs), OUT_, [(0, .09), (.03, .09), (.05, .05)], zinc, 18),)])

    # ---- the bracket low in the door, hinges, the arm that stops the door, wires
    bz = end + .3
    put(n('door_bracket'), ribbon([(9.18, 7.9, bz + .02), (9.18, 7.9, bz + .5), (9.14, 7.9, bz + .6), (9.12, 7.9, bz + 1.3)], .75, .04, steel, (0, 1, 0)), box((9.16, 7.3, bz), (9.5, 8.5, bz + .04), steel), *[q for y in (7.75, 8.1) for q in bolt((8.99, y, bz + 1.1), IN, .06, .2, zinc)])
    h = hinge + .03
    put(n('door_hinges'), *[q for y in (7.3, 11.3) for q in (box((9.02, y - .3, h - .015), (9.5, y + .3, h + .02), paint), rod((9.52, y - .34, h - .03), (9.52, y + .34, h - .03), .06, zinc, 16), *[rod((9.2, y + a, h + .02), (9.2, y + a, h - .02), .07, zinc, 6) for a in (-.17, .17)])])
    put(n('door_hinge_leaves'), *[q for y in (7.3, 11.3) for q in (box((9.12, y - .24, h - .32), (9.16, y + .24, h - .08), paint), box((9.12, y - .24, h - .1), (9.5, y + .24, h - .07), paint), *[rod((9.16, y + a, h - .2), (9.22, y + a, h - .2), .07, zinc, 6) for a in (-.14, .14)])])
    put(n('door_check'), ribbon([(9.3, 9.35, h - .02), (9.3, 9.35, h - .5), (9.34, 9.35, h - .8), (9.3, 9.35, h - 1.15)], .2, .05, steel, (0, 1, 0)), soft_box((9.16, 9.12, h - .42), (9.44, 9.58, h - .24), .03, black), box((9.22, 9.22, h - 1.2), (9.38, 9.48, h - 1.12), black), *[q for y in (9.02, 9.68) for q in bolt((9.3, y, h - .36), (0, 0, -1), .05, .1, zinc)], box((9.09, 8.98, h - .36), (9.38, 9.72, h - .25), steel), box((8.95, 9.25, h - .03), (9.36, 9.45, h + .01), steel))
    boot = [(.11, .12), (.05, .16), (0, .12), (-.05, .16), (-.1, .12), (-.15, .16), (-.2, .12)]
    sw = arm[1] - .2 - (1.9 if front else .8) / 2
    top = (8.955, 11.3, hinge - 1.2)
    W = [disc((9.3, 10.35, h - .05), (0, 0, 1), [(-.3, .1), *[(a, r) for a, r in sorted(boot)]], black, 20)]
    W += [wire([(9.3, 10.35, h - .3), (9.2, 10.5, h - .5), (8.98, 10.9, h - .8), top, (8.955, 11.3, rails[0] + .5), (8.955, 11.3, (rails[0] + rails[1]) / 2), (8.955, 11.1, end + 2.0), (8.97, 10.2, end + 1.6), (9.1, 9.9, end + 1.2), (9.3, 9.9, e + .78)], .045, black, 10)]
    W += [wire([(8.955, 11.3, sw + .35), (8.955, 11.1, sw + .1), (8.8, 10.9, sw), (8.55, 10.6, sw)], .03), wire([(8.955, 11.3, M[2] + f * 1.3), (8.97, 11.0, M[2] + f * 1.2), (9.1, 10.6, M[2] + .95), (9.22, 10.37, M[2] + .74)], .03), wire([top, (8.955, 10.6, hinge - 1.4), (8.97, 9.95, spk[0] + .1), (9.15, 9.72, spk[0]), (9.3, 9.3, spk[0])], .03), box((9.24, spk[1] + .32, spk[0] - .1), (9.36, spk[1] + .82, spk[0] + .1), black)]
    put(n('door_wiring'), *W)


start('doors')
door('front', -6.05, (-9.45, -14.4), -9.45, -10.15, (-15.7, -9.9), (-15.6, -9.5),
     [(-6.5, 7.08), (-16.15, 7.08), (-16.15, 13.2), (-10.4, 13.2), (-9.5, 12.72), (-8.9, 12.5), (-6.55, 12.35)],
     [(-15.9, 11.3), (-8.9, 11.3), (-8.4, 11.7), (-8.9, 12.15), (-9.6, 12.4), (-10.5, 12.85), (-15.9, 12.85)])
door('rear', -17.06, (-20.75, -24.85), -24.85, -21.2, (-25.4, -20.9), (-26.2, -20.6),
     [(-17.85, 7.08), (-26.85, 7.08), (-26.85, 13.2), (-17.85, 13.2)],
     [(-26.5, 11.3), (-18.3, 11.3), (-18.3, 12.85), (-26.5, 12.85)])
put('lock_cylinder', disc((9.86, 11.58, -16.15), OUT_, [(-.35, .1), (.0, .12), (.2, .14), (.24, .12), (.24, .01)], silver_, 28), box((10.09, 11.5, -16.17), (10.11, 11.66, -16.13), black), wire([(9.52, 11.58, -16.15), (9.5, 11.4, -16.2), (9.5, 11.1, -16.3)], .022, zinc), twin=False)

# ---- the tailgate: the latches at its sides, their rods, what the handle pulls, the cables that hold it open
start('latches')
B_END = REAR + 1.15                                          # the outside of the tailgate
ribs_ = [soft_box((-6.4, y - .07, B_END + .52), (6.4, y + .07, B_END + .585), .03, paint) for y in (11.85, 12.1, 12.35, 12.6)]
put('tailgate_access_panel', box((-7.3, 11.35, B_END + .5), (7.3, 13.15, B_END + .54), paint), *ribs_, *[q for x in (-7.1, -2.6, 2.6, 7.1) for y in (11.45, 13.05) for q in (disc((x, y, B_END + .54), (0, 0, 1), [(0, .1), (.03, .09), (.05, .03)], zinc, 16),)], twin=False)
put('tailgate_latch', box((7.95, 12.45, B_END + .2), (8.24, 13.35, B_END + .36), zinc), soft_box((7.8, 12.7, B_END + .22), (8.0, 13.2, B_END + .36), .04, black), box((8.2, 12.9, B_END + .36), (8.24, 13.1, B_END + .56), zinc), *[q for y in (12.55, 13.25) for q in bolt((8.37, y, B_END + .28), OUT_, .07, .3, zinc)])
put('tailgate_latch_control', box((-.55, 12.15, B_END + .22), (.55, 12.85, B_END + .26), zinc), disc((0, 12.5, B_END + .26), (0, 0, 1), [(0, .22), (.05, .22), (.07, .1)], zinc, 24), box((-.5, 12.4, B_END + .27), (.5, 12.6, B_END + .31), steel), *[q for x in (-.42, .42) for q in bolt((x, 12.25, B_END + .26), (0, 0, 1), .05, .15, zinc)], twin=False)
put('tailgate_latch_rod', wire([(.45, 12.55, B_END + .3), (1.6, 12.6, B_END + .3), (5.5, 12.62, B_END + .3), (6.8, 12.8, B_END + .3), (7.86, 12.9, B_END + .3)], .035, zinc), *[box((x - .05, y - .06, B_END + .25), (x + .05, y + .06, B_END + .36), blue_clip) for x, y in ((.5, 12.55), (7.8, 12.89))])
put('tailgate_striker', disc((8.44, 13.0, B_END + .52), IN, [(-.3, .05), (0, .05), (.01, .15), (.05, .15), (.06, .07), (.18, .07), (.19, .11), (.22, .1)], zinc, 24))
yc, yf, xc = 12.2, 8.9, 8.3
put('tailgate_cable_box', wire([(xc, yc, B_END + .66), (xc, yc - .5, B_END + .655), (xc, yf, B_END + .62)], .04, steel, 10), rod((xc - .06, yc, B_END + .66), (8.46, yc, B_END + .66), .09, zinc, 16), box((xc - .05, yc - .35, B_END + .62), (xc + .03, yc + .14, B_END + .7), zinc))
put('tailgate_cable_gate', wire([(xc, yc, B_END + .54), (xc, yc - .5, B_END + .55), (xc, yf, B_END + .62)], .04, steel, 10), box((xc - .05, yc - .35, B_END + .5), (xc + .03, yc + .14, B_END + .58), zinc), rod((xc - .06, yc, B_END + .54), (xc + .06, yc, B_END + .54), .09, zinc, 16))

# ---- the hood's release: the handle in the driver's footwell, its cable to the latch, and the second handle below the grille
put('hood_release_handle', soft_box((8.82, 7.95, -5.95), (9.12, 8.6, -5.4), .04, black), soft_box((8.74, 8.05, -5.9), (8.84, 8.5, -5.5), .03, dark), *bolt((8.95, 8.68, -5.6), IN, .06, .3, zinc), box((8.9, 8.58, -5.7), (9.3, 8.78, -5.5), zinc), twin=False)
put('hood_release_cable', wire([(.5, 11.55, 6.75), (1.2, 11.56, 6.6), (3.0, 11.57, 6.0), (4.8, 11.57, 5.6), (6.2, 11.5, 4.7), (7.1, 11.45, 3.4), (7.45, 11.58, 1.5), (7.45, 11.72, -1.0), (7.48, 11.72, -3.4), (7.45, 11.3, -4.5), (7.45, 11.05, -5.1), (7.7, 10.95, -5.6), (8.3, 10.7, -5.7), (8.95, 9.6, -5.65), (8.97, 8.7, -5.6)], .035, black, 10), disc((7.45, 11.13, -4.87), (0, .2, 1), [(-.05, .1), (.06, .1), (.08, .06)], black, 20), twin=False)
put('hood_second_handle', soft_box((-.3, 8.09, 7.8), (.3, 8.38, 8.1), .05, black), soft_box((-.2, 8.4, 7.85), (.2, 8.5, 8.2), .03, black), *bolt((.25, 8.38, 7.9), (0, 1, 0), .06, .2, zinc), wire([(-.5, 11.5, 6.8), (-1.6, 11.5, 7.1), (-3.6, 11.0, 7.35), (-4.4, 9.9, 7.5), (-3.9, 8.8, 7.7), (-1.8, 8.3, 7.85), (-.25, 8.25, 7.95)], .03, black, 10), twin=False)
print({k: len(v) for k, v in groups.items()})
for g in groups:
    finish(g)
