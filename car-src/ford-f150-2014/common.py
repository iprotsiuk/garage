"""Sizes of this truck and what its scripts share. The general shapes come from the Ram's scripts, so that they exist once.
Run a script from the repo's folder:  python3 car-src/ford-f150-2014/NAME.py OUT_FOLDER [--picture]"""
import sys

sys.argv = [sys.argv[0]] + (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
sys.path.insert(0, 'car-src/ram-1500-2023')
import shapes  # noqa: E402
from shapes import *  # noqa: E402,F403


def outward(o):
    """The skin with its faces out. A skin below the surface can come out of the loft turned inside out, and a cut would then add it."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.triangulate(b, faces=b.faces)
    if b.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def shell(skin, g, t, mat):  # noqa: F811
    """The skin as a sheet: `g` above it, `t` thick."""
    return recolor(shapes.cut(outward(skin('tool', g, mat)), outward(skin('tool', g - t, mat)), 'DIFFERENCE', 'MANIFOLD'), mat)


def sheet(skin, outline, axis, lo, hi, mat, g=.05, t=.12):  # noqa: F811
    """A piece of that sheet, cut to an outline."""
    return recolor(shapes.cut(shell(skin, g, t, mat), prism(outline, axis, lo, hi, mat), 'INTERSECT', 'MANIFOLD'), mat)


OUT = sys.argv[1]
# published sizes, app units (1 = 10 cm)
LENGTH, BASE, FRONT = 58.90, 36.70, 9.73                     # the front overhang is 38.3 in
REAR = FRONT - LENGTH
TIRE, TIRE_W, RIM = 9 * .254 + .65 * 2.75, 2.75, 9 * .254    # 275/65R18
HUB = 17.02 / 2 + TIRE_W / 2                                # the outer face of the tire, from the 67.0 in track

paint = m.material('paint_truck', (.05, .09, .2), .35, .3)   # a dark blue: the color is free to choose
alu = m.material('aluminum', (.62, .63, .64), .75, .42)
iron = m.material('cast_iron', (.24, .2, .17), .55, .65)
gasket = m.material('gasket', (.42, .43, .45), .6, .5)
plastic = m.material('plastic', (.055, .055, .06), 0, .55)
white = m.material('tank', (.78, .78, .74), 0, .45)
copper = m.material('copper', (.72, .4, .22), .8, .35)
blue_clip = m.material('clip_blue', (.1, .25, .6), 0, .4)
orange = m.material('seal_orange', (.75, .3, .05), 0, .5)


def finish(name):
    """One group as one file: soft where a surface bends, sharp at the edges."""
    shapes.lift, keep = lambda group: None, shapes.lift      # only the Ram is raised on its springs
    shapes.finish(f'{OUT}/{name}.glb', groups[name])
    shapes.lift = keep


def pics(name, *views):
    if '--picture' in sys.argv:
        for i, (eye, look) in enumerate(views):
            m.picture(f'{OUT}/{name}_{i}.png', eye=eye, look=look, size=(800, 512))


rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
mean = lambda a, b, t=.5: V(*a) + (V(*b) - V(*a)) * t


def rounded(lo, hi, r, mat, axis='y'):
    """A box with round corners around one axis."""
    a, b = {'x': (2, 1), 'y': (0, 2), 'z': (0, 1)}[axis]
    k = 'xyz'.index(axis)
    return prism(round_off([(lo[a], lo[b]), (hi[a], lo[b]), (hi[a], hi[b]), (lo[a], hi[b])], r), axis, lo[k], hi[k], mat)


def soft_box(lo, hi, r, mat):
    """A box with every edge rounded, as plastic housings have."""
    lo, hi = V(*lo), V(*hi)
    c, h = (lo + hi) / 2, (hi - lo) / 2
    o, n, rings = rounded(lo, hi, r, mat), 5, []
    bpy.data.objects.remove(o)
    for a in np.r_[np.linspace(-math.pi / 2, 0, n), np.linspace(0, math.pi / 2, n)]:
        d = r * (1 - math.cos(a))
        y = (lo[1] + r if a <= 0 and len(rings) < n else hi[1] - r) + r * math.sin(a)
        P = round_off(rect(c[0] - h[0] + d, c[0] + h[0] - d, c[2] - h[2] + d, c[2] + h[2] - d), max(r, .02))
        rings.append([(x, y, z) for x, z in P])
    return loft('tool', rings, mat)


def disc(p, axis, profile, mat, sides=40):
    """Turned around a line: profile of (along the line, radius), starting and ending at any radius."""
    p, d = V(*p), V(*axis) / np.linalg.norm(V(*axis))
    return tube('tool', [p + d * a for a, _ in profile], [max(r, .004) for _, r in profile], mat, sides=sides, bend=False)


def pulley(p, r, w, mat, ribs=5, hub=.3, deep=0):
    """A ribbed pulley whose middle is at p, turning around z. `deep`: its front is a flat plate this far behind the rim, for the bolts."""
    x, y, z = p
    pro = [(-w / 2, hub), (-w / 2, r * .98), (-w / 2 + .03, r)]
    for i in range(ribs):
        a = -w / 2 + .06 + (w - .12) * i / ribs
        b = (w - .12) / ribs
        pro += [(a, r), (a + b * .5, r - .05), (a + b, r)]
    pro += [(w / 2 - .03, r), (w / 2, r * .98), (w / 2 - .02, r * .82), (w / 2 - .14, r * .78)]
    pro += [(w / 2 - deep, r * .74), (w / 2 - deep, .01)] if deep else [(w / 2 - .14, hub * 1.3), (w / 2, hub * 1.1), (w / 2, .01)]
    pro = [q for i, q in enumerate(pro) if not i or abs(q[0] - pro[i - 1][0]) + abs(q[1] - pro[i - 1][1]) > 1e-3]
    n = 40
    rings = [[(x + q * math.cos(2 * math.pi * k / n), y + q * math.sin(2 * math.pi * k / n), z + a) for k in range(n)] for a, q in pro]
    return loft('tool', rings, mat)


def belt(points, z, w, mat=rubber, t=.05):
    """A belt around pulleys: points are (x, y, r, side), side 1 if the pulley is inside the loop, -1 if it pushes from the outside."""
    path, n = [], len(points)
    tang = []
    for i in range(n):
        (x0, y0, r0, s0), (x1, y1, r1, s1) = points[i], points[(i + 1) % n]
        d = math.hypot(x1 - x0, y1 - y0)
        a = math.atan2(y1 - y0, x1 - x0)
        b = math.asin(max(-1, min(1, (s0 * (r0 + t / 2) - s1 * (r1 + t / 2)) / d)))
        k = a + b - math.pi / 2                              # the loop runs counterclockwise, seen from the front
        tang.append((k, k))
    for i in range(n):
        x, y, r, s = points[i]
        k_in, k_out = tang[i - 1][1], tang[i][0]
        q0, q1 = k_in + (0 if s > 0 else math.pi), k_out + (0 if s > 0 else math.pi)
        turn = (q1 - q0) % (2 * math.pi) if s > 0 else -((q0 - q1) % (2 * math.pi))
        for q in np.linspace(q0, q0 + turn, 16):
            path.append((x + (r + t / 2) * math.cos(q), y + (r + t / 2) * math.sin(q)))
    P = [np.array(p) for p in path]
    rings = []
    for i, p in enumerate(P):
        d = P[(i + 1) % len(P)] - P[i - 1]
        e = np.array([d[1], -d[0]]) / np.linalg.norm(d) * t / 2
        rings.append([(*(p + e), z - w / 2), (*(p + e), z + w / 2), (*(p - e), z + w / 2), (*(p - e), z - w / 2)])
    V_, F, k = [at(*q) for r in rings for q in r], [], len(rings)
    for i in range(k):
        for j in range(4):
            F.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % k * 4 + (j + 1) % 4, (i + 1) % k * 4 + j))
    return m.add('tool', V_, F, mat)


def flange(p, out, up, pts, r, t, mat, holes=(), bore=0):
    """A plate that stands on a point, `t` thick the way of `out`: the hull of round ends at pts, each (across, up)."""
    p, d = V(*p), V(*out) / np.linalg.norm(V(*out))
    u = V(*up) - d * (V(*up) @ d)
    u = u / np.linalg.norm(u)
    a = np.cross(u, d)
    dots = [(x + r * math.cos(q), y + r * math.sin(q)) for x, y in pts for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    dots = sorted(set((round(x, 5), round(y, 5)) for x, y in dots))
    half = lambda P: [q for q in P]

    def chain(P):
        h = []
        for q in P:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    hull = chain(half(dots)) + chain(half(dots[::-1]))
    o = loft('tool', [[tuple(p + d * k + a * x + u * y) for x, y in hull] for k in (0, t)], mat)
    for x, y, q in [(*h, .07) for h in holes] + ([(0, 0, bore)] if bore else []):
        c = p + a * x + u * y
        cut(o, rod(c - d * .5, c + d * (t + .5), q, mat, 20), first='MANIFOLD')
    return o


def spot(p, out, up, x, y):
    """A point of such a plate."""
    p, d = V(*p), V(*out) / np.linalg.norm(V(*out))
    u = V(*up) - d * (V(*up) @ d)
    u = u / np.linalg.norm(u)
    return p + np.cross(u, d) * x + u * y


def hose(path, r, mat=rubber, ends=True, sides=18):
    """A hose with a spring clamp at each end."""
    P = [V(*p) for p in path]
    o = [tube('tool', P, r, mat, sides=sides)]
    if ends:
        for a, b in ((P[0], P[1]), (P[-1], P[-2])):
            d = (b - a) / np.linalg.norm(b - a)
            o.append(clamp(a + d * .18, d, r + .03))
    return o


# ---- the engine: the crank at x = 0, y = CRANK. A bank leans 30 degrees to its side
CRANK = 6.3
PAN = 4.572                                                  # the oil pan is 18 in long: from the back of the front cover at z = 0 to the transmission
RAIL = CRANK - .755                                          # where the pan sits on the block: its skirt reaches well below the crank
STARTER = V(-2.14, CRANK - .48, .27 - PAN)                   # on the front of the bell
CYL = (-.55, -1.6, -2.65)                                    # the middle of each cylinder, front to rear


def bank(s, h, n, z):
    """A point of a bank. s: 1 left, -1 right. h: along the cylinder from the crank. n: away from the valley, square to that."""
    return V(s * (h * .5 + n * .8660254), CRANK + h * .8660254 - n * .5, z)


def bank_dir(s, h, n, z=0):
    return V(s * (h * .5 + n * .8660254), h * .8660254 - n * .5, z)


LEAN = math.radians(6)


def lean(*p):
    """A point of the cooling pack, drawn upright, where it is in the truck: the pack leans forward around its top rail."""
    a, b = p[1] - 10.95, p[2] - 5.5
    return V(p[0], 10.95 + a * math.cos(LEAN) - b * math.sin(LEAN), 5.5 + b * math.cos(LEAN) + a * math.sin(LEAN))


CAB = [(12.4, -1.9, -28.95, 9.72), (13.2, -3.1, -28.9, 9.5), (14.4, -5.05, -28.75, 9.1), (16, -7.75, -28.4, 8.55), (17.3, -10.0, -28.0, 8.05), (18.1, -11.5, -27.65, 7.72), (18.7, -13.1, -27.1, 7.25), (19.1, -15, -26.1, 6.4), (19.35, -17.2, -24.4, 4.9), (19.44, -19.3, -22.3, 2.6)]      # height, z of the front and the rear, half the width


def cab_ring(y, zf, zr, w, g=0, n=128):
    """The outline of the cab at one height, starting at the front and going around by the left."""
    zf, zr, w, r = zf + g, zr - g, w + g, []
    mid, half = (zf + zr) / 2, (zf - zr) / 2
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        k = 10 if c > 0 else 12
        q = (abs(c) ** k + abs(s) ** k) ** (-1 / k)
        x, zz = w * q * s, half * q * c
        if c > 0:
            zz -= (abs(x) / w) ** 2.4 * 1.0 * zz / half
        r.append((x, y + g, mid + zz))
    return r


def cab(name='cab', g=0, mat=paint):
    """Everything above the belt line, as level rings."""
    return loft(name, [cab_ring(*row, g) for row in CAB], mat)


# the sheet metal behind the door trim, as (z, y): the big opening and the middle of the speaker
DOOR_OPEN = {'front': [(-9.9, 9.9), (-10.0, 10.9), (-11.3, 10.9), (-13.0, 10.6), (-15.5, 9.6), (-15.8, 7.6), (-15.1, 6.8), (-11.6, 6.6), (-9.9, 8.2)],
             'rear': [(-21.3, 9.9), (-22.3, 10.7), (-25.0, 10.9), (-25.3, 9.6), (-26.1, 9.2), (-26.2, 7.6), (-25.5, 6.8), (-22.2, 6.6), (-21.3, 8.0)]}
SPEAKER = {'front': (-8.0, 8.5), 'rear': (-19.4, 8.6)}
DOOR_END = {'front': -16.94, 'rear': -27.54}


def ribbon(path, w, t, mat, side=(0, 0, 1)):
    """A flat strap along a path, its width along `side`."""
    P, s = [V(*p) for p in path], V(*side) / np.linalg.norm(V(*side))
    rings = []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        n = np.cross(d, s)
        n /= np.linalg.norm(n)
        rings.append([tuple(p + s * a * w / 2 + n * b * t / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return loft('tool', rings, mat)


def hoop(p, axis, profile, mat, sides=44):
    """A ring open in the middle: its section as a closed outline of (along the line, radius)."""
    p, d = V(*p), V(*axis) / np.linalg.norm(V(*axis))
    u = np.cross(d, V(1, 0, 0) if abs(d[0]) < .8 else V(0, 1, 0))
    u /= np.linalg.norm(u)
    w, n = np.cross(d, u), len(profile)
    vs = [at(*(p + d * a + (u * math.cos(q) + w * math.sin(q)) * r)) for q in np.linspace(0, 2 * math.pi, sides, endpoint=False) for a, r in profile]
    return m.add('tool', vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) % sides * n + (k + 1) % n, (i + 1) % sides * n + k) for i in range(sides) for k in range(n)], mat)


def turned(p, axis, profile, mat, sides=40):
    """As `disc`, but the profile may go back and straight in or out, as rings and bowls do."""
    p, d = V(*p), V(*axis) / np.linalg.norm(V(*axis))
    u = np.cross(d, V(1, 0, 0) if abs(d[0]) < .8 else V(0, 1, 0))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    return loft('tool', [[tuple(p + d * a + (u * math.cos(q) + w * math.sin(q)) * max(r, .004)) for q in np.linspace(0, 2 * math.pi, sides, endpoint=False)] for a, r in profile], mat)


def bevel(apex, axis, gamma, heel, face, n, add, ded, mat, spiral=0, turn=0, back=.06, bore=.004):
    """A bevel gear on a pitch cone with its tip at `apex`, opening `gamma` degrees from `axis`: n teeth from `heel - face` to `heel` along the cone, `add` above it and `ded` below.
    The teeth curve `spiral` degrees around the axis from toe to heel, as in a spiral bevel or hypoid gear; the body goes `back` behind the heel and in to `bore`."""
    p, d = V(*apex), V(*axis) / np.linalg.norm(V(*axis))
    u = np.cross(d, V(1, 0, 0) if abs(d[0]) < .8 else V(0, 1, 0))
    u /= np.linalg.norm(u)
    w, g = np.cross(d, u), math.radians(gamma)
    cone = lambda rho, h: (rho * math.cos(g) - h * math.sin(g), rho * math.sin(g) + h * math.cos(g))      # (along the axis, out from it) of a point h off the pitch cone

    def at_(rho, h, phi, s):
        a, r = cone(rho, h)
        return p + d * a + (u * math.cos(phi) + w * math.sin(phi)) * r + (-u * math.sin(phi) + w * math.cos(phi)) * s

    teeth = []
    for i in range(n):
        rings = []
        for k in (0, .5, 1):
            rho = heel - face * (1 - k)
            phi, pitch = 2 * math.pi * i / n + math.radians(turn + spiral * k ** 1.2), 2 * math.pi * rho * math.sin(g) / n
            rings.append([at_(rho, -ded, phi, -pitch * .3), at_(rho, -ded, phi, pitch * .3), at_(rho, add, phi, pitch * .13), at_(rho, add, phi, -pitch * .13)])
        teeth.append(loft('tool', rings, mat))
    toe, hl = cone(heel - face, -ded * .8), cone(heel, -ded * .8)
    rear = (hl[0] + back * math.sin(g), hl[1] - back * math.cos(g))
    return [*teeth, hoop(p, d, [toe, hl, rear, (rear[0], bore), (toe[0], bore)], mat, sides=max(36, n * 3))]


def obox(c, u, v, hu, hv, hw, mat):
    """A box at c, turned so that its sides are along u and v: half sizes along u, v and the third way."""
    c, u = V(*c), V(*u) / np.linalg.norm(V(*u))
    v = V(*v) - u * np.dot(V(*v), u)
    v /= np.linalg.norm(v)
    w = np.cross(u, v)
    q = lambda a, b, e: tuple(c + u * a * hu + v * b * hv + w * e * hw)
    return loft('tool', [[q(a, b, e) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e in (-1, 1)], mat)
