// The transmission fluid flush: lifting the truck level, the pan and filter, the fill and level checks, and the exchange at the cooler line.
import { V, pull, fit, down } from '../views.js';

const under = V([-5, 1.5, -3], [0, 4.9, -6.8]), side = V([-4.5, 4.2, -3.5], [-1.4, 5.6, -5.6]), front = V([-3.5, 1.6, 8.5], [-2.26, 5.58, 3.9]);
const rail = V([17, 4, -9], [4.4, 5, -5.5]), axle = V([4, 2.2, -44], [3, 4.1, -36.5]), rearWheel = V([22, 7, -28], [9.2, 4.1, -36.7]);
const pedal = { area: 'cabin', view: V([1.4, 12.4, -11.5], [3.9, 8.6, -7.2]) }, dash = { area: 'cabin', view: V([1.5, 11, -12], [3.5, 8.8, -7.5]) }, key = { area: 'cabin', view: V([1.2, 12.5, -13.5], [3.46, 11, -9.86]) };
const retainers = V([-6.5, 4, -5.5], [-1.2, 5, -6.6]), bench = V([-19, 6.5, -1.5], [-14, .6, -7.4]), low = { parts: ['transmissionPan', 'transmissionPanMagnet', 'transmissionPanGasket'], move: [-14, -4.3, 0] };
const plugOut = [[-.16, .12, 0], [-1.6, 1.2, 0]];
const fluid = ['Fluid', 'Motorcraft MERCON LV only. No additives or cleaners'];
const tft = ['TFT', '206–215 °F (96.7–102 °C)'], idle = ['Idle', '600–750 rpm'];
const shift = { part: 'brakePedal', ...pedal, do: 'Start the engine. With your foot on the brake, hold the shifter in each position for about 5 seconds, then put it back in Park.', tools: ['helper'], specs: [['First', 'Parking brake on. Nobody under the truck or near its wheels'], idle, ['Go below', 'Only once it is back in Park']], stuck: ['The wheels in the air turn in gear. Keep everyone away from them and from the driveshafts.'], was: { brakePedal: [4.38, 9.7, -6.17] } };
const read = { part: 'transmissionLevelIndicator', fits: ['transmissionLevelIndicator'], pose: { parts: ['transmissionLevelIndicator'], move: [-.4, .3, 0] }, removes: ['transmissionLevelIndicator'], do: 'Pull the indicator out of the plug and wipe it. Dip it into the fill hole alone and read it, until two readings agree.', tools: ['rags', 'gloves', 'flashlight'], view: side, was: { transmissionLevelIndicator: [-0.94, 5.32, -5.5] } };
const plugIn = { part: 'transmissionFillPlug', with: ['transmissionLevelIndicator'], do: 'Push the indicator back into the plug. Screw the plug in and tighten it.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '26 ft-lb (35 N·m)']], view: side, motion: fit(plugOut), fits: ['transmissionFillPlug', 'transmissionLevelIndicator'], pose: { parts: ['transmissionLevelIndicator'], move: [0, 0, 0] }, was: { transmissionFillPlug: [-1.34, 5.62, -5.5] } };
const plugOff = { part: 'transmissionFillPlug', with: ['transmissionLevelIndicator'], do: 'Wipe around the fill plug and unscrew it, with the level indicator in it.', tools: ['sockets', 'ratchet', 'rags', 'gloves'], stuck: ['The exhaust runs close to the plug. Keep your arm off it.'], view: side, motion: pull(plugOut), removes: ['transmissionFillPlug', 'transmissionLevelIndicator'], was: { transmissionFillPlug: [-1.34, 5.62, -5.5] } };
const plugHand = { part: 'transmissionFillPlug', with: ['transmissionLevelIndicator'], do: 'Screw the fill plug back in by hand, with the level indicator in it.', tools: [], view: side, motion: fit(plugOut), fits: ['transmissionFillPlug', 'transmissionLevelIndicator'], was: { transmissionFillPlug: [-1.34, 5.62, -5.5] } };
const pump = (...specs) => ({ part: 'transmission', do: 'Pump fluid in through the fill hole with the fill tube.', tools: ['fillTube', 'fluidPump'], specs, view: side, was: { transmission: [-0.36, 6.3, -6.89] } });

export default {
  parkForTrans: {
    name: 'Get the truck ready', safety: ['exhaustHot'],
    steps: [
      { part: 'tireRear', do: 'Park on hard, level ground, shift to Park and set the parking brake. Let the exhaust cool.', view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
      { part: 'obdConnector', ...dash, do: 'Plug the scan tool into the diagnostic connector below the dash. Find the transmission fluid temperature on it.', tools: ['scanTool'], specs: [['Shows', 'TFT, the transmission fluid temperature']], was: { obdConnector: [3.2, 8.88, -8.62] } },
    ],
  },
  raiseLevel: {
    name: 'Raise the truck level on four stands', safety: ['stands', 'wheelsBlocked', 'runningBoards', 'exhaustHot'],
    steps: [
      { part: 'tireRear', do: 'Block both rear wheels in front and behind.', tools: ['chocks2'], view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
      { part: 'frame', do: 'Set the jack under the flat part of the frame rail just behind the front tire and lift.', tools: ['truckJack'], stuck: ['Never lift at a control arm, the steering, the engine or the transmission.'], view: rail, was: { frame: [0, 6.23, -19.6] } },
      { part: 'frame', do: 'Put a stand under each frame rail there and lower the front onto them.', tools: ['truckStands4', 'truckJack'], view: rail, was: { frame: [0, 6.23, -19.6] } },
      { part: 'rearAxle', do: 'Set the jack under the rear axle tube and lift until both rear wheels are off the ground. Leave the blocks in place.', tools: ['truckJack'], stuck: ['Keep the jack off the differential and its cover. The joint of the cover can leak afterward.'], view: axle, was: { rearAxle: [0, 4.07, -36.13] } },
      { part: 'rearAxle', do: 'Put a stand under each axle tube, next to the spring, and lower the truck onto them. Push against the truck: it must not move.', tools: ['truckStands4', 'truckJack'], specs: [['Height', 'The same at the front and the rear. The fluid level reads true only with the truck level']], view: axle, was: { rearAxle: [0, 4.07, -36.13] } },
      { part: 'tireRear', do: 'Take the wheel blocks away.', tools: ['chocks2'], view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
    ],
  },
  lowerLevel: {
    name: 'Lower the truck', safety: ['stands', 'wheelsBlocked'],
    steps: [
      { part: 'rearAxle', do: 'Lift the rear off its stands, take them away and lower it to the ground.', tools: ['truckJack'], view: axle, was: { rearAxle: [0, 4.07, -36.13] } },
      { part: 'tireRear', do: 'Block both rear wheels in front and behind.', tools: ['chocks2'], view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
      { part: 'frame', do: 'Lift the front off its stands, take them away and lower it to the ground.', tools: ['truckJack'], view: rail, was: { frame: [0, 6.23, -19.6] } },
      { part: 'tireRear', do: 'Take the wheel blocks away.', tools: ['chocks2'], view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
    ],
  },
  transShieldOff: {
    name: 'Take the transmission shield off', safety: ['stands'],
    steps: [{ part: 'transmissionShieldRetainers', with: ['transmissionShield'], do: 'Hold the shield, turn its four retainers a quarter turn and take it down.', tools: ['flat'], view: retainers, motion: pull(down), removes: ['transmissionShieldRetainers', 'transmissionShield'], was: { transmissionShieldRetainers: [0, 5.22, -6.97] } }],
  },
  transShieldOn: {
    name: 'Fit the transmission shield', safety: ['stands'],
    steps: [{ part: 'transmissionShieldRetainers', with: ['transmissionShield'], do: 'Hold the shield in place and turn its four retainers a quarter turn to lock them.', tools: ['flat'], view: retainers, motion: fit(down), fits: ['transmissionShield', 'transmissionShieldRetainers'], was: { transmissionShieldRetainers: [0, 5.22, -6.97] } }],
  },
  transPanOff: {
    name: 'Drain the fluid and take the pan off', safety: ['stands', 'hotFluid'],
    steps: [
      { part: 'transmissionPanBolts', do: 'Set a drain pan below. Remove all pan bolts but two at opposite corners, and loosen those two.', tools: ['oilDrainPan', 'sockets', 'extension', 'ratchet'], specs: [['Count', '21', 'check']], view: under, motion: pull(down), removes: ['transmissionPanBolts'], was: { transmissionPanBolts: [0, 5.24, -6.95] } },
      { part: 'transmissionPan', with: ['transmissionPanMagnet'], do: 'Hold the pan, take the last two bolts out and lower it level. Pour the fluid into the drain pan and let the case drip.', tools: ['sockets', 'oilDrainPan', 'gloves'], stuck: ['If the gasket sticks, push the pan sideways by hand. Never pry between the pan and the case.'], view: under, motion: pull(down), removes: ['transmissionPan', 'transmissionPanMagnet'], was: { transmissionPan: [0, 4.94, -6.95] } },
      { part: 'transmissionPanGasket', do: 'Take the gasket off the case.', tools: [], view: under, motion: pull(down), removes: ['transmissionPanGasket'], was: { transmissionPanGasket: [0, 5.21, -6.95] } },
      { part: 'transmissionMainControl', do: 'Dip a white paper towel in the old fluid and look at the stain. Smell it.', tools: ['tissue'], specs: [['Foamy pink', 'Coolant in the fluid. Check the engine cooling system'], ['Solid bits', 'Look at what lies in the pan']], view: under, was: { transmissionMainControl: [0, 5.1, -7.55] } },
    ],
  },
  transFilterSwap: {
    name: 'Replace the filter', safety: ['stands', 'hotFluid'], supplies: ['Transmission fluid filter with its seal, BL3Z-7A098-A (Motorcraft FT-188)'],
    steps: [
      { part: 'transmissionFilter', with: ['transmissionFilterSeal'], do: 'Pull the filter straight down out of the pump.', tools: ['oilDrainPan', 'gloves'], view: under, motion: pull(down), removes: ['transmissionFilter', 'transmissionFilterSeal'], was: { transmissionFilter: [0.15, 5.01, -6.05] } },
      { part: 'transmission', do: 'Look into the hole of the pump. If the old seal stayed in it, pull it out without scratching the case.', tools: ['flashlight', 'picks'], view: under, was: { transmission: [-0.36, 6.3, -6.89] } },
      { part: 'transmission', do: 'Check that the seal sits on the new filter. Wet it with fresh fluid.', tools: ['gloves'], specs: [fluid], view: under, was: { transmissionFilterSeal: [0.15, 5.2, -5.9] } },
      { part: 'transmissionFilter', with: ['transmissionFilterSeal'], do: 'Push the new filter straight up into the pump until it sits.', tools: ['gloves'], view: under, motion: fit(down), fits: ['transmissionFilter', 'transmissionFilterSeal'], was: { transmissionFilter: [0.15, 5.01, -6.05] } },
    ],
  },
  transPanOn: {
    name: 'Fit the pan', safety: ['stands'],
    steps: [
      { part: 'transmissionPanMagnet', with: ['transmissionPan'], do: 'Look at the bottom of the pan and at the magnet before you clean them.', tools: ['flashlight'], stuck: ['Much grit or metal chips mean wear inside. Have the transmission checked before you fill it.'], view: bench, fits: ['transmissionPan', 'transmissionPanMagnet'], pose: low, was: { transmissionPanMagnet: [0, 4.78, -8.2] } },
      { part: 'transmissionPan', with: ['transmissionPanMagnet'], do: 'Wipe the pan and the magnet clean. Put the magnet back in its place.', tools: ['lintCloth', 'rags'], view: bench, was: { transmissionPan: [0, 4.94, -6.95] } },
      { part: 'transmissionPanGasket', do: 'Put the gasket on the pan. Use a new one if it is torn, cut or hard.', tools: [], specs: [['New gasket', 'BL3Z-7A191-C', 'check']], view: bench, fits: ['transmissionPanGasket'], was: { transmissionPanGasket: [0, 5.21, -6.95] } },
      { part: 'transmissionPan', with: ['transmissionPanMagnet', 'transmissionPanGasket'], do: 'Lift the pan into place and start all bolts by hand.', tools: ['helper'], view: under, pose: { ...low, move: [0, 0, 0] }, was: { transmissionPan: [0, 4.94, -6.95] } },
      { part: 'transmissionPanBolts', do: 'Tighten the bolts in a crisscross pattern.', tools: ['sockets', 'extension', 'torqueIn'], specs: [['Torque', '80 in-lb (9 N·m)'], ['Order', 'Crisscross']], view: under, motion: fit(down), fits: ['transmissionPanBolts'], was: { transmissionPanBolts: [0, 5.24, -6.95] } },
    ],
  },
  transFillFirst: {
    name: 'Put the first fluid in', safety: ['stands', 'exhaustHot'], supplies: ['Motorcraft MERCON LV fluid, XT-10-QLVC: 3.5 qt (3.3 L) now, and what the exchanger needs. The whole transmission holds 13.0 qt (12.3 L)'],
    steps: [plugOff, pump(['Amount', '3.5 qt (3.3 L)'], fluid), plugHand],
  },
  transCheckCold: {
    name: 'Check the level cold', safety: ['stands', 'running', 'fumes', 'hotFluid'],
    steps: [
      shift,
      plugOff,
      { ...read, specs: [['TFT', '90–110 °F (32–43 °C)'], ['Level', 'In the cold range. Then the truck may be driven']], stuck: ['Too low: add 0.5 pt (0.24 L) at a time. Never drive with it low.'] },
      plugIn,
      { part: 'ignitionLock', ...key, do: 'Turn the engine off.', was: { ignitionLock: [3.46, 11, -9.86] } },
    ],
  },
  driveWarm: {
    name: 'Warm the fluid on a drive', safety: ['fumes'],
    steps: [
      { part: 'shiftLever', area: 'cabin', view: V([2, 15, -17], [.65, 9.6, -10.9]), do: 'Drive until the scan tool shows normal fluid temperature. This pushes the air out of the cooler and the torque converter.', tools: ['scanTool', 'helper'], specs: [tft], stuck: ['Let a helper read the scan tool. Keep your eyes on the road.'], was: { shiftLever: [0.65, 9.6, -10.9] } },
      { part: 'tireRear', do: 'Park on hard, level ground, shift to Park, set the parking brake and turn the engine off.', view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
    ],
  },
  transExchange: {
    name: 'Exchange the fluid at the cooler line', safety: ['stands', 'running', 'fumes', 'hotFluid'],
    steps: [
      { part: 'coolerLines', seeThrough: ['splashShield'], do: 'Below the radiator, find the return line, which brings the fluid back from the cooler.', tools: ['flashlight'], specs: [['Return line', 'The one from the upper fitting of the cooler in the radiator', 'check']], view: front, was: { coolerLines: [-2.07, 5.59, -0.58] } },
      { part: 'coolerLatches', seeThrough: ['splashShield'], do: 'Pull the secondary latches off the quick connectors.', tools: [], view: front, motion: pull([[0, .2, 0], [0, 1.6, 0]]), removes: ['coolerLatches'], was: { coolerLatches: [-2.26, 5.58, 3.9] } },
      { part: 'coolerLines', seeThrough: ['splashShield'], do: 'Free the quick connector of the return line with the tool and pull it apart.', tools: ['coolerTool', 'drainPan', 'gloves'], view: front, was: { coolerLines: [-2.07, 5.59, -0.58] } },
      { part: 'coolerLines', seeThrough: ['splashShield'], do: 'Connect the exchanger to the return line after the cooler, as its maker’s instructions say.', tools: ['exchanger'], specs: [['Before this, for best results', 'Backflush the cooler with a heated cooler line flusher, Ford 222-00007 or equal']], view: front, was: { coolerLines: [-2.07, 5.59, -0.58] } },
      { part: 'transmission', do: 'Start the engine and run the exchange, as the exchanger’s instructions say.', tools: ['exchanger', 'helper'], specs: [fluid], stuck: ['Keep the fluid hot. When it is cold, a valve in the case shuts off the cooler.'], view: side, was: { transmission: [-0.36, 6.3, -6.89] } },
      { part: 'coolerLines', seeThrough: ['splashShield'], do: 'Turn the engine off and take the exchanger off.', tools: ['drainPan', 'rags'], view: front, was: { coolerLines: [-2.07, 5.59, -0.58] } },
      { part: 'coolerLines', seeThrough: ['splashShield'], do: 'Push the return line into its connector until it clicks, and pull on it.', tools: [], stuck: ['Look at the O-rings in the connector first. Replace a damaged one.'], view: front, was: { coolerLines: [-2.07, 5.59, -0.58] } },
      { part: 'coolerLatches', seeThrough: ['splashShield'], do: 'Push the secondary latches onto both connectors.', tools: [], view: front, motion: fit([[0, .2, 0], [0, 1.6, 0]]), fits: ['coolerLatches'], was: { coolerLatches: [-2.26, 5.58, 3.9] } },
    ],
  },
  transCheckHot: {
    name: 'Check the level hot', safety: ['stands', 'running', 'fumes', 'hotFluid', 'exhaustHot'],
    steps: [
      shift,
      { part: 'obdConnector', ...dash, do: 'Read the fluid temperature on the scan tool, with the engine idling in Park.', tools: ['scanTool'], specs: [tft], stuck: ['Below the range, let the engine idle longer. After hard driving or towing, let the fluid cool into the range.'], was: { obdConnector: [3.2, 8.88, -8.62] } },
      plugOff,
      { ...read, specs: [['Read on', 'The dotted area B'], ['Level', 'At the upper end of the dotted area']], stuck: ['Never fill higher than that.'] },
      { ...pump(['Amount', '0.5 pt (0.24 L) at a time']), do: 'If it is low, pump fluid in through the fill hole and read again.', was: { transmission: [-0.36, 6.3, -6.89] } },
      { part: 'transmission', do: 'If the level is too high, pump fluid out through the fill hole.', tools: ['fluidPump', 'fillTube', 'oilDrainPan'], view: side, was: { transmission: [-0.36, 6.3, -6.89] } },
      plugIn,
      { part: 'transmissionPan', with: ['coolerTubeBlock'], do: 'Look for leaks at the pan, the fill plug and the cooler lines. Then turn the engine off.', tools: ['flashlight'], view: under, was: { transmissionPan: [0, 4.94, -6.95] } },
    ],
  },
  unplugScanTool: {
    name: 'Unplug the scan tool',
    steps: [{ part: 'obdConnector', ...dash, do: 'Unplug the scan tool from the diagnostic connector.', tools: [], was: { obdConnector: [3.2, 8.88, -8.62] } }],
  },
};
