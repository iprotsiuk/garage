// The places on the trailer: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the left, up, forward], from the middle of the axle, on the ground.
export const areas = {
  car: { name: 'Trailer', view: { from: [52, 30, 72], at: [0, 13, 9], wide: true }, light: { at: [0, 13, 9], turn: 0, reach: 34 } },
  bay: { name: 'Tongue', view: { from: [17, 20, 58], at: [0, 6, 37], wide: true }, light: { at: [0, 6, 37], turn: 0, reach: 10 } },
  cabin: { name: 'Inside', view: { from: [-34, 50, 40], at: [0, 10, 7], wide: true }, light: { at: [0, 13, 7], turn: 180, reach: 26 } },
  trunk: { name: 'Axle and tanks', view: { from: [34, 3, -22], at: [4, 4.5, -5], wide: true }, light: { at: [4, 4, -5], turn: 180, reach: 16 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the trailer, which Hide body takes off.
export const files = {
  base: { name: 'wheels, axle and brakes', area: 'trunk', model: 'model/base.glb.txt' },
  frame: { name: 'frame, tongue and tanks', area: 'bay', model: 'model/frame.glb.txt' },
  inside: { name: 'beds, kitchen and bathroom', area: 'cabin', model: 'model/inside.glb.txt' },
  body: { name: 'outer body', area: 'car', model: 'model/body.glb.txt', shell: true },
};
// what loads first
export const first = ['base', 'body', 'frame', 'inside'];
