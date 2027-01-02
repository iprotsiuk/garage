# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds what the liftgate of the 2014 Prius Two hangs on: its hinges, its gas struts, the painted channel around the opening with the rubber seal, and the harness and the washer hose that cross over to it. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/gate.py OUT_FOLDER

It writes gate.glb, with the liftgate closed, and prints the points for `opens` in cars/toyota-prius-2014/data/groups.js. Sizes and places are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
from opening import AXIS, DEG, GUIDE, HINGE_X, STRUT, place, rim, rows
from shapes import V, block, bolt, join, lathe, loft, moved, outline, pipe, rounded, sculpt, smax, unit

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
paint, rubber = m.material('paint_white', (.62, .63, .63), 0, .3), m.material('rubber', (.02, .02, .021), 0, .8)
black, steel = m.material('strut_gloss', (.014, .014, .015), .2, .4), m.material('steel', (.45, .45, .46), .9, .34)
plastic = m.material('guide_plastic', (.014, .014, .015), 0, .55)
SIDE_X = rim(None, GUIDE[1]).x
stud = m.material('stud_dark', (.09, .085, .08), .6, .45)

# ---- the channel: from under the edge of the body down, in below the liftgate, and up to the flange that carries the seal
sheet, lips = [], []
for p in rows():
    w, d, f = p.wide, p.deep, p.flange
    path = [(-.05, .19), (-.03, .26), (-.02, d - .1), (.0, d - .03), (.06, d), (w - .09, d), (w - .03, d - .03), (w, d - .1), (w, f)]
    if w > .45 and abs(p.n[0]) > .7:                                                 # at the sides its inner half slopes up, clear of the struts
        path[5:] = [(.36, d), (.44, d - .04), (w - .03, f + .05), (w, f)]
    path = [(a, b) for k, (a, b) in enumerate(path) if b <= path[-1][1] or k > 1]
    sheet.append([place(p, a, b) for a, b in path] + [place(p, a - .03, b + .035) for a, b in path[::-1]])
    lips.append([place(p, w - .015 + .068 * math.cos(t), f + .068 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
loft('liftgate_channel', sheet, paint, 40)
loft('liftgate_seal', lips, rubber, 50)

# ---- the hinges: a bracket on the channel's floor with two ears, and the leaf on the liftgate
y0, z0 = AXIS
for s, e in ((1, ''), (-1, '_r')):
    x, floor = s * HINGE_X, rim(HINGE_X).floor
    fy, fz = floor[1] + .01, z0 + .05
    ears = [loft('v', [[(x + a + b, y, z) for y, z in [(fy, fz + .2), (fy, fz - .15), (y0 - .02, z0 - .07), (y0 + .05, z0 - .04), (y0 + .05, z0 + .04), (y0 - .02, z0 + .07)]] for b in (-.018, .018)], paint) for a in (-.24, .24)]
    join('liftgate_hinge' + e, [*ears, block((x - .26, x + .26), (fy - .01, fy + .03), (fz - .16, fz + .24), paint, .02)] + [pipe([(x - .29, y0, z0), (x + .29, y0, z0)], .035, steel, 12)])
    join('liftgate_hinge_bolts' + e, [bolt((x + a, fy + .03, fz + .1), .055, steel) for a in (-.13, .13)])
    under = lambda z, d: place(rim(HINGE_X), rim(HINGE_X).edge - z, d)[1]
    leaf = loft('v', [[(x + a, y, z) for a in (-.2, .2)] + [(x + a, y - .035, z) for a in (.2, -.2)] for y, z in [(y0 + .03, z0 + .05), (y0 - .05, z0 + .03), (y0 - .07, z0 - .06), (under(z0 - .2, .235), z0 - .2), (under(z0 - .55, .235), z0 - .55)]], paint)
    join('liftgate_hinge_leaf' + e, [leaf] + [bolt((x + a, under(z0 - .42, .27), z0 - .42), .05, steel, (0, -1, 0)) for a in (-.11, .11)])

# ---- the gas struts: the tube turns on a ball stud on the body, the rod on one on the liftgate
a, b = (V(STRUT[k], float) for k in ('body', 'gate'))
d = unit(b - a)
long = np.linalg.norm(b - a)
TUBE = long - .3
flat = lambda v: unit(V(v) - d * (V(v) @ d))                                        # square to the strut
up, left = flat((0, 1, 0)), V((1, 0, 0))
def socket(c, way, open_to):
    """The cup at the end of a strut: open toward the ball's stud, round at the back, with a neck along the strut."""
    return [lathe(c, open_to, [(.075, .05), (.085, .095), (.03, .102), (-.04, .098), (-.085, .07), (-.105, .03), (-.108, .001)], black, 24), lathe(c, way, [(.03, .01), (.03, .07), (.2, .078), (.22, .07), (.3, .07), (.3, .01)], black, 20)]


tube = [*socket(a, d, left), lathe(a, d, [(.24, .02), (.24, .085), (.3, .108), (TUBE - .36, .108), (TUBE - .35, .1), (TUBE - .33, .1), (TUBE - .32, .108), (TUBE - .03, .108), (TUBE, .09), (TUBE, .05), (TUBE - .05, .04)], black, 28)]
rod = [*socket(b, -d, up), pipe([b - d * .25, b - d * (TUBE - .35)], .045, black, 16)]
# on the body a plate lies on the side wall of the channel, with two bolts, and the stud points in from it
WALL = rim(None, a[2]).x - .005
slant = unit(V(place(rim(None, a[2] - .3), .1, .5)) - V(place(rim(None, a[2] + .3), .1, .5)))      # rearward, along the channel
slant = unit(slant * (0, 1, 1))
over = V((0, -slant[2], slant[1]))
on_wall = lambda u, v, x=0: V((WALL - x, a[1], a[2])) + slant * u + over * v
shape = rounded([(-.1, -.13), (.1, -.14), (.36, -.04), (.42, .1), (.34, .22), (.1, .2), (-.2, .28), (-.36, .24), (-.38, .1), (-.26, -.02)], 2, .22)
join('liftgate_strut_bracket', [loft('v', [[tuple(on_wall(u, v, x)) for u, v in shape] for x in (-.005, .035)], black), lathe(on_wall(0, 0, .03), (-1, 0, 0), [(0, .01), (0, .085), (.035, .085), (.05, .05), (WALL - a[0] - .08, .04), (WALL - a[0] - .03, .01)], stud, 20)])
join('liftgate_strut_bracket_bolts', [bolt(on_wall(u, v, .035), .075, stud, (-1, 0, 0)) for u, v in ((.27, .09), (-.25, .14))])
# on the liftgate the stud is screwed straight into the painted edge
face = V(place(rim(None, b[2]), .13, .215))
n = unit(b - face)
join('liftgate_strut_stud', [lathe(face - n * .01, n, [(0, .01), (0, .115), (.03, .115), (.045, .1), (.05, .075), (.1, .07), (.11, .045), (np.linalg.norm(b - face) - .03, .04), (np.linalg.norm(b - face), .01)], stud, 24)])
join('liftgate_strut', tube), join('liftgate_strut_rod', rod)
# ---- the guides at the sides: a hollow block on the edge of the liftgate, and on the body two fingers that go into its slots as it closes
gx, gz = GUIDE
back = unit(V(place(rim(None, gz - .25), SIDE_X - gx, .22)) - V(place(rim(None, gz + .25), SIDE_X - gx, .22)))
back = unit(back * (0, 1, 1))
thick = V((0, back[2], -back[1]))                                                    # down from the liftgate
thick = thick if thick[1] < 0 else -thick
origin = V(place(rim(None, gz), SIDE_X - gx, .215))
turn = lambda p: origin + np.outer(p[:, 0], (1, 0, 0)) + np.outer(p[:, 1], -thick) + np.outer(p[:, 2], -back)      # out to the side, up, and forward
edge = outline([(-.21, -.42), (.06, -.42), (.21, -.24), (.21, .24), (.06, .42), (-.21, .42)], 2, .2)
hollow = outline([(-.4, -.2), (.02, -.2), (.13, -.1), (.13, .1), (.02, .2), (-.4, .2)], 2, .2)
def guide(x, y, z):
    """The block, hanging down from y = 0."""
    o = smax(edge(x, z), smax(y - .01, -.2 - y, .03), .04)
    o = smax(o, -smax(hollow(x, z), y + .05, .03), .03)
    return smax(o, -smax(smax(np.abs(x + .02) - .1, np.abs(np.abs(z) - .3) - .05, .01), y + .1, .01), .01)


join('liftgate_guide', [sculpt('v', guide, (-.22, .22), (-.21, .02), (-.43, .43), plastic, .018, .25, turn), lathe(tuple(turn(V([(-.03, -.05, 0)]))[0]), thick, [(0, .01), (0, .11), (.02, .11), (.03, .08), (.08, .075), (.085, .01)], plastic, 20)])
local = lambda x, y, z: tuple(turn(V([(x, y, z)], float))[0])
wall_at = SIDE_X - gx - .03
fingers = [pipe([local(x, y, z) for x, y in ((wall_at, -.3), (.07, -.27), (.01, -.23), (-.02, -.17), (-.02, -.13))], [.05, .045, .042, .04, .03], plastic, 10) for z in (-.3, .3)]
join('liftgate_guide_catch', [*fingers, loft('v', [[local(x, y, z) for y, z in rounded([(-.24, -.4), (-.24, .4), (-.37, .4), (-.37, -.4)], 1)] for x in (wall_at - .03, wall_at + .012)], plastic)])
for name in ('liftgate_guide', 'liftgate_guide_catch', 'liftgate_strut', 'liftgate_strut_rod', 'liftgate_strut_bracket', 'liftgate_strut_bracket_bolts', 'liftgate_strut_stud'):
    moved(m.bpy.data.objects[name], (0, 0, 0), name + '_r', True)

# ---- what crosses over to the liftgate: its harness, and the washer hose of the rear window. Each is two halves that meet at `fold`, which hangs down as in js/opens.js
links = {}
for name, x, across, r in (('liftgate_harness', 1.55, .6, .075), ('liftgate_washer_hose', -.35, .55, .045)):
    p = rim(abs(x))
    q = V((x, p.floor[1] + .05, p.edge - .22))
    t = V((x - across, place(rim(abs(x - across)), .62, .26)[1], p.edge - .62))
    c, s = math.cos(math.radians(DEG)), math.sin(math.radians(DEG))
    far = V((t[0], y0 + (t[1] - y0) * c - (t[2] - z0) * s, z0 + (t[1] - y0) * s + (t[2] - z0) * c)) - q      # where its end is with the liftgate open: both halves have to reach there
    half, way = np.linalg.norm(far) / 2 * 1.04, unit(t - q)
    fold = (q + t) / 2 + unit(way * way[1] - (0, 1, 0)) * math.sqrt(half ** 2 - np.linalg.norm(t - q) ** 2 / 4)
    links[name] = (q, t, fold)
    cap = lathe(q - (0, .06, 0), (0, 1, 0), [(0, .01), (0, r * 1.9), (.04, r * 1.9), (.08, r * 1.2), (.08, .01)], rubber, 20)
    join(name + '_boot', [cap])
    for half, end in (('', q), ('_end', t)):
        join(name + half, [pipe([p for p in np.linspace(end, fold, 9)], [r * (1 if k % 2 else .78) for k in range(9)], rubber, 14), lathe(fold - unit(fold - end) * r * .8, unit(fold - end), [(0, .01), (0, r * .8), (r * .8, r * .95), (r * 1.5, r * .6), (r * 1.7, .01)], rubber, 14)])

for o in m.bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
        if o.name.split('.')[0] == 'v':
            raise SystemExit(f'STOPPED: {o.name} belongs to no part')
m.export(f'{out}/gate.glb')
show = lambda p: '[' + ', '.join(f'{v:.3f}'.rstrip('0').rstrip('.') for v in p) + ']'
print('pivot', show((0, *AXIS)))
print('strut from', show(a), 'to', show(b), 'fold', show(a + d * long / 2))
for k, (q, t, f) in links.items():
    print(k, 'from', show(q), 'to', show(t), 'fold', show(f))
