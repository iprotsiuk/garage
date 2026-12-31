# How good a car model has to be

There are two levels. A first version may be simple: the body and the wheels are enough. The second level is a model that people recognize as their car. The example to aim for is the first car, the 2005 MX-5.

## Level 1: it can be merged

1. **Size:** length, width, height, wheelbase and tires are the published ones, within 2 %.
2. **Shape:** seen from the front, the side and the rear, the outline is that of this model, not of any car of its kind.
3. **Main parts:** the body and the wheels are there and in their place. So is everything else that is modeled.
4. **Nothing loose:** no part floats, ends in the air or sticks out through another one, also with the body hidden. `./update.py check` finds no new `join: ...` lines ([joints.md](joints.md)). Only the wheels may stand free, as long as nothing is modeled between them and the body: accept those lines with `./update.py check --accept`.
5. **Honest:** the car's README says which shapes are estimates.

## Level 2: it needs no label

Level 1, and seen from 1.5 m away:

1. **Rounded where the car is:** panels, fenders, bumpers and wheel arches are curved like the real ones. No corners from too few faces, no plain boxes.
2. **Lights:** a clear lens over a housing with its reflectors or bulbs, not a colored surface.
3. **Grille and openings:** real depth, with the bars or mesh of this trim. Badges are there.
4. **Windows:** glass that you can look through, with a frame, and seats, dash and steering wheel behind it.
5. **Wheels:** the right spokes, the right number of lug nuts, a tire with a sidewall and tread, a brake behind it.
6. **Panels:** hood, doors, trunk or tailgate, bumpers and mirrors are parts of their own, with narrow, even gaps and no holes. The bodywork has thickness where it ends, such as at a wheel arch.
7. **Materials:** paint, glass, rubber, plastic, chrome and bare metal look different.
8. **Under the body:** "Hide body" shows what the car has there: engine, frame or floor, suspension, seats. No box in place of an engine.
9. **What a job touches** looks like the real part: its shape, its fasteners and their number, what it is mounted to, and enough around it to find it on the car.

**Not there yet? You choose.** The reviewer writes on the pull request what is missing and asks whether you want to improve it now, or take the label "Early model" and improve it later. Both are fine. The label stands beside the car on the Cars screen: `early: true` in its line of `cars/index.js`. Take it out in the pull request that reaches level 2. You can also set it yourself from the start.

Something is missing on purpose, or nobody can know it yet? Say so in the pull request. A reviewer decides on the whole, not by counting points.

## Compare it with the real car

1. **Ask your user once, at the start:** "Shall I compare the model with photos of your own car, or with public photos of the same car?" Take public ones if they don't mind. Nobody has to take or share photos.
2. Look for the same model, year, body and trim: front, side, rear, both corners, and close up a light, a wheel and the engine bay.
3. Make the same pictures of the model, 12 on a sheet, in a minute:

       APP=$PWD node scripts/look.mjs /tmp/look KEY

4. Put them next to the photos, go through the lists above, and fix the biggest difference first. Repeat until what is left is small.
5. Put the sheet in the pull request, with one line on what you compared it with and what still differs: "Compared with public photos of a 2006 S2000. The rear bumper is too flat, and the engine bay is empty."

**Photos stay on your computer.** Never commit one, trace it or use it as a texture. Public photos don't go in the pull request either, because they belong to someone else. Your user may add one of their own car there if they want to, with the plate and the VIN hidden. Everyone can see it.

The reviewer makes the same sheet and compares it with public photos.
