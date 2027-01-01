// Wiring, stop by stop, from the diagrams of the 2006 2.0 for North America. Fields: data/circuits.js. A European car can differ, so check a color before you rely on it.
export { colors } from '../../shared/wiring.js';
const box = note => ({ node: 'fuse_box', note }), inside = note => ({ node: 'cabin_fuse_box', note }), body = { name: 'Car body', note: 'Every ground wire ends here', check: true };
const battery = 'battery', key = note => ({ node: 'ignition_switch', note }), lever = note => ({ node: 'steering_column', name: 'Light switch', note }), wiper = { node: 'steering_column', name: 'Wiper switch', note: 'On the steering column' }, computer = { node: 'pcm' };
const main = [battery, 'battery_plus', 'wire_battery'], on = [...main, box('IG KEY1 fuse, 40 A'), 'wire_key_main', key('ON position')], look = [.7, 1, .9], back = [.75, .85, -.6], holds = ['battery_minus', 'wire_ground'];
export default {
  charging: { name: 'Charging', system: 'Power', with: holds, look, does: 'The alternator feeds the car and charges the battery through the MAIN fuse. The engine computer sets the voltage.', legs: [
    { path: ['alternator', 'wire_charge', box('MAIN fuse, 120 A'), 'wire_battery', 'battery_plus', battery] },
    { name: 'Control by the engine computer', branch: true, path: ['alternator', 'wire_alt_sense', computer, 'wire_alt_control', 'alternator'] },
    { name: 'Ground', path: [battery, 'battery_minus', 'wire_ground', body] } ] },
  startCable: { name: 'Starting: battery cable', system: 'Power', with: holds, look, does: 'One thick cable takes battery power straight to the starter. No fuse protects it, so disconnect the battery before you work near the starter.', legs: [{ path: [battery, 'battery_plus', 'wire_starter', 'starter_terminals', 'starter'] }] },
  startKey: { name: 'Starting: key to starter', system: 'Power', look, does: 'At START the ignition switch pulls the starter relay. The switch on the clutch pedal lets that happen only with the pedal down.', legs: [
    { name: 'Battery to the relay', path: [...main, box('MAIN fuse, 120 A, then IG KEY2 fuse, 15 A'), 'wire_key_two', key('START position'), 'wire_start_key', box('Starter relay, coil')] },
    { name: 'Relay to the clutch pedal', branch: true, path: ['fuse_box', 'wire_start_clutch', 'clutch_switch', 'wire_start_pcm', computer] },
    { name: 'Relay to the starter', branch: true, path: ['fuse_box', 'wire_start_motor', 'starter_terminals', 'starter'] } ] },
  lowBeam: { name: 'Low beams', system: 'Lights', look, does: 'The light switch grounds the headlight relay. The relay feeds each low beam through a fuse of its own, so one blown fuse darkens only one side.', legs: [
    { name: 'Switch to the relay', path: [...main, box('MAIN fuse, 120 A, then the headlight relay'), 'wire_head_switch', lever('Headlight position'), 'wire_switch_ground', body] },
    { name: 'Left', branch: true, path: ['fuse_box', 'wire_low', 'low_beam_bulb', 'wire_low_ground', body] },
    { name: 'Right', branch: true, path: ['fuse_box', 'wire_low_right', 'low_beam_bulb_r', 'wire_low_ground_right', 'wire_low_ground', body] } ] },
  highBeam: { name: 'High beams', system: 'Lights', look, does: 'Both high beams get power whenever the headlights are on. The switch lights them by giving them ground.', legs: [
    { name: 'Left', path: [...main, box('Headlight relay, then HEAD fuse, 15 A'), 'wire_high', 'high_beam_bulb', 'wire_high_return', lever('High beam position'), 'wire_switch_ground', body] },
    { name: 'Right', branch: true, path: ['fuse_box', 'wire_high_right', 'high_beam_bulb_r', 'wire_high_return_right', 'wire_high_return'] } ] },
  parking: { name: 'Parking lights and taillights', system: 'Lights', look: back, does: 'The light switch grounds the parking light relay. The relay feeds the front parking lights, the taillights and the plate lights through the TAIL fuse.', legs: [
    { name: 'Switch to the relay', path: [...main, box('MAIN fuse, 120 A, TAIL fuse, 15 A, then the parking light relay'), 'wire_tail_switch', lever('First position'), 'wire_switch_ground', body] },
    { name: 'Front left', branch: true, path: ['fuse_box', 'wire_park', 'parking_bulb', 'wire_park_ground', body] },
    { name: 'Front right', branch: true, path: ['fuse_box', 'wire_park_right', 'parking_bulb_r', 'wire_park_ground_right', body] },
    { name: 'Rear left', branch: true, path: ['fuse_box', 'wire_tail_feed', 'tail_bulb', 'wire_rear_ground', body] },
    { name: 'Rear right', branch: true, path: ['wire_tail_feed', 'wire_tail_right', 'tail_bulb_r', 'wire_rear_ground_right', 'wire_rear_ground', body] } ] },
  plate: { name: 'License plate lights', system: 'Lights', with: ['plate_light_r'], look: back, does: 'They light up with the taillights and share their fuse.', legs: [{ path: [...main, box('TAIL fuse, 15 A, then the parking light relay'), 'wire_tail_feed', 'wire_plate_feed', 'plate_light', 'wire_plate_ground', body] }] },
  turn: { name: 'Turn signals', system: 'Lights', look: back, does: 'The lever tells the flasher module which side to flash. The small lights on the front fenders flash along on European cars. Their wires aren’t in the diagrams we have.', legs: [
    { name: 'Key to the lever', path: [...on, 'wire_key_on', inside('METER fuse, 15 A'), 'wire_turn_feed', { node: 'steering_column', name: 'Turn signal switch' }, 'wire_turn_switch', 'flasher_module'] },
    { name: 'Front left', branch: true, path: ['flasher_module', 'wire_turn_front', 'front_turn_bulb', 'wire_turn_ground', body] },
    { name: 'Front right', branch: true, path: ['flasher_module', 'wire_turn_front_right', 'front_turn_bulb_r', 'wire_turn_ground_right', body] },
    { name: 'Rear left', branch: true, path: ['flasher_module', 'wire_turn_rear', 'rear_turn_bulb', 'wire_rear_ground', body] },
    { name: 'Rear right', branch: true, path: ['flasher_module', 'wire_turn_rear_right', 'rear_turn_bulb_r', 'wire_rear_ground_right', 'wire_rear_ground', body] } ] },
  hazard: { name: 'Hazard lights', system: 'Lights', look, does: 'The flasher module has a feed that is always live, so the hazard lights work without the key.', legs: [{ path: [...main, box('HAZARD fuse, 10 A'), 'wire_hazard_feed', 'flasher_module', 'wire_hazard_switch', 'hazard_switch', 'wire_hazard_ground', body] }] },
  brakeLights: { name: 'Brake lights', system: 'Lights', look: back, does: 'The switch on the brake pedal feeds all three brake lights. They work without the key. The horn relay shares their fuse.', legs: [
    { name: 'Battery to the pedal', path: [...main, box('STOP fuse, 10 A'), 'wire_brake_feed', 'brake_switch'] },
    { name: 'Left', branch: true, path: ['brake_switch', 'wire_brake_rear', 'tail_bulb', 'wire_rear_ground', body] },
    { name: 'Right', branch: true, path: ['wire_brake_rear', 'wire_brake_right', 'tail_bulb_r', 'wire_rear_ground_right', 'wire_rear_ground', body] },
    { name: 'Third brake light', branch: true, path: ['wire_brake_rear', 'wire_brake_high', 'third_brake_light', 'wire_brake_high_ground', body] } ] },
  reverse: { name: 'Back-up lights', system: 'Lights', look: back, does: 'A switch in the gearbox closes in reverse. The lights need the key ON.', legs: [
    { path: [...on, 'wire_key_on', inside('METER fuse, 15 A'), 'wire_reverse_feed', 'reverse_switch', 'wire_reverse_rear', 'reverse_bulb', 'wire_rear_ground', body] },
    { name: 'Right', branch: true, path: ['wire_reverse_rear', 'wire_reverse_right', 'reverse_bulb_r', 'wire_rear_ground_right', 'wire_rear_ground', body] } ] },
  fan: { name: 'Radiator fan', system: 'Engine', look, does: 'The engine computer switches three relays. Together they give the fan its speeds.', legs: [
    { path: [...main, box('MAIN fuse, 120 A, FAN fuse, 30 A, then relays 1 and 2'), 'wire_fan', 'cooling_fans', 'wire_fan_ground', { ...body, note: 'One wire goes through relay 3 first' }] },
    { name: 'Control', branch: true, path: ['fuse_box', 'wire_fan_control', computer] } ] },
  fuelPump: { name: 'Fuel pump', system: 'Engine', look: back, does: 'The engine computer switches the relay. The same plug on the tank carries the fuel gauge signal.', legs: [
    { path: [...main, box('FUEL PUMP fuse, 15 A, then its relay'), 'wire_pump_feed', 'fuel_pump', 'wire_pump_ground', body] },
    { name: 'Control', branch: true, path: ['fuse_box', 'wire_pump_control', computer] },
    { name: 'Fuel gauge', branch: true, path: ['fuel_pump', 'wire_fuel_gauge', 'gauges'] } ] },
  windows: { name: 'Power windows', system: 'Comfort', look: back, does: 'The switch turns each motor one way or the other by swapping plus and minus on its two wires.', legs: [
    { path: [...main, box('Ignition relay, then P.WIND fuse, 20 A'), 'wire_window_feed', { node: 'console', name: 'Window switch', note: 'On the center console' }] },
    { name: 'Left', branch: true, path: ['console', 'wire_window_left', 'window_motor'] },
    { name: 'Right', branch: true, path: ['console', 'wire_window_right', 'window_motor_r'] },
    { name: 'Ground', branch: true, path: ['console', 'wire_window_ground', body] } ] },
  defrost: { name: 'Rear window heater', system: 'Comfort', look: back, does: 'The heater of the hardtop window plugs in behind the seats. The button on the climate control switches its relay.', legs: [
    { path: [...main, box('DEFOG fuse, 20 A, then its relay'), 'wire_defrost', 'rear_window', 'wire_defrost_ground', body] },
    { name: 'Control', branch: true, path: ['fuse_box', 'wire_defrost_switch', 'climate_control'] } ] },
  mirrors: { name: 'Power mirrors', system: 'Comfort', look: back, does: 'The switch sends power to one of two motors in each mirror. In the diagram the switch sits in the driver’s door.', legs: [
    { path: [...on, 'wire_acc', inside('ACC fuse, 7.5 A'), 'wire_mirror_feed', { name: 'Mirror switch', check: true }, 'wire_mirror_left', 'mirror'] },
    { name: 'Right', branch: true, path: ['wire_mirror_feed', 'wire_mirror_right', 'mirror_r'] },
    { name: 'Ground', branch: true, path: ['wire_mirror_feed', 'wire_mirror_ground', body] } ] },
  wipers: { name: 'Wipers and washer', system: 'Comfort', look, does: 'The switch feeds the slow or the fast winding of the motor. A third wire lets the motor run on until the wipers are parked.', legs: [
    { path: [...main, box('Ignition relay, then WIPER fuse, 20 A'), 'wire_wiper_feed', wiper, 'wire_wiper_run', 'wiper_motor', 'wire_wiper_ground', body] },
    { name: 'Parking the wipers', branch: true, path: ['fuse_box', 'wire_wiper_park', 'wiper_motor'] },
    { name: 'Washer', branch: true, path: ['steering_column', 'wire_washer', 'washer_pump', 'wire_washer_ground', body] } ] },
  horn: { name: 'Horn', system: 'Comfort', look, does: 'The steering wheel button grounds the horn relay.', legs: [
    { name: 'Button to the relay', path: [...main, box('STOP fuse, 10 A, then the horn relay'), 'wire_horn_switch', { node: 'steering_wheel', name: 'Horn switch' }] },
    { name: 'Relay to the horn', branch: true, path: ['fuse_box', 'wire_horn', 'horn'] } ] },
  radioPower: { name: 'Power for the radio', system: 'Bose sound', look: back, does: 'One wire is always live and keeps the clock and the stations. The other switches the radio on with the key.', legs: [
    { path: [...main, box('ROOM fuse, 15 A'), 'wire_radio_feed', 'radio', 'wire_radio_ground', body] },
    { name: 'With the key', path: [...on, 'wire_acc', inside('ACC fuse, 7.5 A'), 'wire_radio_key', 'radio'] } ] },
  ampPower: { name: 'Power for the Bose amplifier', system: 'Bose sound', look: back, does: 'The amplifier has a feed that is always live. If all speakers are silent, look at the AUDIO fuse first.', legs: [{ path: [...main, box('BTN fuse, 30 A'), 'wire_amp_main', inside('AUDIO fuse, 20 A'), 'wire_amp_feed', 'bose_amplifier', 'wire_amp_ground', body] }] },
  sound: { name: 'Radio to the seven speakers', system: 'Bose sound', with: ['wire_amp_link'], look: back, does: 'The radio sends a weak signal to the amplifier behind the seats. The amplifier drives all seven speakers. A new radio without an adapter doesn’t fit this system.', legs: [
    { path: ['radio', 'wire_amp_signal', 'bose_amplifier'] },
    { name: 'Dash', branch: true, path: ['bose_amplifier', 'wire_speaker_dash', 'dash_speaker'] },
    { name: 'Left door, two speakers', branch: true, path: ['bose_amplifier', 'wire_speaker_left', { node: 'door_trim', name: 'Left door speakers', note: 'Woofer and upper speaker' }] },
    { name: 'Right door, two speakers', branch: true, path: ['bose_amplifier', 'wire_speaker_right', { node: 'door_trim_r', name: 'Right door speakers', note: 'Woofer and upper speaker' }] },
    { name: 'Behind the seats, two speakers', branch: true, path: ['bose_amplifier', 'wire_speaker_rear', 'rear_speakers'] } ] },
  coils: { name: 'Ignition coils', system: 'Engine', look, does: 'All four coils get power as soon as the key is ON. The engine computer fires each one through a wire of its own.', legs: [
    { path: [...main, box('Ignition relay, then ENGINE fuse, 15 A'), 'wire_coil_feed', 'coil_connectors', 'ignition_coils', 'wire_coil_ground', body] },
    { name: 'Signals', branch: true, path: ['ignition_coils', 'wire_coil_signal', computer] } ] },
  injectors: { name: 'Fuel injectors', system: 'Engine', look, does: 'The main relay feeds all four. The engine computer opens each one by giving it ground.', legs: [{ path: [...main, box('Main relay, then EGI INJ fuse, 10 A'), 'wire_injector_feed', 'injectors', 'wire_injector_signal', computer] }] },
  engineSensors: { name: 'Engine sensors', system: 'Engine', look, does: 'They tell the engine computer how fast the engine turns, how warm it is and how much air it gets.', legs: [
    { name: 'Crankshaft', path: ['crank_sensor', 'wire_crank_sense', computer] },
    { name: 'Camshaft', path: ['cam_sensor', 'wire_cam_sense', computer] },
    { name: 'Coolant temperature', path: ['coolant_sensor', 'wire_coolant_sense', computer] },
    { name: 'Air flow and air temperature', path: [box('Main relay, then EGI COMP2 fuse, 10 A'), 'wire_air_feed', 'air_flow_sensor', 'wire_air_sense', computer] },
    { name: 'Throttle', path: ['throttle_body', 'wire_throttle_wires', computer] } ] },
  oxygen: { name: 'Oxygen sensors', system: 'Engine', look, does: 'The key feeds the heaters of both sensors. The engine computer switches the heaters and reads the signals.', legs: [
    { name: 'Front', path: [...main, box('Ignition relay, then ENGINE fuse, 15 A'), 'wire_o2_feed', 'oxygen_sensor_front', 'wire_o2_front', computer] },
    { name: 'Rear', branch: true, path: ['wire_o2_feed', 'oxygen_sensor_rear', 'wire_o2_rear', computer] } ] },
  oilGauge: { name: 'Oil pressure gauge', system: 'Engine', look, does: 'One wire from a switch on the engine. The needle can’t show how high the pressure is, only that there is some.', legs: [{ path: ['oil_pressure_sensor', 'wire_oil_switch', 'gauges'] }] },
  compressor: { name: 'A/C compressor', system: 'Comfort', look, does: 'The engine computer switches the A/C relay. The relay feeds the magnetic clutch of the compressor.', legs: [
    { path: [...main, box('MAG fuse, 7.5 A, then the A/C relay'), 'wire_ac_clutch', 'ac_compressor', { ...body, note: 'Through the engine itself' }] },
    { name: 'Control', branch: true, path: ['fuse_box', 'wire_ac_control', computer] } ] },
  stability: { name: 'ABS and stability control: power', system: 'Brakes', look, does: 'Two fuses feed the unit all the time, one for the pump and one for the valves. A third one wakes it with the key.', legs: [
    { path: [...main, box('ABS fuses, 30 A and 40 A'), 'wire_abs_feed', 'abs_unit', 'wire_abs_ground', body] },
    { name: 'With the key', branch: true, path: [box('Ignition relay, then ENGINE fuse, 15 A'), 'wire_abs_key', 'abs_unit'] },
    { name: 'Brake pedal', branch: true, path: ['brake_switch', 'wire_abs_brake', 'abs_unit'] } ] },
  wheelSpeed: { name: 'ABS and stability control: sensors', system: 'Brakes', look: back, does: 'Each wheel has a sensor with two wires. The combined sensor under the console feels how the car turns and slides.', legs: [
    { name: 'Left front', path: ['front_abs_sensor', 'wire_speed_front', 'abs_unit'] },
    { name: 'Right front', path: ['front_abs_sensor_r', 'wire_speed_front_right', 'abs_unit'] },
    { name: 'Left rear', path: ['rear_abs_sensor', 'wire_speed_rear', 'abs_unit'] },
    { name: 'Right rear', path: ['rear_abs_sensor_r', 'wire_speed_rear_right', 'abs_unit'] },
    { name: 'Turning and sliding', path: ['combined_sensor', 'wire_yaw_sense', 'abs_unit'] } ] },
  dataLines: { name: 'Data lines and diagnostic socket', system: 'Power', look, does: 'Two twisted wires join all control units, so they share what they know. A code reader listens at the socket.', legs: [
    { name: 'Power of the socket', path: [...main, box('ROOM fuse, 15 A'), 'wire_socket_feed', 'diagnostic_socket', 'wire_socket_ground', body] },
    { name: 'Engine', branch: true, path: ['diagnostic_socket', 'wire_data_engine', computer] },
    { name: 'Brakes', branch: true, path: ['diagnostic_socket', 'wire_data_abs', 'abs_unit'] },
    { name: 'Gauges', branch: true, path: ['diagnostic_socket', 'wire_data_gauges', 'gauges'] },
    { name: 'Steering angle', branch: true, path: ['diagnostic_socket', 'wire_data_steering', { node: 'steering_column', name: 'Steering angle sensor' }] },
    { name: 'Card key', branch: true, path: ['diagnostic_socket', 'wire_data_keyless', 'keyless_module'] } ] },
  locks: { name: 'Central locking', system: 'Comfort', look: back, does: 'The keyless control unit turns the lock motors one way or the other by swapping plus and minus on their two wires.', legs: [
    { path: [...main, box('BTN fuse, 30 A'), 'wire_amp_main', inside('D.LOCK fuse, 20 A'), 'wire_lock_feed', 'keyless_module', 'wire_lock_ground', body] },
    { name: 'Left', branch: true, path: ['keyless_module', 'wire_lock_left', 'door_latch'] },
    { name: 'Right', branch: true, path: ['keyless_module', 'wire_lock_right', 'door_latch_r'] },
    { name: 'Second feed', branch: true, path: [box('ROOM fuse, 15 A'), 'wire_lock_room', 'keyless_module'] } ] },
  cardKey: { name: 'Card key', system: 'Comfort', look: back, does: 'The aerials wake the card key when you press the button on a door handle or the start knob. If the unit knows the card, it unlocks the door or the steering.', legs: [
    { name: 'Left door', path: ['keyless_module', 'wire_antenna_left', 'door_key_antenna'] },
    { name: 'Right door', branch: true, path: ['keyless_module', 'wire_antenna_right', 'door_key_antenna_r'] },
    { name: 'Steering lock', branch: true, path: ['keyless_module', 'wire_steering_lock', { node: 'ignition_switch', name: 'Steering lock and start knob' }] } ] },
  trunkOpener: { name: 'Trunk opener', system: 'Comfort', look: back, does: 'The keyless control unit, or the button, grounds the relay. A cancel switch in the trunk turns the opener off for good: look at it first.', legs: [
    { path: [...main, box('ROOM fuse, 15 A'), 'wire_trunk_feed', 'trunk_relay', 'wire_trunk_motor', 'trunk_latch', 'wire_trunk_ground', body] },
    { name: 'Control', branch: true, path: ['trunk_relay', 'wire_trunk_signal', 'keyless_module'] } ] },
  cabinFan: { name: 'Cabin fan', system: 'Comfort', look: back, does: 'The blower relay feeds the motor. The fan control sits between the motor and the ground and lets more or less current through, as the A/C controls ask.', legs: [
    { path: [...main, box('HEATER fuse, 40 A, then the blower relay'), 'wire_blower_feed', 'blower_motor', 'wire_blower_return', 'blower_control', 'wire_blower_ground', body] },
    { name: 'Speed', branch: true, path: ['climate_control', 'wire_blower_sense', 'blower_control'] } ] },
  climate: { name: 'A/C controls', system: 'Comfort', look: back, does: 'The controls set the fan and the flaps. For cold air they pull a wire to ground through the pressure switch, and the engine computer then starts the compressor. The diagram is of a car without automatic A/C.', legs: [
    { path: [...on, inside('A/C fuse, 7.5 A'), 'wire_climate_feed', 'climate_control', 'wire_climate_ground', body] },
    { name: 'Air direction', branch: true, path: ['climate_control', 'wire_climate_flap', 'air_flap_motor'] },
    { name: 'Request for cold air', path: ['climate_control', 'wire_ac_request', 'ac_pressure_switch', 'wire_ac_pressure', computer] } ] },
};
