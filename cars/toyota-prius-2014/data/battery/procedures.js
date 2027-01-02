// Order of work, torques, the 60 seconds, and the idle learning: repair manual of the 2014 Prius, "Auxiliary Battery" and "Initialization". Starting and what is reset: owner's manual, "12-volt battery"
import liftgate from '../liftgate/procedures.js';

const { openLiftgate: { steps: openGate }, closeLiftgate: { steps: closeGate } } = liftgate;
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] }), torque = ['Torque', '48 in-lb (5.4 N·m)'];
const cargo = { from: [0, 20, -46], at: [0, 6.8, -30.6] }, corner = { from: [0.7, 12.6, -31.2], at: [-5.8, 5.9, -31.8] };
const minus = { from: [-2.1, 9.3, -31.4], at: [-5.7, 6.6, -32.7] }, plus = { from: [-2.65, 9.4, -33.4], at: [-5.4, 6.4, -31] }, foot = { from: [-2.05, 8.6, -34], at: [-4.75, 5.1, -31.9] }, outer = { from: [-3.65, 8.5, -30.9], at: [-6.7, 6.6, -32.1] }, vent = { from: [-2.85, 9, -28.9], at: [-5.45, 5.9, -30.9] }, panel = { from: [-2.8, 10.6, -28.6], at: [-6.2, 7.2, -32.9] };
const button = { from: [.2, 9.2, -10.6], at: [1.75, 8.1, -7.3] }, lever = { from: [2.6, 10.6, -12.6], at: [.2, 7.5, -8.9] }, feet = { from: [3.9, 7.6, -11.5], at: [4.1, 5.5, -5] };
const out = { floor: [[0, .7, 0], [0, 5, -2]], nut: [[0, .25, 0], [.6, .27, 0]], bin: [[0, .9, 0], [0, 5, -2]], cover: [[0, .2, 0], [2.2, 2.6, -.4]], board: [[.3, .2, .1], [2, 2.4, -.4]], panel: [[0, .03, .15], [1.4, 1.2, .8]], up: [[0, .35, 0], [.5, 1.6, -.3]], plug: [[0, 0, -.12], [.5, .35, -.15]], clamp: [[0, .15, 0], [2.2, .6, 0]], hose: [[0, 0, .16], [.9, .4, .5]], battery: [[.1, .25, .05], [3, .8, .35]] };
// the terminals swing up off their posts, each around the fixed end of its cable
const minusAt = deg => ({ parts: ['batteryNegative', 'batteryNegativeNut'], pivot: [-6.8, 5.75, -33.28], axis: [0, 0, 1], deg }), plusAt = on => [{ parts: ['batteryPositiveCable'], pivot: [-4.87, 4.84, -29.5], axis: [1, 0, 0], deg: on ? 0 : 12 }, { parts: ['batteryPositive', 'batteryPositiveNut', 'batteryPositiveCap'], pivot: [-5.47, 5.5, -30.42], axis: [1, 0, 0], deg: on ? 0 : 40, move: on ? [0, 0, 0] : [0, .18, .16] }], redLid = (deg, move = [0, 0, 0]) => ({ parts: ['batteryPositiveLid'], pivot: [-5.47, 6.8, -30.55], axis: [1, 0, 0], deg, move });
const clamp = ['batteryTempSensor'], locks = ['cargoLocks'];

export default {
  readyForBattery: { name: 'Turn the car off', safety: ['carOff'], steps: [
    { part: 'startButton', do: 'Press P, set the parking brake, and turn the car off.', tools: [], specs: [['Check', 'READY and the light on the POWER button are out']], stuck: ['If the battery is flat and the doors stay locked, take the mechanical key out of the remote and unlock the driver’s door with it.'], view: button, area: 'cabin', was: { startButton: [1.82, 8.08, -7.27] } },
  ] },
  openBatteryBay: { name: 'Open the cargo area', safety: ['hybridCovers'], steps: [
    ...openGate,
    { part: 'cargoLocks', do: 'Turn both locks of the large floor board to UNLOCK.', tools: [], view: cargo, was: { cargoLocks: [0, 7.09, -32.5] } },
    { part: 'cargoFloor', with: locks, do: 'Fold the large floor board and lift it out.', tools: [], view: cargo, motion: pull(...out.floor), removes: ['cargoFloor', ...locks], was: { cargoFloor: [0, 6.99, -30.21] } },
    { part: 'cargoBox', do: 'Lift the storage bin out.', tools: [], view: cargo, motion: pull(...out.bin), removes: ['cargoBox'], was: { cargoBox: [0.04, 6.14, -30.19] } },
    { part: 'batteryBoard', do: 'Lift the floor board out of the rear corner on the passenger’s side.', tools: [], view: corner, motion: pull(...out.board), removes: ['batteryBoard'], was: { batteryBoard: [-5.81, 7, -30.98] } },
    { part: 'batteryCover', do: 'Lift out the battery cover, the molded tray below that floor board.', tools: [], view: corner, motion: pull(...out.cover), removes: ['batteryCover'], was: { batteryCover: [-5.52, 5.86, -30.99] } },
  ] },
  disconnectBattery: { name: 'Disconnect the negative cable', safety: ['gateStaysOpen', 'batteryShort', 'negativeAtBattery', 'batteryGas'], steps: [
    { part: 'battery12', do: 'Wait until the car has been off for at least 60 seconds.', specs: [['Time', '60 seconds or more']], stuck: ['The radio is still saving its settings.'], view: corner, was: { battery12: [-5.84, 5.5, -31.93] } },
    { part: 'batteryNegative', with: ['batteryNegativeNut'], do: 'Loosen the nut of the negative (-) terminal and lift the terminal off its post. Keep it away from the post.', tools: ['wrench10', 'glasses'], specs: [['Order', 'First off, last on']], stuck: ['Twist the terminal to free it. Don’t pry against the post.'], view: minus, pose: minusAt(7), was: { batteryNegative: [-6.28, 6.17, -33.03] } },
  ] },
  disconnectPositive: { name: 'Disconnect the positive cable', safety: ['batteryShort'], steps: [
    { part: 'batteryPanel', do: 'Release the two claws of the side panel behind the battery and take the panel off.', tools: [], specs: [['Claws', '2']], view: panel, motion: pull(...out.panel), removes: ['batteryPanel'], was: { batteryPanel: [-6.2, 7.28, -32.94] } },
    { part: 'batteryPositiveLid', do: 'Flip the red cover of the positive (+) terminal open.', tools: [], view: plus, pose: redLid(130), was: { batteryPositiveLid: [-5.43, 6.72, -30.91] } },
    { part: 'batteryPositive', with: ['batteryPositiveNut'], do: 'Loosen the nut of the positive (+) terminal and lift the terminal off its post.', tools: ['wrench12'], stuck: ['Keep the free end of the wrench away from all metal.', 'Close the red cover again, so that the terminal can’t touch metal.'], view: plus, pose: [...plusAt(false), redLid(40, [0, -.04, 1.03])], was: { batteryPositive: [-5.22, 6.03, -30.87] } },
  ] },
  removeBattery: { name: 'Take the battery out', safety: ['batteryShort', 'batteryAcid'], steps: [
    { part: 'batteryClampBolt', do: 'Remove the bolt at the foot of the battery clamp.', tools: ['socket10', 'ratchet', 'extension'], view: foot, motion: pull(...out.up), removes: ['batteryClampBolt'], was: { batteryClampBolt: [-4.7, 4.9, -31.9] } },
    { part: 'batteryClampNut', do: 'Remove the nut at the outer end of the clamp.', tools: ['deepSocket10', 'ratchet'], view: outer, seeThrough: ['cargoSides'], motion: pull(...out.nut), removes: ['batteryClampNut'], was: { batteryClampNut: [-6.9, 6.63, -31.9] } },
    { part: 'batterySensorPlug', do: 'Press the tab and pull the connector off the temperature sensor.', tools: [], stuck: ['Pull on the connector, not on the wires.'], view: outer, seeThrough: ['cargoSides'], motion: pull(...out.plug), removes: ['batterySensorPlug'], was: { batterySensorPlug: [-6.82, 6, -32.67] } },
    { part: 'batteryClamp', with: clamp, do: 'Lift the clamp out with the sensor on it.', tools: [], stuck: ['It is metal. Keep it away from the positive (+) post.'], view: corner, motion: pull(...out.clamp), removes: ['batteryClamp', ...clamp], was: { batteryClamp: [-5.86, 5.8, -31.9] } },
    { part: 'batteryVentHose', do: 'Pull the vent hose out of the front end of the battery.', tools: [], stuck: ['Leave its lower end in the floor.'], view: vent, motion: pull(...out.hose), removes: ['batteryVentHose'], was: { batteryVentHose: [-5.37, 5.42, -31.04] } },
    { part: 'battery12', do: 'Hold both cables aside and lift the battery out. Keep it upright.', tools: ['workGloves'], specs: [['Weight', 'About 28 lb (12.7 kg)']], stuck: ['Lift it by its handle, if it has one, with a hand below it.'], view: corner, pose: minusAt(25), motion: pull(...out.battery), removes: ['battery12'], was: { battery12: [-5.84, 5.5, -31.93] } },
    { part: 'batteryTray', do: 'Look for rust and leaked acid where the battery stood. Wipe the place clean and dry.', tools: ['flashlight', 'rags', 'gloves', 'glasses'], view: corner, was: { batteryTray: [-5.94, 5.78, -30.99] } },
  ] },
  fitBattery: { name: 'Fit the new battery', safety: ['batteryVentGas', 'batteryShort', 'batteryAcid'], supplies: ['12-volt AGM battery, size S46B24R, with a port for the vent hose'], steps: [
    { part: 'battery12', do: 'Compare the new battery with the old one, then lower it in with its posts toward the middle of the car.', tools: ['workGloves'], specs: [['Size', 'S46B24R'], ['Positive (+) post', 'In front'], ['Negative (-) post', 'At the rear']], stuck: ['Leave the caps on the posts until the cables go on.', 'If it is higher or lower than the old one, the clamp can’t hold it. Exchange it.'], view: corner, motion: fit(...out.battery), fits: ['battery12'], was: { battery12: [-5.84, 5.5, -31.93] } },
    { part: 'batteryVentHose', do: 'Push the vent hose into the battery until it clicks.', tools: [], specs: [['Check', 'No kink in the hose']], stuck: ['If the plug doesn’t fit, the battery is the wrong one for this car.', 'Some batteries have a port at each end. Use the front one and leave the plug in the other.'], view: vent, motion: fit(...out.hose), fits: ['batteryVentHose'], was: { batteryVentHose: [-5.37, 5.42, -31.04] } },
    { part: 'batteryClamp', with: clamp, do: 'Lay the clamp across the battery, with its outer end on the stud.', tools: [], view: corner, pose: minusAt(7), motion: fit(...out.clamp), fits: ['batteryClamp', ...clamp], was: { batteryClamp: [-5.86, 5.8, -31.9] } },
    { part: 'batteryClampBolt', do: 'Start the bolt at the foot by hand, then tighten it.', tools: ['socket10', 'extension', 'torqueIn'], specs: [torque], view: foot, motion: fit(...out.up), fits: ['batteryClampBolt'], was: { batteryClampBolt: [-4.7, 4.9, -31.9] } },
    { part: 'batteryClampNut', do: 'Start the nut at the outer end by hand, then tighten it.', tools: ['deepSocket10', 'torqueIn'], specs: [torque, ['Check', 'The battery can’t move']], view: outer, seeThrough: ['cargoSides'], motion: fit(...out.nut), fits: ['batteryClampNut'], was: { batteryClampNut: [-6.9, 6.63, -31.9] } },
    { part: 'batterySensorPlug', do: 'Push the connector onto the temperature sensor until it clicks.', tools: [], view: outer, seeThrough: ['cargoSides'], motion: fit(...out.plug), fits: ['batterySensorPlug'], was: { batterySensorPlug: [-6.82, 6, -32.67] } },
  ] },
  connectPositive: { name: 'Connect the positive cable', safety: ['batteryShort'], steps: [
    { part: 'batteryPositive', with: ['batteryPositiveNut'], do: 'Push the positive (+) terminal all the way down on its post and tighten its nut.', tools: ['socket12', 'torqueIn'], specs: [torque], stuck: ['Keep the tool away from all metal.'], view: plus, pose: [...plusAt(true), redLid(130)], was: { batteryPositive: [-5.22, 6.03, -30.87] } },
    { part: 'batteryPositiveLid', do: 'Close the red cover.', tools: [], view: plus, pose: redLid(0), was: { batteryPositiveLid: [-5.43, 6.72, -30.91] } },
    { part: 'batteryPanel', do: 'Press the side panel back on until both claws catch.', tools: [], view: panel, motion: fit(...out.panel), fits: ['batteryPanel'], was: { batteryPanel: [-6.2, 7.28, -32.94] } },
  ] },
  connectBattery: { name: 'Connect the negative cable', safety: ['batteryShort', 'batteryGas'], steps: [
    { part: 'batteryNegative', with: ['batteryNegativeNut'], do: 'Push the negative (-) terminal all the way down on its post and tighten its nut.', tools: ['socket10', 'torqueIn'], specs: [torque, ['Check', 'Neither terminal turns by hand']], view: minus, pose: minusAt(0), was: { batteryNegative: [-6.28, 6.17, -33.03] } },
  ] },
  closeBatteryBay: { name: 'Close the cargo area', steps: [
    { part: 'batteryCover', do: 'Lay the battery cover back in. It goes in before the storage bin, which rests on its edge.', tools: [], view: corner, motion: fit(...out.cover), fits: ['batteryCover'], was: { batteryCover: [-5.52, 5.86, -30.99] } },
    { part: 'batteryBoard', do: 'Lay the floor board back in above it.', tools: [], view: corner, motion: fit(...out.board), fits: ['batteryBoard'], was: { batteryBoard: [-5.81, 7, -30.98] } },
    { part: 'cargoBox', do: 'Put the storage bin back.', tools: [], view: cargo, motion: fit(...out.bin), fits: ['cargoBox'], was: { cargoBox: [0.04, 6.14, -30.19] } },
    { part: 'cargoFloor', with: locks, do: 'Lay the large floor board back in.', tools: [], view: cargo, motion: fit(...out.floor), fits: ['cargoFloor', ...locks], was: { cargoFloor: [0, 6.99, -30.21] } },
    { part: 'cargoLocks', do: 'Turn both locks to LOCK.', tools: [], view: cargo, was: { cargoLocks: [0, 7.09, -32.5] } },
    ...closeGate,
  ] },
  afterBattery: { name: 'Start the car and set it up', safety: ['fumes'], steps: [
    { part: 'startButton', do: 'Press the POWER button once without the brake. Then press the brake pedal and the button again, and wait for READY.', tools: [], specs: [['Check', 'READY is lit']], stuck: ['If it doesn’t start, try once more. The first start after the battery was off can fail.', 'If the smart key doesn’t unlock the doors at first, use the remote’s buttons or the mechanical key.'], view: button, area: 'cabin', was: { startButton: [1.82, 8.08, -7.27] } },
    { part: 'shifter', do: 'Hold the brake pedal down and check that the car shifts into R, N, D, and B. Then press P.', tools: [], view: lever, area: 'cabin', was: { shifter: [0.17, 7.48, -8.91] } },
    { part: 'startButton', do: 'Drive until the engine is warm. Park outdoors, press P, turn the car off, and then on again to READY.', tools: [], specs: [['Coolant', '158°F (70°C) or more']], view: button, area: 'cabin', was: { startButton: [1.82, 8.08, -7.27] } },
    { part: 'pedals', do: 'In P, press the accelerator lightly until the engine starts, then let go. Wait until the engine stops by itself.', tools: [], specs: [['Time', 'About 1 minute, or 3 if the hybrid battery is low']], stuck: ['This teaches the engine its idle speed again. Until then the transaxle can rattle loudly.', 'If it still rattles, or the engine hardly ever stops for a few days, have a shop check the idle learning with a scan tool.'], view: feet, area: 'cabin', was: { pedals: [4.1, 5.5, -5.05] } },
    { part: 'dashboard', do: 'Set the clock and the display again. The trip meters and the average fuel use start from zero.', tools: [], stuck: ['The windows don’t need to be set up again.'], view: { from: [2, 11, -12], at: [1, 9, -6] }, area: 'cabin', was: { dashboard: [0, 9.65, -4.29] } },
  ] },
};
