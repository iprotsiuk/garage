# 2014 Jeep Wrangler Unlimited (JK)

Four-door JK generation, left-hand drive, 3.6L Pentastar V6, finished in Anvil Clear Coat (paint code `PDS` / `LDS`).

Includes the outer body, 3-piece black Freedom Top hardtop, 7-slot grille, lights, bumpers, fender flares, wheels, spare tire, solid-axle underbody outline, interior silhouette, and a **separate Wiring view** (`wiring.glb.txt` + 15 circuits across 6 systems). No repair jobs yet.

## How to build the 3D files

Both `build.py` and `wiring.py` use only the Python 3 standard library (no Blender or extra packages required). Run from the repo's folder:

    python3 car-src/jeep-wrangler-unlimited-2014/build.py /tmp/jeep-out
    python3 car-src/jeep-wrangler-unlimited-2014/wiring.py /tmp/jeep-out
    node scripts/put-model.mjs jeep-wrangler-unlimited-2014 base /tmp/jeep-out/base.glb
    node scripts/put-model.mjs jeep-wrangler-unlimited-2014 body /tmp/jeep-out/body.glb
    node scripts/put-model.mjs jeep-wrangler-unlimited-2014 wiring /tmp/jeep-out/wiring.glb

| File | Holds |
|---|---|
| `base` | Wheels (`255/75R17` tires and 17" 5-spoke alloys), brake rotor/caliper outlines, solid-axle frame/underbody outline, interior silhouette with sport bar |
| `body` | Anvil Gray body tub, hood, 7-slot grille, headlights, signals, front/rear bumpers, fender flares, side steps, doors, swing gate, windshield frame, matte black hardtop, mirrors, glass, taillights, rear-mounted spare tire |
| `wiring` | Separate wiring overlay: battery, TIPM, PCM, alternator, starter, ABS, radiator fan, horns, wipers, washer, blower, CCN cluster, radio, DLC, stop switch, dome lamp, fuel pump, 4 window motors, 4 speakers, 9 factory ground lugs, looms and color-coded circuit paths |

## Sources of values

| Value | Source |
|---|---|
| Wheelbase 116.0 in (294.6 cm) | Published 2014 Jeep Wrangler Unlimited specs (Edmunds, Cars.com, dealer spec sheets) |
| Width without mirrors 73.7 in (187.2 cm) | Published 2014 Jeep Wrangler Unlimited specs (Edmunds, Cars.com, dealer spec sheets) |
| Overall length 184.4 in (468.4 cm) with rear spare; 173.4 in (440.4 cm) without spare | Published 2014 Jeep Wrangler Unlimited specs (Cars.com, Edmunds, dealer spec sheets) |
| Overall height 70.9 in (180.0 cm) hardtop | Published 2014 Jeep Wrangler Unlimited specs (Edmunds; soft top listed at 72.6 in / 184.4 cm) |
| Track width 61.9 in (157.2 cm) front and rear | Published 2014 Jeep Wrangler Unlimited specs (dealer spec sheets) |
| Tire size 255/75R17 (81.4 cm OD) | Factory size on 2014 Sport S / Rubicon / Freedom editions (base Sport uses P225/75R16; Sahara uses P255/70R18, same OD) |
| Brake rotor diameter 11.9 in (302 mm) | Published 2014 Wrangler Unlimited specs (Autoweb) |
| Paint name and code: Anvil Clear Coat (`PDS` / `LDS`) | Jeep JK color charts (RealTruck, Jeep Decal Store, FindCarColors, Everest Auto Paint swatch `#404a4d`; lightened slightly to sRGB `#5e6c75` for neutral 3D lighting) |
| TIPM fuse & relay assignments (`J2`–`J21`, `M1`–`M38`) | 2014 Jeep Wrangler Owner's Manual (TIPM chart via StartMyCar) |
| Connector IDs, wire colors, gauges, circuit codes & grounds (`G101`/`G902A`, `G812A`, `G904A`–`G916A`, `D3000A`–`D7405A`, `F100A`) | [lemon-manuals.la/Jeep/2014/](https://lemon-manuals.la/Jeep/2014/) — Wrangler Unlimited Sport, Automatic Trans, *Connector End Views & Electrical Component Locations* (1–3 of 3) |

## What is an estimate

There is **no 3D scan yet**. Everything was built procedurally from the published dimensions above and general online photo proportions of the 2014 JK Wrangler Unlimited (no images or manual pages are committed).

- **Configuration assumed (adjust to match the owner's Jeep):** textured black Freedom Top hardtop, black composite fender flares, side steps, 5-spoke 17" silver alloy wheels with `255/75R17` tires, Anvil Gray body and grille.
- **Estimated shapes and positions:** exact hood bulge contour, grille slot bevels, flare angles, bumper cross-sections, door hinge sizes, mirror housing shape, taillight depth, wheel spoke profile, tire tread lugs, brake rotor/caliper shapes, solid-axle/differential/frame rails, and interior seats/sport bar silhouette.
- **Wiring overlay:** physical 3D module positions, ground lug bolt coordinates and harness bend routes are estimates placed inside the JK's body envelope. No scan was taken of the engine bay, under dash, or sills.
- **Not yet modeled:** engine bay mechanical components, detailed suspension arms/links/steering, interior dashboard controls, door interiors, soft top, wheel hub lug threads, and full inline splice/bulkhead connectors.

## Not yet verified on a real car

- Nothing has been measured on the owner's Jeep. Trim-specific differences (hardtop vs soft top, body-color hardtop/flares, tire/wheel size, bumpers, side steps, base vs amplified audio, export vs North America lamps) and TIPM/ground physical locations should be verified on the vehicle (`'check'`).
- No repair jobs have been added or tried on the car yet.
