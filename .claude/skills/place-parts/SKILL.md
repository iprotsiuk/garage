---
name: place-parts
description: Build and place 3D car parts so that each one hangs on another at a named point, never at a fixed spot in space. Use it whenever you add, move, replace or check a part, hose, bolt, port or flow path in cars/ or car-src/, or start a new car.
---

# Place parts by what they hang on

A car is a graph. Parts are the nodes, and a joint is the place where one part holds another. A part never has a position of its own: it gets it from the joint it hangs on. Move the parent, and everything on it moves along.

Joint types, rules and commands: `docs/joints.md`. Where facts and shapes come from: `.claude/skills/find-sources/SKILL.md`. How good it has to look: `docs/car-models.md`.

## Order of work

1. **The scan** gives the size and the big positions. No scan? Published dimensions.
2. **What carries:** body or frame, then engine block, gearbox, axles, subframes. Only these are placed from the scan.
3. **What bolts to them**, one level at a time: head on block, manifold on head, throttle on manifold. If the scan shows a part somewhere else, correct the joint, not the part.
4. **What runs between two parts:** hoses, wires, belts. Both ends are joints. Only the bends are free.
5. **Fasteners**, each in the hole of the part it goes through.

## One part

1. Find out what holds it, in the manual's drawing: a face with bolts, a bore, a thread, a clip, a weld. Many parts have two places, such as a seat and a bracket.
2. Give each place a name and measure it from the part that carries: "3 cm above the port", not "at -11.5, 8.1, -11.5". Note the source.
3. Build the mesh from these points. The script reads them and never types the same number again.
4. Write down what hangs on what.
5. Run the check, then the move test, then look at a close-up from two sides.

| | First car | Every other car |
|---|---|---|
| The points | `anchors.json`: `on` names the joint that `at` is measured from | At the top of the build script, each one as its parent's point plus an offset: `RAIL = PORT + m.at(-.3, .3, 0)`, 3 cm to the right and 3 cm up. 1 is 10 cm, in the order left, up, forward |
| What hangs on what | The same entry: `a` carries `b`, `by` holds it | `data/joins.js`: `on`, `holds`, `ends`, `through`, `around` |
| The check | `./check_all.sh`, or a part of it: `docs/joints.md` | `node scripts/joins.mjs cars/KEY` |

## Example: a fuel injector

It is held at both ends: its nozzle sits in a hole in the head, its other end in a cup of the fuel rail. In `car-src/mx5-mazdaspeed-2005/spec/anchors.json`, shortened. This car's sources are in cm, with x to the left, y to the rear and z up:

    "head.intake.1":   { "a": "cylinder_head", "b": "intake_manifold", "on": "head.intake", "at": [0, -13.5, 0], ... }
    "head.injector.1": { "a": "cylinder_head", "b": "fuel_distributor_fittings", "type": "bore", "on": "head.intake.1", "at": [-0.1, 0, 3], "dir": [-0.682, 0, 0.731], "src": "manual 5729", ... }
    "rail.cup.1":      { "a": "fuel_distributor", "b": "fuel_distributor_fittings", "on": "head.injector.1", "at": [-2.93, 0, 3.142], ... }

- The hole is measured from the port, and the cup from the hole. Move the head, and port, injector and rail go with it.
- `car-src/mx5-mazdaspeed-2005/model/sys_vacuum_fuel.py` reads the hole with `at(...)` and `axis(...)` and builds the injector along that line, up to the rail.
- The port follows too: `car-src/mx5-mazdaspeed-2005/jobs/engine/model/ports.py` leads it from the manifold flange to the valve seats, past the camshaft, all taken from joints. The fuel that the app shows starts at the tip of the nozzle. Typed in by hand, such a path went through the valve springs.

## The move test

The checks see whether parts meet today. They can't see a position that was typed in twice, once in the joint and once in the mesh: that fits until something moves. So move the parent by 2 cm in the source (0.2 in the scripts of other cars), build again, and run the check. In other cars, put the new file in with `scripts/put-model.mjs` first (`car-src/README.md`, step 5), or the check looks at the old one.

Everything on the parent has to come along, so no new line may name the parent together with something that hangs on it. New lines between the parent and what carries it, or its neighbors, are right: you pulled it away from them. Something stayed behind? It has a number of its own, so take that out. Then move the parent back and build once more.

## Don't

- Write the joints afterwards, from the finished mesh. Then they only repeat what you typed.
- Close a gap by nudging a part until it looks right, or by making it longer. Find out which of the two parts is wrong.
- Add a joint only to quiet the check. If you don't know what holds the part, say so in the pull request.
- Redo parts that others placed by hand. Fix the ones you change.

## What the checks don't see

A part that meets the wrong place or sits back to front, a passage that runs through its neighbor, a nozzle that ends short of its port. In cars other than the first also a bolt beside its hole, and loose pieces inside one object. That's what the close-up is for.
