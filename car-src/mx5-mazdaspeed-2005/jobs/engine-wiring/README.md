# Wiring of the engine computer
File key `engineWiring`, `model/engine-wiring.glb.txt`: 62 objects, 119,000 triangles, 0.9 MB packed. 39 wire objects, 5 circuits: main relay, fuel pump, sensors, ignition coils, injectors. Circuits, parts and texts are in the app's `data/engine-wiring/`.

## Build
From this folder, after `./check_all.sh`, because the ways are found between the finished parts in `work/`:

    python3 model/build.py                  # 90 s: ways, wires, tape, clips, joints -> x_engine-wiring.blend, anchors.json
    node model/circuits.mjs                 # circuits.json for model/graph.py, from the app's circuits
    cp x_engine-wiring.blend ../../work/ && cd ../.. && ./b.sh model/export_area.py -- engine-wiring

- `model/wiring.json`: every wire with its color, thickness and harness.
- `model/way.py` finds a free way through the car for a bundle. `model/routes.py` takes both ends of each wire from the parts it joins (`anchors.at`, connector holes, a ray onto the metal) and asks for the way. So wires follow when a part moves: build again.
- `model/parts.py`: injector connectors, X-14, X-15, X-16, both ground rings and the bracket of the fuel pump relay.
- Bundles, tape and clips use the tools in `../lights/model/zones/`.

## From the manual
2337 (B-1a: main relay, injectors, coils), 2338 (B-1b: sensors), 3584 (B-2: fuel pump), 3576 to 3579 (connectors), 3625 (grounds): colors, terminals, fuses, which connector each wire goes through, and roughly where connectors and grounds are. All for the turbo engine.

## Estimates
- Ways of the wires, clips, tape, wire thickness, and the exact places of X-14, X-15, X-16 and grounds 5 and 9.
- The bracket of the fuel pump relay. The manual only shows that the relay is above the accelerator pedal.
- Which hole of the connectors at the MAF sensor and the fuel pump each wire goes into.
- Fuel pump relay control: terminal 2M is the one of cars with an immobilizer. Without one the wire is red and goes to 2O. Marked `'check'`.

## Left out
The condenser of the coils (B1-07), the ignition supply wire from the ignition switch to the fuse box, and what else runs in these harnesses.

## In the checks
Wires run inside the finished `engine_harness` and its branches, which are solid models: `POKES IN` for them is on the known list, as for tape.
