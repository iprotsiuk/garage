# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "scipy", "numpy"]
# ///
"""Builds the bulbs of the 2014 Prius Two, its inside lights, the license plate lights, and what they are fixed to: the overhead console, the sun visors with their mirrors, the inside mirror, and the trim of the liftgate with the covers that lead to the bulbs. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/lamps.py OUT_FOLDER

It writes lamps.glb, and prints the pivot of the sun visors for cars/toyota-prius-2014/data/fitted.js. The shapes follow photos of one car. Sizes are by eye.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import Delaunay
from airbags import put
from shapes import REAR_LEAN, REAR_TURN, V, block, both, box, curve, frame_of, join, lathe, loft, moved, outline, pipe, rear_wall, ring, sculpt, smax, step, text
from skin import TAIL_PLAN, field, headlight_bulbs, on_skin

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
black, dark = m.material('black_plastic', (.014, .014, .015), 0, .55), m.material('dark', (.02, .02, .022), 0, .8)
gray, zinc = m.material('plastic_gray', (.13, .135, .14), 0, .6), m.material('zinc', (.5, .49, .43), .8, .34)
bulb_glass, filament = m.material('bulb_glass', (.72, .76, .78), 0, .06), m.material('bulb_base', (.6, .6, .58), .8, .3)
bulb_amber, o_ring = m.material('bulb_amber', (.8, .27, .01), 0, .08), m.material('seal_orange', (.5, .12, .02), 0, .6)
lining, shell = m.material('visor_cloth', (.47, .465, .44), 0, .95), m.material('roof_plastic', (.43, .425, .4), 0, .55)
knob, bowl = m.material('switch_light', (.6, .6, .57), 0, .4), m.material('lamp_bowl', (.5, .5, .49), .1, .4)
glass, mirror = m.material('lamp_lens', (.7, .71, .7), 0, .12), m.material('mirror', (.7, .72, .74), 1, .04)
line, white = m.material('seam_dark', (.07, .07, .066), 0, .9), m.material('label_white', (.72, .72, .7), 0, .6)
yellow, trim = m.material('label_yellow', (.8, .52, .01), 0, .5), m.material('gate_trim', (.018, .018, .02), 0, .75)
glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .42
glass.surface_render_method = 'BLENDED'


# ---- bulbs. Each is made along `out`, with its base at 0
def halogen(long, kind):
    """A headlight bulb: the glass with its dark tip, the collar with the seal, and the socket that turns down behind it."""
    o = [lathe((0, 0, .1), (0, 0, 1), [(0, .07), (.0, .062), (long - .17, .062), (long - .12, .05), (long - .1, .001)], bulb_glass, 24), lathe((0, 0, long - .2), (0, 0, 1), [(0, .064), (.04, .064), (.085, .05), (.105, .001)], filament, 24),
         lathe((0, 0, 0), (0, 0, 1), [(-.06, .001), (-.06, .15), (.02, .16), (.03, .12), (.09, .12), (.12, .09), (.12, .001)], black, 32), ring((0, 0, .06), .118, (0, 0, 1), o_ring, .018, .02)]
    o += [block((.15 * math.cos(a) - .03, .15 * math.cos(a) + .03), (.15 * math.sin(a) - .03, .15 * math.sin(a) + .03), (-.03, .02), black, .008) for a in np.radians((90, 210, 330) if kind == 'H11' else (60, 180, 300))]
    return o + [block((-.09, .09), (-.3, .07), (-.2, -.04), black, .025), block((-.1, .1), (-.36, -.27), (-.22, -.04), gray, .02)]


def wedge(r, long, glass, socket=.16, wire=True):
    """A bulb with a flat glass foot, in a round socket with its wire."""
    o = [lathe((0, 0, 0), (0, 0, 1), [(0, r * .7), (long * .25, r * .75), (long * .45, r), (long * .75, r), (long * .92, r * .7), (long, .001)], glass, 24), pipe([(-r * .4, 0, long * .5), (r * .4, 0, long * .5)], .006, filament, 6)]
    if socket:
        o += [lathe((0, 0, 0), (0, 0, 1), [(-.3, .001), (-.3, socket * .6), (-.1, socket * .7), (-.1, socket), (-.05, socket), (-.05, socket * .72), (.03, socket * .7), (.03, r * .72)], gray, 28), *[block((s * socket * .95 - .03, s * socket * .95 + .03), (-.03, .03), (-.12, -.04), gray, .008) for s in (1, -1)]]
        o += [] if not wire else [pipe([(0, 0, -.28), (0, -.04, -.38), (.02, -.16, -.42)], .03, dark, 8)]
    return o


at = lambda x, y, deep: V((x, y, on_skin(x, y) - deep))
for name, spot, way in headlight_bulbs():
    both(name, put(halogen(.62, 'H11' if name == 'low_beam_bulb' else 'HB3') if 'beam' in name else wedge(.05, .27, bulb_glass, .1), V(spot), *frame_of(way)))
both('front_turn_bulb', put(wedge(.1, .36, bulb_amber), at(7.42, 4.78, .36) - V((.6, 0, .8)) * .3, *frame_of((.6, 0, .8))))
back = lambda x, y, deep: V((x, y, on_skin(x, y, way=-1) + deep))
both('rear_turn_bulb', put(wedge(.095, .3, bulb_amber, wire=False), back(6.22, 9.18, .4), *frame_of((.3, 0, -1))))
both('backup_bulb', put(wedge(.095, .3, bulb_glass, wire=False), back(6.3, 8.4, .4), *frame_of((.3, 0, -1))))


def festoon(half):
    """A tube with a metal cap at each end, between its two spring clips."""
    o = [lathe((-half * .55, 0, 0), (1, 0, 0), [(0, .03), (half * .12, .052), (half * .98, .052), (half * 1.1, .03)], bulb_glass, 20), pipe([(-half * .5, 0, 0), (half * .5, 0, 0)], .006, filament, 6)]
    return o + [lathe((s * half * .5, 0, 0), (s, 0, 0), [(0, .046), (half * .35, .046), (half * .5, .012), (half * .5, .001)], filament, 20) for s in (1, -1)] + [block((s * half - .012, s * half + .012), (-.05, .05), (-.07, .05), zinc, .004) for s in (1, -1)]


# ---- flat pieces that are bent onto a surface. They are drawn in two directions and a height, and `place` brings them to their spot
def roof(deep):
    """The headliner's lower face, `deep` inside the skin: from x, z, and how far below it, to a point."""
    xs, zs, ys = np.arange(-5.6, 5.61, .2), np.arange(-20, -7.9, .2), np.arange(11.5, 15, .01)
    f = field(xs[:, None, None], ys[None, :, None], zs[None, None, :]) < -deep
    high = RegularGridInterpolator((xs, zs), ys[len(ys) - 1 - np.argmax(f[:, ::-1], 1)], bounds_error=False, fill_value=None)
    def soft(x, z):                                                                # the mean of a few points takes out the steps of the grid
        return sum(high(np.stack([x + a, z + b], 1)) for a in (-.25, 0, .25) for b in (-.25, 0, .25)) / 9
    def place(q):
        q = np.asarray(q, float)
        x, z, h = q.T
        n = np.stack([(soft(x + .1, z) - soft(x - .1, z)) / .2, -np.ones(len(x)), (soft(x, z + .1) - soft(x, z - .1)) / .2], 1)
        return np.stack([x, soft(x, z), z], 1) + n / np.linalg.norm(n, axis=1, keepdims=True) * h[:, None]
    return place


def level(at, right, up):
    """A flat surface at a point: from right, up, and out."""
    r, u = np.array(right, float) / np.linalg.norm(right), np.array(up, float)
    u -= r * (u @ r)
    u /= np.linalg.norm(u)
    return lambda q: V(at) + np.asarray(q, float) @ np.stack([r, u, np.cross(r, u)])


one = lambda place, *q: tuple(place(np.array([q], float))[0])


def dense(points, gap=.06):
    """A closed outline with a point at least every `gap`."""
    p = np.array(points, float)
    p = p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > 1e-5]
    return np.array([a + (b - a) * t for a, b in zip(p, np.roll(p, -1, 0)) for t in np.linspace(0, 1, max(1, math.ceil(np.linalg.norm(b - a) / gap)), endpoint=False)])


def sheet(edge, lo, hi, mat, place, holes=(), grid=.16):
    """A thin flat piece with this outline, with sharp edges."""
    loops = [dense(edge.points), *[dense(e.points) for e in holes]]
    fars = [outline(q, 0) for q in loops]
    a, b = loops[0].min(0), loops[0].max(0)
    inner = np.stack(np.meshgrid(np.arange(a[0], b[0], grid), np.arange(a[1], b[1], grid)), -1).reshape(-1, 2)
    good = lambda q, d: (fars[0](*q.T) < -d) & np.all([e(*q.T) > d for e in fars[1:]] or [np.ones(len(q), bool)], 0)
    p = np.vstack([*loops, inner[good(inner, .035)]])
    t = Delaunay(p).simplices
    t = t[good(p[t].mean(1), 1e-4)]
    d1, d2 = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]
    t = t[np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) > 1e-7]
    n, sides, at = len(p), [], 0
    for q in loops:
        k = np.arange(len(q)) + at
        sides += [(i, j, j + n, i + n) for i, j in zip(k, np.roll(k, -1))]
        at += len(q)
    v = np.vstack([place(np.column_stack([p, np.full(n, h)])) for h in (lo, hi)])
    o = m.add('v', [m.at(*q) for q in v], [tuple(int(i) for i in q) for q in (*t, *(t[:, ::-1] + n), *sides)], mat)
    with m.bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        m.bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return o


def pad(edge, lo, hi, mat, place, cell=.035, bevel=.03, cuts=(), keep=.3):
    """A flat piece with this outline between two heights, with soft edges."""
    if hi - lo < .07:
        return sheet(edge, lo, hi, mat, place, [outline(q, 0) for q, *_ in cuts])
    p = np.array(edge.points)
    (a, c), (b, d) = p.min(0), p.max(0)
    return sculpt('v', lambda u, v, h: smax(edge(u, v), np.abs(h - (lo + hi) / 2) - (hi - lo) / 2, bevel), (a, b), (c, d), (lo, hi), mat, cell, keep, place, cuts)


def cord(points, h, place, mat=line, r=.01, closed=True):
    """A thin line on the surface."""
    p = np.array([*points, points[0]] if closed else points, float)
    p = p[np.concatenate([[True], np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6])]
    q = [a + (b - a) * t for a, b in zip(p, p[1:]) for t in np.linspace(0, 1, max(1, math.ceil(np.linalg.norm(b - a) / .1)), endpoint=False)] + [p[-1]]
    q = place(np.column_stack([q, np.full(len(q), h)]))
    return pipe(q, r, mat, 6)


def lens(edge, h, place, pitch=.032, holes=()):
    """A clear cover with fine ribs in both directions. `holes`: outlines that stay free of ribs."""
    p = np.array(edge.points)
    lo, hi = p.min(0), p.max(0)
    o = [pad(edge, h - .047, h - .014, glass, place, .03, .015, [(e.points, 'z', -1, 1, None) for e in holes])]
    for k in (0, 1):
        h -= .003 * k                                                              # the ribs across are a little lower
        for a in np.arange(lo[k] + pitch, hi[k] - pitch / 2, pitch):
            t = np.linspace(lo[1 - k], hi[1 - k], 60)
            q = np.stack([np.full(60, a), t], 1)[:, ::1 if k == 0 else -1]
            ok = (edge(*q.T) < -.022) & np.all([e(*q.T) > .02 for e in holes] or [np.ones(60, bool)], 0)
            for run in np.split(np.arange(60), np.nonzero(np.diff(ok.astype(int)))[0] + 1):
                if ok[run[0]] and len(run) > 2:
                    ends = q[run[np.linspace(0, len(run) - 1, 4).astype(int)]]
                    w = np.array((.008, 0) if k == 0 else (0, .008))
                    o.append(loft('v', [[tuple(c) for c in place([(*(e - w), h - .018), (*e, h + .007), (*(e + w), h - .018)])] for e in ends], glass, 20))
    return o


oblong = lambda u, v, r, at=(0, 0): box((at[0] - u, at[0] + u), (at[1] - v, at[1] + v), r)
bent = lambda objects, place: [_bend(o, place) for o in objects]


def _bend(o, place):
    """Moves a piece that was made flat onto a surface."""
    q = np.array([(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices])
    for v, p in zip(o.data.vertices, place(q)):
        v.co = m.at(*p)
    return o


def brick(u, v, h, mat, r=.02):
    """A block, flat: its sides along both directions and its heights."""
    return block(u, v, h, mat, r)


def icon(kind, at, s, h, place, way=1):
    """The sign for `light on` or for `on with the doors`."""
    spot = lambda a, b: (at[0] - a * s, at[1] - b * s * way)
    if kind == 'on':
        rays = [[spot(math.cos(t) * .62, math.sin(t) * .62 - .2), spot(math.cos(t) * .95, math.sin(t) * .95 - .2)] for t in np.radians((20, 55, 90, 125, 160))]
        return [cord(q, h, place, dark, .0045, False) for q in [[spot(math.cos(t) * .42, math.sin(t) * .42 - .2) for t in np.linspace(0, math.pi, 9)], [spot(-1, -.25), spot(1, -.25)], *rays]]
    return [cord([spot(a, b) for a, b in oblong(1, .5, .25).points], h, place, dark, .0045), *[cord([spot(a, -.25), spot(a, .25)], h, place, dark, .0045, False) for a in (-.35, .4)], cord([spot(-.1, -.5), spot(.25, -.85)], h, place, dark, .0045, False)]


# ---- the overhead console: one cover with the two reading lights, their switch, the microphone, and the lid of the glasses box
LINER, HOLLOW = roof(.46), roof(.30)                                                # the headliner, and the hollows in it where the sun visors lie
K = lambda p: [(-(a - 565) * .00273, -11.65 + (b - 175) * .00274) for a, b in p]    # from a picture of it, looking up and forward
SIDES = [(300, 213), (430, 184), (565, 175), (700, 184), (832, 213), (872, 280), (890, 640), (878, 940), (846, 1095), (822, 1140), (308, 1140), (284, 1095), (252, 940), (240, 640), (258, 280)]
CONSOLE = outline(K(SIDES), 2, .16)
LEFT = outline(K([(474, 219), (385, 236), (325, 272), (307, 330), (290, 640), (298, 650), (448, 650), (456, 640), (460, 430), (440, 385), (440, 325), (474, 262)]), 2, .12)
RIGHT = outline([(-a, b) for a, b in LEFT.points], 0)
LID = outline(K([(292, 682), (842, 682), (834, 918), (300, 922)]), 2, .05)
SLOT = outline(K([(500, 318), (660, 318), (660, 388), (500, 388)]), 2, .12)
DIAL = (0.0, -11.165)
console = [pad(CONSOLE, -.06, .085, shell, LINER, .035, .05, [(e.points, 'z', -1, 1, None) for e in (LEFT, RIGHT, SLOT)])]
for e in (LEFT, RIGHT):
    q = outline(e.points + np.sign(e.points.mean(0) - e.points) * .02, 0)
    console += [pad(q, -.05, -.02, bowl, LINER, .04, .01), *lens(q, .078, LINER), cord(e.points, .084, LINER, line, .008)]
    x = float(e.points.mean(0)[0]) * 1.05
    console += bent([brick((x - .085, x + .085), (-10.96, -10.63), (.07, .094), glass, .012)] + [brick((x + a - .006, x + a + .006), (-10.93, -10.66), (.09, .1), glass, .002) for a in np.linspace(-.06, .06, 6)], LINER)       # the button in the lens
console += [pad(SLOT, -.05, -.0, dark, LINER, .04, .01), cord(SLOT.points, .08, LINER, line, .008), cord([(DIAL[0] + .3 * math.cos(t), DIAL[1] + .3 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .083, LINER, line, .004)]
console += bent([brick((-.055, .035), (-11.245, -11.085), (-.01, .115), shell, .02), brick((-.014, -.006), (-11.24, -11.09), (.11, .119), line, .002)] + [brick((-.09, .09), (z - .008, z + .008), (.07, .088), line, .003) for z in (-10.99, -10.955, -10.92)], LINER)
console += [cord(LID.points, .084, LINER, line, .007), cord(K([(253, 944), (877, 944)]), .083, LINER, line, .005, False)]
console += bent([brick((-.13, .13), (-10.145, -10.125), (.075, .096), shell, .006)], LINER)
console += [pipe([one(LINER, 0, -10.56, h) for h in (.07, .092)], [.05, .042], shell, 20), pipe([one(LINER, 0, -10.56, h) for h in (.088, .0935)], .022, dark, 14)]
console += [text('OFF', .07, lambda a, b, h: one(LINER, .16 - a, -11.325 - b, .089 + h), dark, .002)] + icon('door', (0, -11.325), .05, .084, LINER) + icon('on', (-.16, -11.325), .05, .084, LINER)
join('overhead_console', console)
both('map_bulb', put(wedge(.05, .2, bulb_glass, .07, False), one(LINER, .52, -10.66, -.035), (1, 0, 0), (0, -1, 0)))

# ---- the sun visors, folded up. u: outward from the inner end, w: rearward from the hinge. A hook holds the inner end, the outer end turns on its mount
U0, W0 = 1.08, -9.66
over = lambda p: [(U0 + u, W0 - w) for u, w in p]
VISOR = outline(over([(.3, .0), (.82, .0), (.86, .05), (.88, .17), (1.14, .17), (1.17, .05), (1.22, .0), (3.0, .0), (3.1, .04), (3.2, .15), (3.62, .16), (3.78, .3), (3.84, .6), (3.82, 1.3), (3.68, 1.5), (.14, 1.5), (.0, 1.34), (.2, .12)]), 2, .2)
SIGN = [(.34, .42), (1.98, .42), (1.98, 1.052), (.214, 1.052)]                          # the label about the airbags
visor = [pad(VISOR, .09, .27, lining, HOLLOW, .035, .075)]
flat = lambda p: outline(over(p), 1, .03)
visor += [pad(flat(SIGN), .25, .283, white, HOLLOW, .03, .004), pad(flat([(.215, 1.05), (1.98, 1.05), (1.98, 1.16), (.2, 1.16)]), .26, .2855, yellow, HOLLOW, .03, .003)]


def signs(side):
    """What is printed on the label, which reads from the seat on that side."""
    u = lambda a: a if side < 0 else 2.18 - a                                       # both labels read from left to right
    at = lambda a, b, h: one(HOLLOW, U0 + u(a), W0 - b, h)
    write = lambda words, size, a, b: text(words, size, lambda c, d, h: at(a + c, b + d, .291 + h), dark, .0015)
    o = [write('WARNING', .075, .78, 1.1), write('AVERTISSEMENT', .07, 1.5, 1.1)]
    rows = [(.72, 1.86, .99, .016)] + [(.7, e, b, .009) for e, b in ((1.84, .93), (1.68, .885), (1.62, .84), (1.56, .795), (1.8, .75))] + [(.42, 1.92, .69, .013)] + [(.4, e, b, .008) for e, b in ((1.66, .64), (1.42, .6), (1.7, .56), (1.66, .52), (1.9, .48))]
    if side > 0:                                                                     # the label's slanted end is where these lines end
        rows = [(a, min(e, 1.8 + .2 * (b - .42)), b, t) for a, e, b, t in rows]
    o += [_bend(block((-1, 1), (-1, 1), (-1, 1), dark, .001), lambda q, a=a, e=e, b=b, t=t: np.array([at(a + (e - a) * (c[0] + 1) / 2, b + c[1] * t, .288 + c[2] * .002) for c in q])) for a, e, b, t in rows]
    for a in (.33, .5):                                                              # two people in their seats
        o += [pipe([at(a, .93, h) for h in (.282, .287)], .026, dark, 12), cord([(U0 + u(a), W0 - .89), (U0 + u(a + .02), W0 - .8), (U0 + u(a + .1), W0 - .79), (U0 + u(a + .12), W0 - .74)], .2815, HOLLOW, dark, .014, False)]
    return o


FRAME = flat([(2.02, .3), (3.3, .28), (3.52, 1.2), (2.06, 1.26)])
GLASS = flat([(2.11, .39), (3.23, .37), (3.41, 1.11), (2.15, 1.17)])
vanity = [pad(FRAME, .045, .1, shell, HOLLOW, .03, .025, [(GLASS.points, 'z', -1, 1, None)]), pad(FRAME, .078, .1, mirror, HOLLOW, .05, .005), cord(GLASS.points, .07, HOLLOW, line, .012)]
vanity += bent([brick((2.17 + U0, 2.34 + U0), (W0 - 1.14, W0 - .4), (.065, .085), shell, .01), brick((2.22 + U0, 2.28 + U0), (W0 - 1.05, W0 - .5), (.05, .075), shell, .012)] + [brick((2.22 + U0, 2.28 + U0), (W0 - b - .006, W0 - b + .006), (.044, .055), shell, .003) for b in np.linspace(.54, 1.02, 16)], HOLLOW)      # the slider of the mirror's cover, pushed open
rod = pipe([one(HOLLOW, U0 + a, W0 - .07, .18) for a in (.84, 1.02, 1.18)], .03, shell, 12)
left = join('sun_visor', visor + [rod])
moved(left, (0, 0, 0), 'sun_visor_r', True)
for s, n in ((1, 'sun_visor'), (-1, 'sun_visor_r')):
    print_ = signs(s)
    o = m.bpy.data.objects[n]
    extra = join('v', print_)
    if s < 0:
        e = moved(extra, (0, 0, 0), 'v', True)
        m.bpy.data.objects.remove(extra)
        extra = e
    join(n, [o, extra])
both('vanity_mirror', vanity)
MOUNT = outline(over([(2.98, -.16), (3.3, -.2), (3.44, -.02), (3.4, .3), (3.22, .42), (3.02, .34), (2.94, .1)]), 2)
mounts = [pad(MOUNT, -.04, .05, shell, HOLLOW, .035, .03), pipe([one(HOLLOW, U0 + 3.2, W0 - .1, .0), one(HOLLOW, U0 + 3.2, W0 - .1, .13), one(HOLLOW, U0 + 3.12, W0 - .1, .18), one(HOLLOW, U0 + 2.9, W0 - .09, .18)], [.085, .07, .05, .04], shell, 16)]
mounts += bent([brick((U0 + .9, U0 + 1.12), (W0 - .01, W0 + .17), (-.04, .1), shell, .03), brick((U0 + .92, U0 + 1.1), (W0 - .01, W0 + .06), (.06, .245), shell, .025), brick((U0 + .92, U0 + 1.1), (W0 - .14, W0 + .05), (.215, .255), shell, .02)], HOLLOW)
both('sun_visor_mounts', mounts)
pivot = one(HOLLOW, 3.0, W0 - .07, .18)
print('sun visors: pivot', [round(float(c), 2) for c in pivot])
# the light above each mirror
VAN = flat([(1.38, .56), (2.3, .58), (2.28, 1.02), (1.44, 1.04)])
VAN_LENS = flat([(1.43, .61), (2.25, .63), (2.23, .97), (1.49, .99)])
both('vanity_light', [pad(VAN, -.03, .028, shell, HOLLOW, .03, .015, [(VAN_LENS.points, 'z', -1, 1, None)]), pad(VAN_LENS, -.06, -.045, bowl, HOLLOW, .04, .005), *lens(VAN_LENS, .026, HOLLOW)])
both('vanity_bulb', put(wedge(.045, .2, bulb_glass, .06, False), one(HOLLOW, U0 + 1.85, W0 - .8, -.06), (0, 0, -1), (0, -1, 0)))

# ---- the inside mirror: a shell with a flat face, the lever for the night below it, and the arm to its foot on the windshield
W, H, R = 1.25, .36, .17
face = level((0, 12.73, -8.62), (-1, 0, 0), (0, 1, -.1))                            # it leans down to the rear
rim = lambda g, k: [tuple(q) for q in face([(a * g, b * (1 - (1 - g) * 1.6) * (1 + .05 * a / W), h) for (a, b), h in ((c, k) for c in oblong(W, H, R).points)])]
case = loft('v', [rim(g, k) for g, k in ((.45, -.3), (.72, -.275), (.88, -.21), (.96, -.12), (.995, -.02), (1, .02), (.995, .04), (.985, .046), (.972, .046), (.965, -.04))], black, 50)
pane = loft('v', [rim(g, k) for g, k in ((.966, .01), (.966, .034))], mirror, 30)
lever = loft('v', [[tuple(q) for q in face([(a, -H * 1.0 - b, h) for a, h in ((-.1, -.14), (.1, -.14), (.1, -.02), (-.1, -.02))])] for b in (-.05, .1, .13)], black)
arm = pipe(curve([one(face, 0, .02, -.25), (0, 12.8, -8.15), (0, 12.84, -7.75), (0, 12.76, -7.3), (0, 12.74, -7.16)]), .075, black, 14)
join('inside_mirror', [case, pane, lever, arm, pipe([one(face, 0, .02, -.24), one(face, 0, .02, -.36)], [.15, .1], black, 20), pipe([(0, 12.86, -7.28), (0, 12.68, -7.12)], [.14, .17], black, 20)])

# ---- the dome light, with its switch at the front edge
DZ = -18.5
barrel = lambda u, v: outline([(a * u * (1 + .0 * b), DZ + b * v * (1 + .09 * (1 - a * a))) for a, b in [(-1, -.96), *[(t, -1) for t in np.linspace(-.96, .96, 9)], (1, -.96), (1, .96), *[(t, 1) for t in np.linspace(.96, -.96, 9)], (-1, .96)]], 2, .2)
DOME, DLENS = barrel(.86, .44), barrel(.81, .39)
WELL = box((-.25, .25), (DZ + .2, DZ + .38), .05)
WELL_IN = box((-.22, .22), (DZ + .225, DZ + .355), .035)
dome = [pad(DOME, -.05, .055, shell, LINER, .035, .03, [(DLENS.points, 'z', -1, 1, None)]), pad(DLENS, -.1, -.08, bowl, LINER, .05, .005), *lens(DLENS, .052, LINER, .034, [WELL]), pad(WELL, -.03, .06, shell, LINER, .03, .01, [(WELL_IN.points, 'z', -1, 1, None)]), pad(WELL, -.02, .0, gray, LINER, .05, .005)]
dome += bent([brick((-.14, .12), (DZ + .235, DZ + .345), (-.01, .035), shell, .012), brick((-.06, .05), (DZ + .232, DZ + .348), (.03, .085), knob, .02)] + [brick((a - .05, a + .05), (DZ + .425, DZ + .445), (.035, .062), shell, .006) for a in (-.45, .45)], LINER)
dome += icon('door', (-.08, DZ + .13), .055, .062, LINER, -1) + icon('on', (.1, DZ + .13), .055, .062, LINER, -1)
join('dome_light', dome)
join('dome_bulb', bent(put(festoon(.22), (0, DZ - .02, -.03)), LINER))

# ---- the light in the lower edge of the front doors
DOOR = level((7.19, 3.58, -10.1), (0, 0, 1), (0, 1, 0))                             # right, up, and toward the seat
sill = outline([(-.52, -.17), (.52, -.17), (.52, .07), (.46, .15), (-.46, .15), (-.52, .07)], 1, .2)
both('courtesy_light', [pad(sill, -.3, -.02, bowl, DOOR, .04, .02), *lens(sill, .035, DOOR)])
both('courtesy_bulb', put(wedge(.05, .2, bulb_glass, .07), (7.33, 3.56, -10.2), (-1, 0, 0), (0, 1, 0)))

# ---- the cargo light, in the ledge on the left, with its switch at the rear end
CARGO = level((6.255, 10.22, -28.7), (0, 0, 1), (.35, .94, 0))
body, hole = oblong(.44, .215, .06), box((-.37, -.24), (-.115, .115), .035)
cargo = [pad(oblong(.47, .245, .08), -.1, .006, light_ := m.material('headliner', (.52, .52, .5), 0, .95), CARGO, .03, .006), pad(oblong(.42, .2, .05), -.02, .012, bowl, CARGO, .04, .004), *lens(body, .05, CARGO, .03, [hole]), pad(hole, .0, .02, dark, CARGO, .03, .004)]
join('cargo_light', cargo + bent([brick((-.345, -.265), (-.095, .095), (.01, .07), knob, .02), brick((-.43, -.38), (-.05, .05), (.0, .04), shell, .01)], CARGO))
join('cargo_bulb', bent(put(festoon(.17), (.08, 0, .005)), CARGO))

# ---- the covers in the cargo trim that lead to the bulbs of the taillights. They lie flat on the wall
REAR = level((6.27, 8.8, rear_wall(6.27, 8.8)), (1, 0, REAR_TURN), (0, 1, REAR_LEAN))
Q = lambda p: [((a - 617) * .00102, (850 - b) * .00102) for a, b in p]              # from a picture of one
RIM = [(470, 248), (484, 268), (488, 375), (795, 380), (802, 275), (822, 260), (925, 345), (1000, 470), (1022, 630), (1008, 850), (985, 1150), (942, 1280), (845, 1370), (705, 1424), (600, 1450), (480, 1440), (370, 1390), (290, 1290), (255, 1130), (235, 850), (213, 640), (230, 500), (290, 370), (385, 285)]
SLOTS = [outline(Q([(386, y), (886, y - 14), (886, y + 16), (386, y + 30)]), 0) for y in (962, 1026, 1088, 1146, 1204)]
cover = [pad(outline(Q(RIM), 1, .1), -.03, .045, shell, REAR, .025, .03, [(e.points, 'z', -1, 1, None) for e in SLOTS], .4), *[pad(outline(Q([(383, y - 2), (889, y - 16), (889, y + 18), (383, y + 32)]), 0), -.02, .03, line, REAR) for y in (962, 1026, 1088, 1146, 1204)]]      # dark strips in the slots
cover += bent([brick((Q([(508, 0)])[0][0], Q([(784, 0)])[0][0]), (Q([(0, 335)])[0][1], Q([(0, 203)])[0][1]), (-.02, .075), shell, .02), brick((Q([(508, 0)])[0][0], Q([(784, 0)])[0][0]), (Q([(0, 375)])[0][1], Q([(0, 325)])[0][1]), (-.005, .015), shell, .01), brick((Q([(492, 0)])[0][0], Q([(792, 0)])[0][0]), (Q([(0, 375)])[0][1], Q([(0, 300)])[0][1]), (-.03, .004), line, .004)], REAR)
both('taillight_cover', cover)

# ---- the light in the upper glove box
GLOVE = level((-2.56, 8.86, -6.55), (0, 0, 1), (0, 1, 0))
join('glove_box_light', [pad(oblong(.17, .11, .05), -.03, .03, black, GLOVE, .025, .012), *lens(oblong(.13, .075, .03), .045, GLOVE), *bent([brick((-.13, .13), (-.08, .08), (-.24, -.02), black), brick((-.07, .07), (-.05, .05), (-.34, -.22), white, .01)], GLOVE)])

# ---- the license plate lights and the opener of the liftgate, in the underside of the ledge above the plate
def ledge(x, y=8.87):
    """The slanted face above the plate: a flat surface at x that looks down and to the rear."""
    a, b = V((x, y - .07, on_skin(abs(x), y - .07, way=-1))), V((x, y + .07, on_skin(abs(x), y + .07, way=-1)))
    return level((a + b) / 2, (-1, 0, 0), b - a)


PL = ledge(1.52)
wide = outline([(-.47, -.13), (.45, -.13), (.47, .02), (.4, .08), (.05, .145), (-.4, .1), (-.47, .03)], 1, .12)
both('plate_light', [pad(outline(wide.points * [1.09, 1.16], 0), -.1, .008, dark, PL, .03, .006), pad(outline(wide.points * .93, 0), .0, .014, bowl, PL, .03, .004), pad(wide, .01, .06, glass, PL, .03, .025), *bent([brick((-.42, .44), (-.045, -.035), (.055, .067), glass, .003)] + [brick((a - .005, a + .005), (-.11, -.04), (.055, .068), glass, .002) for a in np.linspace(-.07, .07, 8)], PL)])
both('plate_bulb', put(wedge(.045, .2, bulb_glass, .07), one(PL, -.2, .0, -.045), tuple(V(one(PL, 0, 0, 1)) - V(one(PL, 0, 0, 0))), (0, 1, 0)))
BP = ledge(0, 8.82)
join('liftgate_button', [pad(oblong(.5, .13, .03), -.1, .016, dark, BP, .03, .005), *bent([brick((-.45, .45), (-.09, .09), (.0, .035), black, .02), brick((-.42, .0), (-.06, .07), (.03, .045), black, .012)], BP)])

# ---- the trim inside the liftgate: the board below the lower glass, the piece between both windows, and the strips beside the upper one
behind = lambda p: outline(p, 2, .14)
def board(x, y, z):
    """Below 0 in a thin shell that stands off the metal, also where the plate's place is pressed in."""
    inner = field(x, y, z) + .47 + .24 * step(9.15 - y, 0, .55) * step(5.15 - np.abs(x), 0, .5)
    return np.abs(inner) - .045


LOW = behind([(-5.15, 9.72), (-3, 9.76), (-1.5, 9.8), (0, 9.9), (1.5, 9.8), (3, 9.76), (5.15, 9.72), (5.2, 8.2), (4.95, 7.6), (4.4, 7.36), (0, 7.32), (-4.4, 7.36), (-4.95, 7.6), (-5.2, 8.2)])
covers = {s: outline([(s * 1.02, 9.5), (s * 2.02, 9.5), (s * 2.14, 8.28), (s * 1.08, 8.28)], 2, .05) for s in (1, -1)}
grips = {s: outline([(s * 3.75, 8.35), (s * 4.85, 8.3), (s * 4.98, 7.55), (s * 3.68, 7.55)], 2, .12) for s in (1, -1)}
inside = lambda e: lambda x, y, z: smax(board(x, y, z), e(x, y), .03)
wider = lambda e, d: outline(e.points + (e.points - e.points.mean(0)) / np.linalg.norm(e.points - e.points.mean(0), axis=1, keepdims=True) * d, 0)
ZS = (-35.2, -32.6)
trim_parts = [sculpt('v', inside(LOW), (-5.3, 5.3), (7.2, 10), ZS, trim, .06, .25, None, [(wider(covers[s], .014).points, 'z', -36, -32, None) for s in (1, -1)])]
for s, e in ((1, ''), (-1, '_r')):
    p = covers[s].points
    sculpt('plate_bulb_cover' + e, inside(covers[s]), (p[:, 0].min(), p[:, 0].max()), (8.2, 9.6), ZS, trim, .04, .25)
    far = lambda x, y: next(z for z in np.arange(-32.6, -35.2, -.01) if board(np.float64(x), np.float64(y), np.float64(z)) < 0)
    q = grips[s].points
    hollow = [(x, y, far(x, y) + .004) for x, y in q]
    trim_parts += [pipe([*hollow, hollow[0]], .022, trim, 8), loft('v', [[(x, y, z + a) for x, y, z in hollow] for a in (-.03, .006)], line)]
for x, y in ((-4.4, 9.35), (0, 9.5), (4.4, 9.35), (-4.5, 8.0), (4.5, 8.0), (-2.6, 7.6), (2.6, 7.6)):      # the clips that hold it to the metal
    z = far(x, y) - .06
    trim_parts.append(pipe([(x, y, z), (x, y, z - .1), (x, y, max(z - .5, on_skin(abs(x), y, way=-1) + .14))], [.09, .07, .05], white, 12))
# between the windows, where the motor of the rear wiper is
xs = np.linspace(-5.1, 5.1, 45)
rows = []
for x in xs:
    dz = float(TAIL_PLAN(abs(x)) - TAIL_PLAN(0))
    lift = on_skin(abs(x), z=-32.2) - on_skin(0, z=-32.2)
    path = [(-33.62 + dz, 11.42), (-33.5 + dz, 11.2), (-33.2 + dz * .8, 11.06), (-32.5 + dz * .5, 11.02), (-31.95, 11.06), (-31.66, 11.2), (-31.52, 11.5), (-31.5, 12.02)]
    path = [(z, y + lift * min(1, max(0, (z + 33.3) / 1.2))) for z, y in path]
    rows.append([(x, y, z) for z, y in path] + [(x, y + .05, z - .03) for z, y in path[::-1]])
trim_parts.append(loft('v', rows, trim, 40))
for s in (1, -1):                                                                   # along both sides of the upper glass
    edge = [(s * 5.2, on_skin(5.2, z=z) - .26, z) for z in np.linspace(-31.6, -26.5, 20)]
    trim_parts.append(loft('v', [[(x - s * .3, y + .03, z), (x - s * .16, y - .1, z), (x + s * .08, y - .16, z), (x + s * .15, y - .1, z), (x + s * .08, y - .02, z), (x - s * .1, y + .03, z)] for x, y, z in edge], trim, 40))
join('liftgate_trim', trim_parts)
for o in m.bpy.context.scene.objects:
    if o.type == 'MESH' and o.name.split('.')[0] == 'v':
        raise SystemExit(f'STOPPED: {o.name} belongs to no part')
for o in m.bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.validate()
m.export(f'{out}/lamps.glb')
