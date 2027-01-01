// Jobs that find the cause of a problem first. Their checks are in checks.js next to this file.
const bay = { area: 'bay', parts: [], procedures: [] };
export default {
  engineHot: {
    name: 'Engine runs hot or loses coolant', ...bay, files: ['cooling', 'engine_front'], part: 'radiator', view: { from: [-2.2, 16.154, 5.1], at: [0.8, 10.054, 3.3] },
    why: 'If the gauge climbs while you drive, pull over, turn the A/C off and let the engine idle. If it stays at H, turn the engine off and don’t drive on.',
    related: [['coolant', 'If the coolant is only old.']],
  },
  noStart: {
    name: 'Engine won’t start', ...bay, files: ['cooling', 'engine'], part: 'battery', view: { from: [2.2, 15.454, 2.6], at: [5.7, 11.554, -1.2] },
    related: [['jumpStart', 'If you already know that the battery is flat.'], ['battery12v', 'If the battery goes flat again and again.']],
  },
  brakeTrouble: {
    name: 'Brakes squeal, shake or feel wrong', ...bay, files: ['front_corner', 'rear_corner', 'steering', 'frame'], part: 'frontCaliper', view: { from: [16.5, 8.2, -7.5], at: [8.5, 4.8, -0.9] },
    why: 'Don’t drive if the pedal sinks to the floor, the red brake light stays on or metal grinds on metal.',
    related: [['frontPads', 'If you already know that the front pads are worn.'], ['rearPads', 'If you already know that the rear pads are worn.']],
  },
  highwayShake: {
    name: 'Truck shakes at highway speed', ...bay, files: ['base', 'driveline', 'frame'], part: 'tireFront', view: { from: [34, 16.254, 12], at: [4, 4.254, -16] },
    related: [['brakeTrouble', 'If it shakes only when you brake.'], ['tireRotation', 'If the tires are worn unevenly.']],
  },
  climateTrouble: {
    name: 'A/C or heater doesn’t work right', ...bay, area: 'cabin', files: ['dash', 'cooling'], part: 'climateControls', view: { from: [1.6, 14.854, -17], at: [0.2, 11.654, -8.6] },
    related: [['cabinAirFilter', 'If little air comes out of the vents.'], ['engineHot', 'If the engine gets hot too.']],
  },
  frontNoise: {
    name: 'Hum, clunk or click from the front', why: 'Don’t drive if the steering feels loose, a front wheel wobbles or the clunk is loud. Have the truck towed.', ...bay, files: ['front_corner', 'steering', 'driveline', 'frame'], part: 'frontHub', view: { from: [16.5, 8.2, -7.5], at: [8.5, 4.8, -0.9] },
    related: [['brakeTrouble', 'If you hear it only when you brake.'], ['highwayShake', 'If the truck shakes too.']],
  },
  stuckGear: {
    name: 'Transmission stays in one gear', ...bay, files: ['transmission', 'frame'], part: 'transmissionCase', view: { from: [6.5, -2.246, -17], at: [-0.5, 4.754, -11] },
    why: 'When the transmission finds a fault, it can hold one gear to protect itself. A restart may clear that.',
    related: [['transmissionFluid', 'If the fluid is due.']],
  },
};
