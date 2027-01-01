# How 3D parts join

For the first car's sources in `car-src/mx5-mazdaspeed-2005/`. How to go about it, with an example: `.claude/skills/place-parts/SKILL.md`. Parts are the nodes of a graph, joints are the links, and the checks find what floats, pokes through or hangs on nothing. The rules in "What counts as attached" hold for every car. For the others see "The other cars" below.

Run the commands in `car-src/mx5-mazdaspeed-2005/`. Units there are cm: x to the driver's side, y to the rear, z up.

## A joint

In `car-src/mx5-mazdaspeed-2005/spec/anchors.json` for the engine bay, in `car-src/mx5-mazdaspeed-2005/jobs/JOB/anchors.json` for everything else:

    "door.hinge.upper": { "a": "body", "b": "door_shell", "type": "face", "at": [x, y, z], "dir": [x, y, z], "size": 3, "src": "manual 4565", "by": ["door_hinge_bolts"] }

- `a` carries `b`. `at` is the one point both share.
- `type`: face, bore (also a ball or pin), nipple, plug (also a clip), thread, clamp, weld or rest.
- `size`: rough width of the contact. It is compared exactly only with `pads` or `"open": true`.
- `src` starts with `manual`, `photo` or `estimate`.
- `by` says what holds it: a list of fasteners, which need a joint of their own; `"itself"` for what clips, screws or presses in; `"weld"`; or `"rests"`, which only touches and never holds.
- Ids are unique in the whole car. Each joint is written once, by the job whose part is `b`. Write the left side only: `_r` parts get theirs by themselves.
- A wire has a `plug` at each connector and a `thread` at a ground. Its name starts with `wire_`.

## What counts as attached

- One part is one connected piece, and every part has a chain of joints that hold, down to the body.
- Mounted faces lie flat on each other. More than 0.15 cm into the neighbor is a fault.
- A lever, plug or pin sits in the middle of its opening, to within 0.3 cm.
- Hoses and wires hold only hoses, wires and clamps.
- Set `at`, `dir` and `size` first and build the mesh to them. Measured off the finished part, they only confirm what you built.

`kinds.json` beside each `anchors.json` names the kind of every part: `solid`, `set` (loose pieces under one name), `fastener`, `soft` (bends out of the way and holds nothing stiff), `soft set` or `clamp`. `python3 model/graph.py kinds FOLDER` writes a first guess. Read it through: a screw cover is no screw.

## Everything hangs on a part

- A script reads positions from the joints (`import anchors`, then `anchors.at('joint.id')` and `anchors.axis('joint.id')`) and never writes the same number again.
- Look in `car-src/mx5-mazdaspeed-2005/model/base.py` and `car-src/mx5-mazdaspeed-2005/model/lib.py` for screws, clamps, hoses and shapes before you make one. Import them, don't copy the file. What a second job needs goes there.
- What comes off, turns or is adjusted is its own object, down to each fastener. What never does is one object.
- No cuts in `body`, and nothing may stick through it.
- Parts that come off before others carry `o['late'] = 1, 2, ...`, the highest first. Otherwise what sits under them is baked black.
- Textures up to 2048 px, up to 8 MB and about 700,000 triangles a file.

## Change a part

| You want to | Command |
|---|---|
| See all joints of a part | `python3 model/graph.py port PART` |
| See what comes off with it | `python3 model/graph.py off PART` |
| See what moves along | `python3 model/graph.py move PART 0,2,0.5` |
| Move it with everything on it | `python3 model/move.py PART 0,2,0.5` |
| Check one new job | `./check_all.sh --no-build --add FOLDER` |
| Check a remodeled part | `./check_all.sh --no-build --with FILE.blend` |
| Check everything | `./check_all.sh` |

A better model of the same part keeps its object name, its origin and its joints. Another version that fits the same place, such as a second undertray, uses the same points with its own names. It has to end without NEW lines about your parts. Known faults are in `car-src/mx5-mazdaspeed-2005/spec/known_failures.json` and may not get worse.

## The other cars

They write what hangs on what in `data/joins.js`, and `node scripts/joins.mjs cars/KEY` compares that with the 3D files. `./update.py check` runs it and calls what it finds `join: ...`:

- `NO JOIN`: nothing says what the part hangs on. Add it to `joins.js`.
- `APART`: two parts are joined but stay more than 5 mm away from each other. One of them is in the wrong place, or the join names the wrong part.
- `FLOATS`: an object with a join that doesn't lead to the rest of the car. Often the right side of a pair, one bolt of a group, or everything on a part that is itself apart.

It only sees whether parts meet. A bolt beside its hole, a part that touches the wrong place or loose pieces inside one object need a look at a picture. Older cars have many known lines. Nobody has to redo them, but fix those of a part when you change it.

## Parts that move

`node scripts/moves.mjs cars/KEY` finds parts that run into others as they come off or go on, in every car. `./update.py check` runs it and calls what it finds `move: ...`. It starts from where the job has put the part, and lids that are open count as open.

- Only the first move of a `pull` or `fit` is looked at, because the app fades the part out on the second. Keep the first one short, 2 to 5 cm, and straight off the mount.
- What two parts touch or overlap in their place stays quiet. Only what the move adds counts: a contact somewhere new, or an overlap that gets deeper.
- The number is how far aside the part would have to be to miss the other one, in cm. Less than 0.25 is let through, and 5 means 5 or more.
- To fix one, change `out` in the step's `motion`, or take off first what is in the way. If nobody would notice, because the other part is hidden or bends, leave it on the known list.
- Hoses, wires and turns in place aren't tested.
