# 2021 Keystone Hideout 175BH

The first trailer in the garage: a travel trailer with one axle, a bed in front, and bunks in the rear. There is no scan yet. It is built from published sizes, and its shapes and places were read from public photos of a 2021 and a 2022 trailer with the same floor plan. No photo is in the repo. The owner of the trailer it is made for told what theirs has: a spare tire, an electric tongue jack, a window air conditioner in the left wall, and the battery in a box next to the propane tank.

It is an early model: there are no jobs yet.

## Build it

    python3 car-src/keystone-hideout-175bh-2021/body.py OUT
    python3 car-src/keystone-hideout-175bh-2021/frame.py OUT
    python3 car-src/keystone-hideout-175bh-2021/inside.py OUT
    for n in base frame body inside; do node scripts/put-model.mjs keystone-hideout-175bh-2021 $n OUT/$n.glb; done
    APP=$PWD node scripts/inside.mjs cars/keystone-hideout-175bh-2021

`--pictures` adds pictures of it. `shapes.py` has the sizes, materials and tools that the three scripts share. The middle of the axle, on the ground, is 0, 0, 0.

## Where the values come from

| Value | Source |
|---|---|
| Length 257 in with the hitch, width 96 in. The height there is 122 in with an air conditioner on the roof, which this trailer does not have: the app shows the height of the model | [RV Guide, 2021 Hideout (Single Axle) 175BH](https://www.rvguide.com/specs/keystone/travel-trailer/2021/hideout-single-axle-/175bh.html) |
| Tires ST205/75R15D, steel wheels, electric drum brakes | the same |
| Tanks 27, 30 and 30 gal, one 20 lb propane tank, 10 ft power awning, propane water heater | the same |
| Bunks 30 x 74 in, shower 38 in, queen bed, booth dinette | the floor plan on that page |
| The furnace runs on propane and 12 V, the range hood, the lights and the battery are 12 V, the microwave and the air conditioner 120 V. Smoke alarm: test it after storage, before each trip and once a week, replace it after 10 years. Fridge: works best when level | the same Keystone manual, pages 36 to 55 |
| Two burners, the furniture and its colors, where things are outside | public photos, looked at only: [a dealer’s listing of a 2021 175BH](https://rv.campingworld.com/rv/2021-keystone-hideout-175bh-2726170p-apollo-pa) and a 2022 one |
| Which side and order the bed, the table, the bunks, the kitchen and the bathroom are in | the floor plan on that page |
| Lug nuts 110 to 120 ft-lb, in three stages, again after 10, 25 and 50 miles | Keystone RV Company Owner’s Manual 4/1/2020, pages 22 to 25. 140 to 150 ft-lb for hubs with 9/16 in studs |
| Recall of the propane regulator | NHTSA 21V-708, Keystone 21-414. What to do until it is replaced: its notice to the owners, July 2022 |

## What is an estimate

- **Where things are:** windows, doors, vents, lights, stripes and the curve of the front wall, from photos. Two photos from different corners gave the same places within about 10 cm (4 in), most of them within 3 cm.
- **How the length is split:** about 70 cm (28 in) of tongue in front of the wall, and where the axle sits.
- **The walls:** siding over a wood frame is usual for this kind of trailer, not checked.
- **The frame:** the size and place of the rails, crossmembers, outriggers and tongue rails, and the kind and place of the stabilizer jacks.
- **Axle and brakes:** leaf springs on top of the axle with four leaves, the 10 in drum, and the parts inside it. A usual layout for an axle of this weight, not checked on this trailer.
- **Five lug nuts on a 4.5 in circle, with 1/2 in studs:** usual for this wheel, marked with * in the app. The torque goes with that stud.
- **The wheel arch:** the gap between the tire and the arch or the floor box over it is smaller than it must be on a real one.
- **The tanks:** their volume is right, their shape and place are not known. The same goes for the straps, the valves, the sewer pipe and the propane pipe. The black tank is under the toilet, as usual. Which drain goes to which tank is the usual way too, not checked.
- **The roof:** where the two vents and the plumbing vents are.
- **The spare tire:** that there is one is from the owner. Its place on the rear bumper, its carrier and its size are not.
- **The air conditioner:** it sits over the seat of the dinette next to the bed. Its exact place, its size and the cover outside are estimates.
- **The inside:** the rooms and the beds follow the floor plan, and the furniture follows the photos. Heights, depths and colors are estimates, within about 10 cm (4 in) where two photos show the same thing. The place of the switches, the lights and the smoke alarm is a guess. So is what stands behind a grille or a door: the furnace and the water heater are plain boxes. The range hood is taken to be one that blows back inside through a filter, and the fridge one that runs on propane too, because of its two vents outside.
- **The tongue:** battery box, motor of the jack, plug with 7 pins, and the shape of the regulator.

## Not there yet

The solar panels, the wiring, the water pipes, the water pump, the power center, the TV, and the gas and carbon monoxide alarm. Nothing was measured on the trailer yet.
