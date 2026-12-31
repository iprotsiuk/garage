// Circuits the engine computer needs to run the engine. The format is explained in ../circuits.js.
const battery = { name: 'Battery', note: 'In the trunk' }, key = { name: 'Ignition switch', note: 'IG1 contact, key at ON' }, bay = note => ({ node: 'fuse_box', note }), fuse = (name, amps) => ({ node: 'wire_fuses', name: name + ' fuse', note: amps });
const relay = bay('Main relay, switched on by the engine computer'), pcm = note => ({ node: 'pwr_pcm', note });
const x08 = ['pwr_x08_e', 'pwr_x08_f'], x04 = ['pwr_x04_f', 'pwr_x04_em'];
const ignition = [key, 'wire_x03', { name: 'Ignition supply wire', colors: ['L'] }, 'wire_fuse_block', fuse('ENGINE', '15 A'), 'ecu_ignition_f', ...x04], sensors = [relay, 'ecu_relay_out_e', ...x08, 'ecu_relay_out_f', ...x04, 'ecu_relay_out_em'];
const coil = (n, cylinders) => ({ name: 'Signal for cylinders ' + cylinders, branch: true, path: ['pwr_pcm', 'pwr_pcm_plug', 'ecu_coil_' + n, 'ignition_coils'] });
const injector = n => ({ name: 'Injector ' + n, branch: true, path: ['ecu_injector_plug_' + n, 'ecu_injector_' + n, 'ecu_x14_inj', 'ecu_x14_em', `ecu_injector_${n}_em`, 'pwr_pcm_plug', pcm('Grounds the wire to open the injector')] });
const signal = (name, node, wire) => ({ name, branch: true, path: [node, wire, 'pwr_pcm_plug', 'pwr_pcm'] });
const ground = { node: 'ecu_ground_5', note: 'On the engine' };

export default {
  mainRelay: {
    name: 'Main relay and engine computer power', system: 'Engine', with: ['wire_fuses', 'pwr_pcm_bracket', 'pwr_x04_bracket', 'ecu_ground_5_bolt'], look: [-.6, 1, .5],
    does: 'With the key ON, the engine computer turns on the main relay. The relay then supplies the engine computer, the sensors, the injectors and the fuel pump relay. If the FUEL INJ fuse blows, the engine does not run.',
    legs: [
      { name: 'Key ON signal', path: [...ignition, 'ecu_ignition_em', 'pwr_pcm_plug', 'pwr_pcm'] },
      { name: 'Turning on the main relay', path: [battery, bay('FUEL INJ fuse, 30 A, then the coil of the main relay'), 'ecu_relay_coil_e', ...x08, 'ecu_relay_coil_f', ...x04, 'ecu_relay_coil_em', 'pwr_pcm_plug', pcm('Grounds the wire to turn on the relay')] },
      { name: 'Power through the main relay', path: [battery, bay('FUEL INJ fuse, 30 A, then the main relay'), 'ecu_relay_out_e', ...x08, 'ecu_relay_out_f', ...x04, 'ecu_relay_out_em', 'pwr_pcm_plug', 'pwr_pcm'] },
      { name: 'Memory, always on', path: [battery, bay('HEAD fuse, 40 A'), 'wire_f_room_feed', 'wire_fuse_block', fuse('ROOM', '10 A'), 'ecu_memory_f', ...x04, 'ecu_memory_em', 'pwr_pcm_plug', 'pwr_pcm'] },
      { name: 'Ground', branch: true, path: ['pwr_pcm', 'pwr_pcm_plug', 'ecu_ground', ground] },
    ],
  },
  fuelPump: {
    name: 'Fuel pump', system: 'Engine', with: ['fuel_pump', 'fuel_tank', 'ecu_pump_relay_bracket', 'ecu_pump_relay_bracket_screw', 'pwr_x04_bracket'], look: [-.8, 1.1, -.5],
    does: 'The fuel pump relay gets its power from the main relay. The engine computer turns the relay on while the engine starts and runs, and the pump in the tank runs.',
    legs: [
      { name: 'Power to the pump', path: [relay, 'ecu_fuel_power_e', ...x08, 'ecu_fuel_power_f', 'fuel_pump_relay', 'ecu_pump_power_f', 'wire_x07_f', 'wire_x07_rear', 'ecu_pump_power_r', { node: 'fuel_pump_cover', name: 'Fuel pump', note: 'In the tank, below this cover' }] },
      { name: 'Turning on the relay', branch: true, path: ['fuel_pump_relay', 'ecu_pump_control_f', ...x04, { node: 'ecu_pump_control_em', check: true }, 'pwr_pcm_plug', pcm('Grounds the wire to turn on the relay')] },
      { name: 'Ground', branch: true, path: ['fuel_pump_cover', 'ecu_pump_ground', { node: 'lamp_ground_rear', name: 'Rear ground', note: 'On the car body' }] },
    ],
  },
  engineSensors: {
    name: 'Crankshaft, camshaft and MAF sensors', system: 'Engine', with: ['ecu_ground_5_bolt'], look: [-.6, .9, 1],
    does: 'The crankshaft and camshaft position sensors tell the engine computer where the pistons and valves are. The MAF sensor measures the air. From this the engine computer works out when to inject fuel and when to make the sparks.',
    legs: [
      { name: 'Power', path: [...sensors, 'ecu_sensor_power', 'crank_sensor_connector'] },
      signal('Crankshaft position sensor signal', 'crank_sensor_connector', 'ecu_crank_signal'),
      { name: 'Camshaft position sensor power', branch: true, path: ['ecu_sensor_power', 'cam_sensor'] },
      signal('Camshaft position sensor signal', 'cam_sensor', 'ecu_cam_signal'),
      { name: 'MAF sensor power', branch: true, path: ['ecu_sensor_power', 'maf_sensor'] },
      signal('MAF sensor signal', 'maf_sensor', 'ecu_air_signal'),
      { name: 'Ground', branch: true, path: ['crank_sensor_connector', { node: 'ecu_sensor_ground', note: 'Shared by the three sensors' }, 'ecu_x16', 'ecu_ground_link', ground] },
    ],
  },
  ignitionCoils: {
    name: 'Ignition coils', system: 'Engine', with: ['ecu_ground_9_bolt', 'spark_plugs'], look: [-.6, 1, .6],
    does: 'With the key ON, both ignition coils have power. The engine computer sends each coil a signal, and the coil makes the sparks for two cylinders at once.',
    legs: [
      { name: 'Power', path: [...ignition, 'ecu_ignition_em', 'ecu_coil_power', 'ignition_coils'] },
      coil(1, '1 and 4'), coil(2, '2 and 3'),
      { name: 'Ground', branch: true, path: ['ignition_coils', 'ecu_coil_ground', 'ecu_x15_em', 'ecu_x15_inj', 'ecu_coil_ground_inj', { node: 'ecu_ground_9', note: 'On the engine' }] },
    ],
  },
  fuelInjectors: {
    name: 'Fuel injectors', system: 'Engine', with: ['fuel_distributor', 'fuel_distributor_fittings'], look: [-.9, .8, .6],
    does: 'The main relay supplies all four injectors. The engine computer opens each injector by grounding its wire. The longer it does so, the more fuel goes in.',
    legs: [
      { name: 'Power', path: [relay, 'ecu_fuel_power_e', ...x08, 'ecu_fuel_power_f', ...x04, 'ecu_injector_power_em', 'ecu_x14_em', 'ecu_x14_inj', { node: 'ecu_injector_power', note: 'To all four injectors' }] },
      ...[1, 2, 3, 4].map(injector),
    ],
  },
};
