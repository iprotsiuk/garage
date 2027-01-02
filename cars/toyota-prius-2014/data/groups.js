// Parts that belong together in the view.
// the hood and what swings up with it. Example with `pose`: cars/mx5-mazdaspeed-2005/data/groups.js
export const hood = { file: 'body', parts: ['hood', 'hoodHook', 'hoodRod'], pose: { pivot: [0, 10.1, -1.2], axis: [1, 0, 0], deg: -52 }, part: 'hood' };
// ---- the liftgate, see js/opens.js. gate.py in car-src/toyota-prius-2014 prints the points
const both = (...nodes) => nodes.flatMap(n => [n, n + '_r']);
export const opens = [
  { id: 'liftgate', name: 'Liftgate', pose: { pivot: [0, 13.88, -25.2], axis: [1, 0, 0], deg: 54 }, faces: [0, 0, -1], time: 1.4,
    nodes: ['tailgate', 'hatch_glass', 'hatch_low_glass', 'spoiler', 'high_brake_light', 'rear_badge', 'rear_letters', 'plate_recess', 'liftgate_trim', 'liftgate_button', 'liftgate_striker', 'liftgate_striker_bolts',
      'rear_wiper', 'rear_wiper_blade', 'rear_wiper_nut', 'rear_wiper_grommet', 'rear_wiper_motor', 'rear_wiper_motor_bolts', ...both('plate_light', 'plate_bulb', 'plate_bulb_cover', 'liftgate_hinge_leaf', 'liftgate_strut_stud', 'liftgate_guide')],
    cables: [
      { nodes: ['liftgate_strut', 'liftgate_strut_rod'], from: [5.47, 12.42, -27.6], to: [5.566, 11.844, -30.795], fold: [5.518, 12.132, -29.198], slide: true },
      { nodes: ['liftgate_harness', 'liftgate_harness_end'], from: [1.55, 13.453, -25.138], to: [.95, 13.747, -25.538], fold: [1.157, 13.327, -25.4] },
      { nodes: ['liftgate_washer_hose', 'liftgate_washer_hose_end'], from: [-.35, 13.458, -25.168], to: [-.9, 13.748, -25.568], fold: [-.721, 13.325, -25.438] },
    ] },
];
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [['hood', 'hoodHook', 'hoodRod']];
export { isWiring } from '../../shared/wiring.js';
