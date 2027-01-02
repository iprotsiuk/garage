# 2008 Honda Jazz 1.4 i-DSI SE

First generation (GD), UK car: right-hand drive, 1.4 i-DSI engine (L13A5) with two spark plugs per cylinder, five-speed manual gearbox, disc brakes all round. Sold in North America as the Honda Fit, with a 1.5 engine.

This is the whole car, without jobs yet: body, interior, engine, gearbox casing and driveshafts, suspension, brakes, exhaust, tank and wiring, 148 parts. Doors, bonnet and tailgate open.

## Where the model comes from

There is no scan. The model was made for https://github.com/Acorn221/the-jaaaaaazzzzzzzzz (live: https://acorn221.github.io/the-jaaaaaazzzzzzzzz/) from published sizes, Honda's manuals and public photos, which were looked at only. That repo holds more than is here: the gearbox rebuild with its inner parts, every fixing, all wiring and the fuses. It is under MIT. Its owner, @Acorn221, gives this export under the license of this folder.

## How to build the 3D files

With that model running on port 5199, from this repo's folder:

    node car-src/honda-jazz-2008/export.mjs /tmp/jazz/raw
    npm install --no-save --prefix car-src/honda-jazz-2008 @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer
    node car-src/honda-jazz-2008/build.mjs /tmp/jazz/raw /tmp/jazz/out
    node scripts/put-model.mjs honda-jazz-2008 body /tmp/jazz/out/body.glb      # the same for the other seven

`names.mjs` says which object and file each mesh goes to. The meshes are simplified to within about 0.6 mm, 0.3 mm on the body and less on small parts. Pictures on surfaces are left out: the dials, labels and number plates are plain.

| File | Holds |
|---|---|
| `base` | wheels and tyres |
| `body` | outer body, doors, glass, lamps and bumpers |
| `frame` | underframe and inner body |
| `under` | suspension, steering, brakes, tank and exhaust |
| `engine`, `gearbox` | the engine, and the gearbox with its driveshafts |
| `bay` | radiator, battery, brake servo, ABS unit and wiring |
| `cabin` | interior and boot lining |

## Sources of values

| Value | Source |
|---|---|
| Length 3845 mm | Honda's sizes for the UK car from 2005. Width without mirrors, height and wheelbase: Honda's European sizes for this shape |
| Torques | Honda's European workshop manual for this shape of car, 2002 to 2005, read at http://www.hondafitjazz.com/manual.html. Neither this nor the next is for a UK car of 2008, so every torque is marked `'check'` |
| 36 torques that say "US Fit" | Honda's 2008 manual for the US Fit. 17 are for the same bolt as here. 19 say "where this part differs": check those first |
| Two torques joined by "or" | The two manuals, or two pages of one, give different figures for the same bolt |
| Part numbers | Honda's parts list for a UK Jazz of 2008, 1.4 SE, manual. Thermostat and water pump: UK parts sellers' pages for this engine |

Where each figure was read, page by page, is in `src/data/torques.ts` and `src/data/numbers.ts` of the model's repo.

## Estimates

- Wall thicknesses, ribs, the backs of parts and much of the inside of the body.
- The sizes of most parts in the engine bay, measured from photos.
- The run of pipes, hoses and wires between their ends.

The card of each part on the model's own page says how well it is known.

## Never tried or not done

- Nothing was measured on a real car or tried on one: no torque, no part number.
- No torque was found for the rear disc brakes and the throttle body. The manual covers rear drums.
- The brackets of the fuse box under the bonnet and of the two front impact sensors are missing. The box stands 7 mm off the body, the sensors 4 cm.
- The washer of the reversing lamp switch is drawn without its hole, and the switch is not there.
- The gas struts of the tailgate and the bonnet stay do not move with the lids.

## What to do next

- Jobs. The model's repo has the order of work for the battery, lights, door trim, coils, wiper motor and the gearbox rebuild, in `src/data/takeoff` and `src/data/rebuild.ts`.
- The fuses, relays and wiring, in the same repo.
- Wheel nuts, hoses and bolts as parts of their own, as the jobs need them.
