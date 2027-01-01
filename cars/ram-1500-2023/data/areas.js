// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [47.3, 35.754, 42.6], at: [0, 8.154, -19.5], wide: true }, light: { at: [0, 7.9, -19.5], turn: 0, reach: 29.6 } },
  bay: { name: 'Engine bay', view: { from: [0, 27.954, 14.1], at: [0, 9.154, 0], wide: true }, light: { at: [0, 8.9, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [1.2, 18.954, -31.3], at: [0, 10.154, -15.5], wide: true }, light: { at: [0, 9.9, -15.5], turn: 180, reach: 9 } },
  trunk: { name: 'Box', view: { from: [0, 25.954, -55.1], at: [0, 9.154, -43.1], wide: true }, light: { at: [0, 8.9, -43.1], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'wheels', area: 'bay', model: 'model/base.glb.txt' },
  frame: { name: 'frame', area: 'bay', model: 'model/frame.glb.txt' },
  front_corner: { name: 'front suspension and brakes', area: 'bay', model: 'model/front_corner.glb.txt' },
  rear_corner: { name: 'rear suspension and brakes', area: 'trunk', model: 'model/rear_corner.glb.txt' },
  steering: { name: 'steering and brake hydraulics', area: 'bay', model: 'model/steering.glb.txt' },
  driveline: { name: 'driveline', area: 'bay', model: 'model/driveline.glb.txt' },
  exhaust: { name: 'exhaust', area: 'bay', model: 'model/exhaust.glb.txt' },
  engine: { name: 'engine', area: 'bay', model: 'model/engine.glb.txt' },
  engine_front: { name: 'front of the engine', area: 'bay', model: 'model/engine_front.glb.txt' },
  transmission: { name: 'transmission', area: 'bay', model: 'model/transmission.glb.txt' },
  cooling: { name: 'cooling, air intake and battery', area: 'bay', model: 'model/cooling.glb.txt' },
  brake_lines: { name: 'brake lines and ABS', area: 'bay', model: 'model/brake_lines.glb.txt' },
  fuel: { name: 'fuel system', area: 'trunk', model: 'model/fuel.glb.txt' },
  electrical: { name: 'fuse box, engine computer and cables', area: 'bay', model: 'model/electrical.glb.txt' },
  engine_wiring: { name: 'engine wiring', area: 'bay', model: 'model/engine_wiring.glb.txt' },
  engine_inside: { name: 'inside the engine', area: 'bay', model: 'model/engine_inside.glb.txt' },
  dash: { name: 'dash, steering wheel and pedals', area: 'cabin', model: 'model/dash.glb.txt' },
  seats: { name: 'seats and seat belts', area: 'cabin', model: 'model/seats.glb.txt' },
  cabin: { name: 'floor of the cab and 48 V battery', area: 'cabin', model: 'model/cabin.glb.txt' },
  cab_trim: { name: 'trim of the cab', area: 'cabin', model: 'model/cab_trim.glb.txt', shell: true },
  underbody: { name: 'crossmembers, skid plate and parts under the cab', area: 'bay', model: 'model/underbody.glb.txt' },
  body_mounts: { name: 'mounts of the cab and the box', area: 'bay', model: 'model/body_mounts.glb.txt' },
  hitch_spare: { name: 'hitch and spare tire', area: 'trunk', model: 'model/hitch_spare.glb.txt' },
  underhood: { name: 'vacuum pump, small hoses and cables', area: 'bay', model: 'model/underhood.glb.txt' },
  front_end: { name: 'grille shutters, horns, lights, tow hooks and crash sensors', area: 'bay', model: 'model/front_end.glb.txt' },
  wipers_and_hood: { name: 'washer, wiper motor and hood props', area: 'bay', model: 'model/wipers_and_hood.glb.txt' },
  air_conditioning: { name: 'A/C lines', area: 'bay', model: 'model/air_conditioning.glb.txt' },
  door_inside: { name: 'inside of the front doors', area: 'cabin', model: 'model/door_inside.glb.txt' },
  door_inside_rear: { name: 'inside of the rear doors', area: 'cabin', model: 'model/door_inside_rear.glb.txt' },
  cabin_air: { name: 'heater, A/C and side airbags', area: 'cabin', model: 'model/cabin_air.glb.txt' },
  body: { name: 'outer body', area: 'bay', model: 'model/body.glb.txt', shell: true },
};
// what loads first
export const first = ['base', 'body'];
