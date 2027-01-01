# Outside of the car (file key `exterior`)
Front bumper, hood, front and rear fenders, windshield, trunk lid with spoiler, rear bumper, tail lamps, side steps and the outside of the soft top. 103 objects, one file, 3.4 MB before base64.

## Merge
- `exterior.glb.txt` to model/, plus `parts.js` (83 ids), `details.js`, `anchors.json` (375 joints).
- data/outer.js: 'hood', 'frontFender', 'frontFenderR', 'rearFender', 'rearFenderR', 'rearDeck', 'trunkLid', 'rearSpoiler', 'rearBumper', 'rearLip', 'rearValance', 'rearBumperBeam', 'windshield', 'windshieldFrame', 'cowlGrille', 'softTop', 'softTopWindow', 'sideStep', 'sideStepR', 'fuelLid', 'tailLamp', 'tailLampR', and from the front bumper 'frontBumper', 'frontLip', 'bumperBeam', 'grilleMesh', 'fogLamp', 'fogLampR', 'frontEmblem', 'sideMarkerFront', 'sideMarkerFrontR'. The engine bay needs the hood hidden or see-through from the start.
- Merge together with the new body, undertray and headlamps.
- One paint for the whole car: material `paint`, linear color .098 .095 .12, metallic .6, roughness .3. Door (`d_paint`) and mirrors have lighter paints and should get this one.
- Clear glass is the material `clearglass` (alpha .28). `glass` stays the opaque one of base.py.

## Aftermarket lamps
- `aftermarket_headlamps` (both sides) and `tail_lamp_aftermarket` (+_r) sit in the places of `headlamps` (bay) and `tail_lamp`. data/fitted.js: `headlights`, `rearLights`. The xenon ballast, igniter, bracket and leads go away with the factory headlights.
- Their joints are copies of the factory lamps' joints from every job, id + `.aftermarket`. `finish.py` makes them, so run it again when a job changes a plug or socket on a lamp.
- Read from photos of the car: light rings, lamps, brow with three LEDs, smoked lens, light loop and bar. Estimates: depths, passenger's rear lamp (mirrored), xenon low beam, LED rear lamps. The maker is unknown. No second ballast was seen on the passenger's side.
- The factory `headlamps` (engine bay, model-src/parts/remodel.blend) are made by `model/lamps/build_factory.py`: black projector, faceted high beam, amber turn signal, after photos of a complete Mazdaspeed (look only). Their low beam sockets hang on a lead from the bulb cover and take the connectors that the xenon harness holds otherwise; lead and socket shape are estimates. The xenon and relay harness joints in spec/anchors.json belong to `aftermarket_headlamps` only.
- Open: up to 1 between the lower inner edge of the headlamp and the bumper.

## Export
`./b.sh model/export_area.py -- exterior - 12 0.0001`. The default 0.0003 leaves jagged reflections on the paint around the lamps and the license plate.

## Stand-ins of other jobs that these parts replace
- roof-latch-clips: roof_fabric, roof_header, roof_bow and roof_weatherstrip are at the old place. The windshield header is about 8 to 10 cm further back and 4.5 higher here (header z 45.0, top of glass 41.9). Latches, strikers and caps have to move there with it.
- central-locking: lock_trunk_lid gives way to trunk_lid, and the panel behind the plate to the rear body. The trunk striker, its bolts and the trunk key cylinder are kept from that job and left out here.

## Version of 26 Dec, 10:20 UTC
- New: front_splash_shield (+_r) with clips, five of them on the radiator support and frame rail (10:30 UTC), windshield_side_seal (+_r).
- Fuel door at (62.9, 268.2, 11.8) and antenna at (66.5, 294), measured from photos of the car. The pocket has a hole for the filler pipe. fuel_cap is gone, the chassis job has fuel_filler_cap. `jobs/locks/release_cables.py` cut the hole for the opener in rear_fender and added the catch on fuel_lid.
- Fender top flange follows the ledge of body/second. Hood stops at (±54.5, -20.8, -6.3).
- Tail lamps, third brake light and trunk lid have the openings of wiring-power/NEEDS.md.
- Joints hang on the parts of rear-body and body/second. Joints that body/second/anchors.json lists under the same id are left out here, take them from there. Both weld lists of the rear body stand in rear-body/anchors.json.
- For data/outer.js also: 'frontSplashShield', 'frontSplashShieldR'.

## What the body has to offer
Joints waiting for the body's places: hood hinge pads and stops, fender ledge, windshield post feet, cowl screws, wiper shafts, rear fender flanges, trunk hinge pads, soft top studs, tail lamp tab and studs, rear reinforcement. Read the exact points from anchors.json, they changed with the rear and the flank.

## Checks
check_all.sh with body/second, rear-body and the doors of 08:57 UTC: no outer part floats any more. Overlaps left: roof latch parts, trunk lock stand-ins and dashboard at their old places (up to 1.7), door trim against the pillar foot 1.6, passenger's fender ledge of the body through the fender. Not checked: a view of the packed file in the app.

## Size and place
Final wheel centers for every job: front y 17.7, rear y 244.2, z -45.3. Wheels, doors, mirrors and these panels have to go live together at these positions.
Shape solved from seven studio photos of a complete Mazdaspeed (look only) and the car's length. The flank was then moved 1.9 back to the owner's scan (`model/flank.py`: 0 at y -22, full from 2 to 262, 0 at 325). Rear end y 335.5. Nose good to about 1 cm, the rest about 2, lower rear corners 3.
Skin and every gap in car coordinates: `model/shell.py`, needs shell_build.py, flank.py, shell.npz and rear.npz beside it. nose.py is right for the front bumper.

## Counts and torques
Manual drawings of the right car: rear bumper Z5U0910WA1, front fender X5U910WA4, cowl grille X5U916WB4, tail lamp X5U918WA6, windshield X5U912WB, soft top A5U0916W001. Drawings with E5U910ZW show the 2006 car; numbers taken from them (hood, trunk hinge and fuel lid torques) are tagged "*", as are all counts read off drawings.

## Estimates
Everything behind the skins: hood and trunk lid frames, flanges, hinges, lamp housings, rear reinforcement, gutters.

## Rebuild
model/panels/x_*.py build the groups in the build frame of shell_build.py (`DROP=3` for x_stop.py), join2.py joins them, flank.py IN OUT moves the result to car coordinates, finish.py (SRC=model-src) adds shield, seal and aftermarket headlamps (modeled in car coordinates) and sets the joints, data2.py writes parts.js and details.js. Paths point to a working copy of model-src.
