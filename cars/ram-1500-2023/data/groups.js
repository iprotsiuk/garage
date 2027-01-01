// Parts that belong together in the view.
// the hood and what swings up with it, around the line through both hinges
export const hood = { file: 'body', parts: ['hood'], pose: { pivot: [0, 13.004, -3.8], axis: [1, 0, 0], deg: -48 }, part: 'hoodHinges' };
// ---- doors, windows and the tailgate, see js/opens.js. All as nodes, since some parts hold one of the front door and one of the rear
const inDoor = w => ['door_', 'glass_door_', 'handle_'].map(k => k + w).concat(['door_trim_', 'door_trim_bolts_', 'door_handle_inside_', 'door_switches_', 'door_carrier_', 'door_carrier_bolts_', 'door_plugs_', 'window_motor_', 'window_motor_screws_', 'window_regulator_', 'door_speaker_', 'door_speaker_screws_', 'door_latch_', 'door_latch_cover_', 'door_latch_bracket_', 'door_latch_bolts_', 'door_handle_bracket_', 'door_handle_rod_', 'door_cables_', 'door_ends_', 'door_hinges_', 'door_hinge_nuts_', 'door_check_nuts_', 'door_loom_', 'door_beam_'].map(k => k + w), [`door_${w}_trim`, `handle_${w}_cup`]).filter(n => n !== 'glass_door_' + w);
// the pin of the hinges; the strap turns at its own bolt, and the wires bend halfway between the pillar and the door
const door = (w, name, z, deg, more = []) => ({ id: w + 'Door', name, sides: true, nodes: [...inDoor(w), ...more], pose: { pivot: [9.45, 0, z], axis: [0, 1, 0], deg }, also: [{ nodes: ['door_check_' + w], pose: { pivot: [9.42, 0, z + .09], axis: [0, 1, 0], deg: deg * .72 } }, { nodes: ['door_loom_boot_' + w], pose: { pivot: [9.3, 0, z + .05], axis: [0, 1, 0], deg: deg / 2 } }], faces: [1, 0, 0], time: 1 });
// the glass runs down on a wide curve, so that it always goes through the slot of the door
const pane = (w, name, x, y) => ({ id: w + 'Window', name, sides: true, pane: true, on: w + 'Door', nodes: ['glass_door_', 'door_glass_lower_', 'door_glass_bolts_', 'window_lift_plates_'].map(k => k + w), pose: { pivot: [x, y, 0], axis: [0, 0, 1], deg: -9.5 }, faces: [1, 0, 0], time: 2.4 });
export const opens = [
  door('front', 'Front door', -6.13, -66, ['badge_door', 'mirror', 'mirror_glass', 'door_module', 'door_module_fasteners', 'door_impact_sensor', 'door_impact_sensor_screws']),
  pane('front', 'Front window', -16.416, 8.674),
  door('rear', 'Rear door', -17.58, -68),
  pane('rear', 'Rear window', -16.546, 8.563),
  { id: 'tailgate', name: 'Tailgate', nodes: ['tailgate', 'badge_ram_head', 'badge_big_horn', 'badge_4x4', 'bedliner_tailgate', 'tailgate_handle'], pose: { pivot: [0, 8.454, -48.1], axis: [1, 0, 0], deg: -90 }, faces: [0, 0, -1], time: 1.1,
    cables: [{ nodes: ['tailgate_cable_box', 'tailgate_cable_gate'], from: [7.955, 11.704, -47.86], to: [7.955, 11.704, -48.15], fold: [7.955, 9.307, -48.005] }] },
  // it slides to the right behind the fixed pane, which curves forward there
  { id: 'rearSlider', name: 'Sliding rear window', pane: true, nodes: ['rear_window_slider'], pose: { move: [-4.1, 0, .08] }, faces: [0, 0, -1], time: 2 },
];
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [];
export { isWiring } from '../../shared/wiring.js';
