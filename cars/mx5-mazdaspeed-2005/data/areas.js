// One view of the whole car (`car`), and the places on it: where the camera stands when a step has no view of its own, and the light.
// `light`: the middle of what the area shows, and how far the lights turn around it (degrees), so they come from behind the viewer.
import mods from './mods.js';

export const areas = {
  car: { name: 'Car', view: { from: [27, 19, 24], at: [1, -3, -10], wide: true }, light: { at: [0, -2, -10], turn: 0, reach: 20 } },
  bay: { name: 'Engine bay', view: { from: [0, 10.2, 6.4], at: [0, -1.2, 0], wide: true }, light: { at: [0, -2, 0], turn: 0 } },
  cabin: { name: 'Interior', view: { from: [1.2, 2.9, -20], at: [0, -1.1, -9.5], wide: true }, light: { at: [1, -1, -9], turn: 180 } },
  door: { name: 'Doors', view: { from: [21, 3.5, -13], at: [8.4, -1, -13], wide: true }, light: { at: [6, -1, -13], turn: 90 } },
  trunk: { name: 'Trunk', view: { from: [0, 9, -40], at: [0, 1, -31], wide: true }, light: { at: [0, 1, -31], turn: 180 } },
};
// key: { area, model }. A part names its file with `file`; without one it is in `base`, the engine bay.
// `shell`: the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'engine bay', area: 'bay', model: 'model/bay.glb.txt' },
  speakers: { name: 'windbreaker', area: 'cabin', model: 'model/speakers.glb.txt' },
  conlock: { name: 'console lid', area: 'cabin', model: 'model/conlock.glb.txt' },
  vents: { name: 'air vents', area: 'cabin', model: 'model/vents.glb.txt' },
  cluster: { name: 'gauge cluster', area: 'cabin', model: 'model/cluster.glb.txt' },
  interior: { name: 'seats and trim', area: 'cabin', model: 'model/interior.glb.txt' },
  dash: { name: 'dashboard', area: 'cabin', model: 'model/dash.glb.txt' },
  ...mods('files'),
  roof: { name: 'soft top', area: 'cabin', model: 'model/roof.glb.txt', shell: true },
  door: { name: 'doors', area: 'door', model: 'model/door.glb.txt', shell: true },
  mirrors: { name: 'mirrors', area: 'door', model: 'model/mirrors.glb.txt', shell: true },
  locks: { name: 'locks', area: 'door', model: 'model/locks.glb.txt', shell: true },
  pedals: { name: 'pedals', area: 'cabin', model: 'model/pedals.glb.txt' },
  wheels: { name: 'wheels', area: 'bay', model: 'model/wheels.glb.txt' },
  front_corner: { name: 'front suspension', area: 'bay', model: 'model/front_corner.glb.txt' },
  rear_corner: { name: 'rear suspension', area: 'bay', model: 'model/rear_corner.glb.txt' },
  rear_underside: { name: 'rear underside', area: 'bay', model: 'model/rear_underside.glb.txt' },
  exterior: { name: 'outer body', area: 'bay', model: 'model/exterior.glb.txt', shell: true },
  underbody_lines: { name: 'pipes under the car', area: 'cabin', model: 'model/underbody_lines.glb.txt' },
  parking_brake: { name: 'parking brake', area: 'cabin', model: 'model/parking_brake.glb.txt' },
  rear_floor: { name: 'rear body', area: 'cabin', model: 'model/rear_floor.glb.txt' },
  rear_trunk: { name: 'trunk', area: 'trunk', model: 'model/rear_trunk.glb.txt' },
  spare: { name: 'spare wheel and jack', area: 'trunk', model: 'model/spare.glb.txt' },
  engine: { name: 'inside of the engine', area: 'bay', model: 'model/engine.glb.txt' },
  jacking: { name: 'jack and stands', area: 'bay', model: 'model/jacking.glb.txt' },
  bleed: { name: 'bleeding kit', area: 'bay', model: 'model/bleed.glb.txt' },
  power: { name: 'starting and charging wiring', area: 'cabin', model: 'model/power.glb.txt' },
  engineWiring: { name: 'engine computer wiring', area: 'cabin', model: 'model/engine-wiring.glb.txt' },
  lights: { name: 'exterior light wiring', area: 'cabin', model: 'model/lights.glb.txt' },
  wiring: { name: 'wiring', area: 'cabin', model: 'model/wiring.glb.txt' },
};
// What the first view of the car shows loads first, then the largest file, then the rest in the order above. A job gets the files it needs right away.
export const first = ['exterior', 'wheels', 'door', 'roof', 'mirrors', 'interior', 'base'];
