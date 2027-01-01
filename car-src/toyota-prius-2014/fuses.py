"""The open fuse box of the engine bay: its cover, the jump start terminal, relays, and fuses. bay.py puts it into its file.

Places are read off photos of open boxes: `P` takes a spot in such a picture, 400 to a unit, where right is the rear of the car and up is its middle, and a height above the deck that the fuses stand on.
The cover's outline is measured on the car like the rest of the bay."""
import sys
sys.path.insert(0, 'car-src/tools')
import model as m
import numpy as np
from shapes import curve, join, loft, pipe, rounded, slab, text

V = np.array
black, soot, deep = m.material('plastic', (.028, .028, .03), 0, .5), m.material('plastic_gray', (.075, .078, .082), 0, .6), m.material('dark', (.014, .014, .015), 0, .85)
steel, ivory, print_ = m.material('steel', (.52, .52, .53), .5, .34), m.material('relay_white', (.6, .59, .53), 0, .5), m.material('fuse_print', (.85, .85, .82), 0, .5)
blue, gray, maroon, red = m.material('relay_blue', (.02, .27, .6), 0, .45), m.material('relay_gray', (.045, .047, .052), 0, .5), m.material('relay_brown', (.13, .03, .025), 0, .5), m.material('terminal_red', (.55, .025, .035), 0, .42)
COLORS = {'5': (.42, .2, .05), '7.5': (.16, .05, .03), '10': (.5, .02, .03), '15': (.02, .1, .5), '20': (.62, .6, .04), '30': (.02, .3, .13), 'pink': (.75, .3, .25), 'red': (.6, .08, .09), 'yellow': (.75, .62, .16), 'pin': (.5, .5, .33)}
hue = {k: m.material('fuse_' + k.replace('.', '_'), c, 0, .3) for k, c in COLORS.items()}

REAR, FRONT = (V((5.56, .82)), V((6.97, .84))), (V((5.42, 3.27)), V((6.84, 3.29)))   # the cover's corners at the inner and the outer side
LID = (8.06, 7.74)                                                                  # its height at the rear and at the front
DECK = -.6                                                                          # the deck below that
OUTLINE = [(1000, 1395), (1000, 750), (862, 750), (838, 835), (40, 835), (40, 1300), (120, 1395)]
HINGE = (1170, .3)                                                                 # the hinge of the red cover: its place across the car, and its height


def P(x, y, h=0):
    t, s = (1000 - x) / 960, (y - 835) / 560
    a, b = REAR[0] * (1 - t) + FRONT[0] * t, REAR[1] * (1 - t) + FRONT[1] * t
    p = a * (1 - s) + b * s
    return V((p[0], LID[0] * (1 - t) + LID[1] * t + DECK + h, p[1]))


def B(x0, x1, y0, y1, low, high, mat, r=.02, bevel=.012, taper=0):
    """A block between two sides, two sides, and two heights."""
    return slab([P(x0, y0, high), P(x0, y1, high), P(x1, y1, high), P(x1, y0, high)], high - low, mat, r, bevel, taper)


def wall(points, low, high, thick, mat, grow=0):
    """A wall along the outline, `grow` outside of it."""
    p = V(rounded(points, 3, .18), float)
    a = np.roll(p, 1, 0) - np.roll(p, -1, 0)
    n = np.stack([a[:, 1], -a[:, 0]], 1) / np.linalg.norm(a, axis=1, keepdims=True)
    n *= np.sign(((p - p.mean(0)) * n).sum())
    at = lambda g, h: [P(*(q + k * g * 400), h) for q, k in zip(p, n)]
    return loft('w', [[tuple(v) for v in ring] for ring in zip(at(grow, low), at(grow, high), at(grow - thick, high), at(grow - thick, low))], mat, 35, True)


def mark(words, x, y, h, size, mat=print_):
    """Flat print that reads from the front of the car."""
    o = P(x, y, h)
    r, u = P(x, y + 40, h) - o, P(x + 40, y, h) - o
    r, u = r / np.linalg.norm(r), u / np.linalg.norm(u)
    return text(words, size, lambda a, b, c: tuple(o + r * a + u * b + (0, c, 0)), mat, .003)


def blade(x, y, amp, along=False, mat=None):
    """A small plug-in fuse. `along`: it lies along the car."""
    a, b = (20, 7) if along else (7, 20)
    c = mat or hue[amp]
    return [B(x - a, x + a, y - b, y + b, 0, .13, c, .01, .006), B(x - a - 2, x + a + 2, y - b - 3, y + b + 3, .085, .15, c, .014, .01)] + ([mark(amp, x, y, .151, .042, deep if amp == '20' else print_)] if amp else [])


def fuse_block(x, y, a, b, amp, color, high=.2):
    """A large fuse with a window over its link."""
    return [B(x - a, x + a, y - b, y + b, 0, high, hue[color], .02, .015), B(x - a * .55, x + a * .55, y - b * .7, y + b * .1, high - .02, high + .006, print_, .02, .004), mark(amp, x, y + b * .55, high + .002, .046, deep)]


def relay(x0, x1, y0, y1, high, mat):
    return [B(x0, x1, y0, y1, 0, high, mat, .03, .025), B(x0 + 4, x1 - 4, y0 + 4, y1 - 4, -.02, .06, deep, .02), B((x0 + x1) / 2 - 12, (x0 + x1) / 2 + 12, y0 - 3, y0 + 3, high - .12, high - .04, mat, .005, .004)]


def socket(x0, x1, y0, y1, high=.09, holes=2):
    """An empty place for a fuse or a relay."""
    at = np.linspace(y0, y1, holes + 2)[1:-1]
    return [B(x0, x1, y0, y1, 0, high, black, .015), B(x0 + 4, x1 - 4, y0 + 4, y1 - 4, high - .01, high + .002, deep, .01, .001)] + [B((x0 + x1) / 2 - 2, (x0 + x1) / 2 + 2, y - 4, y + 4, high, high + .012, steel, .003, .002) for y in at]


# name: place, amperage. They stand in five rows; in each the first is the one at the rear.
BLADES = {
    'abs_main_no2': (719, 1030, '7.5'), 'eng_wp': (690, 1030, '30'),
    'abs_main_no1': (847, 1096, '20'), 'etcs': (818, 1096, '10'), 'turn_haz': (789, 1096, '10'), 'ecu_b3': (760, 1096, '10'), 'ecu_b2': (690, 1096, '7.5'), 'am2': (660, 1096, '7.5'), 'p_con_main': (631, 1096, '7.5'), 'dcdc_s': (602, 1096, '5'), 'igct': (573, 1096, '30'),
    'drl': (545, 1170, '7.5'), 'h_lp_hi_main': (517, 1170, '20'),
    'h_lp_rh_hi': (639, 1238, '10'), 'h_lp_lh_hi': (610, 1238, '10'), 'ecu_b': (574, 1238, '7.5'), 'dome': (545, 1238, '10'), 'rad_no1': (517, 1238, '15'), 'mir_htr': (447, 1238, '10'), 'igct_no2': (418, 1238, '10'), 'pcu': (389, 1238, '10'),
    'ig2': (745, 1338, '20'), 'batt_fan': (648, 1338, '10'), 'efi_main': (550, 1338, '20'),
    'spare_30': (138, 1300, '30'), 'spare_10': (166, 1312, '10'), 'spare_7_5': (194, 1324, '7.5'),
}
BLOCKS = {
    'cds': (590, 1032, 18, 27, '30', 'red'), 'rdi': (551, 1032, 18, 27, '30', 'red'), 'htr': (512, 1032, 18, 27, '50', 'red'), 'p_con_mtr': (494, 1103, 23, 27, '30', 'pink'),
    'abs_mtr_2': (469, 1182, 19, 30, '30', 'pink'), 'abs_mtr_1': (429, 1182, 19, 30, '30', 'pink'), 'pi_2': (389, 1182, 19, 30, '40', 'pink'), 'eps': (770, 1200, 33, 40, '60', 'yellow'), 'pi_1': (698, 1200, 33, 40, '60', 'yellow'),
}
RELAYS = {'fan_no3': (906, 970, 1170, 1256, blue), 'fan_no1': (834, 898, 1160, 1250, blue), 'p_con_mtr': (890, 962, 1264, 1366, blue), 'eng_wp': (872, 982, 762, 826, blue), 'fan_no2': (192, 292, 1112, 1180, maroon), 'drl': (192, 290, 1188, 1254, blue), 'dim': (56, 176, 1040, 1144, gray), 'igct': (56, 176, 1156, 1262, gray)}
SOCKETS = {'mayday': (720, 744, 1072, 1120), 'amp_no1': (532, 556, 1072, 1120), 'amp_no2': (563, 587, 1146, 1194), 'h_lp_cln': (808, 862, 1006, 1064), 's_horn': (648, 672, 1008, 1052), 'h_lp_lh_lo': (318, 342, 1138, 1186), 'h_lp_rh_lo': (318, 342, 1214, 1262)}


def build():
    """The objects of the open box. What is left for bay.py: the box itself, whose hidden lower side has to clear the wheel arch."""
    for k, (x, y, amp) in BLADES.items():
        join('fuse_' + k, blade(x, y, amp))
    for k, x in (('igct_no3', 770), ('efi_no2', 698)):
        join('fuse_' + k, blade(x, 1262, None, True, hue['10']) + [mark('10', x, 1262, .151, .038)])
    for k, a in BLOCKS.items():
        join('fuse_' + k, fuse_block(*a))
    for k, a in SOCKETS.items():
        join('socket_' + k, socket(*a))
    for k, (x0, x1, y0, y1, mat) in RELAYS.items():
        join('relay_' + k, relay(x0, x1, y0, y1, .36 if mat is not gray else .42, mat))
    join('relay_s_horn', socket(832, 882, 1272, 1362, .09, 3))
    join('relay_h_lp', socket(200, 290, 1266, 1346, .09, 3))
    join('fuse_short_pin', blade(612, 1170, '', False, hue['pin']))
    join('relay_block', [B(446, 984, 882, 992, 0, .4, ivory, .03, .02), B(880, 984, 892, 992, .3, .425, ivory, .03, .02), B(600, 706, 906, 978, .39, .403, print_, .01, .002)] + [pipe([P(x, 945, .42), P(x, 945, .432)], .022, soot, 20) for x in (934, 964)] + [B(x0, x0 + 10, y, y + 12, .05, .3, ivory, .005) for x0 in (438, 982) for y in (900, 962)] +
         [mark(w, x, 942, .404, s, deep) for w, x, s in (('TOYOTA', 676, .035), ('RELAY', 644, .03), ('12V', 618, .03))])
    # the jump start terminal: a metal plate that stands on edge in front of a comb, and its red cover on a hinge at the outer side
    comb = [B(934, 962, 1044, 1150, 0, .22, black, .01, .006)] + [B(936, 960, y, y + 6, .2, .27, black, .004, .003) for y in np.linspace(1046, 1142, 7)]
    join('jump_terminal', [slab([P(931, 1048, .28), P(931, 1146, .28), P(925, 1146, .28), P(925, 1048, .28)], .22, steel, .008, .004)])
    c = P(937, 1098, .372)
    join('jump_terminal_cover', [B(906, 970, 1034, 1160, .3, .37, red, .03, .025)] + [B(*a, .1, .33, red, .006, .004) for a in ((906, 911, 1036, 1158), (965, 970, 1036, 1158))] + [B(914, 962, 1158, 1172, .27, .32, red, .006, .004), pipe([P(908, HINGE[0], HINGE[1]), P(968, HINGE[0], HINGE[1])], .028, red, 14)] +
         [pipe([c + (.07 * np.cos(t), 0, .07 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 33)], .007, print_, 6), pipe([c - (.045, 0, 0), c + (.045, 0, 0)], .008, print_, 6), pipe([c - (0, 0, .045), c + (0, 0, .045)], .008, print_, 6)])
    print('the red cover turns around', P(937, *HINGE).round(3))
    join('fuse_puller', [B(100, 104, y, y + 22, 0, .3, ivory, .006, .004) for y in (1290, 1322)] + [B(92, 112, y, y + 22, .26, .31, ivory, .006, .004) for y in (1290, 1322)] + [B(100, 104, 1290, 1344, .1, .16, ivory, .006, .004)])
    # the thick white cable of the converter, with its plug, and the smaller plug beside it
    join('converter_cable', [B(362, 428, 1048, 1128, 0, .3, ivory, .03, .02), B(352, 372, 1064, 1112, .1, .36, ivory, .02), pipe(curve([P(380, 1088, .26), P(330, 1080, .4), P(250, 1040, .42), P(165, 965, .36), P(126, 900, .2), P(116, 886, -.05), P(116, 884, -.2)]), .042, ivory, 18)])
    wires = [('wire_green', (.03, .3, .12)), ('wire_red', (.5, .03, .03)), ('wire_blue', (.03, .12, .45)), ('wire_gray', (.3, .3, .31)), ('wire_pink', (.65, .3, .35)), ('wire_dark', (.03, .03, .03))]
    join('fuse_box_wires', [B(214, 300, 1030, 1100, 0, .2, ivory, .02)] + [pipe(curve([P(292 - i * 7, 1050 + 9 * (i % 4), .18), P(272 - i * 7, 1035 + 7 * (i % 4), .27 + .015 * (i % 3)), P(200 - i * 3, 1000 + 5 * (i % 5), .22), P(110, 985 - 7 * (i % 5), .1), P(70, 960 - 6 * (i % 5), -.12)]), .011, m.material(*wires[i % 6], 0, .5), 8) for i in range(11)])
    join('main_terminal_cover', [slab([P(x, y, .3) for x, y in ((245, 885), (345, 850), (412, 935), (345, 1020), (280, 1000))], .3, black, .05, .02), B(210, 290, 885, 925, 0, .24, black, .02), B(236, 262, 893, 917, .235, .246, deep, .01, .001)])
    join('fuse_box_cover', [slab([P(*q, -DECK) for q in OUTLINE], .06, black, .14, .05), wall(OUTLINE, .27, .57, .03, black, .004), wall(OUTLINE, .2, .28, .04, black, .045)] + [B(20, 34, 1180, 1240, .12, .34, black, .01), B(14, 22, 1190, 1230, .12, .2, black, .006)])
    return comb + [slab([P(*q, 0) for q in OUTLINE], .4, black, .14, .02), wall(OUTLINE, -.3, .26, .03, black, -.006),
            B(432, 995, 868, 1002, 0, .07, soot, .02), B(500, 868, 1002, 1066, 0, .05, soot, .01), B(462, 868, 1072, 1134, 0, .05, soot, .01), B(360, 842, 1146, 1282, 0, .05, soot, .01), B(346, 812, 1286, 1292, 0, .22, black, .004), B(346, 812, 1376, 1382, 0, .16, black, .004), B(346, 352, 1286, 1382, 0, .18, black, .004), B(806, 812, 1286, 1382, 0, .18, black, .004), B(352, 806, 1292, 1376, 0, .05, soot, .01),
            B(892, 984, 1010, 1032, 0, .2, black, .01), B(120, 212, 1282, 1346, 0, .05, soot, .01), B(850, 858, 760, 836, 0, .24, black, .004), B(300, 312, 1100, 1270, 0, .14, black, .004)]
