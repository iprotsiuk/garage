// Jobs: id: { name, area, files, part, parts, procedures: ['id', ...], view }. Example: cars/mx5-mazdaspeed-2005/data/battery/jobs.js
import cabinAir from './cabin-air/jobs.js';
import jumpStart from './jump-start/jobs.js';
import oilChange from './oil-change/jobs.js';

export default {
  ...oilChange,
  ...cabinAir,
  ...jumpStart,
  airFilter: { name: 'Engine air filter', area: 'bay', files: ['bay', 'body'], part: 'airFilter', parts: ['airFilter'], view: { from: [2.6, 16, 13], at: [0, 7.3, 4.2] }, procedures: ['openHood', 'removeAirFilter', 'fitAirFilter', 'closeHood'], was: { airFilter: [0.1, 7.3, 4.55] } },
};
