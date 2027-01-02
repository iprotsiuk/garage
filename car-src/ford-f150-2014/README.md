# 2014 Ford F-150 FX4, SuperCrew, 5'6" box, 4x4, 3.5L EcoBoost, 6R80

The body, the wheels, the frame with the cab mounts, the suspension, the driveline, the exhaust, the engine with both turbochargers and their oil and coolant lines, the cooling, the air pipes, the brakes, the battery and wiring, the sensors, the fuel system, the heater and A/C, and the cabin with the dash and what sits behind it. **There is no scan:** the sizes are published ones. The shapes and places are estimates, built to public photos and the descriptions and drawings in the service manual. None of them is in the repo. Nothing here was measured on a real truck.

## Build the 3D files

From the repo's folder, with `pip install bpy` (5.3). Each script writes its files into the folder you name, and takes `--picture` to draw them too. Put each one in with `scripts/put-model.mjs`, see `docs/3d-files.md`.

    python3 car-src/ford-f150-2014/build.py /tmp      # body, bumpers, wheels (becomes base)
    python3 car-src/ford-f150-2014/engine.py /tmp     # engine, front, timing, engine_mounts
    python3 car-src/ford-f150-2014/turbos.py /tmp     # turbos, manifolds, manifolds_bd, vacuum
    python3 car-src/ford-f150-2014/chassis.py /tmp    # frame, mounts, front_corner, rear_corner, driveline, rear_body, exhaust
    python3 car-src/ford-f150-2014/bay.py /tmp        # cooling, hoses, air, hydraulics, links, aprons, cabin, gear
    python3 car-src/ford-f150-2014/wiring.py /tmp     # electrics, wiring, fuse_panel
    python3 car-src/ford-f150-2014/sensors.py /tmp    # sensors, fuel, wipers
    python3 car-src/ford-f150-2014/climate.py /tmp    # ac, heater
    python3 car-src/ford-f150-2014/corners.py /tmp    # corners
    python3 car-src/ford-f150-2014/interior.py /tmp   # dash
    python3 car-src/ford-f150-2014/doors.py /tmp      # doors, latches
    python3 car-src/ford-f150-2014/trim.py /tmp       # trim

`common.py` holds the materials and small helpers and takes the basic shapes from the 2023 Ram's `shapes.py`. `kinds.json` names the parts that bend. 1 unit = 10 cm, x to the left, y up, z forward, from the ground below the middle of the front axle.

## Sizes

| Value | Source |
|---|---|
| Wheelbase 144.5 in, length 231.9 in, height 76.7 in, width 79.2 in (97.0 with mirrors), track 67.0 in, box 67.0 in long, 50 in between the wheelhouses and 22.4 in deep, curb weight 5,615 lb | Ford, *2014 F-150 Technical Specifications*, SuperCrew 5.5 ft box 4x4 EcoBoost |
| Front overhang 38.3 in, rear 49.0 in | Ford of Canada, 2014 F-150 specifications |
| Brake discs 13.8 x 1.34 in front, 13.7 x 0.98 in rear | Ford, *2014 F-150 Technical Specifications* |
| Oil pan 18 in long, 14.19 in wide, 6.875 in deep, 6.25 in at the shallower end of its sump | The makers' data for a replacement pan, Dorman 264-323, on its dealers' pages |
| Oil pickup BR3Z-6622-B, tube 0.75 in inside | The part number: a Ford parts catalog, which names the 3.5L GTDI of the 2011 to 2017 F-150. The tube: a dealer's data for the Melling 397S, which replaces it |
| Tires P275/65R18, 35 psi | Manual, Tire Fitment: 4WD SuperCrew and SuperCab with this wheelbase |

## Values

"Manual" is the Ford service manual at [lemon-manuals.la](https://lemon-manuals.la/), Ford, 2014, F-150 FX4 4D Pickup 3.5L Eng VIN T. It has no page numbers, so the chapter stands here.

| Value | Source |
|---|---|
| Coolant 16.5 qt (15.6 L), Motorcraft Orange, cap 16 psi, thermostat 183 to 210 °F, draining and filling, pressure test | Manual, Engine Cooling System. Ford's specification sheet says 16 qt |
| Water pump, pulley, thermostat housing, inlet and crossover torques and angles | Manual, Engine Cooling System |
| Oil 6.0 qt (5.6 L) 5W-30, drain plug 20 ft-lb, filter 44 in-lb and then 180° | Manual, Engine Mechanical, 3.5L GTDI |
| Turbocharger, oil and coolant line, fitting, adapter, manifold stud and nut torques, their order, what to use once, A/C compressor bolts | Manual, Blowers, Superchargers & Turbochargers, and Engine Mechanical, 3.5L GTDI |
| Charge air pipes, clamps, bracket | Manual, Intake Air Distribution System |
| Y-pipe, exhaust clamp, transmission mount, crossmember 66 ft-lb | Manual, Exhaust System and Turbochargers. The engine and frame chapters give 75 and 76 ft-lb for the crossmember nuts |
| Spark plugs 133 in-lb, coil bolts 62 in-lb, gap | Manual, Engine Ignition System, 3.5L GTDI, Engine Mechanical, and Common Specifications & Procedures |
| Cam covers: what comes off first, 11 and 12 bolts with sleeves at 89 in-lb and their order, the RTV TA-357 with its 8 mm bead and 4 minutes, the solenoid and spark plug tube seals and their tools | Manual, Engine Mechanical, 3.5L GTDI: Valve Cover LH and RH |
| Camshaft timing solenoids: only with the cover off, 1 bolt each, 71 in-lb and then 20° | Manual, Electronic Engine Controls: Engine Control Components, 3.5L GTDI |
| Timing drive: which chains, phasers, guides and tensioners there are and where, their bolts and torques, the colored links and the count of links between them, the tools 303-1248 and 303-1530, secondary tensioners used once | Manual, Engine Mechanical, 3.5L GTDI: Timing Drive Components |
| Camshafts: journals 26 and 39 mm, lobe lift 9.49 mm; valve train oil tube 71 in-lb and then 45° | Manual, Engine Mechanical, 3.5L GTDI: Specifications, Camshaft LH, and Timing Drive Components |
| Camshaft sensors 89 in-lb | Manual, Electronic Engine Controls: Camshaft Position (CMP) Sensor, 3.5L GTDI. The valve cover chapter says 62 in-lb |
| Letting the fuel pressure off, the high-pressure pump, its bolts, plate, tappet and tube, and their torques | Manual, Fuel System, General Information: Fuel System Pressure Release, and Fuel Charging and Controls, 3.5L GTDI: Fuel Injection Pump |
| Vacuum pump, its sealant and the 10 minutes, master cylinder nuts 18 ft-lb | Manual, Power Brake Actuation, and the hydraulic brake chapter |
| Starter, battery cables and grounds, steering shaft bolt | Manual, Starting System, Battery (Battery Cables - 3.5L GTDI), and Steering Column |
| Fuses and relays: which slot holds what, and amps | Manual, OEM Fuse And Relay Location: Battery Junction Box and Body Control Module |
| Engine computer, its bracket, bolts and two plugs | Manual, Electronic Engine Controls, 3.5L GTDI |
| A/C line fittings, expansion valve, port caps, heater box nuts, and which motors and ducts there are | Manual, HVAC, Climate Control System |
| Crankshaft, knock, head temperature and boost sensors, purge valve | Manual, Electronic Engine Controls, 3.5L GTDI, and Evaporative Emissions |
| Injectors, rails, fuel tank pump, filler pipe | Manual, Fuel Rail, and Fuel Tank & Lines |
| Washer and wiper drive | Manual, Wiper/Washer Systems |
| Stabilizer bar and links | Manual, Front Suspension (4WD) |
| 4x4 vacuum hubs, their bolts, hoses, solenoid and reservoir, shift motor | Manual, Four Wheel Drive (4WD) Systems |
| Wheel speed sensors, brake shields, brake tube nuts | Manual, Anti-Lock Brake System, and Front and Rear Disc Brake System |
| Parking brake pedal, cables and shoes | Manual, Parking Brake & Actuation |
| Shift cable | Manual, Automatic Transmission External Controls |
| Dash panels with their clips and screws, beam bolts 22 ft-lb, feet 80 in-lb, console | Manual, Instrument Panel And Console |
| Airbags, crash sensors, airbag computer | Manual, Supplemental Restraint System |
| Seat belt bolts 30 ft-lb, rear buckles 24 ft-lb | Manual, Safety Belt System |
| Window regulators and motors 8 ft-lb, door latches 9 ft-lb, strikers 18 ft-lb, hood latch 26 ft-lb, tailgate latches 18 ft-lb | Manual, Glass, Frames And Mechanisms, and Handles, Locks, Latches And Entry Systems |
| Door hinges 22 ft-lb, check arm 18 and 9 ft-lb | Manual, Body Closures |
| Headliner, pillar, door and sill trim with their clips and screws | Manual, Interior Trim And Ornamentation |
| Seat tracks and their motor, door speakers, antenna 37 and 22 in-lb | Manual, Seats, and Information And Entertainment System |
| Accelerator pedal bolts 18 ft-lb | Manual, Acceleration Control System |
| Cab bolts 85 ft-lb, radiator support bolts 59 ft-lb, eight in all, thread locker TA-25 | Manual, Body System, Full Frame & Body Mounting |
| Wheel nuts 150 ft-lb, jacking points | Manual, Wheels & Tires, and Jacking and Lifting |
| Rear axle, 9.75 in: the cover with 9 bolts and 3 stud bolts at 33 ft-lb, silicone TA-30 in a 4 mm bead and no gasket, 15 minutes to fit it and an hour before filling, the 3 brake tube clips on the studs, the fill plug 22 ft-lb, the fluid and its amount for each kind of differential, friction modifier only for Traction-Lok, the letters of the axle tag, the vent 159 in-lb | Manual, the 9.75 in axle's chapter (listed as Wheel Hubs And Bearings - 9.75 Inch Ring Gear): Differential Housing Cover, Specifications, Description And Operation, Axle Assembly; and Driveline System - General Information: Rear Axle Identification Tag |
| Fill level of the rear axle, 1/4 to 9/16 in below the hole | Manual, Quick Lookups: Fluids |
| The rear brake hoses: one from the frame down to the axle, tubes along the axle, and a short one to each caliper | Manual, Rear Disc Brake System: Rear Brake Flexible Hose, Inner and Outer |
| Inside the 9.75 in axle: a hypoid set with the pinion below the ring gear's center, 2 tapered bearings on the pinion with a collapsible spacer and a shim, the case on 2 bearings with shims and 2 caps with 4 bolts at 77 ft-lb, 12 new ring gear bolts at 44 ft-lb and 90° more, the pinion shaft with its lock bolt at 22 ft-lb, 2 pinion gears and 2 side gears with thrust and wave washers, a U-washer on each axle shaft, the pinion nut set by preload and never backed off, 4 driveshaft flange bolts at 76 ft-lb | Manual, the 9.75 in axle's chapter: Description And Operation, Differential Ring And Pinion, Differential Bearings, Differential Carrier, Axle Shaft, Drive Pinion Flange and Drive Pinion Seal, Differential Case and Ring Gear - Conventional |
| 34 splines on the axle shafts, a 31-spline pinion, 12 ring gear bolts | Parts sellers' listings for the 9.75 in axle, such as dennysdriveshaft.com (Ford 9.75 inch). Not Ford's |
| 39 ring gear teeth and 11 pinion teeth for 3.55 | Motive Gear's listings of the F9.75-355 and F9.75-373 sets. Not Ford's |
| Lifting the cab with the lines left closed: what to unhook, where the pads go, small steps and locks | Two public videos of the job (`1-n6QrE_FXk`, `vDg1szftvBA`). The manual has the torques of the mounts, but no steps for lifting the cab. Which wires, hoses and grounds join cab and engine: its chapter on taking the engine out, and the one on the battery cables |
| Reaching the turbocharger coolant fittings from above | Manual, and a public video (`TylRIIsOlUU`) |
| BD 1043001: 11 studs M8 x 1.25 x 40 each side, 106 in-lb, nuts 168 and then 216 in-lb, gaskets in the kit | BD Diesel, installation instructions I-00482 |
| BRPV-23 (DL3Z-2A451-B), SP-580-X (CYFS-12Y-T4X) | ford.com parts pages |
| PW-569 (ER3Z-8501-C) | Ford dealers' parts catalogs: the 3.5L turbo of the 2011 to 2016 F-150. They list PW-574 (HL3Z-8501-A) for the 2017 and 2018 engine |
| 926-186, 926-187, 918-361 (left), 918-365 (right) | Dorman's catalog |
| SCT 57100 | Dealer listings for the 2013 to 2016 F-150 3.5L |

Where the manual gives more than one value, the jobs use:

- **Transmission crossmember, its four nuts:** 66 ft-lb, as in the turbocharger, exhaust, transmission and transfer case chapters, and marked. The body chapter says 76.
- **Skid plate:** 35 ft-lb, as in the engine and front suspension chapters, and marked. The turbocharger and transmission chapters say 30, and the steering chapter 18 for every F-150 but the Raptor.
- **Spark plug gap:** 0.028 to 0.037 in, which holds both other values, 0.031 and 0.035. The plugs are not to be bent.
- **Engine for the spark plugs:** warm to the touch, as in the ignition chapter: neither hot nor cold.
- **Spark plugs:** SP-580-X, from ford.com. The manual names CYFS-12-YT3.
- **Camshaft sensor bolts:** 89 in-lb, as in the sensor's own chapter, and marked. The chapter of the right cover says 62 in-lb.

## Estimates

- All curves of the body, the lamps, the grille, the seats and the dash.
- The engine's castings, covers and pulleys are modeled by eye after the drawings in the manual's chapter Engine Mechanical, 3.5L GTDI. Counts and layout follow them: 22 bolts on the front cover, 11 and 12 on the valve covers, 16 on the oil pan, the coil plugs pointing outward, and the fuel pump between cylinders 5 and 6. Ribs, bosses and wall shapes are simplified. The plastic cover, the intake manifold, the alternator and the oil filter on its cooler follow public photos of this engine.
- The oil pan and its pickup: the outer sizes of the pan are the published ones. The layout follows the manual's chapter Engine Mechanical, 3.5L GTDI: the 16 bolts (13 along the sides, 1 behind the left rear corner, 2 at the rear), the 3 bolts of the transmission, the drain plug low on the passenger's side and facing back, the open front with a flange in the shape of a U for 4 bolts of the front cover, the step to the sump that bows forward, the pockets, the scoop and the notch on the driver's side, the slot at the rear, and the pickup with its 3 bolts, its strap and the slot in its mouth. The places are read off its pictures, to about 5 mm. Ribs, pads and the round edges follow photos of parts on sale, looked at only: Dorman 264-323 and Mishimoto MMOPN-F35T-11 for the pan, BR3Z-6622-B for the pickup and its 69 mm mouth. Estimates: the walls are 6 mm thick, the floor in front is 14 mm higher on the driver's side and its pockets go 1 to 3 cm in, the machined faces are brighter than the cast ones by eye, the mouth is 7.5 mm above the floor, and the strap ends on a post of the block. Of the oil pump only the foot that carries the pickup is there.
- The pan's rail is 7.5 cm below the middle of the crankshaft. It is measured in the manual's drawings of the front cover and of the pan, which share four bolts: two of them give 7.57 cm and the other two 7.53 cm. Their scale comes from the pan's width. The crankshaft stays where it was in the truck, so the pan hangs lower. Its height above the ground is an estimate, and so are the paths of the brake line, the alternator cable and the fuel line around it.
- The block ends 45.7 cm behind the front cover, because the pan reaches from the cover to the transmission. The heads and the cylinders stay where they were. The bell housing of the transmission is shorter for it, and its rear end hasn't moved.
- The camshaft timing solenoids: two on each bank, the intake one toward the valley, in a cap at the front of the camshafts. Their connectors stand up through seals in the cover, as in the manual's drawings and photos. Can, spool and ear are drawn after the exploded view. Their sizes, and the shape of the cap, are estimates.
- The timing drive (`timing`): its layout follows the manual's drawing of the timing drive. The primary chain runs from the crankshaft up the driver's side, over the left intake phaser, down around the timing chain gear between the banks, over the right intake phaser and down the passenger's side past the tensioner arm. Each bank has a secondary chain from the intake phaser to the exhaust one, with a shoe and tensioner below it. Estimates: the sizes of the sprockets and phasers, their number of teeth, the planes of the chains between the block and the front cover, the shape of the gear's plate and the places of its 9 bolts, the places of the guides and their bolts, and the tensioners' shapes.
- The camshafts: their journals and lobe lift are the manual's. Estimates: their height in the head and their distance apart, the base circle of the lobes and where each lobe points, the single lobe for the fuel pump, and the bearing caps. The manual has 5 caps and the mega cap on each head, and the model has 4 on each camshaft. The heads have open channels along the camshafts, so that they show with the cover off. The cam covers are shells.
- The cam covers' gaskets, the two sensors at the rear of the right cover and the plate and tappet under the fuel pump are estimates of size. The model of the intake manifold reaches 1 to 2 cm over the inner rim of the covers, so the covers touch it as they come off. The real ones come off with the manifold in place.
- The battery's corner, its angle and its posts follow two drawings in the manual's battery chapter: behind the radiator on the passenger side, the rear end closer to the engine, both posts on the engine side and the positive one in front, grounds on the inner fender and the frame. The angle of 20 degrees is read off the drawings, which give 12 to 26. The size is that of a Group 65 battery.
- The wiring: which connector sits where, and how the harnesses and battery cables run, follow the manual's Component Location Views and battery cable drawings, redrawn by eye. The junction box sits over the radiator, the high-current one on the positive post, the engine computer on the firewall on the passenger side, and the fuse panel on the side wall of the passenger's footwell. The fuses stand as in the manual's layout, in the usual colors for their amps. Distances and thicknesses are estimates.
- The radiator, the condenser and the fans lean forward at the top, as in the manual's drawings of the radiator and of the whole cooling pack. The manual gives no angle. The 6 degrees are read off those drawings, which give about 5 to 7.
- The turbochargers: the clamp, the bolts of the compressor cover, the socket plug, the wastegate with its can, bracket, rod and lever, and the round cover with three screws on the left one follow the manual's drawings. Sizes, the number of blades and ribs, and bolts that no drawing shows are estimates.
- The sensors, the fuel and vapor lines, the harness along the frame, the brake lines, the vacuum lines of the 4x4 hubs and the cables of the parking brake run between the right parts, on the side the manual's drawings show. The exact path, the clips and the thickness are estimates. So are the spot of the head temperature sensor and the side of the drier at the condenser.
- The A/C: order of the lines, fittings and valves follow the manual. The places of the two service ports along the lines are estimates, so find yours by the caps.
- The heater box, its doors' motors and ducts stand as in the exploded view. What is inside the box, and all sizes, are estimates.
- The dash: which panel sits where, and what each one carries, follow the exploded views. Shapes, sizes and the faces of the gauges and the radio are simplified, without the maker's emblem. The truck shown has the floor shift and the small screen.
- The insides of the doors and the tailgate, the trim of the cab, the rear belts and the seat tracks: which pieces there are, how they hang together and how many bolts hold them follow the exploded views. Shapes, sizes and the paths of cables and wires are estimates. So are the exact spots of the antenna on the right fender, the high stoplamp and the plate lamps. The manual names the rod of the lock cylinder "if equipped". The truck shown has a cylinder on the driver's door only, which is a guess.
- Left out: the door seals, the keypad on the door, the side curtain airbags, the heaters and fans of the seats, and the parking sensors. The manual marks the keypad and the seats' fans "if equipped".
- The ground straps from the right head to the firewall and from the cab to the frame, behind the second cab mount on the passenger side, follow owners' accounts of taking the cab off. Their shape, and the exact bolts, are estimates.
- The places of all parts in the engine bay and below. Sides, neighbors, bolt counts and the way lines run follow the manual. Distances don't.
- The rear axle is the 9.75 in one. Owners report it on every 3.5L EcoBoost truck; Ford's specification sheet names no ring gear, and the manual also has an 8.8 in chapter. What the manual's drawings show is kept: the outline of the cover and its 12 fasteners, the 3 studs at the top left, the top and the upper right that carry the clips of the brake tube, the fill plug on the front of the center on the passenger side, the vent on top of the axle by the block where the brake tubes part, one hose from the frame to that block, steel tubes to each end and a short hose to each caliper. Estimates: all sizes of the center and the cover, which is about 32 cm across, the depth of its dome, the places of the block and the vent on the left tube, the paths of the tubes and hoses, and the square hole of the fill plug. The brake tube runs just outside the cover, as the manual's drawing of the clips shows. Inside, the layout follows the manual's drawings: the ring gear on the passenger side with its teeth toward the pinion, the bolt heads on the far side of the case flange, the caps bolted from the back. Estimates: every size inside but the 9.75 in ring gear, the pinion's offset below the axle line (about 1.5 in), the angle of the teeth, the tooth counts of the small gears (10 and 16), the way the case stands, and the 3.55 ratio, which the axle tag of each truck gives. The inside is the open differential. Left out: the clutches of the Traction-Lok, the coil of the electronic locker and its plug, the oil slinger, and the axle tag, as no drawing shows where it sits on this axle.
- The size of bolt heads that no source names. Their sockets carry a `?`.
- The frame's section and the exact places of the cab mounts along it.

Small things run a little into each other in the model, mostly bolts beside the turbochargers and pipes in their clamps. `moves.mjs` lists them. They are accepted in `checks/known.json`, with a few step texts that scroll a little.

## Not confirmed

These carry `'check'` in the app:

- **Oil pickup tube, 0.75 in inside:** from one dealer's page, not from Ford.
- **PW-569:** the manual names no part number for the pump. The kit brings its own pulley with three bolts, and the model shows it. The manual's pulley has four. The manual gives a torque only for those four. The same value stands for the new ones.
- **Torques of the crossmember and the skid plate:** see above.
- **RT-1255, WIX 57502XP, WR-6135, AA5Z-00815-C:** no maker's page found that names this truck.
- **Camshaft sensor bolts, 89 in-lb:** see above.
- **MAHLE MS19921:** the engine isn't named on the pages found. BD's kit brings gaskets of its own.

No job was tried on a truck.
