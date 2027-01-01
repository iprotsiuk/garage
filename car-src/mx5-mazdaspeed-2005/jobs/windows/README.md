# Slow or jerky power window
Job key `powerWindows`. Both doors, one side at a time. Tested in a copy of `garage-app/next` with the central locking and mirror data merged in: `check-data.mjs` all right, every check and every procedure drawn for both doors.

`files` line for `data/areas.js`: `door: { area: 'door', model: 'model/door.glb.txt' }`

## Version 5: the door is part of the outer body
- Skin = the car's outer surface (`exterior/model/shell.py`), edge 0.2 cm inside the panel gap `C['door']` (y 77.5 to 193.3). Same paint as the body. Place: `door_fit.py`, `y' = 77.5 + 1.072 (y - 86)`, `z' = z + 3.4 + 0.014 (y - 86)`.
- Hangs on the hinge joints at the front pillar (74.6, 76.0, -9.6 and -33.6), closes on the striker at (73, 190.9, -14.6). `interface.json` version 5, `anchors`.
- Side glass: `door_glass_shape.py` (car coordinates). One arc of radius 125 that is also its way down. A flatter arc would come through the skin when lowered. Divider bar 12 cm further back than in version 4, quarter window under the windshield pillar.
- Mirror: foot at y 125, head turned back 25 degrees, both from the owner's scan. The scan's tip is about 5 cm further in.
- If the outer body changes: `python3 model/door_skin_make.py`, `door_holes_make.py`, then `x_shell.py`, `x_trim.py`, `x_mech.py`, `x_door.py 24`, `pack_door.sh`. `door_shape.py`: FD, SLX and G_R, G_X, G_Z set divider, slot and glass.

- 10:30 UTC: front top corner stays clear of the fender and the windshield pillar, quarter window frame and divider black, gap at the top of the frame closed. Only `door.glb.txt` and `x_door.blend` changed.

**Merge all door files together, from these places:**
- Door: `door.glb.txt`, `x_door.blend`, `anchors.json` here. The window switch is still at its delivered place (9 cm forward), as before.
- Data: `with-new-door/data/windows/` and `/mirrors/`, ready for `next/data/` (made from `next/` of 08:47 UTC, window switch already shifted).
- Mirrors: `with-new-door/mirrors/`.
- Locks and wiring that were made for version 3 or 4 stand 1.9 cm too far forward: `python3 door_fit.py shift x_locks.blend anchors.json` once, then pack. Their threads do this.

Checked: `check-data.mjs` all right, every window and mirror step on the driver's door looked at, the glass runs free all the way down. Joint check on the whole car: the door shell waits for the body's pillar, `striker.screws` and `switch.seat` are the locks', `door_grease` is several films on purpose.

## Decision tree
1. **compare** both windows. Neither slow: *Windows work*. Both: 2. Only this one: 3.
2. **engine** running. Clearly faster: *Low battery voltage*. No change: 3.
3. **watch** the glass. Slow or jerky: clean the runs, then 4. Glass still, motor runs: trim and screen off, then 5. Glass still, motor silent: trim and screen off, then 6. Smooth: *Cause not found*.
4. **afterRuns**. Smooth: *Dry glass runs*. Otherwise trim and screen off, then 6.
5. **cableFirst**. Cable broken or off: *Regulator worn or damaged*. Glass loose: *Glass loose on the regulator*. Else *Cause not found*.
6. **volts** at the motor under load. Within 1.5 V of the battery: free the glass, then 9. Less: lift out the switch, then 7.
7. **supply** to the switch. Low: *Weak supply to the window switch*. Good: 8.
8. **output** of the switch. Good: *Door wiring damaged*. Low: *Window switch worn*.
9. **glassByHand**. Stiff but straight: *Dirty glass guides*. Tips or catches: 10. Easy: 11.
10. **bushing**. Worn: *Glass guide bushing worn*. Good: *Rail or rear guide out of line*.
11. **empty** rail. Slow all the way: 12. One spot: 13. Smooth: *Rail or rear guide out of line*.
12. **cable**. Frayed: *Regulator worn or damaged*. Dry grease: *Dry or dirty regulator rail*. Clean: *Window motor weak*.
13. **rail**. Bent: *Regulator worn or damaged*. Dirty: *Dry or dirty regulator rail*. Straight: *Rail or rear guide out of line*.

Every fix ends with "does it move smoothly now?". No leads to *Cause not found*, except from the battery (to 3) and the dry runs (to 6).

`undo.cleanRuns` is `testWindow`: nothing comes off, but this is how the app knows the runs were already cleaned.
`checks.js` imports `doorWindow` from `procedures.js`, which exports it by name. Keep the export when merging.

## Counts, per door
Manual: 3 glass bolts, 2 stoppers with 2 bolts, 4 regulator nuts, 3 motor nuts, 2 rear guide nuts, 1 front guide bolt, 8 trim clips, 3 tabs, 3 trim screws, 2 outer handle nuts, 4 speaker screws. Estimates: 2 bolts on each pad (tagged), 3 inner trim screws.
Joints: 163 in `anchors.json`. Every part of the door reaches `door_shell`. The window switch hangs on `dash_console` from center trim.

## Estimates
- Sheet metal depths, regulator and motor shape, fit to the body. Outlines and hole places are read off the manual's drawings.
- Socket sizes (10 and 14 mm) and the T30 bit come from owners and sellers, tagged "*".
- Voltage limits are general rules for car wiring, not Mazda figures.
- Bushing: no Mazda number found, so none is given.

## Where the job differs from the manual
- The manual disconnects the battery before the trim comes off. The checks need power, so the trim steps switch the ignition off instead, and the battery is disconnected only for the regulator and motor. To follow the manual fully, add `disconnectBattery` and `connectBattery` around the trim.
- The manual takes the regulator's cables apart completely. The motor change here keeps them on the drum.
- The manual doesn't say how to find the cause. The order of the checks is ours, based on `research.md`.
