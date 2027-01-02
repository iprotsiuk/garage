# /// script
# requires-python = "==3.13.*"
# dependencies = ["bpy>=5.2", "scikit-image", "numpy"]
# ///
"""Builds the brakes of the 2014 Prius Two with what carries them: discs, calipers, brackets, pads, dust shields, front knuckles, the front struts with their springs, and the parking brake cables. Run from the repo's folder:

    uv run car-src/toyota-prius-2014/brakes.py OUT_FOLDER

Then bake the shade of brakes.glb, compress it, and put it on the car, as README.md says. Diameters and thicknesses are published ones, the shapes are estimates.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground. Everything is built on the left and mirrored."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np
from shapes import bolt, curve, cut, join, lathe, loft, moved, pipe, sculpt, smax, smin

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
V = np.array

disc_mat, hat_mat, cast = m.material('brake_disc', (.42, .42, .43), .8, .3), m.material('disc_hat', (.1, .095, .09), .3, .6), m.material('caliper_cast', (.5, .5, .49), .35, .45)
zinc, iron, steel = m.material('bracket_zinc', (.42, .43, .43), .45, .42), m.material('knuckle_cast', (.3, .295, .29), .3, .55), m.material('steel', (.52, .52, .53), .5, .34)
green = m.material('pad_green', (.015, .13, .075), .1, .45)
lining, plate, clip = m.material('pad_lining', (.11, .1, .095), 0, .9), m.material('pad_plate', (.035, .05, .045), .1, .5), m.material('pad_clip', (.45, .38, .22), .6, .35)
rubber, black, cable = m.material('rubber', (.02, .02, .021), 0, .6), m.material('black', (.022, .022, .024), 0, .42), m.material('cable_gray', (.3, .3, .3), .1, .5)
rod_mat, mark_red, mark_yellow = m.material('shock_rod', (.62, .62, .63), .9, .18), m.material('spring_red', (.5, .05, .05), 0, .55), m.material('spring_mark', (.7, .5, .03), 0, .55)
HUB, MOUNT = 3.07, 7.72                                                            # height of the wheels' middle, and where the discs touch the hubs

# the two brakes: where along the car, the turn of the caliper from straight ahead, the disc's radius and thickness, the hat's radius and depth, the piston's radius, and the dust shield's radius and where it ends below and above the caliper
FRONT = dict(z=0, turn=15, r=1.275, thick=.25, hat=.74, deep=.228, piston=.31, back=green, shield=(1.46, 1.0, .9))
REAR = dict(z=-27, turn=153, r=1.295, thick=.09, hat=.9, deep=.24, piston=.23, back=plate, shield=(1.56, .72, .72))


def brake(name, z, turn, r, thick, hat, deep, piston, back, shield):
    c, s, outer = math.cos(math.radians(turn)), math.sin(math.radians(turn)), MOUNT - deep      # the disc's outer face
    inner, mid = outer - thick, outer - thick / 2
    up = -1 if c > 0 else 1                                                         # which way along the caliper is up
    at = lambda x, a, b: (x, HUB + a * s - b * c, z + a * c + b * s)                   # away from the hub, and along the caliper
    place = lambda p: np.stack(at(p[:, 0], p[:, 1], p[:, 2]), 1)
    ring = lambda profile, mat, n=96: loft('v', [[(x, HUB + q * math.sin(t), z + q * math.cos(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for x, q in profile], mat, 30, True)      # open in the middle
    vent = thick > .2
    faces = [(inner, inner + .075), (outer - .075, outer)] if vent else [(inner, outer)]
    parts = [ring([(a, hat - .05), (a, r - .01), (a + .01, r), (b - .01, r), (b, r - .01), (b, hat - .05)], disc_mat) for a, b in faces]
    if vent:
        for t in np.linspace(0, 2 * math.pi, 41)[:-1]:
            q = lambda u, v: (HUB + u * math.sin(t) + v * math.cos(t), z + u * math.cos(t) - v * math.sin(t))
            parts.append(loft('v', [[(x, *q(u, v)) for u, v in ((.8, -.018), (r - .03, -.018), (r - .03, .018), (.8, .018))] for x in (inner + .05, outer - .05)], hat_mat))
    middle = ring([(inner + .02, hat - .06), (MOUNT - .05, hat - .05), (MOUNT - .05, .3), (MOUNT, .3), (MOUNT, hat - .05), (MOUNT - .04, hat), (outer + .03, hat), (outer - .01, hat + .03), (inner + .02, hat + .03)], hat_mat)
    for t in [math.pi / 2 + 2 * math.pi * k / 5 for k in range(5)]:                 # the holes for the wheel studs
        cut(middle, lathe((MOUNT - .1, HUB + .5 * math.sin(t), z + .5 * math.cos(t)), (1, 0, 0), [(0, .001), (0, .078), (.2, .078), (.2, .001)], hat_mat, 14))
    parts.append(middle)
    parts += [lathe((MOUNT - .01, HUB + .5 * math.sin(t), z + .5 * math.cos(t)), (1, 0, 0), [(0, .045), (.014, .04), (.014, .001)], black, 14) for t in (math.radians(54), math.radians(198))]      # the threaded holes that help to take it off
    join(name + '_brake_disc', parts)

    # the caliper: the piston's housing inside, a bridge over the disc, and two fingers outside
    low, span = r + .065, .76 if vent else .68
    def caliper(x, a, b):
        far = np.hypot(a, b)
        w = .46 if vent else .38
        house = smax(np.hypot(a - 1.0, b) - piston - .09, np.abs(x - inner + .47) - .28, .08)
        web = smax(smax(np.abs(b) - w, np.abs(a - 1.18) - .34, .1), np.abs(x - inner + .3) - .11, .06)
        bridge = smax(smax(np.abs(far - low - .1) - .1, np.abs(b) - w, .08), np.abs(x - mid + .0) - .42 - thick / 2, .06)
        fingers = smax(smax(smax(far - low - .2, hat + .15 - a, .06), np.abs(b) - w, .08), np.abs(x - outer - .325) - .08, .06)
        fingers = smax(fingers, -(np.hypot((a - hat - .19) * .9, b) - .21), .05)
        along = np.clip(np.abs(b), 0, span - .06)                                  # two arms with round ends, for the bolts
        ears = smax(np.hypot(np.abs(b) - along, a - 1.06 - .1 * along / (span - .06)) - .115, np.abs(x - inner + .36) - .05, .04)
        return smin(smin(smin(house, web, .1), smin(bridge, fingers, .05), .06), ears, .06)

    bits = [sculpt('v', caliper, (inner - .8, outer + .42), (.55, 1.65), (-.9, .9), cast, .035, .5, place)]
    slots = [] if vent else [loft('v', [[at(inner - .116 + u, .97 + p * math.cos(t) - q * math.sin(t), p * math.sin(t) + q * math.cos(t)) for p, q in ((-piston + .07, -.022), (piston - .07, -.022), (piston - .07, .022), (-piston + .07, .022))] for u in (-.01, .004)], black) for t in np.linspace(0, math.pi, 5)[:-1]]      # the grooves that the tool turns the rear piston by
    join(name + '_caliper_piston', [lathe(at(inner - .16, .97, 0), (1, 0, 0), [(-.1, .001), (-.1, piston), (.045, piston)] + ([(.045, piston - .05), (.0, piston - .06), (.0, .001)] if vent else [(.045, .001)]), steel, 40)] + slots)
    bits += [lathe(at(inner - .2, .97, 0), (1, 0, 0), [(-.02, piston + .07), (.03, piston + .06), (.05, piston + .01), (.05, piston - .01)], rubber, 40)]
    top = V(at(inner - .5, 1.24, .3 * up))
    bits += [lathe(top, (0, .9, -.4 * c), [(-.1, .001), (-.1, .06), (.02, .06), (.03, .035), (.14, .035), (.15, .001)], steel, 12), lathe(top + (0, .1, -.05 * c), (0, .9, -.4 * c), [(-.02, .04), (.1, .045), (.1, .001)], rubber, 12)]
    if not vent:                                                                   # the lever that the parking brake cable pulls
        p = V(at(inner - .78, 1.0, 0))
        bits += [lathe(p, (1, 0, 0), [(-.06, .001), (-.06, .1), (.05, .12), (.05, .001)], steel, 24), pipe([p, p + (-.02, -.18, .22)], .05, steel, 10), pipe([p + (.1, -.1, .5), p + (.1, -.28, .46), p + (.18, -.28, .2)], .04, cast, 8)]
    join(name + '_caliper', bits)
    join(name + '_caliper_bolts', [bolt(at(inner - .42, 1.16, e * (span - .06)), .085, steel, (-1, 0, 0)) for e in (1, -1)])

    def bracket(x, a, b):
        far = np.hypot(a, b)
        lugs = smax(smax(np.abs(np.abs(b) - (.76 if vent else .71)) - (.13 if vent else .09), np.abs(a - (1.01 if vent else 1.12)) - (.28 if vent else .25), .06), np.maximum(inner - .3 - x, x - outer - .24), .05)
        bend = .22 * np.clip(np.abs(b) / span, 0, 1) ** 2                          # the bars reach out to the lugs. In front the outer one follows the rotor's middle instead
        bar = smax(smax(np.abs(a - hat - (.1 - .7 * bend if vent else .085 + bend)) - .055, np.abs(b) - span, .05), np.abs(x - outer - .215) - .045, .03)
        back = smax(smax(np.abs(a - .8 - bend) - .14, np.abs(b) - span, .05), np.abs(x - inner + .25) - .055, .04)
        slot = smax(far - r - .04, np.abs(x - mid) - thick / 2 - .035, .02)
        o = smin(smin(lugs, bar, .05), back, .05)
        return smax(o, -slot, .02)

    pins = [lathe(at(inner - .36, 1.16, e * (span - .06)), (1, 0, 0), [(0, .001), (0, .06), (.08, .06), (.085, .09), (.11, .07), (.135, .09), (.16, .07), (.185, .09), (.2, .09), (.2, .001)], rubber, 24) for e in (1, -1)]
    join(name + '_caliper_bracket', [sculpt('v', bracket, (inner - .32, outer + .28), (.3, 1.42), (-.92, .92), zinc, .022, .4, place)] + pins)
    pin = .64 if vent else .35                                                     # at the rear they end before the disc
    join(name + '_slide_pins', [lathe(at(inner - .39, 1.16, e * (span - .06)), (1, 0, 0), [(0, .001), (0, .1), (.05, .1), (.05, .05), (pin - .02, .05), (pin, .035), (pin, .001)], steel, 12) for e in (1, -1)])      # between the calipers and the bracket, in the rubber boots
    join(name + '_bracket_bolts', [bolt(at(inner - .3, .72, e * (span - .28)), .11, steel, (-1, 0, 0)) for e in (1, -1)])

    def block_(x0, x1, half, a0, a1, mat):
        line = [at(0, a1 * math.cos(t), a1 * math.sin(t)) for t in np.linspace(-half, half, 15)] + [at(0, a0 * math.cos(t), a0 * math.sin(t)) for t in np.linspace(half, -half, 15)]
        return loft('v', [[(x, y, w) for _, y, w in line] for x in (x0, x1)], mat, 30)

    pads = []
    for face, e in ((outer, 1), (inner, -1)):
        x = lambda d: face + e * d
        pads += [block_(x(.004), x(.1), .41, hat + .07, r - .01, lining), block_(x(.1), x(.155), .45, hat + .04, r + .02, back), block_(x(.155), x(.165), .33, hat + .1, r - .03, steel)]
        pads += [pipe([at(x(.13), 1.1, k * .5), at(x(.13), 1.1, k * (.572 if vent else .555))], .05, clip, 8) for k in (1, -1)]
    join(name + '_brake_pads', pads)
    if not vent:                                                                   # the two springs that push the rear pads apart
        join(name + '_pad_springs', [pipe([at(outer + .13, 1.2, e * .43), at(outer + .13, 1.325, e * .4), at(mid, 1.33, e * .1), at(inner - .13, 1.325, e * .4), at(inner - .13, 1.2, e * .43)], .014, steel, 6) for e in (1, -1)])
    clips = []
    for e in (1, -1):                                                              # the spring clips between the pads and the bracket
        for x in (outer + .13, inner - .13):
            clips.append(loft('v', [[at(x + u, a, e * b) for a, b in ((1.2, .578), (1.215, .582), (1.16, .6), (1.02, .6), (.97, .582), (.985, .578), (1.03, .588), (1.15, .588))] for u in (-.05, .05)], clip, 20))
    join(name + '_pad_clips', clips)

    # the dust shield behind the disc, open at the caliper
    wide, low_end, high_end = shield
    t = np.linspace(high_end, 2 * math.pi - low_end, 80) * up
    sheet = [[at(x, q * math.cos(a), q * math.sin(a)) for x, q in ((inner - .17, .36), (inner - .17, wide - .08), (inner - .06, wide - .06), (inner - .05, wide), (inner - .07, wide), (inner - .08, wide - .04), (inner - .15, wide - .06), (inner - .15, .36))] for a in t]
    join(name + '_dust_shield', [loft('v', sheet, black, 30)])
    return at, inner, up


studs = lambda z: [lathe((MOUNT - .05, HUB, z), (1, 0, 0), [(0, .001), (0, .29), (.1, .29), (.13, .26), (.13, .2), (.11, .18), (-.06 if z == 0 else .09, .18), (-.06 if z == 0 else .09, .001)], iron, 40)] + [lathe((MOUNT - .05, HUB + .5 * math.sin(a), z + .5 * math.cos(a)), (1, 0, 0), [(0, .001), (0, .058), (.27, .058), (.29, .045), (.29, .001)], steel, 12) for a in [math.pi / 2 + 2 * math.pi * k / 5 for k in range(5)]]
at, inner, up = brake('front', **FRONT)
# the knuckle with the wheel bearing, and the strut above it
parts = [lathe((6.0, HUB, 0), (1, 0, 0), [(-.12, .001), (-.12, .32), (.1, .32), (.2, .24), (.3, .24), (.35, .34), (.62, .42), (1.12, .42), (1.14, .3), (1.5, .3), (1.55, .64), (1.7, .64), (1.7, .001)], iron, 48)] + studs(0) + [lathe((MOUNT - .12, HUB, 0), (1, 0, 0), [(0, .001), (0, .165), (.02, .165), (.02, .135), (.13, .135), (.15, .12), (.15, .001)], steel, 6), lathe((MOUNT - .12, HUB, 0), (1, 0, 0), [(.1, .11), (.19, .11), (.2, .1), (.2, .085), (.28, .085), (.3, .07), (.3, .03), (.26, .025), (.26, .001)], steel, 32)]      # the nut on the end of the drive shaft
parts += [loft('v', [[(x + u, y, z + v) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))] for x, y, z, a, b in p], iron, 40) for p in (
    [(6.62, HUB + .2, -.05, .2, .32), (6.5, HUB + .8, -.08, .16, .24), (6.36, HUB + 1.4, -.1, .12, .2), (6.34, HUB + 1.75, -.1, .1, .2)],
    [(6.62, HUB - .2, 0, .2, .3), (6.5, HUB - .5, .02, .17, .22), (6.42, HUB - .68, .02, .15, .17)])]
parts += [pipe([(6.6, HUB + .1, -.3), (6.45, 3.1, -.75), (6.25, 3.05, -1.02)], [.17, .13, .11], iron, 14)] + [pipe([(6.65, HUB, .2), at(inner - .32, .57, k * .25)], [.17, .12], iron, 14) for k in (1, -1)]
join('front_knuckle', parts)
foot, top = V((6.18, HUB + .95, -.1)), V((5.95, 6.52, -.28))
rise = (top - foot) / np.linalg.norm(top - foot)
up_to = lambda y: foot + rise * (y - foot[1]) / rise[1]                             # the point of the strut's axis at a height
away = np.cross(rise, (0, 0, 1)) / np.linalg.norm(np.cross(rise, (0, 0, 1)))       # across the axis: outward, and to the front
ahead = np.cross(away, rise) * (1 if np.cross(away, rise)[2] > 0 else -1)
along = lambda y: (y - foot[1]) / rise[1]
SEAT, LEAN = 6.27, .15                                                             # the lower spring seat, which is lower in front
tilt = rise + ahead * LEAN
tilt /= np.linalg.norm(tilt)
plate_ = lathe(up_to(SEAT), tilt, [(-.1, .24), (-.1, .3), (-.03, .42), (-.03, .7), (.02, .765), (.08, .78), (.08, .755), (.04, .74), (0, .69), (0, .24), (-.1, .24)], black, 48)
e1 = np.cross(tilt, (1, 0, 0)) / np.linalg.norm(np.cross(tilt, (1, 0, 0)))
e2 = np.cross(tilt, e1)
for g in np.radians((20, 62, 104, 200, 290)):                                       # the drain holes of the seat
    c = up_to(SEAT) + (e1 * math.cos(g) + e2 * math.sin(g)) * .55
    cut(plate_, lathe(c - tilt * .2, tilt, [(0, .001), (0, .075), (.4, .075), (.4, .001)], black, 16))
join('front_strut', [lathe(foot, rise, [(0, .001), (0, .26), (.05, .28), (along(6.9) - .12, .28), (along(6.9) - .12, .3), (along(6.9), .3), (along(6.9) + .02, .27), (along(6.9) + .02, .001)], black, 32), lathe(foot, rise, [(along(6.9), .001), (along(6.9), .1), (along(8.12), .1), (along(8.13), .065), (along(8.33), .065), (along(8.33), .001)], rod_mat, 20), plate_] + [loft('v', [[(x, y, z) for x, z in ((6.1, e - .03), (6.45, e - .03), (6.45, e + .03), (6.1, e + .03))] for y in (HUB + 1.0, HUB + 1.85)], black) for e in (.13, -.33)] +
     [bolt((6.34, HUB + y, .17), .12, steel, (0, 0, 1)) for y in (1.2, 1.62)] + [loft('v', [[(x, y, z) for x, y in ((5.66, 4.78), (5.72, 4.78), (5.72, 5.02), (5.98, 5.02), (5.98, 5.08), (5.66, 5.08))] for z in (-.1, .7)], black)])
# what is above it, from the spring down to the seat and up to the body
join('front_spring_insulator_lower', [lathe(up_to(SEAT), tilt, [(.005, .45), (.005, .69), (.04, .735), (.06, .72), (.045, .66), (.045, .5), (.09, .45), (.005, .45)], rubber, 40)])
ROOF = 7.97                                                                        # the lower face of the upper insulator
folds = [(-(.14 + .085 * i), .31 if i % 2 else .375) for i in range(13)]
join('front_strut_boot', [lathe(up_to(ROOF), rise, [(.07, .32), (.07, .8), (.05, .82), (0, .8), (0, .5), (-.05, .46), (-.1, .36)] + folds + [(-1.24, .35), (-1.24, .32), (-1.2, .285), (-.1, .29), (.07, .32)], rubber, 32)])
join('front_strut_bumper', [lathe(up_to(ROOF), rise, [(.06, .11), (.06, .24), (-.1, .25), (-.16, .2), (-.24, .24), (-.32, .18), (-.4, .21), (-.48, .15), (-.6, .16), (-.64, .11), (.06, .11)], rubber, 20)])
join('front_spring_upper_seat', [lathe(up_to(ROOF), rise, [(.075, .36), (.075, .8), (.1, .82), (.12, .8), (.1, .6), (.13, .5), (.13, .36), (.075, .36)], black, 40)])
join('front_strut_bearing', [lathe(up_to(ROOF), rise, [(.135, .38), (.135, .54), (.19, .54), (.19, .38), (.135, .38)], steel, 32)])
join('front_strut_mount', [lathe(up_to(ROOF), rise, [(.195, .09), (.195, .52), (.22, .84), (.25, .86), (.27, .84), (.27, .5), (.33, .42), (.35, .3), (.3, .2), (.3, .09), (.195, .09)], black, 40)])
join('front_strut_nut', [lathe(up_to(ROOF), rise, [(.19, .066), (.19, .088), (.3, .088), (.3, .066), (.19, .066)], steel, 20), lathe(up_to(ROOF), rise, [(.3, .066), (.3, .15), (.315, .15), (.315, .066), (.3, .066)], zinc, 24), lathe(up_to(ROOF), rise, [(.312, .066), (.312, .115), (.35, .115), (.355, .1), (.355, .066), (.312, .066)], zinc, 6)])


def spring(s, name):
    """The coil turns the same way on both sides, so the right one is not a mirror image."""
    flip = V((s, 1, 1))
    wire, turns = .066, 4.6
    low, high = along(SEAT) + .05 + wire, along(ROOF) - wire
    k = np.linspace(0, turns, 150)
    r = np.interp(k, (0, .8, 1.5, 3.6, 4.1, turns), (.58, .61, .65, .65, .63, .58))
    h = np.interp(k, (0, .8, turns - .8, turns), (0, .07, .95, 1))
    g = 2 * math.pi * k * s + .6
    path = [(foot + rise * (low + (high - low) * b) + (away * math.cos(a) * s + ahead * math.sin(a)) * q - rise * LEAN * q * math.sin(a) * (1 - b) ** 1.5) * flip for a, b, q in zip(g, h, r)]
    marks = []
    for turn, mat in ((1.32, mark_red), (1.47, mark_yellow)):
        i = int(np.abs(k - turn).argmin())
        marks.append(pipe(path[i - 1:i + 3], wire + .003, mat, 10))
    join(name, [pipe(path, wire, black, 10)] + marks)


spring(1, 'front_spring'), spring(-1, 'front_spring_r')
# the stabilizer bar: behind the engine from side to side, below the drive shafts, and a link up to each strut
bar = curve([(0, 2.78, -2.76), (1.5, 2.78, -2.76), (3.0, 2.78, -2.74), (3.8, 2.77, -2.55), (4.3, 2.76, -2.0), (4.55, 2.77, -1.2), (4.66, 2.76, -.3), (4.78, 2.73, .5), (5.2, 2.73, 1.1), (5.6, 2.76, 1.42), (5.72, 2.77, 1.5)], .12)
join('front_stabilizer_bar', [pipe(bar, .09, black, 18), lathe((5.72, 2.77, 1.5), (1, 0, 0), [(-.05, .001), (-.05, .13), (.05, .13), (.05, .001)], black, 24), pipe([(2.45, 2.78, -2.75), (2.85, 2.78, -2.74)], .15, rubber, 20), loft('v', [[(x, y, z) for y, z in ((2.6, -2.42), (2.68, -2.42), (2.68, -2.58), (2.96, -2.6), (2.96, -2.9), (2.6, -2.92), (2.6, -2.86), (2.9, -2.84), (2.9, -2.66), (2.6, -2.64))] for x in (2.5, 2.8)], black, 20)])
low, high = V((5.92, 2.77, 1.5)), V((5.9, 4.85, .62))
ends = [q for p in (low, high) for q in (lathe(p, (1, 0, 0), [(-.08, .001), (-.08, .13), (-.05, .15), (.05, .15), (.08, .13), (.08, .001)], iron, 28), lathe(p, (-1, 0, 0), [(.06, .11), (.1, .12), (.14, .07), (.14, .001)], rubber, 24), pipe([p, p - (.26, 0, 0)], .05, steel, 10))]
join('front_stabilizer_link', [pipe([low, (low + high) / 2, high], .07, iron, 14), *ends])

at, inner, up = brake('rear', **REAR)
join('rear_hub', [lathe((6.6, HUB, -27), (1, 0, 0), [(0, .001), (0, .46), (.3, .46), (.34, .38), (.9, .38), (.94, .66), (1.1, .66), (1.1, .001)], iron, 48)] + studs(-27) + [pipe([(6.72, HUB, -27.15), at(inner - .31, .58, k * .18)], [.2, .11], iron, 14) for k in (1, -1)])
p = V(at(inner - .7, 1.0, -.28 * up))
join('parking_brake_cable', [pipe(curve([p + (0, .05, -.05), p + (-.05, -.2, .25), (6.3, 2.5, -27.5), (6.15, 2.42, -26.6), (5.9, 2.42, -25.7), (5.5, 2.3, -24.9), (5.45, 2.1, -24.1), (5.5, 1.84, -23.35), (5.52, 1.83, -22.2), (5.54, 1.85, -21.45), (5.56, 2.1, -21.1), (5.56, 2.8, -21.0), (5.56, 3.44, -20.96)], .12), .05, cable, 12)] +
     [lathe(c, w, [(-.07, .05), (-.07, .08), (.07, .08), (.07, .05)], black, 14) for c, w in (((6.15, 2.42, -26.6), (-.2, 0, 1)), ((5.5, 2.3, -24.9), (-.3, -.1, .9)))])

for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in ('front_spring', 'front_spring_r')]:
    moved(o, (0, 0, 0), o.name + '_r', True)
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.name = o.name
        o.data.validate()
        o.select_set(True)
        if not o.name.endswith('_r'):
            print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
bpy.ops.export_scene.gltf(filepath=f'{out}/brakes.glb', use_selection=True, export_yup=True, export_apply=True)
