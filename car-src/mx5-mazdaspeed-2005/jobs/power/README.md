# Wiring: starting and charging
File key `power`: 53 objects, 104,000 triangles, 1.08 MB packed. 14 wires, 49 parts, 5 circuits. All places are final car coordinates (cm): never run `shift.py` on this folder.

## Merge
Together with `../wiring-lights/` and `../wiring-power/grommet/`. The steps for both sets, the old objects that go and the table of what the neighbours must give are in `../wiring-lights/README.md`.
- New file key in `data/areas.js`: `power: { name: 'starting and charging wiring', area: 'cabin', model: 'model/power.glb.txt' }`.
- The light circuits go through `pwr_x08_f` and `pwr_x08_e`, so this set must be there when the lights go in.
- The circuits also use `wiring`, the gauge cluster and the pedals.

## Most important for this set
- pwr_floor_grommet: hole 3.0 in rear_floor at (-21.73, 191.43, -33.38).
- The battery cable lies on the carpet behind the seats and goes through the rear wall of the quarter trim, in the openings that trim_carpet and trim_quarter_r now have. Still open: pin holes in the carpet over six clips, see the table.
- crankcase_breather_pipe runs through the starter and must move.

## From the manual
Pages 3583 (starting, charging), 2338 (alternator control), 3588 (warning lights), 3576 to 3578 (power, fuses, connectors), 3625 (grounds): colors, ends and fuses.

## Battery and hold-down
- `model/battery.py` builds them, with their joints, straight into `x_power.blend` and `anchors.json`. Their places are in `../lights/model/zones/back/x_battery_parts.py`.
- From the car: battery, posts (positive in front), hold-down bolt in the top of the frame rail, hook on the outer wall. About 2 cm.
- Estimates: floor of the battery well, ground bolt, hole of the vent hose.
- The main cable ends as `pwr_cable_battery_end`, an object of its own, so that it swings aside with the terminal.

## Estimates
Course of the cables, clips, holes, tape and tube, cable thickness, height of the battery case (16.3) and of the engine computer (8.6 wide), bracket of X-04. The ground connection from the engine to the body is not in the diagrams and is tagged "*".

## Limits
- pwr_ground_battery bends at radius 1.9, pwr_cable_battery_end at 3.0, pwr_charge at 3.05 and pwr_cable_battery at 3.38. The rule is 3.5.
- pwr_cable_fuse ends 0.39 inside the outlet of the fuse box, on purpose.
- Starter bolts: the drawing says 38 to 51 N·m, the app says 44 to 60 N·m.

## Checked
- `model/tests/check.py`: 0 faults. Every stop of our wires has a joint to the next one. One pair without a joint is not ours: alternator to engine_block.
- Joints on the surfaces, one piece per object: all right.
- check-data.mjs on the test copy: nothing wrong in this set. It lists 99 faults in files of other parts, whose newer models are ahead of the data in the test copy; the list is the same as before this refit.
- The battery cable is one object from the trunk to the starter. One wrap of tape covers the joint of its two covers at (-23.6, 60, -51.2).
- pwr_start_key ends in its hole of the real ignition switch plug wire_x03 at (33.69, 90.78, -16.77).
- No wire or loom of this set cuts the set `wiring`. The battery cable passes the openings in trim_carpet and trim_quarter_r without touching; it was moved 0.12 down at (-57.2, 201.4, -24) for this. Clip pins 1 to 6 of pwr_loom_rear_clips stand up to 0.46 in the underside of the carpet. At the engine bay fuse box ours leave beside its three supply wires.
- Clicks: all right on the version before this refit; not repeated since.
- `pictures/`: every circuit at 1280 x 720 in a test copy with the final neighbours, taken before the last small change near the carpet.

The shared scripts (model/join, model/zones) are in `../lights/model/`.
