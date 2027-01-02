"""The opening of the liftgate of the 2014 Prius Two: its edge, the channel below it, and the points where the hinges and the gas struts sit. gate.py builds them, and seats.py keeps the headliner clear of them."""
from types import SimpleNamespace
import numpy as np
from skin import curve, field

EDGE = curve((0, 24.95), (2.5, 24.88), (4.4, 24.72), (5.5, 24.6))                  # the front edge of the liftgate, as in build.py: how far back it is
SIDE = curve((24, 5.5), (26.5, 5.62), (29, 5.68), (32, 5.7), (33, 5.68), (45, 5.68))     # its side edges, along the surface from the front


def _trace(x=5.3, d=.3):
    """A line below the skin, from the roof over the edge of the spoiler down to the bumper: y and z."""
    c, out = np.array((9.6, -29.2)), []
    for t in np.radians(np.linspace(-62, 124, 373)):
        r = np.linspace(7, 1, 1201)
        p = c + r[:, None] * (np.cos(t), -np.sin(t))
        out.append(p[np.argmax(field(np.full(len(r), x), p[:, 0], p[:, 1]) + d < 0)])
    return np.array(out)


_line = _trace()
_way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_line, axis=0), axis=1))])
_way += 24 - np.interp(24, -_line[:, 1], _way)                                     # how far along that line, 24 where z is -24
along = lambda z: float(np.interp(-z, -_line[:240, 1], _way[:240]))                  # the same for a place on the roof
LAST = float(_way[np.argmax((_line[:, 0] < 7.42) & (_line[:, 1] < -30))])            # where the channel ends, beside the sill


def inward(x, s, d):
    """The point `s` along the line that lies `d` below the skin: y and z. On the roof it is looked for from above, at the rear from behind."""
    t = np.pi / 2 * float(np.interp(s, (30.5, 34.5), (0, 1)))
    base, way = np.array([np.interp(s, _way, _line[:, i]) for i in (0, 1)]), np.array((np.cos(t), -np.sin(t)))
    r = np.linspace(1.6, -2, 1441)
    p = base + r[:, None] * way
    v = field(np.full(len(r), abs(x), float), p[:, 0], p[:, 1]) + d
    k = max(1, int(np.argmax(v < 0)))
    return p[k - 1] + (p[k] - p[k - 1]) * v[k - 1] / (v[k - 1] - v[k])


DEEP = curve((24, .62), (25, .62), (25.6, .53), (27.3, .53), (27.65, .8), (28.6, .8), (30.5, .68), (32.2, .74), (33.4, .8), (34.4, .68), (36, .5), (37.4, .42), (45, .42))
WIDE = curve((24, .62), (31.2, .62), (32.8, .2), (45, .16))
FLANGE = curve((24, .47), (25.2, .45), (26.5, .43), (31.4, .5), (32.6, .62), (33.4, .66), (34.4, .56), (36, .41), (37.4, .34), (45, .34))
_lo = [(x, along(-float(EDGE(x)))) for x in np.linspace(0, 5.15, 24)]
_corner = [(5.5 - .35 * (1 - np.sin(a)), 24.97 - .35 * np.cos(a)) for a in np.radians(np.linspace(10, 88, 9))]
_half = _lo + _corner + [(float(SIDE(s)), s) for s in np.linspace(25.1, LAST, 84)]
_half = np.array(_half)


def _row(x, s, n):
    return SimpleNamespace(x=x, s=s, n=n, deep=float(DEEP(s)), wide=float(WIDE(s)), flange=float(FLANGE(s)), shift=(0, 0, 0))


def _mirror(p):
    q = _row(-p.x, p.s, (-p.n[0], p.n[1]))
    q.shift = (-p.shift[0], *p.shift[1:])
    return q


def rows():
    """Places along the edge, from the sill on the left over the roof to the sill on the right. `n`: the way in, in x and along the surface."""
    t = np.gradient(_half, axis=0)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    left = [_row(x, s, tuple(q)) for (x, s), q in zip(_half, n)]
    left[0].n = (0, 1)
    rim_at = np.array([place(p, p.wide, p.flange) for p in left])                  # the seal runs in one smooth curve, whatever the skin above it does
    from scipy.ndimage import gaussian_filter1d
    calm = gaussian_filter1d(rim_at, 6, axis=0, mode='nearest')
    for p, a, b in zip(left, rim_at, calm):
        p.shift = tuple((b - a) * np.clip((p.s - 27) / 2, 0, 1))
    return left[::-1] + [_mirror(p) for p in left[1:]]


def place(p, inset, depth):
    """The point `inset` in from the edge and `depth` below the skin."""
    x, s = p.x + p.n[0] * inset, p.s + p.n[1] * inset
    if inset > 0:                                                                  # past the middle of the front corner it would cross over itself
        x = np.copysign(min(abs(x), float(SIDE(s)) - inset), x)
        s = max(s, along(-float(EDGE(abs(x)))) + inset)
    y, z = inward(x, s, depth)
    k = float(np.clip(inset / p.wide, 0, 1))
    return (x + p.shift[0] * k, y + p.shift[1] * k, z + p.shift[2] * k)


def rim(x=None, z=None):
    """The place on the front edge at x, or on the left side edge at z."""
    p = _row(x, along(-float(EDGE(x))), (0, 1)) if z is None else _row(float(SIDE(-z)), along(z), (-1, 0))
    p.edge = z if x is None else -float(EDGE(x))
    p.floor = place(p, .3, p.deep)
    return p


HINGE_X = 3.37
DEG = 54                                                                            # how far it opens
AXIS = (float(inward(HINGE_X, along(-25.2), .14)[0]), -25.2)     # the line that the liftgate turns around: y and z
_ball = place(rim(None, -30.85), .13, .44)
STRUT = {'body': (5.47, 12.42, -27.6), 'gate': tuple(round(float(v), 3) for v in _ball)}      # the balls that the ends of the struts turn on

GUIDE = (5.43, -31.95)                                                               # the middle of the guide blocks on the liftgate: x and z


def lining(x, y, z):
    """How much lower than elsewhere the headliner runs, so that it passes below the channel."""
    ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    return ease((y - 11.1) / .5) * ease((6.6 - np.abs(x)) / .7) * ease((-23.7 - z) / .9) * (DEEP(np.interp(-z, -_line[:240, 1], _way[:240])) - .08)


_in = [(x, -float(EDGE(x)) - .6) for x in np.linspace(0, 4.6, 9)] + [(4.95, -25.33), (5.05, -25.7)] + [(float(SIDE(along(z)) - WIDE(along(z))) + .02, z) for z in np.linspace(-26.3, -32.4, 14)] + [(5.5, -37)]
LINING_EDGE = _in + [(-x, z) for x, z in _in[::-1] if x > 0]                               # the edge of the headliner there: x and z
