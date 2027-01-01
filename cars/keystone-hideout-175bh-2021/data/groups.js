// Parts that belong together in the view.
// a trailer has no hood
export const hood = { parts: [] };
// the doors, see js/opens.js
export const opens = [
  { id: 'entryDoor', name: 'Entry door', nodes: ['door', 'door_latch'], pose: { pivot: [-12.4, 0, 19.12], axis: [0, 1, 0], deg: 112 }, faces: [-1, 0, 0], time: 1.1 },
  { id: 'storage', name: 'Storage door', sides: true, nodes: ['storage_door', 'storage_latches'], pose: { pivot: [12.24, 9.2, 0], axis: [0, 0, 1], deg: 105 }, faces: [1, 0, 0], time: 1 },
  { id: 'bathroomDoor', name: 'Bathroom door', nodes: ['bathroom_door', 'bathroom_door_knob'], pose: { pivot: [1.7, 0, -9.08], axis: [0, 1, 0], deg: 84 }, faces: [0, 0, 1], time: 1 },
  { id: 'fridge', name: 'Fridge', nodes: ['fridge_door'], pose: { pivot: [-5.9, 0, 10.3], axis: [0, 1, 0], deg: -100 }, faces: [1, 0, 0], time: .8 },
  { id: 'pantry', name: 'Pantry', nodes: ['pantry_door'], pose: { pivot: [-5.75, 0, -8.75], axis: [0, 1, 0], deg: 75 }, faces: [1, 0, 0], time: .8 },
  { id: 'closet', name: 'Closet', nodes: ['closet_door'], pose: { pivot: [-11.35, 0, 27.75], axis: [0, 1, 0], deg: 85 }, faces: [0, 0, -1], time: .8 },
  { id: 'kitchenCabinet', name: 'Kitchen cabinet', nodes: ['kitchen_overhead_door_rear'], pose: { pivot: [-7.55, 0, 1.02], axis: [0, 1, 0], deg: 95 }, also: [{ nodes: ['kitchen_overhead_door_front'], pose: { pivot: [-7.55, 0, 10.56], axis: [0, 1, 0], deg: -95 } }], faces: [1, 0, 0], time: .8 },
  { id: 'dinetteCabinet', name: 'Dinette cabinet', nodes: ['dinette_cabinet_door_rear'], pose: { pivot: [7.95, 0, -1.24], axis: [0, 1, 0], deg: -88 }, also: [{ nodes: ['dinette_cabinet_door_front'], pose: { pivot: [7.95, 0, 12.08], axis: [0, 1, 0], deg: 95 } }], faces: [-1, 0, 0], time: .8 },
];
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [];
export { isWiring } from '../../shared/wiring.js';
