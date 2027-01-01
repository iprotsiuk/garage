// Wiring, stop by stop. Example and fields: cars/mx5-mazdaspeed-2005/data/circuits.js
import cabinFuses from './cabin-fuses/circuits.js';
import fuses from './fuses/circuits.js';

export { colors } from '../../shared/wiring.js'; // check the color codes against your car's diagrams
export default { ...fuses, ...cabinFuses };
