"""The trim inside the cab: headliner, visors, overhead console, pillar and sill trim. With it the rear belts, the tracks of the front seats, the high stoplamp and the antenna.
The pieces and their order follow the exploded views of Ford's manual by eye, see README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

grey = m.material('trim_grey', (.17, .17, .175), 0, .75)
dark = m.material('trim_dark', (.045, .045, .05), 0, .6)
felt = m.material('headliner', (.42, .41, .39), 0, .95)
post = m.material('pillar_trim', (.34, .335, .32), 0, .8)
web = m.material('belt_web', (.09, .09, .095), 0, .9)
silver_ = m.material('trim_silver', (.42, .43, .45), .5, .4)
lamp = m.material('lamp_lens', (.85, .85, .8), 0, .3)
red_ = m.material('stop_red', (.5, .02, .02), .1, .2)
button = m.material('belt_button', (.55, .05, .04), 0, .5)
disc = turned
cut = lambda a, b: shapes.cut(a, b, first='MANIFOLD')
wire = lambda path, r=.035, mat=black, sides=8: tube('tool', path, r, mat, sides=sides)
IN, UP = (-1, 0, 0), (0, 1, 0)
SCREEN = round_off([(-8.75, 13.5), (8.75, 13.5), (7.1, 18.45), (-7.1, 18.45)], .5)
roof = lambda plan, mat, g, t: sheet(cab, plan, 'y', 15, 21, mat, g, t)      # a piece that follows the roof, its outline as (x, z)
start('trim')

# ---- at the roof
liner = cut(sheet(cab, [(-8, 18.02), (8, 18.02), (8, 20), (-8, 20)], 'z', -32, 0, felt, -.5, .08), prism(inset(SCREEN, .1), 'z', -12.9, 2))
CON = round_off(rect(-1.1, 1.1, -18.4, -15.4), .2)
cut(liner, prism(inset(CON, .2), 'y', 15, 21))
put('headliner', liner, sheet(cab, [(-6.9, 17.84), (6.9, 17.84), (6.9, 18.1), (-6.9, 18.1)], 'z', -32, -25, felt, -.45, .08), sheet(cab, [(-6.2, 17.9), (6.2, 17.9), (6.2, 18.1), (-6.2, 18.1)], 'z', -18, 0, felt, -.45, .08), *[disc((x, 18.33, -26.9), (0, -.6, 1), [(0, .1), (.03, .09), (.04, .02)], felt, 18) for x in (-1.6, 1.6)], *[rod((x, y, z), (x, y + .4, z), .06, white, 12) for x in (-3, 3) for y, z in ((18.72, -17.5), (18.72, -23.5))], twin=False)
con = roof(CON, grey, -.62, .2)
put('overhead_console', con, roof(round_off(rect(-.85, .85, -18.1, -16.75), .12), dark, -.8, .05), roof(rect(-.3, .3, -18.02, -17.95), silver_, -.83, .04), *[roof(round_off(rect(x - .32, x + .32, -16.5, -15.95), .08), lamp, -.8, .05) for x in (-.6, .6)], *[roof(rect(x - .09, x + .09, -15.82, -15.6), dark, -.8, .05) for x in (-.66, -.33, 0, .33, .66)], twin=False)
put('rear_dome_lamp', roof(round_off(rect(-.75, .75, -22.9, -22.1), .15), grey, -.58, .1), roof(round_off(rect(-.5, .5, -22.75, -22.25), .1), lamp, -.66, .06), roof(rect(.55, .68, -22.6, -22.4), dark, -.66, .05), twin=False)
visor = roof(round_off([(1.35, -15.50), (6.0, -15.85), (6.1, -14.25), (1.35, -13.85)], .25), felt, -.84, .13)
put('sun_visor', visor, roof(round_off(rect(2.5, 4.9, -15.35, -14.50), .08), dark, -.96, .03), wire([(1.2, 18.05, -13.90), (3.6, 18.02, -13.98), (5.9, 17.72, -14.25), (6.25, 17.66, -14.30)], .05, grey, 12), disc((6.3, 17.72, -14.30), (.25, 1, 0), [(-.1, .18), (.1, .24), (.2, .24)], grey, 24))
put('sun_visor_clip', soft_box((1.02, 18.0, -14.05), (1.3, 18.22, -13.75), .04, grey), soft_box((1.08, 17.94, -14.00), (1.24, 18.02, -13.80), .02, dark))
put('garment_hook', soft_box((6.62, 17.92, -24.25), (6.86, 18.22, -23.95), .05, grey), wire([(6.66, 18.0, -24.1), (6.5, 17.86, -24.1), (6.5, 17.75, -24.1), (6.6, 17.72, -24.1)], .04, grey, 10))

# ---- the pillars. The one between the doors also hides the reel of the front belt
def post_trim(heights, keep, g, t=.08, n=9):
    """The cover of a post that follows the cab: at each height the piece of its outline that `keep(x, z, y)` names, x as a part of half the width."""
    def line(y, g):
        row = [float(np.interp(y - g, [r[0] for r in CAB], [r[i] for r in CAB])) for i in range(1, 4)]
        P = [V(x, y, z) for x, _, z in cab_ring(y, *row, g, 1440)[1:719] if keep(x / (row[2] + g), z, y)]
        d = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]
        return [tuple(np.interp(q, d, [p[i] for p in P]) for i in range(3)) for q in np.linspace(0, d[-1], n)]
    return loft('tool', [line(y, g) + line(y, g - t)[::-1] for y in heights], post)


put('a_pillar_trim', *[rod(a, b, .06, white, 12) for a, b in (((7.6, 13.8, -6.35), (8.0, 13.7, -6.08)), ((6.95, 16.15, -10.1), (7.75, 16.22, -9.25)))], post_trim(np.linspace(13.3, 18.2, 12), lambda k, z, y: .79 < k < .94 and z > -20, -.46))


def cover(rows, back, t=.06):
    """A trim panel with its edges turned back: rows of (height, x of its face, z from, z to)."""
    return loft('tool', [[(x + back, y, z0), (x, y, z0 + .1), (x, y, z1 - .1), (x + back, y, z1), (x + back, y, z1 - t), (x + t, y, z1 - .1 - t * .4), (x + t, y, z0 + .1 + t * .4), (x + back, y, z0 + t)] for y, x, z0, z1 in rows], post)


B_ = [(7.05, 8.42), (10.4, 8.42), (12.6, 8.42), (13.6, 8.47), (14.4, 8.4), (15.2, 8.16), (16.0, 7.86), (17.3, 7.38), (18.3, 6.95)]
b_ = cover([(y, x, -17.8 if y > 9 else -17.84, -16.2 if y > 9 else -16.16) for y, x in B_], .15)
cut(b_, box((8.2, 10.62, -17.32), (8.6, 11.1, -16.68), post))
put('b_pillar_trim', b_, *[box((8.37, y0, z0), (8.43, y1, z1), dark) for y0, y1, z0, z1 in ((10.54, 10.62, -17.4, -16.6), (11.1, 11.18, -17.4, -16.6), (10.62, 11.1, -17.4, -17.32), (10.62, 11.1, -16.68, -16.6))], soft_box((7.57, 16.5, -17.25), (7.72, 16.85, -16.95), .03, grey))
c_ = post_trim(np.linspace(13.2, 18.1, 12), lambda k, z, y: k > .85 and z < np.interp(y, (13, 15.5, 17.5, 18.1), (-26.75, -26.6, -26.2, -25.7)), -.5)
low = loft('tool', [[(x + .25, y, -26.9), (x, y, -27.05), (x, y, -28.35), (x - .7, y, -28.5), (x - .7, y, -28.56), (x + .06, y, -28.42), (x + .06, y, -27.1), (x + .25, y, -26.96)] for y, x in ((7.05, 8.5), (12.4, 8.5), (13.3, 8.72))], post)
put('c_pillar_trim', c_, low, disc((7.86, 16.6, -27.45), (-1, -.25, 0), [(-.05, .12), (.03, .11), (.04, .02)], grey, 20), box((8.44, 9.0, -27.95), (8.52, 9.1, -27.85), black))
put('cowl_side_trim', loft('tool', [[(9.33, y, -5.95), (9.2, y, -5.9), (9.2, y, -5.2), (9.1, y, -5.12), (9.1, y, -5.07), (9.26, y, -5.14), (9.26, y, -5.86), (9.33, y, -5.9)] for y in (7.0, 10.9)], grey))
for w, z0, z1, k in (('front', -16.1, -6.4, 4), ('rear', -26.8, -17.9, 3)):
    put('scuff_plate_' + w, soft_box((7.95, 6.95, z0), (8.9, 7.02, z1), .03, grey), *[box((x - .03, 7.01, z0 + .3), (x + .03, 7.045, z1 - .3), dark) for x in np.linspace(8.15, 8.75, 5)], *[box((8.3, 6.87, z - .08), (8.45, 6.96, z + .08), white) for z in np.linspace(z0 + .8, z1 - .8, k)])
hx = lambda y: np.interp(y, [q[0] for q in B_], [q[1] for q in B_])
put('assist_handle', wire([(hx(15.3), 15.3, -17.62), (hx(15.3) - .28, 15.38, -17.62), (hx(15.6) - .34, 15.65, -17.62), (hx(16.7) - .34, 16.7, -17.62), (hx(17) - .28, 16.98, -17.62), (hx(17.05), 17.05, -17.62)], .1, grey, 16), *[soft_box((hx(y) - .07, y - .2, -17.76), (hx(y) + .05, y + .2, -17.48), .03, grey) for y in (15.3, 17.05)])

# ---- belts
put('belt_height_adjuster', ribbon([(8.3, 14.55, -17.15), (8.25, 15.25, -17.15), (8.05, 15.95, -17.15)], .34, .05, zinc), box((8.17, 15.15, -17.3), (8.24, 15.5, -17.0), black))
strap = lambda P, w=.46, s=(0, 0, 1): ribbon(P, w, .035, web, s)
put('rear_seat_belt', soft_box((8.62, 11.9, -28.25), (8.95, 12.75, -27.7), .05, black), rod((8.78, 12.3, -28.36), (8.78, 12.3, -27.6), .16, zinc, 24), *bolt((8.62, 12.0, -27.98), IN, .06, .25, zinc),
    strap([(8.78, 12.75, -27.95), (8.7, 13.6, -27.85), (8.28, 14.6, -27.6), (8.02, 15.4, -27.42)]), strap([(7.86, 15.55, -27.4), (8.1, 13.6, -27.35), (8.3, 11.5, -27.1), (8.36, 9.0, -26.8), (8.36, 7.5, -26.6)]), box((7.8, 15.42, -27.72), (8.1, 15.5, -27.1), dark), box((8.18, 10.9, -27.3), (8.34, 11.3, -26.95), steel), soft_box((8.14, 11.25, -27.35), (8.34, 11.55, -26.95), .04, black), *bolt((8.32, 7.4, -26.6), IN, .07, .1, zinc), box((8.33, 7.15, -26.75), (8.37, 7.6, -26.45), zinc))
L = V(.2, 15.15, -28.0)
over = [L + V(0, .1, .1), (.2, 15.22, -27.5), (.2, 15.2, -26.45), (.2, 14.7, -26.1), (.2, 13.4, -25.68), (.2, 11.9, -25.3), (.2, 10.75, -24.95)]
put('rear_center_belt', soft_box((-.12, 11.9, -28.6), (.52, 12.6, -28.15), .06, black), rod((-.22, 12.25, -28.35), (.62, 12.25, -28.35), .2, zinc, 24), *bolt((.2, 12.02, -28.15), (0, 0, 1), .07, .3, zinc), strap([(.2, 12.6, -28.35), (.2, 13.8, -28.25), L + V(0, 0, -.12)], .46, (1, 0, 0)), strap(over, .46, (1, 0, 0)),
    box(L + V(-.5, -.06, -.3), L + V(.5, 0, .2), zinc), wire([L + V(-.3, .0, .05), L + V(-.3, .1, .05), L + V(.3, .1, .05), L + V(.3, .0, .05)], .035, zinc), *[q for x in (-.42, .42) for q in bolt(L + V(x, 0, -.05), UP, .065, .3, zinc)], box((-.04, 11.3, -25.15), (.44, 11.65, -25.06), steel), soft_box((-.06, 11.6, -25.28), (.46, 11.9, -25.1), .04, black), twin=False)
put('belt_tower_cover', cut(soft_box(L + V(-.62, -.95, -.42), L + V(.62, .28, .3), .1, grey), box(L + V(-.53, -1.1, -.34), L + V(.53, .12, .6), grey)), soft_box(L + V(-.3, .26, -.2), L + V(.3, .31, .1), .02, dark), box((-.4, 13.05, -28.68), (.8, 14.3, -28.5), paint), twin=False)

# ---- below the front seats
X, Z0, Z1 = (2.75, 5.85), -17.3, -12.5
T = []
for x in X:
    T += [box((x - .2, 7.15, Z0), (x + .2, 7.2, Z1), steel), *[box((x + a, 7.15, Z0), (x + a + .04, 7.42, Z1), steel) for a in (-.2, .16)], box((x - .11, 7.3, Z0 + .25), (x + .11, 7.58, Z1 - .1), zinc)]
    T += [q for z in (Z0 + .25, Z1 - .3) for q in (box((x - .2, 6.94, z - .25), (x + .2, 7.16, z + .25), steel), *bolt((x, 7.2, z), UP, .09, .3, zinc))]
    T += [loft('tool', [[(x + a, y, z) for z, y in ((z0 - .3, 7.55), (z0 + .3, 7.55), (z0 + .18, 8.52), (z0 - .18, 8.52))] for a in (-.035, .035)], steel) for z0 in (Z0 + .7, Z1 - .8)]
T += [rod((X[0], 8.2, z), (X[1], 8.2, z), .09, steel, 16) for z in (Z0 + .7, Z1 - .8)]
T += [box((X[0], 7.58, -15.25), (X[1], 7.62, -14.55), steel), *[box((X[0], 7.58, z), (X[1], 7.85, z + .04), steel) for z in (-15.25, -14.59)]]
put('seat_track', *T)
put('seat_track_motor', rod((3.3, 7.9, -14.9), (4.9, 7.9, -14.9), .24, steel, 32), rod((4.9, 7.9, -14.9), (5.0, 7.9, -14.9), .14, steel, 20), *[soft_box((a, 7.66, -15.14), (a + .32, 8.14, -14.62), .05, black) for a in (2.95, 5.0)], rod((2.8, 7.9, -14.75), (5.8, 7.9, -14.75), .045, steel, 12), *plug((4.1, 8.14, -14.9), UP, (1, 0, 0), .2, .15, .2))
put('seat_wires', wire([(4.1, 8.34, -14.9), (4.1, 8.4, -15.4), (3.4, 8.35, -16.0), (3.0, 7.9, -16.4), (2.45, 7.2, -16.5), (2.3, 7.0, -16.2)], .06, black, 10), wire([(4.1, 8.4, -15.4), (5.2, 8.38, -15.7), (5.95, 8.35, -15.2), (6.4, 8.5, -14.6)], .04), soft_box((2.1, 6.96, -16.35), (2.5, 7.14, -15.95), .03, black))

# ---- outside: the stoplamp above the rear window with the two lamps for the box, and the antenna on the right fender
back = lambda o, mat, g, t: sheet(cab, o, 'z', -31, -24, mat, g, t)
put('high_stoplamp', back(round_off(rect(-1.75, 1.75, 18.22, 18.66), .12), black, .0, .05), back(round_off(rect(-.8, .8, 18.28, 18.6), .08), red_, .03, .06), *[back(round_off(rect(s * 1.27 - .38, s * 1.27 + .38, 18.28, 18.6), .08), lamp, .03, .06) for s in (1, -1)], twin=False)
A = V(-8.35, 12.7, -3.3)
put('antenna', disc(A, UP, [(-.12, .2), (.02, .22), (.1, .19), (.18, .1), (.3, .075), (.34, .05)], black, 28), rod(A + V(0, .3, 0), A + V(0, .55, -.03), .06, zinc, 6), tube('tool', [A + V(0, .5, -.02), A + V(0, 4.0, -.45), A + V(0, 7.6, -.9)], .022, black, sides=8), rod(A + V(0, 7.58, -.9), A + V(0, 7.7, -.915), .045, black, 12), twin=False)
print({k: len(v) for k, v in groups.items()})
for g in groups:
    finish(g)
