import power from './power/circuits.js';
import engineWiring from './engine-wiring/circuits.js';
import lights from './lights/circuits.js';
// Circuits: what is wired to what, stop by stop.
// legs: each leg is a list of 3D object names in the order the current takes. A leg with `branch` starts at an object of another leg, which is not listed again.
// A stop is an object name, or { node, name, note, check, colors }: `name` and `note` for what has no part of its own, `check` = still to be confirmed on the car, `colors` = only these wires of a bundle.
// with: more objects that stay in the picture, without a line in the list.
// look: from where the circuit is seen, [driver's side, up, forward].
const radio = { node: 'dash_radio', name: 'Radio', note: 'Dual DCPA724W' }, adapter = { name: 'Radio adapter wires', check: true }, plug = { node: 'dash_radio_plug', name: 'Radio connector' };
const battery = { name: 'Battery', note: 'In the trunk' }, bay = note => ({ node: 'fuse_box', note }), key = { name: 'Ignition switch', note: 'Steering column' };
const keyFeed = [battery, bay('IG KEY fuse, 60 A'), 'wire_f_key_feed', 'wire_x03', key], fuses = ['wire_fuses', 'wire_fuse_audio', 'wire_fuse_room', 'wire_fuse_radio', 'wire_fuse_window', 'wire_fuse_lock'];
const some = (node, ...colors) => ({ node, colors }), windowDoor = s => ['door_grommet' + s, some('door_harness' + s, 'W/R', 'G/R'), 'door_window_motor_connector' + s, 'door_window_motor' + s], mirrorDoor = s => ['door_grommet' + s, some('door_harness' + s, 'LG/R', 'BR/B', 'BR'), 'mirror_door_connector' + s, 'mirror_connector' + s, 'mirror_cable' + s, 'mirror_head_wires' + s, 'mirror_actuator' + s];
const x05 = ['wire_x05_f', 'wire_x05_i'], x05back = ['wire_x05_i', 'wire_x05_f'], x06 = ['wire_x06_i', 'wire_x06_f'], x07 = ['wire_x07_f', 'wire_x07_rear'];
const shelf = (...colors) => [{ node: 'speaker_car_harness', colors }, 'speaker_car_connector', 'speaker_connector', 'speaker_harness', 'speaker_amp_plug', 'speaker_amp'];

export { colors } from '../../shared/wiring.js';

export default {
  soundRear: {
    name: 'Radio to windbreaker speakers', system: 'Audio', look: [.75, .85, -.5],
    does: 'The radio sends a weak signal to the back. The amplifier inside the windbreaker makes it strong enough for the two speakers.',
    legs: [
      { path: [radio, adapter, plug, 'wire_i_rear_signal', ...x05back, 'wire_f_rear_signal', ...x07, 'wire_r_signal', ...shelf('L/Y', 'Y', 'G/O', 'G/B')] },
      { name: 'Driver’s side speaker', branch: true, path: ['speaker_amp', 'speaker_amp_plug', 'speaker_harness', 'speaker_plug_L', 'speaker_driver_L'] },
      { name: 'Passenger’s side speaker', branch: true, path: ['speaker_amp', 'speaker_amp_plug', 'speaker_harness', 'speaker_plug_R', 'speaker_driver_R'] },
    ],
  },
  soundDoors: {
    name: 'Radio to door speakers', system: 'Audio', with: ['wire_amp_hanger', 'wire_amp_nuts'], look: [.25, .7, -1],
    does: 'The radio sends a weak signal to the amplifier behind the dash. The amplifier drives the speaker in each door.',
    legs: [
      { path: [radio, adapter, plug, 'wire_i_door_signal', 'wire_amp_plug', 'wire_amp'] },
      { name: 'Driver’s door', branch: true, path: ['wire_amp', 'wire_amp_plug', 'wire_i_door_left', ...x05back, 'wire_f_door_left', 'wire_x10', 'wire_d_speaker', 'door_speaker_connector', 'door_speaker'] },
      { name: 'Passenger’s door', branch: true, path: ['wire_amp', 'wire_amp_plug', 'wire_i_door_right', ...x06, 'wire_f_door_right', 'wire_x10_r', 'wire_d_speaker_r', 'door_speaker_connector_r', 'door_speaker_r'] },
    ],
  },
  ampPower: {
    name: 'Power for the amplifiers', system: 'Audio', with: [...fuses, 'wire_amp_hanger', 'wire_amp_nuts'], look: [.75, .85, -.5],
    does: 'Both amplifiers get their power through the audio relay, so they only run while the radio is on.',
    legs: [
      { path: [battery, bay('BTN 2 fuse, 20 A'), 'wire_f_feed', 'wire_fuse_block', 'wire_fuse_audio', 'wire_f_audio', ...x05, 'wire_i_relay_feed', 'wire_relay_plug', 'wire_relay'] },
      { name: 'Door speaker amplifier', branch: true, path: ['wire_relay', 'wire_relay_plug', 'wire_i_amp_power', 'wire_amp_plug', 'wire_amp'] },
      { name: 'Windbreaker amplifier', branch: true, path: ['wire_relay', 'wire_relay_plug', 'wire_i_amp_power', 'wire_i_rear_power', ...x05back, 'wire_f_rear_power', ...x07, 'wire_r_power', ...shelf('L/O')] },
    ],
  },
  ampSwitch: {
    name: 'Radio turns the amplifiers on', system: 'Audio', with: ['wire_ground_dash_bolt'], look: [.35, .7, -1],
    does: 'With the radio on, it puts 12 V on one thin wire. That closes the audio relay, and both amplifiers get power.',
    legs: [{ path: [radio, adapter, plug, 'wire_i_turn_on', 'wire_relay_plug', 'wire_relay'] }, { name: 'Relay ground', branch: true, path: ['wire_relay', 'wire_relay_plug', 'wire_i_relay_ground', 'wire_ground_dash'] }],
  },
  radioPower: {
    name: 'Power for the radio', system: 'Audio', with: fuses, look: [.3, .85, -.8],
    does: 'The radio has two power wires. One is always on and keeps the clock and settings, the other comes on with the key.',
    legs: [
      { name: 'Always on', path: [battery, bay('HEAD fuse, 40 A'), 'wire_f_room_feed', 'wire_fuse_block', 'wire_fuse_room', 'wire_f_radio_battery', ...x05, 'wire_i_radio_battery', plug, adapter, radio] },
      { name: 'On with the key', path: [battery, bay('IG KEY fuse, 60 A'), 'wire_f_key_feed', 'wire_x03', key, 'wire_f_key', 'wire_fuse_block', 'wire_fuse_radio', 'wire_f_radio_key', ...x05, 'wire_i_radio_key', plug, adapter, radio] },
    ],
  },
  audioGrounds: {
    name: 'Audio grounds', system: 'Audio', with: ['wire_ground_dash_bolt', 'wire_ground_console_bolt'], look: [.75, .85, -.5],
    does: 'Ground wires end at bolts on the body, which leads the current back to the battery. A loose one can silence a part.',
    legs: [
      { name: 'Windbreaker amplifier', path: ['speaker_amp', 'speaker_amp_plug', 'speaker_harness', 'speaker_connector', 'speaker_car_connector', { node: 'speaker_car_harness', colors: ['B'] }, 'wire_r_ground', 'wire_x07_rear', 'wire_x07_f', 'wire_f_rear_ground', ...x05, 'wire_i_rear_ground', 'wire_ground_console'] },
      { name: 'Radio', path: [radio, adapter, plug, 'wire_i_radio_ground', 'wire_ground_console'] },
      { name: 'Audio relay', path: ['wire_relay', 'wire_relay_plug', 'wire_i_relay_ground', 'wire_ground_dash'] },
    ],
  },
  windowPower: {
    name: 'Power for the windows', system: 'Windows', with: [...fuses, 'wire_ground_joint_bolt'], look: [.35, .8, -1],
    does: 'The window switch gets its power from the ignition switch, so the windows only work with the key ON.',
    legs: [
      { path: [...keyFeed, 'wire_f_window_feed', 'wire_fuse_block', 'wire_fuse_window', 'wire_f_window_power', 'door_window_switch_connector', 'door_window_switch'] },
      { name: 'Ground', branch: true, path: ['door_window_switch', 'door_window_switch_connector', 'wire_f_window_ground', 'wire_ground_joint'] },
    ],
  },
  windowMotors: {
    name: 'Window switch to motors', system: 'Windows', look: [.35, .8, -1],
    does: 'Each motor has two wires. The switch sends current through them one way to open the window and the other way to close it.',
    legs: [
      { name: 'Driver’s door', path: ['door_window_switch', 'door_window_switch_connector', 'wire_f_window_left', 'wire_x10', ...windowDoor('')] },
      { name: 'Passenger’s door', path: ['door_window_switch', 'door_window_switch_connector', 'wire_f_window_right', 'wire_x10_r', ...windowDoor('_r')] },
    ],
  },
  lockPower: {
    name: 'Power for the locks', system: 'Locks', with: [...fuses, 'wire_ground_joint_bolt'], look: [.35, .8, -1],
    does: 'The control module always has power, so the locks work without the key in the ignition.',
    legs: [
      { path: [battery, bay('BTN 2 fuse, 20 A'), 'wire_f_feed', 'wire_fuse_block', 'wire_fuse_lock', 'wire_f_lock_power', 'lock_module_plug', 'lock_module'] },
      { name: 'Ground', branch: true, path: ['lock_module', 'lock_module_plug', 'wire_f_lock_ground', 'wire_ground_joint'] },
      { name: 'Second ground', branch: true, path: ['lock_module', 'lock_module_plug', { name: 'Ground wire', colors: ['B/Y'] }, { name: 'Ground point', note: 'Front of the engine bay, passenger’s side' }] },
    ],
  },
  lockMotors: {
    name: 'Lock module to actuators', system: 'Locks', look: [.75, .85, -.5],
    does: 'The module sends a short pulse to both actuators, one way to lock and the other way to unlock.',
    legs: [
      { name: 'Driver’s door', path: ['lock_module', 'lock_module_plug', 'wire_f_lock_left', 'wire_x10', 'wire_d_lock', 'lock_actuator_plug', 'lock_actuator'] },
      { name: 'Passenger’s door', path: ['lock_module', 'lock_module_plug', 'wire_f_lock_right', 'wire_x10_r', 'wire_d_lock_r', 'lock_actuator_plug_r', 'lock_actuator_r'] },
    ],
  },
  lockSwitches: {
    name: 'Lock switches to module', system: 'Locks', with: ['wire_ground_joint_bolt'], look: [.75, .85, -.5],
    does: 'The keys, the lock switch and the remote only send a signal. The module then works both locks.',
    legs: [
      { name: 'Driver’s key', path: ['lock_key_switch', 'lock_key_switch_plug', some('wire_d_key', 'R/L'), 'wire_x10', some('wire_f_lock_signal', 'R/L'), 'lock_module_plug', 'lock_module'] },
      { name: 'Lock switch', path: ['lock_switch', some('wire_d_lock_switch', 'V'), 'wire_x10', some('wire_f_lock_signal', 'V'), 'lock_module_plug', 'lock_module'] },
      { name: 'Passenger’s key', path: ['lock_key_switch_r', 'lock_key_switch_plug_r', some('wire_d_key_r', 'V'), 'wire_x10_r', 'wire_f_lock_signal_right', 'lock_module_plug', 'lock_module'] },
      { name: 'Remote', path: [{ name: 'Keyless control module', note: 'Behind the glove box' }, { name: 'Lock and unlock wires', colors: ['V', 'R/L'] }, 'lock_module_plug', 'lock_module'] },
      { name: 'Driver’s side ground', branch: true, path: ['lock_key_switch', 'lock_key_switch_plug', some('wire_d_key', 'B'), 'wire_x10', { name: 'Ground wire', colors: ['B'] }, { name: 'Ground point', note: 'Front of the engine bay, driver’s side' }] },
      { name: 'Passenger’s side ground', branch: true, path: ['lock_key_switch_r', 'lock_key_switch_plug_r', some('wire_d_key_r', 'B'), 'wire_x10_r', 'wire_f_key_ground_right', 'wire_ground_joint'] },
    ],
  },
  mirrorPower: {
    name: 'Power for the mirrors', system: 'Mirrors', with: [...fuses, 'wire_ground_dash_bolt', 'dash_radio_plug', 'dash_radio'], look: [.35, .8, -1],
    does: 'The mirror switch shares its fuse with the radio. If both stop working, check the radio fuse first.',
    legs: [
      { path: [...keyFeed, 'wire_f_key', 'wire_fuse_block', 'wire_fuse_radio', 'wire_f_radio_key', ...x05, 'wire_i_radio_key', 'wire_i_mirror_power', 'mirror_switch_connector', 'mirror_switch'] },
      { name: 'Ground', branch: true, path: ['mirror_switch', 'mirror_switch_connector', 'wire_i_mirror_ground', 'wire_i_relay_ground', 'wire_ground_dash'] },
    ],
  },
  mirrorMotors: {
    name: 'Mirror switch to mirrors', system: 'Mirrors', look: [.35, .8, -1],
    does: 'Each mirror has two motors, one for up and down and one for left and right. The two motors share one of the three wires.',
    legs: [
      { name: 'Driver’s mirror', path: ['mirror_switch', 'mirror_switch_connector', 'wire_i_mirror_left', ...x05back, 'wire_f_mirror_left', 'wire_x10', ...mirrorDoor('')] },
      { name: 'Passenger’s mirror', path: ['mirror_switch', 'mirror_switch_connector', 'wire_i_mirror_right', ...x06, 'wire_f_mirror_right', 'wire_x10_r', ...mirrorDoor('_r')] },
      { name: 'Wire shared by both mirrors', path: ['mirror_switch', 'mirror_switch_connector', some('wire_i_mirror_left', 'BR'), ...x05back, some('wire_f_mirror_left', 'BR'), 'wire_f_mirror_common', 'wire_x10_r'] },
    ],
  },
  ...power,
  ...engineWiring,
  ...lights,
};
