# Gauge cluster job, file key `cluster`

**Final car coordinates since 2026-12-26 (scan places). Never run `shift.py` on this folder.** Cluster origin (36, 97.5, 5), column hub (35.5, 126.2, 1.2) at 22 degrees. Goes live only together with center-trim's `final-place` dashboard (version 3) and the pedal job's second version. The hood is cut to that dashboard and the file is baked with it.

Takes the standard cluster out and fits a 2004-2005 Mazdaspeed one. 48 steps with the two shared battery procedures.

## Files
- `x_cluster.blend`: 57 objects, about 218,000 triangles. `cluster.glb.txt`: packed for the app, 2 MB as .glb.
- `parts.js`, `details.js`, `jobs.js`, `procedures.js`, `safety.js`, `joins.js`: data. `joins.js` can also be written from `anchors.json`.
- `anchors.json`: 87 joints, each with `by`. `contacts.json`: harmless touches for `spec/allowed_contacts.json`. `dash_upper`, `dash_lower` and `dash_crossbar` are center-trim's parts, the two lower column bolts are in clutch-pedal's file (`footwell.column_support.column_left`, `column_right`).
- `model/`: scripts. Order: `cl_unit.py`, `cl_column.py`, `cl_shaft.py`, `x_cluster.py`, `export_area.py -- cluster`. All positions hang on two frames in `place.json`. `meet.py` checks hood and column against the cluster.
- `steps/`: a picture of every step. `checks/`: model pictures.

## For merging
- The two clusters take the same place: `swap: 'old'` and `swap: 'new'` (now in the shared `export_area.py`) bakes each without the other.
- The old cluster has `until: 'gaugeCluster'`, the new one `spare: 'gaugeCluster'`.
- The cluster tips forward about the two harness clips (`pose`), so the harness stays on its clips and no wire is left hanging free. Unplugged connectors stay on the harness.
- The job loads `cluster` and `dash`. The connector steps already show the dashboard see-through.
- To cut the hood to a changed dashboard: `spec/dash_upper.npz` (its `dash_upper`), `spec/dash_interface.json` (center-trim's interface.json), then `cl_column.py`, `x_cluster.py`, `export_area.py -- cluster dash 24`.

## Key, needles and warning lights
- The key, the lock cylinder and each needle are objects of their own with their origin on their axis, drawn at LOCK and at rest. `cars/mx5-mazdaspeed-2005/data/cluster/start.js` turns them, about the same points as the joints `cluster.key` and `cluster.old.needle.*`: move both together.
- Angles of LOCK, ACC, ON and START: read off the drawing in the owner's manual, page 5-2. Which light is in which window: the drawing of the instrument cluster in Mazda's 2005 MX-5 Quick Tips, page 4. It shows the standard cluster; that the Mazdaspeed one has the same places is an assumption. The size of the signs and of the key are estimates.
- Oil pressure has a gauge, no warning light (manual 4286, 6284).

## Checked at the final place
- `check-data.mjs` all right, all 48 steps looked at with the final dashboard (`steps/`; vents, radio and wiring in the pictures are still at the old place). Steps 3-5, 38 and 39 are the shared battery steps, which have no view of their own.
- `meet.py`: hood and column don't touch the cluster.
- `check_all.sh --add` with the final dashboard: no fault left inside this job or against the dashboard. Open: the steering shaft against the old firewall (ends with the pedal job's second version) and eight wires that cross the column (wiring has to move with the dashboard).
- `meet_dash.py`: hood and pad 0.06 cm3, at the ledge where the hood rests.

## From the column to the steering gear
`cl_shaft.py` draws `steering_intermediate_shaft`, `steering_shaft_coupling` and `steering_shaft_bolts` (manual 2787, 2788, 5099) between two frames in `place.json`: the column's axis and the input shaft of `steering_gear` (`gear`). If either moves, run it again and copy the two joints it prints to `steering.shaft` in `jobs/pedals/model/place_pedals.json`; boot, carpet and the opening in the wall (`body/steering_opening.py`) follow from there. Counts, clamps and torque are from the manual, lengths and thicknesses are estimates.

## Counts
| What | Count | Source |
|---|---|---|
| Hood clips / pin | 7 / 1 | manual 3120 |
| Cluster screws | 4 | manual 3260 |
| Connectors | 3, with 16, 10 and 16 pins | manual 3587-3589 |
| Column cover screws | 3 | owner guides, check on car |
| Steering shaft bolts | 3, 18-26 N·m | manual 2787, 2788, 5099 |
| Light clips on the back of the cluster | 3 | owner guides, check on car |

## Estimates
Position and size of everything (31 cm cluster width), column brackets, harness route and its clips, how far the cluster tips, hood opening, all torques ("snug, by hand"). Same connectors on both clusters is a seller's statement, not the manual's.
Mazda's number for the complete Mazdaspeed cluster: not found. The manual lists only the speedometer head, ND30-55-471.
