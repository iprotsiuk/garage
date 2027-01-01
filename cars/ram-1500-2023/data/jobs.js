// Jobs: id: { name, area, files, part, parts, procedures: ['id', ...], view }. Example: data/battery/jobs.js
import { front } from './procedures.js';
import service from './service/jobs.js';
import everyday from './everyday/jobs.js';
import causes from './causes/jobs.js';

const belts = { area: 'bay', files: ['engine_front'], view: front };
export default {
  ...service,
  ...everyday,
  ...causes,
  beltNoise: {
    name: 'Belt slips or squeals', ...belts, part: 'accessoryBelt', parts: [], procedures: [],
    related: [['mainBelt', 'If you already know that the belts are worn.']],
  },
  mainBelt: {
    name: 'Main belt and water pump belt', ...belts, part: 'accessoryBelt', parts: ['accessoryBelt', 'waterPumpBelt'],
    procedures: ['disconnectBattery', 'removePumpBelt', 'removeMainBelt', 'checkPulleys', 'fitMainBelt', 'fitPumpBelt', 'connectBattery', 'checkBelts'],
    related: [['beltNoise', 'If a belt slips or squeals and you don’t know why.']],
  },
  waterPumpBelt: {
    name: 'Water pump belt', ...belts, part: 'waterPumpBelt', parts: ['waterPumpBelt'],
    procedures: ['disconnectBattery', 'removePumpBelt', 'checkPump', 'fitPumpBelt', 'connectBattery', 'checkBelts'],
    related: [['mainBelt', 'This belt has to come off for it too.']],
  },
};
