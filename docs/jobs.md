# Parts, jobs and steps

Every field of the data files. They are the same for every car, in `cars/KEY/data/`. The examples are the first car's, `cars/mx5-mazdaspeed-2005/`. A job is only data. If a job seems to need code in `js/`, look for the way the app already has: every job uses the same one. If there is none, add it for all jobs, in a pull request of its own.

Coordinates are app units: 1 = 10 cm, `[to the car's left, up, forward]`.

Wherever a field takes `'driver'` or `'passenger'`, `'driver'` means the car's left and `'passenger'` its right. With `driver: 'right'` in `car.js` the app shows the right names for a right-hand-drive car.

## Parts: `parts.js` and `details.js`

    oilFilter: { name: 'Oil filter', number: '...', nodes: ['oil_filter'], file: 'base', specs: [['Thread', '...']], axis: [0, -1, 0] },

| Field | What |
|---|---|
| `name`, `number` | Standard part name and part number |
| `nodes` | Its objects in the 3D file. A hidden helper has `hidden: true` |
| `file` | Key in `areas.js`. Left out: `base`, which always loads |
| `area` | Only if it differs from the area of its file |
| `specs` | `[label, value]`, or `[label, value, 'check']` for what isn't confirmed on a real car yet. The app shows a small `*` |
| `manual` | Pages of the car's manual on lemon-manuals.la that its torque or number comes from, `[6219, 5072]`. Also on a step whose torque belongs to no part. For readers of the data: the app doesn't show it |
| `axis` | Points out of the head of what gets turned. Needed for `motion: { kind: 'turn' }` |
| `head` | `{ at, size }`: the visible end of a long bolt, for its arrow |
| `anchor` | Where its label sits, if not in its middle |
| `spare`, `until`, `replaces` | See [Parts that can change](#parts-that-can-change) |

Every visible part has an entry in `details.js`: `oilFilter: { does: 'Cleans the engine oil.' }`. Every object in a 3D file belongs to a part.

## Areas and 3D files: `areas.js`

The app shows the whole car in one view. An area (`bay`, `cabin`, `door`, `trunk`) only sets the light, and the camera of a step without a view of its own. Each group of parts has its own 3D file. `shell: true` marks the outer body, which "Hide body" takes off.

## Jobs: `jobs.js` and `menu.js`

| Field | What |
|---|---|
| `name`, `part`, `parts`, `view` | Title, main part, new parts to buy, camera |
| `procedures` | Names from `procedures.js`, in order. `[]` if the job is in `checks.js` |
| `files` | 3D files whose parts must stay solid. Others go see-through when they are in the way |
| `area`, `shows`, `seeThrough` | Where it is, parts of other areas to show, parts to see through |
| `related` | `[['altBelt', 'It sits right behind this belt.']]` |
| `also` | Extra work the user can tick, such as a hose that is easy to reach now |
| `sides: true` | The app asks for the side and mirrors everything. Write it once, for the car's left |
| `installs` | `'place/option'`: what is on the car when the job is done |

Each job is in exactly one group of `menu.js`. A job that has to find the cause first, or has versions: [checks.md](checks.md).

## Procedures and steps: `procedures.js`

A procedure is a block of steps with a `name`. It can have `safety` (keys of `safety.js`) and `supplies` (what gets used up). Several jobs share it by name: search before you write one. `{ proc: 'removeUnderCover', ifFitted: 'undertray' }` in a job runs it only if that is on the car.

| Field | What |
|---|---|
| `part`, `with` | The part the step is about, and parts that move with it. Light and camera go there |
| `do` | One action, in one or two short sentences |
| `tools` | Ids from `tools.js`. `[]` means by hand. Leave it out when nothing is needed, as in "Wait 5 minutes" |
| `specs` | Values for this step, written as in parts |
| `stuck` | What to try when it doesn't work |
| `removes`, `fits` | Parts that leave the car or go back on |
| `view`, `seeThrough`, `label` | Camera `{ from, at }`, parts to see through, place of the label |
| `area`, `side` | Only if they differ from the part's. `side: 'both'` for what exists once |
| `measure` | `{ from, to }` draws a measuring line |
| `motion` | How it moves: `pull` and `fit` with `out: [first, then]`: a short move off the mount, then one on which the part fades out, `turn` with `deg`, `swing` with `pivot`, `axis`, `deg`, `slide` along a hose |
| `pose` | `{ parts, pivot, axis, deg, move }` holds parts in another position until a later step poses them again. Measured from home, so `deg: 0` puts them back |

**Tools.** Name everything the step needs: extension, helper, flashlight, jack. A `?` after the id, as in `'socket14?'`, means the size isn't confirmed on a real car. Manuals rarely give socket sizes, so most have one. The app makes the list for the job from its steps.

**Torque.** Every step that tightens something has `['Torque', '28–38 ft-lb (38–51 N·m)']` or `['Torque', '23–30 in-lb (2.5–3.4 N·m)']`. No value in the manual: `'No value given. Snug, by hand'`. Never a guess. Copy the figures as printed, both units, and put the page in `manual`.

**Views follow their part.** Write `view`, `label`, `motion` and the like as coordinates, then run this. It adds `was`, the place of the part, and the view moves along when the part does:

    node scripts/follow.mjs cars/KEY

After changing a view by hand, delete its `was` and run it again. After moving or reshaping a part, look at its steps again: something else may be in the way now. A new field with coordinates goes into `FIELDS` in `js/places.js` first.

## Both sides of the car

Model the left part. The right one is the same mesh, mirrored, with `_r` after the object's name. A part that exists once has no `_r`. Data is written for the left side only.

## Parts that can change

`fitted.js` lists places where one of several parts can sit. The user picks one under "My car".

    undertray: { name: 'Undertray', now: 'None', options: { mazdaspeed: 'Mazdaspeed', regular: 'Regular Miata, trimmed' } },

| Field | Where | What |
|---|---|---|
| `spare: 'place'` or `'place/option'` | part | On the car while that is chosen |
| `until: 'place/option'` | part | On the car until that is chosen |
| `replaces: ['oldPart']` | part | Takes the old one's place, also in the steps that name it |
| `takesOff: { option: ['part'] }` | place | Comes off for good with that option. Steps on it drop out of other jobs |
| `poses: { option: [{ parts, ... }] }` | place | Stays on the car in another position, such as a seat moved forward |
| `clashes: { option: { 'place/option': 'why' } }` | place | Can't be on the car together. Write it on one of the two |

`spare: true` is a part that is only there in the steps that fit it.

**A mod has one folder**, `data/MOD/`, with everything it brings: parts, details, procedures, jobs, checks, safety, its place and its 3D file. Its `index.js` lists them and one line in `data/mods.js` adds it. Nothing else changes. Copy `data/undertray/`. `mods.js` exists only for the first car so far.

- **Its own job** starts with the car as it was: parts in `takesOff` are still on, so name them in `removes`. Parts in `poses` are in the old place, so move them with a `pose`. A step's own `pose` wins over the place's.
- **On the car today?** Then the mod is the `now` of its place and has `until: 'place/factory'`. The factory part is the option, with `spare: 'place/factory'`.
- **A trim part that gets cut or drilled** is a new part that `replaces` the uncut one, with its own joints at the same points.

## Starting the engine: `start.js`

Optional, imported in `data/car.js`. It shows step by step what happens from the key to the running engine. The first lines of `cars/mx5-mazdaspeed-2005/data/start.js` explain the format.

## Look at it

This lists the steps whose part is hidden, too small or out of the picture, and those where a part fills the picture or flies through the camera as it moves. It needs no pictures:

    APP=$PWD node scripts/see.mjs --job JOB

Fix what it lists. The pictures are for the reviewer: `node scripts/sheets.mjs FOLDER` puts the steps that look different from main on sheets of 12, with these notes in red.
