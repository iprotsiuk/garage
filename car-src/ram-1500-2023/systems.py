"""Builds the brake lines, the fuel system and the electrical parts of the 2023 Ram 1500 (4x4, 5.7L eTorque).
No scan yet: README.md says what is read off a drawing and what is an estimate. Where the lines run between two places is an estimate.
Run from the repo's folder: python3 car-src/ram-1500-2023/systems.py OUT_FOLDER
It writes brake_lines.glb, fuel.glb and electrical.glb."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
AXLE = -BASE                                                 # z of the rear axle
plastic = m.material('engine_plastic', (.03, .03, .032), 0, .55)
line_mat, hose = m.material('line', (.16, .17, .16), .4, .5), m.material('hose', (.025, .025, .027), 0, .7)
conduit = m.material('conduit', (.02, .02, .021), 0, .75)
alone = lambda name, *a: put(name, *a, twin=False)


def pipe(path, r=.036, mat=line_mat):
    return tube('tool', path, r, mat, sides=10)


def fitting(p, d, r=.075, mat=zinc):
    """The nut at the end of a metal line."""
    p, d = V(*p), V(*d) / np.linalg.norm(V(*d))
    return [tube('tool', [p, p + d * .13], r, mat, sides=6)]


def joint(p, d, mat=plug_black):
    """A plastic connector of a fuel or vapor line."""
    p, d = V(*p), V(*d) / np.linalg.norm(V(*d))
    return [rod(p - d * .12, p + d * .12, .085, mat, 16), brick(p + V(0, .07, 0), d, (0, 1, 0), .08, .05, .1, plug_grey)]


# ================ brakes: the control unit, the lines and the wheel speed sensors
start('brake_lines')
ICU = V(5.05, 8.4, 2.5)                                      # middle of the valve block, ahead of the left shock tower
module = [box(ICU + V(-.5, -.48, -.55), ICU + V(.5, .5, -.2), plastic), [box(ICU + V(-.45 + i * .1, -.4, -.57), ICU + V(-.42 + i * .1, .4, -.54), plastic) for i in range(9)], box(ICU + V(.2, -.75, -.5), ICU + V(.5, -.45, -.22), plastic)]
module += [plug(ICU + V(.35, -.74, -.36), (0, -1, 0), (0, 0, 1), .26, .24, .3)]
alone('abs_module', module)
alone('abs_module_bolts', [bolt(ICU + V(x, y, -.57), (0, 0, -1), .035, .3) for x in (-.42, .42) for y in (-.4, .42)])
alone('abs_unit', box(ICU + V(-.42, -.4, -.2), ICU + V(.42, .4, .24), cast), rod(ICU + V(0, -.04, .24), ICU + V(0, -.04, .85), .34, dark, 32), rod(ICU + V(0, -.04, .85), ICU + V(0, -.04, .89), .28, dark, 32))
alone('abs_bracket', box(ICU + V(-.6, -.5, -.18), ICU + V(.6, -.43, .8), frame_black), box(ICU + V(-.62, -2.2, .1), ICU + V(-.56, -.43, .6), frame_black), box(ICU + V(-.62, -2.42, .1), ICU + V(-.2, -2.36, .6), frame_black), box(ICU + V(-.62, -2.42, .1), ICU + V(-.56, -2.1, .6), frame_black))
alone('abs_bracket_bolts', [bolt(ICU + V(-.4, -2.36, z), (0, 1, 0), .07, .3) for z in (.22, .48)])
PORT = lambda i, row=0: ICU + V(-.3 + .2 * i, .4, .14 - .24 * row)   # the holes on top of the block
rise = lambda i, up: [PORT(i), PORT(i) + V(0, up, 0)]


def rail(z):
    """The inner face of the left frame rail, and the middle of its height."""
    return curve(z, [(-4, 4.12), (-6, 4.53), (-27.5, 4.53)]), curve(z, [(-3, 5.4), (-6, 4.7), (-27.5, 4.7)])


def along(down, zs, inward=0):
    """Points of a line that is clipped to the inner face of the left rail."""
    return [(rail(z)[0] - inward, rail(z)[1] - down, z) for z in zs]


RUN = (-5, -7, -11, -16, -21, -25, -27.5)
front_left = rise(0, .2) + [(4.55, 9.12, 2.6), (4.38, 8.9, 2.5), (4.38, 8.4, 2.45), (4.38, 7.2, 2.35), (4.42, 6.35, 1.6), (4.45, 6.2, 0), (4.47, 6.2, -1.5), (4.74, 6.2, -1.95)]
alone('brake_line_front_left', pipe(front_left), fitting(PORT(0), (0, 1, 0)), fitting((4.76, 6.2, -1.95), (-1, 0, 0)))
front_right = rise(3, .55) + [(4.4, 9.58, 2.66), (4.03, 9.1, 2.72), (4.0, 8.4, 2.78), (3.88, 6.6, 2.92), (3.8, 5.3, 3.02), (3.42, 3.75, 2.95), (2.8, 3.1, 2.85), (0, 3.08, 2.76), (-2.8, 3.1, 2.85), (-3.42, 3.75, 2.95), (-3.8, 5.3, 3.02), (-3.92, 6.3, 2.7), (-4.32, 6.35, 1.6), (-4.42, 6.2, 0), (-4.44, 6.2, -1.5), (-4.74, 6.2, -1.95)]
alone('brake_line_front_right', pipe(front_right), fitting(PORT(3), (0, 1, 0)), fitting((-4.76, 6.2, -1.95), (1, 0, 0)), [box((x - .05, 3.02, 2.66), (x + .05, 3.16, 2.84), plastic) for x in (-1.6, 1.6)])
back = [(4.3, 5.33, -29.6), (4.2, 6.1, -30.6), (4.1, 6.27, -31.3), (4.1, 6.25, -33.0), (4.12, 6.3, -34.6), (4.2, 6.45, -36.5)]
rear_left = rise(1, .33) + [(4.5, 9.28, 2.6), (4.27, 9.0, 2.5), (4.26, 8.4, 2.42), (4.26, 7.2, 2.2), (4.3, 6.35, 1.3), (4.28, 6.2, -1.4), (4.18, 6.18, -1.9), (4.08, 5.95, -2.6), (4.04, 5.55, -3.4)] + along(.25, RUN) + back + [(4.26, 6.5, -38.0), (4.33, 6.5, AXLE - 1.6)]
alone('brake_line_rear_left', pipe(rear_left), fitting(PORT(1), (0, 1, 0)), fitting((4.36, 6.5, AXLE - 1.6), (-1, 0, 0)))
rear_right = rise(2, .45) + [(4.45, 9.43, 2.6), (4.15, 9.05, 2.5), (4.14, 8.4, 2.4), (4.14, 7.2, 2.05), (4.17, 6.35, 1.1), (4.15, 6.2, -1.4), (4.05, 6.1, -1.9), (3.95, 5.85, -2.6), (3.9, 5.42, -3.4)] + along(.38, RUN) + [(q[0], q[1] - .1, q[2]) for q in back[:4]] + [(4.05, 6.2, -34.5), (3.92, 6.4, -34.85), (3.7, 6.75, -35.0), (3.0, 6.9, -34.95), (0, 6.95, -34.95), (-3.0, 6.9, -34.95), (-3.9, 6.75, -35.2), (-4.2, 6.5, -37.0), (-4.33, 6.5, AXLE - 1.6)]
alone('brake_line_rear_right', pipe(rear_right), fitting(PORT(2), (0, 1, 0)), fitting((-4.36, 6.5, AXLE - 1.6), (1, 0, 0)))
clips = [[box((rail(z)[0] - .06, rail(z)[1] - .55, z - .08), (rail(z)[0] + .08, rail(z)[1] + .12, z + .08), plastic)] for z in (-9, -13, -18, -22, -26)]
alone('line_clips', clips)
master = []
for i, z in enumerate((-1.68, -1.08)):
    master += [pipe([(3.22, 11.15, z), (3.05, 11.15, z), (2.98, 10.95, z + .05), (3.3, 10.45, z + .25), (4.05 + .12 * i, 9.75, z + .8), (4.3 + .1 * i, 9.45, 1.0), (4.62 + .3 * i, 9.4, 2.0), PORT(.5 + 2 * i, 1) + V(0, .45, .02), PORT(.5 + 2 * i, 1)]), fitting((3.24, 11.15, z), (-1, 0, 0)), fitting(PORT(.5 + 2 * i, 1), (0, 1, 0))]
alone('brake_lines_master', master)
# wheel speed sensors: the front one in the hub, the rear one at the end of the axle
p = V(*around(TIRE, 0, .98, 62, 7.5))
wire = [(7.34, p[1], p[2]), (7.1, p[1] + .1, p[2] - .3), (6.85, 5.5, -.7), (6.5, 6.0, -1.7), (5.7, 6.45, -1.95), (5.2, 6.5, -1.9)]
put('front_wheel_speed_sensor', rod(p + V(-.08, 0, 0), p + V(.44, 0, 0), .07, plastic), box(p + V(-.18, -.1, -.1), p + V(-.02, .1, .1), plastic), box(p + V(-.06, -.05, -.05), p + V(.0, .05, .32), plastic), pipe(wire, .03, rubber), plug((5.22, 6.5, -1.9), (-1, 0, 0), w=.17, h=.14))
put('front_wheel_speed_sensor_bolt', bolt(p + V(-.06, 0, .24), (-1, 0, 0), .04, .3))
q = V(6.72, 4.42, AXLE + .28)
wire = [(6.62, 4.62, AXLE + .4), (6.5, 4.95, AXLE - .3), (6.6, 5.3, AXLE - 1.2), (6.3, 6.1, AXLE - 1.45), (5.7, 6.35, AXLE - 1.25), (5.4, 6.4, AXLE - 1.15)]
put('rear_wheel_speed_sensor', rod(q, q + V(.36, -.16, -.05), .065, plastic), box(q + V(-.14, .02, .02), q + V(.06, .24, .16), plastic), pipe(wire, .03, rubber), plug((5.42, 6.4, AXLE - 1.15), (-1, 0, 0), w=.17, h=.14))

# ================ fuel: tank, pump, lines and the vapor canister
start('fuel')
tank_mat = m.material('tank', (.05, .05, .052), 0, .6)


def section(x0, x1, y0, y1, z, r=.3):
    return [(x, y, z) for x, y in round_off([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)]


TANK = [(1.95, 3.6, 3.35, 4.8, -21.9), (1.68, 3.84, 3.05, 5.06, -22.15), (1.65, 3.9, 3.0, 5.1, -22.6), (1.65, 3.9, 3.0, 5.1, -28.5), (1.65, 3.92, 3.0, 5.6, -29.1), (1.65, 3.92, 3.0, 5.6, -31.2), (1.3, 3.92, 3.05, 5.45, -31.75), (1.05, 3.92, 3.15, 5.15, -32.4), (1.05, 3.9, 3.2, 5.15, -33.9), (1.3, 3.65, 3.5, 4.9, -34.25)]
tank = [loft('tool', [section(*s) for s in TANK], tank_mat), [box((1.62, 3.3, z - .06), (3.95, 4.8, z + .06), tank_mat) for z in (-23.2, -25.4, -26.6, -29.7, -30.8)], [box((x - .06, 2.96, -28.0), (x + .06, 3.1, -22.6), tank_mat) for x in (2.2, 2.8, 3.4)]]
FILL, PUMP = V(3.4, 5.1, -33.05), V(2.75, 5.6, -29.98)
alone('fuel_tank', tank, rod(FILL, FILL + V(0, .28, 0), .2, tank_mat, 28), rod(PUMP - V(0, .05, 0), PUMP + V(0, .03, 0), .8, tank_mat, 48))
strap = [(4.3, 5.02), (4.02, 4.98), (3.985, 4.8), (3.985, 3.15), (3.75, 2.92), (1.75, 2.92), (1.58, 3.1), (1.58, 3.62), (.56, 3.66), (.54, 5.12), (.8, 5.2)]
short = strap[:7] + [(1.58, 5.12), (1.35, 5.2)]
STRAPS = ((-23.9, short), (-28.2, strap))
alone('fuel_tank_straps', [prism(ribbon(o, .05), 'z', z - .18, z + .18, frame_black) for z, o in STRAPS])
alone('fuel_tank_strap_bolts', [bolt((4.22, 4.98, z), (0, -1, 0), .08, .3) for z, _ in STRAPS])
# the skid plate below the tank: four ribs along the truck with slots in them, two arms up to the straps, a bracket to the rail at each end
G = [(1.62, 2.86), (1.72, 2.72), (2.1, 2.72), (2.18, 2.8), (2.36, 2.8), (2.44, 2.72), (2.72, 2.72), (2.8, 2.8), (2.98, 2.8), (3.06, 2.72), (3.34, 2.72), (3.42, 2.8), (3.6, 2.8), (3.68, 2.72), (4.0, 2.72), (4.08, 2.84)]
guard = prism(ribbon(G, .035), 'z', -33.7, -21.95, frame_black)
for s, x0, x1 in ((1, 1.5, 2.2), (-1, 3.5, 4.2)):                 # its corners are cut off at an angle
    cut(guard, prism([(x0 if s > 0 else x1, -33.8), (x1 if s > 0 else x0, -33.8), (x0 if s > 0 else x1, -33.2)], 'y', 2.5, 3))
for x, zs in ((1.91, (-23.2, -26.2, -29.4, -32.4)), (2.58, (-22.9, -27.3, -32.0)), (3.2, (-23.4, -28.6, -32.5)), (3.84, (-23.0, -26.4, -29.6, -32.2))):
    for z in zs:
        cut(guard, prism(round_off([(x - .07, z - .42), (x + .07, z - .42), (x + .07, z + .42), (x - .07, z + .42)], .065), 'y', 2.5, 3))
ARMS = ([(1.74, 2.76), (1.5, 2.84), (1.46, 3.0), (1.46, 4.1)], -23.9), ([(1.74, 2.76), (1.5, 2.84), (1.46, 3.0), (1.46, 3.5), (1.38, 3.58), (.85, 3.585)], -28.2)
FEET = ([(3.98, 2.76), (4.4, 2.8), (4.62, 3.6), (4.72, 3.71), (5.2, 3.71)], -22.9), ([(3.9, 2.76), (4.12, 2.82), (4.16, 3.0), (4.16, 5.55), (4.22, 5.68), (4.6, 5.7)], -33.0)
alone('fuel_tank_skid_plate', guard, [prism(ribbon(o, .04), 'z', z - .17, z + .17, frame_black) for o, z in ARMS + FEET])
alone('fuel_tank_skid_plate_nuts', nut((1.44, 3.85, -23.9), (-1, 0, 0), .08), nut((1.08, 3.565, -28.2), (0, -1, 0), .08))
alone('fuel_tank_skid_plate_bolts', bolt((4.98, 3.69, -22.9), (0, -1, 0), .08, .3), bolt((3.84, 2.7, -33.0), (0, -1, 0), .08, .12))
top = PUMP + V(0, .03, 0)
alone('fuel_pump_lock_ring', cut(rod(top, top + V(0, .06, 0), .74, steel, 48), rod(top - V(0, 1, 0), top + V(0, 1, 0), .56, steel, 48)), [brick(top + V(.65 * math.cos(q), .05, .65 * math.sin(q)), (0, 1, 0), (math.cos(q), 0, math.sin(q)), .12, .05, .06, steel) for q in np.radians(np.arange(0, 360, 45))])
low = V(PUMP[0], 3.12, PUMP[2])
alone('fuel_pump', rod(top, top + V(0, .08, 0), .55, plastic, 40), rod(top + V(-.2, .05, .1), top + V(-.2, .22, .1), .2, plastic, 28), rod(top + V(.2, .05, -.12), top + V(.2, .25, -.12), .12, plastic), box(top + V(-.28, .05, -.42), top + V(.02, .17, -.24), plastic), plug(top + V(-.13, .15, -.33), (0, 1, 0), (0, 0, 1), .22, .15, .12),
      rod(low, low + V(0, 1.35, 0), .52, plastic, 36), [rod(low + V(x, 1.3, z), V(PUMP[0] + x, PUMP[1], PUMP[2] + z), .04, steel) for x, z in ((-.35, -.3), (.35, -.3), (0, .42))])
arm = low + V(.55, .75, 0)
alone('fuel_level_sensor', box(arm + V(-.05, -.18, -.12), arm + V(.05, .2, .12), plastic), tube('tool', [arm + V(.06, 0, 0), arm + V(.1, .5, .75), arm + V(.05, .52, .8)], .015, steel, sides=8, bend=False), box(arm + V(-.1, .42, .72), arm + V(.18, .62, 1.05), dark))
# lines
out = top + V(.2, .18, -.12)
fuel_end = seat((1.98, 3.52, 1.45))
up = [(4.02, 5.75, -4.0), (4.12, 6.5, -3.75), (3.8, 7.6, -3.93), (3.2, 8.6, -4.02), (2.75, 9.5, -3.98), (2.45, 9.72, -3.5)]
supply = [out, out + V(.22, .02, .1), (3.4, 5.76, -29.4), (3.9, 5.7, -28.6), (4.3, 5.3, -27.85), (4.42, 4.9, -27.35)] + along(.12, RUN[-2::-1]) + up + [(2.15, 9.74, -3.1), tuple(fuel_end)]
alone('fuel_supply_line', pipe(supply, .042), joint(out + V(.12, .01, .05), (1, 0, .4)), joint((2.13, 9.74, -3.05), (-.1, 0, 1)))
CAN = [(.62, 1.55, 3.85, 4.95, -24.75), (.6, 1.57, 3.8, 5.02, -25.0), (.6, 1.57, 3.8, 5.02, -28.0), (.62, 1.55, 3.85, 4.95, -28.05), (.62, 1.55, 3.85, 4.95, -28.35), (.62, 1.57, 3.85, 5.0, -28.4), (.65, 1.55, 3.9, 4.95, -30.5), (.8, 1.4, 4.1, 4.8, -30.75)]
can = [loft('tool', [section(*s, r=.12) for s in CAN], plastic), [box((.57, 3.77, z - .03), (1.6, 5.05, z + .03), plastic) for z in np.arange(-27.6, -25, .45)]]
NECK = (V(1.3, 4.7, -24.6), V(1.0, 4.35, -24.6))
can += [rod(q - V(0, 0, .3), q, .07, plastic) for q in NECK]
alone('vapor_canister', can)
alone('evap_monitor', box((.88, 4.25, -31.05), (1.32, 4.7, -30.72), plastic), rod((1.1, 4.68, -30.9), (1.1, 4.86, -30.9), .1, plastic), plug((.9, 4.45, -30.9), (-1, 0, 0), w=.18, h=.14, length=.12))
alone('canister_vent_hose', tube('tool', [(1.1, 4.8, -30.9), (1.08, 5.05, -31.15), (1.02, 5.5, -31.85), (1.3, 6.05, -32.05), (1.9, 6.4, -31.7), (2.6, 6.45, -31.0), (4.4, 6.45, -30.5), (6.0, 6.25, -30.3), (7.2, 6.2, -30.25), (7.55, 6.45, -30.25)], .09, hose, sides=14))
F = V(7.55, 6.6, -30.25)
alone('canister_filter', tube('tool', [F + V(0, y, 0) for y in (-.12, 0, .05, .5, .52, .58, .6, 1.1, 1.2)], [.12, .2, .3, .3, .33, .33, .3, .3, .2], plastic, sides=32, bend=False))
purge = [NECK[1] - V(0, 0, .05), (1.0, 4.38, -24.0), (1.15, 4.5, -22.6), (1.5, 4.6, -21.5), (2.8, 4.7, -21.2), (4.1, 4.5, -20.6), (4.55, 4.21, -19.6)] + along(.52, (-17, -12, -7, -5)) + [(3.86, 5.6, -4.03), (3.92, 6.4, -3.97), (3.6, 7.6, -4.03), (2.95, 8.55, -4.05), (2.2, 9.15, -4.05), (1.2, 9.6, -4.05), (0, 9.65, -4.04), (-2.2, 9.7, -3.98), (-2.72, 10.0, -3.3), (-2.62, 10.2, -1.5), (-2.62, 10.2, .7)]
alone('purge_line', pipe(purge, .04), joint(NECK[1] + V(0, 0, .02), (0, 0, 1)), joint((-2.62, 10.2, .72), (0, 0, 1), m.material('joint_red', (.5, .06, .05), 0, .5)))
P = V(-2.62, 10.2, .8)
alone('purge_solenoid', rod(P, P + V(0, 0, .16), .07, plastic), rod(P + V(0, 0, .14), P + V(0, 0, .58), .17, plastic, 28), rod(P + V(0, 0, .58), P + V(0, 0, .74), .07, plastic), box(P + V(-.22, -.24, .22), P + V(.22, -.14, .5), plastic), plug(P + V(-.14, .05, .28), (-1, .2, 0), w=.17, h=.13, length=.2),
      tube('tool', [P + V(0, 0, .66), P + V(.1, .06, .95), P + V(.6, .1, 1.2), P + V(1.2, .06, 1.05), P + V(1.52, .0, .85), tuple(seat((-.78, 4.0, 5.3)))], .065, hose, sides=12))
alone('canister_tank_line', pipe([NECK[0] - V(0, 0, .05), (1.32, 4.75, -24.42), (1.35, 5.05, -24.3), (1.55, 5.2, -24.4), (2.0, 5.2, -24.9), (2.2, 5.2, -27.0), (2.35, 5.4, -28.6), (2.5, 5.85, -29.2), top + V(-.2, .2, .22)], .045))
filler = [(9.35, 10.75, -31.8), (9.13, 10.35, -31.7), (8.9, 9.4, -31.2), (8.7, 8.2, -30.72), (8.2, 7.4, -30.75), (6.8, 7.05, -31.0), (5.2, 6.95, -31.25), (4.3, 6.87, -31.8), (3.65, 6.55, -32.75), tuple(FILL + V(0, .32, 0)), tuple(FILL + V(0, .06, 0))]
alone('fuel_filler_tube', tube('tool', filler, [.3, .27, .23, .22, .22, .22, .22, .22, .23, .24, .24], frame_black, sides=24), tube('tool', [(9.32, 10.7, -31.79), (9.42, 10.86, -31.82)], .33, plastic, sides=32), rod((9.4, 10.83, -31.815), (9.44, 10.895, -31.825), .2, dark, 28))
alone('fuel_filler_clamp', clamp(FILL + V(0, .2, 0), (0, 1, 0), .27))
S_ = V(5.6, 6.6, -30.98)
alone('tank_pressure_sensor', pipe([top + V(.1, .08, -.42), top + V(.12, .3, -.5), (3.4, 6.05, -30.65), (4.0, 6.5, -30.78), (4.7, 6.6, -30.92), tuple(S_), (6.8, 6.55, -30.8), (7.95, 7.12, -30.76)], .045), rod(S_ - V(.25, 0, 0), S_ + V(.25, 0, 0), .08, plastic), box(S_ + V(-.1, -.22, -.1), S_ + V(.1, 0, .1), plastic), plug(S_ + V(0, -.2, 0), (0, -1, 0), (0, 0, 1), .15, .12, .1))

# ================ electrical: fuse box, engine computer, cables, harnesses and oxygen sensors
start('electrical')
C0, C1 = V(4.92, 9.85, -2.05), V(5.1, 11.2, 0)               # the engine computer, on the inner side of the battery
fins = [box((C0[0] - .1, C0[1] + .08, z - .02), (C0[0], C1[1] - .08, z + .02), cast) for z in np.linspace(C0[2] + .12, C1[2] - .12, 18)]
SOCKETS = [V(C0[0], 10.45, z) for z in (-1.5, -.5)]
alone('engine_computer', box(C0, C1, cast), fins, [box(q + V(-.22, -.36, -.17), q + V(.02, .36, .17), plastic) for q in SOCKETS], [rod((C0[0] - .02, y, z), (C1[0], y, z), .1, cast) for y, z in ((C0[1] + .08, C0[2] - .04), (C1[1] - .08, C0[2] - .04), (C1[1] - .08, C1[2] + .04))])
alone('engine_computer_bolts', [bolt((C0[0] - .02, y, z), (-1, 0, 0), .05, .3) for y, z in ((C0[1] + .08, C0[2] - .04), (C1[1] - .08, C0[2] - .04), (C1[1] - .08, C1[2] + .04))])
alone('engine_computer_plugs', [[box(q + V(-.42, -.32, -.14), q + V(-.22, .32, .14), plug_black), box(q + V(-.45, -.38, -.05), q + V(-.4, .3, .05), plug_grey), tube('tool', [q + V(-.33, -.28, 0), q + V(-.35, -.55, .05), q + V(-.42, -.9, .1 if q[2] < -1 else -.3)], [.12, .11, .1], conduit, sides=14)] for q in SOCKETS])
D0, D1 = V(5.55, 9.75, 1.45), V(7.35, 10.6, 3.7)             # the fuse box, between the battery and the headlight
alone('fuse_box_tray', box(D0 + V(-.05, -.25, -.05), V(D1[0] + .05, D0[1] + .1, D1[2] + .05), plastic), [box((x, 9.42, z), (x + .3, 9.52, z + .3), frame_black) for x in (5.7, 6.9) for z in (1.6, 3.2)], [box((7.2, 9.42, z), (9.2, 9.5, z + .3), frame_black) for z in (2.5, 3.3)])
fuse_colors = [m.material(f'fuse_{n}', c, 0, .4) for n, c in (('red', (.6, .05, .04)), ('blue', (.05, .2, .6)), ('yellow', (.75, .6, .05)), ('green', (.08, .45, .12)))]
cells = [box((D0[0] + .55 + .1 * i, D1[1], z), (D0[0] + .61 + .1 * i, D1[1] + .06, z + .16), fuse_colors[(i * 3 + j) % 4]) for j, z in enumerate((1.6, 1.85, 3.3)) for i in range(11)]
cells += [box((D0[0] + .55 + .34 * i, D1[1], z), (D0[0] + .82 + .34 * i, D1[1] + .2, z + .3), dark) for i in range(3) for z in (2.2, 2.6, 2.95)] + [box((D0[0] + 1.35 - .02, D1[1], 2.15), (D0[0] + 1.35 + .28, D1[1] + .16, 2.5), plug_grey)]
studs_ = [[rod((D0[0] + .22, D1[1], z), (D0[0] + .22, D1[1] + .16, z), .045, zinc, 12), box((D0[0] + .08, D1[1], z - .09), (D0[0] + .42, D1[1] + .04, z + .09), red)] for z in np.linspace(1.7, 3.45, 7)]
alone('fuse_box', box(D0 + V(0, .1, 0), D1, plastic), cells, studs_)
alone('fuse_box_bolts', [bolt((D0[0] + x, D1[1], z), (0, 1, 0), .05, .3) for x, z in ((.5, 2.12), (.5, 3.12), (1.66, 2.75))])
lid = loft('tool', [[(x, y, z) for x, z in round_off([(D0[0] - w, D0[2] - w), (D1[0] + w, D0[2] - w), (D1[0] + w, D1[2] + w), (D0[0] - w, D1[2] + w)], .15)] for y, w in ((D1[1] - .1, .05), (D1[1] + .28, .05), (D1[1] + .36, -.06))], plastic)
cut(lid, box(D0 + V(-.02, .5, -.02), V(D1[0] + .02, D1[1] + .27, D1[2] + .02), plastic))
cut(lid, box((5.3, 10.4, 1.35), (5.64, 10.98, 1.86), plastic))                              # where the battery cable goes in
alone('fuse_box_cover', lid, [box((x, D1[1] + .35, 1.75), (x + .05, D1[1] + .385, 3.4), plastic) for x in np.linspace(5.85, 7.0, 6)], [box((x, D1[1] - .22, z), (x + .3, D1[1] + .1, z + .05), plastic) for x in (5.8, 6.8) for z in (D0[2] - .1, D1[2] + .05)])
# cables of the 12 V battery
alone('battery_cable_positive', tube('tool', [(5.62, 11.7, .5), (5.45, 11.72, .85), (5.42, 11.4, 1.2), (5.38, 10.95, 1.45), (5.5, 10.72, 1.7)], .085, red, sides=14), box((5.46, D1[1] + .04, 1.62), (5.86, D1[1] + .08, 1.78), zinc))
alone('battery_cable_positive_nut', nut((D0[0] + .22, D1[1] + .08, 1.7), (0, 1, 0), .05, .08, .03))
ground = seat((2.2, 2.5, .14))
alone('battery_cable_negative', tube('tool', [(5.62, 11.7, -1.75), (5.45, 11.6, -2.1), (5.4, 10.9, -2.4), (5.4, 9.8, -2.6), (5.15, 9.5, -3.2), (4.75, 9.42, -3.75), (3.9, 9.42, -3.85), (3.0, 9.1, -3.82), (2.45, 8.7, -3.82), tuple(ground - V(0, 0, .06))], .08, black, sides=14), tube('tool', [(5.62, 11.72, -1.7), (5.6, 11.8, -2.2), (6.4, 11.4, -2.45), (7.3, 10.2, -2.5), (7.85, 9.72, -2.3)], .05, black, sides=12), rod(ground - V(0, 0, .09), ground - V(0, 0, .02), .11, zinc), box((7.72, 9.66, -2.4), (7.98, 9.7, -2.2), zinc))
alone('battery_ground_bolts', bolt(ground - V(0, 0, .09), (0, 0, -1), .07, .3), bolt((7.86, 9.7, -2.3), (0, 1, 0), .06, .2))
# harnesses
alone('engine_bay_harness', tube('tool', [(4.5, 9.5, -1.4), (4.56, 9.42, -.7), (4.95, 9.3, .4), (5.25, 9.3, 1.2), (5.6, 9.45, 1.7)], .11, conduit, sides=14), tube('tool', [(7.42, 9.75, 1.6), (7.6, 10.1, 1.1), (7.58, 10.4, 0), (7.58, 10.4, -2.6), (7.4, 10.35, -3.6), (6.9, 10.3, -4.17)], .12, conduit, sides=14), rod((6.92, 10.3, -4.17), (6.96, 10.3, -4.0), .26, rubber, 28),
      tube('tool', [(6.4, 9.6, 3.75), (6.3, 9.6, 4.4), (6.2, 10.0, 5.3), (6.6, 10.3, 5.9)], .07, conduit, sides=12), plug((6.6, 10.3, 5.85), (.2, .1, 1), w=.24, h=.2))
back = [(4.3, 5.5, -29.6), (4.2, 6.24, -30.55), (4.1, 6.42, -31.3), (4.1, 6.38, -33.0), (4.1, 6.43, -34.6), (4.1, 6.2, -37.5), (4.2, 6.1, -40.3), (4.2, 6.15, -44), (4.2, 6.3, -46.6)]
alone('chassis_harness', tube('tool', [(5.2, 7.2, -4.2), (5.1, 6.95, -3.95), (4.75, 6.4, -3.93), (4.4, 6.02, -3.92), (4.2, 5.6, -4.12)] + along(-.07, RUN[1:], .03) + back, .06, conduit, sides=12), rod((5.24, 7.3, -4.19), (5.14, 7.1, -4.05), .2, rubber, 24), plug((4.2, 6.3, -46.55), (0, .1, -1), w=.26, h=.2),
      tube('tool', [(4.3, 5.5, -29.6), (4.15, 5.85, -29.65), (3.6, 6.07, -29.8), (3.0, 6.08, -30.1), (2.72, 6.0, -30.25)], .04, conduit, sides=10))
# oxygen sensors: one ahead of each converter and one between its two parts
sensor = lambda p, d: [tube('tool', [p, p + d * .14], .12, zinc, sides=6), rod(p + d * .14, p + d * .5, .09, steel, 20), rod(p + d * .5, p + d * .62, .07, rubber)]
a, b = V(3.3, 4.4, -5.0), V(3.6, 4.12, -8.5)
u = (b - a) / np.linalg.norm(b - a)
for name, p, d, end, out in (('upstream', V(3.12, 4.86, -4.27), V(.6, .75, .3), (3.55, 5.95, -3.72), (0, 1, 0)), ('downstream', a + u * 1.68, V(.7, .6, 0), (4.1, 4.86, -5.95), (0, 0, 1))):
    d = d / np.linalg.norm(d)
    p, e = p + d * (.27 if name == 'upstream' else .49), V(*end)
    put(f'oxygen_sensor_{name}', sensor(p, d), pipe([p + d * .6, p + d * .78, (p + d * .85 + e) / 2, e], .035, rubber), plug(e, out, (1, 0, 0), .18, .15, .2))

for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
