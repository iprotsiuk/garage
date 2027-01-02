# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the seat belts of the 2014 Prius Two: both front belts with the height adjuster, the buckle, the floor anchor, and the retractor with its tensioner, the three rear belts with their guides, buckles, and retractors, and the knobs that release the rear backrests. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/belts.py OUT_FOLDER

It writes belts.glb. What shows follows photos of a car of this generation, with sizes taken from the belt, which is 47 mm wide. What is behind the trim follows drawings. The places fit the pillars and the seats of seats.py.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
from airbags import black, can, plug, put, raised, zinc
from shapes import V, block, bolt, both, box, curve, cut, join, lathe, loft, moved, pipe, rounded, sculpt, smax, text

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
web, sewn = m.material('belt', (.2, .2, .19), 0, .85), m.material('belt_stitch', (.33, .32, .29), 0, 1)
grip, chrome = m.material('belt_gray', (.29, .29, .28), 0, .55), m.material('chrome', (.78, .79, .81), 1, .12)
case, dark_case = m.material('buckle_gray', (.17, .172, .168), 0, .6), m.material('buckle_dark', (.05, .051, .054), 0, .6)
red, light = m.material('buckle_red', (.55, .022, .012), 0, .4), m.material('headliner', (.52, .52, .5), 0, .95)
tongue_black, spool = m.material('tongue_black', (.03, .03, .032), .5, .35), m.material('retractor', (.55, .55, .5), .7, .4)
HALF = .235                                                                        # half the width of a belt


def strap(points, sides=(0, 0, 1), wide=HALF, thick=.012):
    """A belt along points. `sides` is the direction across it, and `wide` half its width: one for all points, or one for each."""
    p, rows = np.array(points, float), []
    across = np.array(sides, float)
    across = np.tile(across, (len(p), 1)) if across.ndim == 1 else across
    wide = np.broadcast_to(wide, len(p))
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        a = across[i] - d * (across[i] @ d) / (d @ d)
        a /= np.linalg.norm(a)
        n = np.cross(d, a) / np.linalg.norm(np.cross(d, a)) * thick
        w = a * wide[i]
        rows.append([p[i] + w - n, p[i] + w + n, p[i] - w + n, p[i] - w - n])
    return loft('v', rows, web)


def tongue(metal, short=False):
    """The plate that clicks into the buckle, seen from the front: the gray grip with its round ends, and the metal below it with its window."""
    bar = sculpt('v', lambda a, b, c: smax(box((-.37, .37), (-.125, .13), .115)(a, b), np.abs(c - .035) - .06 + .02 * (a / .37) ** 4, .05), (-.4, .4), (-.16, .16), (-.05, .12), grip, .022, .35)
    if short:
        points, window = [(-.2, -.1), (.2, -.1), (.15, -.17), (.11, -.24), (.13, -.33), (.11, -.38), (.12, -.55), (.05, -.57), (-.05, -.57), (-.12, -.55), (-.11, -.38), (-.13, -.33), (-.11, -.24), (-.15, -.17)], box((-.055, .055), (-.5, -.39), .01)
    else:
        points, window = [(-.27, -.1), (.27, -.1), (.17, -.17), (.125, -.26), (.115, -.5), (.09, -.54), (-.09, -.54), (-.115, -.5), (-.125, -.26), (-.17, -.17)], box((-.062, .062), (-.46, -.21), .015)
    plate = raised(points, .025, .05, metal, .006)
    a, b = window.points.min(0), window.points.max(0)
    cut(plate, block((a[0], b[0]), (a[1], b[1]), (-.1, .2), metal, .012))
    return [bar, plate]


def buckle(shell, long=.82):
    """A buckle that stands on its foot: across, along, and toward the one who sits there. The button fills its slanted end, with the slot for the tongue beside it."""
    end = lambda a, b, c: (b + .5 * c - long) * .9
    half = lambda b: .15 + .06 * np.clip(b / .35, 0, 1) - .02 * np.clip((b - .5) / .4, 0, 1)
    deep = lambda b: .09 + .035 * np.clip(b / .35, 0, 1)
    body = sculpt('v', lambda a, b, c: smax(smax(smax(np.abs(a) - half(b), np.abs(c) - deep(b), .06), smax(-b, end(a, b, c), .03), .03), -smax(smax(np.abs(a) - .155, np.abs(c) - .088, .03), -.06 - end(a, b, c), .01), .012), (-.24, .24), (-.03, long + .1), (-.16, .16), shell, .016, .4)
    button = sculpt('v', lambda a, b, c: smax(smax(smax(np.abs(a) - .145, np.abs(c + .025) - .052, .03), end(a, b, c) + .008, .02), -.09 - end(a, b, c), .01), (-.18, .18), (long - .22, long + .1), (-.1, .06), red, .015, .35)
    slot = block((-.14, .14), (long - .16, long - .08), (.03, .085), black, .005)
    words = text('PRESS', .085, lambda u, v, h: (u, long - .5 * (-.025 - v * .5) - .005 + h * .9, -.025 - v * .5), red, .004)
    return [body, button, slot, words]


# ---- the front belts. Each comes out of the adjuster high on the pillar and runs down to the floor
Z = -15.42
SLOPE = V((-.39, .92, 0)) / math.hypot(.39, .92)                                   # the pillar leans in
HEAD = V((6.655, 11.65, Z))
on_pillar = lambda parts: put(parts, HEAD, (0, 0, 1), SLOPE)
at_pillar = lambda a, b, c: tuple(HEAD + V((0, 0, a)) + SLOPE * b + np.cross((0, 0, 1), SLOPE) * c)
FLOOR = V((6.93, 2.98, -15.2))
top = V(at_pillar(-.04, -.4, .065))
run = [tuple(V(at_pillar(-.04, -.15, .03))), tuple(top)] + [tuple(top + (FLOOR + (-.03, .07, 0) - top) * t) for t in [*np.linspace(.04, .94, 22), .97, 1]]
width = [HALF] * 24 + [.215, .165]
along = lambda y: tuple(top + (FLOOR + (-.03, .07, 0) - top) * (top[1] - y) / (top[1] - FLOOR[1] - .07))
front = [strap(run, wide=width)]
front += [strap([(x - .018, y, z) for x, y, z in (along(3.86), along(3.66), along(3.5))], wide=[HALF - .004] * 2 + [.2], thick=.01)]      # the end is folded back and sewn down
front += [pipe([(along(y)[0] - .032, y + .004 * (-1) ** k, along(y)[2] + a) for k, a in enumerate(np.linspace(-.19, .19, 24))], .006, sewn, 5) for y in np.linspace(3.6, 3.8, 6)]
front += [pipe([(along(y)[0] - .013, y, along(y)[2] + s * .215) for y in np.linspace(11, 4, 40)], .003, sewn, 4) for s in (1, -1)]
front += put(tongue(chrome), V(along(7.6)) + (-.012, 0, 0), (0, 0, 1), (.03, 1, 0))
front += [lathe(tuple(V(along(6.85)) + (-.03, 0, .02)), (1, 0, 0), [(0, .03), (.01, .045), (.02, .045)], black, 20)]      # the small button that keeps the tongue from sliding down
both('front_belt', front)
inner = [(7.5, 4.1, Z), (7.42, 5.5, Z), (7.34, 7.2, Z), (7.24, 9, Z), (7.13, 10.3, Z), (7.02, 10.95, Z), at_pillar(0, -.22, -.1)]
both('front_belt_inner', [strap(curve(inner, .4))])

cover = [(-.33, -.02), (-.33, .2), (-.28, .27), (.24, .36), (.33, .3), (.34, .06), (.3, -.04), (.13, -.34), (.06, -.39), (-.3, -.43), (-.33, -.38)]
hood = [raised(rounded(cover, 2), -.01, .115, light, .035), raised(rounded([(-.27, .25), (.22, .34), (.27, .34), (.29, .5), (.25, .54), (-.23, .54), (-.28, .49)], 2), -.01, .045, light, .02)]
hood += [pipe([(*p, .004) for p in list(box((-.415, .415), (-.56, .86), .1).points) + [box((-.415, .415), (-.56, .86), .1).points[0]]], .009, black, 6)]
hood += [pipe([(.1 + .24 * math.cos(t), -.27 + .27 * math.sin(t), .03) for t in np.radians(np.linspace(62, -75, 18))], [.05] * 17 + [.035], light, 12), block((-.33, .24), (-.44, -.3), (-.02, .03), black, .01)]
both('front_belt_cover', on_pillar(hood))
# behind it: the rail with its slide, and the loop on the slide
REAR = -.16
rail = [block((-.09, .09), (-.85, .85), (REAR - .03, REAR), can, .01), block((-.12, -.08), (-.6, .6), (REAR - .02, REAR + .05), can, .008), block((.08, .12), (-.6, .6), (REAR - .02, REAR + .05), can, .008), block((-.15, .15), (-.12, .2), (REAR, REAR + .07), black, .02)]
both('front_belt_adjuster', on_pillar(rail))
both('front_belt_adjuster_bolts', on_pillar([bolt((0, b, REAR), .1, zinc, (0, 0, 1)) for b in (-.75, .75)]))
ring = raised([(-.3, -.26), (-.24, -.33), (.24, -.33), (.3, -.26), (.3, .02), (.12, .13), (-.12, .13), (-.3, .02)], REAR + .07, REAR + .1, can, .008)
cut(ring, block((-.25, .25), (-.27, -.19), (-1, 1), can, .01))
both('front_belt_loop', on_pillar([ring]))
both('front_belt_loop_nut', on_pillar([bolt((0, .03, REAR + .1), .1, zinc, (0, 0, 1))]))

boot = lambda a, b, c: smax(smax(np.maximum(np.abs(a) - .25, np.where(b < -.03, np.hypot(a, b + .03) - .25, -1)), b - .27, .03), np.abs(c - .03) - .085 + .03 * (a / .25) ** 2, .05)
shell = sculpt('v', lambda a, b, c: smax(boot(a, b, c), -smax(np.abs(a) - .175 + .25 * np.clip(.27 - b, 0, 1), np.maximum(.1 - b, np.abs(c - .03) - .045), .03), .02), (-.28, .28), (-.31, .3), (-.08, .14), black, .02, .3)
both('front_belt_anchor_cover', put([shell], FLOOR, (0, 0, 1), (0, 1, 0)))
both('front_belt_anchor_bolt', put([raised([(-.13, -.14), (.13, -.14), (.17, .08), (-.17, .08)], .0, .03, can, .006), bolt((0, -.05, .03), .09, zinc, (0, 0, 1))], FLOOR, (0, 0, 1), (0, 1, 0)))

# the retractor at the foot of the pillar: the plate with its slots, the spool, its springs and locks at one end, and the tensioner at the other
plate = raised([(-.24, -.45), (-.17, -.8), (.17, -.8), (.24, -.45), (.24, .5), (.1, .62), (.09, 1.05), (-.09, 1.05), (-.1, .62), (-.24, .5)], 0, .035, can, .008)
for b in (-.25, -.36, -.47):
    cut(plate, block((-.15, .15), (b - .025, b + .025), (-.1, .1), can, .01))
reel = [plate, block((-.25, .25), (-.12, .46), (.03, .42), spool, .04), block((-.28, .28), (.4, .5), (.05, .44), black, .03), block((-.24, .24), (.48, .53), (.16, .3), black, .01)]
reel += [lathe((.25, .15, .22), (1, 0, 0), [(0, .27), (.1, .27), (.14, .23), (.15, .1)], black, 40), lathe((-.25, .15, .22), (-1, 0, 0), [(0, .28), (.07, .28), (.12, .24), (.13, .09)], can, 40)]
reel += [block((-.4, -.24), (-.35, .2), (.06, .3), can, .05), pipe([(-.3, -.28, .2), (-.3, -.36, .2), (-.2, -.56, .22), (-.18, -.6, .22)], [.1, .1, .1, .08], zinc, 22), *put(plug([(.05, -.3, 0), (.22, -.38, -.03)], .08, .2), (-.17, -.57, .22), (1, 0, 0), (-.35, 1, 0))]
SPOT = (7.925, 3.66, Z)
on_wall = lambda parts: put(parts, SPOT, (0, 0, 1), (0, 1, 0))
both('front_belt_retractor', on_wall(reel))
both('front_belt_retractor_upper_bolt', on_wall([bolt((0, .95, .035), .08, zinc, (0, 0, 1))]))
both('front_belt_retractor_lower_bolt', on_wall([bolt((0, -.68, .035), .11, zinc, (0, 0, 1))]))

# the buckle beside the front seat
FOOT, LEAN = V((1.09, 5.0, -13.75)), V((0, math.cos(.45), math.sin(.45)))
stem = [strap([(1.1, 3.3, -14.35), (1.1, 3.6, -14.3), (1.09, 4.2, -14.1), tuple(FOOT - LEAN * .3), tuple(FOOT + LEAN * .1)], (0, .4, -1), .1, .025)]
stem[0].data.materials.clear()
stem[0].data.materials.append(black)
wire = pipe(curve([(1.12, 4.9, -13.88), (1.14, 4.3, -14.0), (1.16, 3.6, -14.0), (1.3, 3.2, -13.9), (1.7, 3.1, -13.6)], .2), .025, black, 8)
foot = [*stem, wire, block((1.07, 1.1), (3.2, 3.46), (-14.48, -14.22), can, .01)]
other = [moved(o, (0, 0, 0), 'v', True) for o in foot]
for k, e, low in ((1, '', foot), (-1, '_r', other)):                                 # each is built for its side, so that the word on it reads right
    join('front_buckle' + e, low + put(buckle(case), FOOT * (k, 1, 1), (0, k * LEAN[2], -k * LEAN[1]), tuple(LEAN)))
both('front_buckle_nut', [bolt((1.07, 3.33, -14.35), .09, zinc, (-1, 0, 0))])

# ---- the rear belts. Places are across, up the backrest, and out of its front
TILT = math.radians(25)
UP, OUT = V((0, math.cos(TILT), -math.sin(TILT))), V((0, math.sin(TILT), math.cos(TILT)))
at = lambda x, b, c: tuple(V((x, 5.0, -23.35)) + UP * b + OUT * c)
face = lambda b: float(np.interp(b, (-.3, .2, 1, 2, 3, 4, 5, 5.4, 5.55), (.6, .65, .67, .62, .52, .47, .43, .39, .36)))
on_back = lambda parts, x, b, c: put(parts, at(x, b, c), (1, 0, 0), tuple(UP))
X = (1, 0, 0)
RETRACTOR = V((6.86, 10.02, -26.55))

gate = [(tuple(RETRACTOR + (-.1, .22, .1)), (.1, 0, 1)), ((6.45, 10.4, -26.42), (.1, 0, 1)), ((6.15, 10.38, -26.35), (.15, 0, 1)), ((5.95, 10.37, -26.2), (.45, 0, .9)), (at(5.75, 5.9, -.03), (.85, 0, .5)), (at(5.45, 5.79, .14), X), (at(5.4, 5.775, .3), X), (at(5.4, 5.7, .46), X)]
down = [(at(5.4 + .2 * (5.5 - b) / 5.5, b, face(b) + .11), X) for b in np.linspace(5.5, .25, 22)] + [(at(5.61, -.05, .68), X), (at(5.61, -.3, .5), X)]
path, sides = zip(*gate, *down)
rear = [strap(path, sides)] + on_back(tongue(tongue_black, True), 5.52, 2.2, face(2.2) + .125)
rear += [pipe([at(5.58 + a, .55 + .004 * (-1) ** k, face(.55) + .125) for k, a in enumerate(np.linspace(-.2, .2, 20))], .005, sewn, 5)]
both('rear_belt', rear)
guide = [block((-.38, .36), (-.13, .05), (-.16, .2), grip, .04), block((-.38, .36), (.1, .21), (-.02, .2), grip, .035), block((.28, .37), (-.1, .2), (-.02, .2), grip, .03), block((-.38, -.32), (-.1, .03), (-.02, .2), grip, .02), block((-.38, -.31), (.09, .2), (-.14, .2), grip, .03)]
both('rear_belt_guide', on_back(guide, 5.4, 5.68, .2))
collar = [raised([(-.62, -.075), (.62, -.075), (.64, 0), (.62, .075), (-.62, .075), (-.64, 0)], -.06, .03, light, .02), block((-.56, .56), (-.036, .036), (.01, .036), black, .01)]
both('rear_belt_outlet', put(collar, (6.28, 10.37, -26.4), (0, 0, 1), (.3, 1, 0)))
wheel = [lathe(tuple(RETRACTOR + (-.27, 0, 0)), X, [(0, .12), (.01, .24), (.05, .25), (.06, .2), (.46, .2), (.47, .25), (.52, .25), (.53, .12)], spool, 40), block((6.56, 7.16), (10.2, 10.25), (-26.75, -26.35), can, .01), block((6.58, 7.14), (9.9, 10.22), (-26.83, -26.79), can, .01)]
both('rear_belt_retractor', wheel)
both('rear_belt_bracket', [block((6.66, 7.06), (10.25, 10.29), (-26.9, -26.45), can, .01), block((6.62, 7.1), (10.25, 10.55), (-26.94, -26.9), can, .01)])
both('rear_belt_bracket_bolts', [bolt((x, 10.44, -26.9), .08, zinc, (0, 0, 1)) for x in (6.74, 6.98)])
both('rear_belt_retractor_bolt', [bolt((6.86, 10.29, -26.62), .09, zinc, (0, 1, 0))])

MX = -1.74
mid = [(at(MX, 4.85, .0), X), (at(MX, 5.3, .05), X), (at(MX, 5.79, .1), X), (at(MX, 5.83, .2), X), (at(MX, 5.76, .36), X)] + [(at(MX + .14 * (5.5 - b) / 5.5, b, face(b) + .05 + .06 * max(0, 1 - b)), X) for b in np.linspace(5.5, .25, 22)] + [(at(MX + .15, -.05, .7), X), (at(MX + .15, -.3, .5), X)]
path, sides = zip(*mid)
join('rear_belt_center', [strap(path, sides), *on_back(tongue(tongue_black, True), MX + .07, 2.5, face(2.5) + .065), pipe([at(MX + .12 + a, .55 + .004 * (-1) ** k, face(.55) + .092) for k, a in enumerate(np.linspace(-.2, .2, 20))], .005, sewn, 5)])
lid = [raised([(-.46, -.22), (.46, -.22), (.46, .2), (.36, .3), (-.36, .3), (-.46, .2)], -.03, .06, grip, .03), block((-.29, .29), (-.13, .0), (.04, .066), black, .008), raised([(-.17, -.04), (.17, -.04), (.15, .18), (-.15, .18)], .05, .1, grip, .025)]
join('rear_belt_center_guide', put(lid, at(MX, 5.74, .02), X, tuple(-OUT)))
join('rear_belt_center_retractor', on_back([block((-.27, .27), (-.25, .25), (-.2, .17), spool, .05), lathe((.27, 0, 0), X, [(0, .2), (.06, .19), (.07, .08)], black, 32), lathe((-.27, 0, 0), (-1, 0, 0), [(0, .2), (.06, .19), (.07, .08)], black, 32), block((-.1, .1), (-.52, -.2), (-.03, .0), can, .01)], MX, 4.6, 0))
join('rear_belt_center_nut', on_back([bolt((0, -.42, 0), .09, zinc, (0, 0, 1))], MX, 4.6, 0))

stand = V((0, .74, .67))
for name, spots in (('rear_buckles', ((1.36, 1), (1.04, -1))), ('rear_buckle_r', ((-1.17, -1),))):
    parts = []
    for x, k in spots:
        parts += put(buckle(dark_case, .78), (x, 4.72, -22.78), (0, k * stand[2], -k * stand[1]), tuple(stand))
        parts.append(block((x - .05, x + .05), (4.45, 4.85), (-22.95, -22.75), black, .02))
    join(name, parts)
knob = [raised(box((-.2, .2), (-.22, .2), .08).points, -.03, .03, dark_case, .025), lathe((0, 0, .02), (0, 0, 1), [(0, .115), (.12, .11), (.15, .09), (.16, .05)], dark_case, 32)]
both('rear_seat_knob', put(knob, at(4.72, 5.75, .0), X, tuple(-OUT)))
for o in m.bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
m.export(f'{out}/belts.glb')
