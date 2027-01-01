# Clutch pedal adjustment, second version (file key `pedals`)
Final car coordinates. Replaces the live files of the job: model, .blend, joints, all seven data files, scripts. **Don't shift anything.**

## Only together with
- `body/second` (10:30 UTC or later): firewall, cowl, front pillars, shaft opening (35.5, 54, -25.75)
- `center-trim/final-place` (10:34 UTC or later, with holes for the support's two bolts): the column support hangs from `dash_crossbar`
- `gauge-cluster` (10:23 UTC or later): column at 22 degrees
- `rear-body`: floor meets at y 80, the driver's carpet ends at y 84
- clutch master cylinder and brake booster at their scan places: their nuts now hold the pedal brackets
- `lock_module_moved.blend` (here): lock module, bracket, plug and bolt moved by (-0.4, +0.86, +4.3) cm. The old place is in the way of the clutch pedal
- lights wiring and rebuilt wiring with plugs on the new seat points

## Merge
- `anchors.json` here is the final one. The wording of its `src` fields was corrected in the file at 10:40 UTC, the scripts in `model/` still write the old wording.
- Files as usual, `data/areas.js` keeps its line for `pedals`. The safety key is `clusterRunning`, as on live.
- `jobs.js`: `shows` now also lists `body`, so the firewall stays solid in the footwell views.
- Gone: parts `pedalFirewall` and `pedalBracketNuts`, objects `pedal_firewall` and `pedal_bracket_nuts`. New: `pedalSteeringBoot` / `pedal_steering_boot`. `pedalHarness` is now only the clutch switch cable.
- Joins of other jobs name `pedalFirewall` (cluster column, lock module bracket, wiring): run `regen_joins.sh`. Old joints `harness.interlock`, `pedal.bracket_flange.*`, `footwell.firewall`, `footwell.harness.*` are gone.
- Plug seats for the wiring: `pedal.interlock_plug` and `pedal.brake_switch_plug` in `anchors.json`.

## Checked, 10:35 UTC, with body 10:30, dash 10:24, cluster 10:23, rear floor 10:16
- 113 of 113 joints hold, every part has a chain to the body. No overlap between own parts, none with column, dash, lock module or rear floor.
- Clutch pedal free over its whole travel (23.5 degrees). Pad to carpet 17.75 cm at rest (17.5 to 18.0), 6.83 cm pressed (6.8 or more).
- `check-data.mjs`: nothing wrong in this job. `every-page.mjs`: one finding here, text of the height check 10 px too tall on a 680 px high window; shortened after that run, not run again.
- Every check and step looked at, light mode, 1280 x 720 (`steps/`). Not looked at in dark mode, and not yet with the rest of the update around it.

## Open
- `pedal_carpet` pokes .07 cm into the body at (69, 57, -37.6), hidden.
- The brake pedal has 17.25 degrees of travel before it meets the firewall. The app doesn't move it.

## Estimates
Column support, steering shaft boot, cable route, switch collar, foot rest support. Tool sizes and turning directions carry "*".
