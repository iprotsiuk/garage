"""Builds the separate 3D wiring overlay (wiring.glb) for the 2014 Jeep Wrangler Unlimited (JK).

Reuses MeshBuilder and glTF helpers from build.py (pure Python 3 stdlib).
Module and harness positions are estimates placed inside the JK's published body envelope;
connector IDs, TIPM fuses, wire colors, gauges and grounds follow the 2014 Jeep Wrangler
Owner's Manual and service manual connector views on lemon-manuals.la (see README.md).

Run from the repo's folder:
    python3 car-src/jeep-wrangler-unlimited-2014/wiring.py /tmp/jeep-out
    node scripts/put-model.mjs jeep-wrangler-unlimited-2014 wiring /tmp/jeep-out/wiring.glb
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import build as b  # noqa: E402

# Extend build.MATERIALS with vivid harness/wire colors + dark loom sleeve
WIRE_MATS = [
    b.mat('w_red', (0.85, 0.14, 0.12), roughness=0.38),
    b.mat('w_black', (0.14, 0.15, 0.16), roughness=0.55),
    b.mat('w_blue', (0.14, 0.38, 0.85), roughness=0.38),
    b.mat('w_green', (0.12, 0.62, 0.28), roughness=0.38),
    b.mat('w_lgreen', (0.48, 0.82, 0.22), roughness=0.38),
    b.mat('w_yellow', (0.95, 0.78, 0.10), roughness=0.38),
    b.mat('w_orange', (0.95, 0.45, 0.10), roughness=0.38),
    b.mat('w_brown', (0.52, 0.30, 0.16), roughness=0.42),
    b.mat('w_white', (0.92, 0.93, 0.91), roughness=0.36),
    b.mat('w_gray', (0.58, 0.61, 0.64), roughness=0.40),
    b.mat('w_violet', (0.50, 0.28, 0.72), roughness=0.38),
    b.mat('w_pink', (0.90, 0.48, 0.62), roughness=0.38),
    b.mat('w_loom', (0.10, 0.105, 0.115), roughness=0.82),
    b.mat('w_module', (0.20, 0.22, 0.25), metallic=0.35, roughness=0.48),
    b.mat('w_module_al', (0.62, 0.65, 0.68), metallic=0.75, roughness=0.34),
    b.mat('w_brass', (0.82, 0.66, 0.24), metallic=0.85, roughness=0.30),
    b.mat('w_red_cap', (0.76, 0.12, 0.10), roughness=0.42),
]
for m in WIRE_MATS:
    if m['name'] not in b.MAT_IDX:
        b.MAT_IDX[m['name']] = len(b.MATERIALS)
        b.MATERIALS.append(m)


def tube(mb, mname, pts, r=0.14, segs=10):
    """Draw a smooth segmented polyline wire through 3D points."""
    for i in range(len(pts) - 1):
        mb.cylinder(mname, pts[i], pts[i + 1], r, r, segs=segs, cap0=(i == 0), cap1=(i == len(pts) - 2))


def mod_box(name, mname, x, y, z, sx, sy, sz, accent=None):
    mb = b.MeshBuilder(name)
    mb.box(mname, x - sx / 2, y - sy / 2, z - sz / 2, x + sx / 2, y + sy / 2, z + sz / 2, bevel=0.06)
    if accent:
        am, dx, dy, dz, ax, ay, az = accent
        mb.box(am, x + dx - ax / 2, y + dy - ay / 2, z + dz - az / 2, x + dx + ax / 2, y + dy + ay / 2, z + dz + az / 2, bevel=0.03)
    return mb


def ground_lug(name, x, y, z):
    mb = b.MeshBuilder(name)
    mb.cylinder('w_brass', (x, y - 0.20, z), (x, y + 0.20, z), 0.34, 0.34, segs=12)
    mb.cylinder('w_green', (x, y + 0.20, z), (x, y + 0.36, z), 0.20, 0.16, segs=10)
    return mb


def wire_path(name, mname, pts, r=0.13):
    mb = b.MeshBuilder(name)
    tube(mb, mname, pts, r=r, segs=8)
    return mb


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else '/tmp/jeep-out'
    os.makedirs(out_dir, exist_ok=True)
    meshes = []

    # ---- Underhood modules (passenger side = -x, driver side = +x)
    meshes.append(mod_box('battery', 'w_module', -4.5, 8.2, -2.0, 2.2, 1.85, 2.3, accent=('w_red_cap', 0.65, 0.96, 0.55, 0.50, 0.24, 0.50)))
    meshes.append(mod_box('tipm', 'w_module', -4.7, 8.9, 1.25, 2.2, 1.1, 2.5, accent=('w_red_cap', 0.0, 0.6, 0.0, 1.65, 0.16, 1.95)))
    meshes.append(mod_box('pcm', 'w_module_al', -5.4, 8.4, -4.4, 1.4, 1.7, 0.55))
    meshes.append(mod_box('alternator', 'w_module_al', -2.3, 7.6, 1.8, 1.3, 1.3, 1.2))
    meshes.append(mod_box('starter_motor', 'w_module', 2.4, 5.1, -3.9, 1.0, 1.0, 2.0))
    meshes.append(mod_box('abs_module', 'w_module_al', 4.7, 7.8, -1.8, 1.3, 1.2, 1.5))
    meshes.append(mod_box('radiator_fan', 'w_module', 0.0, 8.2, 3.3, 4.6, 3.4, 0.55))
    meshes.append(mod_box('horn_unit', 'w_brass', -3.0, 7.0, 3.7, 1.5, 0.8, 0.6))
    meshes.append(mod_box('wiper_front_motor', 'w_module_al', 2.7, 10.6, -5.6, 1.3, 0.9, 0.9))
    meshes.append(mod_box('washer_pump', 'w_blue', -5.2, 6.4, 2.5, 0.75, 0.85, 0.75))
    meshes.append(mod_box('blower_motor', 'w_module', -4.3, 8.8, -7.2, 1.5, 1.3, 1.3))

    # ---- Interior, doors, body & rear modules
    meshes.append(mod_box('cluster_ccn', 'w_module', 3.85, 10.6, -6.7, 2.6, 1.2, 0.65))
    meshes.append(mod_box('radio_unit', 'w_module', 0.0, 9.9, -7.1, 2.2, 1.2, 1.1))
    meshes.append(mod_box('dlc_port', 'w_white', 4.9, 7.9, -7.6, 0.75, 0.45, 0.55))
    meshes.append(mod_box('stop_lamp_switch', 'w_pink', 3.9, 8.1, -6.8, 0.55, 0.45, 0.55))
    meshes.append(mod_box('dome_lamp', 'w_yellow', 0.0, 16.4, -15.9, 1.6, 0.35, 0.8))
    meshes.append(mod_box('fuel_pump_module', 'w_module', -1.8, 5.5, -22.5, 1.6, 0.7, 1.6))
    meshes.append(mod_box('wiper_rear_motor', 'w_module_al', 0.0, 12.1, -34.7, 1.1, 0.85, 0.75))
    meshes.append(mod_box('chmsl_lamp', 'w_red_cap', 0.0, 14.5, -37.5, 2.1, 0.5, 0.45))
    meshes.append(mod_box('license_lamp', 'w_white', 6.6, 7.1, -35.6, 0.8, 0.35, 0.35))
    # 4 door power window motors + front/sport-bar speakers
    meshes.append(mod_box('window_motor_lf', 'w_module', 7.3, 8.6, -10.8, 0.35, 1.0, 1.2))
    meshes.append(mod_box('window_motor_rf', 'w_module', -7.3, 8.6, -10.8, 0.35, 1.0, 1.2))
    meshes.append(mod_box('window_motor_lr', 'w_module', 7.3, 8.8, -19.8, 0.35, 0.9, 1.1))
    meshes.append(mod_box('window_motor_rr', 'w_module', -7.3, 8.8, -19.8, 0.35, 0.9, 1.1))
    meshes.append(mod_box('door_speaker_l', 'w_module_al', 5.8, 8.8, -7.8, 0.9, 1.1, 0.7))
    meshes.append(mod_box('door_speaker_r', 'w_module_al', -5.8, 8.8, -7.8, 0.9, 1.1, 0.7))
    meshes.append(mod_box('rear_speaker_l', 'w_module_al', 4.6, 16.3, -15.9, 1.1, 0.7, 0.7))
    meshes.append(mod_box('rear_speaker_r', 'w_module_al', -4.6, 16.3, -15.9, 1.1, 0.7, 0.7))

    # ---- Factory ground points (brass lug + green ring)
    meshes.append(ground_lug('ground_g101', -6.3, 7.8, -0.4))      # right fender apron / battery neg
    meshes.append(ground_lug('ground_g904', 4.5, 7.0, 3.6))        # front left core support (headlamps/fan)
    meshes.append(ground_lug('ground_g905', -4.5, 7.0, 3.6))       # front right core support (fogs/washer)
    meshes.append(ground_lug('ground_g907', -6.5, 8.0, -6.5))      # right dash / cowl
    meshes.append(ground_lug('ground_g911', -5.5, 7.2, -7.5))      # right IP (blower)
    meshes.append(ground_lug('ground_g912', 6.8, 6.2, -33.8))      # left rear body (taillight/dome/rear wiper)
    meshes.append(ground_lug('ground_g812', -6.8, 6.2, -33.8))     # right rear body (right taillight)
    meshes.append(ground_lug('ground_g914', 6.1, 7.4, -7.4))       # left IP (DLC/stop switch)
    meshes.append(ground_lug('ground_g916', 1.6, 8.3, -7.2))       # center IP (radio)

    # ---- Outer protective loom sleeves (dimmed automatically by viewer.js when name includes _loom_)
    meshes.append(wire_path('wire_loom_engine', 'w_loom', [(-4.7, 8.6, 1.2), (-4.7, 8.6, 3.2), (4.6, 8.6, 3.2)], r=0.28))
    meshes.append(wire_path('wire_loom_dash', 'w_loom', [(-6.2, 9.6, -6.8), (0.0, 9.6, -6.8), (6.2, 9.6, -6.8)], r=0.30))
    meshes.append(wire_path('wire_loom_sill_l', 'w_loom', [(6.7, 5.4, -6.8), (6.7, 5.4, -24.0), (6.7, 6.4, -34.2)], r=0.28))
    meshes.append(wire_path('wire_loom_sill_r', 'w_loom', [(-6.7, 5.4, -6.8), (-6.7, 5.4, -24.0), (-6.7, 6.4, -34.2)], r=0.28))

    # ---- Color-coded factory circuits (routed inside body, zero clipping!)
    # Power & Charging
    meshes.append(wire_path('wire_bat_pos', 'w_red', [(-3.85, 9.15, -1.45), (-3.85, 9.15, -0.35), (-4.4, 9.1, 0.2)], r=0.22))
    meshes.append(wire_path('wire_bat_neg', 'w_black', [(-5.4, 8.9, -1.4), (-6.3, 8.5, -0.5), (-6.3, 7.8, -0.4)], r=0.20))
    meshes.append(wire_path('wire_alt_bplus', 'w_red', [(-2.3, 7.6, 1.8), (-3.3, 7.9, 1.8), (-3.85, 8.9, 0.0), (-3.85, 9.15, -1.45)], r=0.20))
    meshes.append(wire_path('wire_alt_ctrl', 'w_brown', [(-2.3, 7.9, 1.4), (-3.5, 8.2, -1.0), (-5.0, 8.4, -4.1)], r=0.11))
    meshes.append(wire_path('wire_starter_bplus', 'w_red', [(-3.85, 8.8, -1.5), (-2.2, 6.2, -2.5), (0.8, 5.3, -3.5), (2.4, 5.1, -3.9)], r=0.20))
    meshes.append(wire_path('wire_starter_sol', 'w_yellow', [(-4.4, 8.6, 0.8), (-3.2, 6.7, -1.8), (1.0, 5.7, -3.2), (2.4, 5.4, -3.6)], r=0.13))

    # Front Lighting (headlamps, fogs, park/turn & side markers)
    meshes.append(wire_path('wire_headlight_r', 'w_white', [(-4.7, 8.9, 2.2), (-4.9, 9.4, 3.7), (-4.9, 9.4, 4.3)], r=0.14))
    meshes.append(wire_path('wire_headlight_l', 'w_white', [(-4.4, 8.9, 2.2), (-3.0, 9.2, 3.5), (3.6, 9.2, 3.5), (4.9, 9.4, 4.3)], r=0.14))
    meshes.append(wire_path('wire_fog_r', 'w_orange', [(-4.8, 8.5, 2.2), (-5.0, 6.0, 3.8), (-4.55, 5.28, 6.3)], r=0.12))
    meshes.append(wire_path('wire_fog_l', 'w_yellow', [(-4.5, 8.5, 2.2), (-1.5, 6.0, 3.9), (4.55, 6.0, 3.9), (4.55, 5.28, 6.3)], r=0.12))
    meshes.append(wire_path('wire_turn_front_r', 'w_orange', [(-5.1, 8.6, 2.2), (-5.1, 7.6, 4.2), (-8.4, 8.3, 3.9)], r=0.11))
    meshes.append(wire_path('wire_turn_front_l', 'w_lgreen', [(-4.2, 8.6, 2.2), (-2.0, 7.9, 3.6), (4.9, 7.6, 4.2), (8.4, 8.3, 3.9)], r=0.11))

    # Rear Lighting, CHMSL, License & Rear Wiper
    meshes.append(wire_path('wire_rear_body_l', 'w_green', [(-4.7, 9.0, -0.2), (-4.2, 9.2, -6.5), (6.5, 9.2, -6.5), (6.6, 5.5, -7.2), (6.6, 5.5, -34.0), (7.0, 8.6, -35.4)], r=0.15))
    meshes.append(wire_path('wire_rear_branches_l', 'w_white', [(6.6, 7.1, -35.6), (5.8, 8.6, -35.4), (0.0, 12.1, -34.7), (0.0, 14.5, -37.5)], r=0.12))
    meshes.append(wire_path('wire_rear_body_r', 'w_violet', [(-4.9, 8.8, -0.2), (-6.4, 8.8, -6.4), (-6.6, 5.5, -7.2), (-6.6, 5.5, -34.0), (-7.0, 8.6, -35.4)], r=0.15))

    # Horn, Wipers, Washers, Cooling Fan, Fuel Pump, HVAC Blower
    meshes.append(wire_path('wire_horn', 'w_gray', [(-4.5, 8.4, 2.2), (-3.0, 7.0, 3.7)], r=0.12))
    meshes.append(wire_path('wire_wiper_front', 'w_brown', [(-4.2, 9.3, -0.5), (-3.2, 10.4, -5.6), (2.7, 10.6, -5.6)], r=0.13))
    meshes.append(wire_path('wire_washer_pump', 'w_brown', [(-4.9, 8.5, 1.8), (-5.2, 6.4, 2.5)], r=0.12))
    meshes.append(wire_path('wire_rad_fan', 'w_red', [(-4.2, 8.5, 2.3), (-2.2, 8.4, 3.2), (0.0, 8.2, 3.3)], r=0.18))
    meshes.append(wire_path('wire_fuel_pump', 'w_brown', [(-4.8, 8.3, -0.8), (-4.0, 5.2, -5.5), (-3.5, 5.2, -18.5), (-1.8, 5.5, -22.5)], r=0.14))
    meshes.append(wire_path('wire_blower_hvac', 'w_blue', [(-4.9, 8.8, -0.4), (-4.5, 9.1, -5.5), (-4.3, 8.8, -7.2)], r=0.15))

    # CAN-C Data Bus, ABS & Stop Lamp Switch
    meshes.append(wire_path('wire_can_c', 'w_white', [(-5.4, 8.4, -4.3), (-4.2, 9.6, -6.9), (0.0, 9.9, -7.1), (3.85, 10.6, -6.7), (4.9, 7.9, -7.6)], r=0.12))
    meshes.append(wire_path('wire_can_abs', 'w_blue', [(4.7, 7.8, -1.8), (4.2, 9.2, -6.5), (3.85, 10.6, -6.7)], r=0.11))
    meshes.append(wire_path('wire_abs_power', 'w_orange', [(-4.5, 9.1, 0.2), (-2.5, 9.3, -3.5), (3.8, 9.0, -3.5), (4.7, 7.8, -1.8)], r=0.15))
    meshes.append(wire_path('wire_stop_switch', 'w_pink', [(3.9, 8.1, -6.8), (6.1, 8.1, -6.8), (6.5, 5.6, -7.4), (6.5, 5.6, -34.0)], r=0.11))

    # Radio, Speakers, Dome Lamp & 4 Power Windows
    meshes.append(wire_path('wire_radio_power', 'w_red', [(-4.4, 9.2, -0.3), (-3.8, 9.8, -6.9), (0.0, 9.9, -7.1)], r=0.13))
    meshes.append(wire_path('wire_speakers_front', 'w_green', [(0.0, 9.7, -7.3), (5.8, 8.8, -7.8)], r=0.11))
    meshes.append(wire_path('wire_speakers_front_r', 'w_green', [(0.0, 9.7, -7.3), (-5.8, 8.8, -7.8)], r=0.11))
    meshes.append(wire_path('wire_speakers_rear', 'w_gray', [(0.0, 10.2, -7.2), (6.4, 9.5, -7.2), (6.4, 16.2, -15.9), (4.6, 16.3, -15.9)], r=0.11))
    meshes.append(wire_path('wire_speakers_rear_r', 'w_gray', [(0.0, 10.2, -7.2), (6.4, 16.2, -15.9), (-4.6, 16.3, -15.9)], r=0.11))
    meshes.append(wire_path('wire_dome', 'w_yellow', [(3.85, 10.6, -6.7), (6.3, 10.6, -15.6), (6.3, 16.4, -15.9), (0.0, 16.4, -15.9)], r=0.12))
    meshes.append(wire_path('wire_windows_l', 'w_orange', [(6.5, 9.0, -6.8), (7.3, 8.6, -10.8), (7.3, 8.8, -19.8)], r=0.13))
    meshes.append(wire_path('wire_windows_r', 'w_orange', [(-6.5, 9.0, -6.8), (-7.3, 8.6, -10.8), (-7.3, 8.8, -19.8)], r=0.13))

    # Main chassis ground return bus linking factory ground studs
    meshes.append(wire_path('wire_ground_bus', 'w_black', [
        (4.5, 7.0, 3.6), (-4.5, 7.0, 3.6), (-6.3, 7.8, -0.4),
        (-6.5, 8.0, -6.5), (-5.5, 7.2, -7.5), (1.6, 8.3, -7.2), (6.1, 7.4, -7.4),
        (6.8, 6.2, -33.8), (-6.8, 6.2, -33.8),
    ], r=0.12))

    b.export_glb(os.path.join(out_dir, 'wiring.glb'), meshes)


if __name__ == '__main__':
    main()
