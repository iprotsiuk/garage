const files = ['brakes', 'hydraulics', 'lift', 'base', 'liners', 'trunk', 'cabin', 'gate'];
export default {
  frontBrakes: { name: 'Front brake pads and rotors', area: 'car', files, part: 'frontBrakePads', parts: ['frontBrakePads'], view: { from: [15, 6, 8], at: [7.3, 3.2, .4] }, procedures: [], related: [['rearBrakes', 'Look at the rear pads too.']], was: { frontBrakePads: [7.37, 3.35, 0.94] } },
  rearBrakes: { name: 'Rear brake pads and rotors', area: 'car', files: [...files, 'rear'], part: 'rearBrakePads', parts: ['rearBrakePads'], view: { from: [15, 6, -35], at: [7.3, 3.2, -27.4] }, procedures: [], related: [['frontBrakes', 'Look at the front pads too.']], was: { rearBrakePads: [7.43, 3.58, -27.94] } },
};
