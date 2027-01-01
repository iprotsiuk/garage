// The tools that the steps use. Common ones come from the list all cars share (cars/shared/tools.js): put their ids in `use`. Others go below.
import known from '../../shared/tools.js';

const use = ['phillips', 'trimTool', 'ratchet', 'torqueFt', 'socket14', 'jack', 'stands', 'chocks', 'drainPan', 'funnel', 'flashlight', 'rags', 'lintCloth', 'gloves', 'glasses', 'helper'];
export default {
  ...Object.fromEntries(use.map(id => [id, known[id]])),
  ramps: { name: '2 car ramps, long and flat enough for a low bumper' },
  jumperCables: { name: 'Jumper cables' },
  oldTowels: { name: 'Old towels or absorbent pads' },
  shallowPan: { name: 'Shallow pan or bottle, 1 quart or more' },
  socket27: { name: '27 mm socket, for the cap wrench' },
  filterWrench64: { name: 'Oil filter cap wrench, 64 mm with 14 flutes' },
};
