// Reusable blocks of steps: id: { name, safety: ['id'], supplies: ['...'], steps: [{ part, do, tools, specs, stuck, view, motion, removes, fits }] }. Example: data/battery/procedures.js
import service from './service/procedures.js';
import everyday from './everyday/procedures.js';
import causes from './causes/procedures.js';
// The front of the engine, from between the headlights
export const front = { from: [2.4, 10.654, 12.6], at: [0.9, 8.654, 2.3] };

const batteryView = { from: [2.2, 15.454, 2.6], at: [5.7, 11.554, -1.2] };
const springView = { from: [3.6, 10.054, 8.4], at: [2.0, 9.154, 2.3] }, hydraulicView = { from: [2.4, 8.654, 7.6], at: [1.4, 8.154, 2.3] }, stopView = { from: [2.6, 9.454, 6.8], at: [1.6, 8.754, 2.0] };
const strutView = { from: [2.0, 9.554, 7.6], at: [1.2, 8.954, 2.3] }, springBoltView = { from: [3.0, 8.954, 6.8], at: [2.2, 8.654, 2.3] };
const crankView = { from: [1.8, 8.054, 9.0], at: [0, 7.254, 2.7] }, pumpView = { from: [1.6, 9.654, 9.6], at: [-0.1, 7.854, 2.7] };
const off = [[0, 0.04, 0.68], [0, 0.6, 3.2]], bolt = [[0, 0.02, 0.38], [0, 0.4, 2.2]];
const toFront = [0, 0.054, 0.999];
// clockwise as seen from the front, away from the belt
const springArm = deg => ({ pivot: [2.25, 8.554, 2.0], axis: toFront, deg }), hydraulicArm = deg => ({ pivot: [2.05, 7.794, 2.0], axis: toFront, deg });
const springOff = { parts: ['beltTensionerSpring'], ...springArm(-14) }, springHome = { parts: ['beltTensionerSpring'], ...springArm(0) };
const clockwise = ['Direction', 'Clockwise, seen from the front'];
const slowly = 'Hold the handle until the tensioner has stopped moving. Never let it snap back.';

// the spring tensioner, held back by a pin and set free again
const lockSpring = [
  { part: 'beltTensionerSpring', do: 'Turn the spring tensioner away from the belt until it stops. Hold it there.', tools: ['beltTool', 'glasses'], specs: [clockwise, ['Tool goes on', 'Bolt in the middle of its pulley']], stuck: ['Don’t turn the bolt in the lower, round end. It holds the tensioner.'], view: springView, motion: { kind: 'swing', ...springArm(-14), stay: true } },
  { part: 'beltTensionerSpring', do: 'Push the pin into the locking hole at the bottom of the tensioner. Then let go slowly.', tools: ['lockPin'], specs: [['Pin', '5/32 in drill bit or 9/64 in hex key'], ['Locking hole', 'At the lower edge of the round body']], stuck: ['Make sure that the pin holds before you let go.'], view: springBoltView, pose: springOff },
];
const freeSpring = { part: 'beltTensionerSpring', do: 'Turn the spring tensioner a little and pull the pin out. Then let it come back slowly against the belt.', tools: ['beltTool'], specs: [clockwise, ['Tool goes on', 'Bolt in the middle of its pulley']], stuck: [slowly, 'Don’t turn the bolt in the lower, round end. It holds the tensioner.'], view: springView, pose: springHome };
const seated = { part: 'accessoryBelt', do: 'Look at every pulley. All ribs must sit in the grooves.', tools: ['flashlight'], stuck: ['One groove off is enough to make noise and ruin the belt.'], view: front };

export default {
  ...service,
  ...everyday,
  ...causes,
  disconnectBattery: {
    name: 'Disconnect the battery', safety: ['cold', 'batterySpark'],
    steps: [
      { part: 'battery', with: ['batteryClampNegative', 'batteryClampPositive'], do: 'Shift to Park, turn the ignition off and open the hood. Keep the key fob out of the truck.', view: batteryView },
      { part: 'batterySensorNut', with: ['battery', 'batteryClampNegative', 'batterySensor'], do: 'Undo the nut that holds the cable to the sensor on the negative clamp.', tools: ['sockets', 'ratchet'], stuck: ['The clamp stays on the battery post. Only the cable comes off.', 'If the whole clamp has to come off, unplug its sensor first.'], view: batteryView },
      { part: 'batteryGroundTerminal', with: ['battery', 'batteryClampNegative', 'batterySensor'], do: 'Lift the cable off the sensor and tuck it away, so that it can’t spring back.', tools: [], specs: [['Turned off', '12 V and 48 V']], view: batteryView },
    ],
  },
  connectBattery: {
    name: 'Connect the battery', safety: ['batterySpark'],
    steps: [
      { part: 'batterySensorNut', with: ['battery', 'batteryClampNegative', 'batterySensor', 'batteryGroundTerminal'], do: 'Put the negative cable back on the sensor and tighten its nut.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '62 in-lb (7 N·m)']], stuck: ['Hold the sensor still while you tighten, so that its plug doesn’t turn into the battery.', 'Don’t overtighten the nut. The stud or the sensor breaks.', 'If you took the whole clamp off, push it all the way down on the post and tighten it first. Plug the sensor back in last.'], view: batteryView },
    ],
  },
  removePumpBelt: {
    name: 'Remove the water pump belt', safety: ['power48', 'pumpBeltOnce'],
    steps: [
      { part: 'waterPumpBelt', do: 'Hook the stretch belt tool onto the front edge of the crankshaft pulley, under the belt.', tools: ['stretchTool', 'flashlight'], specs: [['Place', 'Driver’s side, where the belt comes down onto the pulley']], stuck: ['Follow the instructions of your tool.', 'Never pry the belt off with a screwdriver. That damages the pulley.'], view: crankView },
      { part: 'crankPulleyBolt', do: 'Turn the crankshaft slowly by its bolt until the tool pushes the belt off the pulley.', tools: ['sockets', 'halfBar'], specs: [clockwise], stuck: ['Turn it clockwise only. The other way can loosen the bolt.', 'Keep fingers away from the belt and the tool.'], view: crankView, motion: { kind: 'turn', deg: -90 } },
      { part: 'waterPumpBelt', do: 'Take the belt off the water pump and throw it away.', tools: [], specs: [['Reuse', 'No, fit a new one']], view: pumpView, motion: { kind: 'pull', out: off }, removes: ['waterPumpBelt'] },
    ],
  },
  checkPump: {
    name: 'Check the water pump', safety: ['power48'],
    steps: [
      { part: 'waterPump', do: 'Turn the water pump pulley by hand and try to rock it.', tools: [], specs: [['Good', 'Turns smoothly, no play']], stuck: ['If it is rough, loose or wet, have the pump replaced before you fit the new belt.', 'Don’t start the engine without this belt. If a shop does the work, have the truck towed.'], view: pumpView },
    ],
  },
  removeMainBelt: {
    name: 'Remove the main belt', safety: ['power48', 'springBack'],
    steps: [
      { part: 'accessoryBelt', do: 'Take a picture of how the belt runs around the pulleys.', tools: ['phone', 'chalk'], stuck: ['If this belt may go back on, mark its running direction on its smooth back with chalk.'], view: front },
      ...lockSpring,
      { part: 'beltTensionerStopBolts', do: 'Remove the two bolts of the tensioner stop.', tools: ['sockets', 'ratchet', 'extension'], specs: [['Bolts', '2']], view: stopView, motion: { kind: 'pull', out: bolt }, removes: ['beltTensionerStopBolts'] },
      { part: 'beltTensionerStop', do: 'Take the stop out.', tools: [], stuck: ['The bolts belong at the top. If they were at the bottom, the stop was upside down, and that makes the belt squeal or slip. Fit it the right way up later.'], view: stopView, motion: { kind: 'pull', out: off }, removes: ['beltTensionerStop'] },
      { part: 'beltTensionerHydraulic', do: 'Put the breaker bar into the square hole of the hydraulic tensioner. Turn it slowly and hold it.', tools: ['halfBar'], specs: [clockwise, ['Drive', '1/2 in only'], ['Square hole', 'In the arm, just below its pulley']], stuck: ['Don’t use any other tool on it. That damages the tensioner.'], view: hydraulicView, motion: { kind: 'swing', ...hydraulicArm(-9), stay: true } },
      { part: 'accessoryBelt', do: 'Slip the belt off the pulleys.', tools: ['helper'], stuck: ['One of you holds the breaker bar, the other one takes off the belt.'], view: front, motion: { kind: 'pull', out: off }, removes: ['accessoryBelt'] },
      { part: 'beltTensionerHydraulic', do: 'Let the hydraulic tensioner come back slowly.', tools: ['halfBar'], stuck: [slowly], view: hydraulicView },
    ],
  },
  checkPulleys: {
    name: 'Clean and check the pulleys', safety: ['power48', 'springBack'],
    steps: [
      { part: 'motorGenerator', with: ['crankPulley', 'waterPump', 'acCompressor', 'beltTensionerHydraulic', 'beltTensionerSpring'], do: 'Clean the grooves of every pulley and wipe them dry.', tools: ['smallBrush', 'rags', 'flashlight'], stuck: ['If you find oil or coolant, fix the leak first. It ruins the new belts.', 'Never use belt dressing. It doesn’t cure the slip.'], view: front },
      { part: 'motorGenerator', with: ['acCompressor', 'waterPump', 'beltTensionerHydraulic', 'beltTensionerSpring'], do: 'Turn every pulley but the big one on the crankshaft by hand. Try to rock it.', tools: [], specs: [['Good', 'Turns smoothly, no play']], stuck: ['Replace what is rough, loose or noisy before you fit the belts.'], view: front },
      { part: 'beltTensionerHydraulic', with: ['beltTensionerStrut'], do: 'Turn the hydraulic tensioner slowly clockwise with the breaker bar and let it back slowly.', tools: ['halfBar'], specs: [['Good', 'Smooth and firm, strut dry'], ['Drive', '1/2 in only'], ['Square hole', 'In the arm, just below its pulley']], stuck: ['If it sticks, jerks, feels loose or leaks oil, replace it before you fit the belts.', slowly], view: hydraulicView, motion: { kind: 'swing', ...hydraulicArm(-9) } },
    ],
  },
  fitMainBelt: {
    name: 'Fit the main belt', safety: ['power48', 'springBack'],
    steps: [
      { part: 'accessoryBelt', do: 'If you fit a new main belt, hold it next to the old one. Length, width and number of ribs must be the same.', tools: [], stuck: ['Order it by your VIN. The engine without eTorque has another belt.', 'The old main belt can go back on if it is dry and not cracked, shiny or frayed. Fit it in the same running direction.'], view: front, fits: ['accessoryBelt'] },
      { part: 'accessoryBelt', do: 'Lay the belt around all pulleys but the one on the hydraulic tensioner.', tools: [], specs: [['Ribs on', 'Crankshaft, motor generator, A/C compressor'], ['Smooth back on', 'Both tensioners']], stuck: ['Compare it with your picture.'], view: front, motion: { kind: 'fit', out: off } },
      { part: 'beltTensionerHydraulic', do: 'Turn the hydraulic tensioner with the breaker bar and slip the belt over its pulley.', tools: ['halfBar', 'helper'], specs: [clockwise, ['Drive', '1/2 in only'], ['Square hole', 'In the arm, just below its pulley']], view: hydraulicView, motion: { kind: 'swing', ...hydraulicArm(-9), stay: true } },
      { part: 'beltTensionerHydraulic', do: 'Let the tensioner come back slowly against the belt.', tools: ['halfBar'], stuck: [slowly], view: hydraulicView },
      seated,
      { part: 'beltTensionerStop', do: 'Hold the tensioner stop in its place.', tools: [], specs: [['Which way up', 'Bolts at the top, foot down']], stuck: ['It also fits upside down. Then the belt squeals or slips.'], view: stopView, motion: { kind: 'fit', out: off }, fits: ['beltTensionerStop'] },
      { part: 'beltTensionerStopBolts', do: 'Fit its two bolts and tighten them.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '18 ft-lb (25 N·m)']], stuck: ['Start both by hand.'], view: stopView, motion: { kind: 'fit', out: bolt }, fits: ['beltTensionerStopBolts'] },
      freeSpring,
    ],
  },
  fitPumpBelt: {
    name: 'Fit the new water pump belt', safety: ['power48'], supplies: ['New water pump belt'],
    steps: [
      { part: 'waterPumpBelt', do: 'Lay the new belt around the water pump pulley.', tools: [], stuck: ['All ribs must sit in the grooves.'], view: pumpView, motion: { kind: 'fit', out: off }, fits: ['waterPumpBelt'] },
      { part: 'waterPumpBelt', do: 'Hook the tool onto the bottom of the crankshaft pulley and lay the belt around it.', tools: ['stretchTool'], stuck: ['Follow the instructions of your tool.'], view: crankView },
      { part: 'crankPulleyBolt', do: 'Turn the crankshaft slowly by hand until the belt has slipped onto the pulley.', tools: ['sockets', 'halfBar'], specs: [clockwise], stuck: ['If it jumps off, start again. Don’t force it with a screwdriver.', 'Keep fingers away from the belt and the tool.'], view: crankView, motion: { kind: 'turn', deg: -90 } },
      { part: 'waterPumpBelt', do: 'Take the tool out. Look at both pulleys: all ribs must sit in the grooves.', tools: ['flashlight'], view: pumpView },
    ],
  },
  turnStop: {
    name: 'Turn the tensioner stop around', safety: ['power48', 'springBack'],
    steps: [
      ...lockSpring,
      { part: 'beltTensionerStopBolts', do: 'Remove the two bolts of the tensioner stop.', tools: ['sockets', 'ratchet', 'extension'], specs: [['Bolts', '2']], stuck: ['If a bolt binds or the stop is under load, don’t force it. Tighten both bolts again to 18 ft-lb (25 N·m), pull the pin out as in the last step here, and have a shop turn the stop around.', 'The main belt can’t come off first: the stop has to be out for that.'], view: stopView, motion: { kind: 'pull', out: bolt }, removes: ['beltTensionerStopBolts'] },
      { part: 'beltTensionerStop', do: 'Turn the stop around, so that the bolt holes are at the top.', tools: [], specs: [['Which way up', 'Bolts at the top, foot down']], view: stopView, motion: { kind: 'fit', out: off } },
      { part: 'beltTensionerStopBolts', do: 'Fit both bolts and tighten them.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '18 ft-lb (25 N·m)']], view: stopView, motion: { kind: 'fit', out: bolt }, fits: ['beltTensionerStopBolts'] },
      seated,
      freeSpring,
    ],
  },
  removeHydraulicTensioner: {
    name: 'Remove the hydraulic tensioner', safety: ['power48'],
    steps: [
      { part: 'beltTensionerStrutBolt', do: 'Remove the bolt at the top of the strut.', tools: ['sockets', 'ratchet', 'extension'], view: strutView, motion: { kind: 'pull', out: bolt }, removes: ['beltTensionerStrutBolt'] },
      { part: 'beltTensionerPivotBolt', do: 'Hold the tensioner and remove its lower bolt.', tools: ['sockets', 'halfBar'], view: hydraulicView, motion: { kind: 'pull', out: bolt }, removes: ['beltTensionerPivotBolt'] },
      { part: 'beltTensionerHydraulic', with: ['beltTensionerStrut'], do: 'Take the tensioner out together with its strut.', tools: [], view: hydraulicView, motion: { kind: 'pull', out: off }, removes: ['beltTensionerHydraulic', 'beltTensionerStrut'] },
    ],
  },
  fitHydraulicTensioner: {
    name: 'Fit the hydraulic tensioner', safety: ['power48'],
    steps: [
      { part: 'beltTensionerHydraulic', with: ['beltTensionerStrut'], do: 'Hold the new tensioner in its place.', tools: [], stuck: ['Don’t use one that has been dropped. Its bearings are damaged.'], view: hydraulicView, motion: { kind: 'fit', out: off }, fits: ['beltTensionerHydraulic', 'beltTensionerStrut'] },
      { part: 'beltTensionerPivotBolt', do: 'Start both bolts by hand. Then tighten the lower one.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '74 ft-lb (100 N·m)']], view: hydraulicView, motion: { kind: 'fit', out: bolt }, fits: ['beltTensionerPivotBolt', 'beltTensionerStrutBolt'] },
      { part: 'beltTensionerStrutBolt', do: 'Tighten the bolt at the top of the strut.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '41 ft-lb (55 N·m)']], view: strutView, motion: { kind: 'turn', deg: -60 } },
    ],
  },
  removeSpringTensioner: {
    name: 'Remove the spring tensioner', safety: ['power48', 'springBack'],
    steps: [
      { part: 'beltTensionerSpringBolt', do: 'Leave the pin in. Remove the bolt in the middle of the lower, round end.', tools: ['sockets', 'ratchet', 'extension'], view: springBoltView, motion: { kind: 'pull', out: bolt }, removes: ['beltTensionerSpringBolt'] },
      { part: 'beltTensionerSpring', do: 'Take the tensioner out.', tools: [], view: springView, motion: { kind: 'pull', out: off }, removes: ['beltTensionerSpring'] },
    ],
  },
  fitSpringTensioner: {
    name: 'Fit the spring tensioner', safety: ['power48', 'springBack'],
    steps: [
      { part: 'beltTensionerSpring', do: 'Hold the new tensioner in its place. The pin on its back goes into the hole in the timing cover.', tools: [], stuck: ['If it doesn’t sit flat, the pin on its back isn’t in the hole.'], view: springView, motion: { kind: 'fit', out: off }, fits: ['beltTensionerSpring'] },
      { part: 'beltTensionerSpringBolt', do: 'Fit the bolt and tighten it.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '41 ft-lb (55 N·m)']], view: springBoltView, motion: { kind: 'fit', out: bolt }, fits: ['beltTensionerSpringBolt'] },
      { part: 'beltTensionerSpring', do: 'If the new one isn’t locked yet, turn it until it stops and push the pin into the locking hole.', tools: ['beltTool', 'lockPin'], specs: [clockwise, ['Tool goes on', 'Bolt in the middle of its pulley'], ['Locking hole', 'At the lower edge of the round body']], view: springBoltView, pose: springOff },
    ],
  },
  checkBelts: {
    name: 'Check the belts', safety: ['running', 'outside'],
    steps: [
      { part: 'accessoryBelt', with: ['waterPumpBelt'], do: 'Take all tools out of the engine bay. Then start the engine.', view: front },
      { part: 'accessoryBelt', with: ['waterPumpBelt'], do: 'Stand to the side and watch both belts for a minute. They must run straight and quietly.', tools: ['flashlight'], stuck: ['If a belt wanders or makes noise, stop the engine at once.'], view: front },
      { part: 'accessoryBelt', with: ['waterPumpBelt'], do: 'Turn the A/C on and off a few times and listen.', tools: ['helper'], view: front },
      { part: 'accessoryBelt', with: ['waterPumpBelt'], do: 'Stop the engine. Look once more that all ribs sit in the grooves.', tools: ['flashlight'], view: front },
    ],
  },
};
