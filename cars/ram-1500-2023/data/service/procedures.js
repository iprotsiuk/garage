// Regular service: oil, air filter, brakes, spark plugs, and the fluids of the transmission, the axles and the transfer case.
const railView = { from: [15, 5.754, 17], at: [4.4, 4.854, 6.5] }, railViewRear = { from: [16, 5.754, -58], at: [4.4, 6.254, -44] };
const drainView = { from: [-5.5, 1.054, -8.5], at: [-0.6, 4.654, -2.9] }, filterView = { from: [-8.5, 2.854, 8.2], at: [-2.2, 6.054, 1.3] }, fillerView = { from: [6.5, 16.454, 5.6], at: [1.8, 11.054, -0.4] };
const boxView = { from: [-11.5, 18.254, 8], at: [-6.5, 11.054, 0.2] };
const wheelView = { from: [22, 7, 7], at: [9.2, 4.1, 0] }, wheelViewRear = { from: [22, 7, -28], at: [9.2, 4.1, -36.7] };
const brakeView = { from: [16.5, 8.2, -7.5], at: [8.5, 4.8, -0.9] }, brakeInside = { from: [3.4, 7.2, -8.6], at: [8, 5, -1.2] };
const brakeViewRear = { from: [16.5, 7.8, -44.5], at: [8.5, 4.1, -38] }, brakeInsideRear = { from: [2.4, 6.4, -45.5], at: [7.9, 4.05, -38.4] };
const coilView = { from: [10.5, 16.754, 6], at: [2.8, 9.354, -1.1] }, plugView = { from: [9, 14.754, 3.5], at: [2.2, 8.654, -1] }, braceView = { from: [9.5, 15.754, 4.5], at: [3, 10.254, -1] };
const panView = { from: [6.5, -2.246, -17], at: [-0.5, 4.754, -11] }, transFill = { from: [-9.5, 2.454, -16], at: [-1.4, 5.254, -11.4] };
const frontAxleView = { from: [2, 4.454, 8.5], at: [2.2, 4.054, 1.1] }, rearAxleView = { from: [-7.5, 2.054, -29], at: [-0.7, 4.054, -36.4] }, caseView = { from: [6.5, 2.454, -24.5], at: [1.8, 5.254, -17.1] }, plateView = { from: [6.5, -5.5, -24], at: [1.9, 4, -15.8] };
const reservoirView = { from: [10, 17.254, 3], at: [3.6, 12.254, -1.2] };

const down = [[0, -0.4, 0], [0, -2.2, 0]], up = [[0, 0.4, 0], [0, 2.4, 0]], outward = [[0.4, 0, 0], [3.4, 0, 0]], inward = [[-0.4, 0, 0], [-1.6, 0, 0]];
const coilOut = [[0.04, 0.04, 0], [1.6, 1.6, 0]], behind = [[0, 0, -0.4], [0, 0, -1.8]], rearward = [[0, 0, -0.5], [0, 0, -3]];
const turnOff = { kind: 'turn', deg: 120 }, turnOn = { kind: 'turn', deg: -120 };
const star = ['Order', 'In a star, crossing over each time'];
const bothSides = 'Always do the left and the right side. Finish one side first, so that you can look at the other one.';
const noHose = 'Never let the caliper hang from its hose. That damages the hose.';
const noLift = 'Never lift under the engine, the transmission, the transfer case, the fuel tank, a driveshaft, the steering, the sill or a front suspension arm.';
const blockRear = { part: 'tireRear', do: 'Block both rear wheels in front and behind.', tools: ['chocks'], view: wheelViewRear };
const stuckPlug = 'Clean around the plug first, so that no dirt falls in.';

// off and on with a wheel, for the front and the rear
const wheel = (end, view) => {
  const front = end === 'Front', nuts = 'lugNuts' + end, all = [nuts, 'wheel' + end, 'tire' + end, 'wheelCap' + end];
  return {
    ['raise' + end]: {
      name: `Raise the ${end.toLowerCase()} and take the wheel off`, safety: ['stands', 'wheels'],
      steps: [
        ...(front ? [{ part: 'tireRear', do: 'Park on level ground, shift to Park and set the parking brake. Block both rear wheels in front and behind.', tools: ['chocks'], view: wheelViewRear }] : []), // for the rear, brakeServiceMode does this
        { part: nuts, do: 'Loosen the six lug nuts half a turn. Leave them on.', tools: ['lugSocket', 'halfBar'], view, motion: { kind: 'turn', deg: 180 } },
        { part: 'frame', do: `Lift the ${end.toLowerCase()} of the truck by the frame.`, tools: ['truckJack'], stuck: [noLift], view: front ? railView : railViewRear },
        { part: 'frame', do: `Put a stand under the ${end.toLowerCase()} end of each frame rail. Lower the truck onto the stands.`, tools: ['truckStands', 'truckJack'], stuck: ['Push against the truck. It must not move.'], view: front ? railView : railViewRear },
        { part: nuts, with: ['wheel' + end, 'tire' + end, 'wheelCap' + end], do: 'Remove the lug nuts and take the wheel off.', tools: ['lugSocket', 'ratchet'], stuck: ['If the wheel sticks to the hub, tap the tire from behind with a rubber mallet.'], view, motion: { kind: 'pull', out: outward }, removes: all },
      ],
    },
    ['lower' + end]: {
      name: 'Fit the wheel and lower the truck', safety: ['stands'],
      steps: [
        { part: 'wheel' + end, with: ['tire' + end, 'wheelCap' + end], do: 'Clean the face of the hub and put the wheel on.', tools: ['wireBrush'], view, motion: { kind: 'fit', out: outward }, fits: ['wheel' + end, 'tire' + end, 'wheelCap' + end] },
        { part: nuts, do: 'Screw all six lug nuts on by hand, then snug them in a star.', tools: ['lugSocket', 'ratchet'], specs: [star], view, motion: { kind: 'fit', out: outward }, fits: [nuts] },
        { part: 'frame', do: 'Lift the truck off the stands, take them away and lower it to the ground.', tools: ['truckJack'], view: front ? railView : railViewRear },
        { part: nuts, do: 'Tighten the lug nuts.', tools: ['lugSocket', 'torqueFt'], specs: [['Torque', '130 ft-lb (176 N·m)'], star], stuck: ['Check them again after about 25 miles.'], view, motion: turnOn },
      ],
    },
  };
};

// pads, and rotors behind them, for the front and the rear
const brake = (end, out, inside, v) => {
  const low = end.toLowerCase(), id = s => low + s, front = end === 'Front', pads = [id('PadInner'), id('PadOuter')], onCaliper = [id('BanjoBolt'), ...(front ? [] : ['rearParkingBrakeActuator', 'rearParkingBrakeScrews'])], onHook = [id('Caliper'), id('CaliperBolts'), ...onCaliper];
  const free = [[0, 0, -0.3], [0.3, 1.2, -1.8]], padOff = front ? [[0, 0.2, -0.2], [1.2, 1.6, -1.6]] : [[0, 0, -0.3], [1.2, 0.6, -2]];
  return {
    [id('CaliperOff')]: {
      name: 'Take the caliper and the pads off', safety: ['brakeDust', 'caliperHang'], supplies: ['Brake cleaner'],
      steps: [
        { part: 'brakeReservoirCap', with: ['brakeReservoir'], do: 'Look at the brake fluid. If it is near MAX, draw a little out.', tools: ['syringe', 'rags'], stuck: ['The level rises when you push the pistons back.', 'Brake fluid ruins paint. Wipe drops off at once.'], view: reservoirView },
        ...(front ? [] : [{ part: 'rearParkingBrakeActuator', do: 'Unplug the parking brake motor and free its wire from the clip.', tools: [], stuck: ['The battery must be disconnected.'], view: inside }]),
        { part: id('CaliperBolts'), do: 'Remove the two caliper bolts.', tools: ['sockets', 'ratchet'], specs: [['Bolts', '2']], stuck: ['Leave the brake hose on. Then no air gets into the brakes.'], view: inside, motion: { kind: 'pull', out: [[-0.2, 0, 0], [-1.6, 0, 0]] }, removes: [id('CaliperBolts')] },
        { part: id('Caliper'), with: onCaliper, do: 'Lift the caliper off the pads and hang it from the suspension with a hook or wire.', tools: ['strongWire'], stuck: [noHose, 'If it sticks, rock it. Don’t pry against the rotor.'], view: out, motion: { kind: 'pull', out: free }, removes: onHook },
        { part: pads[1], do: 'Take the outer pad out of the adapter.', tools: [], specs: [['Replace at', '0.04 in (1 mm) of lining or less']], view: out, motion: { kind: 'pull', out: padOff }, removes: [pads[1]] },
        { part: pads[0], do: 'Take the inner pad out and compare the two.', tools: [], specs: [['Replace at', '0.04 in (1 mm) of lining or less']], stuck: ['Uneven wear, or a big difference between the two pads, means that the caliper sticks.'], view: inside, motion: { kind: 'pull', out: padOff }, removes: [pads[0]] },
        { part: id('Adapter'), do: `Pull the old clips out of the adapter${front ? '' : ', and the V-shaped springs'}, and throw them away.`, tools: [], specs: [['Reuse', 'No, fit new ones']], view: out },
        { part: id('Rotor'), do: 'Measure the rotor in the middle of the area that the pads touch.', tools: ['micrometer'], specs: [['Minimum thickness', v.min]], stuck: ['If it is thinner, cracked or deeply grooved, replace the rotors on both sides.', 'The minimum is also stamped on the rotor.'], view: out },
      ],
    },
    [id('RotorSwap')]: {
      name: 'Replace the rotor', safety: ['brakeDust'], supplies: [`2 new ${low} caliper adapter bolts for each side`, 'Brake cleaner'],
      steps: [
        { part: id('AdapterBolts'), do: 'Remove the two adapter bolts and throw them away.', tools: ['sockets', 'halfBar'], specs: [['Reuse', 'No, fit new ones']], stuck: ['They are very tight. Pull the bar so that the truck isn’t pushed off the stands.'], view: inside, motion: { kind: 'pull', out: inward }, removes: [id('AdapterBolts')] },
        { part: id('Adapter'), do: 'Take the adapter off, away from the edge of the rotor.', tools: [], view: out, motion: { kind: 'pull', out: rearward }, removes: [id('Adapter')] },
        { part: id('RotorBolt'), do: 'Remove the small bolt in the face of the rotor.', tools: ['bitSet?', 'ratchet'], view: out, motion: { kind: 'pull', out: outward }, removes: [id('RotorBolt')] },
        { part: id('Rotor'), do: 'Pull the rotor off.', tools: ['workGloves'], stuck: ['If it is rusted on, spray the hub with penetrating oil, wait, and hit the rotor between the studs with a rubber mallet.'], view: out, motion: { kind: 'pull', out: outward }, removes: [id('Rotor')] },
        { part: front ? 'frontHub' : 'rearAxleShaft', do: 'Brush the rust off the face of the hub.', tools: ['wireBrush'], stuck: ['Rust under the rotor makes it wobble, and the brake pedal shakes.'], view: out },
        { part: id('Rotor'), do: 'Wash the oil off the new rotor with brake cleaner. Push it flat onto the hub.', tools: ['rags', 'gloves'], view: out, motion: { kind: 'fit', out: outward }, fits: [id('Rotor')] },
        { part: id('RotorBolt'), do: 'Fit the small bolt.', tools: ['bitSet?', v.rotorTool], specs: [['Torque', v.rotorBolt]], view: out, motion: { kind: 'fit', out: outward }, fits: [id('RotorBolt')] },
        { part: id('Adapter'), do: 'Hold the adapter in its place around the rotor.', tools: [], view: out, motion: { kind: 'fit', out: rearward }, fits: [id('Adapter')] },
        { part: id('AdapterBolts'), do: v.angle ? 'Fit two new adapter bolts. Tighten both, then turn both further by the angle.' : 'Fit two new adapter bolts and tighten them.', tools: v.angle ? ['sockets', 'torqueFt', 'angleGauge'] : ['sockets', 'torqueFt'], specs: [['Torque', v.adapter], ...(v.angle ? [['Then', v.angle]] : []), ['Reuse', 'No, fit new ones']], view: inside, motion: { kind: 'fit', out: inward }, fits: [id('AdapterBolts')] },
      ],
    },
    [id('CaliperOn')]: {
      name: 'Fit the new pads and the caliper', safety: ['caliperHang'], supplies: [`${end} brake pads for both sides, with new clips${front ? '' : ' and springs'}`, 'Brake grease'],
      steps: [
        { part: id('Adapter'), do: 'Brush the rust out of the grooves where the pads slide.', tools: ['wireBrush', 'rags'], view: out },
        { part: id('Adapter'), do: `Push the new clips${front ? '' : ' and springs'} in. Put a thin film of brake grease where the instructions of the kit say.`, tools: ['gloves'], stuck: ['Keep grease off the lining and the rotor.'], view: out },
        { part: pads[0], do: 'Slide the new inner pad in, with the lining toward the rotor.', tools: [], stuck: ['It must slide by hand. If it binds, clean the grooves again.'], view: inside, motion: { kind: 'fit', out: padOff }, fits: [pads[0]] },
        { part: pads[1], do: 'Slide the new outer pad in, with the lining toward the rotor.', tools: [], view: out, motion: { kind: 'fit', out: padOff }, fits: [pads[1]] },
        { part: id('Caliper'), do: front ? 'Push both pistons all the way back into the caliper.' : 'Push the piston straight back into the caliper.', tools: ['pistonTool'], stuck: ['Push slowly and watch that the fluid reservoir doesn’t run over.', ...(front ? ['Hold one piston while you push the other one, or it comes out.'] : ['If it doesn’t move, stop. The parking brake isn’t in service mode.'])], view: out },
        { part: id('Caliper'), with: onCaliper, do: 'Put the caliper over the pads. Make sure that the hose isn’t twisted.', tools: [], view: out, motion: { kind: 'fit', out: free }, fits: [id('Caliper'), ...onCaliper] },
        { part: id('CaliperBolts'), do: 'Fit the two caliper bolts and tighten them.', tools: ['sockets', 'torqueFt'], specs: [['Torque', v.caliper]], stuck: front ? [bothSides] : [], view: inside, motion: { kind: 'fit', out: [[-0.2, 0, 0], [-1.6, 0, 0]] }, fits: [id('CaliperBolts')] },
        ...(front ? [] : [{ part: 'rearParkingBrakeActuator', do: 'Plug the parking brake motor in and press its wire into the clip.', tools: [], stuck: [bothSides], view: inside }]),
      ],
    },
  };
};

// the oil of an axle or the transfer case: out through the drain plug, in through the fill plug. `onWheels`: the level is only right with the rear suspension at its normal height
const gearOil = (id, name, fill, drain, view, v) => {
  const word = v.word || 'oil', plug = v.plug || ['sockets', 'hexBits?'];
  return {
    [id]: {
      name: `Change the ${name} ${word}`, safety: ['oilSkin', 'usedOil', ...(v.onWheels ? ['onItsWheels'] : ['wheels', 'stands'])], supplies: [v.supply],
      steps: [
        { part: 'tireRear', do: `Park on level ground${v.onWheels ? ' or on a level drive-on lift' : ''}, shift to Park and set the parking brake.`, ...(v.first ? { specs: v.limits, stuck: [v.first] } : {}), view: wheelViewRear },
        blockRear,
        ...(v.onWheels
          ? [{ part: 'rearAxleHousing', do: 'Leave the truck standing on its wheels.', specs: [['Rear suspension', 'At its normal height']], stuck: ['On stands under the frame the axle hangs down, and the level reads wrong.'], view: railViewRear }]
          : [
            { part: 'frame', do: 'Lift the front by the frame and put a stand under the front end of each frame rail.', tools: ['truckJack', 'fourStands'], stuck: ['Always lift the front first. With the rear up, neither the blocks nor the parking brake hold the truck.', 'A vehicle lift does this too. If you can reach the plugs with the truck on its wheels, leave it on the ground.', noLift], view: railView },
            { part: 'frame', do: 'Lift the rear by the frame and put a stand under the rear end of each frame rail. All four stands must be at the same height.', tools: ['truckJack', 'fourStands'], stuck: ['The level is wrong if the truck leans.', 'Push against the truck. It must not move.'], view: railViewRear },
          ]),
        ...(v.before || []),
        ...(v.pick ? [{ part: 'rearAxleCover', do: 'Find out the axle ratio and pick the oil for it.', specs: [...v.limits, ...v.pick], stuck: v.pickHelp, view }] : []),
        { part: fill, do: 'Loosen the fill plug and take it out.', tools: [...plug, 'ratchet', 'glasses', 'gloves'], stuck: [`Always open this one first. If it won’t come out, you can’t fill the ${word} back in.`, stuckPlug], view, motion: { kind: 'pull', out: v.out }, removes: [fill] },
        { part: drain, do: `Take the drain plug out over the drain pan. Let the ${word} run until it only drips.`, tools: ['drainPan', ...plug, 'ratchet', 'glasses', 'gloves'], specs: [['Comes out', 'About ' + v.amount]], stuck: ['A gray film is normal. Metal chips are not: have it looked at.'], view, motion: { kind: 'pull', out: v.out }, removes: [drain] },
        { part: drain, do: 'Clean the drain plug and tighten it.', tools: [...plug, 'torqueFt', 'rags'], specs: [v.torque], view, motion: { kind: 'fit', out: v.out }, fits: [drain] },
        { part: fill, do: v.level, tools: ['fluidPump', ...(v.wire ? ['wireGauge'] : [])], specs: [['Amount', 'About ' + v.amount], ...v.oil], stuck: v.stuck, view },
        { part: fill, do: 'Clean the fill plug, screw it in and tighten it.', tools: [...plug, 'torqueFt', 'rags'], specs: [v.torque], stuck: [`Wipe off spilled ${word}, so that a leak is easy to see later.`], view, motion: { kind: 'fit', out: v.out }, fits: [fill] },
        ...(v.after || []),
        ...(v.onWheels ? [] : [
          { part: 'frame', do: 'Lift the rear off its stands, take them away and lower it to the ground.', tools: ['truckJack'], stuck: ['Always lower the rear first, so that the parking brake holds again.'], view: railViewRear },
          blockRear,
          { part: 'frame', do: 'Lift the front off its stands, take them away and lower it to the ground.', tools: ['truckJack'], view: railView },
        ]),
        { part: 'tireRear', do: `${v.onWheels ? 'If the truck is on a lift, lower it. Then take' : 'Take'} the blocks away from the wheels.`, view: wheelViewRear },
        { part: drain, do: 'Drive a few miles. Then look for drips at both plugs.', tools: ['flashlight'], view },
      ],
    },
  };
};
const wire = 'Pump the new oil in until it stands just below the edge of the hole. Measure it with a bent piece of wire.', wireHelp = ['Bend the last 2 in of a wire or cable tie down at a right angle and dip it in. The oil must stand 1/8 to 1/4 in (3 to 6 mm) below the bend.', 'Too much is as bad as too little. Let extra oil run out.'];

export default {
  // ---- engine oil
  drainEngineOil: {
    name: 'Drain the engine oil', safety: ['oilHot', 'usedOil', 'stands'],
    steps: [
      { do: 'Run the engine until it is warm. Then park on level ground, shift to Park, set the parking brake and stop the engine.', stuck: ['Warm oil runs out better. Let the exhaust cool before you reach past it.', 'If you raise the front, block the rear wheels and put a stand under the front end of each frame rail. Lower the truck again before you read the dipstick.'] },
      { part: 'oilFillerCap', do: 'Open the hood and take the oil filler cap off.', tools: [], view: fillerView, motion: { kind: 'turn', deg: 110, lift: 0.5 }, removes: ['oilFillerCap'] },
      { part: 'oilDrainPlug', do: 'Put the drain pan under the oil pan and loosen the drain plug.', tools: ['oilDrainPan', 'socket13?', 'ratchet', 'gloves'], specs: [['Where', 'Bottom of the oil pan, behind the front axle']], view: drainView, motion: turnOff },
      { part: 'oilDrainPlug', do: 'Unscrew the plug by hand and let the oil run until it only drips.', tools: ['gloves'], specs: [['Comes out', 'Up to 7 qt (6.6 L)']], stuck: ['Push the plug up while you unscrew it, then pull it away quickly.'], view: drainView, motion: { kind: 'pull', out: down }, removes: ['oilDrainPlug'] },
      { part: 'oilDrainPlug', do: 'Wipe the plug and look at its seal and threads. Then screw it in and tighten it.', tools: ['rags', 'socket13?', 'torqueFt'], specs: [['Torque', '25 ft-lb (34 N·m)']], stuck: ['Replace the plug if the thread is stretched or the seal is cut.'], view: drainView, motion: { kind: 'fit', out: down }, fits: ['oilDrainPlug'] },
    ],
  },
  swapOilFilter: {
    name: 'Replace the oil filter', safety: ['oilHot', 'usedOil'], supplies: ['New oil filter'],
    steps: [
      { part: 'oilFilter', do: 'Put the drain pan under the filter and loosen the filter with the wrench.', tools: ['oilDrainPan', 'filterStrap', 'gloves'], specs: [['Where', 'Right side of the engine, at the front']], stuck: ['Counterclockwise, seen from below.'], view: filterView, motion: turnOff },
      { part: 'oilFilter', do: 'Unscrew it by hand and tip its open end up as it comes free.', tools: ['rags'], stuck: ['It is full of oil.'], view: filterView, motion: { kind: 'pull', out: [[0, -0.1, 0], [0, -2.2, 0]] }, removes: ['oilFilter'] },
      { part: 'oilCooler', do: 'Check that the old gasket came off with the filter. Wipe the sealing face clean.', tools: ['rags', 'flashlight'], stuck: ['A second gasket under the new filter leaks badly.'], view: filterView },
      { part: 'oilFilter', do: 'Wipe clean engine oil on the gasket of the new filter. Screw it on by hand until the gasket touches.', tools: [], view: filterView, motion: { kind: 'fit', out: [[0, -0.1, 0], [0, -2.2, 0]] }, fits: ['oilFilter'] },
      { part: 'oilFilter', do: 'Turn it one more full turn by hand.', tools: [], specs: [['Tighten', 'One full turn after the gasket touches']], stuck: ['Don’t use the wrench to tighten it.'], view: filterView, motion: { kind: 'turn', deg: -360 } },
    ],
  },
  fillEngineOil: {
    name: 'Add the new oil', safety: ['running', 'outside'], supplies: ['Engine oil, 7 qt (6.6 L), SAE 0W-20 that meets MS-6395'],
    steps: [
      { part: 'oilFiller', do: 'Pour the new oil in with a funnel.', tools: ['funnel'], specs: [['Amount', '7 qt (6.6 L) with a new filter'], ['Oil', 'SAE 0W-20, MS-6395']], stuck: ['Pour in 6 qt first and add the rest after you have looked at the dipstick.'], view: fillerView },
      { part: 'oilFillerCap', do: 'Wipe a little oil on the seal of the cap and put the cap on.', tools: [], view: fillerView, motion: { kind: 'turn', deg: -110, lift: 0.5, fit: true }, fits: ['oilFillerCap'] },
      { part: 'oilFilter', with: ['oilDrainPlug'], do: 'Start the engine and let it idle for a minute. Then stop it and look for drips at the filter and the drain plug.', tools: ['flashlight'], stuck: ['If the oil warning stays on for more than a few seconds, stop the engine at once.'], view: filterView },
      { part: 'engineCover', do: 'Let the engine run for about ten minutes until it is warm. Then stop it and wait five minutes.', view: { from: [6, 19.254, 9], at: [0, 10.754, -1] } },
      { part: 'dipstick', do: 'Pull the dipstick out, wipe it, push it all the way in and read it. Add oil until it reaches the top of the SAFE range.', tools: ['rags', 'funnel'], specs: [['Level', 'At the top of the SAFE range, never above it']], stuck: ['The level is only right on level ground, with a warm engine.'], view: { from: [10, 15.754, 5.5], at: [3.5, 10.454, 0.8] } },
      { do: 'Reset the oil change reminder in the instrument cluster.' },
      { do: 'Take the old oil and filter to a parts store or recycling point.' },
    ],
  },
  // ---- engine air filter
  swapAirFilter: {
    name: 'Replace the air filter', supplies: ['New engine air filter'],
    steps: [
      { part: 'airBoxLidBolts', do: 'With the engine off, open the hood and loosen the six bolts of the air box lid.', tools: ['sockets', 'ratchet'], specs: [['Bolts', '6']], view: boxView, motion: { kind: 'pull', out: up }, removes: ['airBoxLidBolts'] },
      { part: 'airBoxLid', do: 'Lift the lid and push it toward the engine, out of the way.', tools: [], stuck: ['Don’t pull on the sensor wire.', 'If it won’t move, loosen the clamp of the intake tube a little.'], view: boxView, motion: { kind: 'pull', out: [[0, 0.1, 0], [1.4, 1.4, 0]] }, removes: ['airBoxLid'] },
      { part: 'airFilter', do: 'Take the old filter out.', tools: [], view: boxView, motion: { kind: 'pull', out: up }, removes: ['airFilter'] },
      { part: 'airBox', do: 'Wipe or vacuum the dirt out of the box.', tools: ['rags'], stuck: ['Let nothing fall into the tube to the engine.'], view: boxView },
      { part: 'airFilter', do: 'Lay the new filter in. Its rubber edge must sit flat all around.', tools: [], view: boxView, motion: { kind: 'fit', out: up }, fits: ['airFilter'] },
      { part: 'airBoxLid', do: 'Put the lid back on the box.', tools: [], stuck: ['If a gap stays open, the filter isn’t seated.'], view: boxView, motion: { kind: 'fit', out: [[0, 0.1, 0], [1.4, 1.4, 0]] }, fits: ['airBoxLid'] },
      { part: 'airBoxLidBolts', do: 'Start all six bolts by hand, then tighten them.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '44 in-lb (5 N·m)']], view: boxView, motion: { kind: 'fit', out: up }, fits: ['airBoxLidBolts'] },
      { part: 'airIntakeClamps', do: 'If you loosened a clamp of the intake tube, push the tube all the way on and tighten the clamp.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '35 in-lb (4 N·m)']], stuck: ['A loose tube lets dust into the engine.'], view: boxView },
    ],
  },
  // ---- wheels and brakes
  ...wheel('Front', wheelView), ...wheel('Rear', wheelViewRear),
  ...brake('Front', brakeView, brakeInside, { min: '1.118 in (28.4 mm)', rotorBolt: '89 in-lb (10 N·m)', rotorTool: 'torqueIn', adapter: '59 ft-lb (80 N·m)', angle: '55° more', caliper: '55 ft-lb (75 N·m)' }),
  ...brake('Rear', brakeViewRear, brakeInsideRear, { min: '0.803 in (20.4 mm)', rotorBolt: '15 ft-lb (20 N·m)', rotorTool: 'torqueFt', adapter: '74 ft-lb (100 N·m)', caliper: '25 ft-lb (35 N·m)' }),
  brakeServiceMode: {
    name: 'Park the truck and put the parking brake in service mode', safety: ['wheels', 'parkingBrakeMotor'],
    steps: [
      { part: 'tireFront', do: 'Park on level ground and shift to Park. Block both front wheels in front and behind.', tools: ['chocks'], stuck: ['The parking brake stays off for this job, so the blocks have to hold the truck.'], view: wheelView },
      { part: 'rearParkingBrakeActuator', do: 'Release the parking brake.', stuck: ['It may set itself when you shift to Park. To release it, press the brake pedal and push the switch down.'], view: brakeInsideRear },
      { part: 'rearParkingBrakeActuator', do: 'With the ignition on, start Brake Service Mode in the settings of the touchscreen.', specs: [['Menu', 'Settings, brake service', 'check']], stuck: ['The motors on both rear calipers run back. Follow what the screen says.'], view: brakeInsideRear },
    ],
  },
  endServiceMode: {
    name: 'End service mode', safety: ['parkingBrakeMotor'],
    steps: [
      { part: 'rearParkingBrakeActuator', do: 'Switch the ignition on and end Brake Service Mode in the same menu.', stuck: ['Do this only when both calipers are bolted on.'], view: brakeInsideRear },
    ],
  },
  tryParkingBrake: {
    name: 'Check the parking brake',
    steps: [
      { part: 'rearParkingBrakeActuator', do: 'With the brake pedal firm, set and release the parking brake once. No warning may stay on.', stuck: ['If a warning stays on, a shop has to look at it with a scan tool.'], view: brakeInsideRear },
    ],
  },
  pumpBrakes: {
    name: 'Check the brakes', safety: ['pumpFirst'],
    steps: [
      { part: 'brakeBooster', do: 'Before you drive, press the brake pedal slowly several times until it is firm.', stuck: ['The first presses go far down. That is normal after new pads.', 'If it stays soft, there is air in the brakes. Don’t drive.'], view: reservoirView },
      { part: 'brakeReservoir', do: 'Check the brake fluid and top it up to MAX.', tools: ['funnel', 'rags'], specs: [['Fluid', 'DOT 3 from a sealed bottle']], view: reservoirView },
    ],
  },
  tryBrakes: {
    name: 'Try the brakes', safety: ['pumpFirst'],
    steps: [
      { do: 'Take the blocks away from the wheels.' },
      { do: 'Try the brakes at walking speed. Then drive gently and brake softly for the first miles.', stuck: ['Hard stops with new pads can glaze them.'] },
    ],
  },
  // ---- spark plugs
  braceOff: {
    name: 'Take the motor generator brace off', safety: ['brace48'],
    steps: [
      { part: 'motorGeneratorCable', with: ['generatorBrace'], do: 'Open the clip that holds the 48 V cable to the brace.', tools: [], stuck: ['Leave the cable bolted to the motor generator. Only the clip comes off the brace.'], view: braceView },
      { part: 'generatorBraceBoltFront', do: 'Remove the bolt that holds the brace to the motor generator.', tools: ['sockets', 'ratchet', 'extension'], stuck: ['The left coils are under this brace. The right side is free.'], view: braceView, motion: { kind: 'pull', out: outward }, removes: ['generatorBraceBoltFront'] },
      { part: 'generatorBraceBoltsRear', do: 'Remove the bolts at the bridge and take the brace out.', tools: ['sockets', 'ratchet'], view: braceView, motion: { kind: 'pull', out: [[0.17, 0.17, 0], [1.6, 1.6, 0]] }, removes: ['generatorBraceBoltsRear', 'generatorBrace'] },
      { part: 'generatorBridgeNuts', do: 'Remove the three nuts and take the bridge off the valve cover.', tools: ['sockets', 'ratchet'], specs: [['Nuts', '3']], view: braceView, motion: { kind: 'pull', out: coilOut }, removes: ['generatorBridgeNuts', 'generatorBridge'] },
    ],
  },
  swapPlugs: {
    name: 'Replace the spark plugs, one cylinder at a time', safety: ['cold', 'openPlugs'], supplies: ['16 spark plugs', 'Dielectric grease'],
    steps: [
      { part: 'ignitionCoils', do: 'Unplug one ignition coil.', tools: [], specs: [['Coils', '8, one for each cylinder']], stuck: ['Slide the lock back first, then press the tab.', 'Do one cylinder from start to end before you open the next.', 'On the right side, take the air intake tube off if it is in the way.'], view: coilView },
      { part: 'ignitionCoilBolts', do: 'Loosen its two bolts. They stay in the coil.', tools: ['sockets', 'ratchet', 'extension'], view: coilView },
      { part: 'ignitionCoils', with: ['ignitionCoilBolts'], do: 'Blow the dirt away around the coil, then pull it straight up.', tools: ['airBlower', 'glasses'], stuck: ['Twist it a little if a boot sticks.'], view: coilView, motion: { kind: 'pull', out: coilOut }, removes: ['ignitionCoils', 'ignitionCoilBolts'] },
      { part: 'sparkPlugs', do: 'Blow out both plug wells. Then unscrew both plugs.', tools: ['airBlower', 'glasses', 'sparkSocket?', 'extension', 'ratchet'], specs: [['Plugs', '2 for each cylinder']], stuck: ['The engine must be cold. A warm aluminum head tears its threads.', 'If a plug turns hard, turn it back a little, then on.'], view: plugView, motion: { kind: 'pull', out: coilOut }, removes: ['sparkPlugs'] },
      { part: 'sparkPlugs', do: 'Look at the old plugs and keep them in order.', tools: [], specs: [['Good', 'Light tan, dry']], stuck: ['Wet with oil, black or white plugs tell you which cylinder has a problem.'], view: plugView },
      { part: 'sparkPlugs', do: 'Check the gap of the new plugs.', tools: ['gapGauge'], specs: [['Gap', '0.043 in (1.1 mm)']], stuck: ['Don’t use a plug that was dropped.'], view: plugView },
      { part: 'sparkPlugs', do: 'Lower each new plug into its well and screw it in by hand.', tools: ['sparkSocket?', 'extension'], stuck: ['Turn only the extension with your fingers. If it binds, take it out and start again.', 'Don’t let it drop. That closes the gap.'], view: plugView, motion: { kind: 'fit', out: coilOut }, fits: ['sparkPlugs'] },
      { part: 'sparkPlugs', do: 'Tighten both plugs.', tools: ['sparkSocket?', 'extension', 'torqueFt'], specs: [['Torque', '18 ft-lb (25 N·m)']], stuck: ['Too tight cracks the plug or closes the gap.'], view: plugView },
      { part: 'ignitionCoils', with: ['ignitionCoilBolts'], do: 'Put a little dielectric grease into both boots and push the coil down onto the plugs.', tools: [], view: coilView, motion: { kind: 'fit', out: coilOut }, fits: ['ignitionCoils', 'ignitionCoilBolts'] },
      { part: 'ignitionCoilBolts', do: 'Tighten its two bolts.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '80 in-lb (9 N·m)']], view: coilView },
      { part: 'ignitionCoils', do: 'Plug the coil in until it clicks. Then do the next cylinder the same way.', tools: [], specs: [['In all', '8 coils, 16 plugs']], view: coilView },
    ],
  },
  braceOn: {
    name: 'Fit the motor generator brace', safety: ['brace48'],
    steps: [
      { part: 'generatorBridge', with: ['generatorBridgeNuts'], do: 'Put the bridge on the valve cover and tighten its three nuts.', tools: ['sockets', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], view: braceView, motion: { kind: 'fit', out: coilOut }, fits: ['generatorBridge', 'generatorBridgeNuts'] },
      { part: 'generatorBrace', with: ['generatorBraceBoltFront', 'generatorBraceBoltsRear'], do: 'Hold the brace in place and start all its bolts by hand.', tools: [], view: braceView, motion: { kind: 'fit', out: [[0.17, 0.17, 0], [1.6, 1.6, 0]] }, fits: ['generatorBrace', 'generatorBraceBoltFront', 'generatorBraceBoltsRear'] },
      { part: 'generatorBraceBoltFront', do: 'Tighten the bolt at the motor generator first.', tools: ['sockets', 'extension', 'torqueFt'], specs: [['Torque', '18 ft-lb (25 N·m)']], view: braceView, motion: turnOn },
      { part: 'generatorBraceBoltsRear', do: 'Then tighten the bolts at the bridge.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '18 ft-lb (25 N·m)']], view: braceView },
      { part: 'motorGeneratorCable', with: ['generatorBrace'], do: 'Clip the 48 V cable back onto the brace.', tools: [], view: braceView },
    ],
  },
  tryEngine: {
    name: 'Try the engine', safety: ['running', 'outside'],
    steps: [
      { part: 'airIntakeClamps', do: 'If you loosened a clamp of the intake tube, push the tube all the way on and tighten the clamp.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '35 in-lb (4 N·m)']], stuck: ['A loose tube lets dust into the engine.'], view: boxView },
      { part: 'engineCover', do: 'Take all tools out of the engine bay and start the engine. It must idle smoothly, with no warning light.', stuck: ['If it shakes, stop it. A coil isn’t plugged in or not pushed down all the way.'], view: { from: [6, 19.254, 9], at: [0, 10.754, -1] } },
    ],
  },
  // ---- transmission
  drainTransmission: {
    name: 'Drain the transmission', safety: ['oilHot', 'oilSkin', 'liftLevel'],
    steps: [
      { part: 'frame', do: 'Raise the truck level on a lift, with all four wheels at least 8 in (20 cm) off the ground.', tools: ['lift'], stuck: ['The wheels turn during the level check at the end. If you have no lift, have a shop do this job.'], view: railView },
      { part: 'transmissionFillPlug', do: 'Loosen the fill plug one turn and leave it in.', tools: ['sockets', 'hexBits?', 'ratchet', 'glasses'], specs: [['Where', 'Right side of the transmission, toward the rear']], stuck: ['If it won’t open, stop here. You could not fill the transmission.'], view: transFill, motion: turnOff },
      { part: 'transmissionDrainPlug', do: 'Put the drain pan under the drain plug, take the plug out and let the fluid drain.', tools: ['oilDrainPan', 'sockets', 'hexBits?', 'ratchet', 'gloves', 'glasses'], stuck: ['The plug and the pan are plastic. Turn it straight and gently.', 'A good part of the fluid stays in the converter and the cooler.', 'The filter is part of the pan. To change it, the front exhaust pipe has to come down first.'], view: panView, motion: { kind: 'pull', out: [[0, -0.14, 0], [0, -2.2, 0]] }, removes: ['transmissionDrainPlug'] },
      { part: 'transmissionDrainPlug', do: 'Screw the plug in and tighten it. Measure how much fluid came out.', tools: ['sockets', 'hexBits?', 'torqueIn', 'measuringJug'], specs: [['Torque', '80 in-lb (9 N·m)']], view: panView, motion: { kind: 'fit', out: [[0, -0.14, 0], [0, -2.2, 0]] }, fits: ['transmissionDrainPlug'] },
    ],
  },
  fillTransmission: {
    name: 'Fill the transmission and check the level', safety: ['liftLevel', 'wheelsTurn', 'outside'], supplies: ['Mopar ZF 8&9 Speed ATF, a little more than what came out'],
    steps: [
      { part: 'transmissionFillPlug', do: 'Take the fill plug out and pump in as much new fluid as came out.', tools: ['sockets', 'hexBits?', 'ratchet', 'fluidPump'], specs: [['Fluid', 'Mopar ZF 8&9 Speed ATF or equal, nothing else']], stuck: ['ATF+4 ruins this transmission.'], view: transFill, motion: { kind: 'pull', out: [[-0.4, 0, 0], [-1.8, 0, 0]] }, removes: ['transmissionFillPlug'] },
      { part: 'frame', do: 'Lower the lift just far enough to get in.', tools: ['lift'], specs: [['Wheels', 'At least 8 in (20 cm) off the ground']], view: railView },
      { do: 'Start the engine in Park and leave it running.', specs: [['Fluid temperature', '86 to 122°F (30 to 50°C)']], stuck: ['The instrument cluster shows the transmission temperature.', 'The engine must keep running until the level is right.'] },
      { part: 'frame', do: 'Get out and raise the lift until you can reach the fill plug.', tools: ['lift'], stuck: ['The truck must hang level again.'], view: railView },
      { part: 'transmissionFillPlug', do: 'Pump in more fluid until it trickles out of the hole.', tools: ['fluidPump', 'helper', 'glasses', 'gloves'], view: transFill },
      { part: 'transmissionFillPlug', do: 'Screw the plug in.', tools: ['gloves'], view: transFill, motion: { kind: 'fit', out: [[-0.4, 0, 0], [-1.8, 0, 0]] }, fits: ['transmissionFillPlug'] },
      { part: 'frame', do: 'Send everyone away from the truck. Lower the lift just far enough to get in.', tools: ['lift'], specs: [['Wheels', 'At least 8 in (20 cm) off the ground']], view: railView },
      { do: 'Switch the stability control (ESC) off.' },
      { do: 'Hold the brake and release the parking brake.', stuck: ['It may set itself when you shift to Park. To release it, press the brake pedal and push the switch down.'] },
      { do: 'Hold the brake. Shift to Reverse for five seconds, then to Drive for five seconds.', specs: [['Each gear', '5 seconds']] },
      { do: 'Let the brake go, speed up gently to 2nd gear and hold it for five seconds. Then brake and shift to Neutral.' },
      { do: 'Hold 2,000 rpm for five seconds, let the engine idle and shift to Park.', specs: [['Engine speed', '2,000 rpm for 5 seconds']] },
      { do: 'Read the transmission temperature in the instrument cluster before you get out.', specs: [['Fluid temperature', '86 to 122°F (30 to 50°C)']], stuck: ['If it is hotter, stop the engine and let it cool. Then start the engine again and go on from there.'] },
      { part: 'frame', do: 'Leave the engine idling in Park and get out. When all wheels stand still, raise the lift until you can reach the fill plug.', tools: ['lift'], stuck: ['The truck must hang level again.'], view: railView },
      { part: 'transmissionFillPlug', do: 'With the engine idling, take the plug out. The fluid must stand at the edge of the hole.', tools: ['sockets', 'hexBits?', 'fluidPump', 'gloves', 'glasses'], specs: [['Fluid temperature', '86 to 122°F (30 to 50°C)']], stuck: ['Let extra fluid run out, or add some until it trickles.', 'If this takes long, the fluid gets too hot. Then screw the plug in, lower the lift, stop the engine and let it cool.'], view: transFill },
      { part: 'transmissionFillPlug', do: 'Screw the plug in and tighten it.', tools: ['sockets', 'hexBits?', 'torqueFt'], specs: [['Torque', '26 ft-lb (35 N·m)']], view: transFill, motion: turnOn },
      { part: 'frame', do: 'Send everyone away from the truck and lower it to the ground.', tools: ['lift'], stuck: ['The engine idles in Park until the truck is down.'], view: railView },
      { do: 'Set the parking brake and stop the engine.' },
    ],
  },
  // ---- axles and transfer case
  ...gearOil('frontAxleOil', 'front axle', 'frontAxleFillPlug', 'frontAxleDrainPlug', frontAxleView, { amount: '1.2 qt (1.1 L)', supply: 'Gear oil, 1.2 qt (1.1 L), SAE 75W-85 synthetic, GL-5', oil: [['Oil', 'SAE 75W-85 synthetic, GL-5']], torque: ['Torque', '26 ft-lb (35 N·m)'], level: wire, wire: true, stuck: wireHelp, out: [[0, 0, 0.2], [0, 0, 1.8]] }),
  ...gearOil('rearAxleOil', 'rear axle', 'rearAxleFillPlug', 'rearAxleDrainPlug', rearAxleView, { amount: '2.2 qt (2.1 L)', supply: 'Gear oil, 2.2 qt (2.1 L), synthetic, for your axle ratio', oil: [], pick: [['Oil for 3.21 or 3.55', 'SAE 75W-90 synthetic, MS-A0160'], ['Oil for 3.92, not Max Tow', 'SAE 75W-140 synthetic, MS-8985'], ['Limited slip', 'Add 3.4 oz (100 ml) of MS-10111 additive']], torque: ['Torque', '52 ft-lb (70 N·m)'], onWheels: true, limits: [['Only for', 'The standard axle, not the one of the Max Tow package']], level: wire, wire: true, pickHelp: ['The ratio is on the tag of the axle or on the build sheet of the truck.', 'The axle of the Max Tow package takes other oil and another torque. Don’t use these steps for it.'], stuck: wireHelp, out: [[-0.35, 0, 0.2], [-1.6, 0, 0.8]] }),
  ...gearOil('transferCaseOil', 'transfer case', 'transferCaseFillPlug', 'transferCaseDrainPlug', caseView, {
    amount: '1.8 qt (1.7 L)', word: 'fluid', plug: ['squareDrive?'], limits: [['Only for', 'Trucks with a 4WD AUTO setting']], supply: 'Transfer case fluid, 1.8 qt (1.7 L), Mobil Fluid LT (only for trucks with 4WD AUTO)', oil: [['Fluid', 'Mobil Fluid LT']], torque: ['Torque', '18 ft-lb (25 N·m)'],
    first: 'Look at the 4x4 buttons on the dash first. If none says 4WD AUTO, don’t use these steps. That transfer case takes another fluid, Shell Spirax S2 ATF A389, less of it, 1.4 qt (1.3 L), and another torque.',
    before: [
      { part: 'transferCaseSkidPlateBolts', do: 'Take out the four bolts of the skid plate under the transfer case.', tools: ['sockets', 'ratchet', 'glasses'], stuck: ['Hold the plate up when you take out the last bolt.', 'If a second plate covers the transmission, take that one off first.', 'No plate on your truck? Skip this step and the next one.'], view: plateView, motion: { kind: 'pull', out: down }, removes: ['transferCaseSkidPlateBolts'] },
      { part: 'transferCaseSkidPlate', do: 'Lower the skid plate and put it aside.', tools: ['workGloves'], view: plateView, motion: { kind: 'pull', out: [[0, -0.4, 0], [0, -4, 0]] }, removes: ['transferCaseSkidPlate'] },
    ],
    after: [
      { part: 'transferCaseSkidPlate', do: 'Hold the skid plate up in its place.', tools: ['workGloves'], view: plateView, motion: { kind: 'fit', out: [[0, -0.4, 0], [0, -4, 0]] }, fits: ['transferCaseSkidPlate'] },
      { part: 'transferCaseSkidPlateBolts', do: 'Fit the four bolts of the skid plate and tighten them.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '41 ft-lb (55 N·m)']], view: plateView, motion: { kind: 'fit', out: down }, fits: ['transferCaseSkidPlateBolts'] },
    ],
    level: 'Pump the new fluid in until it stands at the lower edge of the hole.', stuck: ['Wipe spilled fluid off the exhaust.'], out: behind,
  }),
};
