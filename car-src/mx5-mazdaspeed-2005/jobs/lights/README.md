# Wiring: exterior lights
File key `lights`: 140 objects, 224,000 triangles, 2.27 MB packed. 61 wires, 125 parts, 11 circuits, 491 joints. All places are final car coordinates (cm): never run `shift.py` on this folder.

Goes in together with `../wiring-power/` and `../wiring-power/grommet/`, after or with the final body, rear body, dashboard, gauge cluster, pedals, exterior, gearbox, bay parts at the scan places and the version of the set `wiring` for seats, belts and trim (its connector X-07 sits outside the side wall), and the seats, belts and trim of `cabin`. It does not fit the `wiring` of 10:54 UTC. All ways are fitted to the real parts of those sets.

## Merge
`model/join/build_app.py CLEAN_APP OUT_APP POWER_DIR LIGHTS_DIR TOOLS_DIR` does steps 1 to 6 on a copy of the app.
1. `next-tools/merge.py APP power POWER_DIR`, then the same with `lights`. Copy power.glb.txt and lights.glb.txt to `model/`.
2. `circuits.js` is not handled by merge.py: copy it to `data/power/` and `data/lights/`, import both in `data/circuits.js` and add `...power, ...lights`.
3. `data/areas.js`: `power: { name: 'starting and charging wiring', area: 'cabin', model: 'model/power.glb.txt' }`, `lights: { name: 'exterior light wiring', area: 'cabin', model: 'model/lights.glb.txt' }`.
4. `js/viewer.js`, function `circuit`: change the test to `n.startsWith('wire_') || /harness/.test(n) || parts[owner[n]]?.colors`. Without it our wires are too thin to see.
5. Texts of the set `wiring` that become too narrow (wireFeed, wireFuseRoom, wireRoomFeed, wireGroundJoint, wireGroundDash, wireX05, wireX06, wireX07): the new ones are in build_app.py.
6. Old objects out, see below.
7. `anchors.json` and `x_lights.blend` to `model-src/jobs/lights/`, the same for power. Take out the joints in `removed_joints.json`. Then `regen_joins.sh`.
8. `../wiring-power/grommet/x_grommet.blend` replaces `wire_firewall_grommet` in the set `wiring` (same name, same joint id `wire.firewall_grommet`).

The seven joints `power.*` have the same ids as in the body's file and replace them there. The body's file still names old objects as `b`.

## Old objects that go
| object | why |
|---|---|
| front_harness_left, front_harness_right, front_harness_left_open_sheath, each with _fittings | replaced. The part `frontHarness` stays for the fan harness, with a new name and text |
| wire_firewall_grommet (first one) | new shape in ../wiring-power/grommet/ |
| pedal_harness, except the cable of the clutch switch | replaced. Also its joints harness.interlock, footwell.harness.interlock, footwell.harness.brake_switch, footwell.harness.grommet_left, and body.front_harness_left(_fittings) |
| backup_light_switch, its joint backup_light_switch.gearbox and its part backupLightSwitch (gearbox file of `chassis/`) | out when ours go in: `lamp_reverse_switch` on the passenger's side replaces it |
| speaker_deck, lock_pillar, lock_trunk_panel, lock_trunk_lid | stand-ins, go with the new rear body |

## What the neighbours must give (both sets)
Only what is still open. Checked against the body of 10:30, the rear body in `next/` of 12:07 with our two openings, the opened seats and trim of `cabin`, the wiring of `with-cabin` and the dashboard of 10:34 (26 Dec, UTC).

| who | what |
|---|---|
| body | Driver's grommet hole: 2.8 across, middle (65.2, 54, -7.6), instead of 1.7 at x 65.6 |
| body, rear body, dash | Holes and threads in the table below. Clip holes need 1.1 free behind the sheet |
| cabin trim, passenger's side | trim_carpet: pin holes 0.7 over clips 1 to 6 of pwr_loom_rear_clips, at (-23.3, 71.5), (-23.1, 83.4), (-20.7, 112), (-20.7, 132), (-20.7, 150) and (-20.8, 171). The pins stand up to 0.46 in the underside of the carpet, not visible from the cabin |
| rear body, trunk lid, hinge | trunk_lid, inner panel only: hole 1.66 at (-44.62, 274.75, 13.19) and clip holes at (-45.86, 266.01, 13.56), (-43.71, 292.95, 11.36), (-30.88, 314.40, 8.99). Openings 4.0 x 1.9 for the plate lights at (+-13, 323.4, 3.2). trunk_hinges_r: clip hole at (-41.90, 256.55, 7.81) |
| locks | Move the two lock_trunk_trim_fasteners near (+-12, 322.5, 2.9). Flat seat on lock_trunk_latch at (-0.2, 312.98, -4.9). Trim 1.5 clear above the wires at the lamp pocket |
| rear body | rear_end_panel: seat 1.5 x 1.2 for the tail lamp connector at (+-49.58, 299.22, -6.6). The sheet is 0.5 away now |
| exterior | Tail lamps: cut the socket stubs down to the seats of lamp_tail_sockets, both sides. high_brake_lamp: hole 1.7 at (0, 321.2, 7.75) |
| gearbox | Seat for our back-up light switch: 2.4 across at (-6.05, 77.5, -44.5), facing -x, M14 thread. Starter opening as in `model/zones/bay/needs.md` |
| dash | dash_lower: opening for the fog light switch, the outer one of the two. Middle (61.288, 105.505, -8.052), pocket 4.5 x 2.45, 0.30 deep, through hole 4.15 x 2.10. Take out the blank keys there. dash_hazard_switch: socket for the plug at (0, 109.73, 2.91) |
| pedals | Clutch switch cable through the grommet at (64.3, 54, -7.6), straight from y 50 to 60, and its half in the bay. pedal_brake_switch: no molded-on plug, blades instead. pedal_interlock_switch: socket for the plug at (61.74, 58.35, -6.7). pedal_carpet: cut away round the engine computer, x 52 to 67.5, z -36 to -21 |
| gauge cluster | cluster_plug_1 and _2: no stub wires where ours go in. Opening in cluster_column and cluster_switch for the lead of the light lever |
| wiring | wire_ground_joint: widen the two free holes at (20.0, 89.9, -15.9) and (20.5, 89.9, -15.9) from about 0.2 to 0.34; our wires end at z -15.6. wire_ground_dash: our wire now lies against the outside of the barrel at (49.67, 88.17, -10.5); a wider barrel would hold both. wire_f_rear_signal: one strand passes right in front of the hole of lamp_fog_switch_f in wire_x05_f, at (50.0, 81.9, -12.3): move it 0.2 |
| bay harnesses | fan_harness to our tape at (-53.77, -17.06, -22.45). abs_harness to (-60.70, 37.97, -17.81), way in `model/zones/bay/needs.md`. xenon_ballast_lead to (59.48, 0.59, -16.29). Each with its joint |
| bay parts | crankcase_breather_pipe runs 1.05 into the starter: pass in front of y 25.2. xenon_bracket on the wall at x 62.5. vtcs_switch_hose and boost_sensor_solenoid_hose follow their valves. air_pipe_3 inside x 58. Alternator: B stud to y 9.75. The clip hole for pwr_loom_clips 3 in a boss under intake_manifold at (-23.71, 24.92, -24.19) |

| in | what, cm across | middle x, y, z | direction | for |
|---|---|---|---|---|
| body | clip hole 0.62 | -49.58, 53.05, -18.95 | 0.00, -1.00, 0.00 | pwr_loom_clips 1 |
| body | clip hole 0.62 | -39.38, 52.60, -20.51 | 0.00, -1.00, 0.00 | pwr_loom_clips 2 |
| body | clip hole 0.62 | -24.94, 55.03, -39.71 | 0.00, -0.86, -0.52 | pwr_loom_clips 4 |
| body | clip hole 0.62 | -23.68, 59.90, -47.77 | 0.00, -0.86, -0.52 | pwr_loom_clips 5 |
| body | clip hole 0.62 | -23.34, 71.46, -55.00 | 0.00, -0.00, -1.00 | pwr_loom_rear_clips 1 |
| dash_center_frame | clip hole 0.62 | -0.88, 99.74, -0.01 | 0.00, 0.21, 0.98 | lamp_loom_dash_clips 6 |
| dash_crossbar | thread 0.5 | 58.40, 84.78, -7.54 | 0.00, -0.64, 0.77 | pwr_x04_bracket_bolt |
| dash_crossbar | clip hole 0.62 | -46.95, 84.69, -7.72 | -0.00, -0.71, 0.70 | lamp_loom_cabin_clips 1 |
| dash_crossbar | clip hole 0.62 | -26.97, 84.68, -7.73 | -0.00, -0.72, 0.69 | lamp_loom_cabin_clips 2 |
| dash_crossbar | clip hole 0.62 | -9.53, 84.67, -7.74 | -0.00, -0.73, 0.69 | lamp_loom_cabin_clips 3 |
| dash_crossbar | clip hole 0.62 | 13.02, 84.70, -7.70 | -0.00, -0.71, 0.71 | lamp_loom_cabin_clips 4 |
| dash_crossbar | clip hole 0.62 | 26.52, 84.71, -7.70 | -0.00, -0.70, 0.71 | lamp_loom_cabin_clips 5 |
| dash_crossbar | clip hole 0.62 | 45.51, 84.72, -7.69 | -0.00, -0.70, 0.71 | lamp_loom_cabin_clips 6 |
| dash_crossbar | clip hole 0.62 | 56.61, 86.25, -10.83 | -0.00, 0.13, -0.99 | lamp_loom_cabin_clips 7 |
| dash_crossbar | clip hole 0.62 | 47.42, 86.42, -10.79 | -0.00, 0.23, -0.97 | lamp_loom_cabin_clips 8 |
| dash_crossbar | clip hole 0.62 | 20.28, 84.60, -10.20 | -0.00, -0.76, -0.65 | lamp_loom_cabin_clips 9 |
| dash_crossbar | clip hole 0.62 | -39.96, 85.69, -7.18 | -0.00, -0.17, 0.99 | lamp_loom_dash_clips 1 |
| dash_crossbar | clip hole 0.62 | -19.96, 85.70, -7.18 | -0.00, -0.16, 0.99 | lamp_loom_dash_clips 2 |
| dash_crossbar | clip hole 0.62 | 9.07, 85.73, -7.17 | -0.00, -0.15, 0.99 | lamp_loom_dash_clips 3 |
| dash_crossbar | clip hole 0.62 | 24.09, 85.78, -7.16 | -0.00, -0.12, 0.99 | lamp_loom_dash_clips 4 |
| dash_crossbar | clip hole 0.62 | 38.10, 85.83, -7.15 | -0.00, -0.09, 1.00 | lamp_loom_dash_clips 5 |
| dash_crossbar | thread 0.5 | 52.90, 84.78, -7.54 | 0.00, -0.64, 0.77 | lamp_flasher_bracket_bolt |
| dash_crossbar | thread 0.5 | 58.70, 87.90, -9.00 | 0.00, 1.00, 0.00 | lamp_fog_relay_bracket_bolt |
| dash_lower | clip hole 0.62 | 48.54, 86.11, -3.60 | -0.00, 0.00, 1.00 | lamp_loom_cabin_clips 12 |
| dash_lower | clip hole 0.62 | 63.70, 94.67, -10.96 | -1.00, 0.00, -0.00 | lamp_loom_dash_clips 7 |
| frame_rail_left | clip hole 0.62 | 46.40, -28.04, -26.44 | 1.00, 0.00, 0.00 | lamp_loom_clips 11 |
| frame_rail_right | clip hole 0.62 | -46.40, -27.98, -26.65 | -1.00, 0.00, 0.00 | lamp_loom_clips 5 |
| front_pillar_left | clip hole 0.62 | 69.30, 74.50, -16.11 | -1.00, 0.00, 0.00 | lamp_loom_cabin_clips 10 |
| front_pillar_left | clip hole 0.62 | 69.30, 64.36, -6.64 | -1.00, 0.00, 0.00 | lamp_loom_cabin_clips 11 |
| inner_fender_left | clip hole 0.62 | 62.75, 38.88, -8.99 | 1.00, 0.00, 0.00 | lamp_loom_clips 6 |
| inner_fender_left | clip hole 0.62 | 62.75, 30.97, -6.84 | 1.00, 0.00, 0.00 | lamp_loom_clips 7 |
| inner_fender_left | clip hole 0.62 | 62.75, 18.98, -5.85 | 1.00, 0.00, 0.00 | lamp_loom_clips 8 |
| inner_fender_left | clip hole 0.62 | 61.30, 2.00, -15.75 | -1.00, 0.00, 0.00 | lamp_loom_clips 9 |
| inner_fender_left | clip hole 0.62 | 60.96, -9.11, -15.95 | -1.00, 0.00, 0.00 | lamp_loom_clips 10 |
| inner_fender_left | hole 2.22 | 61.30, 8.60, -12.59 | -1.00, 0.00, 0.00 | lamp_fender_grommet |
| inner_fender_right | clip hole 0.62 | -64.36, 41.09, -17.94 | 1.00, 0.00, 0.00 | lamp_loom_clips 1 |
| inner_fender_right | clip hole 0.62 | -64.00, 19.00, -12.80 | 1.00, 0.00, 0.00 | lamp_loom_clips 2 |
| inner_fender_right | clip hole 0.62 | -64.00, 8.12, -14.08 | 1.00, 0.00, 0.00 | lamp_loom_clips 3 |
| inner_fender_right | clip hole 0.62 | -63.58, -5.05, -19.11 | 1.00, 0.00, 0.00 | lamp_loom_clips 4 |
| rear_bulkhead | thread M6 0.6 | -38.05, 234.50, -9.48 | 0.07, -0.82, 0.57 | lamp_ground_rear_bolts |
| rear_bulkhead | thread M6 0.6 | -40.75, 234.50, -9.14 | 0.07, -0.82, 0.57 | lamp_ground_rear_bolts |
| rear_bulkhead | clip hole 0.62 | 29.98, 231.80, -18.93 | 0.00, 1.00, 0.00 | lamp_loom_rear_clips 2 |
| rear_bulkhead | clip hole 0.62 | 11.99, 231.35, -18.93 | -0.00, 1.00, 0.00 | lamp_loom_rear_clips 3 |
| rear_bulkhead | clip hole 0.62 | -6.00, 231.80, -18.93 | 0.00, 1.00, 0.00 | lamp_loom_rear_clips 4 |
| rear_bulkhead | clip hole 0.62 | -24.00, 231.80, -18.93 | 0.00, 1.00, 0.00 | lamp_loom_rear_clips 5 |
| rear_bulkhead | clip hole 0.62 | -45.95, 249.54, -1.87 | -1.00, 0.00, 0.00 | lamp_loom_lid_clips 1 |
| rear_bulkhead | hole 1.88 | -39.06, 232.04, -12.96 | -0.07, 0.82, -0.57 | lamp_ground_grommet |
| rear_end_panel | clip hole 0.62 | 49.64, 299.25, 1.52 | -0.54, -0.84, -0.00 | lamp_loom_rear_clips 9 |
| rear_end_panel | clip hole 0.62 | 36.91, 307.49, 1.15 | -0.54, -0.84, 0.00 | lamp_loom_rear_clips 10 |
| rear_end_panel | clip hole 0.62 | 23.92, 316.01, -2.03 | 0.00, -1.00, 0.00 | lamp_loom_rear_clips 11 |
| rear_floor | clip hole 0.62 | -23.12, 83.40, -55.00 | -0.00, -0.00, -1.00 | pwr_loom_rear_clips 2 |
| rear_floor | clip hole 0.62 | -20.74, 112.02, -42.85 | 0.00, 0.00, -1.00 | pwr_loom_rear_clips 3 |
| rear_floor | clip hole 0.62 | -20.72, 132.01, -42.85 | 0.00, 0.00, -1.00 | pwr_loom_rear_clips 4 |
| rear_floor | clip hole 0.62 | -20.72, 150.00, -42.85 | 0.00, 0.00, -1.00 | pwr_loom_rear_clips 5 |
| rear_floor | clip hole 0.62 | -20.80, 170.99, -42.90 | 0.00, -0.03, -1.00 | pwr_loom_rear_clips 6 |
| rear_floor | clip hole 0.62 | -36.63, 196.29, -33.30 | -0.00, 0.00, 1.00 | pwr_loom_rear_clips 7 |
| rear_floor | clip hole 0.62 | -47.01, 195.55, -33.30 | 0.00, 0.00, 1.00 | pwr_loom_rear_clips 8 |
| rear_floor | hole 3.0 | -21.73, 191.43, -33.38 | 0.00, 0.00, 1.00 | pwr_floor_grommet |
| rear_quarter_inner_left | clip hole 0.62 | 61.16, 215.65, -18.11 | 0.00, -1.00, 0.00 | lamp_loom_rear_clips 1 |
| rear_quarter_inner_left | hole 1.95 | 60.47, 215.90, -8.83 | 0.00, 1.00, 0.00 | lamp_quarter_grommet |
| rear_wheelhouse_left | clip hole 0.62 | 60.85, 253.95, -13.51 | 0.00, 0.29, 0.96 | lamp_loom_rear_clips 6 |
| rear_wheelhouse_right | clip hole 0.62 | -56.80, 226.44, -17.21 | 0.08, 0.27, 0.96 | pwr_loom_rear_clips 9 |
| rear_wheelhouse_right | clip hole 0.62 | -60.99, 243.50, -12.07 | 0.00, -0.03, 1.00 | pwr_loom_rear_clips 10 |
| trunk_opening_frame | clip hole 0.62 | 49.41, 276.05, 9.47 | 0.00, -0.13, -0.99 | lamp_loom_rear_clips 7 |
| trunk_opening_frame | clip hole 0.62 | 49.58, 285.65, 8.10 | 0.00, -0.14, -0.99 | lamp_loom_rear_clips 8 |
| trunk_opening_frame | clip hole 0.62 | -49.41, 276.08, 9.47 | -0.00, -0.13, -0.99 | lamp_loom_rear_clips 12 |
| trunk_opening_frame | clip hole 0.62 | -49.55, 285.43, 8.13 | -0.00, -0.14, -0.99 | lamp_loom_rear_clips 13 |

## Back-up light switch
Ours stays: `lamp_reverse_switch` on the passenger's side at (-6.05, 77.5, -44.5). The one in the gearbox file goes out, see above. The place keeps its tag "*".

## From the manual
Wire colors, ends, fuses, connectors: pages 3591 (headlights), 3593 (parking, tail, plate), 3594 (fog), 3596 (turn, hazard), 3597 (back-up), 3598 (brake), 3589 (indicators), 3625 (grounds), 3576 to 3578 (fuses, connectors).

## Estimates
Exact course of all wires, clip and hole places, tape and tube, wire thickness, brackets for flasher and fog light relay, which dash opening holds the fog light switch, splices near the interior fuse box. The manual feeds lamp_park_right, lamp_tail_f and lamp_fog_right from the fuse box itself. In the model they branch off right beside it, and the circuits show it that way.

## Limits
- With the lid open 20 to 60 degrees the lid wires pass the package shelf and bulkhead with almost no gap.
- lamp_loom_rear passes a tail lamp lead with a gap of 0.02. lamp_loom_cabin passes dash_upper with about 0.1.
- Under the scuff plate the harness lies beside the one of the set `wiring`, x 63.3 to 64.3, z -47.35 to -46.4, clear of carpet and scuff plate. From y 171 it rises over the carpet edge and is at z -46.6 to -45.9 at y 172.5. It has no clips on the sill, there is no height for them. Checked at y 175 to 183 and at y 136: no cut in carpet, scuff plate or quarter trim.
- Beside X-07 our five wires go bare through their own two openings in rear_quarter_inner_left, bundle radius 0.45 in radius 0.65: middle (67.2, 191.05, -24.9) and (66.18, 204.4, -21.85). About 0.2 clear of the edge. Through the second one they run slightly rearward, because the belt retractor begins 0.46 behind the sheet; gap to the retractor about 0.08.
- No tape between y 168 and 177 and at both holes beside X-07: too little room.
- Tight bends near X-08, plugs and splices. Near X-08 and the plate relay a few wires show through the tape.
- Contact with the set `wiring`: lamp_fog_switch_f cuts a strand of wire_f_rear_signal at X-05, because that strand lies in front of its hole. lamp_hazard_ground touches the outside of the barrel of wire_ground_dash and no longer cuts it. Smallest gaps to its harnesses: 0.10 along the sill, 0.11 in front of the interior fuse box, 0.12 between two clips at (26.5, 84.2, -8.1), 0.15 between X-07 and the hole below the belt retractor.
- lamp_plate_feed_f shares its terminal in the interior fuse box with wire_f_radio_battery.
- Between the harness and the interior fuse box the wires run without tape for about 5 cm.
- Not checked: steered or sprung front wheels, engine movement.
- The fog light switch has two more wires on the car, for its lighting. They are not modeled.

## Checked
- `model/tests/check.py`: 0 faults. Every stop of our wires has a joint to the next one. Two pairs without a joint belong to the xenon kit: headlamp_relay_harness to xenon_ballast, xenon_igniter to headlamps.
- `model/join/jchk.py`: all joints lie on both parts. headlamp_relay_harness is not in the files it reads.
- `model/join/one_piece.py`: every object is one piece, except sets and wires with several colors.
- check-data.mjs on the test copy: nothing wrong in this set. It lists 99 faults in files of other parts, whose newer models are ahead of the data in the test copy; the list is the same as before this refit.
- Clicks: all right on the version before this refit; not repeated since.
- Our wires and looms against every wire, loom and plug of the final set `wiring`, its harness exactly as delivered: see Limits.
- `model/zones/depth.py` and `crossings.py` (joined set): against seats, belts, retractors and trim only the six clip pins under the carpet are left (table above). Battery cable and the wires at the interior fuse box pass their trim openings without touching.
- `pictures/`: every circuit at 1280 x 720 in a test copy with the final neighbours. Brake, parking, turn, hazard and plate lights are new; the others and `all_wiring_top.jpg` were taken before X-07 and X-06 moved. `hole_pillar.png` and `hole_retractor.png`: the two holes beside X-07 as they are now, the other harness in blue. `sill.jpg`: along the sill at y 155 to 182, seen from above, scuff plate and quarter trim taken off. `x07.jpg` was taken before this last change.
