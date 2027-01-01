// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [32, 24, 29.4], at: [0, 5, -12.5], wide: true }, light: { at: [0, 5, -12.5], turn: 0, reach: 20 } },
  bay: { name: 'Engine bay', view: { from: [0, 20.4, 11.5], at: [0, 5.6, 0], wide: true }, light: { at: [0, 5.6, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [1.2, 11.8, -20.5], at: [0, 6.2, -8.5], wide: true }, light: { at: [0, 6.2, -8.5], turn: 180, reach: 9 } },
  trunk: { name: 'Trunk', view: { from: [0, 18.4, -38.5], at: [0, 5.6, -26.5], wide: true }, light: { at: [0, 5.6, -26.5], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'wheels and floor', area: 'car', model: 'model/base.glb.txt' },
  body: { name: 'body', area: 'car', model: 'model/body.glb.txt', shell: true },
  bay: { name: 'engine bay', area: 'bay', model: 'model/bay.glb.txt' },
  under: { name: 'suspension, drive line and exhaust', area: 'car', model: 'model/under.glb.txt' },
  service: { name: 'service parts', area: 'car', model: 'model/service.glb.txt' },
  drive: { name: 'clutch, hubs, caliper insides and control units', area: 'car', model: 'model/drive.glb.txt' },
  extra: { name: 'heater, fuel, steering and door parts', area: 'car', model: 'model/extra.glb.txt' },
  inside: { name: 'inside of the engine', area: 'bay', model: 'model/inside.glb.txt' },
  wires: { name: 'wiring', area: 'car', model: 'model/wires.glb.txt' },
  tools: { name: 'jack, stands and bleeding kit', area: 'car', model: 'model/tools.glb.txt' },
  cabin: { name: 'interior', area: 'cabin', model: 'model/cabin.glb.txt' },
};
// what loads first
export const first = ['base', 'body', 'bay', 'cabin', 'under'];
