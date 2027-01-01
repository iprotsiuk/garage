"""What hangs at the wheels and under the floor: stabilizer bar, brake shields, parking brake, speed sensors, the vacuum hubs of the 4x4, the brake lines and the shift cable. Also the crash sensors in front and the bypass valve of the turbochargers.
Places and routes follow the drawings of Ford's manual by eye, see README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

tape = m.material('tape', (.11, .11, .12), 0, .45)
galv = m.material('shield', (.5, .51, .52), .7, .5)
wire = lambda path, r=.035, mat=black, sides=8: tube('tool', path, r, mat, sides=sides)
both = lambda P: [[(s * x, y, z) for x, y, z in P] for s in (1, -1)]
AZ = -BASE



def coil_(a, b, r, t, turns, mat):
    """A spring along any line."""
    a, b = V(*a), V(*b)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, V(1, 0, 0) if abs(d[0]) < .8 else V(0, 1, 0))
    u = u / np.linalg.norm(u)
    w, n = np.cross(d, u), int(turns * 10)
    return tube('tool', [a + (b - a) * i / n + (u * math.cos(i * math.pi / 5) + w * math.sin(i * math.pi / 5)) * r for i in range(n + 1)], t, mat, sides=6, bend=False)


start('corners')
# ---- front stabilizer bar
bar = [(4.95, 5.12, 1.0), (4.95, 5.14, 1.3), (4.92, 5.2, 1.9), (4.86, 5.02, 2.55), (4.62, 4.74, 3.05), (4.3, 4.72, 3.19), (3.7, 4.74, 3.2)]
put('stabilizer_bar', tube('tool', bar + [(-x, y, z) for x, y, z in bar[::-1]], .155, black, sides=20), *[box((min(s * 4.8, s * 5.1), 5.06, .72), (max(s * 4.8, s * 5.1), 5.17, 1.15), black) for s in (1, -1)], rod((3.66, 4.74, 3.2), (3.62, 4.74, 3.2), .19, black, 24), twin=False)
SB = V(3.85, 4.74, 3.2)
put('stabilizer_bushing', rod(SB - V(.2, 0, 0), SB + V(.2, 0, 0), .23, rubber, 28))
put('stabilizer_bracket', tube('tool', [SB + V(0, .2, -.42), SB + V(0, .2, -.24), SB + V(0, -.06, -.25), SB + V(0, -.25, 0), SB + V(0, -.06, .25), SB + V(0, .2, .24), SB + V(0, .2, .42)], [.08] * 7, zinc, .1), box(SB + V(-.17, .17, -.55), SB + V(.17, .225, -.22), zinc), box(SB + V(-.17, .17, .22), SB + V(.17, .225, .55), zinc))
put('stabilizer_bracket_nuts', *[q for z in (-.42, .42) for q in (nut(SB + V(0, .16, z), (0, -1, 0), .07, .12, .12), rod(SB + V(0, .0, z), SB + V(0, .24, z), .06, steel, 12))])
LK = V(4.95, 5.06, .9)
put('stabilizer_link', rod(LK + V(0, -.95, 0), LK + V(0, .3, 0), .06, steel, 14), *[disc(LK + V(0, y, 0), (0, d, 0), [(0, .17), (.03, .2), (.1, .2), (.14, .14)], rubber, 24) for y, d in ((0, -1), (.11, 1), (-.72, 1), (-.78, -1))], *nut(LK + V(0, .25, 0), (0, 1, 0), .065, .11, .1), *nut(LK + V(0, -.9, 0), (0, -1, 0), .065, .11, .1))

# ---- splash shields behind the discs
ribs = lambda x, z, angles: [sweep([(1.05, x - .03), (1.6, x - .03), (1.6, x + .01), (1.05, x + .01)], TIRE, z, a - 4, a + 4, galv, 3) for a in angles]
put('front_brake_shield', sweep([(.78, 7.9), (1.8, 7.9), (1.85, 7.99), (1.89, 7.99), (1.84, 7.865), (.78, 7.865)], TIRE, 0, -56, 140, galv, 40), *ribs(7.87, 0, (-40, -10, 50, 80, 115)), *[q for a in np.radians([-45, 15, 100]) for q in bolt((7.865, TIRE + .9 * math.sin(a), .9 * math.cos(a)), (-1, 0, 0), .05, .1, zinc)])
put('rear_brake_shield', sweep([(.35, 7.9), (1.78, 7.9), (1.83, 7.99), (1.87, 7.99), (1.82, 7.865), (.35, 7.865)], TIRE, AZ, 42, 318, galv, 48), *ribs(7.87, AZ, (70, 110, 150, 200, 245, 290)), *[q for a in np.radians([80, 180, 280]) for q in bolt((7.865, TIRE + .66 * math.sin(a), AZ + .66 * math.cos(a)), (-1, 0, 0), .05, .1, zinc)])

# ---- the 4x4 hubs: a vacuum chamber around each halfshaft, on the inner face of the knuckle
ring_ = lambda p, d, r, t, mat: disc(p, d, [(0, r - t), (.02, r), (.1, r), (.12, r - t)], mat, 36)
IW = V(7.2, TIRE, 0)
spout = lambda z: [tube('tool', [IW + V(.1, .44, z), IW + V(-.02, .58, z), IW + V(-.1, .7, z)], .045, black, sides=10)]
put('iwe_hub', lathe([(.41, 7.18), (.5, 7.2), (.53, 7.24), (.53, 7.34), (.58, 7.36), (.58, 7.46), (.5, 7.5), (.41, 7.5)], TIRE, 0, black, 56), *spout(-.28), *spout(-.1), *[box((7.36, TIRE + .6 * math.sin(a) - .09, .6 * math.cos(a) - .09), (7.44, TIRE + .6 * math.sin(a) + .09, .6 * math.cos(a) + .09), black) for a in np.radians([10, 130, 200])])
put('iwe_hub_bolts', *[q for a in np.radians([10, 130, 200]) for q in bolt((7.36, TIRE + .61 * math.sin(a), .61 * math.cos(a)), (-1, 0, 0), .05, .3, zinc)])
SO = V(6.75, 9.95, -4.72)
put('vacuum_reservoir', soft_box((6.22, 10.15, -4.88), (6.95, 11.55, -4.35), .15, black), *[box((x, 10.05, -4.9), (x + .2, 10.2, -4.8), black) for x in (6.25, 6.72)], rod((6.5, 10.16, -4.6), (6.5, 9.98, -4.6), .05, black, 12), twin=False)
put('iwe_solenoid', soft_box(SO + V(-.02, -.28, -.16), SO + V(.42, .14, .16), .05, black), rod(SO + V(.1, -.28, .05), SO + V(.1, -.42, .05), .05, black, 12), rod(SO + V(.3, -.28, .05), SO + V(.3, -.42, .05), .05, black, 12), *plug(SO + V(.2, -.07, .16), (0, 0, 1), (0, 1, 0), .17, .13, .24), rod(SO + V(-.02, 0, .1), SO + V(-.14, 0, .1), .045, black, 12), wire([SO + V(.2, -.07, .48), SO + V(.45, .0, .75), (7.55, 10.35, -3.6), (7.72, 10.5, -3.0)]), twin=False)
MAIN = [(7.0, 9.55, -4.6), (7.1, 9.5, -4.2), (7.2, 9.5, -3.4), (7.6, 9.55, -2.6), (7.82, 9.6, -1.2), (7.88, 9.6, 3.0), (7.95, 9.45, 3.9), (7.9, 8.95, 4.5), (7.0, 8.6, 5.0)]
SPL = (5.0, 7.5, 4.6)
CROSS = [(5.1, 7.9, 4.9), (4.95, 7.5, 6.3), (4.6, 7.25, 7.35), (3.5, 7.2, 7.5), (-3.5, 7.2, 7.5), (-4.6, 7.25, 7.35), (-5.1, 7.5, 6.3), (-5.05, 7.5, 4.9)]
DOWN = lambda s, k: [(s * 5.0, 7.5, 4.6 + .0 * k), (s * 4.95, 7.25, 3.0), (s * 6.35, 5.72, 1.4), (s * 6.42, 5.65, 1.0), (s * 6.62, 5.28, .5), (s * 6.85, 5.08, .1), (s * 7.06, 4.85, -.19)]
lines = []
for k in (-1, 1):
    d = lambda P, a=(0, .05, .0), k=k: [tuple(V(*p) + V(*a) * k) for p in P]
    lines += [wire(d(MAIN + [(5.7, 8.2, 5.0)] + CROSS + DOWN(-1, k)[1:-1]) + [(-7.1, 4.77, -.19 + .09 * k)], .032), wire([tuple(V(5.1, 7.9, 4.9) + V(0, .05, 0) * k)] + d(DOWN(1, k)[:-1]) + [(7.1, 4.77, -.19 + .09 * k)], .032), wire([tuple(SO + V(.2 + .1 * k, -.4, .05)), tuple(SO + V(.25 + .08 * k, -.52, .1)), tuple(V(*MAIN[1]) + V(0, .05, 0) * k)], .032)]
lines += [soft_box(V(*p) - V(.05, .11, .06), V(*p) + V(.05, .11, .06), .02, black) for p in ((7.82, 9.6, 1.5), (7.82, 9.6, -.6), (2.5, 7.2, 7.5), (-2.5, 7.2, 7.5))]
lines += [wire([SO + V(-.12, 0, .1), (6.45, 9.95, -4.6), (6.5, 10.05, -4.6)], .04)]
put('iwe_vacuum_lines', *lines, twin=False)

# ---- speed sensors
fs = []
for s, hook in ((1, [(4.8, 6.9, -1.7), (4.82, 7.45, -2.2), (5.8, 8.4, -3.0), (6.95, 9.1, -3.05), (7.0, 9.5, -3.0), (7.4, 10.1, -2.9), (7.72, 10.4, -2.7)]), (-1, [(4.95, 6.7, -1.75), (5.2, 7.8, -1.85), (5.8, 8.45, -2.4), (6.75, 9.05, -2.4), (7.2, 9.5, -2.2), (7.5, 9.85, -1.9)])):
    w = [(7.35, 4.95, .55), (7.15, 5.05, .3), (7.1, 5.4, -.3), (7.05, 5.5, -1.0), (6.6, 5.85, -1.5), (5.9, 6.42, -1.45), (5.1, 6.55, -1.5)] + hook
    w = [V(s * x, y, z) for x, y, z in w]
    fs += [rod(w[0] + V(s * .5, -.24, -.16), w[0], .07, black, 16), *bolt(w[0] + V(s * .2, .06, .0), (-s, .2, 0), .045, .2, zinc), soft_box(w[0] - V(.09, .09, .09), w[0] + V(.09, .09, .09), .03, black), wire(w, .035), soft_box(w[-3] - V(.1, .09, .16), w[-3] + V(.1, .09, .16), .03, plug_grey), disc(w[-4] + V(0, .13, 0), (0, 1, 0), [(0, .13), (.05, .17), (.12, .17), (.17, .12)], rubber, 20), *[soft_box(w[i] - V(.06, .07, .05), w[i] + V(.06, .07, .05), .02, black) for i in (3, 5)]]
put('front_speed_sensors', *fs, twin=False)
rs = []
for s, run in ((1, [(4.35, 5.0, -36.05), (4.02, 6.0, -36.1), (3.98, 6.5, -36.1)]), (-1, [(4.35, 5.0, -36.05), (3.95, 6.2, -36.0), (3.82, 7.02, -35.2), (3.5, 7.12, -34.75), (-3.5, 7.12, -34.75), (-3.87, 6.75, -35.3)])):
    w = [V(s * x, y, z) for x, y, z in [(7.6, 4.62, AZ + .28), (7.3, 4.72, AZ + .3), (6.3, 4.45, AZ + .42), (5.9, 3.95, AZ + .6), (5.1, 3.55, AZ + .66), (4.5, 3.6, AZ + .7), (4.35, 4.1, AZ + .7)] + run]
    rs += [rod(w[0], w[0] + V(s * .34, -.03, 0), .07, black, 16), *bolt(w[0] + V(s * .22, .12, 0), (0, 1, 0), .045, .15, zinc), soft_box(w[0] - V(.1, .07, .08), w[0] + V(.05, .09, .08), .03, black), wire(w, .035), *[soft_box(w[i] - V(.05, .06, .07), w[i] + V(.05, .06, .07), .02, black) for i in (2, 6)], soft_box(w[-1] - V(.06, .13, .09), w[-1] + V(.06, .1, .09), .03, plug_grey)]
put('rear_speed_sensors', *rs, twin=False)

# ---- brake lines from the ABS unit to the hoses
rx = lambda z: float(np.interp(-z, [0, 3.5, 6.5, 10, 48], [4.05, 4.2, 4.35, 4.45, 4.45]))
ry = lambda z: float(np.interp(-z, [0, 3.5, 6.5, 10, 27.5, 30, 33, 36, 39], [5.5, 5.35, 5.3, 5.3, 5.3, 5.55, 6.45, 6.85, 6.75]))
fit = lambda p, d: rod(V(*p), V(*p) + V(*d) * .16, .075, zinc, 6)
fl = [(4.75, 6.88, -3.0), (4.72, 7.05, -2.9), (4.42, 6.85, -2.5), (4.4, 6.75, -1.8), (4.4, 6.35, -1.45), (4.4, 5.9, -1.32)]
fr = [(4.9, 6.88, -2.85), (4.88, 7.12, -2.75), (4.35, 7.15, -2.6), (3.45, 6.25, -2.5), (2.5, 5.2, -1.6), (1.5, 4.45, -.7), (-1.5, 4.45, -.7), (-2.45, 4.7, -.45), (-3.4, 5.15, -.42), (-3.75, 5.45, -.7), (-4.15, 6.1, -1.2), (-4.4, 5.9, -1.32)]
back_ = [(5.05, 6.88, -3.0), (5.07, 7.2, -3.05), (4.9, 7.25, -3.6), (4.45, 6.9, -4.25), (4.25, 6.12, -4.6)] + [(rx(z) - .2, ry(z) + .73, z) for z in (-5.2, -8, -12, -18, -24, -28.6)] + [(4.0, 6.4, -30.3), (4.0, 7.0, -32.2), (4.0, 7.5, -34.0), (4.3, 7.56, -34.5), (4.88, 7.3, -34.95), (4.86, 6.95, -35.35)]
over = [(4.0, 7.48, -34.0), (3.6, 7.3, -34.5), (-3.5, 7.3, -34.5), (-4.0, 7.54, -34.5), (-4.4, 7.56, -34.6), (-4.88, 7.3, -34.95), (-4.86, 6.95, -35.35)]
put('front_brake_lines', *[wire(p, .04, zinc, 10) for p in (fl, fr)], fit(fl[0], (0, 1, 0)), fit(fr[0], (0, 1, 0)), fit(fl[-1], (0, 1, 0)), fit(fr[-1], (0, 1, 0)), twin=False)
put('rear_brake_lines', *[wire(p, .04, zinc, 10) for p in (back_, over)], fit(back_[0], (0, 1, 0)), box((3.9, 7.4, -34.1), (4.1, 7.58, -33.9), zinc), fit(back_[-1], (0, 1, 0)), fit(over[-1], (0, 1, 0)), *[box((rx(z) - .3, ry(z) + .66, z - .06), (rx(z) - .1, ry(z) + .79, z + .06), black) for z in (-8, -13, -18, -23, -28)], twin=False)

# ---- parking brake: pedal, cables, and the shoes in the hat of each rear disc
PB = V(7.55, 9.9, -5.95)
put('parking_brake_pedal', box(PB + V(-.06, -.75, -.5), PB + V(.06, .75, .6), zinc), box(PB + V(-.3, -.6, .88), PB + V(.3, .75, .93), zinc), box(PB + V(-.06, -.5, .5), PB + V(.06, .7, .93), zinc), prism([(-6.25, 9.75), (-5.75, 9.95), (-5.6, 9.4), (-5.95, 9.2)], 'x', 7.36, 7.45, steel), tube('tool', [PB + V(-.16, .15, -.1), PB + V(-.2, -.3, -.75), PB + V(-.25, -.95, -1.2)], .07, black, .2), soft_box(PB + V(-.6, -1.2, -1.4), PB + V(.12, -.85, -1.2), .05, rubber), *[q for x, y in ((-.2, .62), (.2, .62), (0, -.45)) for q in bolt(PB + V(x, y, .88), (0, 0, -1), .06, .2, zinc)], *plug(PB + V(.06, .35, -.2), (1, 0, 0), (0, 1, 0), .15, .11, .2), twin=False)
JT = V(3.72, 4.72, -16.9)                                    # where the front cable meets the two rear ones
put('parking_brake_cable_front', wire([PB + V(0, -.7, .2), (7.5, 8.3, -5.85), (7.3, 7.0, -6.1), (6.95, 6.5, -6.3)], .075, black, 12), disc((7.22, 6.84, -6.13), (-.3, 1, .2), [(0, .2), (.06, .24), (.14, .2), (.2, .12)], rubber, 24), wire([(6.95, 6.5, -6.3), (6.8, 6.1, -6.7), (5.5, 4.75, -8.0), (5.2, 4.45, -8.8), (4.9, 4.38, -9.9), (4.0, 4.42, -10.6), (3.78, 4.62, -11.4), (3.74, 4.7, -15.0)], .075, black, 12), wire([(3.74, 4.7, -14.9), JT], .035, steel), box((3.66, 4.6, -12.95), (4.12, 4.85, -12.8), zinc), twin=False)
put('parking_brake_joint', soft_box(JT + V(-.13, -.13, -.62), JT + V(.13, .13, .1), .05, zinc), rod(JT + V(0, 0, -.05), JT + V(0, 0, .2), .07, steel, 12), twin=False)
end = lambda s: [(s * 6.9, 4.72, -37.15), (s * 7.25, 4.74, -37.1), (s * 7.5, 4.74, -37.1)]
coil = lambda s: [coil_((s * 7.3, 4.74, -37.1), (s * 7.72, 4.74, -37.1), .1, .018, 7, steel), rod((s * 7.3, 4.74, -37.1), (s * 7.85, 4.74, -37.1), .03, steel, 10), rod((s * 7.1, 4.735, -37.11), (s * 7.28, 4.74, -37.1), .11, black, 16), box((min(s * 7.22, s * 7.27), 4.55, -37.25), (max(s * 7.22, s * 7.27), 4.9, -36.95), zinc), box((min(s * 7.22, s * 7.88), 4.55, -37.27), (max(s * 7.22, s * 7.88), 4.6, -36.95), zinc)]
L_ = [JT + V(.04, 0, -.55), (3.95, 4.38, -18.2), (4.35, 4.25, -19.8), (4.4, 4.25, -29.0), (4.75, 4.4, -29.8), (4.85, 4.4, -32.0), (6.25, 4.45, -34.7), (6.45, 4.55, -35.9), (6.55, 4.75, -36.6), *end(1)[:2]]
R_ = [JT + V(-.04, 0, -.55), (3.1, 4.75, -17.75), (1.0, 4.85, -17.7), (-.2, 4.85, -19.0), (-.45, 4.85, -20.4), (-.65, 4.85, -22.8), (-1.25, 4.8, -24.5), (-2.05, 4.15, -26.0), (-2.2, 4.1, -28.5), (-2.9, 4.35, -30.2), (-5.9, 4.75, -33.7), (-6.35, 4.75, -35.2), (-6.5, 4.78, -36.6), *end(-1)[:2]]
put('parking_brake_cable_left', wire(L_, .07, black, 12), *coil(1), twin=False)
put('parking_brake_cable_right', wire(R_, .07, black, 12), *coil(-1), twin=False)
shoe = lambda a0, a1: [sweep([(.79, 8.06), (.88, 8.06), (.88, 8.36), (.79, 8.36)], TIRE, AZ, a0, a1, rubber, 24), sweep([(.68, 8.19), (.81, 8.19), (.81, 8.23), (.68, 8.23)], TIRE, AZ, a0, a1, steel, 24)]
put('parking_brake_shoes', *shoe(-72, 72), *shoe(108, 252), *[coil_((8.21, TIRE + .74, AZ + z * .1), (8.21, TIRE + .66, AZ + z * .42), .05, .012, 6, steel) for z in (1, -1)], *[q for z in (1, -1) for q in (rod((7.88, TIRE, AZ + z * .745), (8.3, TIRE, AZ + z * .745), .02, steel, 8), rod((8.25, TIRE, AZ + z * .745), (8.3, TIRE, AZ + z * .745), .07, steel, 14))], box((7.9, TIRE + .68, AZ - .14), (8.3, TIRE + .86, AZ + .14), iron), rod((8.15, TIRE - .76, AZ - .26), (8.15, TIRE - .76, AZ + .26), .05, zinc, 14), rod((8.15, TIRE - .76, AZ - .04), (8.15, TIRE - .76, AZ + .04), .09, zinc, 14), coil_((8.25, TIRE - .7, AZ - .24), (8.25, TIRE - .7, AZ + .24), .035, .01, 10, steel))

# ---- shift cable and the vent of the front axle
put('selector_cable', wire([(.75, 8.95, -11.6), (.8, 8.8, -11.1), (.9, 7.9, -10.3), (.95, 7.2, -9.6), (1.45, 6.55, -8.8), (1.62, 6.3, -8.0), (1.6, 6.2, -7.1)], .07, black, 12), disc((.9, 7.98, -10.37), (.1, 1, -.1), [(0, .18), (.05, .26), (.14, .26), (.2, .12)], rubber, 24), wire([(1.6, 6.2, -7.2), (1.55, 6.05, -6.3)], .035, steel), box((1.2, 6.12, -7.3), (1.72, 6.3, -7.24), zinc), soft_box((1.46, 5.93, -6.42), (1.66, 6.17, -6.12), .03, plug_black), rod((1.2, 6.05, -6.27), (1.5, 6.05, -6.27), .06, steel, 14), twin=False)

# ---- crash sensors, and the bypass valve on the charge air cooler
cs = []
for s in (1, -1):
    p = lean(s * 4.33, 8.75, 5.95)
    cs += [soft_box(p + V(-.17, -.2, 0), p + V(.17, .2, .2), .05, black), *bolt(p + V(0, .13, .2), (0, 0, 1), .05, .25, zinc), *plug(p + V(0, -.2, .1), (0, -1, 0), (0, 0, 1), .16, .12, .22), wire([p + V(0, -.5, .1), p + V(s * .35, -.55, .1), p + V(s * .5, .4, .0), *([p + V(.5, 1.5, -.25), (5.3, 10.5, 5.1), (5.1, 10.65, 4.75)] if s > 0 else [p + V(-.36, 1.3, -.3), (-4.68, 10.4, 4.95), (-4.75, 10.62, 4.72)])])]
put('impact_sensors', *cs, twin=False)
BV = V(-2.5, 5.55, 6.02)
put('bypass_valve_housing', tube('tool', [BV + V(0, -.2, .58), BV + V(0, 0, .02), BV + V(.02, .3, -.06)], .19, alu, .1, sides=22), twin=False)
put('bypass_valve', disc(BV + V(.02, .3, -.06), (.05, 1, -.1), [(0, .2), (.05, .22), (.22, .22), (.25, .15), (.33, .14)], black, 28), box(BV + V(-.3, .33, -.12), BV + V(.34, .39, .0), black), *[q for x in (-.24, .28) for q in bolt(BV + V(x, .39, -.06), (0, 1, 0), .04, .15, zinc)], *plug(BV + V(.17, .5, -.08), (1, 0, 0), (0, 1, 0), .15, .11, .18), twin=False)

print({k: len(v) for k, v in groups.items()})
for g in groups:
    finish(g)
