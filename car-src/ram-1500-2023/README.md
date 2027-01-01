# 2023 Ram 1500 Big Horn, crew cab, 5'7" box, 4x4, 5.7L with eTorque, dual exhaust

The outer body, the wheels, the frame, the suspension, the steering, the brakes, the driveline, the exhaust, the engine, the transmission, the cooling, the air intake, both batteries, the brake lines, the fuel system, the main wiring, the air conditioning, the hitch, the spare tire, the inside of the doors and the cab. **There is no scan yet:** the sizes are published ones, and the shapes and places are estimates, built to a side photo, photos of a truck's underside and the drawings in the service manual. None of them is in the repo. Nothing here was measured on a real truck.

## Build the 3D files

From the repo's folder, with `pip install bpy`:

    python3 car-src/ram-1500-2023/build.py /tmp --pictures      # body.glb, wheels.glb
    python3 car-src/ram-1500-2023/chassis.py /tmp --pictures    # front_corner.glb, rear_corner.glb, steering.glb
    python3 car-src/ram-1500-2023/driveline.py /tmp --pictures  # driveline.glb, exhaust.glb
    python3 car-src/ram-1500-2023/engine.py /tmp --pictures     # engine.glb, engine_front.glb, engine_inside.glb, engine_wiring.glb
    python3 car-src/ram-1500-2023/transmission.py /tmp --pictures  # transmission.glb, cooling.glb
    python3 car-src/ram-1500-2023/systems.py /tmp               # brake_lines.glb, fuel.glb, electrical.glb
    python3 car-src/ram-1500-2023/interior.py /tmp              # dash.glb, seats.glb, cabin.glb, cab_trim.glb
    python3 car-src/ram-1500-2023/underbody.py /tmp             # frame.glb, underbody.glb, body_mounts.glb, hitch_spare.glb
    python3 car-src/ram-1500-2023/underhood.py /tmp             # underhood.glb, front_end.glb, wipers_and_hood.glb, air_conditioning.glb
    python3 car-src/ram-1500-2023/door_and_air.py /tmp          # door_inside.glb, door_inside_rear.glb, cabin_air.glb
    node scripts/put-model.mjs ram-1500-2023 base /tmp/wheels.glb
    for f in body frame front_corner rear_corner steering driveline exhaust engine engine_front engine_inside transmission cooling brake_lines fuel electrical engine_wiring dash seats cabin cab_trim underbody body_mounts hitch_spare underhood front_end wipers_and_hood air_conditioning door_inside door_inside_rear cabin_air; do node scripts/put-model.mjs ram-1500-2023 $f /tmp/$f.glb; done

`shapes.py` has the sizes, materials and shapes that the scripts share. It also packs the finished files: normals take one byte per direction, or two in `body.glb` and `wheels.glb`, which makes the files about a quarter smaller. In `chassis.py` and `driveline.py` the mounting points come first, and the parts are built between them: move a point and its bracket, bushing and fasteners follow. The engine and the transmission are drawn level, with the crankshaft along z, and `seat` in `shapes.py` tips them into the truck: change `ENGINE` or `ANGLE` there to move both. The bends of the arms, bars, hoses and exhaust pipes are typed in, so check those by eye.

## Where the values come from

| Value | Source |
|---|---|
| Length 232.9 in, wheelbase 144.5 in | [MotorMatchup](https://www.motormatchup.com/catalog/RAM/1500/2023/Tradesman-4x4-Crew-Cab-5'7%22-Box), for the Tradesman with the same cab, box and drive |
| Height 78.7 in with the Off-Road Group, 77.6 in without it | [Ram's body builder guide](https://medias.fcacanada.ca/bodybuilder/guide/ramtruck/2020/51/Dimensions/Crew_Cab_5apos7_Box_1150/Crew_Cab_5apos7_Box_1150/Crew_Cab_5apos7_Box_1462_en_us.html), crew cab 4x4 with the 5'7" box. The tires differ too, so the body sits 25.5 mm (1 in) higher above its wheels |
| Track 68.5 in in front, 68.1 in at the rear | [Ram 1500 fleet guide 2023](https://dealerimages.dealereprocess.com/image/upload/v1665425426/dvp/1640/DEP%20Commercial%20Content%20Athens/23DOMFLT_FBG_Ram_1500.pdf) |
| Coil springs all around, twin-tube shocks, five-link rear axle, electric steering | The same fleet guide, and the manual |
| Tires 275/55R20 | They come with the optional 20 inch wheels, which the photo shows. The Big Horn's standard size, and the only one that the manual names, is 275/65R18. Photos of the truck from below look more like an 18 inch wheel: the rim is about 0.61 of the tire. Marked `*` |
| All torques, the number of pistons and their size, the minimum rotor thickness | Service manual, the Torque Specifications and Specifications pages of Front Suspension, Rear Suspension, Steering, Brakes, Tires & Wheels, Front Axle, Rear Axle, Driveshafts, Transfer Case, Exhaust, Engine, Fuel, Ignition, Cooling, Accessory Drive, Starting, Charging, eTorque, Automatic Transmission, Electronic Control Modules, Body, Frame, Hood, Wipers, Air Conditioning and Restraints |
| Fluids, how much of them, firing order, spark plug gap, fuel pressure, opening temperature of the thermostat | Service manual, the same pages, in the entry for the engine with eTorque |
| Axle ratio 3.21 | The label on the front axle of the truck in the photos. The [2023 order guide](https://xr793.com/wp-content/uploads/2023/01/2023-Ram-1500.pdf) offers the locking rear axle of the Off-Road Group only with 3.92, but the owner confirms 3.21 |
| Rear axle C235 | The manual lists two. The other one, 256RBI, comes with the Max Tow package and only with 3.92 |
| Lug nuts M14 x 1.50, 22 mm, bolt circle 6 x 139.7 mm | Service manual, Tires & Wheels |
| Rotors 378 x 30 mm in front, 375 x 22 mm at the rear | Parts shops: [front](https://www.americantrucks.com/dynamic-friction-ram1500-oe-replacement-premium-vented-6-lug-rotor-front-600-40120.html), [rear](https://www.americantrucks.com/dynamic-friction-ram1500-oe-replacement-premium-vented-6-lug-rotor-rear-600-40121.html). Their minimum thickness is the manual's. Marked `*`, as the manual gives 336 x 28 mm in front, thinner than its own minimum of 28.4 mm, and 350 x 22 mm at the rear |
| Oil level of both axles, 3 to 6 mm below the fill hole | Service manual, the Fluid Check pages. The General Specifications pages also allow 0 to 3 mm |
| Dual exhaust | The owner of the truck. The parts and how they join are the manual's dual layout; trucks with one tailpipe differ from the muffler back |
| How many bolts and nuts | The text of the removal steps, and where it gives no number, the drawings: two each for the caliper adapters, the calipers, the rear jounce bumper, the master cylinder, each rear stabilizer bar bracket, the left mount of the front axle, each side of the exhaust manifold and each exhaust flange. On the engine and the transmission nearly all counts are read off the numbered or marked fasteners in the drawings |

The service manual is on [lemon-manuals.la](https://lemon-manuals.la/Dodge%20and%20Ram/2023/): 1500 Big Horn, 4D Pickup Crew Cab, 5.7L, 4WD. Engine code EZL is with eTorque, like this truck, and EZH is without. The torque pages of the brakes, steering and both suspensions are the same in both. Each has an entry for automatic and one for part-time control of the transfer case. The owner says the truck has 4WD AUTO, so its entry is EZL with automatic control. For EZL, the lists of pages of the two differ only in the transfer case.

## Belt jobs

The steps, torques and the lock pin come from the manual's pages for the accessory drive belt, the water pump belt, both tensioners and the battery cables. It has no adjustment for either belt, so "Belt slips or squeals" looks for the cause.

- What to look for on the belts and the stethoscope check are the manual's (Belt, Serpentine, Diagnosis And Testing, and eTorque System, MGU Noise). The listening and the water test follow what belt makers publish: [Gates](https://gates.com/us/en/industries/automotive/vehicle-aftermarket/power-up/identifying-and-addressing-causes-of-belt-noise.html), [Dayco](https://na.daycoaftermarket.com/wp-content/uploads/WBTEST-TB-0619-The-Water-Bottle-Test-Tech-Bulletin.pdf). That a stop fitted upside down makes the belt squeal or slip is the manual's.
- The manual gives no socket sizes and no part numbers for the belts, so the steps don't either.
- How far the tensioners swing in the pictures is estimated.

## Find the cause

Seven more guides ask what you see and lead to the likely cause: no start, overheating, brakes, shaking at speed, noise from the front, air conditioning, and a transmission that stays in a low gear. The order of the checks follows the diagnosis tables of the service manual. What is not from it:

- Starting only in Park, the key fob against the start button, an interrupted automatic stop, the warning lights, the transmission reset, the gear limit, 4WD LOW and the coolant dipstick: the [2023 owner's manual](https://vehicleinfo.mopar.com/assets/publications/en-us/Ram/2023/1500_DT/5690659_23_DT_OM_EN_USC_DIGITAL_E6.pdf), pages 20, 112, 121, 131 to 136, 146, 310, 312 and 338.
- Pressing the brake to get back from Neutral to Drive: the [2024 handbook](https://vehicleinfo.mopar.com/assets/publications/en-us/Ram/2024/1500_DT/5816357_24_DT_OH_EN_USC_DIGITAL_E4.pdf), page 58.
- Four-wheel drive that hops or clunks on a dry road, and grille shutters that stay shut as a cause of heat, are general shop knowledge.

## Driving

The Drive button moves the parts by `cars/ram-1500-2023/data/drive.js`. The road, the wheels, the driveshafts, the axle shafts, the engine and its belts move at the speed that belongs to the mph shown. Something that turns more than 15 degrees between two pictures would seem to stand still or run backwards, so it is drawn at a changing moment of that turn. Slow motion runs everything ten times slower.

How it drives is worked out 600 times a second, the way driving simulators do it:

- **Tires:** each of the four pushes sideways by how far it slips, up to a limit, by the curve known as [Pacejka's magic formula](https://en.wikipedia.org/wiki/Hans_B._Pacejka). The limit follows the weight on that tire, and what it uses for gas or brakes is missing for the turn. The slip of the front and rear tires is worked out as in Marco Monster's car model ([carphysics2d](https://github.com/spacejack/carphysics2d)). No code is taken from it. So the front wheels turn as far as you steer at any speed, and at high speed the truck then runs wide.
- **Weight:** the body rides on four springs, dampers and stabilizer bars, and each wheel moves on its own on the spring of its tire. Speeding up, braking, turning and bumps move the weight from wheel to wheel.
- **Engine:** torque by rpm, a converter that slips below its stall speed, and eight gears that shift by speed and gas.
- **Shifting:** it shifts up by how much gas there was in the last seconds, so a foot that comes off for a moment doesn't send it up several gears and back. It shifts down when the foot stays on the gas or the truck gets slow, past several gears if it has to. When you brake it looks ahead, so it is in 1st before it stops.
- **Creep:** at idle the converter still passes on a little, by the square of the engine's speed. With no pedal pressed the truck rolls at about 4 mph in Drive and 5.5 mph in Reverse, and the brake holds it.
- **Shift lever:** Park goes in below 1.2 mph. So do Reverse and Drive while the truck rolls the other way. Above that the truck goes to Neutral, the panel says why, and the gear goes in once it is slow enough.
- **Helpers:** antilock brakes, stability control and four-wheel drive on demand, each in a simple form. Without them it spins in a hard turn, and the rear tires alone can't put the power down. The truck’s 4WD AUTO setting does this with a clutch in the transfer case.

Where the numbers are from:

- [Ram's 2020 specifications](<https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/2020_RAM_1500_SP3v2dc2cfikkot40mu299hvrpu6.pdf>), for the same engine, cab and box: the gear ratios, 395 hp at 5,600 rpm and 410 lb-ft at 3,950 rpm, 5,800 rpm at most, and 3.1 turns of the steering wheel. The most the wheels steer is set to come close to the turning circle given there, 46.2 ft. The axle ratio is from the label on the truck.
- With the gas held down it reaches 60 mph in 6.2 s and runs the quarter mile in 14.8 s at 95 mph. Car and Driver measured 6.2 s and 14.8 s at 94 mph for a 2019 crew cab 4x4 with this engine, as listed by [0-60specs](https://www.0-60specs.com/ram-1500-0-60-times/). Its axle ratio is not given there, and with 3.21 the truck may be slower.
- It stops speeding up at 105 mph. No official figure was found: owners of 2019 and 2021 trucks report that the computer cuts in at 103 to 105 mph, for example on [ramforum.com](https://www.ramforum.com/threads/speed-limiter-delete-adjust.133355/), read only as search excerpts.
- Park below 1.2 mph, and Neutral above it: the 2022 handbook of the Ram 2500 and 3500, on [AutoPark](https://vehicleinfo.mopar.com/assets/publications/en-us/Ram/2022/2500_3500/om_html/GUID-B0939253-3D5C-404B-AA44-FC89F6187118.html), read only as a search excerpt. That Reverse and Drive wait for the same speed is an estimate.
- Estimates: the rest of the torque curve, the converter and how fast the truck creeps, the speeds and waits of the shifts, the weight and where it sits, the springs, dampers and bars, the grip and stiffness of the tires, the brakes, the drag, how far the pedals move, and the size of the speed bumps.

The camshaft turns at half the speed of the crankshaft, and the pistons follow the crank and the length of the rods. Each pulley turns as fast as its size makes it. The white marks on the belts are only there to show them running. The timing chain and the clutch plate of the A/C compressor (A/C off) stand still.

## Doors, windows and the tailgate

What opens, and how, is in `opens` in `cars/ram-1500-2023/data/groups.js`. `js/opens.js` moves it. A job starts with everything closed, and Drive closes the doors and the tailgate.

- The doors turn on the pins of their hinges. How far they open, 66 degrees in front and 68 in the rear, is an estimate. The check strap turns on its own bolt instead of sliding through the door, and the rubber boot of the wires bends half as far as the door.
- The side windows go down by about 41 cm on a curve that keeps the glass in the slot of the door. The distance and the curve are estimates. The rails, the cable and the motor of the regulator stay where they are.
- The middle pane of the rear window slides to the right, as in the manual. Its two pull cables don't move along.
- The tailgate turns by 90 degrees. The manual's page for the tailgate cables shows the small end bolted to the tailgate, the large end on a bolt of the box, and the cable hanging in a loop while the tailgate is closed. The model has two straight halves with a joint instead of a loop. Its length is what the open tailgate needs, and the hollow it hangs in is by eye.
- The sills, the frame around the doors and the black seal between them are by eye.

## Service jobs

The order of the steps, the torques, the fluids and the amounts are the manual's, for the engine with eTorque. What is not from it, or needs a look at the truck:

- The 13 mm socket for the oil drain plug comes from [a list of drain plug sizes](https://lancelhoff.com/oil-drain-plug-sizes/) and [a parts shop](https://americantrucks.com/ram1500-pilot-point-engine-oil-pan-drain-plug-m14-150-head-size-13mm-090-172cd.html). The hex bits for the plugs of the transmission and the axles are not in the manual. These tools have a question mark.
- Where to find Brake Service in the settings of the screen: the owner's manuals for [2019](https://www.manualslib.com/manual/2027851/Ram-1500-2019.html?page=135) and [2020](https://www.manualslib.com/manual/1737169/Ram-1500-2020.html?page=223). Marked `*`.
- The transfer case is the 48-11 with a clutch for 4WD AUTO. The manual’s page of fluids also lists a 48-13 with 4WD AUTO, which takes 1.8 L, but has no other page on it in the entry for this truck. Trucks without 4WD AUTO have a 48-12, which takes another fluid and another torque. The step says so. The manual takes the skid plate off to change the fluid of the 48-11.
- The oil for the rear axle depends on the axle ratio and on limited slip. The steps are not for the axle of the Max Tow package, which takes SAE 80W-90, 2.9 L, and 20 ft-lb (27 N·m) at the fill plug.
- The spark plug socket, the bit for the small rotor bolts and the 3/8 in square drive for the transfer case plugs: the manual names no sizes. The drawings show a round head with a recess, and square holes. These tools have a question mark too.
- That the 48 V cable is clipped to the brace of the motor generator is in the manual's drawing, not in its steps.
- The manual disconnects the battery before it puts the parking brake in service mode. That needs the screen, so the steps do it the other way around.

## Everyday jobs

Battery, jump-start, coolant, thermostat, hoses, brake fluid, wheels, lights, cabin air filter and wiper blades. The order, the torques and the fluids are the manual's. What is not from it, or needs a look at the truck:

- Jump-start: the service manual puts the last black clamp on the negative post of the flat battery. The [2023 owner's manual](https://vehicleinfo.mopar.com/assets/publications/en-us/Ram/2023/1500_DT/5690659_23_DT_OM_EN_USC_DIGITAL_E6.pdf), page 310, warns that this can make the battery explode, and uses bare metal away from the battery. The steps follow the owner's manual.
- Lights: the truck has LED headlights, fog lights and taillights. They have no bulbs, so the three jobs replace the whole light. The steps are the manual's. Only for the headlight does it say that the LEDs are not serviced on their own. For the LED fog light it only has steps for the whole light, and for the taillight it doesn't mention LEDs. Its aiming pages give the distance to the wall and the height of the light. The owner confirms that all three are LED; the [order guide](https://xr793.com/wp-content/uploads/2023/01/2023-Ram-1500.pdf) sells them together on the Big Horn. Trucks with bulbs need other steps. The manual gives a torque for the grille bolts, but none for the bolts of the lights.
- Taking the grille off: the manual frees the trim below the headlights first, which bends. In the app that trim is part of the fenders, so the grille passes through its edge as it comes off.
- Coolant: the manual fills only the bottle. Filling the radiator at its neck first, and pouring back as much as came out, is shop practice. The steps for the lower seal say "if one covers the drain", because the manual names a splash shield there that its drawings don't show.
- Brake fluid: the order of the wheels and the bleeding are the manual's. Taking all four wheels off and drawing the old fluid out of the reservoir first are not. The manual's maintenance schedule has no interval for it.
- Spare tire: the manual only says that it can be lowered and raised, and names the winch. Where the jack is, how the winch and the retainer work and the two lift points come from the [2022 owner's manual](https://www.manualslib.com/manual/3092908/Ram-1500-2022.html). The steps use a floor jack and stands, and only name the points for the truck's own jack.
- Checking the lug nuts again after 25 miles, baking soda on the battery tray, water on the ends of hoses, and what to do if the pedal stays soft are shop practice.
- Cabin air filter: every 15,000 miles on its own page, every 12,000 miles in the quick reference.

## Values in the manual that don't agree

All of them are marked `*`.

- The three upper nuts of a front shock: "Upper Shock Mount to Frame" 46 ft-lb, new nuts, and "Shock Absorber Upper Nut" 52 ft-lb. Both are shown.
- The shock rod nut: 26 ft-lb in two rows, and only one of them asks for a new nut.
- The bracket bolts of the brake hoses: one row for front and rear gives 20 N·m and 16 ft-lb, though 20 N·m is 15 ft-lb, and another gives 12 N·m (9 ft-lb) for the front.
- The bolts between the rear driveshaft and the axle: one torque for M10 and one for M12, without saying which truck has which.
- The nuts of the exhaust manifold heat shields: 89 in-lb (10 N·m) in the table and 70 in-lb (8 N·m) in the steps for the right side.
- The nut that clamps the battery sensor to the negative post: 44 in-lb (5 N·m) in three tables and 62 in-lb (7 N·m) in the eTorque table. Both are shown.
- The dry fill of the transmission: 8.98 qt (8.5 L) in the table of capacities and 9.5 qt (9 L) in the steps after an overhaul. The level check at the fill hole decides.
- The nuts of the front brake lines: the manual has 13 ft-lb (18 N·m) for the front hose and 16 ft-lb (22 N·m) for a front junction block, and doesn't show which joint is which.
- The bolts of the negative battery cable: 30 N·m is given as 22 and as 25 ft-lb for the engine, and one table has 20 N·m.
- The nut of the positive cable at the fuse box: 8, 11 and 12 N·m in different tables. Two of them name the size of the stud, M6 and M8, and those are shown.
- The bolts of the fuse box: 53 in-lb (6 N·m) in one table, 4 N·m in two others.
- The clamp of the fuel filler hose: 3 N·m and 30 in-lb, though 3 N·m is 27 in-lb.
- The fitted height of the valve springs: 50.0 mm in the table of the springs, and no more than 46.0 mm in the steps for grinding the valves.
- The nuts of the 48 V cable channel under the floor: 53 in-lb (6 N·m) in one row and 44 in-lb (5 N·m) in another, without saying which channel is which.
- The nut of the transmission cooler lines at the engine's oil pan: 5 ft-lb (7 N·m) in one place and 53 in-lb (5 N·m as printed) in another.
- Thread lock on the bolts between the engine brackets and the mounts: the steps for the left mount ask for it on both sides, the steps for the right mount and for the engine don't mention it.

Not marked, because one of the two is clearly a slip:

- The cover under the front of the transmission: 40 ft-lb in both places, but one says 54 N·m and the other 50 N·m. 40 ft-lb is 54 N·m.
- The bolts of the exhaust manifold: ten on each side in its own steps and drawings, eight on the page for a new engine.
- What drives the water pump: one page says the main belt, but the pages and drawings for eTorque show a belt of its own.
- Where the PCV valve, the knock sensors and the manifold pressure sensor sit: the descriptions differ from the steps and the drawings. The drawings are followed.
- The nuts of the fuel tank skid plate: 18 N·m (13 ft-lb) in one place, 20 N·m (15 ft-lb) in another.

## Estimates

- The start button: its place comes from a drawing in the service manual, its size and the shape of its trim are estimated.
- The holes in the pulleys of the water pump, the A/C compressor and the tensioners.
- How the length splits into front and rear overhang, and every height between the ground and the roof behind the hood: read off the side photo.
- The badge on the hood follows the picture of the Mopar nameplate 68500542AA, the chrome one for the driver side. Its size and place, and the badge on the door, are by eye.
- The badges on the tailgate follow pictures of the Mopar parts 68276332AA (ram's head), 68276321AC (BIGHORN) and 68276326AD (4x4). Where they sit, their size and the shape of the handle are averages measured on photos of Big Horn 4x4 trucks from 2019 to 2023. How far they stand out is by eye. Some trucks have them in black.
- The hood, the front fenders, the grille, the headlights and the front bumper follow outlines measured on two public sources: the straight front photo in [NHTSA crash test report M20190315](https://nrd-static.nhtsa.dot.gov/reports/vehdb/v10000/v10700/v10725R001.pdf) (a 2019 quad cab with the same front; good to about 1 cm) and the side and top drawings in [Ram's body builder guide](https://medias.fcacanada.ca/bodybuilder/guide/ramtruck/2020/51/Dimensions/Crew_Cab_5apos7_Box_1150/Crew_Cab_5apos7_Box_1150/Crew_Cab_5apos7_Box_1462_en_us.html) for this cab and box (good to about 1.5 cm). Heights are 15 mm more than measured, as that truck stood on tires pressed flat by its weight.
- How deep the dome and the channel of the hood are along its length, how far the parts of the grille stand out, and the depth of the lamps are by eye.
- The grille has the pattern of the trucks in two photos from May 2023 ([crew cab](https://commons.wikimedia.org/wiki/File:Ram_Crew_Cab_DT_1500.jpeg), [quad cab](https://commons.wikimedia.org/wiki/File:Ram_Double_Cab_DT_1500.jpeg)). Trucks from 2019 and 2020 have horizontal bars. The headlights are the LED ones with reflectors: two cups side by side and a strip of small LEDs below them. They and the flat LED fog lights follow two photos ([crew cab](https://commons.wikimedia.org/wiki/File:Ram_1500_DT_Crew_Cab_Fuel-It.jpg), [quad cab](https://commons.wikimedia.org/wiki/File:Ram_DT_1500_Double_Cab.jpg)). How many LEDs the strip has, and which cup is the low beam, are assumed. The owner of the truck this is built for says the front mostly matches; the small differences are still to be found. The lower openings of the bumper hold the tow hooks.
- The width follows Ram's guide: 2,017 mm over the front and the rear fenders, 2,025 mm at the front seats, 2,029 mm at its widest and 2,482 mm over the mirrors. The model is within 6 mm of each. Sales sheets give 82.1 in (2,085 mm) for the body, and nothing in the guide is that wide. How far the doors lean in toward the windows, and the cab above them, follow the front view in the guide (good to about 1.5 cm). How the box narrows toward the tailgate follows its top view.
- The bedliner: the owner's truck has a black drop-in one, a tray that lies loose in the box. Its ribs, its thickness and the panel on the tailgate with its screws are by eye.
- The front tow hooks: the owner's truck has tow hooks. The shape, the two bolts and the place under the end of the frame follow the manual's drawing, the sizes are by eye. The order guide has hooks in front only, so none are drawn at the back.
- The rear of the body follows drawings in the manual. The windshield's curve, the size of the box and how hollow the body is are by eye.
- Where each part under the truck sits: read off drawings that have no sizes. What is in front of what, above what and mounted on what follows them. The distances can be a few centimeters off.
- The rear window: the owner's truck has one in three parts, with a middle pane that slides. How it is made follows the manual's drawings, the widths are measured on them, and thickness and depth are by eye. That a motor moves it is taken from the order guide, which has no manual one.
- The frame, the crossmembers, the mounts of the cab and the box, the hitch and the skid plates: outline, holes and counts follow the drawings, the sizes are by eye. The transmission crossmember sits about 35 cm further back than in the drawings, because the transmission does. The front mounts sit about 16 cm further back.
- The spare tire hangs lower than on a real truck, because the rear bumper of the model is deep. Its size, 275/65R18, is an assumption: the sidewall tells. The owner's truck has the hitch receiver.
- The truck has the Off-Road Group. What is in it is from the [2023 order guide](https://xr793.com/wp-content/uploads/2023/01/2023-Ram-1500.pdf): the raised height, off-road shocks, tow hooks, a locking rear axle, all-terrain tires, a full-size spare and skid plates. The scripts draw the truck at the standard height, and `lift()` in `car-src/ram-1500-2023/shapes.py` raises what the springs carry by 1 in. The arms, springs, shocks, hoses and shafts in between stretch to fit. So in the app, those points are 0.254 units higher than in the scripts.
- The fuel tank skid plate: shape, slots, arms, nuts and bolts follow the manual's drawings. Its size and the hidden brackets on the frame are estimates.
- The edge between the windshield and the front doors follows the side drawing in Ram's body builder guide. The bottom edge of the side windows still sits about 5 cm higher than in the drawing, and the roof about 3.5 cm.
- The skid plates under the front axle and the transfer case are on the truck in the photos. The holes in the front edge, the ribs of the transmission's oil pan, the pattern on its case, the sleeves on the catalytic converters and the rubber sections of the cooler lines follow the same photos.
- The path of the 48 V cable under the floor and of the vent hoses of both axles is led around the parts of the model.
- The two bolts on the right side of the front axle go through the whole mount. On the truck they are short, because the lug sits in front of the mount.
- The lower arms and the steering knuckles in front follow the photos of the truck from below: one wide casting with deep edges, and a knuckle with two arms around the lower ball joint. The mounting points are the same as before.
- The ground bolts: the manual gives 9 ft-lb (12 N·m) for the left front fender only. The other two places are taken to be the same. The nut of the oil cooler tube has the torque of the water pump nuts, because its page only points to that table.
- The levers of the wipers sit under their pivots. There is no room above them below the cowl of the model.
- The wipers: how arm, blade and cover join follows the manual's photos, and the pivots follow its drawing. The length of the blades, the slots of the cowl cover and the back of the taillight with its plug are by eye. The taillight's two screws follow the drawings.
- Where the windshield ends at the bottom is by eye. It is set so that the wiper pivots come out of the cowl cover in front of the glass.
- The liners in the front wheel openings: shape and screws follow a drawing. How far in they reach is set by the parts behind them.
- Behind the door panels, the heater box, the airbags and everything in the four files of `underhood.py`: what is mounted on what and how many fasteners follow the drawings, sizes and places are by eye. The base sound system with six speakers, two temperature zones and the cabin air filter are drawn. Which of them this truck has is not known.
- The sheet metal at the ends of the doors and between them, and the plate that carries the window drive, are plain. The air ducts to the rear floor lie inside the carpet, so they are flatter than on the truck.
- The plate between the engine bay and the cab, which the brake booster and the steering shaft go through.
- Where the hose joins the rear caliper, and at what angle.
- The driveline and the exhaust: what joins what, and on which side each part sits, follow the drawings and the photos. The path of the pipes, the size of the converters, muffler and resonator, and the shape of the transfer case are by eye.
- Which way the bolts of the transfer case's shift motor point. The manual's drawings of the truck show the motor along the truck, on the left; its close-up shows it across its bolts.
- The rear bumper, the taillights, the crease and the handle of the tailgate, the high brake light and the place of the tailpipes below the bumper follow photos of two Big Horn 4x4 trucks from 2019, one of them a white crew cab with dual exhaust. Good to about 2 cm. The taillights have the outline of those trucks. What an LED one looks like inside is by eye.
- The engine: bore, stroke and the angle between the cylinder banks are the manual's. All other sizes are read off its drawings in proportion, and can be 10 to 15 percent off. So is where the engine sits in the bay, and how far it is tipped.
- The transmission, the radiator, the condenser, the air box, the battery and their brackets: the place follows the drawings, the sizes are by eye.
- What the slide bushing bolt of the timing cover screws into: its place in the drawings puts it in front of the left cylinder head.
- The paths of all hoses, pipes, cables and belts. How many ribs the belts have is not known.
- The radiator support is a plain frame, and the top of the air box bracket too.
- The order for the bolts of the valve covers is drawn for the right side only, so the app just says from the middle outward.
- Inside the engine: stroke, bearing and valve sizes are the manual's. The shape of the pistons, rods, rockers, chain and oil pump is by eye.
- The brake lines, the fuel and vapor lines and the wiring: what they join and on which side they run follow the drawings, the exact path is by eye. The small branches of the wiring are left out.
- The cab: what is mounted on what follows the drawings. Sizes, places and the pattern of the seats are by eye. The truck was sold with a split bench or with bucket seats and a console, and with several screens. The split bench and the small screen are drawn. Which ones this truck has is not known.
- The 48 V battery is drawn on the passenger side of the back wall, as in the manual's drawing.
- The torque of the shifter's screws: the manual gives one for the "shifter control support bolts" and doesn't show which those are. Marked `*`.
- The standard air box is drawn. Trucks with the Ram Airflow option have another one, over the engine.

## Not there yet

- A scan.
- The bolts of the front bumper, the skid plate under the transmission, the manual's separate front skid plate, and the lock inside the rear axle.
- The power hop damper on the rear axle. The manual has it, but not which trucks got one.
- What is inside the transmission. The torques of the cylinder head bolts are on the cylinder head.
- The vent hose of the transfer case, and a small black shield next to the transmission's oil pan with "5.7 L" on it. The photos show it, but its name and its fasteners are not known.
- The wires of the sensors low on the engine, and most wiring inside the cab.
- The motor of the sliding rear window, and the heating wires in its glass.
- The flaps inside the heater box, and the tweeters of the larger sound systems.
- The torque of the condenser bolts, the nuts of the motor generator's bridge, the coolant tubes of the transmission heater, and many small screws in the doors and the heater box: the manual gives none.
