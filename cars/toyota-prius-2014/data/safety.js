// Safety notes that procedures name in `safety`. Those that are true for any car come from cars/shared/safety.js.
import known from '../../shared/safety.js';
import brakes from './brakes/safety.js';
import battery from './battery/safety.js';
import cabinAir from './cabin-air/safety.js';
import cowl from './cowl/safety.js';
import egrIntake from './egr-intake/safety.js';
import jumpStart from './jump-start/safety.js';
import oilChange from './oil-change/safety.js';
import lightBulbs from './light-bulbs/safety.js';
import wiperBlades from './wiper-blades/safety.js';

export default {
  ...known,
  ...oilChange,
  ...brakes,
  ...cabinAir,
  ...cowl,
  ...jumpStart,
  ...egrIntake,
  ...battery,
  ...lightBulbs,
  ...wiperBlades,
  carOff: 'Turn the car off, not just to standby, and keep the key away from it. While the READY light is on, the engine can start by itself.',
  highVoltage: 'Stay away from the orange cables and the inverter. They carry high voltage.',
};
