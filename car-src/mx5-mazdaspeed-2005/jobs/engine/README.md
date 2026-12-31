# Inside of the engine (file key `engine`)
Crankshaft, main bearings, connecting rods, pistons, camshafts, valves, springs and spark plugs, and in `model/starter.py` the inside of the starter, the flywheel and the clutch, in `model/ports.py` cylinder 1 cut open, in `model/fuel.py` the fuel pump and its relay, in `model/gears.py` the inside of the transmission, in `model/shift.py` what is between the shift lever and the shift forks. "Start the engine" shows them, on the car they stay hidden (`spare`). The app moves them by `data/engine/inside.js` and by the numbers of teeth in `data/start.js`: change those together.

Build: `./b.sh jobs/engine/model/x_engine.py`, copy `work/x_engine.blend` here, then `./b.sh model/export_area.py -- engine - 16 0`. The script also writes `kinds.json`, `data/engine/inside.js` for the app, and every joint in `anchors.json` that isn't listed as `ROOTS` in the script. Crankshaft, camshafts, valves, spark plugs, starter, flywheel with clutch, gears and fuel pump stand where their joints say, and what hangs on them follows: move a joint, then build again. The crankshaft stands with cylinder 1 at the top as it fires.

## Where the sizes come from
- 2005 Mazdaspeed service manual: bore 83 mm, connecting rod 132.9 mm between centers, piston pin 20 mm, main journals 50 mm, crank pins 45 mm, cam lobes 44.8 and 44.9 mm high, spark plug gap 0.7 to 0.8 mm.
- Moss Miata, 2005 specifications: stroke 85 mm, firing order 1-3-4-2. Haltech's page for the 2001 to 2005 engine has the same order, and the coil pairs 1+4 and 2+3.
- Shops that sell clutches for the 1994 to 2005 car with this engine: clutch disc 215 mm. Not confirmed for the Mazdaspeed.
- 2005 manual, fuel system: the pump hangs in the tank below the service hole cover, the pressure regulator is part of it, the relay sits above the accelerator pedal. The drawing for taking the pump apart gives its shape, but no sizes: those are estimates.
- 2005 manual, overhaul of the Y16M-D transmission: which gears sit on which shaft, which sleeve locks which gears, and the third gear for reverse. The drawings have no sizes.
- Same section, the drawings of the shift rods: the lever moves the control rod, the control rod turns and slides the upper rod, its finger picks the fork for 1st and 2nd, the fork for 3rd and 4th, the arm for 5th and 6th or the arm for reverse. An interlock sleeve holds what was not picked. A counter lever turns the movement around for 5th and reverse. Which way each part goes follows from that and from the pattern on the knob. In neutral the finger stands in the notch of 3rd and 4th (page 2532, "view from A").
- Moss Miata, 2005 specifications: ratios 3.760, 2.269, 1.645, 1.257, 1.000 and 0.843. They list none for reverse, so the app shows none.
- Estimates in the transmission: the number of teeth (chosen to meet those ratios within 0.6 %), 64 mm between the shafts, and all other sizes. Of the shift parts, the way they are joined is from the drawings, and so is where the three shift rods run: page 2531 looks into the open clutch housing from behind, page 2532 shows the assembled shafts, and the distance between the two shafts gives the scale. Read from small drawings, so good to about 1 cm. Where the control rod runs, all sizes, and how far the lever leans are estimates. The app turns the gears by these teeth.
- Estimates: when the valves open and the curve of their lift, valve angles, crank webs, shape of pistons, rods and plugs, everything in the starter, and the number of teeth: 9 on the pinion, 126 on the ring gear.

## Made to fit the engine that is modeled
- The head is lower than the real one, so the valves are about 72 mm long, not 102 mm.
- `head_section` and `block_section` are cylinder 1 cut open through its rear pair of valves. The ports are only modeled there; for the other cylinders the app draws them.
- With the clutch pedal down, the pressure plate and the disc go about three times as far as in the car, or nobody would see the gaps.
- The path of the ports, the angle of the injectors (43° from upright) and how far their nozzles reach in are estimates. The manual's drawing shows that they point down into the ports.
- The big end of cylinder 1 reaches 1.7 cm into the shallow front of the oil pan.
- The camshafts lie in solid metal: the head has no bearing caps.
- The starter stands 17.1 cm from the crankshaft, so the ring gear got 32 cm across to reach its pinion. The real one is probably smaller.
- The transmission housing is modeled too narrow for a flywheel. That is why the steps with the starter leave it out.
- The starter is one solid body with a pinion of its own that never moves. Its inside only makes sense while the body is see-through.
