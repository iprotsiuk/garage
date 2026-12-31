# Inside of the engine (file key `engine`)
Crankshaft, main bearings, connecting rods, pistons, camshafts, valves, springs and spark plugs. "Start the engine" shows them, on the car they stay hidden (`spare`). The app turns them by the numbers in `data/start.js`: change both together.

Build: `./b.sh jobs/engine/model/x_engine.py`, copy `work/x_engine.blend` here, then `./b.sh model/export_area.py -- engine - 16 0`. The script also writes `anchors.json` and `kinds.json`. The crankshaft stands with cylinder 1 at the top as it fires.

## Where the sizes come from
- 2005 Mazdaspeed service manual: bore 83 mm, connecting rod 132.9 mm between centers, piston pin 20 mm, main journals 50 mm, crank pins 45 mm, cam lobes 44.8 and 44.9 mm high, spark plug gap 0.7 to 0.8 mm.
- Moss Miata, 2005 specifications: stroke 85 mm, firing order 1-3-4-2. Haltech's page for the 2001 to 2005 engine has the same order, and the coil pairs 1+4 and 2+3.
- Estimates: when the valves open and the curve of their lift, valve angles, crank webs, shape of pistons, rods and plugs.

## Made to fit the engine that is modeled
- The head is lower than the real one, so the valves are about 72 mm long, not 102 mm.
- The pistons end below the joint of block and head, which is modeled about 3 cm too high.
- The big end of cylinder 1 reaches 1.7 cm into the shallow front of the oil pan.
- The camshafts lie in solid metal: the head has no bearing caps.
