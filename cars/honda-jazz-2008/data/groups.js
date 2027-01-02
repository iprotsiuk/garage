// Parts that belong together in the view.
// the bonnet, hinged at its rear edge
export const hood = { file: 'body', parts: ['bonnet'], pose: { pivot: [0, 9.89, -0.77], axis: [1, 0, 0], deg: -80 }, part: 'bonnet' };
// ---- doors and the tailgate, see js/opens.js
const door = (w, name, x, z, deg) => ({ id: w + 'Door', name, sides: true, nodes: [`${w}_door`, `${w}_window`, `${w}_door_handle`, `${w}_door_trim`], pose: { pivot: [x, 0, z], axis: [0, 1, 0], deg }, faces: [1, 0, 0], time: 1 });
export const opens = [
  door('front', 'Front door', 7.81, -4.49, -70),
  door('rear', 'Rear door', 7.77, -14.92, -68),
  { id: 'tailgate', name: 'Tailgate', nodes: ['tailgate', 'tailgate_glass', 'rear_wiper'], pose: { pivot: [0, 14.6, -26.95], axis: [1, 0, 0], deg: 74 }, faces: [0, 0, -1], time: 1.2 },
];
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [];
export { isWiring } from '../../shared/wiring.js';
