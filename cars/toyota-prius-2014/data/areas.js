// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [35.8, 26.9, 32.7], at: [0, 6, -14.4], wide: true }, light: { at: [0, 6, -14.4], turn: 0, reach: 22.4 } },
  bay: { name: 'Engine bay', view: { from: [0, 22.9, 12], at: [0, 6.7, 0], wide: true }, light: { at: [0, 6.7, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [0, 12.7, -18.2], at: [0, 7.9, -7], wide: true }, light: { at: [0, 7.5, -10.4], turn: 180, reach: 9 } },
  under: { name: 'Under the front', view: { from: [3, -9, -10], at: [0, 2, 1.5], wide: true }, light: { at: [0, 2, 1], turn: 180, reach: 9 } },
  trunk: { name: 'Trunk', view: { from: [0, 20.9, -42.8], at: [0, 6.7, -30.8], wide: true }, light: { at: [0, 6.7, -30.8], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'car', area: 'car', model: 'model/base.glb.txt' },
  bay: { name: 'engine bay', area: 'bay', model: 'model/bay.glb.txt' },
  cabin: { name: 'cabin', area: 'cabin', model: 'model/cabin.glb.txt' },
  dash: { name: 'dashboard', area: 'cabin', model: 'model/dash.glb.txt' },
  kit: { name: 'A/C kit', area: 'cabin', model: 'model/kit.glb.txt' },
  footwell: { name: 'fuse box under the dash', area: 'cabin', model: 'model/footwell.glb.txt' },
  jump: { name: 'jumper cables', area: 'bay', model: 'model/jump.glb.txt' },
  under: { name: 'underside', area: 'under', model: 'model/under.glb.txt' },
  lift: { name: 'jack and stands', area: 'car', model: 'model/lift.glb.txt' },
  body: { name: 'body', area: 'car', model: 'model/body.glb.txt', shell: true },
};
// what loads first
export const first = ['base', 'body', 'cabin', 'dash', 'bay', 'under'];
