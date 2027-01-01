# FINAL WHEEL POSITIONS (26 Dec)
Wheel centers: **front y 17.7, rear y 244.2, z -45.3**, |x| 70.75 / 72.0 (cm, x driver's side, y rearward, z up). All four files, `anchors.json` and `gearbox/` are at these places. This replaces 19.6 / 246.1 / -46, and 15.8 / 242.3.
- Needs the second version of the front body (`incoming/body/second/`): arm ears, steering gear and stabilizer pads y -3.8, strut tower |x| 49.0, y 20.7. With the old body the front arms hang in the air.
- Front shock is longer and leans 9 degrees inward, its spring is 1 cm thinner.
- `hardpoints.py` is written in the frame the parts were drawn in: final place = point + `MOVE` (0, -1.9, +0.7). Gearbox, frame, propeller shaft and exhaust are drawn at their final place.
- **26 Dec, 10:30 UTC, stage 3 (batch 2, only together with body/second, rear-body, the new exterior and center-trim/final-place):**
  - `wheels`: rebuilt as the stock Racing Hart wheels, new tread. `wheel_letters_*_r` is turned round its spoke, not mirrored.
  - `gearbox/x_gearbox.blend` (= `x_gearbox_new.blend`) for the bay build: `gearbox` at its real length plus 4 new objects: `gearbox_shift_housing_bolts`, `backup_light_switch`, `neutral_switch`, `speed_sensor`. Their entries in parts.js have no `file`, so check-data reports them until the bay is rebuilt. Shifter opening: joint `gearbox.shifter` (0, 123.5, -39), carries `dash_shift_lever`. Not done: the transmission fluid job's steps with this gearbox.
  - New files for data/areas.js: `underbody_lines: { name: 'pipes under the car', area: 'cabin', model: 'model/underbody_lines.glb.txt' }`, `parking_brake: { name: 'parking brake', area: 'cabin', model: 'model/parking_brake.glb.txt' }`.
  - `parking_brake` holds only the cables, equalizer, spring, clips and bolts. The lever is `trim_hbrake` in incoming/cabin (parkingBrakeLever, parkingBrakeLeverBolts, parkingBrakeBoot); the front cable's joint waits for it, so the two go in together.
  - `rear_corner` no longer has the parking brake cables, they are whole in `parking_brake`. `rear_underside`: shorter frame and shaft, filler pipe to the moved fuel door.
  - Front arms and strut nuts fitted to body/second.
  - Cuts in the bay (sys_vacuum_fuel): see needs-from-others.md, "Engine bay lines".
  - Checked: attach.py and joints.py with body/second, rear-body and final-place. Nothing of ours floats or is unheld. Left: `rear_parking_brake_cable.slot:r` (both cable ends sit left of the middle on purpose, no mirrored joint exists), overlaps of 0.07 or less, and the two bay lines above. check-data in a copy of next/: only the 4 gearbox objects. Opened in the app: wheel, fuel pipe, canister, filler pipe.

# Wheels, brakes, suspension (stage 1)
Three files, `area: 'bay'`: `wheels` (0.74 MB), `front_corner` (2.46), `rear_corner` (2.39). Lines for `data/areas.js`:
`wheels: { name: 'wheels', area: 'bay', model: 'model/wheels.glb.txt' }`, `front_corner: { name: 'front suspension', ... }`, `rear_corner: { name: 'rear suspension', ... }`
- One mesh per part, shared by left and right (`_r`), front and rear wheels share theirs. `sidewall_text_*_r` is turned, not mirrored, so the size reads correctly.
- `parts.js`, `details.js`: 103 parts. `anchors.json`: 133 joints, driver's side only. No jobs yet. check-data is clean, parts open in a copy of next/.
- Points: `hardpoints.py` (all positions in one place). To move something: change it there, run `src/c_*.py` (copy to model/), `x_chassis.py -- OUT JOINTS`, `export_area.py`. The part scripts draw with the front axle at y 17; `ch.py` moves them to `hp.AY`.
## Brake fluid job
Ready: frontBleeder, frontBleederCap, frontBrakeHose, frontBrakeHoseBolt, frontBrakeCaliper, and the same with rear. Bleeder torque 5.9 to 8.8 Nm (52-78 in-lb).
## Estimates
Hidden faces, wall thicknesses, hose and cable routes, thread sizes, tire tread, rear stabilizer mounting, bolt colors. Disc sizes (270 x 22 front, 276 x 10 rear) are the larger brakes the Mazdaspeed has; tagged "*". Positions: factory chart for the front crossmember and wheel center, the rest scaled from published track, wheelbase and arm spacing.
## Checks
attach.py and joints.py with this folder: left are only lines about the old crossmember, old body and old steering gear, which the new body replaces, and joints waiting for the rear body and rear subframe.

# Rear underside (stage 2)
`rear_underside` (2.7 MB, 54 objects, 283,000 triangles): `rear_underside: { name: 'rear underside', area: 'bay', model: 'model/rear_underside.glb.txt' }`. Rear crossmember, crossbar, differential, power plant frame, shafts, exhaust, fuel tank with filler and filter. `parts.js`, `details.js` and `anchors.json` now cover both stages: 153 parts, 236 joints.
- **Needs the corrected gearbox**, `gearbox/x_gearbox.blend`, in the next bay build (see needs-from-others.md).
- Counts from the manual: 4 crossmember nuts, 6 crossbar bolts, 2 bracket bolts, 8 cover bolts, 3 nuts per differential mount, 4 + 3 power plant frame bolts, 4 propeller shaft bolts, 2 nuts per exhaust flange. Estimated: 6 tank bolts, 11 pump cover screws, 3 of the 4 hangers.
- Estimates: sizes and routes of nearly everything; the manual gives drawings and torques, hardly any dimensions. Tank volume drawn is about 30 l, the real one holds 48 l. No gears inside the differential.
- Checked with attach.py and joints.py: the joints between these parts hold. Joints to the rear body wait for incoming/rear-body/. Not checked: the whole of check_all.sh.
- Build: `src/c_{rsub,diff,ppf,shafts,exh,tank}.py`, `x_chassis.py`, then `x_underside.py`. Joints of these parts: `src/joints2/`.
- 26 Dec, later: `front_corner` changed again. The joints are measured on the new body (`incoming/body/model-src/parts/body.blend`), the passenger's brake hose has its own joint on `inner_fender_right`, and the tie rod ends at the steering gear instead of inside it. With that body, joints.py has no finding left on the front arms, hoses, shocks and tie rods.
- Fuel tank top lowered 1.2 for the metal shelf above it (all below z -15.9 except the filler pipe at |x| over 52). Joints to the rear body use its final part names.

## Room for the trunk floor
`src/low_exhaust.py` changed three finished shapes in x_rear_underside.blend: between the frame rails the rear crossmember of the subframe is 4.8 cm lower on top, the muffler is flatter (its underside stays), and the tail pipe runs 5.2 cm further inboard beside the battery well. The mounting points stay. These shapes were estimates and still are.
