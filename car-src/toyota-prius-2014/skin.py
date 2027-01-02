"""The skin of the 2014 Prius Two as one smooth solid: published sizes, the curves, and `field` that puts them together. seats.py and dash.py keep inside it, and most other parts at the edge of the car follow it. build.py cuts the body from `skin`, which is the same with what is pressed into it.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import numpy as np
from scipy.interpolate import PchipInterpolator

# ---- published sizes
LENGTH, WIDTH, HEIGHT, BASE = 44.81, 17.45, 14.91, 27
TRACK_F, TRACK_R = 15.24, 15.19
TIRE_W, TIRE_R, RIM_R = 1.95, 1.905 + 1.95 * .65, 1.905                             # 195/65R15
HUB = TIRE_R * .97
FRONT, REAR = 9.25, 9.25 - LENGTH
WHEELS = [(0, TRACK_F / 2), (-BASE, TRACK_R / 2)]
ARCH = HUB + .5 + .06                                                              # radius of the wheel openings


def curve(*points):
    a = np.array(sorted(points), float)
    f = PchipInterpolator(a[:, 0], a[:, 1])
    return lambda v: f(np.clip(v, a[0, 0], a[-1, 0]))


# ---- the shape
HOOD = curve((-36, 10.31), (-33, 10.34), (-29, 10.22), (-26, 10.11), (-23, 9.94), (-20, 9.75), (-15, 9.51), (-10, 9.33), (-6, 9.39), (-3, 10.12), (-1, 10.42), (0, 10.29), (2, 9.87), (4, 9.25), (6, 8.61), (7.6, 7.99), (8.6, 7.34), (9.3, 6.64))
CROWN = curve((-36, .4), (-10, .09), (-6, .07), (-2, .13), (0, .37), (2, .73), (4, .96), (6, .85), (9, .41))
TOP = curve((-36, 11.67), (-34.4, 11.78), (-32, 12.3), (-29, 13.14), (-26, 13.95), (-23, 14.44), (-20, 14.72), (-17, 14.84), (-15, 14.76), (-13, 14.53), (-11, 14.17), (-9.3, 13.76), (-8, 13.25), (-6, 12.43), (-3, 11.23), (-.5, 10.33), (0, 10.1), (2, 9.2))
ARC = curve((-36, .31), (-32, .22), (-26, .27), (-18, .02))                           # how far the roof drops toward its sides
RAMP = curve((-36, .08), (-14, -.09), (-9, .33), (-3, .64), (0, .76))                      # how much the windshield is bent, along the car
NOSE_PLAN = curve((0, 9.28), (2.5, 9.15), (4.5, 8.62), (6, 7.83), (7, 7.2), (7.7, 6.75), (8.3, 6.03), (8.75, 3.88))
TAIL_PLAN = curve((0, -35.56), (3, -35.46), (5, -34.87), (6.5, -34.28), (7.4, -34), (8.1, -34.03), (8.75, -33.94))
NOSE = curve((1, -.58), (1.6, -.08), (2.2, .08), (3.4, .06), (4.6, -.01), (5.5, -.44), (6.2, -.76), (6.8, -1.07), (7.4, -1.35), (9, -3.22))
TAIL = curve((1.6, 1.3), (2.4, .7), (3.2, .23), (4.2, -.03), (5.2, -.06), (5.8, -.05), (6.1, -.01), (6.35, .13), (6.9, .5), (7.3, .8), (7.8, 1.1), (8.6, 1.45), (9.6, 1.62), (11.2, 1.56), (11.75, 1.5), (13, 1.45))
PLAN = curve((-35.6, 1), (-33.5, 1.02), (-32, 1.04), (-30, .86), (-27, .4), (-22, .05), (-16, 0), (-10, 0), (-4, .08), (0, .12), (2, .1), (5, .35), (8, .5))      # how far the sides come in along the car
SHOULDER = curve((6, 7.1), (4, 7.3), (2, 7.5), (0, 7.72), (-2.5, 8.0), (-4.2, 8.2), (-15, 9.35), (-22, 9.87), (-25.5, 10.2), (-31, 10.6), (-36, 10.8))        # height of the crease along the side
SIDE = curve((1.6, -.65), (2.1, -.28), (2.7, -.19), (3.6, -.14), (5, 0), (6.6, -.01), (7.6, -.08), (8.1, -.16), (8.4, -.29), (8.7, -.45), (9.2, -.8), (10, -1.34), (11, -2.06), (12, -2.88))      # at the front door, where the crease is at 8.2
CABIN = curve((8.5, 8.25), (9.5, 7.98), (10.3, 7.72), (11.5, 7.26), (12.5, 6.79), (13.3, 6.39), (14, 6.12), (15, 5.87))
TAPER = curve((-36, .84), (-34, .84), (-30, .92), (-25, .97), (-19, 1), (-12, .99), (-7, .99), (-3, .97), (0, .94))
FLOOR = curve((9.5, 2.15), (8.3, 2.1), (7, 1.82), (5, 1.75), (-24, 1.85), (-30.6, 2.2), (-32, 2.55), (-33.5, 2.9), (-36, 3.3))


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k / 4


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def windows(y, z):
    """How far out the side windows and the pillars are."""
    return CABIN(y) * TAPER(z)


def field(x, y, z):
    """Below 0 inside the car, about the distance to its skin near it."""
    x = np.abs(x)
    far = [(np.hypot(y - HUB, z - c) - ARCH - .12, bulge) for (c, _), bulge in zip(WHEELS, (.1, .5))]      # the fenders bulge around the wheels
    flare = sum(b * np.exp(-(r / np.where(r > 0, .3 + b * 1.6, .3)) ** 2) for r, b in far)
    half = (WIDTH / 2 - .07 + SIDE(y + (8.2 - SHOULDER(z)) * ease((y - 3.5) / 4)) + flare - PLAN(z))
    side = smax(x - half, x - WIDTH / 2 - .02, .2)
    nose = (z - NOSE_PLAN(x) - NOSE(y)) * .85
    tail = (TAIL_PLAN(x) + TAIL(y) - z) * .9
    deck = (y - HOOD(z + .18 * (NOSE_PLAN(0) - NOSE_PLAN(np.minimum(x, 8.2))) * np.clip((z + 2) / 8, 0, 1)) + CROWN(z) * (x / 7.6) ** 2.6) * .95
    low = smax(smax(smax(side, deck, .9), nose, .8), tail, .3)
    bent = z + 1.0 * (x / 7) ** 2.2 * RAMP(z)
    roof = (y - TOP(bent) + ARC(z) * (x / 6) ** 2.4) * .9
    wall = (x - windows(y, z)) * .92
    cab = smax(smax(roof, wall, .8), smax(8.5 - y, z - 1, .1), .35)
    cab = smax(cab, tail, .55)
    soft = .35 + .85 * np.clip((-20 - z) / 6, 0, 1)                                 # behind the doors the cabin flows into the sides
    h = np.maximum(soft - np.abs(low - cab), 0) / soft
    core = np.maximum.reduce(np.broadcast_arrays(side, wall, tail, np.abs(y - 8.7) - 1.8, z + 1.))     # joins the two in the middle, so that inside the car the distance is to the skin
    return smax(np.minimum(np.minimum(low, cab) - h * h * soft / 4, core), FLOOR(z) - y, .5)


HANDLES = [(-13.72, 8.36), (-23.32, 9.2)]                                          # middle of the door handles: z, y
RAIL = curve((-9, 5.8), (-13, 5.6), (-17, 5.52), (-21, 5.5), (-24.7, 5.4))          # where the strips on the roof run
LEDGE = curve((5, 4.8), (5.6, 5.1), (6, 5.25), (7, 5.4), (8, 5.45))                 # upper and lower end of the hollows around the front lamps
FOOT = curve((5, 2.2), (5.6, 2.3), (6.4, 2.45), (7.2, 2.6), (8, 2.8))


def pressed(x, y, z):
    """How deep the skin is pressed in: the hollows of the front bumper and behind the door handles, the strips on the roof, the plate's place, the edges of the rear bumper."""
    x = np.abs(x)
    front = .27 * ease((LEDGE(x) + .1 - y) / .5) * ease((y - FOOT(x)) / .9) * ease((x - 4.9) / 1.4) * ease((z - 5.7) / .4)
    dish = sum(.31 * np.clip(1 - ((z - a) / 1.16) ** 2 - ((y - b) / .76) ** 2, 0, 1) ** 2 for a, b in HANDLES) * (x > 6)
    strip = .07 * ease((.17 - np.abs(x - RAIL(z))) / .05) * (y > 12.5) * (z < -9.45) * (z > -24.6)
    lower = ease((8.98 - y) / .2) * ease((y - 6.95) / .7) * ease((5.66 - x) / .05)     # the tailgate below its upper edge
    plate = ease((9 - y) / .4) * ease((1.3 + .16 * y - x + .35) / .4) * ease((y - 7) / .4)
    ridge = ease((4.24 - y) / .3) * ease((y - 3.3) / .3) * ease((7 - x) / 1.6)
    return front + dish + strip + (.08 * lower + .36 * plate - .13 * ridge) * (z < -31)


def skin(x, y, z):
    return field(x, y, z) + pressed(x, y, z)


def slope(p, e=.03):
    g = np.stack([skin(*(p + d).T) - skin(*(p - d).T) for d in np.eye(3) * e], 1) / (2 * e)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def first(t, f, step=16):
    """The first of the places t where f is below 0: a quick look at every 16th, then a close one just before the hit."""
    k = int(np.argmax(f(t[::step]) < 0)) * step
    near = t[max(0, k - step + 1):k + 1]
    return float(near[np.argmax(f(near) < 0)]) if k else float(t[np.argmax(f(t) < 0)])


def on_skin(x, y=None, z=None, way=1):
    """The missing coordinate of a point on the skin: from above, or along z forward (way 1) or rearward (-1)."""
    if z is not None:
        return first(np.linspace(20, 0, 8001), lambda t: skin(np.full_like(t, x), t, np.full_like(t, z)))
    return first(np.linspace(12, -10, 4401) if way > 0 else np.linspace(-38, -20, 3601), lambda t: skin(np.full_like(t, x), np.full_like(t, y), t))


def headlight_bulbs():
    """Where the bulbs of the left headlight sit: name, the front of the socket, and the way the bulb looks. The two beams go in from the rear, at the end of a barrel, the side marker beside the low beam, and the parking light from below."""
    look = np.array((.25, .05, 1))
    at = lambda x, y, deep: np.array((x, y, on_skin(x, y) - deep))
    return [('low_beam_bulb', at(6.91, 7.42, .5) - look * 1.5, look), ('high_beam_bulb', at(5.74, 7.2, .42) - look * 1.01, look),
            ('parking_bulb', np.array((6.02, 7.86, 4.72)), np.array((0, .95, .31))), ('side_marker_bulb', np.array((7.25, 7.52, 3.62)), look)]


# ---- the cowl between the hood's seal and the windshield: z of the seal, of the hood's rear edge, and of the cowl's upper strip
side_line = lambda *p: (lambda x: float(np.interp(abs(x), *zip(*p))))
COWL_SEAL = [(-5.77, .33), (-4.4, .8), (-2.94, 1.15), (-.84, 1.35), (1.1, 1.36), (2.64, 1.13), (4.3, .77), (5.71, .42)]
cowl_seal = lambda x: float(np.interp(x, *zip(*COWL_SEAL)))
hood_rear = side_line((0, .54), (2, .45), (3.67, .22), (5.4, -.2), (6.83, -.84))
cowl_strip = side_line((0, .12), (2, .05), (3.6, -.16), (5.4, -.56), (6.6, -.98), (6.9, -1.12))


def cowl_line(x):
    """The cowl from rear to front at x: z, y."""
    e, h, r = cowl_seal(x), hood_rear(x), cowl_strip(x)
    s = on_skin(abs(x), z=r)
    return [(r - .14, s - .24), (r - .061, s - .24), (r - .06, s + .015), (r + .03, s - .015), (h, on_skin(abs(x), z=h) - .5), (e - .32, 9.22), (e - .22, 9.2), (e - .1, 9.34), (e - .03, 9.34)]


cowl_top = lambda x, z: float(np.interp(z, *zip(*cowl_line(x))))
