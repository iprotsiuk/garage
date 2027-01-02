// The tools that the steps use. Common ones come from the list all cars share (cars/shared/tools.js): put their ids in `use`. Others go below.
import known from '../../shared/tools.js';

const use = ['socket10', 'socket12', 'socket14', 'socket17', 'socket21', 'ratchet', 'extension', 'breakerBar', 'torqueFt', 'torqueIn', 'wrench10', 'wrench12', 'phillips', 'flat', 'flatSmall', 'trimTool', 'jack', 'stands', 'chocks', 'drainPan', 'funnel', 'syringe', 'wireBrush', 'paintMarker', 'flashlight', 'strongWire', 'tape', 'towel', 'rags', 'lintCloth', 'gloves', 'workGloves', 'glasses', 'helper', 'pliers', 'clampPliers', 'smallBrush'];
export default {
  ...Object.fromEntries(use.map(id => [id, known[id]])),
  deepSocket10: { name: '10 mm deep socket' },
  torxE8: { name: 'E8 Torx socket, for studs' },
  bucket: { name: 'Bucket, tall enough for the cooler' },
  oxygenBleach: { name: 'Oxygen bleach powder (sodium percarbonate)' },
  thinBrush: { name: 'Thin brush or soft copper wire' },
  bottleBrush: { name: 'Bottle brush' },
  dishSoap: { name: 'Dish soap' },
  sparkSocket14: { name: 'Spark plug socket, 14 mm, with a thin wall' },
  airBlower: { name: 'Compressed air or a hand blower' },
  ramps: { name: '2 car ramps, long and flat enough for a low bumper' },
  jumperCables: { name: 'Jumper cables' },
  oldTowels: { name: 'Old towels or absorbent pads' },
  shallowPan: { name: 'Shallow pan or bottle, 1 quart or more' },
  socket27: { name: '27 mm socket, for the cap wrench' },
  filterWrench64: { name: 'Oil filter cap wrench, 64 mm with 14 flutes' },
  thinWrench17: { name: 'Thin 17 mm wrench, to hold the slide pins' },
  pistonTool: { name: 'Brake piston wind-back tool' },
  cClamp: { name: 'Large C-clamp' },
  flatWashers: { name: '5 thick flat washers that fit the wheel studs' },
  flatBar: { name: 'Long pry bar, to hold the hub' },
  dialIndicator: { name: 'Dial indicator with a magnetic base' },
  micrometer: { name: 'Micrometer' },
  mallet: { name: 'Rubber mallet' },
  brakeCleaner: { name: 'Brake cleaner' },
  brakeGrease: { name: 'Disc brake grease' },
  rubberGrease: { name: 'Lithium soap base glycol grease, for brakes' },
  brakeScanner: { name: 'Scan tool that reads and clears Toyota brake (ABS) codes' },
};
