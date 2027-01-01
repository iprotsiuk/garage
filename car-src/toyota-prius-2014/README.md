# 2014 Toyota Prius Two (Gen 3)

Third generation (Gen 3, ZVW30), sold in the US, left-hand drive, 1.8L hybrid.

The outer body with its panels, glass, lights, and badges, the wheels, the engine bay as seen from above, the cabin with its dashboard, seats, and trim, what is under its front, the fuse boxes, and five jobs: the engine air filter, the engine oil and filter, the cabin air filter, the A/C refresh, and a jump start. **There is no scan:** the sizes are published ones, and the shapes are estimates.

## Build the 3D files

From the repo's folder, with [uv](https://docs.astral.sh/uv/), which gets Python and the packages by itself:

    uv run car-src/toyota-prius-2014/build.py OUT --pictures
    uv run car-src/toyota-prius-2014/dash.py OUT --pictures
    uv run car-src/toyota-prius-2014/seats.py OUT --pictures
    uv run car-src/toyota-prius-2014/bay.py OUT
    uv run car-src/toyota-prius-2014/under.py OUT
    uv run car-src/toyota-prius-2014/kit.py OUT
    uv run car-src/toyota-prius-2014/footwell.py OUT
    uv run car-src/toyota-prius-2014/jump.py OUT

Bake the shade into the files that have it:

    for f in dash cabin bay footwell; do
        uv run --no-project --with numpy --with pillow car-src/tools/finish.py OUT/$f.glb OUT/$f-done.glb --reach 1.2 --dark .6
    done
    uv run --no-project --with numpy --with pillow car-src/tools/finish.py OUT/under.glb OUT/under-done.glb --reach 1 --dark .5

Then compress them and put them on the car:

    for f in base body lift kit jump footwell-done dash-done cabin-done bay-done under-done; do
        npx @gltf-transform/cli@4.5.1 optimize OUT/$f.glb OUT/$f-small.glb --compress meshopt --texture-compress webp --simplify false --join false --flatten false --palette false --instance false
        node scripts/put-model.mjs toyota-prius-2014 ${f%-done} OUT/$f-small.glb
    done

After a change to one part, run the script that builds its file, and the later steps for that file only. Compressing comes last, because `finish.py` needs the file as it was built. It keeps every triangle and every name.

`shapes.py` has the solids that the scripts share, and `fuses.py` the open fuse box, which `bay.py` puts into its file. `under.py` prints how the jack moves, for `cars/toyota-prius-2014/data/oil-change/procedures.js`.

| File | Holds |
|---|---|
| `base` | wheels, tires, brake outlines, wheel liners, floor |
| `dash` | dashboard, vents, center console, steering wheel, pedals, both glove boxes, and behind them the blower housing with the cabin air filter |
| `cabin` | seats, belts, door panels, headliner, pillar covers, carpet, drain hose of the air conditioner, cargo area |
| `bay` | engine cover, air cleaner, inverter, tanks, fuse box with its fuses, relays, and jump start terminal, radiator, side walls, and outlines of the engine and transaxle |
| `under` | under covers, oil pan, drain plug, oil filter, front crossmembers, lower arms, drive shafts, steering rack, front exhaust pipe, high-voltage cable, side sill seams |
| `kit` | cans, cone with its tube, pan, towels, and the pulled-out drain hose of the A/C refresh, which show only while a step uses them |
| `footwell` | fuse box under the dash with its fuses and cover, OBD-II port with the panel around it, tire pressure reset switch |
| `jump` | battery of the other car and the jumper cables with their clamps, which show only while a step uses them |
| `lift` | jack, stands, ramps, and wheel chocks, which show only while a step uses them |
| `body` | body, doors, hood, liftgate, bumper covers, glass, lights, mirrors, trim |

The skin is one smooth solid. `HOOD`, `TOP`, `NOSE`, `TAIL`, `SIDE`, `PLAN`, `SHOULDER`, and `CABIN` in `skin.py` are its curves, and `field` puts them together. `pressed` adds what is pressed into the panels, such as the hollows behind the door handles, and `skin` is both together. The cabin keeps inside `field`, so build `dash` and `cabin` again when a curve changes. `build.py` cuts panels, glass, and lights from it along outlines, so they follow when a curve changes.

## Where the values come from

| Value | Source |
|---|---|
| Length 176.4 in (448.1 cm), width 68.7 in (174.5 cm), wheelbase 106.3 in (270 cm) | Published specifications: [iSeeCars](https://www.iseecars.com/car/2014-toyota-prius-dimensions), [Cars.com](https://www.cars.com/research/toyota-prius-2014/specs/363010) |
| Height 1,491 mm | [TrueDelta](https://www.truedelta.com/Toyota-Prius/specs-272-2014&r=2) |
| Track 60.0 in front, 59.8 in rear | [iSeeCars](https://www.iseecars.com/car/2014-toyota-prius-dimensions) |
| Shoulder room 54.9 in in front, 53.1 in in the rear | [TrueDelta](https://www.truedelta.com/Toyota-Prius/specs-272-2014&r=2) |
| Cabin air filter about 215 x 194 x 29 mm, not confirmed on the car | [FRAM CF10285](https://www.finditparts.com/products/2037122/fram-cf10285) |
| Tires P195/65R15 | The tire label of a 2014 Prius Two |
| White, paint code 040 | The door label of the same car |
| Steps of the air filter job, two clips, no torque for the hose clamp | [Service manual](https://lemon-manuals.la/Toyota/2014/Prius%20Two/), Engine Performance, Engine Control System (Service Information), Throttle Body, Removal and Installation; Maintenance (General Information), Engine |
| Air filter 17801-37021, in place of 17801-37020 | [Toyota Parts Deal](https://www.toyotapartsdeal.com/oem-2014-toyota-prius-air_filter.html) |
| Steps, torques, oil grade, and capacity of the oil change | The same manual, Engine Mechanical, Lubrication System, Engine Lubrication System (Service Information), Oil And Oil Filter, Replacement |
| Oil level check | The same, Engine Lubrication System (Inspection), On-Vehicle Inspection |
| Places for the jack and the stands, chocks, parking brake released and N while jacking | The same, General Information, Hoist/Jack, Vehicle Lift And Support Locations |
| Maintenance mode | The same, General Information, Towing, Inspection Mode Procedure |
| Reset of the maintenance reminder | The same, General Information, Reset Procedures, Engine Oil Replacement Reminder, Procedure 09, the one its index gives for a 2010 to 2015 Prius |
| Number of bolts and clips of the under covers | The drawings in the same manual: No. 1 cover 6 bolts and 13 clips, 3 of them on the access cover, and No. 2 cover 2 clips |
| Fuses of the engine bay: names, amperage, what they protect, which one feeds which, and what the jump start terminal is for | Toyota owner's manual [OM47859U](https://www.toyota.ca/content/dam/toyota/documents/manuals/en/OM47859U/OM47859U.pdf), pages 465 to 467 and 550 to 555. The amperages are the same in the editions before and after it, [OM47778U](https://www.toyota.ca/content/dam/toyota/documents/manuals/en/OM47778U/OM47778U.pdf) and [OM47A26U](https://www.toyota.ca/content/dam/toyota/documents/manuals/en/OM47A26U/OM47A26U.pdf). The Prius Plug-in has another table |
| Place of each fuse and relay, names of the relays, 125 A for DC/DC | The print inside the fuse box cover 82662-47150, and the open box of a 2014 Prius Two |
| Fuses under the dash: names and amperage, what they protect | The label on the cover of that box, and the same owner's manual, pages 468 to 470 |
| Jump start: order of the cables, the metal plate, the block at the engine for the negative clamp, 5 minutes of charging, and the order for taking the cables off | The same, pages 550 to 555 |
| Oil filter element 04152-YZZA6 | [Toyota](https://autoparts.toyota.com/products/product/replaceable-element-oil-filter-04152yzza6), [Partsource](https://partsource.ca/products/04152-yzza6-oem-oil-filter) |
| Drain plug gasket 90430-12031, 64 mm cap wrench with 14 flutes, all marked as not confirmed | Oil change guides by [Motivx](https://www.motivxtools.com/blogs/guides-and-tutorials/2010-2017-toyota-prius-oil-change) and [Machanon](https://blog.machanon.net/2018/08/02/diy-change-engine-oil-3rd-gen-prius/) |
| 14 mm drain plug, 27 mm socket for the cap wrench, 14 mm wiper arm nuts, 5 minutes of warming up before the oil is drained | Done on a car of this kind |
| Bolts of the cowl tray, 9 ft-lb | Service manual of the 2012 Prius, the same generation, [Ignition Coil, Components](https://charm.li/Toyota/2012/Prius%20L4-1.8L%20%282ZR-FXE%29%20Hybrid/Repair%20and%20Diagnosis/Powertrain%20Management/Ignition%20System/Ignition%20Coil/Service%20and%20Repair/Components/), and done on a car of this kind |
| Torques of the wiper arm nuts, and of the bolts of the wiper motor with its link | The same 2012 manual, [Wiper and Washer Systems, Specifications](https://charm.li/Toyota/2012/Prius%20L4-1.8L%20%282ZR-FXE%29%20Hybrid/Repair%20and%20Diagnosis/Wiper%20and%20Washer%20Systems/Specifications/). The drawing for the ignition coils gives 62 in-lb for the motor bolts, so that value is marked as not confirmed |
| How the POWER button changes modes, the brake pedal for shifting out of P, and the place of the km/h MPH button | The owner's manual, pages 196, 207, and 18 |
| Torques of the spark plugs and the ignition coil bolts | The same 2012 manual, [Ignition Coil, Installation](https://charm.li/Toyota/2012/Prius%20L4-1.8L%20%282ZR-FXE%29%20Hybrid/Repair%20and%20Diagnosis/Powertrain%20Management/Ignition%20System/Ignition%20Coil/Service%20and%20Repair/Installation/) |
| Lower glove box: damper, two stoppers, 55°, pulled out level. Cover under the dash: 3 claws | The same manual, Interior Panels / Trim (Service Information), Lower Instrument Panel, Removal |
| Cabin air filter 87139-50100, every year or 10,000 miles, A/C refresher kit 00289-ACRKT | Toyota bulletin [T-SB-0142-13](https://static.nhtsa.gov/odi/tsbs/2016/MC-10132901-9999.pdf) |
| Cover of the filter slot, and which way the arrows of the filter point | [Paul's Travel Pictures](https://www.paulstravelpictures.com/Toyota-Prius-HVAC-Cabin-Air-Filter-Replacement-Guide/) |
| Drain hose pushed in firmly | The same manual, installation of the air conditioning unit |
| 30 minutes of drying before the trim goes back, marked as not confirmed | Toyota tip [T-TT-0577-19](https://static.nhtsa.gov/odi/tsbs/2019/MC-10168521-9999.pdf), for the 2016 to 2020 Prius |
| Foam: half the can, about 10 minutes, drain, then the rest, 10 minutes more, and drain again. Spray: filter out, A/C off, fan on high, coldest setting, nobody in the car, windows and doors closed | The labels of the two cans in the kit |
| Spray: outside air, the order of the air flow, and how long to air out, all marked as not confirmed | A guide for [another Toyota](https://trail4runner.com/2021/09/05/5th-gen-4runner-ac-refresh-guide/) with the same kit |

The label has the car on a lift, with the foam going in from below. In this guide it goes into the same hose from inside the car. It drains after each half, as on the label. The labels on the cans come first.

The manual has no steps for ramps, for setting the parking brake and P once the car is on its stands, for looking for leaks with the car off, for adding the last half quart after the level check, or for turning the car off after the reset. They were added for work at home.

The owner's manual has no words for these parts of the jump start: parking the cars apart, turning the other car off first, what to do when READY stays off, and leaving the car on afterward. They were added as common practice.

## What is an estimate

- The curves of the body, all panel gaps, and the outlines of the windows, lights, and grilles. They were worked out from photos of cars of this generation from seven sides, scaled to the published wheelbase, and lie about 1 cm from what the photos show. How deep the hollows, creases, and edges are is by eye.
- The inside of the lights, the depth of the wheel covers, the brakes, the back of the mirrors, and the wipers.
- The engine bay: about 65 points on the parts that can be seen from above, with the engine cover on and off, were worked out from photos from many sides, good to about 2 cm. The shapes between them are by eye. The intake manifold's neck, the throttle body, the intake ports, the PCV valve and its hose, the inside of the air cleaner case, and the block's front are drawn after pictures of the parts taken out, with sizes by eye. What is hidden is an estimate: the engine block below the intake manifold, the transaxle, the radiator, how deep the tanks and boxes reach, and where hoses and cables end.
- The inside of the fuse box: sizes were read off pictures, looked at only. The empty sockets are those of a 2014 Prius Two: MAYDAY, AMP NO.1, AMP NO.2, both low beams, horn, and headlight cleaner. What the relays switch follows from their names. The colors of the wires are by eye.
- Under the dash: the order of the fuses is that of the label. Every place on it is drawn with a fuse, also those that a Prius Two doesn't use. The size of the box, its place, and the panel with the OBD-II port are by eye, good to a few centimeters.
- The jump start: the sizes of the clamps, the cables, and the other battery, and where the cables run. The block at the engine was worked out from photos, good to about 1 cm.
- Under the car: the places and directions of the oil pan, the drain plug, the filter, and the covers were read off drawings and photos, good to about 5 cm. The oil pan with the five fasteners along its rear edge, the drain plug, and the oil filter with its housing and cap are drawn after pictures of the parts, looked at only, with sizes taken from the 64 mm cap wrench. By eye are the ribs of the covers, the other bolts of the oil pan, the crossmembers, the arms, and the shafts. The paths of the exhaust pipe, the steering rack, and the high-voltage cable are guesses beyond what shows through the opening. The exhaust behind the front pipe and the side covers in front of the wheels are missing.
- The cabin: shapes and places are by eye, after photos of cars of this generation, within the published shoulder room of 54.9 in in front and 53.1 in in the rear. The colors are those of the dark gray fabric interior. The cargo area has no cover. The front seats, the console, the radio with its keys, the climate panel, the shifter, and the steering wheel follow photos of one car, with sizes by eye. The displays and the dotted pattern of the seat cloth are simplified. Behind the panels only the beam, the blower housing with the cabin air filter, part of the wiring, and the glove boxes are modeled. The places of the filter, the damper, and the wiring were read off photos. Below the carpet only the corner beside the console on the right is modeled, with the drain hose of the air conditioner. The hose, the foam beside it, the feet of the case, the plugs, the pedals, and the door panels follow photos of one car, good to a few centimeters.
- The kit of the A/C refresh: the sizes and shapes of the cans, the cone, the tube, the pan, and the towels, and where the pulled-out hose ends.
- The floor and the wheel liners: outlines only.
- The shade of the white.

Confirmed on a car: the Phillips screwdriver for the air hose clamp, the fuses, the relays, and the empty sockets of the engine bay, the label of the fuse box under the dash, the hinged red cover of the jump start terminal, the 14 mm drain plug and wiper arm nuts, the 27 mm socket for the cap wrench, the torques of the drain plug, the filter cap, and the cowl tray, and the buttons that reset the maintenance reminder. Nothing else was measured or tried on one.
