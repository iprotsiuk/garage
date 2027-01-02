import parts from './parts.js';

// everything stands in the box
export default { ...Object.fromEntries(Object.keys(parts).map(id => [id, { on: ['fuseBox'] }])), jumpTerminalCover: { on: ['fuseBox'] }, engineLug: { on: ['camshaftHousing'] } };
