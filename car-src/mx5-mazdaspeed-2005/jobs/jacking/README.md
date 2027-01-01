# Raise the car and set it on stands (file key `jacking`)
Job `jacking` with three versions (front, rear, whole car) and six procedures other jobs use: `raiseFront`, `lowerFront`, `raiseRear`, `lowerRear`, `raiseWholeCar`, `lowerWholeCar`. The old procedures with these names get replaced.

## Merge
**Only together with the rear body (sills) and the second front body.** Without the sills the stands hold nothing and look as if they float. Needs chassis at front y 17.7, rear y 244.2.
1. Take `raiseWholeCar`, `lowerWholeCar`, `raiseFront`, `lowerFront` out of data/procedures.js, then `python3 next-tools/merge.py APP jacking incoming/jacking`.
2. data/areas.js: `jacking: { name: 'jack and stands', area: 'bay', model: 'model/jacking.glb.txt' }` (1.06 MB).
3. Add `'jacking'` to `files` of every job that raises the car: oilChange, transFluid, timingBelt, waterPump, undertray, brakeFluid. Without it the jack and stands stay invisible.
   The job also lists `'rear_floor'`, so the sills load with it. Add that to the other six too.
4. removeAltBelt, movePsPump and others list 'Jack and jack stands' as tools and safety `stands`: unchanged.
No viewer code needed. The car stays still, the ground moves: `pose` drops the jack by 25.5 cm.

## From the manual (6375, same as 5057 and 6403)
Jack at the center of the front crossmember and the center of the differential, block the wheels, stands on both side sills front and rear. The drawing shows the seam with two notches, just behind the front wheel and just ahead of the rear wheel. 6306, 6303: never work under a lifted car that isn't on stands. 5293: level ground, supported evenly.

## Not in the manual
- "*" tags: stand rating (2 tons or more), lift height.
- Usual practice, no tag: front end first, chocks on both sides of a wheel, slotted rubber pads, push test, spirit level, boards for a low car.
- The manual doesn't give a car weight, a height or a stand type.

## Positions
In one block at the top of model/x_jacking.py: lift points, sill seam (x 70.3, z -61.0, stands at y 95 and 193.9 from rear-body/rear_if.py), wheels, ground z -74.5. After a change: x_jacking.py, export_area.py -- jacking - 48 0, `python3 gen.py poses.json procedures.js` (writes the jack poses, uses body.js), test_jacking.py (TRAY_DY=-3.8 TRAY=<second undertray blend>).

## Checked
All 53 geometry checks pass with crossmember and undertray moved by 3.8. check-data all right. Every step looked at in a copy of the app: front and rear versions with the first positions (about 2 cm off), the 32 steps of the whole car with the final ones.
Stands checked against the real sills of rear-body/ (09:47): they sit on the seam, between the notches, front and rear. Slot in the rubber widened to 1 cm for them. The 32 steps of the whole car looked at again with those sills.

## Known
With an undertray fitted, the saddle passes 2.5 cm through it while the jack rolls in under the lowered car: the model's ground clearance is a little small. The joints of jack, stands and chocks only rest on the car, so attach.py lists them as not held. That is meant.
