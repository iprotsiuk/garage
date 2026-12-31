// The key, the needles and the warning lights while the engine starts, for data/start.js. Both gauge clusters are written down, the app shows the one on the car.
// Everything hangs on two joints of the 3D model: cluster.key on the axis of the lock, and the middle of the cluster, from which each needle is measured
const both = (...names) => ['old', 'new'].flatMap(c => names.map(n => `cluster_${c}_${n}`));
const dial = (right, up) => ({ at: [3.6 - right, .5 + .94 * up, -9.75 + .3412 * up], axis: [0, .3412, -.94] }); // seen by the driver
const gauge = (name, ...at) => ({ nodes: both('needle_' + name), by: name, ...dial(...at) });

export const lock = ['cluster_key', 'cluster_lock_cylinder'], cases = both('case');
export const moves = [{ nodes: lock, by: 'key', at: [2.9628, -.7414, -11.2754], axis: [-.76, .243, -.603] }, gauge('tach', -.566, -.204), gauge('oil', 0, 0), gauge('fuel', -1.19, -.46)];
// degrees, clockwise. key: from LOCK to START. tach: from 0 to idle speed, 800 rpm. oil: from L to halfway, fuel: from E to halfway
const START = 146, ON = 97 / START;
export const reach = { key: -START, tach: -20.6, oil: -43.5, fuel: -40 }, pace = { key: .9, tach: .6, oil: .5, fuel: 1.2 };
const light = (name, color) => ({ nodes: both('light_' + name), materials: ['cl_sign'], color });
export const lamps = { charge: light('charge', 0xff2a12), brake: light('brake', 0xff2a12), airbag: light('airbag', 0xff2a12), abs: light('abs', 0xff9a10), engine: light('engine', 0xff9a10) };

// where `key` of a step puts everything. every: seconds until the step plays again. lamps: how many seconds each light stays on, 0 = until the key is turned again
const at = {
  LOCK: { set: { key: 0, tach: 0, oil: 0, fuel: 0 }, lamps: {} },
  ON: { set: { key: ON, tach: 0, oil: 0, fuel: 1 }, lamps: { charge: 0, engine: 0, abs: 3, brake: 3, airbag: 6 }, every: 8.5 },
  START: { set: { key: 1, tach: .28, oil: 0, fuel: 1 }, lamps: { charge: 0, engine: 0, brake: 0 }, every: 4 },
  RUNS: { set: { key: ON, tach: 1, oil: 1, fuel: 1 }, lamps: { charge: 1.4, engine: 1.4 }, every: 6 },
};
// steps with `key` turn it, and all that follow leave it there. was: from where, else from where the step before left it. The lights along the wires wait for the key
export const turnKey = steps => { let now = 'LOCK'; return steps.map(({ key, was: from, ...s }) => { const was = at[from || now], is = at[now = key || now]; return { ...s, set: { ...s.set, ...is.set }, lamps: is.lamps, ...key && { every: is.every, from: { set: was.set, lamps: Object.fromEntries(Object.entries(was.lamps).filter(([, t]) => !t)) } } }; }); };
// the driver's view of the key and the cluster, with the steering wheel and the covers see-through. The column stays solid, it has the names of the positions around the lock
export const seat = {
  parts: [...lock, 'cluster_column', ...both('case', 'circuit', 'faces', 'plate', 'odometer', ...['tach', 'speed', 'oil', 'fuel', 'temp'].map(n => 'needle_' + n), ...Object.keys(lamps).map(n => 'light_' + n))],
  around: ['cluster_switch', 'cluster_cover_upper', 'cluster_cover_lower', 'cluster_steering_wheel', 'cluster_hood'], look: [-.6, .4, -1], fit: [...lock, ...cases],
};
