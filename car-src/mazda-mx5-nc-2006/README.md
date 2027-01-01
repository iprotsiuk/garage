# 2006 Mazda MX-5 NC 1.8 (Bose, hardtop fitted)

European car, left-hand drive. So far: the outer body with the hardtop, the lights and glass, the wheels with the brake discs, the engine bay, the cabin, the suspension, drive line, exhaust and fuel tank below, the small service parts, the inside of the engine, the clutch, the hubs and the insides of the brakes, the heater and A/C unit, and the wiring. 96 jobs, fifteen of them find a cause, and 35 circuits. Under "My car" the roof can be the hardtop, the soft top or open.

## Build the 3D files

    pip install bpy numpy matplotlib scipy
    python3 car-src/mazda-mx5-nc-2006/build.py /tmp/nc
    for f in base body bay cabin under service wires tools inside drive extra; do
      npx @gltf-transform/cli optimize /tmp/nc/$f.glb /tmp/nc/small_$f.glb --compress meshopt --texture-compress webp --join false --flatten false --palette false --simplify false
      node scripts/put-model.mjs mazda-mx5-nc-2006 $f /tmp/nc/small_$f.glb
    done

`build.py` makes the outside, `bay.py` the engine bay, `cabin.py` the inside, `under.py` what sits below, `service.py` the small parts and the jack, `more.py` the bolts and parts for the second set of jobs, `engine.py` the inside of the engine, `drive.py` the clutch, the hubs, the insides of the calipers and the soft top drains, `extra.py` the heater and A/C unit and the small parts of the fuel, steering, light and door jobs, `wires.py` the wiring. `lib.py` has the shapes they share.

`skin.json` is the outer shape. `skin.py`, `detail.py` and `panels.py` made a first guess from three LiDAR scans of the owner's car, taken with the hardtop on. `fitform.py`, `form.py` and `shape.py` then made the shape used here: smooth bumps fitted to the scans, and the lines a scan is too soft for. Those lines (wheel arches and their flares, door, sill, windows, lights, grille, number plate panel) were traced on four photos of the car, after working out where the camera stood. The scans drew the sides about 2 cm too wide, so they were brought in to the 1720 mm of the data sheet. Scans and photos stay with the owner, so only `build.py` runs without them.

## Estimates

- Left and right are the same: the shape is an average of both sides.
- The glass: scans see through it, so it is drawn between its edges.
- The insides of the lights: laid out from close-up photos of this car, in the right order and about the right size. How deep each piece sits is an estimate, and so is the number of LEDs in the third brake light.
- The wheel spokes, the brake calipers, the tail pipes, the wipers, the mirrors and the door handles: from photos, not measured.
- The lower edge of the front bumper and the floor. The scans were poor there.
- How far these stand out is an estimate: the flares round the wheels, the bulge of the hood, the sill, the number plate panel, the hollows behind the door handles and round the fog light covers, the cover of the third brake light.
- The silver was matched by eye to the scans and photos. It isn't a paint code. The only silver in the UK list of October 2005 is Sunlight Silver Metallic, 22V [20]: check the label on the car.
- Photos of other cars of the same shape, on Wikimedia Commons, were looked at for the shapes. Nothing was copied from them.
- Engine bay: what you see from above is placed by one scan and shaped by photos. The belt, its pulleys, the radiator, the condenser and the fan follow the drawings of the 2006 2.0 manual [19]: right parts in the right order, but their sizes and exact places are estimates. So are the lower engine, the oil pan, the radiator hoses and the splash shield.
- Under the car: which parts there are and how they join comes from the same drawings. Shapes and places are estimates, set to the wheels, the engine and the shifter. The 1.8 may differ from the 2.0. Nobody has looked under this car yet.
- Hoses, pipes and wires: the part you can see follows the car. Where they go out of sight is an estimate, and so is every thickness.
- Cabin: placed by two scans, shaped by photos. The dashboard, radio, heater controls, steering wheel and console were measured on one photo from the driver's seat. Gauges, buttons and labels have no words on them. The space under the dashboard, the trunk lining and the folded soft top are simple shapes. The Bose amplifier stands where the manual draws it, behind the left seat. Nobody has looked at it on this car yet.
- Service parts (plugs, filters, bulbs, sensors, pads, switches, window regulators): which there are and how they come off follows the 2.0 manual. Their exact places are estimates, unless a photo showed them. Those most likely to differ have a small * in the app.
- Bolts, links, door plates, the alternator duct and the hardtop side latches (`more.py`): how many and what they hold follows the 2.0 manual. Places and shapes are estimates.
- The inside of the engine (`engine.py`): which parts there are, how many and in which order follows Mazda's manual for this engine family [22]. Bore and stroke are real, the other sizes are estimates. Where the plug for the timing pin and the oil pressure sensor sit is an estimate too.
- Clutch, hubs, caliper insides, soft top drains and control units (`drive.py`): which parts there are and in which order follows [23] and [24]. Sizes, bolt counts not named there and exact places are estimates.
- Heater and A/C unit, fuel pump cover, steering pump and rack bolts, door hinges, stays, strikers and window stops, headlight setting screws (`extra.py`): which parts there are follows [23]. Shapes and places are estimates.
- The soft top, when it is up, has the shape of the hardtop. It was never scanned.
- The wall behind the seats is one piece here. On the car it is about ten trims and a cross bar.
- Wiring: colors, fuses and ends come from the diagrams of the 2.0 for North America [19], and for the engine control, stability control, locks and card key from [23]. The way each wire takes is an estimate. Connectors in between and wires that only a European car has (rear fog light, headlight height, side turn signals) are left out.
- Jobs: torques from [19], and the order too where it gives one. How the hardtop and the soft top come off and on is from [21], where the hardtop is the one sold in Canada. From neither: loosening and tightening the suspension bolts again with the wheels on the ground, and most of the questions in the jobs that find a cause. Nobody has tried them on this car. Socket sizes are guesses and marked.
- The hinges of the hood aren't modeled. Where it turns is an estimate.
- Badges and number plates are left out.
- Nothing was measured by hand on the car.

How sure a value is: **A** = several sources agree, or a parts maker's catalogue. **B** = one source, or from the North American 2.0 manual. **C** = owners' forums, or sources that disagree. Confirm B and C on the car.
Torques come from the North American 2.0 manual [19]. For the engine there is also Mazda's own manual for the L8, the family of this 1.8 [22]. It was written in 2002, for the Mazda6, so every torque is still marked `'check'`.

## Size

| What | Value | Sure | Source |
|---|---|---|---|
| Length, width, height | 3995, 1720, 1245 mm, 1255 with the hardtop | A | [1], [2], [20] |
| Weight with a 75 kg driver, most allowed | 1155, 1355 kg | A | [20] |
| Axle load, front and rear, most allowed | 665, 690 kg | A | [20] |
| Wheelbase | 2330 mm | A | [1], [2] |
| Track, front and rear | 1490, 1495 mm | A | [1], [2] |
| Ground clearance | 136 mm | B | [3], Roadster Coupe 1.8 |
| Tires on this car | 205/50 ZR16 87W, on 16 inch five-spoke alloys | A | Read off the car. Matches [1], [3] |
| Wheels | 6.5J x 16 ET55 | B | [1] |

## Engine and fluids

| What | Value | Sure | Source |
|---|---|---|---|
| Engine | L8 (L828), 1798 cc, bore 83 x stroke 83.1 mm, 10.8:1, 126 hp at 6500 rpm | B | [1] |
| Gearbox | 5-speed manual | A | [1], and the gear knob |
| Oil with filter | 4.3 L | A | [1], [2] |
| Oil, dry engine | 4.6 L. That is also the figure of the UK list. A normal change takes less: go by the dipstick | B | [20], [22] |
| Oil without filter | 3.9 L | B | [2] |
| Coolant | 7.5 L [2] or 7.7 L [1] | C | sources disagree |
| 5-speed gearbox oil | 2.0 L | B | [2] |
| Rear differential oil | 0.7 L | B | [2] |
| Fuel tank | 50 L. The 48 L in [2] is the North American car | A | [1], [20] |
| Torque | 167 N·m at 4500 rpm | A | [20] |
| Gears | 3.136, 1.888, 1.330, 1.000, 0.814, reverse 3.758, final 4.100 | A | [20] |
| Fuel | unleaded, 95 RON | A | [20] |
| A/C gas | R-134a, 0.45 kg | B | [2] |
| Spark plug gap | 1.25 to 1.35 mm, 2.0 engine | B | [5] |
| Battery | 12 V, 36 Ah (5 HR) | B | [5] |

## Brakes and suspension

| What | Value | Sure | Source |
|---|---|---|---|
| Front disc | 290 x 22 mm, minimum 20, height 45, center bore 72, ventilated, 5 holes | A | [6], [7]. [6] lists the 2.0 |
| Rear disc | 280 x 10 mm, minimum 8 [6] or 8.4 [8], height 40, center bore 72, solid, 5 holes. Go by the number stamped on the disc | A | [6], [7] |
| Bolt circle | 5 x 114.3 mm | B | [8] |
| Front pad | 123 x 58 x 15 mm | B | [6], the 2.0 |
| Suspension | Front double wishbone, rear multilink. [1] says struts, which is wrong | B | [3] |

## From the 2.0 workshop manual

All from [19], a North American 2.0. Confirm on the 1.8.

| What | Value | Sure |
|---|---|---|
| Wheel nuts | 88 to 118 N·m | B |
| Tire pressure, 205/50 R16, cold | 200 kPa front and rear. The label on the car counts | B |
| Rear drive shafts | left 778.5 to 788.5 mm, right 818.5 to 828.5 mm | B |
| Differential oil | 0.6 to 0.8 L, API GL-5, SAE 90 | B |
| Minimum brake pad | 2.0 mm | B |
| Belt order | crankshaft, water pump, tensioner, alternator, idler, power steering, A/C compressor | B |
| Exhaust | manifold nuts 43 to 64, flange nuts 38 to 52 N·m | B |
| Power plant frame nuts | 126 to 154 N·m | B |
| Propeller shaft nuts | 49 to 59 N·m | B |
| Gearbox to engine | 37 to 52 N·m | B |

### Torques and values used in the jobs

All from [19], B, and all marked `'check'` in the app.

| What | Value |
|---|---|
| Oil drain plug, oil filter | 30 to 41, 15 to 20 N·m. The page misprints the first one's ft-lb |
| Spark plugs, coil bolts | 10 to 14, 6.0 to 9.5 N·m |
| Gearbox drain plug, fill plug | 39 to 59, 25 to 39 N·m |
| Differential plugs | 39.2 to 53.9 N·m |
| Radiator drain plug | 0.8 to 1.5 N·m |
| Water pump bolts, its pulley | 8.0 to 11.5, 17 to 23 N·m |
| Caliper bolt, front and rear | 21.6 to 31.4, 20.0 to 25.0 N·m |
| Bleeder screws, front, rear, clutch | 6.9 to 9.8, 6.0 to 8.0, 5.9 to 8.8 N·m |
| Battery clamp, battery tray | 3.9 to 6.9, 8.8 to 12.7 N·m |
| Air hose clamp | 2.5 to 3.4 N·m |
| Rear light nuts | 3.9 to 5.9 N·m |
| Parking brake | 1 to 3 clicks at 98 N |
| Oil | 5W-20, API SL. That is for North America: go by the European owner's manual |
| Caliper brackets, front and rear | 78.4 to 101.9, 49.0 to 68.6 N·m |
| Front disc screws | 9.8 to 14.7 N·m |
| Disc wobble, thickness difference | 0.05, 0.015 mm at most |
| Front shock: top nuts, lower bolt | 46.1 to 62.8, 78.2 to 103.4 N·m |
| Front upper arm: bolts, ball joint nut | 84 to 98, 56 to 72 N·m |
| Rear shock: top nuts, top bolt, lower bolt | 46.1 to 62.8, 23.5 to 31.7, 88 to 119 N·m |
| Rear upper link bolt, stabilizer links | 75.5 to 102, 43.1 to 60.8 N·m |
| Toe, front and rear | 2 ± 4, 3 ± 4 mm in |
| Alternator bolts, its cable, starter bolts, its cable | 38 to 51, 9.8 to 14.7, 38 to 51, 9.8 to 11.7 N·m |
| Thermostat, oxygen sensors | 8.0 to 11.5, 29 to 49 N·m |
| Clutch cylinder, pedal lock nut, pedal play | 18.6 to 25.5, 11.8 to 16.7 N·m, 5 to 15 mm |
| Wiper arms, mirror, seat, amplifier | 23.5 to 27.4, 4.2 to 6.1, 36.3 to 54, 6.9 to 9.8 N·m |
| Gap at the front roof latch | 3 to 7 mm |
| Valve clearance, cold | intake 0.22 to 0.28, exhaust 0.27 to 0.33 mm |
| Compression, hot oil pressure at 3000 rpm | 1720 kPa (at least 1204), 337 to 591 kPa. Those are the 2.0's: the app shows the 1.8's from [22] |
| Oil under the shifter of the 5-speed | 290 to 330 ml, API GL-4 or GL-5, SAE 75W-90 |
| Tie rod end nut, lock nut | 47 to 59, 68.6 to 98 N·m |
| Radiator brackets, lower and upper | 18.6 to 25.5, 7.8 to 10.8 N·m |
| Throttle body, trunk latch | 8.0 to 11.5, 7.9 to 10.7 N·m |
| Bulbs [21] | low beam H7 55 W, high beam H9 65 W, turn WY21W, brake and tail W21/5W, back-up W21W, parking and plate W5W |
| Power steering fluid | ATF M-III or the same kind |

After the battery was off, the steering angle sensor has to be set again (ignition ON, full right lock, full left lock), or the stability control stays off [19].

## The engine, from Mazda's manual for the L8

All from [22], B, and marked `'check'` in the app. The L8 there is the 1.8 of the first Mazda6. Its engine room, gearbox, plug pins and chassis are another car's, so nothing about those was taken. Where [19] has the same value for the 2.0 MX-5, the two agree or the text says so.

| What | Value |
|---|---|
| Compression | 1750 kPa, at least 1225, at most 196 between cylinders |
| Oil pressure, 100 °C, 3000 rpm | 234 to 521 kPa |
| Idle, ignition | 650 to 750 rpm, about 10° before the top |
| Fuel pressure | 375 to 450 kPa, over 200 after 5 minutes |
| Injectors | 11.4 to 12.6 ohm |
| Coolant sensor | 35.48 to 39.20 kilohm at 20 °C, 3.65 to 4.02 at 80 °C, 10 to 14 N·m |
| Crankshaft and camshaft sensor | 400 to 550 ohm. The first one's bolts: 5.5 to 7.5 N·m |
| Heater of the oxygen sensors | front 3.0 to 3.6, rear 5 to 7 ohm |
| Oil pressure sensor | 12 to 18 N·m, no sealant on the first 1 to 2 mm |
| Crankshaft pulley bolt | 96 to 104 N·m, then 87 to 93°. New bolt, no key |
| Camshaft wheels | 69 to 75 N·m |
| Front cover | 18 bolts 8.0 to 11.5, 4 bolts 40 to 55 N·m |
| Plug of the timing pin | 18 to 22 N·m |
| Valve cover | 8.0 to 11.5 N·m, in [19] 8.0 to 10.5, which the app uses |
| New tappet | old thickness + measured gap - 0.25 mm intake, 0.30 mm exhaust |

The order of the timing chain, front seal and valve clearance jobs follows [19], since the engine sits lengthwise here. The head gasket, pistons and bearings have their values on the parts, but no job: the manual takes the engine out of a front-wheel-drive car for them.

## From the 2007 manual

All from [23], a North American 2.0 of 2007, B, and marked `'check'` in the app. What was already known from [19] isn't repeated.

| What | Value |
|---|---|
| Clutch cover bolts, flywheel bolts | 25 to 33, 108 to 116 N·m |
| Clutch disc | at least 0.3 mm above the rivets, wobble at most 0.7 mm |
| Flywheel wobble, pilot bearing depth | at most 0.1 mm, 4 to 5 mm |
| Clutch pipe, clutch pedal stroke | 12.7 to 21.6 N·m, 130 mm |
| Power plant frame, height at the front | 26.7 to 34.7 mm |
| Braces under the tunnel | 17.7 to 26.5 N·m |
| Front hub bolts, lower ball joint | 54 to 60, 109 to 141 N·m |
| Rear hub nut | 235 to 275 N·m, always a new one |
| Rear lateral links, upper trailing link, toe link | 109 to 135, 73.5 to 93.5, 31.3 to 42.1 N·m |
| Wheel speed sensors: bolt, gap front and rear | 7.8 to 10.8 N·m, 0.3 to 1.0, 0.8 to 1.6 mm |
| Brake hose bolt, brake pipe nut | 21.6 to 29.4, 12.8 to 21.6 N·m |
| Brake pedal: height, play | 167, 2 to 5 mm |
| Card key battery | CR2025 |

The oil pressure sensor is a simple switch in [23]: the gauge doesn't show a real pressure.

Soft top drains, from Mazda's bulletin [24]: cars built before 20 November 2006 left the factory without a filter in the drains. By its chassis number this car is one of them. Later parts: filters NEY1R1782 and NEY1R1792, valves NE51R1784E and NE51R1789E, foam NH18R1782. The bulletin is North American: ask a dealer whether they fit.

Left out: the power hardtop, the 6-speed and automatic gearboxes, and the engine overhaul section, which covers the 2.0 and the 2.3 but not the L8. Teaching a new card key needs Mazda's tester.

### Heater, fuel, steering, doors and lights

From [23] too, B.

| What | Value |
|---|---|
| Radiator fan: nut of the wheel, motor bolts | 2.9 to 3.9, 3.9 to 4.9 N·m |
| Radiator fan, current slow, middle, fast | 4.8 to 7.8, 6.4 to 9.4, 9.0 to 12.0 A |
| Coolant cap opens, leak test | 93 to 123 kPa, 123 kPa for a minute |
| A/C: compressor bolts, pipes and condenser | 17.6 to 26.5, 6.9 to 9.8 N·m |
| A/C: gas, oil, gap of the magnetic clutch | R-134a 450 g, DH-PR 130 ml, 0.3 to 0.6 mm |
| Cabin fan control, between B and C | 0.12 kilohm both ways |
| Fuel pressure of the 2.0 | 350 to 410 kPa, 250 after 5 minutes. The app shows the 1.8's from [22] beside it |
| Fuel rail bolts, fuel pump screws, tank bolts | 20 to 26, 1.5 to 2.6, 21.6 to 30.4 N·m |
| Steering pump bolts, pressure pipe bolt | 18.6 to 25.5, 29.4 to 44.1 N·m |
| Steering rack bolts, joint bolt, return pipe | 74.4 to 104.8, 17.6 to 26.5, 27.5 to 39.2 N·m |
| Steering wheel nut, play at the rim | 39.2 to 49.0 N·m, 0 to 30 mm |
| Power steering system | 1.19 L, 7.55 to 8.05 MPa |
| Front stabilizer brackets | 34.7 to 50.0 N·m |
| Propeller shaft wobble | 0.4 mm at most |
| Drive shaft clip | 31.2 mm wide |
| Back-up light switch | 25 to 34 N·m |
| Door hinge bolts, window stops and glass nuts | 17.6 to 30.4, 8.8 to 12.7 N·m |
| Door glass height, 210 mm from its rear edge | 347 to 349 mm |
| Low beam at 3 m | 30 mm below the middle of the lamp |
| ABS unit nuts, headlight bolts, dashboard bolts | 6 to 10, 6.9 to 9.8, 15.7 to 22.5 N·m |

The wiring diagram of the A/C is for a car without automatic A/C. This car has it, so its controls may be wired differently.

Left out: rebuilding the steering rack, the steering pump and the differential, which needs Mazda's presses and gauges; taking the dashboard out, for the airbags and the A/C gas; new windshield glass; xenon headlights, daytime lights and seat heating, which this car doesn't have. The oil pan and the oil cooler have values here or on the parts, but no job.

## Coolant hoses

The bores are those of a Mishimoto silicone kit for the NC [9]. The rubber originals can differ on the outside. No source gives lengths or bends: they come from the scan and photos.

| Hose | Inside | Outside |
|---|---|---|
| Kit hoses 1 and 2 | 31 mm | 41 mm |
| Kit hose 3 | 7.6 mm | 15.5 mm |
| Kit hoses 4 and 5 | 32 mm | 42 mm |

The kit's text doesn't say which hose is which.

The do88 kit [10], [11] names LFG81518YA and LFG11518XA. The first is for cars from chassis 129924 on, so it is **not** the original number of this car. See the next table.

Not found: sizes of the brake, clutch, fuel, vacuum, power steering and A/C lines.

## Read off this car

From the owner's photos of the engine bay. The photos stay out of the repo.

| What | Value | Sure |
|---|---|---|
| Coolant | FL22, on the cap | A |
| Expansion tank cap | 108 kPa (16 psi) | A |
| Brake fluid | DOT 3, on the cap | A |
| Brake booster | NF4743800, Bosch 0204023178 | A |
| Engine label, on the valve cover | L827. The published code for the 1.8 is L828 [1]: use the number stamped on the engine if the code matters | B |
| ABS/DSC unit | NE5?-43-7A0, partly hidden by a pipe | C |
| Hose across the front of the engine | Power steering: it comes from the tank whose cap says so. Not a radiator hose | A |
| Hardtop | Removable, with a heated glass rear window and its plug. One latch in the middle of the windshield frame with a RELEASE button, one at each side behind the seats | A |
| Speakers seen | Two in each door, two in the rear bulkhead. The dash one isn't photographed yet | A |
| Switches left of the wheel | Headlight height, DSC OFF, passenger airbag ON/OFF | A |
| Gauges | Fuel, rev counter with red marks from about 6500, oil pressure, speed to 240 km/h, coolant temperature | A |
| Seats | Cloth | A |

Layout, seen from the front seat: brake fluid at the back left, large fuse box at the front left, air filter box in the front middle, battery under the cover right of it, coolant tank in front of the battery, washer tank at the front right, ABS/DSC unit at the right behind the battery.

## Part numbers for this car

Equipment, from the owner: DSC, smart keyless, no heated seats, 5-speed. Seen in photos: 6-CD changer in the dash, Bose, automatic A/C (AUTO for fan and air direction, 15 to 29 degrees), the removable hardtop. The soft top is folded behind the seats, under the hardtop.

From the European catalogue for 2005 to 2007 [18], picked by the car's chassis number. The number itself is left out of this repo on purpose. It falls between two changes that the catalogue dates 4 August and 1 October 2005, so the car was probably built then. The page texts were read by machine: check a number with a dealer before ordering. Mazda may have replaced it since.

| Part | Number | Valid for | Sure |
|---|---|---|---|
| Radiator hose (ref 15185) | LFG21518Y | chassis 100598 to 115784 | B |
| Water hose (ref 15184) | LFG115184 | all | B |
| Expansion tank hose | LFG115381 | up to 110054 | B |
| Hose clamps, 4 | LFG115182 | from 100598 | B |
| Thermostat cover | LF5015170C | up to 115784 | B |
| Water pump inlet gasket | LF0215165 | up to 124658 | B |
| Radiator | LFG215200E | all | B |
| Heater hoses | NE51612EX, NE51612EY, NE516124X, NE516124YA | all | B |
| Heater pipes | NE5161220, NE516122Y | all | B |
| Front brake hoses, right and left | NF4743980A, NF4743990 | all | B |
| Other brake hoses, 2 (probably rear) | NF4743810 | all | B |
| Front brake pipe, with DSC | NE5545250C | later version | C |
| Front brake pipes, right and left | NE5345280C, NE5345320D | later version | C |
| Rear brake pipe, with DSC | NE5545350D | later version | C |
| Clutch pipes | NE5141360, NE5145510B | first one up to 117303 | C |
| Clutch hose | F15141380B | up to 117303 | C |
| Bose amplifier, without heated seats | N13166920 | up to 104036 | B |
| Bose dash speaker | NE6166960 | 7 speakers | B |
| Bose door woofers, 2 | NE6266960 | 7 speakers | B |
| Bose rear speaker | NE6466960A | 7 speakers | B |
| Bose small speakers, 2 | N17066A60 or NE6466A60, changed at 137130 | 7 speakers | C |
| Bose microphone | FE0166EM0 | 7 speakers | B |
| Door wiring, driver and passenger, with 6-CD changer | NE9967190F, NE9967200E | up to 108753 | B |

The catalogue says "7 speakers", not Bose. Dashboard wiring, with smart keyless and full automatic A/C, up to 113093: NF7667030E, for the 6-CD changer (C). The catalogue gives no lengths or diameters.

## Bose

| Part | Value | Sure | Source |
|---|---|---|---|
| Dash, center | 1 mid/high, 80 mm, 3.6 ohm | B | [12] |
| Doors, upper | 2 mid/high, 80 mm, 3.6 ohm | B | [12] |
| Doors, lower | 2 woofers, 200 mm, 1 ohm | A | [12], size also in [13] |
| Rear bulkhead | 2 mid/high, 80 mm, 3.6 ohm | B | [12] |
| Microphone | AudioPilot, in the dash | B | [12] |
| Amplifier | Behind the seats, high up, under the rear package trim. The removal drawing shows it on the left [19]. The parts list and the speaker drawing of [23] say the right side of the trunk area, and forums the passenger side [14], [15] | C | sources disagree |

Don't connect normal amplifiers or 4 ohm speakers in place of single parts: the woofers are 1 ohm.

Head unit wire colors, all **C**, one page that calls itself unconfirmed [16]. Measure before cutting or joining anything.

| Wire | Color |
|---|---|
| Constant 12 V | Blue/Red |
| Switched 12 V | Red/Black |
| Ground | Black |
| Illumination | White/Blue |
| Antenna | Blue |
| Center speaker + and - | Blue/Black, Green/Yellow |

Rear speakers: [16] and [15] give different colors, so none are listed. [16] also says that the NC has headrest speakers; that is the later ND.

## Fuses

From a 2006 list [17] that follows the North American car. The amps agree with the workshop manual [19], but it numbers the fuses differently: go by the names, and by the lid of the box.

**Engine bay:** 1 FAN 30 A, 2 FAN 7.5, 3 DEFOG 20, 4 H/CLEAN 20, 5 ROOM 15, 6 IG KEY2 15, 7 HEATER 40, 8 ABS 30, 9 FOG 15, 10 R.FOG 7.5, 13 MAG 7.5, 14 ST 20, 15 TAIL 15, 16 ABS 40, 17 BTN 30, 18 MAIN 120, 19 EGI INJ 10, 20 EGI COMP1 10, 21 EGI COMP2 10, 22 HEAD LOW L 15, 23 HEAD LOW R 15, 24 HEAD 15, 25 P.WIND 20, 26 ENGINE 15, 27 WIPER 20, 28 DRL 15, 29 HORN 15, 30 STOP 10, 31 ETV 10, 32 FUEL PUMP 15, 33 HAZARD 10, 34 P.WIND2 20, 35 IG KEY1 40

**Driver's side:** 1 ACC 7.5 (audio, mirrors), 2 AUX PWR 15, 3 METER 15, 4 S.WARM 20, 5 ILLUMI 7.5, 6 A/C 7.5, 7 ENGINE 7.5, 9 M.DEF 7.5, 10 AUDIO 20, 11 D.LOCK 20, 12 SILEN 7.5

## Manuals

- Haynes, MX-5 2005 to 2015, UK cars: covers the 1.8 (L8) and has wiring diagrams. https://haynes.com/en-au/mazda/mx-5/2005-2015
- 2006 MX-5 2.0, North America, free: https://lemon-manuals.la/Mazda/2006/MX-5%20Miata%20L4-2.0L/ . Good for body, brakes and wiring layout. Mark what is taken from it `'check'`. Read so far: belt, radiator, exhaust, suspension, steering, gearbox, differential, fuel tank, fuses, audio.

## Still needed

1. Photos of both fuse boxes, open, and of the inside of their lids.
2. A look from below, to confirm the parts drawn from the 2.0 manual.
3. Cable lengths and routes: no source gives them.

## Sources

1. https://www.auto-data.net/en/mazda-mx-5-iii-nc-1.8-i-16v-126hp-11251 and its compare page
2. 2007 MX-5 owner's manual, North America, 2.0: https://www.manualslib.com/manual/100471/Mazda-Mx-5.html?page=398
3. https://cars-data.com/en/mazda/mx-5/2006/roadster-coupe-1-8-executive--43605/specs
4. https://www.carsales.com.au/research/mazda/mx-5/2006/no-badge/
5. The same owner's manual, page 396: https://auto.manualsonline.com/manuals/mfg/mazda/mx5_1.html?p=397
6. https://www.bremboparts.com/africa/en/catalogue/mazda-mx-5-iii-nc-2-0-nc18/000018887-1
7. https://www.roadster.blog/2013/07/roadster-brakes.html
8. https://cararac.com/brake-discs/mazda/mx-5.html
9. https://www.walmart.com/ip/102685792
10. https://progressiveparts.com/product/do88-mazda-miata-mx5-nc-2006-to-2015-coolant-hose-kit-do88-kit140
11. https://www.scstyling.com/en/choose-car/mazda/911-kit140/cooling-hoses-mazda-mx-5-miata
12. https://www.roadster.blog/2013/11/roadster-factory-stereos.html
13. https://www.crutchfield.ca/learn/2006-2015-mazda-mx-5-miata.html
14. https://forum.miata.net/vb/showthread.php?t=383232
15. http://wiki.miata.net/tiki-index.php?page=NC+Bosectomy
16. https://www.modifiedlife.com/2006-2015-mazda-mx-5-miata-radio-wiring-diagram-nc/
17. https://www.autogenius.info/mazda-mx-5-2006-fuse-box-diagram/
18. https://www.classicmazdaepc.de/parts/MX-5/AENA09/index.html
19. 2006 MX-5 2.0 workshop manual, North America: https://lemon-manuals.la/Mazda/2006/MX-5%20Miata%20L4-2.0L/Repair%20and%20Diagnosis/
20. Mazda MX-5 vehicle specifications, Mazda UK, October 2005, part no. MCAG834B: https://en.mazdaclub.cz/manual_download.php?id=3266 . It lists the 1.8. Equipment differs by country: there the 1.8 had no DSC and no Bose, and this car has both.
21. 2006 MX-5 owner's manual, North America, 2.0, form 8U35-EA-05F. The sizes on its page 10-5 are those of another car.
22. Mazda workshop manual for the engines L8, LF and L3, 1731-1E-02C, March 2002, and the first Mazda6's workshop manual with it, for the engine's sensors and fault codes. A PDF the owner has.
23. 2007 MX-5 workshop manual and wiring diagrams, North America, 2.0: clutch, axles, suspension, brakes, stability control, card key, exterior trim, component locations. A second set of its sections: doors, windows and mirrors, interior trim, seats, heater and A/C, cooling, fuel, lubrication, power steering, differential, propeller shaft, ABS, lights. PDFs the owner has.
24. Mazda service bulletin 09-046/10, soft top drains, in the 2006 manual [19].
