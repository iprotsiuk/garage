// Jobs that start with finding the cause. Rules: docs/checks.md
import brakes from './brakes/checks.js';
import egrIntake from './egr-intake/checks.js';
import oilChange from './oil-change/checks.js';
import underCover from './under-cover/checks.js';
import lightBulbs from './light-bulbs/checks.js';
import wiperBlades from './wiper-blades/checks.js';

export default { ...oilChange, ...brakes, ...egrIntake, ...underCover, ...lightBulbs, ...wiperBlades };
