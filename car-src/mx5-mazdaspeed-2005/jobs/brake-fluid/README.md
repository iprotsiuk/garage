# Brake fluid change
One job, `brakeFluid`: 14 stages, 8 steps for each wheel. 92 steps with the new jacking procedures (67 with the old ones). 11 new parts with details, 4 hidden helper parts, 4 safety texts. Order: loosen lug nuts, raise, wheels off, new fluid in the reservoir, bleed passenger's rear, driver's rear, passenger's front, driver's front, fill up and leak check, wheels on, lower, tighten lug nuts, brake test.

## Merge
Needs first: chassis (wheels, front_corner, rear_corner), clutch-pedal, the new body. Merge after them.
1. `python3 next-tools/merge.py APP brake-fluid incoming/brake-fluid`. `data/areas.js`: `bleed: { name: 'bleeding kit', area: 'bay', model: 'model/bleed.glb.txt' }`.
2. Bay: replace `brake_master_cylinder` with the one in `model/brake_master_open.blend` (same outside as the second bay master cylinder, hollow tank, no cap) and add `brake_reservoir_cap`. Bake the cap late, or the inside of the tank turns black. Without this step the reservoir steps don't work. Both sit at booster axis x 41.9, z -12.4 already.
3. `anchors.json`: only the new joints. Nothing else changes at the brakes.
4. `'jacking'` is already in `files` in jobs.js, so merge incoming/jacking first or together (it needs the exterior's `frontBumper` and `frontLip`). Tested together: only those two parts were missing in the test copy, and the steps with the car on stands look right. The stands hang free there because the test copy has no sills. `raiseWholeCar` and `lowerWholeCar` are used by name. `loosenLugNuts`, `removeWheels`, `fitWheels`, `tightenLugNuts` hold nothing about brakes and can be shared.
No viewer code needed.

## Positions
Made for booster axis x 41.9 (second master cylinder, tank axis 41.6, 39.4), wheel centers front y 17.7, rear y 244.2, z -45.3. If something moves:
- Views and pivots: `brakeShift` at the top of procedures.js (app units).
- Model and joints: `python3 model/make_bleed.py OUT --tank dx,dy,dz --front dx,dy,dz --rear dx,dy,dz`, the tank counted from the second master cylinder, the wheels from centers 19.6 / 246.1 / -46 (today: --front 0,-1.9,0.7 --rear 0,-1.9,0.7), then `export_area.py -- bleed - 16 0`. Put TEX=model-src/model/tex/ in front.

## From the manual
- 5293: farthest wheel first, helper pumps and holds, hose into a bottle with fluid, reservoir about 3/4 full, bleeder 5.9-8.8 Nm (53-78 in-lb), fill to MAX, check for leaks. 5290, 6464: DOT 3 (SAE J1703, FMVSS 116).
- 5307: 95 mm pedal to floor, without carpet, at 588 N. Less means air in the brakes. 5042: lug nuts 89-117 Nm. 5267: ABS and BRAKE lights go out after 3 s. 1685, 2696: skin, eyes, paint.
- The manual asks for no ABS or scan tool step when bleeding. It only warns against dirt in the ABS unit.
- 5433, 5434 ("BP with TC"): the clutch has its own reservoir and bleeder, so its fluid is not changed here. The first reservoir step says so.

## Not from the manual
- Emptying the reservoir first with a syringe: shop practice, and what the manual does for the clutch (6462).
- "Farthest" is read as passenger's rear, the usual order for this car. The manual names no wheel.
- DOT 4 and 5.1 also work, amount of 1 quart, half a turn, 30 seconds, crossing the lug nuts, test drive: common practice.
- "*": bleeder wrench size (8 or 10 mm, no source found), quarter turn, 21 mm socket. The modeled screws are 8.0 and 8.7 mm across.

## Model
`bleed.glb.txt` 0.31 MB: 3 fluid levels, syringe, and for front and rear hose, bottle and wrench with `_r` twins. Shapes, tank inside and colors are estimates; hose and bottle follow the drawing on 5293. Strainer and float in the tank are not modeled. The wrench swings one way only, so on the passenger's side it starts at the other end.

## Checked
- check-data: all right. All 67 steps looked at in a copy of next/ with body, chassis, pedals and this job (pictures/all-steps.jpg). The wheels, front and rear corner files were moved there to the new wheel centers; look at the 8 steps of one front and one rear wheel again with the rebuilt files.
- No overlap of hose, bottle and wrench with corners, body or booster, except hose and rubber cap (never on together).
- Whole-car checks list these, all meant: fluids, syringe and cap touching each other (one at a time on show), hose size at the bleeder, bottles held only by the hose, LEFT HANGING for hose, bottle and wrench, OFF TWICE for the syringe.
- A dark line end shows inside the tank in the picture of the filling step: an old line of the bay that hasn't moved with the booster yet.
