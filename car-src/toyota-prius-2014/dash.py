# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the dashboard of the 2014 Prius Two: the dash with its panels and vents, the center console, the steering wheel, both glove boxes, and the filter housing behind them. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/dash.py OUT_FOLDER [--pictures]

It writes dash.glb. Most parts are solids given by a distance (`sculpt` in shapes.py). `face` is the side of the dash toward the seats, `bridge` the slope from the vents down to the armrest.
Panels are cut from them along outlines, so they follow when a curve changes.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
import airbags
from shapes import curve as bend_line
from shapes import block, bolt, box, join, loft, moved, outline, pipe, rounded, sculpt, seam, smax, smin, step
from shapes import ring as band, text as letters
from skin import curve, field

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

pad = m.material('interior_pad', (.036, .038, .042), 0, .75)
panel = m.material('interior_panel', (.047, .048, .052), 0, .6)
black, gloss = m.material('black_plastic', (.012, .012, .013), 0, .6), m.material('black_gloss', (.006, .006, .007), 0, .12)
silver, satin = m.material('silver_face', (.2, .196, .192), .3, .45), m.material('satin', (.56, .57, .59), .45, .14)
chrome, key = m.material('chrome', (.78, .79, .81), 1, .12), m.material('key', (.17, .173, .18), .1, .5)
skin_wrap, cloth = m.material('wheel_rubber', (.022, .022, .024), 0, .6), m.material('armrest', (.036, .037, .04), 0, .85)
white, foam = m.material('housing', (.66, .65, .6), 0, .5), m.material('filter_paper', (.82, .82, .79), 0, .95)
blue, red = m.material('shift_blue', (.006, .035, .3), .1, .1), m.material('hazard_red', (.5, .015, .015), 0, .35)
bright, navy, lit = m.material('silver_light', (.42, .41, .4), .3, .35), m.material('start_blue', (.008, .02, .07), .1, .15), m.material('lit_green', (.2, .9, .1), 0, .5)
glass = m.material('screen', (.006, .006, .008), 0, .12)
rubber, tray_rug, wire_blue = m.material('cap_rubber', (.016, .016, .017), 0, .7), m.material('tray_liner', (.05, .05, .053), 0, 1), m.material('wire_blue', (.03, .1, .4), 0, .45)
zinc = m.material('zinc_bolt', (.6, .6, .58), .8, .35)
steel, mark = m.material('beam_steel', (.1, .1, .105), .6, .5), m.material('mark', (.6, .61, .62), 0, .6)
glow, lcd = m.material('glow', (.1, .8, .55), 0, .5), m.material('lcd', (.2, .42, .06), 0, .4)
for mat, c, s in ((glow, (.1, .9, .6, 1), 1.0), (lcd, (.2, .5, .05, 1), .35)):
    q = mat.node_tree.nodes['Principled BSDF'].inputs
    q['Emission Color'].default_value, q['Emission Strength'].default_value = c, s

text = lambda words, size, place, mat=mark, thick=.006, wide=1.0: letters(words, size, place, mat, thick, wide)


# ---- the side of the dash toward the seats: how far back it reaches at a height
FACE = curve((9.5, -6.8), (9.3, -6.95), (9.1, -7.12), (8.9, -7.27), (8.6, -7.44), (8.4, -7.53), (8.34, -7.55), (8.2, -7.55), (8.0, -7.54), (7.98, -7.5), (7.6, -7.44), (7.2, -7.2), (6.9, -6.97), (6.6, -6.7), (6.35, -6.52), (6.1, -6.36))
bend = lambda x: .3 * (np.abs(x) / 7) ** 2.5
face = lambda x, y: FACE(y) + bend(x) * (.2 + .8 * step(y, 6.4, 7.6))  # its lower edge is straight, for the hinge of the glove box


def plate(name, edge, mat, thick=.16, r=.045, holes=(), cell=.026, lift=0, front=face, keep=.1, more=None):
    """A panel of the dash inside an outline in x and y. `lift`: how far it stands out."""
    def f(x, y, z):
        d = (front(x, y) - lift - z) * .85
        e = smax(smax(d, -d - thick, .03), edge(x, y), r)
        for h in holes:
            e = smax(e, -h(x, y), .05)
        return more(e, x, y, z) if more else e
    xs, ys = np.arange(-7.4, 7.4, .05), np.arange(3.5, 11, .05)
    inside = edge(xs[:, None], ys[None, :]) < .05
    a, b = xs[inside.any(1)], ys[inside.any(0)]
    zs = front(xs[inside.any(1)][:, None], ys[inside.any(0)][None, :])
    return sculpt(name, f, (a[0], a[-1]), (b[0], b[-1]), (zs.min() - lift - .05, zs.max() + thick * 1.4 + .05), mat, cell, keep)


on_face = lambda x, y, lift=.02, front=face: lambda a, b, h: (x - a, y + b, float(front(x - a, y + b)) - lift - h)

# ---- upper dash: the soft top with the hood over the displays. On the driver's side it reaches down behind the wheel
TOP = curve((-7.3, 9.56), (-6.6, 9.72), (-5.6, 9.88), (-4.6, 10.0), (-3.4, 10.1), (-2, 10.15), (-1, 10.1))
DRIVER = curve((10, -6.1), (9.6, -6.62), (9.2, -6.98), (8.8, -7.18), (8.4, -7.26), (8, -7.28))
side_of = lambda x: step(x, 1.3, 2.9)
hood = lambda x: 1 - step(np.abs(x - .1), 2.3, 5.0)
crest = lambda x, z: (.8 * hood(x) + .02) * step(z, -4.72, -4.5) * (1 - .8 * step(z, -3.6, -1.3))
top = lambda x, z: TOP(z) - .2 * (np.abs(x) / 7) ** 2.2 + crest(x, z)
drive = lambda x, y: DRIVER(y) + bend(x)
DISPLAY = outline([(3.35, 10.12), (3.3, 10.42), (2.4, 10.62), (0, 10.68), (-2.3, 10.62), (-3.1, 10.42), (-3.15, 10.12), (-2.6, 10.0), (0, 9.96), (2.8, 10.0)], 3)
VENT_L = box((5.95, 6.8), (8.68, 9.33), .1)
VENT_R = outline([(-6.12, 9.0), (-6.72, 8.97), (-6.8, 8.36), (-6.18, 8.36)], 3, .1)


def upper(x, y, z):
    t = side_of(x)
    back = (1 - t) * (-7.12 + bend(x)) + t * drive(x, y)
    o = smax((y - top(x, z)) * .85, (back - z) * .9, .1 + .5 * t)
    o = smax(o, field(x, y, z) + .16, .1)
    o = smax(o, np.abs(x) - 7.1, .12)
    s = smax(o, -(o + .2), .02)                                                    # hollow, and open below
    s = smax(s, (1 - t) * 9.43 + t * 8.38 - y, .06)
    s = smax(s, z + 1.35, .05)
    return s


def vent(edge, u, v, front, slats, bar, slant=0):
    """A side vent: a dark box, slats, and the bar with the knob that turns them."""
    a, b = sum(u) / 2, sum(v) / 2
    z = float(front(a, b))
    bowl = sculpt('v', lambda x, y, q: smax(smax(edge(x, y) - .03, np.abs(q - z - .3) - .42, .03), -smax(edge(x, y) + .03, q - z - .5, .03), .02), (u[0] - .06, u[1] + .06), (v[0] - .06, v[1] + .06), (z - .2, z + .8), black, .045, .14)
    fins = [loft('v', [[(x + slant * (v[1] - y) + p, y, float(front(x, y)) + d) for p, d in ((-.012, .03), (.012, .03), (.02, .4), (-.012, .4))] for y in np.linspace(v[0], v[1], 6)], black) for x in np.linspace(u[0], u[1], slats + 2)[1:-1]]
    rod = [(bar + slant * (v[1] - y), y, float(front(bar, y)) + .02) for y in np.linspace(v[0], v[1], 6)]
    grip = (bar + slant * (v[1] - b), b + .02, float(front(bar, b)) - .03)
    return [bowl, *fins, pipe(rod, .022, chrome, 8), block((grip[0] - .075, grip[0] + .075), (grip[1] - .13, grip[1] + .13), (grip[2] - .03, grip[2] + .1), black, .03), block((grip[0] + .02, grip[0] + .07), (grip[1] - .11, grip[1] + .11), (grip[2] - .045, grip[2] + .02), satin, .015)]


soft = sculpt('dash_top', upper, (-7.1, 7.1), (8.3, 11.1), (-7.6, -1.35), pad, .05, .1, None, [(DISPLAY, 'z', -5.2, -3.75, None), (VENT_L, 'z', -7.6, -6.3, None)])
bezel = sculpt('d', lambda x, y, z: smax(smax(smax(DISPLAY(x, y) - .1, field(x, y, z) + .2, .02), z + 3.68, .02), -3.86 - z, .02), (-3.6, 3.7), (9.6, 11), (-3.9, -3.6), gloss, .05, .15)
at_display = lambda x, y: lambda a, b, h: (x - a, y + b, -3.87 - h)
shown = [text(w, s, at_display(x, y), glow, .004) for w, s, x, y in (('READY', .1, 2.55, 10.2), ('F', .1, 2.0, 10.42), ('E', .1, 2.0, 10.18), ('0', .36, 1.35, 10.3), ('MPH', .12, .98, 10.2), ('P', .13, .33, 10.42), ('R', .11, .5, 10.42), ('N', .11, .5, 10.3), ('D', .11, .5, 10.18), ('B', .11, .33, 10.18), ('CHG', .08, -.35, 10.26), ('PWR', .08, -1.35, 10.26), ('12:00', .13, -1.3, 10.46))]
shown += [block((x - w, x + w), (y - h, y + h), (-3.89, -3.86), glow, .004) for x, y, w, h in ((-.85, 10.32, .32, .008), (-.85, 10.22, .4, .008), (-.45, 10.27, .006, .05), (-1.25, 10.27, .006, .05), (-.85, 10.27, .006, .05), (1.82, 10.3, .012, .12), (.76, 10.3, .012, .12))]
side_vents = []
for s in (1, -1):
    ring = lambda g, h: [(s * (6.4 + u * (.36 - g)), float(top(6.4, z0)) + h, z0) for u, z0 in ((-1, -6.17 - g), (1, -6.1 - g), (1, -5.88 + g), (-1, -5.95 + g))][::s]
    side_vents += [loft('v', [ring(0, -.12), ring(0, .0), ring(.03, .01)], panel), loft('v', [ring(.05, 0), ring(.05, .014)], black)] + [block(tuple(sorted((s * (x - .012), s * (x + .012)))), (float(top(6.4, -6.02)) - .02, float(top(6.4, -6.02)) + .02), (-6.1, -5.95), panel, .004) for x in (6.2, 6.33, 6.46, 6.59)]
join('dashboard', [soft, *side_vents, bezel, *shown, *vent(VENT_L, (5.95, 6.8), (8.68, 9.33), drive, 5, 6.35)])

# ---- the dark strip below it: both center vents, and the bar that runs on to the passenger's side
STRIP = lambda x, y: -6.98 + bend(x)
CENTER = box((-1.8, 1.62), (9.12, 9.42), .05)
strip = plate('v', outline([(1.95, 9.5), (-6.35, 9.47), (-6.5, 9.4), (-6.45, 9.27), (-1.95, 9.22), (-1.95, 9.02), (1.75, 9.02)], 1, .08), black, .2, .04, [CENTER], front=STRIP)
box_in = sculpt('v', lambda x, y, z: smax(smax(CENTER(x, y) - .04, np.abs(z + 6.6) - .36, .02), -smax(CENTER(x, y) + .03, z + 6.4, .02), .02), (-1.9, 1.7), (9.05, 9.5), (-7.0, -6.2), black, .045, .2)
fins = [block((x - .012, x + .012), (9.12, 9.42), (-6.86, -6.5), black, .005) for x in np.linspace(-1.7, 1.52, 16)] + [block((-.12, -.06), (9.1, 9.44), (-6.99, -6.6), black, .01)]
rail = pipe([(x, 9.33 - .012 * max(-x - 1.9, 0), float(STRIP(x, 0)) - .02) for x in np.linspace(1.62, -6.38, 40)], .024, chrome, 8)
knobs = [block((x - .17, x + .17), (9.29, 9.38), (-7.06, -6.95), satin, .025) for x in (.8, -.95)]
join('dash_vents', [strip, box_in, *fins, rail, *knobs, text('PASSENGER', .055, on_face(-3.75, 9.27, .004, STRIP))])

# ---- passenger's side: panel with the outer vent, and the end of the dash
turn_in = lambda x, y: face(x, y) + 1.35 * (np.maximum(-x - 6.88, 0) / .35) ** 1.7                # past the vent the dash bends forward to the door
edge_r = plate('v', outline([(-5.98, 9.24), (-6.4, 9.24), (-6.5, 9.42), (-6.86, 9.4), (-6.9, 8.6), (-6.92, 8.02), (-6.05, 8.02)], 1, .06), panel, holes=[VENT_R])
join('dash_vent_panel_r', [edge_r, *vent(VENT_R, (-6.8, -6.12), (8.36, 9.0), face, 4, -6.36, -.09)])
plate('dash_end_r', outline([(-6.885, 9.42), (-7.3, 9.36), (-7.3, 6.7), (-7.1, 6.12), (-6.885, 6.12), (-6.93, 8.0)], 1, .05), panel, thick=.14, front=turn_in)
plate('dash_corner_r', outline([(-6.67, 7.985), (-6.9, 7.985), (-6.89, 7.2), (-6.86, 6.12), (-6.15, 6.12), (-6.2, 6.5), (-6.42, 7.0), (-6.6, 7.5)], 2, .1), panel, thick=.3)

# ---- glove boxes: each has a lid, and a box behind it
LID = outline([(-2.0, 9.2), (-5.98, 9.2), (-6.01, 8.02), (-2.45, 8.02), (-2.45, 8.36), (-2.0, 8.36)], 1, .06)
upper_lid = plate('v', LID, panel, thick=.12)
arms = [loft('v', [[(x + s * .1, y + a, z + b) for s, a, b in ((-1, -.05, 0), (1, -.05, 0), (1, .05, .0), (-1, .05, .0))] for y, z in ((8.95, -6.98), (9.06, -6.88), (9.14, -6.7), (9.12, -6.5))], panel) for x in (-2.35, -5.72)]
join('glove_box_upper_lid', [upper_lid, *arms])
inside = lambda x, y, z: smax(smax(box((-5.75, -2.55), (8.2, 9.05), .1)(x, y), z + 5.95, .12), face(x, y) + .1 - z, .01)
shell = lambda x, y, z: smax(smax(box((-5.95, -2.03), (8.05, 9.17), .08)(x, y), z + 5.86, .08), face(x, y) + .14 - z, .02)
tub = sculpt('v', lambda x, y, z: smax(shell(x, y, z), -inside(x, y, z), .02), (-6, -2), (8, 9.2), (-7.45, -5.8), panel, .05, .2)
header = plate('v', box((-6.55, -2.02), (7.84, 8.04), .02), panel, thick=.35, lift=-.26, r=.02)
catch = [block((x - .06, x + .06), (7.7, 7.86), (-7.2, -7.0), black, .02) for x in (-6.35, -2.25)]
join('glove_box_upper', [tub, header, *catch])

DOOR = outline([(-2.5, 7.975), (-6.63, 7.975), (-6.55, 7.5), (-6.37, 7.0), (-6.15, 6.5), (-6.1, 6.16), (-2.5, 6.16), (-2.42, 6.6), (-2.22, 7.15), (-2.07, 7.6), (-2.5, 7.6)], 1, .12)
HINGE = (6.36, -6.2)                                                               # up and forward: the lower glove box turns around this line
HOOKS = (-2.66, -2.96, -5.62, -5.92)                                                # where it hooks onto the rods, two on each side
door = plate('v', DOOR, panel, thick=.12)
wall = outline([(-7.42, 7.9), (-7.36, 7.3), (-7.1, 6.95), (-6.75, 6.58), (-6.52, 6.52), (-6.46, 6.8), (-6.46, 7.5), (-6.56, 7.9), (-6.62, 8.2), (-7.42, 8.2)], 1)
hollow = lambda x, y, z: smax(box((-5.87, -2.75), (6, 9), .1)(x, y), wall(z, y) + .07, .12)
tray = sculpt('v', lambda x, y, z: smax(smax(smax(box((-5.94, -2.68), (6, 9), .12)(x, y), wall(z, y), .06), -hollow(x, y, z), .015), smax(y - 7.9, face(x, y) + .1 - z, .02), .01), (-6, -2.6), (6.45, 7.95), (-7.5, -6.4), panel, .04, .25)
stops = [block(tuple(sorted((x, x + s * .1))), (7.62, 7.82), (-6.66, -6.5), panel, .03) for x, s in ((-5.92, -1), (-2.7, 1))]
ribs = [loft('v', [[(x + a, y, z + b) for a, b in ((0, -.03), (s * w, -.02), (s * w, .02), (0, .03))] for y in (7.78, low)], panel) for x, s in ((-5.93, -1), (-2.69, 1)) for z, w, low in ((-7.1, .07, 7.35), (-6.96, .05, 7.18), (-6.82, .035, 7.02))]
hooks = [loft('v', [[(x + a, HINGE[0] + r * math.sin(t), HINGE[1] + r * math.cos(t)) for a, r in ((-.05, .062), (.05, .062), (.05, .105), (-.05, .105))] for t in np.radians(np.linspace(60, 248, 14))], panel) for x in HOOKS] + [block((x - .05, x + .05), (HINGE[0] + .03, HINGE[0] + .1), (HINGE[1] - .24, HINGE[1] - .06), panel, .015) for x in HOOKS]
catches = [join('v', [block((x - .13, x + .13), (7.62, 7.88), (z, z + .16), panel, .04), block((x - .05, x + .07), (7.7, 7.82), (z + .14, z + .175), black, .01)]) for x, z in ((-6.2, float(face(-6.2, 7.62)) + .1), (-2.62, float(face(-2.62, 7.62)) + .1))]
felt = block((-5.35, -3.25), (6.78, 7.62), (-6.47, -6.445), foam, .01)
peg = (-6.02, 6.98, -6.72)                                                          # the damper hooks on here, on the right side
join('glove_box', [door, tray, *stops, *ribs, *hooks, *catches, felt, pipe([(-5.9, *peg[1:]), (-6.18, *peg[1:])], .042, panel, 14), pipe([(-5.9, *peg[1:]), (-5.99, *peg[1:])], .1, panel, 14), pipe([(-6.17, *peg[1:]), (-6.2, *peg[1:])], .055, panel, 14)])
up = np.array((0, .68, .73))
eye = loft('v', [[(-6.08 + a, peg[1] + r * math.sin(t), peg[2] + r * math.cos(t)) for a, r in ((-.045, .05), (.045, .05), (.045, .105), (-.045, .105))] for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], black, closed=True)
rod = [np.array((-6.08, *peg[1:])) + up * h for h in (.09, .2, .24, .3, 1.2, 1.26)]
join('glove_box_damper', [eye, pipe(rod, [.05, .06, .1, .125, .125, .1], black, 20), block((-6.3, -5.9), (7.72, 8.05), (-5.9, -5.6), black, .04)])
plate('glove_box_upper_button', box((-2.43, -2.01), (8.03, 8.345), .04), panel, thick=.2, r=.06, lift=.01)
plate('glove_box_button', box((-2.48, -2.03), (7.625, 7.985), .06), panel, thick=.2, r=.06, lift=.01)

# ---- driver's side: lower panel with its switches, the start button, the knee panel
KNEE = curve((8.6, -7.2), (8.2, -7.24), (7.7, -7.2), (7.2, -6.98), (6.7, -6.6))
knee = lambda x, y: KNEE(y) + bend(x)
COLUMN = outline([(2.95, 9), (4.25, 9), (4.25, 7.85), (4.05, 7.5), (3.15, 7.5), (2.95, 7.85)], 2, .2)
BANK = outline([(5.12, 8.2), (6.8, 8.2), (6.82, 7.75), (6.6, 7.52), (6.1, 7.42), (5.55, 7.42), (5.25, 7.55), (5.12, 7.8)], 2, .12)
ARCH = outline([(5.2, 6.0), (5.25, 6.72), (5.5, 6.98), (6.0, 6.98), (6.2, 6.8), (6.24, 6.0)], 2)
LEVER = box((6.3, 6.78), (6.42, 6.94), .04)
low = [plate('v', outline([(4.93, 8.42), (7.08, 8.4), (7.1, 7.5), (7.02, 6.9), (6.9, 6.5), (4.93, 6.5)], 1, .06), panel, thick=.2, front=knee, holes=[BANK, ARCH, LEVER, COLUMN]),
       plate('v', outline([(1.3, 8.6), (4.9, 8.44), (4.9, 8.16), (2.9, 8.18), (2.5, 8.1), (2.3, 7.75), (2.29, 6.55), (1.6, 6.6), (1.3, 7.2)], 1, .06), panel, thick=.2, front=knee, holes=[COLUMN])]
join('knee_airbag', [plate('v', outline([(2.33, 6.62), (4.9, 6.62), (4.9, 7.95), (4.72, 8.12), (4.2, 8.15), (2.95, 8.15), (2.6, 8.1), (2.4, 7.8)], 2, .1), panel, thick=.13, front=knee, holes=[COLUMN]), text('SRS AIRBAG', .09, on_face(3.6, 7.0, .002, knee), pad),
                     *airbags.knee(knee, [tuple(np.array((3.6, 8.78, -9.35)) + np.array((0, math.sin(math.radians(24)), -math.cos(math.radians(24)))) * t) for t in (-4.0, -1.8)])])
join('knee_airbag_bolts', airbags.knee_bolts(knee))
inset_bank = lambda x, y: knee(x, y) + .07
blank = lambda x, y, w=.125, h=.17: plate('v', box((x - w, x + w), (y - h, y + h), .025), black, thick=.08, r=.03, front=inset_bank, lift=.035, cell=.024)
dial = lambda x, y, u, v: (lambda p, q: np.hypot((p - x) / u, (q - y) / v) * v - v)
bank = [plate('v', lambda x, y: BANK(x, y) - .02, panel, front=inset_bank, thick=.12), *[blank(x, y) for x, y in ((6.02, 7.99), (5.7, 7.99), (5.38, 7.99), (6.02, 7.61), (5.7, 7.61))],
        plate('v', box((6.2, 6.7), (7.62, 8.13), .05), black, thick=.08, front=inset_bank, lift=.02, cell=.024), plate('v', box((6.33, 6.57), (7.98, 8.08), .04), key, thick=.08, r=.03, front=inset_bank, lift=.05, cell=.02),
        plate('v', dial(6.45, 7.79, .17, .13), key, thick=.08, r=.04, front=inset_bank, lift=.055, cell=.02), plate('v', box((6.03, 6.08), (7.53, 7.69), .02), key, thick=.08, r=.02, front=inset_bank, lift=.06, cell=.018),
        text('L  R', .07, on_face(6.45, 8.03, .053, inset_bank)), text('MIRROR', .05, on_face(6.45, 7.79, .058, inset_bank))]
handle = [plate('v', box((6.32, 6.76), (6.44, 6.92), .04), black, thick=.2, front=knee, lift=.05), loft('v', [[(x, y, float(knee(6.54, y)) - .056 - h) for x, y in ((6.66, 6.62), (6.44, 6.62), (6.46, 6.7), (6.54, 6.73), (6.66, 6.68))] for h in (0, .006)], mark)]
join('hood_release', handle)
pod = plate('v', outline([(1.0, 8.56), (2.85, 8.5), (2.8, 7.9), (2.4, 7.5), (1.0, 7.3)], 3), black, thick=.12, front=knee, lift=.05)
P = (1.82, 8.08)
dish = lambda r: (lambda x, y: np.hypot(x - P[0], y - P[1]) - r)
start = [plate('v', dish(.205), chrome, thick=.1, r=.05, front=knee, lift=.09, cell=.022), plate('v', dish(.165), navy, thick=.12, r=.04, front=knee, lift=.115, cell=.022), text('POWER', .068, on_face(P[0], P[1] + .025, .12, knee), lit), block((P[0] - .035, P[0] + .035), (P[1] + .095, P[1] + .115), (float(knee(*P)) - .125, float(knee(*P)) - .1), black, .008)]
start += [pipe([on_face(P[0], P[1] - .06, .122, knee)(.036 * math.sin(a), .036 * math.cos(a), 0) for a in np.radians(np.linspace(35, 325, 16))], .005, lit, 5), pipe([on_face(P[0], P[1] - .06, .122, knee)(0, h, 0) for h in (.005, .045)], .005, lit, 5)]
join('dash_lower_l', [*low, *bank, pod])
join('start_button', start)

# ---- the console: from the vents it slopes down between the seats like a bridge, open below
RISE = curve((-6.9, 9.35), (-7.08, 9.05), (-7.5, 8.4), (-8.0, 7.82), (-8.7, 7.4), (-9.5, 7.1), (-10.4, 6.82), (-11.0, 6.55), (-11.3, 6.37), (-11.7, 6.1))
UNDER = curve((-6.6, 4.76), (-7.0, 4.86), (-7.3, 5.3), (-7.7, 5.95), (-8.2, 6.36), (-8.8, 6.42), (-9.6, 6.15), (-10.4, 5.82), (-11.0, 5.84), (-11.4, 5.93), (-11.7, 5.95))
LEFT = curve((-6.9, 2.12), (-7.36, 2.1), (-7.46, 1.64), (-7.56, 1.42), (-7.72, 1.26), (-7.95, 1.13), (-8.2, 1.05), (-8.9, .92), (-9.8, .85), (-10.6, .79), (-11.4, .73))
RIGHT = curve((-6.9, 2.42), (-7.2, 2.3), (-7.5, 1.98), (-7.8, 1.6), (-8.2, 1.36), (-8.7, 1.23), (-9.3, 1.11), (-10, .97), (-11.4, .77))
LEFT_LOW = curve((5.0, 1.46), (6.5, 1.6), (7.2, 1.42), (8.1, 1.4), (8.35, 1.46), (8.5, 1.72), (8.62, 2.05), (9.5, 2.12))               # on the driver's side it makes room for the power button
RIGHT_LOW = curve((4.8, 1.46), (5.4, 1.6), (5.9, 2.15), (6.2, 2.4), (6.6, 2.34), (7.15, 2.14), (7.6, 2.0), (8.2, 1.97), (9.5, 1.97))      # on the other side it follows the edge of the glove box
SWING = curve((0, 2.36), (.55, 2.33), (1.27, 2.13), (1.6, 2.0), (1.8, 1.95), (2.2, 1.93), (6, 1.93))        # clear of the glove box, at a distance from its hinge
zz = np.linspace(-7.08, -11.7, 900)
ss = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zz), np.diff(RISE(zz))))])
way = lambda z: np.interp(-z, -zz, ss)                                              # how far down the slope
back = lambda s: np.interp(s, ss, zz)
level = lambda z: 1 / np.sqrt(1 + ((RISE(z + .02) - RISE(z - .02)) / .04) ** 2)
off = lambda y, z: (y - RISE(z)) * level(z)                                          # height above the slope
SHIFT = (.17, 2.6)
ring = lambda r: (lambda x, s: np.hypot(x - SHIFT[0], s - SHIFT[1]) - r)
LIDS = outline([(.52, 3.52), (-.08, 3.46), (-.64, 3.5), (-.76, 3.58), (-.79, 3.72), (-.71, 4.5), (-.62, 4.68), (-.46, 4.74), (.36, 4.74), (.5, 4.68), (.57, 4.5), (.62, 3.74), (.6, 3.6)], 2)


def bridge(x, y, z):
    w = smax(smax(x - LEFT(z), x - LEFT_LOW(y), .2), smax(smax(-x - RIGHT(z), -x - RIGHT_LOW(y), .2), -x - SWING(np.hypot(y - HINGE[0], z - HINGE[1])), .06), .1)
    o = smax(smax(off(y, z), w, .08 + .12 * step(-z, 7.2, 8.4)), (UNDER(z) - y) * .7, .2)
    return smax(smax(o, z + 6.95, .05), -11.36 - z, .3)


NOTCH = box((-.43, .29), (4.6, 4.95), .13)


def trim(x, y, z):
    """The bridge with the hollow for the finger that lifts the lid, and the hole for the shifter."""
    dip = smax(NOTCH(x, way(z)), -.1 - off(y, z) + .3 * np.maximum(way(z) - 4.8, 0), .05)
    well = smax(ring(.45)(x, way(z)), -.3 - off(y, z), .03)                              # for the shifter
    return smax(smax(bridge(x, y, z), -dip, .04), -well, .02)


def patch(name, edge, mat, lo=-.05, hi=.03, r=.03, cell=.045, keep=.3, holes=(), curved=None, cuts=()):
    """A piece on the slope. Its outline is in x and the way down the slope, `lo` and `hi` are heights above it."""
    def f(x, y, z):
        d, s = off(y, z), way(z)
        e = smax(smax(d - hi - (curved(x, s) if curved else 0), lo - d, .02), edge(x, s), r)
        for h in holes:
            e = smax(e, -h(x, s), .02)
        return e
    xs, sv = np.arange(-2.2, 2.2, .03), np.arange(0, 5.4, .03)
    ins = edge(xs[:, None], sv[None, :]) < .03
    a, b = xs[ins.any(1)], back(sv[ins.any(0)])
    q = np.linspace(b.min(), b.max(), 50)
    return sculpt(name, f, (a[0] - .03, a[-1] + .03), (RISE(q).min() + lo - .08, RISE(q).max() + hi + .12), (b.min() - .1 - hi, b.max() + .1 + hi), mat, cell, keep, None, cuts)


def slope_at(x, s, h=0):
    z = float(back(s))
    g = float((RISE(z + .02) - RISE(z - .02)) / .04)
    n = math.hypot(g, 1)
    return x, float(RISE(z)) + h / n, z - h * g / n


FLUSH = .035                                                                         # the face of the panel, above the slope
on_slope = lambda x, s, h0=FLUSH + .022: lambda a, b, h: slope_at(x - a, s - b, h0 + h)


def inset(points, d):
    """A flat outline without inward corners, made smaller by d."""
    p = np.array(points, float)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, np.roll(p, -1, 0))) < 0:
        p = p[::-1]
    e = np.roll(p, -1, 0) - p
    n = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1, keepdims=True)
    return np.array([np.linalg.solve([n[i - 1], n[i]], [n[i - 1] @ p[i] + d, n[i] @ p[i] + d]) for i in range(len(p))])


def pane(points, mat, lo, hi, place=slope_at, gap=.0, r=.12, edge=.008):
    """A flat key or window with an outline on a surface. `place` turns a spot on it and a height into a point."""
    return loft('v', [[place(a, b, h) for a, b in rounded(inset(points, gap + d), 2, r)] for d, h in ((0, lo), (0, hi - edge), (edge, hi))], mat)


oblong = lambda u, v: [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])]
keycap = lambda points, mat=silver: [pane(points, black, 0, FLUSH + .008, gap=-.004), pane(points, mat, 0, FLUSH + .02, gap=.007)]
crack = lambda points, r=.009: pipe([slope_at(x, s, FLUSH) for x, s in points], r, black, 6)
bar = lambda x, s, w: pipe([slope_at(x - w, s, FLUSH + .018), slope_at(x + w, s, FLUSH + .018)], .014, black, 8)
dot = lambda x, s, mat=black, r=.02: pipe([slope_at(x, s, FLUSH + .01), slope_at(x, s, FLUSH + .024)], r, mat, 12)


def ink(lines, place, size=1.0, mat=mark, r=.0055):
    """A drawn sign: lines through points right and up from its middle."""
    return [pipe([place(a * size, b * size, .001) for a, b in l], r, mat, 5) for l in lines]


arc = lambda x, y, rx, ry, a, b, n=12: [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in np.radians(np.linspace(a, b, n))]
wave = lambda x, y0, y1: [(x + .05 * math.sin(6.3 * k), y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 7)]
CAR = [[(-.5, -.14), (-.5, .04), (-.28, .1), (-.14, .26), (.14, .26), (.3, .1), (.5, .04), (.5, -.14), (-.5, -.14)]]
SIGNS = {'fan': [arc(.24 * math.cos(q), .24 * math.sin(q), .17, .17, 0, 360) for q in (.52, 2.62, 4.71)],
         'inside': CAR + [[(.1, -.02), (-.12, -.02), (-.05, .05)], [(-.12, -.02), (-.05, -.09)]], 'outside': CAR + [[(-.62, .36), (.1, 0)], [(.1, 0), (-.02, .0)], [(.1, 0), (.04, .1)]],
         'front': [arc(0, -.9, 1.35, 1.25, 65, 115) + [(-.38, -.18)] + arc(0, -.9, .9, .72, 115, 65) + [(.57, .23)]] + [wave(x, -.36, .1) for x in (-.18, 0, .18)],
         'rear': [[(-.42, .3), (.42, .3), (.42, -.2), (-.42, -.2), (-.42, .3)]] + [wave(x, -.36, .12) for x in (-.2, 0, .2)],
         'seat': [arc(.28, .32, .08, .08, 0, 360), [(.2, .14), (.08, -.22), (-.2, -.22), (-.34, -.42)], [(-.45, .12), (-.12, .12)], [(-.12, .12), (-.22, .2)], [(-.12, .12), (-.22, .04)]],
         'phone': [arc(0, -.12, .34, .3, 25, 155), [(-.4, .0), (-.2, .0)], [(.2, .0), (.4, .0)], [(-.2, -.3), (.2, -.3), (.12, -.05), (-.12, -.05), (-.2, -.3)]],
         'handset': [[(-.3, .32), (-.12, .3), (-.1, .12), (-.2, .08), (-.06, -.12), (.12, -.2), (.16, -.1), (.32, -.18), (.3, -.34), (.1, -.36), (-.2, -.12), (-.34, .16), (-.3, .32)]], 'play': [[(-.4, .22), (-.05, 0), (-.4, -.22), (-.4, .22)], [(.1, .22), (.1, -.22)], [(.28, .22), (.28, -.22)]],
         'speaker': [[(-.2, .1), (-.05, .1), (.15, .3), (.15, -.3), (-.05, -.1), (-.2, -.1), (-.2, .1)]], 'up': [[(-.3, -.12), (0, .15), (.3, -.12)]], 'down': [[(-.3, .12), (0, -.15), (.3, .12)]],
         'eject': [[(-.3, -.05), (0, .25), (.3, -.05), (-.3, -.05)], [(-.3, -.2), (.3, -.2)]], 'warn': [[(-.5, -.36), (0, .5), (.5, -.36), (-.5, -.36)], [(-.24, -.21), (0, .2), (.24, -.21), (-.24, -.21)]]}
sign = lambda n, x, s, size=.13, mat=mark, h=FLUSH + .02: ink(SIGNS[n], on_slope(x, s, h), size, mat)

# the bridge, and the panel on it: it wraps around the driver's edge, and on the right it ends in a curve toward the lid
body = sculpt('v', trim, (-2.5, 2.15), (4.7, 9.4), (-11.5, -6.9), panel, .036, .3)
edge_l = lambda z: np.minimum(LEFT(z), LEFT_LOW(RISE(z)))
END = 3.54
FACEPLATE = outline([(2.6, -.1), (2.6, END), (.79, END), (.26, 3.36), (-.19, 3.15), (-.55, 2.93), (-.79, 2.68), (-.96, 2.4), (-1.08, 1.95), (-1.16, 1.5), (-1.24, .8), (-1.31, .1), (-1.31, -.1)], 1, .1)


def face_shell(x, y, z):
    d, s = bridge(x, y, z), way(z)
    o = smax(smax(smax(d - FLUSH, -.05 - d, .02), FACEPLATE(x, s), .03), smax(-.36 - off(y, z), z + 7.0, .02), .03)
    return smax(o, -ring(.5)(x, s), .02)


plate_c = sculpt('v', face_shell, (-1.4, 2.15), (6.8, 9.35), (-10.1, -6.98), silver, .027, .28)
# the radio: a panel with a column of keys on each side of the screen. It gets narrower toward its lower edge
IN = lambda x, s: (x * (1 - .12 * (s - .08)), s)
slim = lambda u, v: [IN(*p) for p in oblong(u, v)]
controls = [crack([IN(x, s) for x, s in ((1.22, .08), (1.22, 1.17), (-1.22, 1.17), (-1.22, .08), (1.22, .08))])]
controls += [pane([(.64, .21), (-.64, .21), (-.73, .97), (.73, .97)], bright, 0, FLUSH + .012, edge=.004, r=.03), pane(oblong((-.62, .62), (.255, .92)), glass, 0, FLUSH + .03, r=.03), pane([(.68, .115), (-.68, .115), (-.62, .15), (.62, .15)], black, 0, FLUSH + .01, edge=.003)]
ROWS = (.37, .52, .68, .85, 1.01, 1.17)
dimple = lambda x, s, r=.03: loft('v', [[slope_at(x + r * k * math.cos(t), s + r * k * math.sin(t), FLUSH + h) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)] for k, h in ((1, .01), (1, .024), (.8, .022))], bright)
for k in (1, -1):
    controls.append(crack([IN(k * .81, .08), IN(k * .81, 1.17)]))
    controls += [pipe([slope_at(k * 1.0, .22, h) for h in (.02, .16, .18)], [.105, .1, .088], black, 32), pipe([slope_at(k * 1.0, .22, h) for h in (.02, FLUSH + .008)], [.115, .112], black, 32)]
    for v, w in zip(ROWS, ROWS[1:]):
        controls += keycap(slim((k * .82, k * 1.21), (v, w)))
    controls += [bar(IN(k * 1.0, v)[0], v, .13) for v in (ROWS[1:4] if k < 0 else (ROWS[1], ROWS[3]))]
mid = lambda i: (ROWS[i] + ROWS[i + 1]) / 2
controls += [text(w, z, on_slope(*IN(x, s), h)) for w, z, x, s, h in (('PWR', .035, 1.12, .115, FLUSH), ('VOL', .035, .88, .115, FLUSH), ('TUNE', .035, -.9, .115, FLUSH), ('SCROLL', .035, -1.12, .115, FLUSH), ('SEEK', .058, 1.03, mid(1), FLUSH + .022), ('TRACK', .058, 1.03, mid(2), FLUSH + .022), ('AUDIO', .058, .99, mid(3), FLUSH + .022), ('SETUP', .058, -1.0, mid(1), FLUSH + .022), ('CAR', .058, -1.0, mid(2), FLUSH + .022))]
controls += [dimple(*IN(.905, mid(i))) for i in (1, 2)] + [q for n, x, i, z in (('eject', 1.0, 0, .08), ('play', -1.0, 0, .08), ('handset', -1.0, 3, .08), ('up', .905, 1, .045), ('down', .905, 2, .045)) for q in sign(n, *IN(x, mid(i)), z, mark, FLUSH + .024)]
controls += [q for k in (1, -1) for q in ink([[(.05, .075 * k), (0, .075 * k), (0, 0)]], on_slope(*IN(1.185, ROWS[2]), FLUSH + .022)) + ink([[(-.02, .075 * k), (0, .075 * k), (0, 0)]], on_slope(*IN(.845, ROWS[2]), FLUSH + .022))]
controls += keycap(oblong((1.34, 1.52), (.1, .22))) + [pipe([slope_at(x, .31, FLUSH - .01), slope_at(x, .31, FLUSH + .015)], .03, gloss, 14) for x in (1.33, 1.43, 1.53)]       # the lamps for the belts and the airbag
# the climate panel: places on it are from left, 1 to -1, and down, 0 to 1
AIR = lambda u, v: (u * (1.03 - .05 * v), 1.29 + .45 * v + .025 * u * u)
cell_at = lambda a, b, c, d: [AIR(a, c), AIR((a + b) / 2, c), AIR(b, c), AIR(b, d), AIR((a + b) / 2, d), AIR(a, d)]
COLS = [(a, b, c, d) for a, b in ((1, .64), (-.64, -1)) for c, d in ((0, .33), (.33, .66), (.66, 1))] + [(a, b, .66, 1) for a, b in ((.64, .19), (.19, -.09), (-.09, -.36), (-.36, -.64))]
for c in COLS:
    controls += keycap(cell_at(*c))
controls += [pane(cell_at(.64, -.64, 0, .66), glass, 0, FLUSH + .016, gap=.004, r=.05), pane(cell_at(.5, -.5, .13, .5), lcd, 0, FLUSH + .036, r=.03)]
controls += [bar(AIR(k * .82, 0)[0], AIR(k * .82, v)[1], .12) for k in (1, -1) for v in (.33, .66)]
on_air = lambda u, v, h=FLUSH + .022: on_slope(*AIR(u, v), h)
controls += [text(w, z, on_air(u, v)) for w, z, u, v in (('OFF', .075, .77, .5), ('AUTO', .075, .78, .83), ('A/C', .07, -.24, .83), ('FRONT', .035, -.84, .6), ('REAR', .035, -.84, .94))]
controls += [text(w, z, on_air(u, .31, FLUSH + .037), black) for w, z, u in (('72', .11, .3), ('68', .09, -.17))]
controls += [q for n, u, v, z in (('fan', .92, .5, .07), ('inside', .47, .83, .12), ('outside', .31, .83, .12), ('seat', .03, .83, .1), ('front', .09, .8, .06), ('seat', -.54, .83, .1), ('fan', -.47, .8, .04), ('fan', -.82, .17, .07), ('front', -.84, .43, .1), ('rear', -.84, .79, .1), ('up', -.93, .17, .05), ('down', -.71, .17, .05)) for q in sign(n, *AIR(u, v), z, mark, FLUSH + .024)]
controls += [dimple(*AIR(u, .17), .034) for u in (.92, .72, -.71, -.93)]
controls += [loft('v', [[on_air(u, .17, FLUSH + .026)(a, k * b, h) for a, b in ((-.02, -.015), (.02, -.015), (0, .02))][::k] for h in (-.006, .003)], mat) for u, k, mat in ((.92, -1, wire_blue), (.72, 1, red))]
controls += [dot(*AIR(u, v)) for u, v in ((.95, .83), (.6, .83), (-.12, .83), (-.4, .83), (-.7, .5), (-.7, .83), (.225, .83))]
controls.append(crack([(x, 1.79 + .02 * x * x) for x in np.linspace(float(edge_l(back(1.8))) + .02, -1.0, 24)], .01))      # where the shifter's part of the panel begins
# around the shifter: P, the three modes, and the hazard switch
PARK = [(.73, 1.91), (.37, 1.89), (.36, 2.1), (.72, 2.13)]
controls += [pane(PARK, black, 0, FLUSH + .012, r=.2, gap=-.012), pane(PARK, silver, 0, FLUSH + .022, r=.2, gap=.01), text('P', .085, on_slope(.48, 2.01)), dot(.62, 2.02)]
controls += ink([[(-.055, -.055), (.055, -.055), (.055, .055), (-.055, .055), (-.055, -.055)]], on_slope(.48, 2.01))
low = lambda x: 1.83 - .14 * x
for a, b, w in ((-.17, -.43, 'EV'), (-.43, -.68, 'ECO'), (-.68, -.93, 'PWR')):
    controls += keycap([(a, low(a)), (b, low(b)), (b - .01, low(b) + .17), (a - .01, low(a) + .17)])
    controls += [text(w, .058, on_slope((a + b) / 2, low((a + b) / 2) + .06)), text('MODE', .034, on_slope((a + b) / 2, low((a + b) / 2) + .115))]
    m_at = on_slope((a + b) / 2, low((a + b) / 2) + .085)
    controls += ink([[(-.05, -.065), (.05, -.065)]] if w == 'ECO' else [[(-.075, -.055), (.075, -.055), (.075, .06), (-.075, .06), (-.075, -.055)]], m_at, 1, mark, .004)
HAZARD = (-.62, 2.33)
round_at = lambda c, r, h: [slope_at(c[0] + r * math.cos(t), c[1] + r * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
controls += [loft('v', [round_at(HAZARD, r, h) for r, h in ((.146, 0), (.146, FLUSH + .006), (.13, FLUSH + .004))], black), loft('v', [round_at(HAZARD, r, h) for r, h in ((.132, 0), (.132, FLUSH + .02), (.12, FLUSH + .032), (.06, FLUSH + .038))], red), *sign('warn', *HAZARD, .11, mark, FLUSH + .038)]
join('console', [body])
join('center_panel', [plate_c, *controls])
join('console_lid', [patch('v', lambda x, s: LIDS(x, s) + .015, panel, -.09, .014, .04, .026, .3, curved=lambda x, s: -.055 * np.exp(-((s - 4.76) / .13) ** 2 - ((x + .07) / .34) ** 4)), pipe([slope_at(*p, .002) for p in np.vstack([LIDS.points, LIDS.points[:1]])], .012, black, 6)])

# ---- shifter: three bright steps around a dark bowl with its slots, and the short lever. The knob is silver, with a blue face toward the driver
BOWL = lambda x, s: -.1 + .075 * np.clip(1 - (np.hypot(x - SHIFT[0], s - SHIFT[1]) / .39) ** 2, -.2, 1)
dark = m.material('shift_bowl', (.012, .012, .013), 0, .2)
DISH = [(r, float(BOWL(SHIFT[0] + r, SHIFT[1]))) for r in (.43, .39, .34, .28, .22, .16, .1, .04, .004)] + [(.004, -.3), (.43, -.3)]
bowl = loft('v', [[slope_at(SHIFT[0] + r * math.cos(t), SHIFT[1] + r * math.sin(t), h) for r, h in DISH] for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], dark, 40, True)
STEPS = ((.527, 0), (.525, .05), (.505, .062), (.471, .054), (.467, .04), (.46, .05), (.428, .042), (.424, .028), (.417, .038), (.385, .028), (.371, -.02), (.376, -.1), (.505, -.06))
rim = loft('v', [[slope_at(SHIFT[0] + r * math.cos(t), SHIFT[1] + r * math.sin(t), h) for r, h in STEPS] for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)], satin, 25, True)
slots = [loft('v', [[slope_at(SHIFT[0] + x, SHIFT[1] + s, float(BOWL(SHIFT[0] + x, SHIFT[1] + s)) + h) for x, s in box(u, v, .05).points] for h in (-.02, .012 + .001 * k)], m.material('slot', (0, 0, 0), 0, 1)) for k, (u, v) in enumerate((((.09, .2), (-.2, .19)), ((-.05, .15), (-.09, .02)), ((-.1, .01), (-.09, .2))))]
KT, KN = np.array((0, .69, .724)), np.array((0, .724, -.69))                         # up along the blue face, and out of it
foot = np.array(slope_at(SHIFT[0] - .05, SHIFT[1] + .05, -.12))
head = foot + (0, .62, -.03)
THICK = curve((-.66, .11), (-.45, .135), (-.28, .18), (-.12, .228), (.03, .262), (.15, .264), (.26, .225), (.34, .14))


def knob(a, b, h):
    p, c = b * .655 + h * .755, b * .755 - h * .655
    return smax(smax((np.hypot(a, c * 1.06) - THICK(p)) * .85, h - .17 + .5 * (a * a + b * b), .1), p - .33, .1)


to_knob = lambda p: head + p[:, :1] * [-1, 0, 0] + p[:, 1:2] * KT + p[:, 2:] * KN
FACE_BLUE = [(-.175, .5), (.5, .5), (.5, -.1), (.24, -.2), (.17, -.28), (.12, -.315), (.07, -.315), (.0, -.27), (-.07, -.18), (-.125, -.06), (-.158, .07), (-.172, .2)]
grip = sculpt('v', knob, (-.32, .32), (-.62, .4), (-.62, .3), satin, .02, .4, to_knob, [(FACE_BLUE, 'z', -.07, 1, blue)])
high = np.linspace(.3, -.3, 600)


def land(f, a, b):
    """How high the surface of f lies over a spot."""
    v = np.asarray(f(np.full(600, a), np.full(600, b), high)) < 0
    return float(high[v.argmax()])


on_knob = lambda x, y: lambda a, b, h: tuple(to_knob(np.array([(x + a, y + b, land(knob, x + a, y + b) + .001 + h)]))[0])
weave = m.material('shift_weave', (.012, .07, .42), .1, .2)                            # a fine grid shows in the blue
BLUE = outline(FACE_BLUE, 0)
grid = [[(u, v) for v in np.linspace(-.3, .27, 40)] for u in np.arange(-.15, .25, .033)] + [[(u, v) for u in np.linspace(-.17, .25, 32)] for v in np.arange(-.29, .27, .033)]
grid = [[p for p in l if BLUE(*p) < -.012 and np.hypot((p[0] - .01) / .215, (p[1] + .02) / .275) < 1] for l in grid]
weft = [pipe([on_knob(0, 0)(*p, -.0015) for p in l], .0028, weave, 4) for l in grid if len(l) > 2]
marks = weft + [text(w, .1, on_knob(x, y), mark, .003) for w, x, y in (('R', -.045, .15), ('N', -.04, .035), ('D', -.03, -.08), ('B', .09, -.08))]
marks += ink([[(.115, .058), (.038, .058), (.024, .07), (.024, .118)], [(.01, .102), (.024, .122), (.038, .102)], [(.115, .037), (.02, .037)], [(.036, .05), (.016, .037), (.036, .024)], [(.115, .016), (.038, .016), (.024, .004), (.024, -.042)], [(.01, -.026), (.024, -.046), (.038, -.026)], [(.135, .02), (.135, -.026)], [(.121, -.012), (.135, -.032), (.149, -.012)], arc(.135, .037, .01, .01, 0, 360)], on_knob(0, 0), 1, mark, .0042)
join('shifter', [bowl, rim, *slots, grip, *marks])

# ---- the console on the floor: an open tray below the bridge, the cup holder, and the armrest on its box
WIDE = curve((-6.2, 1.5), (-8, 1.35), (-10, 1.04), (-11, .97), (-16.2, .96))
HIGH = curve((-6.0, 5.2), (-6.8, 4.86), (-7.6, 4.5), (-8.6, 4.42), (-9.4, 4.68), (-10.2, 5.35), (-10.9, 5.94), (-11.6, 6.4), (-12.1, 6.5), (-16.2, 6.5))
DEEP = curve((-6.5, 3.55), (-9.7, 3.55), (-10.1, 3.75), (-10.4, 4.7), (-10.7, 5.5), (-11.1, 5.86), (-11.8, 6.05))          # the floor of the tray. It rises behind it to the cup holder
CUP_AT, CUP_R = -12.36, .69
gun = m.material('gunmetal', (.13, .131, .136), .3, .42)


def floor_box(x, y, z):
    o = smax(smax(np.abs(x) - WIDE(z), (y - HIGH(z)) * .85, .16), smax(z + 6.62, -16.1 - z, .1), .05)
    wall = (z + 6.98 + (4.75 - y) * .75) * .8                                        # the slanted panel in front, with the outlet
    o = smax(o, -smax(smax(np.abs(x) - WIDE(z) + .16, (DEEP(z) - y) * .6, .12), smax(wall, -11.49 - .2 * (x / .9) ** 2 - z, .05), .08), .06)
    return smax(o, 2.45 + .75 * (1 - step(np.abs(x), .85, 1.3)) - y, .02)          # hollow below, where the floor rises over the exhaust


def along(path, profile, mat, angle=35):
    """A strip along a level path. Its cross-section is in places outward and up."""
    p = np.array(path, float)
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
    return loft('v', [[(x + u * a, y0 + v, z + w * a) for a, v in profile] for (x, z), (u, w), y0 in zip(p, n, HIGH(p[:, 1]))], mat, angle)


u_line = lambda r, end=-12.95: [(-r, z) for z in np.linspace(end, CUP_AT, 6)[:-1]] + [(-r * math.cos(t), CUP_AT + r * math.sin(t)) for t in np.linspace(0, math.pi, 40)] + [(r, z) for z in np.linspace(CUP_AT, end, 6)[1:]]
sgn = 1 if along(u_line(CUP_R), [(0, 0), (.1, 0), (.1, .1)], satin).data.vertices[1].co.x < -CUP_R - .05 else -1       # which side of the path is out
bpy.data.objects.remove(bpy.context.scene.objects['v'])
cup_ring = along(u_line(CUP_R), [(sgn * a, v) for a, v in ((-.004, -.12), (-.004, .012), (.012, .026), (.05, .03), (.075, .012), (.078, -.04))][::sgn], satin)
slant = lambda u, v, h=0: (u, 4.2 + .8 * v + .6 * h, -7.3925 + .6 * v - .8 * h)       # on the slanted panel: across, up, and out of it
on_slant = lambda u, v, h0: lambda a, b, h: slant(u - a, v + b, h0 + h)
outline_o = np.array(box((-.86, .86), (-.5, .52), .16).points)
socket = [pipe([slant(*p, 0) for p in np.vstack([outline_o, outline_o[:1]])], .011, black, 6)]
socket += [pane(oblong((.19, .41), (-.13, .19)), black, -.03, .012, slant, -.008, .1), pane(oblong((.19, .41), (-.13, .19)), black, -.03, .035, slant, .004, .1, .014)]      # the blank cover, and the outlet with its cap
turned_at = lambda r, h, n=40, k=0: [slant(-.24 + (r + k * (i % 2)) * math.cos(t), .02 + (r + k * (i % 2)) * math.sin(t), h) for i, t in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False))]
socket += [loft('v', [turned_at(r, h) for r, h in ((.215, -.05), (.215, .012), (.2, .028), (.18, .03))], black), loft('v', [turned_at(r, h, 48, -.006) for r, h in ((.178, 0), (.178, .06), (.165, .078), (.13, .082))], rubber), pane([(-.3, .17), (-.18, .17), (-.19, .29), (-.29, .29)], rubber, .02, .07, slant, 0, .2, .015)]
socket += [text('12V', .085, on_slant(-.24, .04, .083), key, .003), text('120W', .055, on_slant(-.24, -.05, .083), key, .003)]
rug = loft('v', [[(s * (float(WIDE(z)) - .19), h, z) for s, z in [(1, z) for z in np.linspace(-7.86, -9.75, 9)] + [(-1, z) for z in np.linspace(-9.75, -7.86, 9)]] for h in (3.5, 3.585)], tray_rug)
box_line = [seam(floor_box, [(y, z) for z in np.linspace(-12.9, -16.0, 14)], 'x', k * 2, 0, black) for k in (1, -1) for y in (6.2,)] + [seam(floor_box, [(y, -12.82) for y in np.linspace(6.42, 5.6, 8)], 'x', k * 2, 0, black) for k in (1, -1)]
GUN = [(8, -11.44), (6.05, -11.44), (5.9, -11.5), (5.82, -11.62), (5.78, -11.8), (5.72, -12.82), (8, -12.82)]
CUP, SHAFT = u_line(CUP_R, -13.7), [(.5 * math.cos(a), -12.3 + .5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]      # the recess, and the round cup in it
flap = loft('v', [[(.56 * k * math.cos(a), y, -13.3 + .45 * k * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)] for k, y in ((1, 6.3), (1, 6.37), (.95, 6.39))], black)
join('floor_console', [sculpt('v', floor_box, (-1.55, 1.55), (2.4, 6.7), (-16.15, -6.05), panel, .04, .28, None, [(CUP, 'y', 6.16, 8, None), (SHAFT, 'y', 5.62, 8, None), (u_line(CUP_R + .015, -13.72), 'y', 5.55, 6.44, black), (GUN, 'x', -2, 2, gun)]), cup_ring, flap, *socket, rug, *box_line])


def rest(x, y, z):
    o = smax(smax(np.abs(x) - .95, y - 7.06 + .06 * x * x + .12 * step(-z, 15.2, 16.3), .24), 6.52 - y, .06)
    front = (z + 12.76 + .5 * (1 - step(np.abs(x), .08, .9))) * .8                  # it curves back around the cup
    o = smax(o, smax(front, -16.2 - z, .2), .14)
    return o + .025 * np.exp(-((y - 6.67) / .025) ** 2) + .008 * np.exp(-((y - 6.86) / .02) ** 2)


stitch = m.material('stitch', (.07, .071, .075), 0, .9)
sewn = [seam(rest, [(y, z) for z in np.linspace(-13.0, -16.0, 24)], 'x', k * 2, 0, stitch, .008) for k in (1, -1) for y in (6.89, 6.83)]
join('armrest', [sculpt('v', rest, (-1, 1), (6.45, 7.1), (-16.25, -12.7), cloth, .04, .16), *sewn])

# ---- steering wheel, in its own directions: right, up along the wheel, and toward the driver
C, T = np.array((3.6, 8.78, -9.35)), math.radians(24)
Q, D = np.array((0, math.cos(T), math.sin(T))), np.array((0, math.sin(T), -math.cos(T)))
wheel = lambda p: C + p[:, :1] * [-1, 0, 0] + p[:, 1:2] * Q + p[:, 2:] * D
spot = lambda a, b, h: tuple(C + np.array((-a, 0, 0)) + b * Q + h * D)
RX, RY = 1.72, 1.67
hoop = lambda a, b: (np.sqrt((a / RX) ** 2 + (b / RY) ** 2) - 1) * RY
TIRE = lambda a, b, h: np.hypot(hoop(a, b), h * .9) - .15 - .02 * step(-np.abs(np.arctan2(np.abs(a), b) - 1.3), -.5, -.2)
tire = sculpt('v', TIRE, (-1.95, 1.95), (-1.9, 1.9), (-.22, .22), skin_wrap, .05, .2, wheel)
PAD = outline([(-.76, .66), (-.4, .735), (0, .755), (.4, .735), (.76, .66), (.79, .4), (.77, .05), (.68, -.42), (.5, -.97), (.4, -1.0), (-.4, -1.0), (-.5, -.97), (-.68, -.42), (-.77, .05), (-.79, .4)], 2, .14)
DOME = lambda a, b, h: smax(smax(PAD(a, b), h - .2 + .1 * (a * a + b * b), .1), -.45 - h, .06)
cushion = sculpt('v', lambda a, b, h: smax(DOME(a, b, h), -smax(PAD(a, b) + .07, h - .1 + .1 * (a * a + b * b), .06), .03), (-.95, .95), (-1.1, .85), (-.5, .25), pad, .045, .18, wheel)
SPOKE = outline([(.78, .7), (.92, .62), (1.06, .5), (1.16, .3), (1.16, .02), (1.09, -.2), (1.06, -.34), (.98, -.8), (.92, -1.17), (.9, -1.4), (.9, -1.95), (.5, -1.95), (.5, -1.4), (.515, -.98), (.69, -.42), (.785, .05), (.805, .4)], 1, .12)
DISC = (1.03, .2)


def spoke(a, b, h):
    """The silver part between the airbag and the rim. Below the switches it folds, and at the bottom it goes around the rim."""
    edge = smin(SPOKE(a, b), np.hypot(a - DISC[0], b - DISC[1]) - .25, .05)
    fold = .68 + (b + .5) * .2 - a
    top = .1 + .03 * step(-b, -.6, .2) - .1 * step(-b, -.3, -.75) - .42 * np.maximum(fold, 0) * step(-b, .45, .9) * (1 - .6 * step(-b, 1.1, 1.45)) - .05 * step(-b, .4, .9) + .16 * step(-b, .95, 1.5)
    flat = smax(smax(edge, (h - top) * .9, .035), np.maximum(-.14 - h, -1.62 - b), .04)
    return smin(flat, smax(smax(TIRE(a, b, h) - .022, np.abs(a - .7) - .2, .02), b + 1.4, .02), .1)


blade = sculpt('v', spoke, (.45, 1.32), (-1.9, .75), (-.25, .24), satin, .028, .25, wheel)
arm = sculpt('v', lambda a, b, h: smax(smax(np.abs(b - .17) - .27 - .5 * np.maximum(a - 1.38, 0) ** 1.5, np.abs(h + .03) - .1, .1), smax(.8 - a, a - 1.7, .05), .05), (.8, 1.75), (-.4, .75), (-.2, .12), skin_wrap, .045, .2, wheel)
circle = lambda c, r, h, n=36: [spot(c[0] + r * math.cos(t), c[1] + r * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
flat_top = .135
disc = [loft('v', [circle(DISC, r, h) for r, h in ((.212, 0), (.212, flat_top), (.2, flat_top + .014), (.1, flat_top + .02))], black), pipe([spot(DISC[0], DISC[1] + s, flat_top + .016) for s in (.09, .2)], .005, gloss, 5), pipe([spot(DISC[0], DISC[1] - s, flat_top + .016) for s in (.09, .2)], .005, gloss, 5),
        pipe(circle(DISC, .085, flat_top + .019) + circle(DISC, .085, flat_top + .019)[:1], .005, gloss, 5)]
both = lambda parts: parts + [moved(o, (2 * C[0], 0, 0), 'v', True) for o in parts]
on_disc = lambda x, y, k: lambda a, b, h: spot(k * DISC[0] + x + a, DISC[1] + y + b, flat_top + .02 + h)
labels = [text(w, z, on_disc(x, y, k), mark, .003) for w, z, x, y, k in (('MODE', .055, 0, 0, -1), ('+', .1, -.085, .1, -1), ('-', .1, -.09, -.1, -1), ('TEMP', .045, -.145, 0, 1), ('DISP', .045, .095, .085, 1), ('TRIP', .045, .095, -.095, 1))]
labels += [q for n, x, y, z, k in (('up', .1, .09, .09, -1), ('down', .1, -.1, .09, -1), ('speaker', -.14, 0, .09, -1), ('up', -.09, .1, .09, 1), ('down', -.09, -.1, .09, 1), ('inside', 0, 0, .12, 1)) for q in ink(SIGNS[n], on_disc(x, y, k), z, r=.0045)]
flip = lambda a, b, h: spot(a, b, land(spoke, -a, b) + h)                            # the left spoke
keys = []
for points in ([(-1.035, -.115), (-.83, -.115), (-.78, -.285), (-1.0, -.275)], [(-.995, -.305), (-.775, -.31), (-.71, -.585), (-.875, -.595)]):
    keys += [pane(points, black, -.03, .004, flip, -.006, .16), pane(points, satin, -.03, .016, flip, .008, .16)]
keys += [q for n, x, y, z in (('phone', -.875, -.38, .09), ('phone', -.81, -.51, .09)) for q in [loft('v', [[flip(x + .062 * math.cos(a), y + .062 * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for h in (.0, .0175)], bright)] + ink(SIGNS[n], lambda a, b, h, x=x, y=y: flip(x + a, y + b, .018 + h), z, black, .005)]
on_pad = lambda a, b, h: spot(a, b, land(DOME, a, b) + h)
badge = [loft('v', [[on_pad(cx + (a + c) * math.cos(t), .11 + cy + (b + c) * math.sin(t), h) for c, h in ((-.03, -.01), (-.02, .03), (.008, .038), (.026, -.01))] for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], chrome, closed=True) for a, b, cx, cy in ((.315, .22, 0, 0), (.085, .2, 0, 0), (.24, .09, 0, .095))]
badge.append(loft('v', [[on_pad(.31 * math.cos(t), .11 + .215 * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for h in (-.02, .003)], gloss))
join('steering_wheel', [tire, *airbags.hub(spot), *both([blade, arm, *disc]), *keys, *labels])
join('steering_pad', [cushion, *badge, text('SRS\nAIRBAG', .085, lambda a, b, h: on_pad(a, b - .74, .002 + h), pad, .01), *airbags.driver(spot)])
axis = lambda t: tuple(np.array(C) + D * t)
shroud = sculpt('v', lambda a, b, h: smax(smax(np.abs(a) - .62 + .1 * h, np.abs(b + .1) - .5, .3), smax(-1.95 - h, h + .7, .05), .1), (-.8, .8), (-.7, .5), (-2.0, -.65), black, .06, .14, wheel)
stalks = [pipe([spot(.45, -.4, -.62), spot(.8, -.6, -.46), spot(.98, -.68, -.38)], [.05, .055, .06], black, 14), pipe([spot(.92, -.66, -.42), spot(.95, -.67, -.4), spot(1.12, -.74, -.3), spot(1.14, -.75, -.29)], [.09, .11, .115, .09], black, 20)]      # the lever of the cruise control
for k in (1, -1):
    stalks += [pipe([spot(k * a, b, h) for a, b, h in ((.55, .2, -.8), (.95, .27, -.72), (1.0, .28, -.71), (1.5, .37, -.6), (1.56, .38, -.585), (1.58, .385, -.58))], [.065, .075, .105, .115, .105, .07], black, 20)] + [pipe([spot(k * (a + d), .28 + .18 * (a - 1), -.71 + .22 * (a - 1)) for d in (0, .012)], .114, gloss, 20) for a in (1.12, 1.32)]
join('steering_column', [shroud, *stalks, pipe([axis(-.74), axis(-.9)], .35, black, 28), pipe([axis(-1.8), axis(-4.0)], .16, steel, 16)])

# ---- behind the panels: the metal beam across the car, and the housing of the cabin air filter
beam = [pipe([(7.15, 8.6, -5.5), (-7.15, 8.6, -5.5)], .24, steel, 20)] + [block(tuple(sorted((s * 7.05, s * 7.2))), (8.1, 9.2), (-6.4, -4.9), steel, .04) for s in (1, -1)]
beam += [q for x in (1.2, -1.2) for q in (block((x - .1, x + .1), (2.9, 8.72), (-6.9, -6.72), steel, .04), block((x - .1, x + .1), (8.46, 8.74), (-6.9, -5.5), steel, .04))]  # the two braces, behind the box of the heater
beam += [block((3.3, 3.9), (7.6, 8.5), (-6.9, -5.4), steel, .06), block((3.2, 4.0), (7.9, 8.6), (-5.4, -4.05), steel, .06)]
beam += [block((-7.05, -6.6), (6.3, 8.6), (-5.7, -5.3), steel, .04)]
ROLL = .112  # the round front edge of the ledge, with the two rods in its middle
SLOTS = [x + d for x in HOOKS for d in (.09, -.09)]  # it is open where the hooks of the glove box go around the rods
ends = [-1.75, *sorted(SLOTS, reverse=True)[:-1], -6.24, -6.7]
rolls = [(a, b) for a, b in zip(ends[::2], ends[1::2])]
middle_gap = (-4.24, -4.4)
rolls = [q for a, b in rolls for q in (((a, middle_gap[0]), (middle_gap[1], b)) if a > middle_gap[0] and b < middle_gap[1] else ((a, b),))]
shelf_back = lambda x: -5.84 - .11 * step(-x, 5.02, 5.08) - .1 * step(-np.abs(x + 5.84), -.22, -.14)  # narrow in front of the control units, with a notch for the wires
ledge = [sculpt('v', lambda x, y, z: smax(smax(smax(-6.75 - x, x + 1.75, .03), np.abs(y - 6.36 - .06 * step(z, -6.02, -5.98)) - .06, .02), smax(HINGE[1] + .1 - z, z - shelf_back(x), .02), .02), (-6.8, -1.7), (6.25, 6.55), (-6.12, -5.4), black, .035, .2)]
ledge += [pipe([(-1.75, *HINGE), (-6.7, *HINGE)], .045, black, 14)] + [pipe([(a, *HINGE), (a - .015, *HINGE), (b + .015, *HINGE), (b, *HINGE)], [ROLL - .015, ROLL, ROLL, ROLL - .015], black, 26) for a, b in rolls]
ledge += [block((middle_gap[1], middle_gap[0]), (6.28, 6.45), (HINGE[1] - .08, HINGE[1] + .15), black, .012)]
ledge += [block(x, (6.46, 6.5), (z - .012, z + .012), black, .004) for x in ((-5.55, -4.7), (-6.65, -6.12)) for z in (-6.045, -5.99)]
ledge += [block((-4.66, -2.95), (6.44, 6.56), (-6.03, -5.9), black, .03)]
BRACKET = outline([(-4.22, 6.94), (-4.28, 7.01), (-4.42, 7.01), (-4.49, 6.93), (-4.52, 6.74), (-4.6, 6.65), (-4.9, 6.63), (-4.9, 6.49), (-4.62, 6.48), (-4.63, 6.42), (-4.06, 6.42), (-4.12, 6.56), (-4.18, 6.72)], 2, .06)
oval = lambda x: box((x - .05, x + .05), (6.72, 6.79), .03)
ledge += [plate('v', BRACKET, black, .07, .012, holes=(oval(-4.275), oval(-4.435)), cell=.016, front=lambda x, y: -6.08 + 0 * x * y), text('2', .13, lambda a, b, h: (-4.35 - a, 6.56 + b, -6.082 - h), panel, .006), bolt((-4.355, 6.9, -6.08), .05, zinc, (0, 0, -1))]
ledge += [block((-6.76, -6.6), (6.3, 6.48), (-6.05, -5.5), black, .02)] + [block((x - .12, x + .12), (6.14, 6.34), (-6.03, -5.94), black, .015) for x in (-3.0, -4.05, -5.15)]  # its bracket on the beam, and the clips of the cover below
join('dash_lower_ledge', ledge)
beam += [block((-6.2, -5.98), (7.75, 8.05), (-6.0, -5.35), black, .03), block((-6.9, -5.98), (7.85, 8.1), (-5.6, -5.35), black, .03), block((-.2, .2), (8.5, 9.2), (-6.4, -5.4), steel, .05), block((5.4, 5.8), (8.5, 9.1), (-6.75, -5.4), steel, .05)]
beam += [plate('v', box(u, v, .01), black, .05, .01, cell=.04, lift=-.24) for u, v in (((-2.2, -1.75), (8.05, 9.3)), ((-6.35, -5.9), (8.05, 9.3)), ((-7.05, -6.3), (7.75, 8.2)), ((-6.4, -1.8), (9.12, 9.4)), ((-2.12, -1.7), (6.5, 8.08)), ((-6.85, -6.68), (6.45, 7.95)))]  # what shows in the gaps between the panels
beam += [block((-4.55, -3.45), (8.46, 8.52), (-6.2, -5.6), zinc, .02), block((-4.55, -3.45), (8.36, 8.52), (-6.22, -6.17), zinc, .02), bolt((-4.25, 8.46, -6.05), .05, zinc, (0, -1, 0))]
join('dash_beam', beam)
FX, FY = (-5.0, -2.85), (7.33, 7.62)  # where the filter sits: 215 mm wide and 29 mm high
SLOT = box((FX[0] - .04, FX[1] + .04), (FY[0] - .02, FY[1] + .05), .03)
SEAM = curve((-5.3, 7.09), (-5.05, 7.1), (-4.2, 7.14), (-3.9, 7.1), (-3.0, 6.84), (-2.8, 6.8))  # where the two halves of the case meet
flat = lambda at: lambda x, y: at + 0 * x * y


def housing(x, y, z):
    """The case of the blower and the filter: a box above, a slanted one below, and the duct toward the middle of the car."""
    a = smax(box((-5.2, -2.78), (6.8, 7.78), .06)(x, y), np.abs(z + 5.07) - 1.0, .05)
    low = smax(smax(outline([(-2.85, 7.1), (-5.15, 7.18), (-5.1, 6.9), (-4.96, 6.36), (-2.75, 6.36)], 2, .1)(x, y), np.abs(z + 5.0) - .9 - .08 * step(y, 6.4, 7.1), .06), 6.34 - y, .02)
    a = smax(a, SEAM(x) - .03 - y, .02)
    duct = smax(outline([(-1.74, 8.0), (-1.98, 8.0), (-2.2, 7.4), (-2.6, 6.9), (-3.0, 6.36), (-1.74, 6.36)], 2)(x, y), np.abs(z + 5.15) - 1.02 + .25 * step(y, 7.2, 8.0) + .14 * step(-y, -6.75, -6.5), .12)

    inlet = smax(box((-4.95, -3.08), (7.7, 8.33), .1)(x, y), np.abs(z + 4.9) - .8, .06)
    collar = smax(box((FX[0] - .2, FX[1] + .2), (FY[0] - .17, FY[1] + .15), .04)(x, y), np.abs(z + 6.1) - .1, .03)
    o = smin(smin(smin(smin(a, low, .03), duct, .05), inlet, .03), collar, .02)
    o = smax(o, -smax(np.hypot(x + 4.15, z + 5.05) - .76, np.abs(y - 6.68) - .46, .02), .02)  # the room of the blower's wheel, open below
    return smax(o, -smax(SLOT(x, y), z + 4.18, .02), .02)


black_foam, tape_blue = m.material('mesh', (.03, .03, .03), 0, .9), m.material('tape_blue', (.12, .34, .55), 0, .5)
ivory = m.material('plug_ivory', (.55, .5, .32), 0, .5)
INLET, WINDOW = box((-4.84, -3.2), (8.0, 8.2), .06), box((-4.43, -3.32), (7.7, 7.93), .035)
case = sculpt('v', housing, (-5.35, -1.4), (6.25, 8.4), (-6.25, -4.05), white, .04, .35, None, [(INLET, 'z', -5.8, -5.35, None)])
fins = [pipe([(-4.86, y, z), (-3.18, y, z)], .034, ivory, 10) for y, z in ((8.03, -5.62), (8.1, -5.58), (8.17, -5.54))] + [block((x - .018, x + .018), (7.99, 8.21), (-5.67, -5.62), black, .006) for x in (-4.62, -3.42)] + [block((-4.88, -3.16), (7.98, 8.22), (-5.45, -5.38), black_foam, .01)]
front_plate = [plate('v', box((-4.55, -3.2), (7.62, 8.03), .035), white, .07, .015, holes=(WINDOW,), front=flat(-6.12)), block((-4.5, -3.26), (7.66, 7.97), (-6.055, -6.03), black_foam, .01)]
front_plate += [block((x - .014, x + .014), (7.68, 7.95), (-6.125, -6.05), white, .005) for x in (-4.1, -3.66)] + [q for x in (-4.24, -3.89, -3.53) for q in (pipe([(x, 7.975, -6.135), (x, 7.975, -6.11)], .032, white, 14), pipe([(x, 7.975, -6.137), (x, 7.975, -6.12)], .018, zinc, 10))]
along = lambda xs, dy, z: bend_line([(x, float(SEAM(x)) + dy, z) for x in xs], .08)
xs = (-5.2, -4.9, -4.5, -4.2, -3.95, -3.6, -3.2, -2.86)
rib = [pipe(along(xs, 0, -6.05), .055, white, 14), pipe(along(xs, .012, -6.1), .028, white, 10), bolt((-3.06, 6.8, -6.07), .035, zinc, (0, -1, 0))]
rib += [pipe([(x, float(SEAM(x)) - .04, -5.985), (x + .02, 6.4, -5.915)], .018, white, 8) for x in (-2.98, -3.27, -3.62, -4.16, -4.62)] + [block((-3.16, -3.08), (6.98, 7.18), (-6.1, -6.05), white, .02)]
EAR = outline([(-2.42, 8.2), (-2.48, 8.32), (-2.62, 8.33), (-2.78, 8.2), (-3.0, 8.15), (-3.2, 8.02), (-3.2, 7.76), (-2.8, 7.76), (-2.5, 7.92)], 2, .05)
SEAT = outline([(-4.7, 7.98), (-5.28, 7.98), (-5.28, 7.72), (-4.7, 7.72)], 2, .03)
ears = [plate('v', EAR, white, .07, .02, front=flat(-6.02)), block((-3.22, -2.85), (7.74, 7.86), (-6.13, -5.98), white, .03), plate('v', SEAT, white, .06, .015, holes=(box((-4.86, -4.75), (7.8, 7.9), .01),), front=flat(-6.12))]
ears += [block((-5.27, -4.72), (y, y + .02), (-6.145, -6.1), white, .005) for y in (7.74, 7.95)] + [q for x, y, z in ((-2.7, 7.9, -6.12), (-4.62, 7.84, -6.18)) for q in (pipe([(x, y, z), (x, y, z + .16)], .05, white, 16), pipe([(x, y, z - .003), (x, y, z + .01)], .03, black_foam, 14))]
screws = [q for p, r in (((-5.02, 7.86, -6.125), .075), ((-2.57, 8.2, -6.025), .075)) for q in (bolt(p, r, zinc, (0, 0, -1)), pipe([(p[0], p[1], p[2] - .012), (p[0], p[1], p[2])], r * 1.35, zinc, 20))]
sticker = [block((-4.12, -3.77), (6.52, 7.02), (-5.99, -5.975), foam, .006)] + [block((-4.07, -3.82), (y, y + .014), (-5.996, -5.985), black, .002) for y in (6.6, 6.65, 6.7, 6.78, 6.92)] + [block((-4.07, -3.97), (6.83, 6.89), (-5.996, -5.985), black, .002)]
gear = [pipe([(-2.42, 7.55, -6.16), (-2.42, 7.55, -6.0)], .15, white, 20), pipe([(-2.42, 7.55, -6.2), (-2.42, 7.55, -6.15)], .06, white, 14), pipe([(-2.5, 7.18, -6.1), (-2.5, 7.18, -6.0)], .13, white, 20), block((-2.5, -2.4), (7.6, 7.95), (-6.1, -6.0), white, .03)]
gear += [block((cx + r * math.cos(t) - .018, cx + r * math.cos(t) + .018), (cy + r * math.sin(t) - .018, cy + r * math.sin(t) + .018), (z, z + .1), white, .005) for cx, cy, r, z in ((-2.42, 7.55, .16, -6.14), (-2.5, 7.18, .14, -6.1)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
DUCT = [(-2.0, 7.95), (-2.2, 7.4), (-2.6, 6.9), (-2.8, 6.64)]  # the lip along the duct, with its clips
gear += [pipe(bend_line([(x, y, -6.12) for x, y in DUCT], .1), .03, white, 8)] + [block((x - .05, x + .05), (y - .05, y + .05), (-6.18, -6.08), white, .012) for x, y in ((-2.15, 7.52), (-2.74, 6.72))]
scroll = band((-4.15, 6.37, -5.05), .77, (0, 1, 0), white, .08, .2, 60)  # the ring that the blower motor is screwed to
elbow = sculpt('v', lambda x, y, z: smax(outline([(-1.5, 6.6), (-3.1, 6.6), (-3.0, 5.9), (-2.75, 5.5), (-2.3, 5.1), (-1.75, 4.95), (-1.34, 5.0), (-1.34, 5.8)], 2)(x, y), np.abs(z + 4.95) - .62 + .2 * step(-y, -5.6, -4.4), .15), (-3.2, -1.3), (4.85, 6.7), (-5.7, -4.2), white, .05, .2)  # the duct that leads the air into the box of the heater
feet = []
for x, y in ((-3.15, 4.95), (-4.55, 5.2)):  # two feet of the case on the wall
    feet += [plate('v', outline([(x - .2, y - .12), (x + .06, y - .24), (x + .26, y - .1), (x + .3, y + .5), (x - .1, y + .9), (x - .3, y + .9)], 2), white, .08, .03, front=lambda p, q: -4.5 + 0 * p * q), bolt((x, y, -4.52), .09, zinc, (0, 0, -1))]
join('blower_housing', [case, *fins, *front_plate, *rib, *ears, scroll, elbow, *feet, *screws, *sticker, *gear])

# ---- the wiring beside it: a white carrier with four control units, their plugs, and the looms
wires = [m.material(f'wire_{n}', c, 0, .45) for n, c in (('red', (.5, .02, .02)), ('green', (.02, .22, .08)), ('yellow', (.6, .45, .03)), ('white', (.7, .7, .68)), ('blue', (.03, .1, .4)), ('brown', (.25, .08, .03)), ('violet', (.2, .05, .3)), ('black', (.02, .02, .02)), ('pink', (.6, .2, .25)))]
gray, case_blue = m.material('plug_gray', (.22, .225, .24), 0, .6), m.material('unit_blue', (.02, .06, .2), 0, .45)
CARRIER = outline([(-5.24, 8.1), (-5.34, 8.38), (-5.6, 8.36), (-6.55, 8.34), (-6.72, 8.24), (-6.7, 8.0), (-6.55, 7.0), (-6.5, 6.5), (-5.32, 6.5), (-5.34, 7.4), (-5.3, 7.8)], 2, .06)
slots = [box((-6.12, -6.02), (7.42, 8.0), .02), box((-6.27, -6.19), (7.5, 7.95), .02)]
units = [plate('v', CARRIER, white, .06, .02, holes=slots, front=flat(-5.62)), block((-6.02, -5.96), (7.35, 8.2), (-5.72, -5.6), white, .015), block((-6.18, -6.13), (7.35, 8.15), (-5.7, -5.6), white, .015), block((-6.36, -6.3), (6.55, 8.1), (-5.76, -5.6), white, .015), block((-6.68, -6.4), (7.85, 8.28), (-5.68, -5.6), white, .03), block((-6.4, -5.36), (7.36, 7.42), (-5.86, -5.6), white, .015), block((-5.58, -5.42), (7.72, 8.02), (-5.84, -5.6), white, .02), block((-5.6, -5.38), (7.52, 7.58), (-5.9, -5.6), white, .015)]
units += [q for p in ((-5.4, 8.24, -5.63), (-6.56, 8.16, -5.69)) for q in (pipe([(p[0], p[1], p[2] - .01), p], .085, zinc, 20), bolt((p[0], p[1], p[2] - .01), .055, zinc, (0, 0, -1)))]
units += [block((-5.86, -5.6), (7.62, 8.28), (-5.86, -5.6), black, .02), block((-5.84, -5.62), (7.64, 7.9), (-5.875, -5.84), gray, .015), block((-5.76, -5.64), (7.95, 8.08), (-5.9, -5.85), black, .01)]
units += [block((-5.7, -5.36), (6.22, 7.4), (-5.8, -5.6), black, .02), block((-6.02, -5.7), (6.25, 7.2), (-5.78, -5.6), black, .02), block((-6.3, -6.05), (6.22, 7.3), (-5.88, -5.6), case_blue, .015), block((-6.27, -6.08), (6.24, 7.28), (-5.892, -5.87), black, .01)]
loom, fans, turn = [], [], 0


def plug(x, y, z, mat, rows, cols, gather, high=.2, wide=.19, bow=.08):
    """A plug on the front of a unit, and its wires on their way to a loom."""
    global turn
    loom.append(block((x - wide / 2, x + wide / 2), (y - high / 2, y + high / 2), (z - .07, z + .03), mat, .012))
    loom.append(block((x - wide / 2 - .025, x - wide / 2 + .03), (y - high * .4, y + high * .4), (z - .05, z + .02), mat, .008))
    g = np.array(gather, float)
    for r in range(rows):
        for c in range(cols):
            p = np.array((x - wide * .36 + wide * .72 * c / max(1, cols - 1), y - high * .36 + high * .72 * r / max(1, rows - 1), z - .06))
            t = turn * 2.4
            end = g + (.03 * math.cos(t), .03 * math.sin(t), .015 * math.cos(t * 1.7))
            half = (p + end) / 2 + (0, 0, -bow)
            fans.append(pipe(bend_line([p, p + (0, 0, -.05), half, end], .09), .0105, wires[turn % len(wires)], 6))
            turn += 1


for y, to in ((7.24, (-5.86, 7.32, -5.97)), (6.98, (-5.85, 7.16, -6.0)), (6.74, (-5.5, 6.52, -5.9)), (6.56, (-5.52, 6.42, -5.9))):
    plug(-5.5, y, -5.8, gray, 4, 3, to)
for y, to in ((6.97, (-5.9, 6.74, -5.96)), (6.74, (-5.86, 6.44, -5.9))):
    plug(-5.87, y, -5.78, foam, 3, 2, to, .2, .15)
for y, rows, to in ((7.06, 2, (-6.44, 7.02, -5.94)), (6.82, 4, (-6.36, 6.46, -5.9)), (6.6, 4, (-6.32, 6.42, -5.9))):
    plug(-6.18, y, -5.89, foam, rows, 2, to, .2, .13)
plug(-5.7, 8.01, -5.89, black, 3, 2, (-5.83, 7.93, -5.98), .1, .1, .04)
taped = lambda points, r: pipe(bend_line(points, .09), r, black, 14)
MAIN = [(-4.8, 8.42, -5.98), (-5.08, 8.1, -6.05), (-5.24, 7.82, -6.06), (-5.42, 7.6, -6.05), (-5.64, 7.5, -6.03), (-5.84, 7.42, -6.0), (-5.88, 7.24, -5.99), (-5.82, 7.08, -6.0)]
loom += [taped(MAIN[:3], .085), taped([MAIN[2], (-5.33, 7.7, -6.055)], .06), taped([MAIN[4], (-5.74, 7.47, -6.02)], .07), taped([(-5.87, 7.32, -5.995), MAIN[6], (-5.86, 7.14, -5.995)], .055)]
for k, w in enumerate(wires):  # where the tape leaves the wires bare
    t = 2 * math.pi * k / len(wires)
    fans.append(pipe(bend_line([(x + .042 * math.cos(t), y + .042 * math.sin(t), z + .025 * math.cos(t + 1)) for x, y, z in MAIN[2:]], .09), .014, w, 6))
loom += [taped([(-5.72, 7.95, -5.96), (-5.88, 7.86, -5.98), (-5.95, 7.7, -5.98), (-5.88, 7.53, -6.0), (-5.7, 7.47, -6.02)], .042), block((-5.71, -5.66), (7.4, 7.58), (-6.11, -5.93), black, .015), block((-5.18, -5.05), (7.86, 7.96), (-6.13, -5.97), black, .02)]
loom += [taped([(-5.35, 7.36, -5.98), (-5.35, 7.0, -5.98), (-5.32, 6.75, -5.95), (-5.24, 6.56, -5.88), (-5.18, 6.3, -5.86)], .055), pipe([(-5.352, 7.04, -5.98), (-5.35, 6.86, -5.98)], .062, tape_blue, 16), pipe(bend_line([(-5.34, 7.66, -6.0), (-5.35, 7.5, -5.99), (-5.36, 7.32, -5.99)], .1), .02, wires[3], 8)]
SIDE = [(-6.62, 8.2, -5.86), (-6.58, 7.8, -5.86), (-6.5, 7.45, -5.88), (-6.52, 7.1, -5.9), (-6.58, 6.75, -5.88), (-6.62, 6.45, -5.84)]
loom += [taped(SIDE, .062)] + [pipe([tuple(np.array(a) + (np.array(b) - a) * u) for u in (t, t + .07)], .066, w, 12) for a, b in zip(SIDE[:-2], SIDE[1:-1]) for t, w in ((.4, wires[0]), (.47, wires[3]), (.54, wires[1]))]
for y, to in ((6.5, (-5.52, 6.4, -5.87)), (6.5, (-5.88, 6.4, -5.86)), (6.5, (-6.36, 6.4, -5.89))):
    loom.append(taped([(to[0], y + .04, to[2] - .02), (to[0], y - .06, to[2]), (to[0] - .02, 6.22, to[2] + .01)], .045))
for i, x in enumerate((-4.95, -5.25)):  # two plugs that hang below
    loom += [block((x - .12, x + .12), (5.72, 5.95), (-5.15, -4.9), ivory, .02)]
    fans += [pipe(bend_line([(x + .03 * k, 5.76, -5.14), (x + .03 * k - .05, 5.62, -5.25), (x - .3, 5.66 + .02 * k, -5.3), (-5.75, 6.0, -5.35), (-5.8, 6.3, -5.6)], .1), .016, wires[(0, 3)[(k + i) % 2]], 6) for k in (-1, 0, 1)]
join('dash_wiring', loom + fans + units)
lid = lambda x, y, z: smax(smax(box((FX[0] - .11, FX[1] + .11), (FY[0] - .11, FY[1] + .12), .05)(x, y), np.abs(z + 6.29) - .085, .04), -smax(box((FX[0] - .06, FX[1] + .06), (FY[0] - .05, FY[1] + .06), .04)(x, y), -6.33 - z, .02), .02)
brim = lambda x, y, z: smax(smax(box((FX[0] - .16, FX[1] + .16), (FY[0] - .15, FY[1] + .13), .02)(x, y), np.abs(z + 6.22) - .018, .01), -SLOT(x, y), .02)
cover = sculpt('v', lambda x, y, z: smin(lid(x, y, z), brim(x, y, z), .012), (FX[0] - .2, FX[1] + .2), (7.15, 7.8), (-6.4, -6.18), white, .03, .16)
tabs = [block((FX[1] + .15, FX[1] + .22), (7.34, 7.62), (-6.33, -6.15), white, .02), block((FX[1] + .1, FX[1] + .2), (7.4, 7.43), (-6.3, -6.2), white, .008), block((FX[1] + .1, FX[1] + .2), (7.53, 7.56), (-6.3, -6.2), white, .008)]
tabs += [block((FX[0] - .24, FX[0] - .15), (7.4, 7.56), (-6.32, -6.16), white, .02)] + [block((FX[0] - .2, FX[0] - .13), (y, y + .06), (-6.27, -6.17), white, .012) for y in (7.25, 7.64)]
UPS = ((-4.99, -4.7), (7.265, 7.375))  # the frame around UP and its arrow
marks = [text('L', .19, lambda a, b, h: (-4.9 - a, 7.54 + b, -6.373 - h), white, .009), text('UP', .075, lambda a, b, h: (-4.9 - a, 7.32 + b, -6.373 - h), white, .008)]
marks += [block(x, y, (-6.381, -6.37), white, .002) for x, y in ((UPS[0], (UPS[1][0], UPS[1][0] + .008)), (UPS[0], (UPS[1][1] - .008, UPS[1][1])), ((UPS[0][0], UPS[0][0] + .008), UPS[1]), ((UPS[0][1] - .008, UPS[0][1]), UPS[1]))]
marks += [loft('v', [[(-4.76 + a, 7.32 + b, -6.373 - h) for a, b in ((-.035, 0), (0, .04), (.035, 0), (.016, 0), (.016, -.04), (-.016, -.04), (-.016, 0))] for h in (-.002, .008)], white)]
join('cabin_filter_cover', [cover, *tabs, *marks, *[block((x - .005, x + .005), (7.25, 7.71), (-6.379, -6.36), white, .002) for x in (-4.6, -4.2, -3.4)]])
Z0, Z1 = -6.19, -4.25
edge = [block((a, b), FY, z, foam, .012) for a, b, z in ((FX[0], FX[0] + .05, (Z0, Z1)), (FX[1] - .05, FX[1], (Z0, Z1)), (FX[0], FX[1], (Z0, Z0 + .05)), (FX[0], FX[1], (Z1 - .05, Z1)))]
folds = [(x, y) for k in range(43) for x, y in ((FX[0] + .05 + .0488 * k, FY[0] + .02 if k % 2 else FY[1] - .02),)]
pleats = loft('v', [[(x, y, Z0 + .04), (x, y - .012, Z0 + .04), (x, y - .012, Z1 - .04), (x, y, Z1 - .04)] for x, y in folds], foam, 10)
arrow = lambda x: [text('UP', .11, lambda a, b, h: (x - a, 7.475 + b, Z0 - .004 - h), black, .003), loft('v', [[(x + .2 + a, 7.475 + b, Z0 - h) for a, b in ((-.05, -.01), (0, .06), (.05, -.01), (.02, -.01), (.02, -.07), (-.02, -.07), (-.02, -.01))] for h in (-.002, .006)], black)]
join('cabin_filter', [*edge, pleats, *arrow(-3.25), *arrow(-4.6)])
COVER = outline([(-6.55, -5.86), (-3.05, -5.86), (-3.05, -5.6), (-2.1, -5.5), (-2.15, -4.75), (-2.7, -4.6), (-3.6, -4.55), (-4.6, -4.6), (-5.4, -5.0), (-6.55, -5.55)], 2, .1)
drop = lambda x, z: 6.13 - .62 * step(z, -5.95, -4.4) - .1 * step(-COVER(x, z), .16, .3)      # it slopes down to the front, with a flat hollow in it
under = sculpt('v', lambda x, y, z: smax(COVER(x, z), (np.abs(y - drop(x, z)) - .035) * .9, .03), (-6.6, -2.05), (5.3, 6.25), (-6.1, -4.5), black, .04, .2)
rim = pipe([(x, float(drop(np.float64(x), np.float64(z))) + .04, z) for x, z in np.vstack([COVER.points, COVER.points[:1]])], .035, black, 6)
LINING = outline([(-5.7, -5.7), (-3.5, -5.7), (-2.7, -5.3), (-2.75, -4.85), (-3.7, -4.75), (-4.6, -4.85), (-5.3, -5.2)], 2)
lining = sculpt('v', lambda x, y, z: smax(LINING(x, z), np.abs(y - drop(x, z) - .09) - .05, .05), (-5.8, -2.6), (5.3, 6.3), (-5.8, -4.7), foam, .05, .15)
turns = [pipe([(x, float(drop(np.float64(x), np.float64(z))) + h, z) for h in (.1, .22)], [.1, .09], black, 16) for x, z in ((-3.0, -5.1), (-3.9, -4.95), (-4.7, -5.3))]
tabs = [block((x - .22, x + .22), (6.16, 6.26), (-5.98, -5.8), black, .02) for x in (-3.6, -4.8, -6.0)]
join('dash_under_cover_r', [under, rim, lining, *turns, *tabs])

# ---- pedals: each hangs from the wall on a bent arm. The pads face the driver's feet
def pad_at(p, w, h, lean, mat, narrow=1.0, deep=.1):
    """A pedal pad around p, as places on it: across, up, and out of its face. `narrow`: its width at the bottom, compared with the top."""
    a = math.radians(lean)
    u, n = np.array((0, math.cos(a), math.sin(a))), np.array((0, math.sin(a), -math.cos(a)))
    on = lambda x, y, d=0: tuple(np.array(p) + (x * (1 + (narrow - 1) * (h - y) / (2 * h)), 0, 0) + u * y + n * d)
    ring = lambda g, d: [on(x, y, d) for x, y in box((-w + g, w - g), (-h + g, h - g), .1).points]
    return on, loft('v', [ring(.03, -deep), ring(0, -deep * .5), ring(0, 0), ring(.03, .03)], mat)


rubber_pad = m.material('pedal_rubber', (.02, .02, .02), 0, .9)
arms = lambda points, r: pipe(bend_line(points, .1), r, black, 10)
on_b, brake = pad_at((3.4, 4.05, -5.75), .6, .3, 38, rubber_pad, .8)
chevrons = [pipe([on_b(x - .055, y - .03, .03), on_b(x, y + .03, .034), on_b(x + .055, y - .03, .03)], .013, key, 5) for y in (-.18, -.06, .06, .18) for x in np.linspace(-.44, .44, 8)]
on_p, park = pad_at((5.72, 4.75, -5.6), .23, .24, 30, rubber_pad)
on_a, gas = pad_at((2.2, 3.95, -5.35), .19, .42, 32, rubber_pad)
grooves = [pipe([on_a(x, -.34, .032), on_a(x, .34, .032)], .013, key, 5) for x in (-.11, -.055, 0, .055, .11)]
write = lambda w, at, y, size: text(w, size, lambda a, b, h: at(-a, y + b, .031 + h), mark, .003)
boot = pipe([(3.45, 4.2, -4.15), (3.45, 4.7, -4.75), (3.45, 5.1, -5.0), (3.47, 5.5, -5.2)], [.5, .42, .3, .26], black, 24)
join('pedals', [brake, *chevrons, park, write('PUSH', on_p, .05, .085), write('ON-OFF', on_p, -.06, .085), gas, *grooves, boot, pipe([(3.47, 5.4, -5.15), (3.55, 7.4, -6.2)], .09, steel, 12),
                arms([(3.3, 6.9, -4.6), (3.3, 5.8, -4.95), (3.36, 4.8, -5.3), on_b(0, .2, -.12)], .075), arms([(5.95, 6.9, -4.6), (5.95, 6.0, -5.1), (5.85, 5.4, -5.25), on_p(0, .12, -.12)], .075), arms([(2.5, 5.8, -4.4), (2.45, 5.3, -4.8), (2.32, 4.8, -4.95), on_a(0, .25, -.12)], .065),
                block((2.3, 2.8), (5.2, 6.1), (-4.5, -4.05), black, .06), block((3.0, 6.2), (6.3, 7.2), (-4.75, -4.05), steel, .05)])

for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
        if o.name[0] == 'v' and o.name[1:2] in ('', '.'):
            raise SystemExit(f'STOPPED: {o.name} belongs to no part')
print(sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'), 'faces')
m.export(f'{out}/dash.glb')
if '--pictures' in sys.argv:
    for n, eye, look in (('dash', (0, 11.6, -17), (0, 8.2, -7)), ('dash_l', (1.5, 12, -15.5), (1.6, 8, -7.5)), ('dash_r', (-2.6, 11, -13.6), (-4, 7.9, -7))):
        m.picture(f'{out}/{n}.png', eye=eye, look=look, size=(1100, 700))
    get = bpy.data.objects.get                                                      # the lower glove box out, and the filter on its way out
    bpy.data.objects.remove(get('glove_box'))
    for n, d in (('cabin_filter_cover', (0, -.75, -.5)), ('cabin_filter', (0, 0, -1.0))):
        moved(get(n), d, n + '_out')
        bpy.data.objects.remove(get(n))
    bpy.data.objects.remove(get('glove_box_damper'))
    m.picture(f'{out}/open.png', eye=(-4.0, 7.9, -10.5), look=(-4.0, 7.1, -6.2), size=(1100, 700))
