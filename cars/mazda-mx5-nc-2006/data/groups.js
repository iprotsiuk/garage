// Parts that belong together in the view.
// the hood and what swings up with it. The hinges are not modeled, so where it turns is an estimate.
export const hood = { file: 'body', parts: ['hood'], pose: { pivot: [0, 8.4, -6.4], axis: [1, 0, 0], deg: -52 }, part: 'hood' };
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [];
export { isWiring } from '../../shared/wiring.js';
