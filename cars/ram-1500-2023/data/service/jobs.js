// Regular service jobs. Their steps are in procedures.js next to this file.
const frontBrake = { area: 'bay', files: ['front_corner', 'steering', 'frame'], sides: true, view: { from: [16.5, 8.2, -7.5], at: [8.5, 4.8, -0.9] } };
const rearBrake = { area: 'trunk', files: ['rear_corner', 'steering', 'frame'], sides: true, view: { from: [16.5, 7.8, -44.5], at: [8.5, 4.1, -38] } };
const under = { area: 'bay', files: ['driveline', 'frame'] };
export default {
  oilChange: {
    name: 'Engine oil and filter', area: 'bay', files: ['engine'], part: 'oilFilter', parts: ['oilFilter'], view: { from: [-8.5, 2.854, 8.2], at: [-2.2, 6.054, 1.3] },
    procedures: ['drainEngineOil', 'swapOilFilter', 'fillEngineOil'],
  },
  engineAirFilter: { name: 'Engine air filter', area: 'bay', files: ['cooling'], part: 'airFilter', parts: ['airFilter'], view: { from: [-11.5, 18.254, 8], at: [-6.5, 11.054, 0.2] }, procedures: ['swapAirFilter'] },
  sparkPlugs: {
    name: 'Spark plugs', area: 'bay', files: ['engine', 'engine_front'], part: 'sparkPlugs', parts: ['sparkPlugs'], view: { from: [10.5, 16.754, 6], at: [2.8, 9.354, -1.1] },
    procedures: ['disconnectBattery', 'braceOff', 'swapPlugs', 'braceOn', 'connectBattery', 'tryEngine'],
  },
  frontPads: {
    name: 'Front brake pads', ...frontBrake, part: 'frontPadOuter', parts: ['frontPadInner', 'frontPadOuter'],
    procedures: ['raiseFront', 'frontCaliperOff', 'frontCaliperOn', 'lowerFront', 'pumpBrakes', 'tryBrakes'],
    related: [['frontRotors', 'If the rotors are too thin, grooved or cracked.'], ['rearPads', 'Check them at the same time.']],
  },
  frontRotors: {
    name: 'Front brake pads and rotors', ...frontBrake, part: 'frontRotor', parts: ['frontRotor', 'frontPadInner', 'frontPadOuter', 'frontAdapterBolts'],
    procedures: ['raiseFront', 'frontCaliperOff', 'frontRotorSwap', 'frontCaliperOn', 'lowerFront', 'pumpBrakes', 'tryBrakes'],
    related: [['frontPads', 'If the rotors are still good.']],
  },
  rearPads: {
    name: 'Rear brake pads', ...rearBrake, part: 'rearPadOuter', parts: ['rearPadInner', 'rearPadOuter'],
    procedures: ['brakeServiceMode', 'disconnectBattery', 'raiseRear', 'rearCaliperOff', 'rearCaliperOn', 'lowerRear', 'connectBattery', 'endServiceMode', 'pumpBrakes', 'tryParkingBrake', 'tryBrakes'],
    related: [['rearRotors', 'If the rotors are too thin, grooved or cracked.'], ['frontPads', 'Check them at the same time.']],
  },
  rearRotors: {
    name: 'Rear brake pads and rotors', ...rearBrake, part: 'rearRotor', parts: ['rearRotor', 'rearPadInner', 'rearPadOuter', 'rearAdapterBolts'],
    procedures: ['brakeServiceMode', 'disconnectBattery', 'raiseRear', 'rearCaliperOff', 'rearRotorSwap', 'rearCaliperOn', 'lowerRear', 'connectBattery', 'endServiceMode', 'pumpBrakes', 'tryParkingBrake', 'tryBrakes'],
    related: [['rearPads', 'If the rotors are still good.']],
  },
  transmissionFluid: { name: 'Transmission fluid', area: 'bay', files: ['transmission', 'frame'], part: 'transmissionPan', parts: [], view: { from: [6.5, -2.246, -17], at: [-0.5, 4.754, -11] }, procedures: ['drainTransmission', 'fillTransmission'] },
  frontAxleFluid: { name: 'Front axle oil', ...under, part: 'frontAxleHousing', parts: [], view: { from: [2, 4.454, 8.5], at: [2.2, 4.054, 1.1] }, procedures: ['frontAxleOil'], related: [['rearAxleFluid', 'Often done at the same time.'], ['transferCaseFluid', 'Often done at the same time.']] },
  rearAxleFluid: { name: 'Rear axle oil', ...under, area: 'trunk', part: 'rearAxleCover', parts: [], view: { from: [-7.5, 2.054, -29], at: [-0.7, 4.054, -36.4] }, procedures: ['rearAxleOil'], related: [['frontAxleFluid', 'Often done at the same time.']] },
  transferCaseFluid: { name: 'Transfer case fluid', ...under, files: ['driveline', 'frame', 'underbody'], part: 'transferCase', parts: [], view: { from: [6.5, 2.454, -24.5], at: [1.8, 5.254, -17.1] }, procedures: ['transferCaseOil'], related: [['frontAxleFluid', 'Often done at the same time.']] },
};
