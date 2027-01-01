import parts from './parts.js';

export default { ...Object.fromEntries(Object.keys(parts).map(id => [id, { on: ['cabinFuseBox'] }])), cabinFuseBox: { on: ['pedals'] }, obdPanel: { on: ['dashLower'] }, obdPort: { on: ['obdPanel'] }, tireResetSwitch: { on: ['obdPanel'] } };
