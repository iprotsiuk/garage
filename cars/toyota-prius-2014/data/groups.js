// Parts that belong together in the view.
// the hood and what swings up with it. Example with `pose`: cars/mx5-mazdaspeed-2005/data/groups.js
export const hood = { file: 'body', parts: ['hood'], pose: { pivot: [0, 10.1, -1.2], axis: [1, 0, 0], deg: -52 }, part: 'hood' };
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [];
export { isWiring } from '../../shared/wiring.js';
