// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [30.8, 23.1, 27.5], at: [0, 6.1, -12.9], wide: true }, light: { at: [0, 6.1, -12.9], turn: 0, reach: 19.2 } },
  bay: { name: 'Engine bay', view: { from: [0, 23.3, 10.3], at: [0, 6.9, 0], wide: true }, light: { at: [0, 6.9, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [-1.2, 14.5, -20.6], at: [0, 7.6, -8.9], wide: true }, light: { at: [0, 7.6, -8.9], turn: 180, reach: 9 } },
  trunk: { name: 'Boot', view: { from: [0, 21.3, -38.2], at: [0, 6.9, -26.2], wide: true }, light: { at: [0, 6.9, -26.2], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'wheels', area: 'bay', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'car', model: 'model/body.glb.txt', shell: true },
  frame: { name: 'underframe and inner body', area: 'bay', model: 'model/frame.glb.txt' },
  under: { name: 'suspension, brakes, tank and exhaust', area: 'bay', model: 'model/under.glb.txt' },
  engine: { name: 'engine', area: 'bay', model: 'model/engine.glb.txt' },
  gearbox: { name: 'gearbox and driveshafts', area: 'bay', model: 'model/gearbox.glb.txt' },
  bay: { name: 'radiator, battery, brake servo and wiring', area: 'bay', model: 'model/bay.glb.txt' },
  cabin: { name: 'interior', area: 'cabin', model: 'model/cabin.glb.txt' },
};
// what loads first
export const first = ['base', 'body'];
