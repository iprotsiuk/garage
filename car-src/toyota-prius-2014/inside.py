"""The inside of the engine of the 2014 Prius Two: the points that its moving parts are measured from, and the tools that hollow its castings. engine.py makes the block, the head, the camshaft housing, and the covers hollow with it, and internals.py builds what runs in them.

Diameters, lengths, and clearances are the service manual's, and the cylinders stand 8.75 cm apart. The valves and the chain wheels are drawn a little small, so that they fit below the cylinder head cover.
App units: 1 = 10 cm, x to the car's left, y up, z forward."""
import math
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import loft, prism, rounded

V = np.array
CYLINDERS = tuple(-1.39 + .875 * i for i in (-1.5, -.5, .5, 1.5))                     # their middles across the car
CRANK = V((-4.02, 4.05, 1.4))                                                      # the crankshaft, where it comes out of the timing chain cover. The transaxle is on the same line
MAINS = tuple(-1.39 + .875 * i for i in (-2, -1, 0, 1, 2))                            # its bearings, between the cylinders
THROW, CROWN = .883 / 2, .298                                                      # half the stroke, and how far the edge of a piston's top is above its pin
BORE_Z, BORE_R = 1.48, .805 / 2                                                # the cylinders stand a little in front of the crankshaft
DECK = 6.18                                                                        # the seam between block and cylinder head
HOUSING, RIM = 7.06, 7.7                                                           # the seams below and above the camshaft housing
CHAIN, PUMP_CHAIN = -3.8, -3.69                                                    # the planes of the two chains
FACE = -3.58                                                                       # the face of the block and the head behind them
PUMP_SHAFT = CRANK + (0, -.49, .36)                                                 # the oil pump, driven by the small chain
PUMP_LUG, PUMP_BOLTS = 3.64, ((-3.42, 2.05), (-3.5, 1.13), (-3.35, 1.13))                  # where the oil pump is bolted to the upper oil pan from below: the height, and x, z
PHI = math.radians(12)                                                             # how far the valves lean away from the middle
VALVE = .92                                                                        # their length
FLOOR = 6.8                                                                        # the floor that the valve springs stand on
WELLS = tuple((x, 1.18) for x in CYLINDERS)                                        # the wells of the spark plugs: x, z, where they come out on top
WELL_TOP, LEAN_PLUG = 7.95, -10                                                    # the spark plugs lean: their lower ends are further in front
PIN = .186                                                                         # the two valves of a pair, from the middle of their cylinder


def valve(x, side, s=0, out=0):
    """A point on a valve of the cylinder at x: s along its stem from the face, and `out` from it toward the lash adjuster. side: 1 intake, in front, and -1 exhaust."""
    return V((x, DECK + .082 + s * math.cos(PHI) - out * math.sin(PHI), BORE_Z + side * (.15 + s * math.sin(PHI) + out * math.cos(PHI))))


ROLLER, BASE, ARM = .08, .15, .15                                                  # the roller of a rocker arm, the camshaft's base circle, and half the length of a rocker arm
CAM = {s: valve(0, s, VALVE + .055 + ROLLER + BASE, ARM) for s in (1, -1)}         # the middles of the two camshafts
STEM = {s: V((0, math.cos(PHI), s * math.sin(PHI))) for s in (1, -1)}              # the way the valves point


def rod(c, d, profile, mat=None, n=32):
    """Something round on the line d from c: (along, radius) along its outline."""
    d = V(d, float) / np.linalg.norm(d)
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return loft('r', [[tuple(V(c) + d * a + (u * math.cos(t) + v * math.sin(t)) * r) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for a, r in profile], mat or tool_mat())


tool_mat = lambda: m.material('cast_inside', (.24, .235, .225), .2, .65)           # what the inside of the castings looks like


def extent(o):
    p = V([(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices])
    return p.min(0), p.max(0)


def copy(o):
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    return c


def try_carve(o, tool, how):
    """Like carve, and says whether anything of o is left or changed."""
    for solver in ('MANIFOLD', 'EXACT'):
        was = o.data.copy()
        b = o.modifiers.new('b', 'BOOLEAN')
        b.object, b.operation, b.solver = tool, how, solver
        if solver == 'MANIFOLD':
            b.material_mode = 'TRANSFER' if hasattr(b, 'material_mode') else None
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=b.name)
        if len(o.data.polygons) and not o.modifiers:
            return True
        o.modifiers.clear()
        o.data = was
    return False


def melt(parts):
    """One solid of many that overlap."""
    o = parts[0]
    for p in parts[1:]:
        if not try_carve(o, p, 'UNION'):
            raise ValueError('a union failed')
        bpy.data.objects.remove(p)
    return o


def belongs(name, parts):
    """Marks solids that one casting keeps whole, although they reach past its seam."""
    for p in parts:
        p['of'] = name
    return parts


def between(name, parts, lo, hi):
    """Copies of what lies between two heights, cut off there."""
    out = []
    for p in parts:
        a, b = extent(p)
        if 'of' in p:
            if p['of'] == name:
                out.append(copy(p))
            continue
        if b[1] <= lo + .004 or a[1] >= hi - .004:
            continue
        c = copy(p)
        if a[1] < lo - .001 or b[1] > hi + .001:
            big = prism([(-9, lo), (9, lo), (9, hi), (-9, hi)], 'z', -9, 9)
            try_carve(c, big, 'INTERSECT')
            bpy.data.objects.remove(big)
        if len(c.data.polygons):
            out.append(c)
    return out


def hollow(o, tools):
    for t in tools:
        t.data.materials.clear()
        t.data.materials.append(tool_mat())
        if not try_carve(o, t, 'DIFFERENCE'):
            raise ValueError('a cut failed')
        bpy.data.objects.remove(t)
    return o


def finish(o, name, angle=35):
    o.name = o.data.name = name
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o


def level(points, lo, hi):
    """A flat outline of (x, z), pushed up from one height to another."""
    return prism(points, 'y', lo, hi)


def jacket():
    """The space for the coolant around the four cylinders, open at the top."""
    def around(r):
        xs = np.concatenate([np.linspace(c - r, c + r, 25) for c in CYLINDERS])
        xs = np.unique(np.round(xs, 4))
        z = np.array([max(math.sqrt(max(r * r - (x - c) ** 2, 0)) for c in CYLINDERS) for x in xs])
        return [(x, BORE_Z + h) for x, h in zip(xs, z)] + [(x, BORE_Z - h) for x, h in zip(xs[::-1][1:-1], z[::-1][1:-1])]
    wide = level(around(BORE_R + .135), DECK - .95, DECK + .1)
    core = level(around(BORE_R + .065), DECK - 1.1, DECK + .2)
    try_carve(wide, core, 'DIFFERENCE')
    bpy.data.objects.remove(core)
    return wide


HEAD_BOLTS = [(x, BORE_Z + z) for x in MAINS for z in (-.455, .455)]


def block_tools():
    """What is taken out of the block: the bores, the coolant jacket, the crankcase with its bearing walls, the space for the chains, and the bell at the transaxle."""
    t = [rod((x, 4.7, BORE_Z), (0, 1, 0), [(0, BORE_R), (2, BORE_R)], n=64) for x in CYLINDERS] + [jacket()]
    t += [rod((x, DECK - .78, z), (0, 1, 0), [(0, .047), (1, .047)], n=16) for x, z in HEAD_BOLTS]
    room = [(.82, 3.2), (.56, 3.52), (.49, 4.0), (.55, 4.5), (.74, 4.78), (1.9, 4.78), (2.1, 4.56), (2.27, 4.1), (2.27, 3.5), (2.2, 3.2)]      # z, y
    lower = [(.82, 3.2), (.56, 3.52), (.49, 4.0), (.49, CRANK[1]), (2.27, CRANK[1]), (2.27, 3.5), (2.2, 3.2)]
    t += [prism([(y, z) for z, y in room], 'x', a + .117, b - .117) for a, b in zip(MAINS, MAINS[1:])]
    t += [prism([(y, z) for z, y in lower], 'x', FACE - .3, MAINS[-1] + .125)]
    t += [rod((FACE - .3, CRANK[1], CRANK[2]), (1, 0, 0), [(0, .262), (4.4, .262)], n=48)]
    t += [rod((FACE - .3, CRANK[1], CRANK[2]), (1, 0, 0), [(0, .3), (MAINS[0] - .11 - FACE + .3, .3)], n=48)]
    t += [rod((.468, CRANK[1], CRANK[2]), (1, 0, 0), [(0, .42), (.012, .42), (.0121, .475), (.132, .475), (.1321, 1.4), (.42, 1.4)], n=72)]
    t += [chain_room(FACE, 3.34, 9)]
    return t


def chain_room(x1, low=3.34, high=7.9, grow=0):
    """The space in front of the block and the head where the chains run."""
    line = [(.4, high), (2.6, high), (2.55, 7.05), (2.46, 6.65), (2.46, 5.9), (2.4, 5.3), (2.3, 4.6), (2.25, 3.9), (2.15, low), (.68, low), (.6, 3.8), (.5, 4.5), (.5, 5.1), (.46, 5.8), (.46, 6.4), (.44, 6.9), (.4, 7.3)]
    return prism([(y, z) for z, y in line], 'x', -3.955 - grow, x1)


def bulge_room():
    """The room for the camshaft gears in the round part of the timing chain cover."""
    line = [(.47, 7.69), (2.48, 7.69), (2.42, 7.17), (2.15, 6.76), (1.74, 6.56), (1.22, 6.56), (.82, 6.76), (.54, 7.17)]
    p = rounded(line)
    mid = p.mean(0)
    return loft('b', [[(x, y, z) for z, y in mid + (p - mid) * k] for x, k in ((-3.9, 1), (-4.1, 1), (-4.19, .9))], tool_mat())


TRAY = [(-3.42, .68), (.56, .68), (.6, 1.0), (.6, 2.3), (.5, 2.4), (-3.42, 2.4)]                 # the floor of the cylinder head: x, z
WALLS = [(FACE - .2, .55), (.1, .55), (.55, .68), (.68, 1.0), (.68, 2.28), (.5, 2.46), (FACE - .2, 2.47)]     # and the inside of the camshaft housing


def port(x, side):
    """The channel between the two valves of a cylinder and its opening in the side of the head."""
    if side > 0:
        a = V((0, math.sin(math.radians(35)), math.cos(math.radians(35))))         # the intake ports come in from above
        path, size = [V((x, 6.9, 2.95)) + a * .3, V((x, 6.9, 2.95)), V((x, 6.7, 2.63)), V((x, 6.53, 2.27)), V((x, 6.44, 1.92)), V((x, 6.4, 1.7))], [(.29, .2), (.29, .2), (.28, .18), (.27, .15), (.26, .13), (.25, .12)]
    else:
        path, size = [V((x, 6.75, -.1)), V((x, 6.75, .28)), V((x, 6.66, .6)), V((x, 6.49, .95)), V((x, 6.43, 1.12))], [(.3, .2), (.3, .19), (.28, .15), (.25, .12), (.24, .11)]
    rings = []
    for i, (p, (w, h)) in enumerate(zip(path, size)):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        up = np.cross(d, (1, 0, 0))
        rings.append([tuple(p + V((1, 0, 0)) * ((w - h) * (1 if math.cos(t) > 0 else -1) + h * math.cos(t)) + up * h * math.sin(t)) for t in np.linspace(.01, 2 * math.pi + .01, 28, endpoint=False)])
    return loft('o', rings, tool_mat())


SEAT_R = {1: .1595, -1: .137}                                                        # the valve heads
VALVES = [(x + d, s) for s in (1, -1) for x in CYLINDERS for d in (-PIN, PIN)]


def head_tools(wells):
    t = []
    for x in CYLINDERS:                                                            # the roofs of the combustion chambers
        roof = prism([(DECK - .2, BORE_Z - .5), (DECK - .2, BORE_Z + .5), (DECK + .018, BORE_Z + .5), (DECK + .118, BORE_Z), (DECK + .018, BORE_Z - .5)], 'x', x - .6, x + .6)
        disc = rod((x, DECK - .1, BORE_Z), (0, 1, 0), [(0, BORE_R), (.5, BORE_R)], n=64)
        try_carve(disc, roof, 'INTERSECT')
        bpy.data.objects.remove(roof)
        t += [disc] + [port(x, s) for s in (1, -1)]
    t += [level(TRAY, FLOOR, 9)]
    for x, s in VALVES:
        r, d = SEAT_R[s], STEM[s]
        t += [rod(valve(x, s), d, [(-.06, r + .008), (.0, r + .004), (.07, r - .012), (.2, r - .02), (.22, r - .05)], n=32), rod(valve(x, s, .2), d, [(0, .05), (.5, .05)], n=20), rod(valve(x, s, .555), d, [(0, .142), (.5, .142)], n=28)]
        t += [rod(valve(x, s, VALVE - .44, 2 * ARM), d, [(0, .058), (.6, .058)], n=24)]
    t += [rod((x, DECK - .2, z), (0, 1, 0), [(0, .055), (.3, .055), (FLOOR - DECK + .16, .055), (FLOOR - DECK + .1601, .1), (1.5, .1)], n=24) for x, z in HEAD_BOLTS]
    return t + [chain_room(FACE)] + wells


def lifters():
    """The bosses in the head that the lash adjusters stand in."""
    return [rod(valve(x, s, VALVE - .46, 2 * ARM), STEM[s], [(-.06, .085), (.36, .085), (.38, .078)], n=24) for x, s in VALVES]


CAP_Y = CAM[1][1]                                                                  # the seam of the camshaft bearings
CAP_BOLTS = (.7, 1.46, 2.26), (1.17, 1.8)                                         # across the head: the long bolts that reach the head, and the short ones
WIDE = (-3.33, -3.06)                                                              # the first bearing of the camshafts
CAPS = [WIDE] + [(x - .075, x + .075) for x in MAINS[1:]]
JOURNAL = lambda i: .3446 / 2 if i == 0 else .2296 / 2


def bridges(mat):
    """The lower halves of the camshaft bearings, across the housing."""
    return [prism([(HOUSING, .5), (CAP_Y, .5), (CAP_Y, 2.5), (HOUSING, 2.5)], 'x', a, b) for a, b in CAPS]


def cam_bores(grow=.0):
    return [rod((a - .03, *CAM[s][1:]), (1, 0, 0), [(0, JOURNAL(i) + grow), (b - a + .06, JOURNAL(i) + grow)], n=40) for i, (a, b) in enumerate(CAPS) for s in (1, -1)]


def valve_bore():
    """The hole for the oil control valve."""
    return [rod((-3.16, 7.345, 2.3), (0, 0, 1), [(0, .078), (.8, .078)], n=24)]


def castings(parts, wells, well_tubes):
    """Takes the solids of the whole engine, cuts them at its seams, and hollows the block, the head, the camshaft housing, and the cover. wells: gives the holes for the spark plugs."""
    made = {}
    for name, lo, hi, tools in (
            ('engine', 2, DECK, block_tools),
            ('cylinder_head', DECK + .01, HOUSING, lambda: head_tools(wells())),
            ('camshaft_housing', HOUSING, RIM, lambda: [level(WALLS, HOUSING - .5, 9), *valve_bore()] + wells()),
            ('head_cover', RIM, 9, cover_tools)):
        o = melt(between(name, parts, lo, hi))
        if name == 'head_cover':
            o = hollow(melt([o] + well_tubes()), wells() + tools())
        else:
            o = hollow(o, tools())
        made[name] = o
    for p in parts:
        bpy.data.objects.remove(p)
    h = made['cylinder_head']
    bosses = melt(lifters())
    try_carve(h, bosses, 'UNION')
    bpy.data.objects.remove(bosses)
    hollow(h, [rod(valve(x, s, VALVE - .44, 2 * ARM), STEM[s], [(0, .058), (.6, .058)], n=24) for x, s in VALVES] + [rod(valve(x, s, .555), STEM[s], [(0, .142), (.5, .142)], n=28) for x, s in VALVES])
    frame = melt(bridges(None))
    for c in wells() + valve_bore():
        carve_if(frame, c)
    for c in cam_bores() + [level([(a + .035, z0), (b - .035, z0), (b - .035, z1), (a + .035, z1)], HOUSING - .1, CAP_Y - .1) for a, b in CAPS[1:] for z0, z1 in ((1.16, 1.4), (1.52, 1.72))]:
        carve_if(frame, c)
    frame.data.materials.clear()
    frame.data.materials.append(tool_mat())
    try_carve(made['camshaft_housing'], frame, 'UNION')
    bpy.data.objects.remove(frame)
    for n, o in made.items():
        finish(o, n)
    return made


def carve_if(o, tool):
    a, b = extent(o), extent(tool)
    if all(a[0][k] < b[1][k] and b[0][k] < a[1][k] for k in range(3)):
        try_carve(o, tool, 'DIFFERENCE')
    bpy.data.objects.remove(tool)


def cover_tools():
    """The inside of the cylinder head cover, the filler opening, and the hole for the camshaft sensor."""
    return [level([(-3.91, .62), (-3.84, .52), (.0, .56), (.0, 2.44), (-3.84, 2.5), (-3.91, 2.42)], RIM - .1, 7.755), level([(-.05, .58), (.5, .72), (.7, 1.2), (.7, 2.16), (.45, 2.36), (-.05, 2.42)], RIM - .1, 7.735),
            loft('d', [[(x, y, z) for x, z in [(-3.872 + e * .3, .69 + e), (-3.78 + e, .6 + e), (-.34 - e, .62 + e), (-.34 - e, 2.38 - e), (-3.7 + e, 2.4 - e), (-3.87 + e * .3, 2.2 - e)]] for y, e in ((7.7, 0), (7.87, 0), (7.93, .05), (7.945, .1))], tool_mat()),
            rod((-2.6, 7.8, 1.6), (0, 1, 0), [(0, .24), (.4, .24)], n=40), rod((.45, 7.6, 1.9), (0, 1, 0), [(0, .088), (.3, .088)], n=28)]


def head_outline():
    """The cylinder head gasket from outside: x, z."""
    return [tuple(p) for p in rounded([(FACE - .02, .6), (-3.4, .5), (.44, .5), (.6, .62), (.6, 2.0), (.44, 2.1), (-3.4, 2.1), (FACE - .02, 2.0)], 2)]


def cooling_holes():
    """Where the coolant goes from the block up into the head: openings along the jacket."""
    return [(c + (BORE_R + .1) * math.cos(t), BORE_Z + (BORE_R + .1) * math.sin(t), .03) for c in CYLINDERS for t in np.radians((60, 90, 120, 240, 270, 300))]


GASKET_HOLES = [(x, BORE_Z, BORE_R + .006) for x in CYLINDERS] + [(x, z, .055) for x, z in HEAD_BOLTS] + cooling_holes()
COVER_LINE = [(-3.94, .58), (-3.6, .46), (.0, .5), (.6, .64), (.76, 1.1), (.76, 2.2), (.5, 2.43), (.0, 2.5), (-3.6, 2.54), (-3.94, 2.4)]      # the rim that the cylinder head cover is sealed on
WELL_LINES = []                                                                    # the tops of the wells: points and ways
for x_, z_ in WELLS:
    w_ = V((0, math.cos(math.radians(LEAN_PLUG)), math.sin(math.radians(LEAN_PLUG))))
    WELL_LINES.append((V((x_, WELL_TOP, z_)) + w_ * (7.74 - WELL_TOP), w_))
