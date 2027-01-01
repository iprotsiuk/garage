// Everyday jobs: battery, lights, wheels, brake fluid, coolant and the small things of the cab. Their steps are in procedures.js next to this file.
const bay = { area: 'bay', files: ['cooling'] };
const hot = { area: 'bay', files: ['cooling', 'engine_front', 'transmission'], view: { from: [-2.2, 16.154, 5.1], at: [0.8, 10.054, 3.3] } };
const four = { area: 'bay', files: ['base', 'frame'] };
export default {
  battery12v: {
    name: '12 V battery', ...bay, part: 'battery', parts: ['battery'], view: { from: [2.2, 15.454, 2.6], at: [5.7, 11.554, -1.2] },
    procedures: ['disconnectBattery', 'swapBattery', 'connectBattery', 'tryBattery'],
    related: [['jumpStart', 'If the truck only has to start once more.']],
  },
  jumpStart: {
    name: 'Jump-start', ...bay, part: 'batteryClampPositive', parts: [], view: { from: [2.2, 15.454, 2.6], at: [5.7, 11.554, -1.2] },
    procedures: ['jumpCablesOn', 'jumpCablesOff'],
    related: [['battery12v', 'If the battery goes flat again.']],
  },
  coolant: {
    name: 'Coolant', ...bay, part: 'radiator', parts: [], view: { from: [-1.6, 16.254, 2.4], at: [-3.8, 11.654, 5] }, why: 'Due after 10 years or 150,000 miles (240,000 km), whichever comes first.',
    procedures: ['parkTruck', 'drainCoolant', 'fillCoolant'],
    related: [['thermostat', 'The coolant has to come out for it too.'], ['radiatorHoses', 'The coolant has to come out for them too.']],
  },
  thermostat: {
    name: 'Thermostat', ...hot, part: 'thermostatHousing', parts: [],
    procedures: ['parkTruck', 'disconnectBattery', 'drainCoolant', 'swapThermostat', 'connectBattery', 'fillCoolant'],
    related: [['radiatorHoses', 'If a hose is soft, swollen or cracked.']],
  },
  radiatorHoses: {
    name: 'Radiator hoses', ...hot, part: 'radiatorHoseUpper', parts: ['radiatorHoseUpper', 'radiatorHoseLower'],
    procedures: ['parkTruck', 'disconnectBattery', 'drainCoolant', 'radiatorHosesOff', 'radiatorHosesOn', 'connectBattery', 'fillCoolant'],
    related: [['thermostat', 'It sits at the end of the upper hose.']],
  },
  brakeFluid: {
    name: 'Brake fluid', area: 'bay', files: ['steering', 'front_corner', 'rear_corner', 'frame'], part: 'brakeReservoir', parts: [], view: { from: [10, 17.254, 3], at: [3.6, 12.254, -1.2] },
    procedures: ['raiseAll', 'bleedBrakes', 'lowerAll', 'pumpBrakes', 'tryBrakes'],
    related: [['frontPads', 'Look at the pads while the wheels are off.'], ['rearPads', 'Look at the pads while the wheels are off.']],
  },
  flatTire: {
    name: 'Flat tire', area: 'trunk', files: ['hitch_spare', 'base', 'frame'], sides: true, part: 'spareTire', parts: [], view: { from: [15, 7.254, -60], at: [1.5, 4.454, -43.5] }, procedures: [],
    related: [['tireRotation', 'If the tires are worn unevenly.']],
  },
  tireRotation: {
    name: 'Tire rotation', ...four, part: 'tireFront', parts: [], view: { from: [34, 16.254, 12], at: [4, 4.254, -16] }, why: 'Do it with every oil change, or sooner if the tires start to wear unevenly.',
    procedures: ['lookAtTires', 'raiseAll', 'rotateTires', 'lowerAll', 'setTirePressure'],
    related: [['flatTire', 'If a tire loses air.'], ['oilChange', 'Due at the same time.']],
  },
  headlightUnit: {
    name: 'Headlight', area: 'bay', files: ['front_end', 'body'], sides: true, part: 'headlight', parts: ['headlight'], view: { from: [15, 13.254, 20], at: [7.2, 10.154, 7] },
    why: 'An LED headlight has no bulbs. If it goes dark, look at its plug first. If that is fine, the whole light is replaced.',
    procedures: ['parkTruck', 'disconnectBattery', 'frontTrimOff', 'grilleOff', 'swapHeadlight', 'grilleOn', 'frontTrimOn', 'connectBattery', 'tryFrontLights', 'aimHeadlight'],
    related: [['fogLightUnit', 'If a fog light is dark too.']],
  },
  fogLightUnit: {
    name: 'Fog light', area: 'bay', files: ['front_end', 'body'], sides: true, part: 'fogLight', parts: ['fogLight'], view: { from: [14, 7.254, 18], at: [8.1, 6.154, 7.4] },
    why: 'An LED fog light has no bulb. The whole light is replaced.',
    procedures: ['parkTruck', 'disconnectBattery', 'raiseFront', 'splashShieldOff', 'swapFogLight', 'splashShieldOn', 'lowerFront', 'connectBattery', 'tryFrontLights', 'aimFogLight'],
    related: [['headlightUnit', 'If a headlight is dark too.']],
  },
  taillightUnit: {
    name: 'Taillight', area: 'trunk', files: ['body'], sides: true, part: 'taillight', parts: ['taillight'], view: { from: [15, 13.754, -57], at: [8.9, 11.454, -47.4] },
    why: 'An LED taillight has no bulbs. The whole light is replaced.',
    procedures: ['openTailgate', 'disconnectBattery', 'taillightOff', 'swapTaillight', 'taillightOn', 'connectBattery', 'tryRearLights', 'resetBlindSpot'],
    related: [['highBrakeLight', 'If the light at the top of the cab is dark.']],
  },
  highBrakeLight: {
    name: 'High brake light', area: 'trunk', files: ['body'], part: 'stopLight', parts: ['stopLight'], view: { from: [3.5, 21.754, -36.5], at: [0, 18.554, -27.9] },
    why: 'The light is replaced as one piece.',
    procedures: ['disconnectBattery', 'swapHighBrakeLight', 'connectBattery', 'tryRearLights', 'resetCameraMirror'],
    related: [['taillightUnit', 'If a taillight is dark.']],
  },
  cabinAirFilter: {
    name: 'Cabin air filter', area: 'cabin', files: ['cabin_air', 'dash'], part: 'cabinFilter', parts: ['cabinFilter'], view: { from: [-2.6, 13.454, -15.2], at: [-6.2, 11.154, -6.6] },
    why: 'Only some of these trucks have this filter. Change it once a year or when little air comes out of the vents.',
    procedures: ['disconnectBattery', 'swapCabinFilter', 'connectBattery', 'tryBlower'],
  },
  wiperBlades: {
    name: 'Wiper blades', area: 'bay', files: ['body'], part: 'wiperBlade', parts: ['wiperBlade', 'wiperBladePassenger'], view: { from: [5, 21.254, 6], at: [0, 14.754, -4.6] },
    procedures: ['swapWiperBlades'],
  },
};
