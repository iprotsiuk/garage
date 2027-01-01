"""Air conditioning and heating: the refrigerant lines under the hood, and behind the dash the housing with its cores, blower, doors' motors and ducts.
Places and routes follow the drawings of Ford's manual by eye, see README.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: E402,F403

core = m.material('core', (.2, .2, .21), .5, .6)
seal = m.material('ac_seal', (.05, .3, .15), 0, .5)
tape = m.material('tape', (.11, .11, .12), 0, .45)
cap_low, cap_high = m.material('cap_low', (.08, .2, .5), 0, .45), m.material('cap_high', (.6, .06, .05), 0, .45)
pipe = lambda path, r, mat=alu, sides=16: tube('tool', path, r, mat, sides=sides)


def crimp(p, d, r):
    """The pressed metal sleeve where a hose meets its pipe."""
    p, d = V(*p), V(*d) / np.linalg.norm(V(*d))
    return disc(p, d, [(-.22, r), (-.2, r + .035), (-.06, r + .035), (-.04, r + .015), (.02, r + .015), (.04, r + .035), (.18, r + .035), (.2, r - .02)], zinc, 24)


def port(p, out, mat, r):
    """A service port and its screw cap, as two parts."""
    p, d = V(*p), V(*out) / np.linalg.norm(V(*out))
    return disc(p, d, [(0, r), (.2, r), (.2, r + .025), (.24, r + .025), (.24, r), (.34, r)], alu, 20), [disc(p + d * .26, d, [(0, r + .03), (.02, r + .05), (.22, r + .05), (.25, r + .02), (.26, .01)], mat, 24), *[rod(p + d * .28 + q, p + d * .46 + q, .014, mat, 6) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False) for q in [(np.cross(d, V(0, 0, 1)) * math.cos(a) + np.cross(d, np.cross(d, V(0, 0, 1))) * math.sin(a)) * (r + .05)]]]


# ---- the refrigerant lines
start('ac')
PS, PD = V(-2.85, 6.62, -.25), V(-2.85, 6.62, .2)            # the two ports of the compressor, from engine.py
IN, OUTLET = lean(-3.72, 9.6, 6.13), lean(-3.72, 7.5, 6.13)        # the fittings of the condenser
TXV, JOINT = V(-4.1, 9.55, -4.9), V(-4.75, 9.0, -2.0)        # the valve on the firewall, and where the suction line ends
foot = lambda p: [soft_box(p + V(-.2, .03, -.16), p + V(.14, .22, .16), .04, alu), *nut(p + V(-.3, .12, 0), (0, 1, 0), .07, .09, .08), box(p + V(-.36, .03, -.09), p + V(-.15, .12, .09), alu)]
# to the condenser
dis = [PD + V(0, .15, 0), (-2.8, 6.9, .32), (-2.7, 6.88, .7), (-2.72, 7.0, 1.35), (-3.15, 7.5, 2.25), (-3.72, 8.05, 2.9), (-3.78, 8.15, 3.8), (-4.55, 8.95, 4.7), (-4.9, 9.5, 5.3), (-4.97, 9.62, 5.65), *[lean(*p) for p in ((-4.9, 9.6, 6.1), (-4.5, 9.6, 6.25), (-3.9, 9.6, 6.15))]]
put('ac_discharge_line', *foot(PD), pipe(dis[:5], .09), pipe(dis[4:8], .13, rubber), pipe(dis[7:], .09), crimp(dis[4], V(*dis[5]) - V(*dis[4]), .13), crimp(dis[7], V(*dis[6]) - V(*dis[7]), .13), soft_box(IN + V(-.28, -.15, -.13), IN + V(.12, .15, .13), .04, alu), box(IN + V(-.16, -.38, -.1), IN + V(.04, -.1, .02), alu),
    rod((-4.9, 9.5, 5.3), (-4.96, 9.8, 5.28), .1, alu, 18), port((-4.55, 8.98, 4.7), (-.5, .8, -.2), cap_high, .1)[0], twin=False)
put('ac_service_cap_high', *port((-4.55, 8.98, 4.7), (-.5, .8, -.2), cap_high, .1)[1], twin=False)
S_, up = V(-4.96, 9.8, 5.28), V(-.04, 1, -.03)
put('ac_pressure_sensor', tube('tool', [S_, S_ + up * .12], .13, zinc, sides=6), disc(S_ + up * .12, up, [(0, .11), (.16, .11), (.17, .09), (.22, .09)], plug_black, 24), twin=False)
put('ac_pressure_connector', *plug(S_ + up * .28, up, (0, 0, 1), .18, .18, .24), pipe([S_ + up * .5, S_ + up * .68 + V(.05, 0, -.05), (-4.7, 10.65, 4.85), (-3.86, 10.92, 4.2)], .035, black, 8), twin=False)
# from the evaporator back to the compressor, with the muffler in it
C0, C1 = V(-3.15, 7.15, .7), V(-3.15, 7.85, 1.4)
cd = (C1 - C0) / np.linalg.norm(C1 - C0)
suc = [C1 + cd * .1, C1 + cd * .3, (-3.0, 8.28, 1.45), (-2.98, 8.27, .5), (-3.5, 8.75, -.22), (-3.85, 9.1, -.9), (-4.5, 9.05, -1.65), JOINT + V(.02, 0, .1)]
put('ac_suction_line', *foot(PS), pipe([PS + V(0, .15, 0), PS + V(0, .38, .03), PS + V(-.12, .5, .28), C0 - cd * .25, C0 - cd * .05], .12), disc(C0 - cd * .12, cd, [(0, .13), (.02, .22), (.1, .31), (.18, .33), (1.05, .33), (1.13, .31), (1.21, .22), (1.23, .13)], alu, 36), pipe(suc[:3], .13), pipe(suc[2:7], .165, rubber), pipe(suc[6:], .13),
    crimp(suc[2], V(*suc[3]) - V(*suc[2]), .165), crimp(suc[6], V(*suc[5]) - V(*suc[6]), .165), soft_box(JOINT + V(-.19, -.19, .0), JOINT + V(.19, .36, .13), .04, alu), twin=False)
# the block on the expansion valve with both lines: the thick one to the suction line, the thin one from the condenser
B0 = TXV + V(0, 0, .42)
back = [JOINT + V(0, 0, -.1), (-4.8, 9.0, -2.55), (-4.55, 9.12, -2.95), (-4.5, 9.15, -3.6), (-4.25, 9.4, -4.0), B0 + V(-.1, -.1, .2)]
liquid = [B0 + V(.1, .13, .15), (-4.02, 9.72, -3.8), (-4.05, 9.72, -2.9), (-4.3, 9.5, -2.45), (-4.5, 9.42, -1.55), (-4.92, 8.95, -1.0), (-4.95, 8.85, 1.2), (-4.95, 8.85, 3.5), (-4.95, 7.85, 4.75), *[lean(*p) for p in ((-4.92, 7.55, 5.45), (-4.88, 7.5, 6.0), (-4.5, 7.5, 6.23), (-3.9, 7.5, 6.15))]]
LP = V(-4.52, 9.14, -3.3)
put('txv_lines', soft_box(B0 + V(-.28, -.3, 0), B0 + V(.28, .3, .24), .05, alu), pipe(back, .13), pipe(liquid[:7], .06), pipe(liquid[6:8], .085, rubber), pipe(liquid[7:], .06), crimp(liquid[6], (0, 0, 1), .085), crimp(liquid[7], (0, 0, -1), .085), soft_box(JOINT + V(-.19, -.19, -.13), JOINT + V(.19, .36, 0), .04, alu), soft_box(OUTLET + V(-.28, -.15, -.13), OUTLET + V(.12, .15, .13), .04, alu), box(OUTLET + V(-.16, .1, -.1), OUTLET + V(.04, .38, .02), alu),
    box((-4.75, 9.26, -3.02), (-4.25, 9.31, -2.82), zinc), box((-4.75, 9.0, -3.02), (-4.7, 9.31, -2.82), zinc), box((-5.1, 9.27, -3.02), (-4.7, 9.36, -2.82), zinc), port(LP, (.35, 1, 0), cap_low, .085)[0], twin=False)
put('ac_service_cap_low', *port(LP, (.35, 1, 0), cap_low, .085)[1], twin=False)
put('ac_fitting_nuts', *nut(JOINT + V(0, .27, -.13), (0, 0, -1), .07, .09, .08), *nut(B0 + V(.14, -.14, .24), (0, 0, 1), .07, .09, .08), *nut(OUTLET + V(-.06, .29, .02), (0, 0, 1), .07, .09, .08), *bolt(IN + V(-.06, -.29, .02), (0, 0, 1), .08, .3), *bolt((-5.0, 9.36, -2.92), (0, 1, 0), .07, .2), twin=False)


def ring_(p, d, r, t=.025, mat=seal):
    p, d = V(*p), V(*d)
    a = np.cross(d, V(0, 1, 0) if abs(d[1]) < .9 else V(1, 0, 0))
    b = np.cross(d, a)
    return tube('tool', [p + (a * math.cos(q) + b * math.sin(q)) * (r - t) for q in np.linspace(0, 2 * math.pi - .08, 26)], t, mat, sides=8, bend=False)


put('ac_seals', *[q for p in (PS, PD) for q in (ring_(p + V(-.01, 0, 0), (0, 1, 0), .13, .03), ring_(p + V(-.26, 0, 0), (0, 1, 0), .1, .03))], ring_(JOINT - V(0, 0, .01), (0, 0, 1), .18), ring_(IN + V(.1, 0, 0), (1, 0, 0), .14), ring_(OUTLET + V(.1, 0, 0), (1, 0, 0), .14), *[ring_(B0 + V(x, y, -.015), (0, 0, 1), .15, .03) for x, y in ((-.1, -.12), (.1, .13))], twin=False)
put('expansion_valve', soft_box(TXV + V(-.24, -.28, .03), TXV + V(.24, .28, .41), .03, alu), disc(TXV + V(-.02, .28, .22), (0, 1, 0), [(0, .1), (.05, .17), (.1, .19), (.14, .15), (.16, .01)], zinc, 24), rounded(TXV + V(-.4, -.42, 0), TXV + V(.4, .55, .05), .12, rubber, 'z'), *[bolt(TXV + V(x, y, .41), (0, 0, 1), .05, .3) for x, y in ((.16, .2), (-.16, .02))], twin=False)
put('ac_relief_valve', tube('tool', [(-2.85, 6.46, -.42), (-2.85, 6.46, -.52)], .11, zinc, sides=6), disc((-2.85, 6.46, -.52), (0, 0, -1), [(0, .075), (.14, .075), (.15, .05), (.16, .01)], alu, 18), twin=False)
F0 = V(-2.98, 5.95, .25)
put('ac_clutch_connector', soft_box(F0 + V(0, -.13, -.13), F0 + V(.12, .13, .13), .03, plug_black), *plug(F0, (-1, 0, 0), (0, 1, 0), .18, .15, .24), pipe([F0 - V(.22, 0, 0), F0 + V(-.32, .1, .08), (-3.32, 6.25, .7), (-3.36, 6.55, 1.26)], .035, black, 8), twin=False)

# ---- behind the dash: the housing of both cores. The air goes from the blower on the right through the evaporator, past the heater core, into the chamber in the middle
start('heater')
black = m.material('heater_plastic', (.13, .13, .135), 0, .6)
rib = lambda a, b: box(a, b, black)
case = [soft_box((-5.0, 8.95, -7.3), (-1.5, 11.9, -5.15), .22, black), box((-5.08, 10.35, -7.38), (-1.42, 10.45, -5.1), black), *[rib((x - .03, 9.1, -7.36), (x + .03, 11.75, -7.25)) for x in (-4.6, -4.0, -3.4, -2.8, -2.2)], *[rib((-4.85, 11.85, z - .03), (-1.65, 11.96, z + .03)) for z in (-5.6, -6.2, -6.8)], *[q for x in (-4.3, -3.1, -1.9) for q in (soft_box((x - .1, 10.25, -7.48), (x + .1, 10.55, -7.34), .03, black), *bolt((x, 10.56, -7.42), (0, 1, 0), .035, .2, zinc))]]
W = V(-6.15, 9.75, -6.3)                                     # the middle of the blower
case += [disc(W - V(0, .6, 0), (0, 1, 0), [(0, .95), (.04, 1.02), (1.2, 1.02), (1.24, .95)], black, 44), soft_box((-6.1, 9.18, -7.3), (-4.9, 10.36, -6.5), .1, black), soft_box((-7.0, 10.35, -7.05), (-5.3, 12.0, -5.3), .15, black), soft_box((-6.9, 11.5, -5.5), (-5.4, 12.5, -5.1), .1, black), *[box((-6.8, y, -7.12), (-5.5, y + .05, -7.02), black) for y in np.linspace(10.8, 11.8, 8)], *[rib((x, 10.4, -7.08), (x + .05, 11.95, -5.35)) for x in (-6.6, -5.7)]]
EARS = [(-4.75, 12.05, 1), (-1.75, 12.05, 1), (-1.75, 8.78, -1)]
case += [box((x - .14, min(y + .14 * k, y - .3 * k), -5.25), (x + .14, max(y + .14 * k, y - .3 * k), -5.17), black) for x, y, k in EARS]
put('heater_box', *case, twin=False)
put('heater_box_nuts', *[nut((x, y, -5.25), (0, 0, -1), .07, .09, .1) for x, y, _ in EARS], *[rod((x, y, -5.04), (x, y, -5.25), .05, zinc, 10) for x, y, _ in EARS], twin=False)


def radiator(lo, hi, n, across):
    """A small cooler: its fins, its flat tubes, and a tank at both ends."""
    o = [box(lo, hi, core)]
    for x in np.linspace(lo[0], hi[0], n + 2)[1:-1]:
        o.append(box((x - .03, lo[1], lo[2] - .02), (x + .03, hi[1], hi[2] + .02), alu))
    return o + [soft_box((lo[0] - .05, y - across, lo[2] - .06), (hi[0] + .05, y + across, hi[2] + .06), .05, alu) for y in (lo[1], hi[1])]


put('evaporator_core', *radiator((-4.8, 9.3, -6.5), (-3.5, 11.5, -5.8), 12, .13), *[pipe([(x, y, -4.9), (x, y, -5.45), (x, 9.3, -5.75)], r) for x, y, r in ((-4.2, 9.43, .1), (-4.0, 9.68, .06))], twin=False)
put('heater_core', *radiator((-3.25, 9.3, -6.6), (-2.15, 11.3, -6.1), 10, .14), *[pipe([(x, 10.2, -5.0), (x, 10.2, -5.5), (x, y, -5.85), (x, y, -6.1)], .1) for x, y in ((-3.0, 11.3), (-2.4, 9.3))], box((-3.1, 10.05, -5.35), (-2.3, 10.35, -5.3), zinc), twin=False)
cage = [rod(W + V(.56 * math.cos(a), -.32, .56 * math.sin(a)), W + V(.56 * math.cos(a), .48, .56 * math.sin(a)), .03, black, 6) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)] + [ring_(W + V(0, y, 0), (0, 1, 0), .62, .04, black) for y in (-.36, .44)] + [disc(W + V(0, -.34, 0), (0, 1, 0), [(0, .6), (.05, .55), (.3, .15), (.34, .01)], black, 32)]
M_ = W - V(0, .6, 0)
put('blower_motor', disc(M_, (0, -1, 0), [(-.03, .8), (.05, .8), (.06, .55), (.1, .46), (.42, .46), (.47, .38), (.48, .01)], black, 40), *cage, *[q for a in np.radians([30, 150, 270]) for p in [M_ + V(.86 * math.cos(a), -.05, .86 * math.sin(a))] for q in (disc(p, (0, -1, 0), [(-.04, .12), (.03, .12)], black, 18), *bolt(p - V(0, .03, 0), (0, -1, 0), .05, .25, zinc))], *plug(M_ + V(.3, -.25, -.34), (.5, 0, -.8), (0, 1, 0), .2, .14, .25), twin=False)
put('blower_speed_control', rounded((-5.9, 9.4, -7.38), (-5.2, 9.95, -7.3), .06, plastic, 'z'), *[box((-5.8 + .1 * i, 9.5, -7.28), (-5.77 + .1 * i, 9.85, -6.9), alu) for i in range(6)], *bolt((-5.83, 9.67, -7.38), (0, 0, -1), .04, .2, zinc), *bolt((-5.27, 9.67, -7.38), (0, 0, -1), .04, .2, zinc), *plug((-5.55, 9.67, -7.38), (0, 0, -1), (0, 1, 0), .26, .16, .24), twin=False)
put('evaporator_temp_sensor', rod((-4.3, 9.9, -7.3), (-4.3, 9.9, -6.6), .025, zinc, 8), *plug((-4.3, 9.9, -7.3), (0, 0, -1), (0, 1, 0), .14, .11, .2), twin=False)
put('evaporator_drain', pipe([(-4.1, 9.0, -5.5), (-4.1, 8.7, -5.5), (-4.1, 8.5, -5.25), (-4.1, 8.45, -4.9), (-4.1, 8.43, -4.62), (-4.1, 8.25, -4.5)], .12, rubber), disc((-4.1, 8.45, -4.92), (0, 0, 1), [(0, .22), (.08, .22), (.1, .16)], rubber, 24), twin=False)
# the chamber in the middle that sends the air to the windshield, the vents or the floor
put('plenum_chamber', soft_box((-1.42, 9.05, -7.35), (1.6, 11.6, -5.35), .25, black), soft_box((-1.2, 11.4, -7.3), (1.4, 12.2, -5.6), .2, black), *[rib((x - .03, 9.2, -7.42), (x + .03, 11.5, -7.3)) for x in (-.9, -.3, .3, .9)], rib((-1.5, 10.35, -7.42), (1.68, 10.44, -5.28)), *[bolt((x, 10.45, z), (0, 1, 0), .035, .2, zinc) for x in (-1.0, -.3, .4, 1.1) for z in (-7.38, -5.32)], twin=False)


def door_motor(p, out, up):
    """The small motor that turns an air door: a flat housing with two screws and its plug."""
    p, d, u = V(*p), V(*out), V(*up)
    a = np.cross(u, d)
    return [brick(p, d, u, .62, .42, .24, black), disc(p + d * .24 + a * .12, d, [(0, .15), (.04, .15), (.05, .01)], black, 20), *[q for s in (1, -1) for q in (brick(p + a * s * .38, d, u, .16, .16, .06, black), *bolt(p + a * s * .38 + d * .06, d, .04, .2, zinc))], *plug(p + d * .12 - u * .2, -u, d, .17, .12, .2)]


put('air_inlet_motor', *door_motor((-7.0, 11.2, -6.2), (-1, 0, 0), (0, 1, 0)), twin=False)
put('mode_door_motor', *door_motor((1.6, 10.0, -6.3), (1, 0, 0), (0, 1, 0)), rod((1.62, 10.5, -6.3), (1.75, 11.1, -6.5), .03, zinc, 8), twin=False)
put('blend_door_motor_right', *door_motor((-2.0, 11.96, -6.9), (0, 1, 0), (0, 0, 1)), twin=False)
put('blend_door_motor_left', *door_motor((.2, 9.5, -7.35), (0, 0, -1), (0, 1, 0)), twin=False)
flat = lambda path, w, h: tube('tool', path, w, black, ry=h, sides=24)
put('floor_duct', soft_box((-1.1, 8.7, -7.75), (1.3, 9.12, -7.2), .12, black), *[flat([(s * .9, 8.9, -7.5), (s * 1.8, 8.88, -7.5), (s * 2.3, 8.86, -7.5), (s * 2.58, 8.8, -7.5)], .3, .2) for s in (1, -1)], twin=False)
put('dash_ducts', *[q for s, x, c in ((1, 7.36, 1.9), (-1, 7.5, 2.22)) for q in (tube('tool', [(s * .7, 12.3, -6.5), (s * 1.6, 12.45, -6.45), (s * 4.5, 12.42, -6.45), (s * 6.4, 12.3, -6.8), (s * 7.2, 11.95, -7.5), (s * x, 11.72, -8.25)], [.3, .28, .28, .28, .28, .28], black, sides=22), rod((s * x, 11.72, -8.1), (s * x, 11.69, -8.42), .4, black, 28), tube('tool', [(s * .7, 12.25, -7.0), (s * 1.3, 12.3, -7.45), (s * c, 11.95, -7.8), (s * c, 11.69, -8.25)], [.26, .26, .27, .28], black, sides=20), rod((s * c, 11.7, -8.15), (s * c, 11.66, -8.42), .4, black, 28))], soft_box((-1.1, 12.1, -7.25), (1.1, 12.55, -6.2), .12, black), twin=False)
put('defrost_duct', loft('tool', [[(x * w, y, z + q * d) for x, q in round_off(rect(-1, 1, -1, 1), .15)] for y, z, w, d in ((12.15, -5.85, 1.0, .22), (12.5, -5.8, 2.6, .2), (12.75, -5.75, 4.6, .14), (12.92, -5.72, 5.0, .1))], black), twin=False)
loom = [(-7.15, 10.7, -6.5), (-6.9, 10.1, -7.35), (-5.55, 10.15, -7.72), (-4.4, 10.15, -7.66), (-2.6, 10.15, -7.66), (-1.4, 9.95, -7.62), (-.3, 9.0, -7.95), (1.2, 9.0, -7.95), (1.95, 9.35, -6.9), (1.74, 9.45, -6.35)]
put('heater_wiring', pipe(loom, .06, tape, 12), pipe([loom[0], (-7.12, 10.78, -6.2)], .04, black, 8), pipe([(-5.55, 10.15, -7.72), (-5.55, 9.9, -7.8), (-5.55, 9.67, -7.62)], .05, black, 8), pipe([(-6.9, 10.1, -7.35), (-6.5, 9.3, -7.42), (-5.75, 8.9, -7.2), (-5.6, 8.9, -6.95)], .05, black, 8), pipe([(-4.3, 10.12, -7.66), (-4.3, 9.98, -7.62), (-4.3, 9.9, -7.5)], .03, black, 8), pipe([(-2.6, 10.15, -7.66), (-2.45, 11.2, -7.6), (-2.0, 12.05, -7.5), (-2.0, 12.08, -7.3)], .03, black, 8), pipe([(-.3, 9.0, -7.95), (.1, 9.0, -7.75), (.2, 9.08, -7.47)], .03, black, 8), twin=False)

print({k: len(v) for k, v in groups.items()})
for g in groups:
    finish(g)
