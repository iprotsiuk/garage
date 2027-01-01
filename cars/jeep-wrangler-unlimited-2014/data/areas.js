// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [44.0, 22.5, 36.0], at: [0, 8.6, -16.5], wide: true }, light: { at: [0, 8.6, -16.5], turn: 0, reach: 27.0 } },
  bay: { name: 'Engine bay', view: { from: [0, 25.0, 14.0], at: [0, 9.0, 0], wide: true }, light: { at: [0, 9.0, 0], turn: 0, reach: 10 } },
  cabin: { name: 'Interior', view: { from: [1.5, 19.0, -29.0], at: [0, 10.5, -13.5], wide: true }, light: { at: [0, 10.5, -13.5], turn: 180, reach: 10 } },
  trunk: { name: 'Trunk', view: { from: [0, 21.0, -56.0], at: [0, 9.5, -35.0], wide: true }, light: { at: [0, 9.5, -35.0], turn: 180, reach: 10 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'wheels, axles and interior outline', area: 'car', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'car', model: 'model/body.glb.txt', shell: true },
  wiring: { name: 'electrical harnesses and modules', area: 'car', model: 'model/wiring.glb.txt' },
};
// what loads first
export const first = ['body', 'base', 'wiring'];
