"""Pieces of the airbag system that more than one script builds: a yellow connector with its lead, a crash sensor, and the two airbags that are part of the dash, in the steering wheel and below the steering column. safety.py, dash.py, belts.py, electrics.py, and lamps.py import it.
Each piece is made around the origin, in the directions right, up, and out, and `put` brings it to its place."""
import math
import numpy as np
import model as m  # first: it brings bpy
from shapes import V, block, bolt, lathe, loft, outline, pipe, sculpt, smax, step

yellow, white = m.material('airbag_yellow', (.72, .46, .012), 0, .5), m.material('connector_white', (.72, .72, .68), 0, .5)
black, can = m.material('black_plastic', (.014, .014, .015), 0, .55), m.material('airbag_can', (.38, .385, .39), .75, .36)
zinc, sack = m.material('zinc', (.5, .49, .43), .8, .34), m.material('airbag_cloth', (.5, .5, .47), 0, .95)
label = m.material('airbag_label', (.78, .77, .7), 0, .6)


def put(objects, at, right=(1, 0, 0), up=(0, 1, 0)):
    """Turns pieces from right, up, and out into the directions of the car, and moves them to a point."""
    r, u = np.array(right, float), np.array(up, float)
    r /= np.linalg.norm(r)
    u -= r * (u @ r)
    u /= np.linalg.norm(u)
    turn = np.stack([r, u, np.cross(r, u)], 1)
    for o in objects:
        for v in o.data.vertices:
            v.co = m.at(*(turn @ (v.co.x, v.co.z, -v.co.y) + V(at)))
    return objects


def raised(points, lo, hi, mat, bevel=.02, angle=35):
    """A flat piece with this outline, from one height to another, with its upper edge taken off."""
    p = np.array(points, float)
    c = p.mean(0)
    far = np.linalg.norm(p - c, axis=1, keepdims=True)
    ring = lambda d, h: [(*q, h) for q in p - (p - c) / far * d]
    return loft('r', [ring(0, lo), ring(0, hi - bevel), ring(bevel * .35, hi - bevel * .3), ring(bevel, hi)], mat, angle)


def plug(wire=(), wide=.1, long=.24, lock=white):
    """A yellow connector that is pushed up into its socket, with the white lock on it and the leads that run out below."""
    out = [block((-wide, wide), (-long, 0), (-.075, .075), yellow, .02), block((-wide * .5, wide * .5), (-long * .85, -long * .25), (.07, .1), lock, .01), block((-wide * 1.15, wide * 1.15), (-long * .32, -long * .18), (-.085, .085), yellow, .012)]
    return out + ([pipe([(0, -long + .02, 0), *wire], .035, yellow, 10)] if len(wire) else [])


def sensor():
    """A crash sensor: a flat case with an ear for its bolt at the origin, four hollows, the socket, and the pin in its back that fits a hole of the body."""
    ear = [(.17 * math.cos(t), .17 * math.sin(t)) for t in np.radians(np.linspace(-10, 190, 15))]
    case = [*ear, (-.2, -.16), (-.2, -.43), (-.15, -.47), (.15, -.47), (.2, -.43), (.2, -.16)]
    out = [raised(case, 0, .17, black, .03), block((-.13, .13), (-.6, -.45), (.02, .17), black, .02), lathe((0, 0, .16), (0, 0, 1), [(0, .11), (.018, .11), (.02, .1)], can, 24), pipe([(.12, -.3, .02), (.12, -.3, -.07)], .022, black, 10)]
    return out + [raised([(x + .026 * math.cos(t), -.27 + .07 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .165, .178, can, .004) for x in (-.12, -.04, .04, .12)]


def inflator(r, h, studs=4):
    """The round gas generator below an airbag: its flange with the nuts, the drum, and the two sockets, one for each stage."""
    out = [lathe((0, 0, 0), (0, 0, -1), [(0, r * .98), (.02, r * 1.02), (.035, r), (.036, r * .8), (h * .7, r * .78), (h * .92, r * .7), (h, r * .5)], can, 48)]
    for k in range(studs):
        t = math.pi / 4 + k * 2 * math.pi / studs
        out.append(bolt((r * .9 * math.cos(t), r * .9 * math.sin(t), -.035), .055, zinc, (0, 0, -1)))
    return out + [block((s * .13 - .085, s * .13 + .085), (-.09, .09), (-h - .07, -h + .03), mat, .02) for s, mat in ((1, yellow), (-1, black))]


def driver(spot):
    """What is behind the cover of the steering wheel's airbag: the folded bag, the plate with its two catches, and the gas generator. `spot` leads from the wheel's directions into the car."""
    turn = lambda objects: put(objects, spot(0, 0, 0), np.array(spot(1, 0, 0)) - spot(0, 0, 0), np.array(spot(0, 1, 0)) - spot(0, 0, 0))
    plate = [(-.6, .52), (.6, .52), (.62, .1), (.44, -.78), (-.44, -.78), (-.62, .1)]
    bag = sculpt('v', lambda a, b, h: smax(outline([(-.52, .44), (.52, .44), (.52, .1), (.36, -.68), (-.36, -.68), (-.52, .1)], 2)(a, b), np.abs(h + .2) - .11 + .012 * np.cos(a * 38), .08), (-.56, .56), (-.72, .48), (-.34, -.06), sack, .035, .3)
    pins = [pipe([(s * .6, .06, -.32), (s * .7, .06, -.34), (s * .7, .06, -.5)], .03, zinc, 10) for s in (1, -1)]
    return turn([bag, raised(plate, -.345, -.31, can, .01), *put(inflator(.36, .15), (0, -.05, -.345)), *pins])


def hub(spot):
    """The middle of the steering wheel, which shows when its airbag is off: the metal plate between the spokes, and the nut on the shaft."""
    turn = lambda objects: put(objects, spot(0, 0, 0), np.array(spot(1, 0, 0)) - spot(0, 0, 0), np.array(spot(0, 1, 0)) - spot(0, 0, 0))
    arms = [block((s * .68 - .28, s * .68 + .28), (-.1, .22), (-.56, -.49), can, .02) for s in (1, -1)] + [block((s * .92 - .05, s * .92 + .05), (-.1, .22), (-.53, -.1), can, .02) for s in (1, -1)]
    return turn([lathe((0, 0, -.7), (0, 0, 1), [(0, .4), (.02, .46), (.2, .46), (.205, .43), (.05, .42), (.045, .22), (.05, .2), (.11, .19)], can, 40), *arms])


def knee(front, shaft):
    """The module behind the lid of the knee airbag: a flat metal case, its gas generator across the car, and four brackets. `front` is the surface of the lid, `shaft` two points of the steering shaft above it."""
    a, b = V(shaft[0], float), V(shaft[1], float)
    d = (b - a) / np.linalg.norm(b - a)

    def off_shaft(x, y, z):
        q = [x - a[0], y - a[1], z - a[2]]
        t = sum(u * v for u, v in zip(q, d))
        return np.sqrt(sum((u - t * v) ** 2 for u, v in zip(q, d)))

    def case(x, y, z):
        deep = (z - front(x, y)) * .8
        o = smax(smax(np.abs(x - 3.62) - 1.08, np.abs(y - 6.99) - .17, .05), np.abs(deep - .245) - .115, .04)
        return smax(o, .23 - off_shaft(x, y, z), .03)
    out = [sculpt('v', case, (2.5, 4.75), (6.76, 7.22), (-7.1, -6.1), can, .03, .25)]
    at = lambda x, y, k: (x, y, float(front(x, y)) + k)
    out.append(pipe([at(2.62, 6.92, .47), at(2.66, 6.92, .47), at(4.3, 6.92, .47), at(4.36, 6.92, .47)], [.05, .075, .075, .05], can, 20))
    out += [block((4.36, 4.6), (6.85, 6.99), (at(4.4, 6.92, .47)[2] - .07, at(4.4, 6.92, .47)[2] + .07), yellow, .02)]
    for x, y0, y1 in ((2.74, 6.9, 8.34), (4.72, 6.9, 8.34), (2.42, 6.42, 6.9), (4.76, 6.42, 6.9)):
        rows = [[(x + s * .1, y, float(front(x, y)) + k + .15 * step(y, 7.6, 8.1)) for s, k in ((-1, .15), (1, .15), (1, .18), (-1, .18))] for y in np.linspace(y0, y1, 6)]
        out.append(loft('b', rows, can))
    return out


def knee_bolts(front):
    """Its four bolts: two beside the steering column, and one at each lower corner."""
    return [bolt((x, y, float(front(x, y)) + k), .085, zinc, (0, .25, -1)) for x, y, k in ((2.74, 8.25, .295), (4.72, 8.25, .295), (2.42, 6.5, .145), (4.76, 6.5, .145))]
