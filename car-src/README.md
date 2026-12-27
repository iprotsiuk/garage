# From a 3D scan to a car in the garage

For agents and people who add their own car. You need the car, a phone that can scan it and the service manual. Read `AGENTS.md` first; its rules on torques, sources and safety apply to every car.

A car is two folders and one line:

| Path | What |
|---|---|
| `cars/KEY/data/`, `cars/KEY/model/` | What the app loads: parts, jobs, specs, and the 3D files |
| `car-src/KEY/` | The scripts that build the 3D files, and a README with your sources |
| `cars/index.js` | The list of cars. `new-car.mjs` writes the line |

The first car, the 2005 Mazdaspeed MX-5, is older than this layout and sits in `data/`, `model/` and `model-src/`. Use it as the example for jobs and steps. Don't copy its values: a torque from another car is a wrong torque.

**Start small.** A first pull request with the outer body, the wheels, the parts of one job and that job is a good one. More parts and jobs come one at a time.

## 1. Agree on it

Open an "Add a car" issue and wait until the owner gives it the label `accepted`. `KEY` is make, model and year in small letters, like `honda-s2000-2006`. Left-hand drive only for now: the app calls the left side "driver's side". For a right-hand-drive car, say so in the issue.

You don't need the first car's 3D files. Don't run `./update.py models`.

## 2. Scan the car

- The Miata was scanned with [Scaniverse](https://apps.apple.com/us/app/scaniverse-lidar-3d-scanner/id1541433223) on an iPhone with LiDAR, in mesh mode, exported as GLB. Any app that exports a textured GLB works, and so does photogrammetry.
- Scan outside, in the shade or under clouds, with dry paint. Go around slowly, twice: once at hip height, once from above. Then scan the engine bay with the hood open, and the cabin and trunk, each as its own scan.
- Look up the published length, width, height, wheelbase and tire size of your exact model. They set the scale, so nothing has to be measured by hand. Expect a scan to be 1 to 4 % too large or small, and 1 to 2 cm off in places. The published sizes decide.
- Take photos of everything that you will model. A scan is blurry below a few centimeters: it gives positions and sizes, photos and the manual give shapes.

**Scans and photos stay on your computer.** They show plates, the VIN, your street and what is in the car. They are never committed, not even cropped, and never shown in the app. The parts in the app are modeled to the scan.

## 3. Start the car

    node scripts/new-car.mjs KEY "2006 Honda S2000" --length L --width W --height H --wheelbase B
    python3 -m http.server 8000       # then http://localhost:8000/?car=KEY

The sizes are the published ones, in cm. The app now shows a gray box of that size, and every data file is there with a note on what goes in. Only edit files of your own car.

## 4. Line the scan up

    pip install trimesh numpy pillow
    python3 car-src/tools/scan.py look SCAN.glb /tmp/look

This draws the scan from five sides with a grid. Read off the middle of each wheel, on the outside. `--at X,Y,Z --size 0.5` shows a smaller piece for a better reading. Then:

    python3 car-src/tools/scan.py fit SCAN.glb /tmp/car.glb --fl X,Y,Z --fr X,Y,Z --rl X,Y,Z --rr X,Y,Z --wheelbase B --hub H

`H` is the height of the middle of the front wheel above the ground, in cm: read it off the scan, or take a little less than half the tire's height. It prints two widths to compare with the published track, which is a little smaller because it goes to the middle of the tires. For the engine bay, cabin and trunk scans, find the same spots in them and in the whole car, such as strut nuts, hinges and latch bolts, and move them onto `/tmp/car.glb`. Four spots far apart are enough. Check a few distances between them: they have to be the same in both scans.

**Coordinates**, the same everywhere: 1 unit = 10 cm, `[to the car's left, up, forward]`, from the middle of the front axle, on the ground. In Blender the same scan comes in with x to the left, y to the rear and z up. Work there at the same scale and never move the origin.

## 5. Model the parts

- Import `/tmp/car.glb` in Blender as a reference and build each part to it. Write the parts as Python scripts for `bpy` in `car-src/KEY/`, so that others can change them. Blender files aren't taken: they are stored in Git LFS, and GitHub accepts none from forks. How 3D files are stored: `docs/3d-files.md`.
- Every part that comes off, turns or is adjusted in a step is its own object with its own name, down to each group of bolts. What never comes off can be one object.
- The number of bolts, nuts and clamps has to be right. A shape can be an estimate; then say so in your README.
- Nothing floats and nothing ends in the air: a hose reaches both of its fittings.
- Left and right the same? Model the left one, and add the right one as a mirrored copy with `_r` at the end of its name.
- Export only your parts, never the scan, as GLB with "+Y up", then:

      node scripts/put-model.mjs KEY base /tmp/base.glb

  It refuses raw scans, and prints the size of the model and the names of its objects. Compare the size with the car.
- `base` is the file that always loads. Give other groups a file of their own, such as `body`, and list it in `data/areas.js`. Mark the outer body with `shell: true`.
- Limits: 24 MB a file and 40 MB a car. Every version stays in the repo's history for good, so commit a 3D file once per pull request, when it is finished. To make files smaller: `npx @gltf-transform/cli optimize in.glb out.glb --compress meshopt --texture-compress webp --join false --flatten false --palette false`.

## 6. Name the parts

In `cars/KEY/data/`:

    // parts.js
    oilFilter: { name: 'Oil filter', number: '...', nodes: ['oil_filter'], specs: [['Thread', '...']], axis: [0, -1, 0] },
    // details.js
    oilFilter: { does: 'Cleans the engine oil.' },
    // joins.js
    oilFilter: { on: ['engineBlock'] },

`nodes` are the object names from step 5. `axis` points out of the head of what gets turned. Take the `placeholder` part out once your own model is in. Every object needs a part and every part an entry in `details.js`.

## 7. Add repair jobs

Look up the job in the manual for your exact car, for example on https://lemon-manuals.la/. Take the facts and write them in your own words.

    // procedures.js: blocks of steps that several jobs can share
    drainOil: { name: 'Drain the oil', safety: ['hotOil'], steps: [
      { part: 'drainPlug', do: 'Remove the drain plug.', tools: ['socket14?', 'ratchet'], motion: { kind: 'turn' }, removes: ['drainPlug'] },
    ] },
    // jobs.js
    oilChange: { name: 'Engine oil and filter', part: 'oilFilter', parts: ['oilFilter'], procedures: ['drainOil'] },
    // menu.js
    ['Fluids', ['oilChange']],

- Start at step 1 with the car as it stands, and end with everything back on and checked.
- One action per step. Every tightening step has a `Torque` in both units, or `No value given. Snug, by hand`.
- A `?` after a tool, and `'check'` as the third entry of a spec, mean that it isn't confirmed on a real car.
- A job under the car says how to lift this car and where the stands go. Take the points from its manual. No source for them, no job.
- Safety texts go in `safety.js`, tools in `tools.js`. All fields: `docs/jobs.md`. For a job that has to find the cause first: `docs/checks.md`.
- A step without a `view` is shown from its area's camera. To set your own, write `view: { from: [x, y, z], at: [x, y, z] }`.

## 8. Check and send

    node scripts/check-data.mjs cars/KEY       # seconds
    ./update.py check                             # your car's data and every page of it. Has to end with "all right"

Then go through each job at `http://localhost:8000/?car=KEY` and look at every step: can the part be seen, and is it the right one?

In `car-src/KEY/README.md` write how to build the 3D files, where each value comes from, which shapes are estimates, and what was never tried on the car. In the pull request, add one picture of the car **in the app**.
