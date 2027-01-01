# Console lid doesn't lock (`consoleLock`, file key `conlock`)
Starts with checks; the cause on this car isn't known. Packed model 0.59 MB, 15 objects, 48 joints.

## Build
In a copy of model-src, with `interface.json` saved as `spec/conlock.json`: `./b.sh model/x_conlock.py` (runs x_conlock_lid.py and x_conlock_lock.py, then joins them), `./b.sh model/export_area.py -- conlock dash`. `model/gen.py` writes the six snippets. `model/standin_console_for_tests.py` is a plain block from early tests; don't merge it.

## Decision tree
```
1 catch   wiggle the block under the lid
          whole and tight -> 2 | moves -> LOOSE CATCH | cracked, missing -> BROKEN CATCH
2 pin     lid open, key to lock, press on the pin
          firm -> 3 | wobbles -> LOOSE LOCK | stays in, slips back -> WORN LOCK
3 shut    key back, close the lid
          level -> 4 | springs up -> BROKEN FINGER LATCH | high or crooked -> LID SITS CROOKED (advice)
4 press   press the rear of the lid down while locking
          stays locked -> CATCH OUT OF LINE | no -> 5
5 chalk   chalk on the pin tip, lock once
          edge of the pocket -> CATCH OUT OF LINE | inside -> WORN CATCH | no pocket -> CATCH WITHOUT A POCKET | no mark -> LOCK PIN TOO SHORT
```
"None of these" on checks 1 to 4 -> cause not found. A fix that doesn't help: loose or broken catch -> 2; loose or worn lock -> 3; finger latch -> 4; out of line -> 5; the rest -> cause not found.
The lock fixes take the window switch out first, because one console screw is under it. The job loads `conlock`, `dash` and `door`.
The three catch fixes include the measurements for a printed catch.

## Counts
Lid catch 2 screws, lid lock 2 screws (from below), finger latch 1 screw, cushions 2 (photos, manual 4527). Estimates, tagged "*" where shown: 9 clips between lid top and inner panel, 2 locating pins on the catch and the latch, 1 spring, hinge pin only at the rear end.

## From where
- Manual 4526 (console out), 4527 (order of parts: catch before inner panel before latch), 708 (lock). No torques given.
- Shapes and places: photos of two complete US 2001-2005 consoles. About 0.5 cm.

## Manual and photos disagree
The drawings on 4526 and 4527 show the lid hinge on the driver's side. Both photographed consoles have it on the passenger side with the finger latch on the driver's side. Modeled like the photos. Not confirmed on the car.

## Not confirmed
- **How the pin holds the block.** The model has a pocket in the block's rear face. No photo shows that face of an original part. The printable copy looks closed there, so it may not work with the key lock. It is not offered in the app.
- Inside of the lock, pin travel (1.1 cm in the model), key turn of 90 degrees.
- Place of the box in the car: one origin in `interface.json`.

## Checks run
- All parts closed, no overlaps, apart from screws in their holes and 0.0007 cm3 of latch spring against the handle when the latch is pulled.
- Lid 0 to 88 degrees: clears the lock parts, and the console if it keeps the clearance in `interface.json`. A plain wall without that clearance would hit the lid.
- Key 0 to 90: pin moves out, goes 0.8 cm into the block and holds the lid.
- `check-data.mjs`: all right, with center trim's real console and procedures. Every different screen has a picture in `pictures/`, taken with that console, before the 9 cm shift. Not tried on a phone.
