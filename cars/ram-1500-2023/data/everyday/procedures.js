// Everyday jobs: battery, jump-start, coolant, thermostat and hoses, brake fluid, wheels, lights, cabin air filter and wiper blades.
const batteryView = { from: [2.2, 15.454, 2.6], at: [5.7, 11.554, -1.2] }, holdView = { from: [1.6, 13.654, 1.6], at: [5.5, 10.054, -0.6] }, trayView = { from: [3.2, 17.254, 2.4], at: [6.9, 10.054, -0.7] }, groundView = { from: [6.4, 14.454, 7.2], at: [3.1, 8.854, 1.9] };
const reservoirView = { from: [10, 17.254, 3], at: [3.6, 12.254, -1.2] };
const wheelView = { from: [22, 7, 7], at: [9.2, 4.1, 0] }, wheelViewRear = { from: [22, 7, -28], at: [9.2, 4.1, -36.7] }, sideView = { from: [82, 15.254, -18.4], at: [8, 7.754, -18.4] };
const railView = { from: [15, 5.754, 17], at: [4.4, 4.854, 6.5] }, railViewRear = { from: [16, 5.754, -58], at: [4.4, 6.254, -44] };
const bleedFront = { from: [5.2, 2.5, -4.5], at: [8, 5, -1.2] }, bleedRear = { from: [4.7, 4, -42.2], at: [7.9, 4.05, -38.4] };
const radiatorTop = { from: [-1.6, 16.254, 2.4], at: [-3.8, 11.654, 5] }, bottleView = { from: [-6.5, 17.254, 13], at: [-4.2, 11.054, 5.5] }, radiatorLow = { from: [6.5, 3.054, 2.1], at: [4.4, 6.854, 4.6] }, sealView = { from: [5.5, 1.454, 4], at: [0, 6.654, 5.5] }, beltView = { from: [6.2, 13.254, 5.4], at: [0.9, 9.754, 2.4] };
const housingView = { from: [-3.3, 12.254, 4.4], at: [-1.4, 9.454, 2.2] }, housingBoltView = { from: [0.5, 10.854, 4.2], at: [-1.2, 9.354, 2.2] }, heaterHoseView = { from: [-5.3, 8.854, 2.9], at: [-1.4, 8.854, 2.2] };
const upperHoseView = { from: [-2.2, 16.154, 5.1], at: [0.8, 10.054, 3.3] }, hoseEndView = { from: [-1.8, 14.054, 5.1], at: [-1.8, 9.754, 2.6] }, lowerHoseView = { from: [-5.4, 11.054, 3.8], at: [-2.9, 6.754, 3.4] };
const boxView = { from: [-11.5, 18.254, 8], at: [-6.5, 11.054, 0.2] };
const grilleTop = { from: [0, 20.254, 17], at: [0, 11.254, 6.6] }, grilleView = { from: [15, 14.254, 30], at: [0, 9.254, 8] }, grilleSide = { from: [11, 9.754, 19], at: [5.4, 8.454, 7.5] }, trimView = { from: [21, 9.254, 15], at: [8.2, 8.454, 5.6] }, sideBolt = { from: [6.3, 12.254, 1.4], at: [8.6, 9.854, 4.8] }, headlightView = { from: [10.5, 16.754, 17], at: [7.4, 10.554, 6.4] };
const linerView = { from: [17, 6.754, -4.5], at: [7.8, 6.754, 0.4] }, fogView = { from: [6.6, 7.854, 1.6], at: [8.1, 6.154, 6.8] }, fogBench = { from: [5.6, 7.854, 0.4], at: [8, 6.154, 4.6] };
const tailView = { from: [15, 13.754, -57], at: [8.9, 11.454, -47.4] }, tailBack = { from: [5.7, 12.954, -48.9], at: [8.75, 11.754, -52.6] }, screwView = { from: [4.2, 13.654, -53.5], at: [8.05, 11.554, -48.1] }, stopView = { from: [3.5, 21.754, -36.5], at: [0, 18.554, -27.9] };
const gloveView = { from: [-2.6, 13.854, -17.5], at: [-4.8, 10.654, -8.2] }, filterView = { from: [-3.4, 12.054, -14], at: [-6.5, 11.054, -6] };
const jackView = { from: [15, 13.254, -7], at: [5.5, 8.854, -14] }, jackPointView = { from: [13.5, 1.654, -10.5], at: [6.2, 3.154, -1.2] };
const spareView = { from: [15, 7.254, -60], at: [1.5, 4.454, -43.5] }, crankView = { from: [2.5, 7.754, -57], at: [0, 6.454, -46] }, spareOutView = { from: [19, 12.254, -76], at: [0.5, 3.254, -52] };
const wiperView = { from: [5, 21.254, 6], at: [0, 14.754, -4.6] }, raisedView = { from: [12, 19.754, 4.5], at: [4.6, 16.454, -3.6] }, hookView = { from: [7.6, 19.154, -0.6], at: [5.4, 17.554, -3.2] };
// the driver's wiper stands up from the glass; the cover of its blade can be open or shut
const hingeOfArm = { pivot: [5.883, 14.607, -4.552], axis: [0.03, 0.502, -0.864] };
const wiperUp = { parts: ['wiperArm', 'wiperBlade', 'wiperBladeCover'], ...hingeOfArm, deg: 75 }, wiperDown = { ...wiperUp, deg: 0 };
const coverSwing = { kind: 'swing', pivot: [5.243, 18.111, -3.281], axis: [0.03, 0.502, -0.864] };
const bladeOff = [[0.08, -0.25, -0.14], [0.6, -1.95, -1.1]];

const up = [[0, 0.4, 0], [0, 2.4, 0]], down = [[0, -0.4, 0], [0, -2.2, 0]], outward = [[0.4, 0, 0], [3.4, 0, 0]], rearward = [[0, 0, -0.4], [0, 0, -2]], forward = [[0, 0, 0.5], [0, 0, 5]], grilleOut = [[0, 0, 0.3], [0, 0, 5]], boltBack = [[-0.1, 0, -0.1], [-0.6, 0, -0.63]], hoseOff = [[0, 0.3, 0], [0, 2, 0.8]];
const wheelsOfSide = ['lugNutsFront', 'wheelFront', 'tireFront', 'wheelCapFront', 'lugNutsRear', 'wheelRear', 'tireRear', 'wheelCapRear'];
const tailgateView = { from: [16, 17.254, -66], at: [2, 9.754, -49] };
const fog = ['fogLight', 'fogLightBody', 'fogLightScrews'], fogOut = { parts: fog, move: [0, 0, -2.4] }, fogHome = { parts: fog, move: [0, 0, 0] };
const lamp = ['taillight'], lampOut = { parts: lamp, move: [0, 0, -5] }, lampHome = { parts: lamp, move: [0, 0, 0] };
const inward = [[-0.15, 0, 0], [-1.6, 0, 0]];
const star = ['Order', 'In a star, crossing over each time'], snug = ['Torque', 'No value given. Snug, by hand'];
const noLift = 'Never lift under the engine, the transmission, the transfer case, the fuel tank, a driveshaft, the steering, the sill or a front suspension arm.';
const coolantMix = ['Mix', 'Half antifreeze, half distilled water'], coolantType = ['Coolant', 'OAT antifreeze that meets MS.90032'], coldLine = ['Level', 'At COLD MINIMUM with a cold engine'];
const mix = 'Never mix it with the older HOAT antifreeze. The color doesn’t tell you which one it is.';
const parked = { part: 'tireRear', do: 'Park on level ground, shift to Park, set the parking brake and turn the ignition off.', view: wheelViewRear };
const blockRear = { part: 'tireRear', do: 'Block both rear wheels in front and behind.', tools: ['chocks'], view: wheelViewRear };

// a brake caliper, bled at one wheel. The manual starts at the wheel that is farthest away
const bleed = (part, side, name, view) => [
  { part, side, do: `At the ${name} wheel, pull the cap off the bleed screw. Fit the wrench and the clear hose.`, tools: ['bleederWrench?', 'bleederHose', 'bleederBottle', 'glasses', 'gloves'], specs: [['Where', 'At the back of the caliper']], stuck: ['Pour a little new fluid into the bottle first. Keep the end of the hose under it.', 'If the screw is stuck, use penetrating oil and wait. It breaks off easily.'], view },
  { part, side, do: 'Open the screw while the helper presses the brake pedal down slowly. Close it before the pedal comes up. Repeat until the fluid is clear, without bubbles.', tools: ['bleederWrench?', 'helper'], specs: [['Order', 'Open, press, close, release']], stuck: ['Look at the reservoir after every few strokes and top it up. If it runs dry, air gets in and you start over.'], view },
  { part, side, do: 'Tighten the bleed screw, take the hose off and put the rubber cap back on.', tools: ['bleederWrench?', 'torqueFt', 'rags'], specs: [['Torque', '14 ft-lb (19 N·m)']], stuck: ['Rinse off spilled fluid with water.'], view },
];

export default {
  parkTruck: {
    name: 'Park the truck',
    steps: [{ ...parked, stuck: ['Do this before you disconnect the battery. The parking brake is electric.'] }],
  },
  // ---- 12 V battery
  swapBattery: {
    name: 'Replace the battery', safety: ['batteryGas', 'batterySpark'], supplies: ['New 12 V battery'],
    steps: [
      { part: 'battery', do: 'Compare the new battery with the old one. It must have the same size and the posts in the same places.', specs: [['Capacity', '80 Ah'], ['Cold cranking', '730 A'], ['Good before you fit it', '12.6 V']], view: batteryView },
      { part: 'batterySensor', do: 'Unplug the sensor on the negative clamp.', tools: [], stuck: ['Don’t pry on the sensor. It breaks easily.'], view: batteryView },
      { part: 'batteryClampNegative', with: ['batterySensor', 'batterySensorNut', 'batteryGroundTerminal'], do: 'Loosen the nut of the negative clamp and take the clamp off the post, together with the sensor.', tools: ['sockets', 'ratchet', 'terminalPuller'], stuck: ['If it sticks, use the puller. Don’t pry or hammer.'], view: batteryView, motion: { kind: 'pull', out: up }, removes: ['batteryClampNegative', 'batterySensor', 'batterySensorNut', 'batteryGroundTerminal'] },
      { part: 'batteryClampPositive', do: 'Open the cover of the positive clamp, loosen the nut and lift the clamp off. Tuck the cable away.', tools: ['sockets', 'ratchet', 'rags'], stuck: ['Wrap a rag around the clamp, so that it can’t touch metal.'], view: batteryView, motion: { kind: 'pull', out: up }, removes: ['batteryClampPositive'] },
      { part: 'battery', do: 'If the battery has a cover around it, take the cover off.', tools: [], stuck: ['It protects the battery from the heat of the engine. Replace it if it is torn.'], view: batteryView },
      { part: 'batteryHoldDownBolt', with: ['batteryHoldDown'], do: 'Remove the bolt at the foot of the battery and take the hold-down out.', tools: ['sockets', 'ratchet', 'extension'], specs: [['Where', 'On the side toward the engine']], stuck: ['Hold the bolt as it comes free, so that it doesn’t fall down.'], view: holdView, motion: { kind: 'pull', out: [[0, 0.29, 0.09], [0, 2.4, 0]] }, removes: ['batteryHoldDownBolt', 'batteryHoldDown'] },
      { part: 'battery', do: 'Lift the battery straight up and out. Keep it level.', tools: ['workGloves'], stuck: ['It is heavy. Hold it at both ends, close to your body.'], view: batteryView, motion: { kind: 'pull', out: up }, removes: ['battery'] },
      { part: 'batteryTray', do: 'Look at the tray and wipe it clean.', tools: ['flashlight', 'rags', 'gloves'], stuck: ['White or green powder is leaked acid or corrosion. Wash it off with baking soda and water, then rinse and dry.', 'If the tray is cracked, replace it.'], view: trayView },
      { part: 'battery', do: 'Set the new battery in the tray, with its posts where the old ones were.', tools: ['workGloves'], view: batteryView, motion: { kind: 'fit', out: up }, fits: ['battery'] },
      { part: 'batteryHoldDownBolt', with: ['batteryHoldDown'], do: 'Hook the hold-down over the foot of the battery and tighten its bolt.', tools: ['sockets', 'extension', 'torqueIn'], specs: [['Torque', '44 in-lb (5 N·m)']], stuck: ['The battery must not move when you push it. If it does, the hold-down isn’t hooked in.'], view: holdView, motion: { kind: 'fit', out: [[0, 0.29, 0.09], [0, 2.4, 0]] }, fits: ['batteryHoldDownBolt', 'batteryHoldDown'] },
      { part: 'battery', do: 'Put the cover back around the battery, if there was one.', tools: [], view: batteryView },
      { part: 'batteryClampPositive', do: 'Brush the positive clamp clean, push it all the way down on its post and tighten the nut. Close the cover.', tools: ['terminalBrush', 'sockets', 'torqueIn'], specs: [['Torque', '62 in-lb (7 N·m)'], ['Order', 'Positive first, negative last']], view: batteryView, motion: { kind: 'fit', out: up }, fits: ['batteryClampPositive'] },
      { part: 'batteryClampNegative', with: ['batterySensor', 'batterySensorNut', 'batteryGroundTerminal'], do: 'Brush the inside of the negative clamp clean, push it all the way down on the negative post and tighten its nut.', tools: ['terminalBrush', 'sockets', 'torqueIn'], specs: [['Torque', '44 in-lb (5 N·m)', 'check']], stuck: ['Hold the sensor still while you tighten. It must not turn against the battery.'], view: batteryView, motion: { kind: 'fit', out: up }, fits: ['batteryClampNegative', 'batterySensor', 'batterySensorNut', 'batteryGroundTerminal'] },
    ],
  },
  tryBattery: {
    name: 'Plug the sensor in and start the engine',
    steps: [
      { part: 'batterySensor', do: 'Plug the sensor back in.', tools: [], stuck: ['Without the plug the truck can’t measure the charge of the battery.'], view: batteryView },
      { part: 'battery', do: 'Start the engine. No battery warning may stay on.', stuck: ['If nothing happens, look at both clamps again.', 'Set the clock and the windows again if they need it.'], view: batteryView },
      { part: 'battery', do: 'Take the old battery to a parts store or recycling point.' },
    ],
  },
  // ---- jump-start
  jumpCablesOn: {
    name: 'Connect the cables and start', safety: ['jumpLimits', 'batteryGas', 'batterySpark', 'outside'],
    steps: [
      { part: 'battery', do: 'Park the other vehicle close enough for the cables, but without touching the truck. Turn both off, shift to Park and set both parking brakes.', specs: [['Other battery or booster', '12 V']], stuck: ['Turn off the lights, the heater and everything else that uses power.'], view: batteryView },
      { part: 'battery', do: 'Look at the battery, its clamps and its cables.', tools: ['flashlight', 'glasses'], specs: [['Don’t jump-start', 'If it is frozen, cracked or leaking']], stuck: ['A loose or dirty clamp can be the whole problem. Clean it and try again first.', 'If the battery has a round window on top that is bright or clear, replace the battery.'], view: batteryView },
      { part: 'battery', do: 'Clamp one red end of the cables to the positive post of the other battery.', tools: ['jumperCables'], specs: [['Clamp', '1 of 4, red']], stuck: ['The free clamps must not touch each other or any metal.'], view: batteryView },
      { part: 'batteryClampPositive', do: 'Lift the cover of the truck’s positive post and clamp the other red end to it.', tools: ['jumperCables'], specs: [['Clamp', '2 of 4, red']], view: batteryView },
      { part: 'battery', do: 'Clamp one black end to the negative post of the other battery.', tools: ['jumperCables'], specs: [['Clamp', '3 of 4, black']], view: batteryView },
      { part: 'vacuumPumpBracket', do: 'Clamp the last black end to bare, unpainted metal on the engine, such as this bracket or a large bolt.', tools: ['jumperCables'], specs: [['Clamp', '4 of 4, black'], ['Where', 'Away from the battery and the fuel injection']], stuck: ['Never clamp it to the negative post of the dead battery. The spark can make the battery explode.', 'Keep it clear of the belts and of the 48 V cable.'], view: groundView },
      { part: 'battery', do: 'Start the other vehicle and let it idle for a few minutes.', stuck: ['Keep the cables away from belts and fans.'], view: batteryView },
      { part: 'battery', do: 'Start the truck.', specs: [['Crank', '15 seconds at most'], ['Before the next try', 'Let the starter cool for 15 minutes']], stuck: ['If it only clicks, move the clamps a little so that they bite, and wait a few more minutes.', 'Pushing or towing the truck doesn’t start it.', 'If it cranks well but doesn’t start, the battery isn’t the problem.'], view: batteryView },
    ],
  },
  jumpCablesOff: {
    name: 'Take the cables off', safety: ['running', 'batterySpark'],
    steps: [
      { part: 'vacuumPumpBracket', do: 'Leave the engine running. Take the black clamp off the engine.', tools: [], specs: [['Order', 'The reverse of putting them on']], stuck: ['The free clamps must not touch each other or any metal.'], view: groundView },
      { part: 'battery', do: 'Take the black clamp off the other battery.', tools: [], view: batteryView },
      { part: 'battery', do: 'Take the red clamp off the other battery.', tools: [], view: batteryView },
      { part: 'batteryClampPositive', do: 'Take the red clamp off the truck and close the cover of the post.', tools: [], view: batteryView },
      { part: 'battery', do: 'Charge the battery with a charger, or have it tested. Measure it with the engine off.', tools: ['charger', 'multimeter'], specs: [['Full', '12.8 V or more'], ['Three quarters', '12.4 V'], ['Half', '12.2 V'], ['Empty', '11.7 V or less']], stuck: ['If it doesn’t hold its charge, replace it.'], view: batteryView },
    ],
  },
  // ---- coolant
  drainCoolant: {
    name: 'Drain the coolant', safety: ['cold', 'coolantPoison', 'wheels', 'stands'],
    steps: [
      { part: 'accessoryBelt', do: 'Let the engine cool completely. Then open the hood and cover the belts with towels.', tools: ['towel'], stuck: ['That takes several hours after a drive.', 'Coolant on a belt makes it slip and squeal. If some gets on it, rinse the belt and the pulleys with plain water.'], view: beltView },
      blockRear,
      { part: 'frame', do: 'Lift the front by the frame and put a stand under the front end of each frame rail.', tools: ['truckJack', 'truckStands'], stuck: [noLift, 'Push against the truck. It must not move.'], view: railView },
      { part: 'radiatorLowerSeal', with: ['radiatorLowerSealPins'], do: 'Take off the shield below the left end of the radiator, if one covers the drain.', tools: ['trimTool', 'sockets', 'ratchet'], stuck: ['Pull the center of a push pin out first, then the whole pin.'], view: sealView, motion: { kind: 'pull', out: down }, removes: ['radiatorLowerSeal', 'radiatorLowerSealPins'] },
      { part: 'radiator', do: 'Put the pan under the lower left corner of the radiator. Turn the drain counterclockwise by hand until it stops.', tools: ['coolantPan', 'gloves', 'glasses'], specs: [['Drain', 'Lower left corner'], ['Whole system', '18.3 qt (17.3 L)']], stuck: ['Don’t use pliers. The drain is plastic.', 'Not all of it comes out here. Some stays in the engine and the heater.'], view: radiatorLow, seeThrough: ['radiatorSupport', 'coolingFan'] },
      { part: 'radiatorCap', do: 'When it runs, take the radiator cap off, so that air can get in.', tools: [], stuck: ['Never open the cap on a warm engine.'], view: radiatorTop, motion: { kind: 'turn', deg: 110, lift: 0.1 }, removes: ['radiatorCap'] },
      { part: 'radiator', do: 'When it stops running, close the drain by hand.', tools: [], specs: [['Tighten', 'By hand only']], view: radiatorLow, seeThrough: ['radiatorSupport', 'coolingFan'] },
      { part: 'radiator', do: 'Measure how much came out and write it down. Look at it.', tools: ['measuringJug', 'coolantTester'], specs: [['Good', 'Clean and clear'], ['Freeze point', '−25 to −50°F (−31 to −45°C)']], stuck: ['If it is clean, the freeze point is right and it isn’t due yet, you can pour it back in.', 'Rust, oil or sludge in it means that something is wrong. Find the cause first.'], view: radiatorLow, seeThrough: ['radiatorSupport', 'coolingFan'] },
      { part: 'radiatorLowerSeal', with: ['radiatorLowerSealPins'], do: 'Put the shield back on.', tools: [], view: sealView, motion: { kind: 'fit', out: down }, fits: ['radiatorLowerSeal', 'radiatorLowerSealPins'] },
      { part: 'frame', do: 'Lift the truck off the stands, take them away and lower it to the ground.', tools: ['truckJack'], view: railView },
    ],
  },
  fillCoolant: {
    name: 'Fill in the new coolant', safety: ['coolantPoison', 'running', 'outside'], supplies: ['OAT antifreeze that meets MS.90032', 'Distilled water'],
    steps: [
      { part: 'radiator', do: 'With the cap off, pour the coolant slowly into the radiator until it stays full.', tools: ['funnel', 'gloves', 'glasses'], specs: [['Whole system', '18.3 qt (17.3 L)'], coolantType, coolantMix], stuck: ['It takes as much as came out.', 'Half and half protects to −35°F (−37°C).', 'Don’t use well water. It leaves deposits.', mix, 'Wait when bubbles rise, then go on.'], view: radiatorTop },
      { part: 'radiatorCap', do: 'Put the radiator cap on and turn it until it stops.', tools: [], stuck: ['If its rubber seal is cracked, replace the cap.'], view: radiatorTop, motion: { kind: 'turn', deg: -110, lift: 0.1, fit: true }, fits: ['radiatorCap'] },
      { part: 'coolantBottle', do: 'Fill the coolant bottle to the line.', tools: ['funnel'], specs: [coldLine], view: bottleView },
      { part: 'accessoryBelt', do: 'Take the towels away. Rinse the belts with plain water if coolant got on them.', tools: ['rags'], view: beltView },
      { part: 'radiatorHoseUpper', do: 'Set the heater to hot and run the engine until the upper radiator hose is hot.', tools: ['flashlight'], stuck: ['Look for drips at the hoses and the drain.', 'Watch the temperature gauge. Stop the engine at once if it goes above normal.'], view: upperHoseView },
      { part: 'coolantBottle', do: 'Stop the engine and let it cool completely. Then top the bottle up to the line.', tools: ['funnel'], specs: [coldLine], stuck: ['The radiator draws coolant out of the bottle as it cools.', 'Warm it up and let it cool again until the level no longer drops.'], view: bottleView },
      { do: 'Take the old coolant to a recycling point, in a closed container with a label.', stuck: ['It tastes sweet and kills pets. Don’t pour it on the ground.'] },
    ],
  },
  // ---- thermostat and hoses
  swapThermostat: {
    name: 'Replace the thermostat', safety: ['cold', 'coolantPoison'], supplies: ['New thermostat with its seal'],
    steps: [
      { part: 'radiatorHoseUpper', do: 'Slide the clamp back and pull the upper radiator hose off the thermostat housing.', tools: ['clampPliers', 'rags', 'glasses'], stuck: ['Twist the hose to free it. Don’t pry against the housing.', 'Some coolant still runs out.'], view: hoseEndView, motion: { kind: 'pull', out: hoseOff }, removes: ['radiatorHoseUpper'] },
      { part: 'transmissionHeaterHoses', do: 'Slide the clamp back and pull the hose of the transmission heater off the thermostat housing.', tools: ['clampPliers', 'rags'], view: heaterHoseView },
      { part: 'thermostatHousingBolts', do: 'Remove the bolts of the thermostat housing.', tools: ['sockets', 'ratchet', 'extension'], specs: [['Bolts', '2']], view: housingBoltView, motion: { kind: 'pull', out: [[-0.35, 0.22, 0.08], [-1.6, 1, 0.35]] }, removes: ['thermostatHousingBolts'] },
      { part: 'thermostatHousing', do: 'Take the housing off and lift the thermostat out.', tools: [], stuck: ['Look at how the old thermostat sits before you take it out.'], view: housingView, motion: { kind: 'pull', out: [[-0.35, 0.22, 0.08], [-1.8, 1.2, 0.4]] }, removes: ['thermostatHousing'] },
      { part: 'waterPump', do: 'Wipe the seat of the thermostat clean.', tools: ['rags', 'flashlight'], stuck: ['Don’t scratch the metal. Let nothing fall into the opening.'], view: housingView },
      { part: 'thermostatHousing', do: 'Press the seal into its groove. Set the new thermostat in and put the housing over it.', tools: [], specs: [['Thermostat', 'Spring side in, bleed valve at the top'], ['Starts to open', '190°F (88°C)'], ['Fully open', '212°F (100°C)']], stuck: ['You can use the old seal again if it isn’t damaged.', 'With the bleed valve in the wrong place, air stays trapped in the engine.'], view: housingView, motion: { kind: 'fit', out: [[-0.35, 0.22, 0.08], [-1.8, 1.2, 0.4]] }, fits: ['thermostatHousing'] },
      { part: 'thermostatHousingBolts', do: 'Start both bolts by hand, then tighten them evenly.', tools: ['sockets', 'extension', 'torqueFt'], specs: [['Torque', '21 ft-lb (28 N·m)']], view: housingBoltView, motion: { kind: 'fit', out: [[-0.35, 0.22, 0.08], [-1.6, 1, 0.35]] }, fits: ['thermostatHousingBolts'] },
      { part: 'transmissionHeaterHoses', do: 'Push the hose of the transmission heater back on and set its clamp where it was.', tools: ['clampPliers'], view: heaterHoseView },
      { part: 'radiatorHoseUpper', do: 'Push the upper radiator hose all the way on and set its clamp where it was.', tools: ['clampPliers'], stuck: ['The clamp must sit behind the bead of the housing.'], view: hoseEndView, motion: { kind: 'fit', out: hoseOff }, fits: ['radiatorHoseUpper'] },
    ],
  },
  radiatorHosesOff: {
    name: 'Take both radiator hoses off', safety: ['cold', 'coolantPoison'],
    steps: [
      { part: 'closeoutPanel', do: 'Pull the push pins and take off the panel over the radiator.', tools: ['trimTool'], view: { from: [0, 20.254, 17], at: [0, 11.254, 6.6] }, motion: { kind: 'pull', out: up }, removes: ['closeoutPanel'] },
      { part: 'radiatorHoseUpper', do: 'Slide both clamps back and pull the upper hose off the radiator and the thermostat housing.', tools: ['clampPliers', 'rags', 'glasses'], stuck: ['Twist the hose to free it. If it stays stuck, cut it lengthwise at the end. Don’t pry: the neck of the radiator is plastic.'], view: upperHoseView, motion: { kind: 'pull', out: hoseOff }, removes: ['radiatorHoseUpper'] },
      { part: 'airIntakeTube', with: ['airIntakeClamps'], do: 'Unplug the air temperature sensor and pull the small hose off the intake tube. Loosen both clamps and take the tube off.', tools: ['sockets', 'ratchet'], stuck: ['Lay a clean rag over the throttle body, so that nothing falls in.'], view: { from: [-6, 19.254, 9], at: [-2.4, 12.054, 0.7] }, motion: { kind: 'pull', out: [[0, 0.26, 0.15], [0, 2.4, 0.6]] }, removes: ['airIntakeTube', 'airIntakeClamps'] },
      { part: 'airBox', with: ['airBoxLid', 'airBoxLidBolts', 'airFilter'], do: 'Pull the air box straight up, out of its rubber mounts.', tools: [], stuck: ['It makes room for the lower hose.'], view: boxView, motion: { kind: 'pull', out: [[-0.11, 0.26, -0.11], [-0.4, 2.4, -0.4]] }, removes: ['airBox', 'airBoxLid', 'airBoxLidBolts', 'airFilter'] },
      { part: 'radiatorHoseLower', do: 'Slide the clamps back and pull the lower hose off the radiator and the water pump.', tools: ['clampPliers', 'coolantPan', 'rags', 'glasses'], stuck: ['More coolant runs out here. Keep the pan under it.', 'Two smaller hoses join this one. Mark them and take them off too.'], view: lowerHoseView, motion: { kind: 'pull', out: [[-0.2, 0.2, 0.2], [-1.4, 1.6, 0.6]] }, removes: ['radiatorHoseLower'] },
    ],
  },
  radiatorHosesOn: {
    name: 'Fit the new hoses', supplies: ['Upper and lower radiator hose', 'Hose clamps, if the old ones are weak or rusty'],
    steps: [
      { part: 'thermostatHousing', do: 'Wipe the necks at the radiator, the thermostat housing and the water pump clean.', tools: ['rags'], view: housingView },
      { part: 'radiatorHoseLower', do: 'Push the lower hose all the way on at both ends, connect the two smaller hoses and set the clamps.', tools: ['clampPliers'], stuck: ['A little water makes the hose slide. Don’t use oil or grease.', 'The hose must not twist or rub against a belt.'], view: lowerHoseView, motion: { kind: 'fit', out: [[-0.2, 0.2, 0.2], [-1.4, 1.6, 0.6]] }, fits: ['radiatorHoseLower'] },
      { part: 'airBox', with: ['airBoxLid', 'airBoxLidBolts', 'airFilter'], do: 'Set the air box on its rubber mounts, line it up with the inlet duct and push it down.', tools: [], view: boxView, motion: { kind: 'fit', out: [[-0.11, 0.26, -0.11], [-0.4, 2.4, -0.4]] }, fits: ['airBox', 'airBoxLid', 'airBoxLidBolts', 'airFilter'] },
      { part: 'airIntakeTube', with: ['airIntakeClamps'], do: 'Take the rag away. Push the intake tube on at both ends and tighten its clamps.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '35 in-lb (4 N·m)']], stuck: ['A loose tube lets dust into the engine.'], view: { from: [-6, 19.254, 9], at: [-2.4, 12.054, 0.7] }, motion: { kind: 'fit', out: [[0, 0.26, 0.15], [0, 2.4, 0.6]] }, fits: ['airIntakeTube', 'airIntakeClamps'] },
      { part: 'airIntakeTube', do: 'Connect the small hose and plug the air temperature sensor in.', tools: [], view: { from: [-6, 19.254, 9], at: [-2.4, 12.054, 0.7] } },
      { part: 'radiatorHoseUpper', do: 'Push the upper hose all the way on at both ends and set the clamps behind the beads.', tools: ['clampPliers'], view: upperHoseView, motion: { kind: 'fit', out: hoseOff }, fits: ['radiatorHoseUpper'] },
      { part: 'closeoutPanel', do: 'Lay the panel over the radiator and press the push pins in.', tools: [], view: { from: [0, 20.254, 17], at: [0, 11.254, 6.6] }, motion: { kind: 'fit', out: up }, fits: ['closeoutPanel'] },
    ],
  },
  // ---- all four wheels off the ground
  raiseAll: {
    name: 'Raise the truck and take the wheels off', safety: ['stands', 'wheels'],
    steps: [
      parked, blockRear,
      { part: 'lugNutsFront', with: ['lugNutsRear'], do: 'Loosen the lug nuts of all four wheels half a turn. Leave them on.', tools: ['lugSocket', 'halfBar'], specs: [['Nuts', '6 on each wheel']], area: 'car', view: sideView },
      { part: 'frame', do: 'Lift the front by the frame and put a stand under the front end of each frame rail.', tools: ['truckJack', 'fourStands'], stuck: ['Always lift the front first. With the rear up, neither the blocks nor the parking brake hold the truck.', noLift], view: railView },
      { part: 'frame', do: 'Lift the rear by the frame and put a stand under the rear end of each frame rail.', tools: ['truckJack', 'fourStands'], stuck: ['Push against the truck. It must not move.'], view: railViewRear },
      { part: 'wheelFront', side: 'driver', with: wheelsOfSide.filter(p => p !== 'wheelFront'), do: 'Take both wheels off on the driver’s side. Write on each tire where it was.', tools: ['lugSocket', 'ratchet', 'chalk'], stuck: ['If a wheel sticks to the hub, tap the tire from behind with a rubber mallet.'], area: 'car', view: sideView, motion: { kind: 'pull', out: outward }, removes: wheelsOfSide },
      { part: 'wheelFront', side: 'passenger', with: wheelsOfSide.filter(p => p !== 'wheelFront'), do: 'Do the same on the passenger’s side.', tools: ['lugSocket', 'ratchet', 'chalk'], area: 'car', view: sideView, motion: { kind: 'pull', out: outward }, removes: wheelsOfSide },
    ],
  },
  lookAtTires: {
    name: 'Look at the tires',
    steps: [
      { part: 'tireFront', do: 'Look at the tread and the sides of all four tires.', tools: ['flashlight', 'treadGauge'], specs: [['Replace at', '1/16 in (1.6 mm) of tread or less']], stuck: ['Nails, cuts and bulges: have the tire looked at. A bulge in the side means a new tire.', 'If one edge is worn more than the rest, have the wheel alignment checked.'], view: wheelView },
    ],
  },
  rotateTires: {
    name: 'Swap the tires',
    steps: [
      { part: 'tireFront', with: ['wheelFront', 'wheelCapFront'], do: 'Roll each rear tire straight forward to the front hub on its own side.', tools: [], specs: [['Left rear', 'To left front'], ['Right rear', 'To right front']], stuck: ['Tires with an arrow on the side turn one way only. They stay on their side.'], area: 'car', view: sideView, motion: { kind: 'fit', out: [[3.4, 0, 0], [3.4, 0, -36.7]] }, fits: ['tireFront', 'wheelFront', 'wheelCapFront'] },
      { part: 'tireRear', with: ['wheelRear', 'wheelCapRear'], do: 'Roll each front tire across to the rear hub on the other side.', tools: [], specs: [['Left front', 'To right rear'], ['Right front', 'To left rear']], area: 'car', view: sideView, motion: { kind: 'fit', out: [[3.4, 0, 0], [-20.8, 0, 36.7]] }, fits: ['tireRear', 'wheelRear', 'wheelCapRear'] },
    ],
  },
  lowerAll: {
    name: 'Fit the wheels and lower the truck', safety: ['stands'],
    steps: [
      { part: 'wheelFront', side: 'driver', with: wheelsOfSide.filter(p => p !== 'wheelFront'), do: 'Clean the faces of the hubs on the driver’s side and put the wheels on. Screw all nuts on by hand, then snug them.', tools: ['wireBrush', 'lugSocket', 'ratchet'], specs: [star], stuck: ['Rust or dirt between the wheel and the hub lets the nuts come loose.'], area: 'car', view: sideView, motion: { kind: 'fit', out: outward }, fits: wheelsOfSide },
      { part: 'wheelFront', side: 'passenger', with: wheelsOfSide.filter(p => p !== 'wheelFront'), do: 'Do the same on the passenger’s side.', tools: ['wireBrush', 'lugSocket', 'ratchet'], specs: [star], area: 'car', view: sideView, motion: { kind: 'fit', out: outward }, fits: wheelsOfSide },
      { part: 'frame', do: 'Lift the rear off its stands, take them away and lower it to the ground.', tools: ['truckJack'], stuck: ['Always lower the rear first, so that the parking brake holds again.'], view: railViewRear },
      blockRear,
      { part: 'frame', do: 'Lift the front off its stands, take them away and lower it to the ground.', tools: ['truckJack'], view: railView },
      { part: 'lugNutsFront', with: ['lugNutsRear'], do: 'Tighten the lug nuts of all four wheels.', tools: ['lugSocket', 'torqueFt'], specs: [['Torque', '130 ft-lb (176 N·m)'], star], stuck: ['Check them again after about 25 miles.'], area: 'car', view: sideView },
    ],
  },
  setTirePressure: {
    name: 'Set the tire pressure',
    steps: [
      { part: 'tireFront', do: 'Set the pressure of each tire to the value on the label in the driver’s door opening.', tools: ['tireGauge'], specs: [['Measure', 'Cold, after 3 hours without driving']], stuck: ['Front and rear can differ. Each tire now needs the value of its new place.'], view: wheelView },
      { do: 'Take the blocks away and drive for about 20 minutes. The truck finds out by itself where each tire sensor is now.', specs: [['Speed', 'Over 15 mph (24 km/h)']], stuck: ['If the tire warning stays on, measure the pressure again.'] },
    ],
  },
  // ---- brake fluid
  bleedBrakes: {
    name: 'Replace the brake fluid', safety: ['brakeFluidSkin', 'pumpFirst'], supplies: ['DOT 3 brake fluid, in sealed bottles'],
    steps: [
      { part: 'brakeReservoirCap', do: 'Clean the cap and the area around it. Then take the cap off.', tools: ['rags'], stuck: ['Dirt in the fluid can ruin the ABS unit.'], view: reservoirView, motion: { kind: 'turn', deg: 110, lift: 0.5 }, removes: ['brakeReservoirCap'] },
      { part: 'brakeReservoir', do: 'Draw most of the old fluid out of the reservoir. Fill it to MAX with new fluid.', tools: ['syringe', 'rags', 'gloves', 'glasses'], specs: [['Fluid', 'DOT 3 from a sealed bottle'], ['If you can’t get it', 'DOT 4']], stuck: ['Don’t empty it completely. Air must not get into the outlets.', 'Don’t press the brake pedal while the level is low.'], view: reservoirView },
      ...bleed('rearCaliper', 'passenger', 'right rear', bleedRear), ...bleed('rearCaliper', 'driver', 'left rear', bleedRear),
      ...bleed('frontCaliper', 'passenger', 'right front', bleedFront), ...bleed('frontCaliper', 'driver', 'left front', bleedFront),
      { part: 'brakeReservoir', do: 'Fill the reservoir to MAX.', tools: ['funnel', 'rags'], specs: [['Fluid', 'DOT 3 from a sealed bottle']], stuck: ['Never pour old fluid back in.'], view: reservoirView },
      { part: 'brakeReservoirCap', do: 'Put the cap back on.', tools: [], view: reservoirView, motion: { kind: 'turn', deg: -110, lift: 0.5, fit: true }, fits: ['brakeReservoirCap'] },
      { part: 'brakeBooster', do: 'Press the brake pedal and hold it for a minute. It must stay firm and high.', tools: ['helper', 'flashlight'], specs: [['Bleed screws', 'All four dry']], stuck: ['If it feels soft, there is still air in the brakes. Go around once more in the same order.', 'If it stays soft, a shop has to bleed the ABS unit with a scan tool.'], view: reservoirView },
    ],
  },
  // ---- flat tire
  secureForFlat: {
    name: 'Make the truck safe', safety: ['wheels'],
    steps: [
      { part: 'tireRear', do: 'Stop on firm, level ground away from traffic. Turn on the hazard flashers, shift to Park, set the parking brake and turn the ignition off.', stuck: ['Nobody stays in the truck while it is up.', 'If the ground is soft or steep, or traffic is close, call for help.'], view: wheelViewRear },
      { part: 'frontSeatSideCover', side: 'passenger', do: 'Pull the front of the plastic cover at the front passenger seat toward you and slide it forward. Turn the wing bolt counterclockwise and slide the jack and the tools out.', tools: [], specs: [['Jack and tools', 'Under the front passenger seat']], stuck: ['Take the tools and the spare out before you raise the truck.'], view: jackView },
      { part: 'frontLowerArm', do: 'With the truck’s own jack, lift only at these points. Never reach under the truck.', tools: [], specs: [['Front', 'Rear of the lower control arm'], ['Rear', 'JACK LIFTING POINT on the axle']], stuck: ['The steps below use a floor jack and stands.'], view: jackPointView },
    ],
  },
  blockFront: {
    name: 'Block the front wheels', safety: ['wheels'],
    steps: [{ part: 'tireFront', do: 'Block both front wheels in front and behind.', tools: ['chocks'], view: wheelView }],
  },
  lowerSpare: {
    name: 'Get the spare tire',
    steps: [
      { part: 'spareTireCrankTube', with: ['spareTireWinch'], do: 'Slide the cover of the winch hole up. Put the crank through the hole between the tailgate and the bumper and push it into the winch.', tools: ['winchCrank'], stuck: ['The crank is with the jack, under the front passenger seat.'], view: crankView, seeThrough: ['trailerHitch', 'frame'] },
      { part: 'spareTire', with: ['spareWheel', 'spareTireWinchCable'], do: 'Turn the crank counterclockwise until the spare lies on the ground and the cable is slack.', tools: ['winchCrank'], stuck: ['If the winch turns but the tire doesn’t come down, the cable is stuck. Never crawl under the tire to free it.'], view: spareView, pose: { parts: ['spareTire', 'spareWheel', 'spareTireWinchCable'], move: [0, -2.34, 0] } },
      { part: 'spareTire', with: ['spareWheel'], do: 'Pull the spare out. Lift it with one hand, tilt the retainer at the end of the cable and pull it through the middle of the wheel.', tools: ['workGloves'], view: spareOutView, pose: [{ parts: ['spareTire', 'spareWheel'], move: [0, -2.34, -13] }, { parts: ['spareTireWinchCable'], move: [0, 0, 0] }] },
      { part: 'spareTire', with: ['spareWheel'], do: 'Check the pressure of the spare before you fit it.', tools: ['tireGauge'], specs: [['Pressure', 'Label in the driver’s door opening']], stuck: ['A spare that nobody has looked at for years is often low.'], view: { from: [9, 9.254, -67], at: [0, 1.654, -57] }, removes: ['spareTire', 'spareWheel'] },
    ],
  },
  stowFlat: {
    name: 'Put the flat tire away', safety: ['onItsWheels'],
    steps: [
      { part: 'spareTireWinchCable', with: ['spareTireWinch', 'spareTire', 'spareWheel'], do: 'Tilt the retainer, put it through the middle of the flat wheel and wind it up until it sits tight under the box.', tools: ['winchCrank'], stuck: ['If the wheel doesn’t fit there, put it in the box, tie it down and wind the empty cable up all the way.'], view: spareView, pose: { parts: ['spareTire', 'spareWheel'], move: [0, 0, 0] }, fits: ['spareTire', 'spareWheel'] },
      { part: 'spareTire', do: 'Push against the tire. It must not move.', tools: [], stuck: ['A loose tire can fall onto the road.'], view: spareView },
      { do: 'Have the flat tire repaired or replaced.', specs: [['Can be repaired', 'Only a hole in the tread'], ['Can’t be repaired', 'Damage in the side or the shoulder']] },
    ],
  },
  // ---- front splash shield and the lights behind it
  splashShieldOff: {
    name: 'Take the front splash shield out', safety: ['stands'],
    steps: [
      { part: 'splashShieldFront', do: 'At the rear lower edge, take out the push pin, and the screws if there are any. Remove the small flap.', tools: ['trimTool', 'sockets', 'ratchet'], view: linerView },
      { part: 'splashShieldFront', do: 'Remove the ten screws and the push pins around the edge.', tools: ['sockets', 'ratchet', 'trimTool'], specs: [['Screws', '10']], stuck: ['Pull the center of a push pin out first, then the whole pin.', 'Spray rusty screws with penetrating oil and wait.'], view: linerView },
      { part: 'splashShieldFront', do: 'Take out the last push pin and screws, then pull the splash shield out of the wheel opening.', tools: ['sockets', 'ratchet', 'trimTool'], stuck: ['Bend it a little to get it past the hub.', 'If it still holds, a fastener is left. Don’t tear it.'], view: linerView, motion: { kind: 'pull', out: outward }, removes: ['splashShieldFront'] },
    ],
  },
  splashShieldOn: {
    name: 'Fit the front splash shield',
    steps: [
      { part: 'splashShieldFront', do: 'Put the splash shield into the wheel opening. Its edge goes behind the lip of the fender.', tools: [], view: linerView, motion: { kind: 'fit', out: outward }, fits: ['splashShieldFront'] },
      { part: 'splashShieldFront', do: 'Start all screws by hand and press the push pins in. Then tighten the screws and put the small flap back on.', tools: ['sockets', 'ratchet'], specs: [snug], stuck: ['Turn the wheel from side to side after it is back on. The tire must not touch the shield.'], view: linerView },
    ],
  },
  // ---- headlight: the grille comes off first
  frontTrimOff: {
    name: 'Free the trim around the grille',
    steps: [
      { part: 'closeoutPanel', do: 'Open the hood. Pull the 12 push pins and take off the panel over the radiator.', tools: ['trimTool'], specs: [['Push pins', '12']], view: grilleTop, motion: { kind: 'pull', out: up }, removes: ['closeoutPanel'] },
      { part: 'grille', do: 'Remove the 12 bolts and two push pins along the trim over the grille. The trim can stay on the grille.', tools: ['sockets', 'ratchet', 'trimTool'], specs: [['Bolts', '12']], view: grilleTop },
      { part: 'splashShieldFront', do: 'In both front wheel openings, remove six screws and two push pins and fold the front of the splash shield aside.', tools: ['sockets', 'ratchet', 'trimTool'], specs: [['Each side', '6 screws, 2 push pins']], stuck: ['Turn the front wheels to one side for more room.'], view: linerView },
      { do: 'On both sides, remove the bolts that hold the trim below the headlight to the fender. You reach them from the wheel opening.', tools: ['sockets', 'ratchet', 'flashlight'], stuck: ['If the wheel openings have flares, free the front half of each first. Squeeze its clips together from behind with an 8 mm socket.'], area: 'car', view: trimView },
      { do: 'Free the trim below each headlight. Release its tabs at the fender, then work from the top toward the grille.', tools: ['trimTool'], stuck: ['Rock it while you pull. The clips break if you force them.'], area: 'car', view: trimView },
    ],
  },
  grilleOff: {
    name: 'Take the grille off',
    steps: [
      { part: 'grille', do: 'Remove the three lower bolts at each side of the grille.', tools: ['sockets', 'ratchet'], specs: [['Each side', '3 bolts']], view: grilleSide },
      { part: 'grille', do: 'Remove the four upper bolts. If a camera sits in the grille, unplug it.', tools: ['sockets', 'ratchet'], specs: [['Upper bolts', '4']], view: grilleTop },
      { part: 'grille', do: 'Pull the grille straight forward and lay it on a towel.', tools: ['helper'], stuck: ['If strips of the grille run along the headlights, unclip them first.'], view: grilleView, motion: { kind: 'pull', out: grilleOut }, removes: ['grille'] },
    ],
  },
  swapHeadlight: {
    name: 'Replace the headlight', supplies: ['Headlight, LED, for the same side'],
    steps: [
      { part: 'headlightBolts', do: 'Remove the two bolts on top of the headlight.', tools: ['sockets', 'ratchet'], specs: [['Bolts', '2']], view: headlightView, motion: { kind: 'pull', out: up }, removes: ['headlightBolts'] },
      { part: 'headlightSideBolt', do: 'Remove the bolt at the outer end of the headlight.', tools: ['sockets', 'ratchet', 'extension', 'flashlight'], view: sideBolt, motion: { kind: 'pull', out: boltBack }, removes: ['headlightSideBolt'] },
      { part: 'headlight', with: ['markerLight'], do: 'Pull the headlight forward a little and hold it. Disconnect every plug at its back, then take it out.', tools: [], stuck: ['Press the tab first. Pull on the plug, not on the wires.'], view: headlightView, motion: { kind: 'pull', out: forward }, removes: ['headlight', 'markerLight'] },
      { part: 'headlight', with: ['markerLight'], do: 'Connect every plug to the new headlight and set it into its place.', tools: [], stuck: ['Push each plug in until it clicks.'], view: headlightView, motion: { kind: 'fit', out: forward }, fits: ['headlight', 'markerLight'] },
      { part: 'headlightBolts', do: 'Start the two upper bolts by hand.', tools: [], view: headlightView, motion: { kind: 'fit', out: up }, fits: ['headlightBolts'] },
      { part: 'headlightSideBolt', do: 'Put the bolt in at the outer end. Then tighten all three.', tools: ['sockets', 'ratchet', 'extension'], specs: [snug], view: sideBolt, motion: { kind: 'fit', out: boltBack }, fits: ['headlightSideBolt'] },
    ],
  },
  grilleOn: {
    name: 'Fit the grille',
    steps: [
      { part: 'grille', do: 'Set the grille onto the crossmember over the radiator and push it all the way in. Plug the camera in if there is one.', tools: ['helper'], view: grilleView, motion: { kind: 'fit', out: grilleOut }, fits: ['grille'] },
      { part: 'grille', do: 'Tighten the four upper bolts, then the three lower ones at each side.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '44 in-lb (5 N·m)']], stuck: ['If the grille has strips along the headlights, clip them in.'], view: grilleTop },
    ],
  },
  frontTrimOn: {
    name: 'Fit the trim around the grille',
    steps: [
      { do: 'Press the trim below each headlight in until all its clips hold.', tools: [], area: 'car', view: trimView },
      { do: 'From the wheel openings, tighten the bolts of the trim at both fenders.', tools: ['sockets', 'ratchet'], specs: [snug], stuck: ['If the wheel openings have flares, press them back in.'], area: 'car', view: trimView },
      { part: 'splashShieldFront', do: 'Put both splash shields back with their screws and push pins.', tools: ['sockets', 'ratchet'], specs: [snug], view: linerView },
      { part: 'grille', do: 'Tighten the 12 bolts of the trim over the grille and press its two push pins in.', tools: ['sockets', 'ratchet'], specs: [snug], view: grilleTop },
      { part: 'closeoutPanel', do: 'Lay the panel over the radiator and press the 12 push pins in.', tools: [], view: grilleTop, motion: { kind: 'fit', out: up }, fits: ['closeoutPanel'] },
    ],
  },
  aimHeadlight: {
    name: 'Set the height of the light',
    steps: [
      { part: 'headlight', do: 'Park on level ground, with the headlights 25 ft (7.6 m) from a flat wall and facing it. Turn on the low beams and compare both sides.', specs: [['Distance to the wall', '25 ft (7.6 m)'], ['Upper edge of the light', '1 in (2.5 cm) below the middle of the headlight']], stuck: ['The truck should carry only the driver, with a full tank and the right tire pressure.', 'Push the front bumper down three times first, so that the suspension settles.'], view: { from: [24, 13.254, 34], at: [3, 8.854, 6] } },
      { part: 'headlight', do: 'If it is too high or too low, turn the screw at the back of the headlight. You reach it through a hole near the front of the fender.', tools: ['bitSet?', 'ratchet'], stuck: ['An arrow in the metal points to the hole.', 'It only moves up and down. The high beam follows.'], view: headlightView },
    ],
  },
  aimFogLight: {
    name: 'Set the height of the light',
    steps: [
      { part: 'fogLight', do: 'Park on level ground, with the fog lights 25 ft (7.6 m) from a flat wall and facing it. Turn on the parking lights and the fog lights.', specs: [['Distance to the wall', '25 ft (7.6 m)'], ['Light on the wall', '4 in (10 cm) below the middle of the fog light']], stuck: ['The truck should carry only the driver, with a full tank and the right tire pressure.'], view: { from: [24, 13.254, 34], at: [3, 8.854, 6] } },
      { part: 'fogLight', do: 'If it is too high or too low, turn the small wheel at the back of the fog light. It sits behind the bumper.', tools: [], view: { from: [13, 6.754, 17], at: [8.1, 6.054, 7.4] } },
    ],
  },
  swapFogLight: {
    name: 'Replace the fog light', supplies: ['Fog light, LED, for the same side'],
    steps: [
      { part: 'fogLight', do: 'Remove the fasteners of the small panels behind the bumper and take the panels off.', tools: ['sockets', 'ratchet', 'trimTool', 'flashlight'], view: fogView },
      { part: 'fogLightConnector', do: 'Unplug the fog light.', tools: [], stuck: ['Press the tab first. Pull on the plug, not on the wires.'], view: fogView, motion: { kind: 'pull', out: rearward }, removes: ['fogLightConnector'] },
      { part: 'fogLightBody', with: ['fogLightScrews', 'fogLight'], do: 'Remove the fasteners that hold the fog light’s bracket to the bumper. Take the light and its bracket out together.', tools: ['sockets', 'ratchet'], view: fogView, pose: fogOut },
      { part: 'fogLightScrews', do: 'Remove the four screws and take the old light off its bracket. Screw the new one on.', tools: ['bitSet?', 'ratchet'], specs: [['Screws', '4'], snug], view: fogBench, pose: fogOut },
      { part: 'fogLightBody', with: ['fogLightScrews', 'fogLight'], do: 'Hold the light and its bracket against the bumper and tighten the fasteners.', tools: ['sockets', 'ratchet'], specs: [snug], view: fogView, pose: fogHome },
      { part: 'fogLightConnector', do: 'Plug the fog light in.', tools: [], stuck: ['Push the plug in until it clicks.'], view: fogView, motion: { kind: 'fit', out: rearward }, fits: ['fogLightConnector'] },
      { part: 'fogLight', do: 'Put the panels back and tighten their fasteners.', tools: ['sockets', 'ratchet'], specs: [snug], view: fogView },
    ],
  },
  tryFrontLights: {
    name: 'Try the lights',
    steps: [{ do: 'Try the low beams, the high beams, the turn signals and the fog lights.', stuck: ['If the new light stays dark, look at its plug.'], area: 'car', view: { from: [24, 13.254, 34], at: [3, 8.854, 6] } }],
  },
  // ---- taillight
  openTailgate: {
    name: 'Open the tailgate',
    steps: [{ part: 'tailgate', do: 'Open the tailgate.', tools: [], stuck: ['Do this before you disconnect the battery. Its lock can be electric.'], view: tailgateView, pose: { parts: ['tailgate', 'tailgateHandle', 'tailgateCables'], pivot: [0, 8.454, -48.1], axis: [1, 0, 0], deg: -90 } }],
  },
  taillightOff: {
    name: 'Take the taillight out',
    steps: [
      { part: 'taillightCovers', do: 'Pry out the two push pins at the edge of the box.', tools: ['trimTool'], view: screwView, motion: { kind: 'pull', out: inward }, removes: ['taillightCovers'] },
      { part: 'taillightScrews', do: 'Remove the two screws next to them.', tools: ['bitSet?', 'ratchet'], specs: [['Screws', '2']], view: screwView, motion: { kind: 'pull', out: inward }, removes: ['taillightScrews'] },
      { part: 'taillight', do: 'Pull the light straight back until its two clips let go. Then unplug it.', tools: [], specs: [['Clips', '2, on the outer side']], stuck: ['Don’t pull it to the side. The clips break.', 'Rock it a little up and down if it sticks.', 'Lay it on a towel, so that it doesn’t get scratched.'], view: tailView, pose: lampOut },
    ],
  },
  swapTaillight: {
    name: 'Prepare the new light', supplies: ['Taillight, LED, for the same side'],
    steps: [
      { part: 'taillight', do: 'Lay the new light beside the old one. The shape, the clips and the plug must be the same.', tools: [], stuck: ['If a blind spot sensor sits at the back of the old light, move it over to the new one.'], view: tailBack, pose: lampOut },
    ],
  },
  taillightOn: {
    name: 'Fit the taillight',
    steps: [
      { part: 'taillight', do: 'Plug the light in and push it straight forward until both clips click.', tools: [], stuck: ['If it doesn’t go all the way in, the clips aren’t lined up. Don’t force it with the screws.'], view: tailView, pose: lampHome },
      { part: 'taillightScrews', do: 'Tighten the two screws.', tools: ['bitSet?', 'ratchet'], specs: [snug], view: screwView, motion: { kind: 'fit', out: inward }, fits: ['taillightScrews'] },
      { part: 'taillightCovers', do: 'Press the two push pins in.', tools: [], view: screwView, motion: { kind: 'fit', out: inward }, fits: ['taillightCovers'] },
    ],
  },
  resetBlindSpot: {
    name: 'Reset the blind spot warning',
    steps: [
      { part: 'tailgate', do: 'Close the tailgate.', tools: [], view: tailgateView, pose: { parts: ['tailgate', 'tailgateHandle', 'tailgateCables'], pivot: [0, 8.454, -48.1], axis: [1, 0, 0], deg: 0 } },
      { part: 'taillight', do: 'If the truck has blind spot warning, drive straight for more than a minute. Its sensors sit in the taillights and set themselves again.', specs: [['Speed', 'Over 13 mph (20 km/h)']], stuck: ['Until then the lights in the mirrors can stay on.'], view: tailView },
    ],
  },
  // ---- high brake light
  swapHighBrakeLight: {
    name: 'Replace the high brake light', supplies: ['High brake light'],
    steps: [
      { part: 'stopLight', do: 'Stand in the box and remove the screws of the light.', tools: ['bitSet?', 'ratchet'], specs: [['Screws', '4', 'check']], view: stopView },
      { part: 'stopLight', do: 'Pull the light out of the cab and unplug it.', tools: ['trimTool'], stuck: ['If it is still held, free its tabs with the trim tool.', 'Hold the wires, so that they don’t slip back into the cab.', 'If a camera sits in the light, unplug it too and move it to the new light.'], view: stopView, motion: { kind: 'pull', out: rearward }, removes: ['stopLight'] },
      { part: 'cabRoof', do: 'Wipe the area around the opening clean.', tools: ['rags'], stuck: ['Dirt under the seal lets water into the cab.'], view: stopView },
      { part: 'stopLight', do: 'Plug the new light in and set it into the opening. Its seal must lie flat all around.', tools: [], view: stopView, motion: { kind: 'fit', out: rearward }, fits: ['stopLight'] },
      { part: 'stopLight', do: 'Start all screws by hand, then tighten them evenly.', tools: ['bitSet?', 'torqueIn'], specs: [['Torque', '21 in-lb (2.4 N·m)']], stuck: ['Too tight cracks the lens.'], view: stopView },
    ],
  },
  resetCameraMirror: {
    name: 'Reset the camera mirror',
    steps: [{ part: 'stopLight', do: 'If the inside mirror shows a camera picture and you kept the old camera, hold its plus and minus buttons together.', specs: [['Hold', 'About 15 seconds']], view: stopView }],
  },
  tryRearLights: {
    name: 'Try the lights',
    steps: [{ part: 'stopLight', with: ['taillight'], do: 'Have the helper turn on the lights and the turn signals, press the brake pedal and shift to Reverse while the engine is off.', tools: ['helper'], specs: [['Reverse', 'Ignition on, engine off, parking brake set']], stuck: ['If the new light stays dark, look at its plug and its fuse.'], view: { from: [20, 19.254, -68], at: [2.5, 13.254, -42] } }],
  },
  // ---- cabin air filter
  swapCabinFilter: {
    name: 'Replace the cabin air filter', safety: ['airbagWait'], supplies: ['New cabin air filter'],
    steps: [
      { part: 'gloveBoxLower', do: 'Wait two minutes after the battery is disconnected.', specs: [['Wait', '2 minutes']], stuck: ['The airbags keep their charge that long.'], view: gloveView },
      { part: 'gloveBoxLower', do: 'Open the lower glove box, empty it and take the damper off its door.', tools: [], stuck: ['The damper is the small strut that lets the door down slowly.'], view: gloveView },
      { part: 'gloveBoxLower', do: 'Free the tab at the outer end of the door. Pull that end toward you and then down, until the door comes off.', tools: [], specs: [['Outer end', 'Next to the passenger’s door']], view: gloveView, motion: { kind: 'pull', out: [[0, -0.2, -0.5], [0, -1.6, -2.6]] }, removes: ['gloveBoxLower'] },
      { part: 'cabinFilterDoor', do: 'Press the tabs at both ends of the filter door and take it off.', tools: ['flashlight'], stuck: ['If there is no door that opens, this truck has no cabin air filter. Put the glove box back.', 'Keep your fingers out of the opening.'], view: filterView, motion: { kind: 'pull', out: [[-0.07, -0.07, -0.28], [-0.2, -0.2, -2]] }, removes: ['cabinFilterDoor'] },
      { part: 'cabinFilter', do: 'Pull the old filter straight out.', tools: ['rags'], specs: [['Filter', 'One piece or two', 'check']], stuck: ['Two pieces come out one after the other.', 'If it is one piece, squeeze its folds together a little.', 'Look at which way the arrow points.'], view: filterView, motion: { kind: 'pull', out: rearward }, removes: ['cabinFilter'] },
      { part: 'cabinFilter', do: 'Push the new filter straight in.', tools: [], specs: [['Arrow', 'Points down'], ['Replace', 'Once a year or every 12,000 miles (19,000 km)', 'check']], view: filterView, motion: { kind: 'fit', out: rearward }, fits: ['cabinFilter'] },
      { part: 'cabinFilterDoor', do: 'Close the filter door. The tabs at both ends must click.', tools: [], stuck: ['If it doesn’t close, the filter isn’t all the way in.'], view: filterView, motion: { kind: 'fit', out: [[-0.07, -0.07, -0.28], [-0.2, -0.2, -2]] }, fits: ['cabinFilterDoor'] },
      { part: 'gloveBoxLower', do: 'Hold the damper outside the opening. Hook the glove box door in and press its outer end in until the tab holds.', tools: [], view: gloveView, motion: { kind: 'fit', out: [[0, -0.2, -0.5], [0, -1.6, -2.6]] }, fits: ['gloveBoxLower'] },
      { part: 'gloveBoxLower', do: 'Put the damper back on the door. Open and close the glove box once.', tools: [], view: gloveView },
    ],
  },
  tryBlower: {
    name: 'Try the blower',
    steps: [{ part: 'gloveBoxLower', do: 'Turn the ignition on and run the blower at every speed.', stuck: ['A rattle or flutter behind the glove box means that the filter or its door isn’t seated.'], view: gloveView }],
  },
  // ---- wiper blades
  swapWiperBlades: {
    name: 'Replace the wiper blades', safety: ['wiperArm'], supplies: ['2 wiper blades, as long as the old ones'],
    steps: [
      { part: 'windshield', do: 'With the wipers parked and the ignition off, lay a folded towel on the windshield under the arms.', tools: ['towel'], area: 'car', view: wiperView },
      { part: 'wiperArm', with: ['wiperBlade', 'wiperBladeCover'], do: 'Lift the wiper arm off the glass until it stands up by itself.', tools: [], stuck: ['Do one side from start to end before you begin the other.'], area: 'car', view: raisedView, pose: wiperUp },
      { part: 'wiperBladeCover', with: ['wiperBlade', 'wiperArm'], do: 'Open the small cover on the middle of the blade.', tools: [], area: 'car', view: hookView, motion: { ...coverSwing, deg: -70, stay: true } },
      { part: 'wiperBlade', with: ['wiperBladeCover'], do: 'Press the tab and slide the blade down, out of the hook at the end of the arm.', tools: [], stuck: ['Hold the arm the whole time. Without a blade it can crack the glass.'], area: 'car', view: raisedView, motion: { kind: 'pull', out: bladeOff }, removes: ['wiperBlade', 'wiperBladeCover'] },
      { part: 'wiperBlade', with: ['wiperBladeCover'], do: 'Put the new blade under the hook and slide it up until it clicks.', tools: [], specs: [['Length', 'The same as the old one. The two sides can differ']], stuck: ['Pull on it once. It must not come off.'], area: 'car', view: raisedView, motion: { kind: 'fit', out: bladeOff }, fits: ['wiperBlade', 'wiperBladeCover'] },
      { part: 'wiperBladeCover', with: ['wiperBlade', 'wiperArm'], do: 'Press the cover shut until it clicks.', tools: [], area: 'car', view: hookView, motion: { ...coverSwing, deg: -70 } },
      { part: 'wiperArm', with: ['wiperBlade', 'wiperBladeCover'], do: 'Lower the arm gently onto the glass. Then do the other side.', tools: [], area: 'car', view: wiperView, pose: wiperDown },
      { part: 'windshield', do: 'Clean the glass with washer fluid and try the wipers.', tools: ['lintCloth'], stuck: ['If they still leave streaks, clean the glass and the rubber once more. Wax or road film does that, also with new blades.', 'Keep oil and strong cleaners away from the rubber.'], area: 'car', view: wiperView },
    ],
  },
};
