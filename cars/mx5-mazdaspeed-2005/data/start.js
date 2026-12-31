// What happens from the key to the running engine, step by step, for js/start.js.
// kinds: what runs along the wires and pipes: [name, color, 'wide' if the pipes are].
// moves, belts, engine: what turns, written as in the data/drive.js of a car that drives. `reach`: how far a part goes that `set` of a step moves, in degrees.
// steps: `do` and `text` are read. `part` is the one that is marked, `parts` stay solid, and so does everything on a flow. `around`: what is seen through, without it the whole car.
// look: from where it is seen, [driver's side, up, forward]. fit: what the picture has to hold, else all solid parts. crank: turns of the crankshaft in a second, slowed down. flows: 3D object names in the order it takes them, `beat` = pulses in one turn of the crankshaft. strokes: the cylinders to look into.
import circuits from './power/circuits.js';

const leg = (circuit, i) => circuits[circuit].legs[i].path.map(s => typeof s === 'string' ? s : s.node).filter(Boolean);
const flow = (kind, ...path) => ({ kind, path }), wire = (kind, circuit, i) => flow(kind, ...leg(circuit, i));
const CRANK = .7, turns = (x, y, r, ...nodes) => ({ nodes, by: 'crank', at: [x, y, 0], axis: [0, 0, 1], times: CRANK / r });

const battery = ['pwr_battery', 'pwr_battery_tray', 'pwr_battery_clamp', 'pwr_battery_mounts'], starter = ['pwr_starter', 'pwr_starter_housing', 'pwr_starter_boot'];
const pedal = ['pedal_clutch', 'pedal_pad', 'pedal_pad_nuts', 'pedal_stopper', 'pedal_bushings', 'pedal_clevis_pin', 'pedal_clevis_spacer', 'pedal_clevis_washer', 'pedal_clevis_clip'], rod = ['pedal_clevis', 'pedal_push_rod', 'pedal_push_rod_locknut', 'pedal_master_piston'];
const pulley = ['crank_pulley', 'crank_pulley_bolts', 'crank_pulley_boss', 'crank_pulley_lock_bolt', 'crank_sensor_plate'], sprocket = ['crank_sprocket', 'crank_sprocket_key'];
const timing = [...sprocket, 'cam_sprocket_exhaust', 'cam_sprocket_intake', 'timing_belt', 'timing_idler', 'timing_tensioner'], front = [...pulley, 'alternator_belt', 'water_pump_pulley', 'water_pump_pulley_bolts', 'alternator_pulley', 'power_steering_belt', 'power_steering_pulley', 'ac_pulley'];
const block = ['engine_block', 'cylinder_head', 'valve_cover', 'oil_pan'], engine = [...block, 'intake_manifold', 'exhaust_manifold', 'alternator', 'gearbox'];
// inside the engine. The crankshaft stands at 0 with cylinder 1 at the top as it fires. Then follow cylinders 3, 4 and 2, half a turn apart
const all = (...names) => [1, 2, 3, 4].flatMap(n => names.map(name => `${name}_${n}`)), FIRES = { 1: 0, 3: 180, 4: 360, 2: 540 }, z = { 1: -.81, 2: -1.71, 3: -2.61, 4: -3.51 };
const crank = ['crankshaft', 'main_bearings', ...all('connecting_rods', 'pistons')], valves = ['intake_camshaft', 'exhaust_camshaft', ...all('intake_valves', 'intake_valve_springs', 'exhaust_valves', 'exhaust_valve_springs')], inside = [...crank, ...valves, 'spark_plugs'];
const one = ['intake_valves_1', 'intake_valve_springs_1', 'exhaust_valves_1', 'exhaust_valve_springs_1'];
const clutch = ['clutch_disc', 'clutch_pressure_plate', 'clutch_cover', 'clutch_diaphragm', 'clutch_release_bearing', 'clutch_fork_arm', 'clutch_release_fork'], drive = ['starter_pinion', 'starter_armature', 'starter_plunger', 'starter_fork', 'starter_winding', 'starter_contacts', 'starter_brushes'];
const opens = (kind, peak, slide, foot, long) => Object.keys(FIRES).map(n => ({ peak: (FIRES[n] + peak) % 720, high: .088, parts: [{ nodes: [`${kind}_valves_${n}`], slide }, { nodes: [`${kind}_valve_springs_${n}`], at: [...foot, 0], along: slide.map(v => -v), long, squeeze: 1 }] }));
const sensorWires = ['engine_harness_front', 'engine_harness', 'pwr_pcm_plug', 'pwr_pcm'];

export default {
  name: 'Starting the engine',
  kinds: { battery: ['Battery power', '#e0342b'], signal: ['Signal', '#1f7be0'], charge: ['Charging current', '#1f9d4d'], fluid: ['Clutch fluid', '#9a5a1c'], fuel: ['Fuel', '#e07a12'], air: ['Air', '#1ba0b8', 'wide'] },
  engine: {
    at: [.07, -4.45, 0], tilt: 0, stroke: .85, rod: 1.329, pistons: ['pistons_'], rods: ['connecting_rods_'], cylinders: Object.keys(FIRES).map(n => ({ name: +n, bank: 90, throw: 90 + FIRES[n], z: z[n] })),
    valves: [...opens('intake', 470, [.4494, -.8934, 0], [-.3153, 2.5091], .4177), ...opens('exhaust', 250, [-.4843, -.8749, 0], [.3455, 2.5037], .4431)],
  },
  // the four strokes, from the crankshaft: middle of the cylinders and their radius, piston pin to piston top, roof of the cylinder, tip of the plug. in, out: middle of the pair of valves, where its port comes from, half the way between the two
  burn: { x: .01, radius: .415, crown: .38, roof: 2.28, plug: 2.2, in: { seat: [-.185, 2.22], port: [-.52, 2.62], pair: .0875 }, out: { seat: [.205, 2.22], port: [.56, 2.6], pair: .0875 } },
  moves: [
    { nodes: [...pulley, ...sprocket, 'crankshaft', 'flywheel', 'clutch_cover'], by: 'crank', at: [.07, -4.45, 0], axis: [0, 0, 1] },
    { nodes: ['cam_sprocket_exhaust', 'exhaust_camshaft'], by: 'cam', at: [.74, -1.36, 0], axis: [0, 0, 1] }, { nodes: ['cam_sprocket_intake', 'intake_camshaft'], by: 'cam', at: [-.535, -1.365, 0], axis: [0, 0, 1] },
    turns(.07, -2.94, .74, 'water_pump_pulley', 'water_pump_pulley_bolts'), turns(-1.7, -3.5, .3, 'alternator_pulley'), turns(1.7, -3.02, .57, 'power_steering_pulley'), turns(1.7, -4.6, .59, 'ac_pulley'),
    { nodes: pedal, by: 'pedal', at: [5.74, -.831, -6.39], axis: [1, 0, 0] },
    { nodes: rod, goes: { with: 'pedal', far: [0, 0, .16] } },
    // clutch: the fork pushes the bearing, the bearing pushes the fingers, and their outer edge lets the pressure plate go back
    { nodes: ['clutch_release_fork', 'clutch_fork_arm'], by: 'pedal', at: [-.55, -4.45, -5.2], axis: [0, 1, 0], times: .14 },
    { nodes: ['clutch_release_bearing'], goes: { with: 'pedal', far: [0, 0, .035] } },
    { nodes: ['clutch_diaphragm'], by: 'crank', at: [.07, -4.45, 0], axis: [0, 0, 1], goes: { with: 'pedal', z: -4.72, to: .71 } }, { nodes: ['clutch_pressure_plate'], by: 'crank', at: [.07, -4.45, 0], axis: [0, 0, 1], goes: { with: 'pedal', far: [0, 0, -.02] } },
    { nodes: ['clutch_disc'], by: 'pedal.off', at: [.07, -4.45, 0], axis: [0, 0, 1] },
    // starter: the plunger goes in, the fork pushes the pinion into the ring gear of the flywheel, and 126 teeth turn 9
    { nodes: ['starter_plunger'], goes: { with: 'starter', far: [0, 0, .11] } }, { nodes: ['starter_fork'], by: 'starter', at: [-1.49, -3.257, -3.785], axis: [1, 0, 0] },
    { nodes: ['starter_pinion'], by: 'starter.on', at: [-1.43, -3.62, 0], axis: [0, 0, 1], times: -14, goes: { with: 'starter', far: [0, 0, -.18] } }, { nodes: ['starter_armature'], by: 'starter.on', at: [-1.43, -3.62, 0], axis: [0, 0, 1], times: -14 },
  ],
  reach: { pedal: -23.5, starter: 26.4 },
  // pulleys: x and y from the crankshaft, radius and 1 for counterclockwise or -1, in order around the belt. `turn`: how far the belt goes for a turn of the crankshaft by one radian
  belts: [
    { node: 'timing_belt', turn: .24, z: -.124, wide: .2, long: .14, pulleys: [[0, 0, .22, 1], [.795, 1.7, .29, -1], [.67, 3.09, .43, 1], [-.605, 3.085, .43, 1], [-.795, 1.7, .29, -1]] },
    { node: 'alternator_belt', turn: CRANK, z: .45, wide: .12, long: .14, pulleys: [[0, 0, .66, 1], [0, 1.51, .69, 1], [-1.77, .95, .23, 1]] },
    { node: 'power_steering_belt', turn: CRANK, z: .7, wide: .12, long: .14, pulleys: [[0, 0, .64, 1], [1.63, -.15, .54, 1], [1.63, 1.43, .53, 1]] },
  ],
  steps: [
    { do: 'The key is off', text: 'The battery in the trunk always feeds three things: the starter cable, the engine bay fuse box and the ignition switch.',
      parts: [...battery, ...starter, 'wire_fuses', 'cluster_column'], look: [-.75, .85, -.5], flows: [wire('battery', 'mainPower', 0), wire('battery', 'startKey', 0)] },
    { do: 'Turn the key to ON', text: 'The ignition switch passes power on to the interior fuse box. The engine computer switches on the main relay, which gives it full power. The charge warning light comes on.',
      parts: ['wire_fuses', 'cluster_column', 'cluster_new_case', 'pwr_pcm', 'pwr_pcm_plug'], look: [-.4, .8, -.8], fit: ['pwr_pcm', 'wire_x03', 'fuse_box', 'wire_fuse_block', 'cluster_column'], flows: [wire('battery', 'startKey', 0), wire('battery', 'mainPower', 4), wire('signal', 'charging', 3)] },
    { do: 'Press the clutch pedal all the way down', text: 'The pedal closes the starter interlock switch. Without it, the starter gets no signal. Clutch fluid moves the release fork. The release bearing takes the pressure off the clutch disc, and the engine can turn without the transmission.',
      part: 'pedalClutch', parts: [...pedal, ...rod, 'pedal_bracket', 'pedal_interlock_switch', ...clutch, 'flywheel'], look: [.8, .55, -.75], set: { pedal: 1 }, flows: [flow('fluid', 'clutch_master_cylinder', 'clutch_pipe', 'clutch_hose', 'clutch_release_cylinder')] },
    { do: 'Turn the key to START', text: 'The ignition switch sends 12 V through the closed interlock switch to terminal S of the starter.',
      parts: [...pedal, ...rod, ...starter, 'cluster_column'], look: [-.5, 1, .7], set: { pedal: 1 }, flows: [wire('signal', 'startKey', 1), wire('signal', 'startKey', 2)] },
    { do: 'The starter engages', text: 'The magnetic switch pulls in its plunger. The fork pushes the drive pinion, a small gear, into the teeth around the flywheel. Then the plunger connects the battery cable to the motor, and the motor turns.',
      part: 'starterPinion', parts: [...drive, 'flywheel'], around: [...starter, 'pwr_starter_plug', 'pwr_start_e', 'engine_block', 'oil_pan'], look: [-1, .3, .2], fit: starter, set: { pedal: 1, starter: 1 }, crank: .1, flows: [flow('signal', 'pwr_start_e', 'pwr_starter_plug', 'starter_winding'), flow('battery', 'pwr_cable_battery', 'pwr_starter_boot', 'starter_contacts', 'starter_brushes')] },
    { do: 'The starter turns the engine', text: 'The crankshaft moves the pistons. The timing belt turns both camshafts, which open the valves. A camshaft turns once for every two turns of the crankshaft.',
      parts: [...timing, 'crank_pulley', ...inside, 'flywheel'], around: block, look: [-1, .3, .75], set: { pedal: 1, starter: 1 }, crank: .3 },
    { do: 'The sensors find the position', text: 'A toothed plate turns with the crankshaft. Each tooth that passes the crankshaft position sensor gives a pulse. The camshaft position sensor does the same for the camshafts. From both signals the engine computer works out which cylinder needs fuel and spark next.',
      part: 'crankSensorBody', parts: ['crank_sensor_plate', 'crankshaft', 'intake_camshaft', 'exhaust_camshaft', 'crank_sensor', 'cam_sensor', ...timing], around: engine, look: [-.4, .3, 1], fit: ['crank_sensor_plate', 'crank_sensor', 'cam_sensor', 'timing_belt', 'intake_camshaft', 'exhaust_camshaft'], set: { pedal: 1, starter: 1 }, crank: .2,
      flows: [{ ...flow('signal', 'crank_sensor', 'crank_sensor_wire', 'crank_sensor_connector', 'crank_sensor_lead', ...sensorWires), beat: 4 }, { ...flow('signal', 'cam_sensor', 'cam_sensor_lead', ...sensorWires), beat: .5 }] },
    { do: 'The fuel pump runs', text: 'The engine computer switches on the fuel pump relay. The pump in the tank pushes fuel through the filter and the pipe under the car to the fuel rail on the engine. A regulator beside the pump lets what is too much go back into the tank.', specs: [['Fuel line pressure', '53–61 psi (370–420 kPa)']],
      parts: ['fuel_pump', 'fuel_pump_relay'], look: [-.8, .75, .25], set: { pedal: 1, starter: 1 }, crank: .3, flows: [flow('fuel', 'fuel_pump', 'fuel_pump_cover', 'fuel_tank_hoses', 'fuel_filter', 'underbody_fuel_pipe', 'fuel_feed_hose_rear', 'pulsation_damper', 'fuel_feed_hose_front', 'fuel_distributor')] },
    { do: 'The engine takes in air', text: 'The pistons pull in air through the air filter, the turbocharger and the intercooler. The throttle is closed, so the air takes the idle air passage around it.',
      parts: [...all('intake_valves', 'intake_valve_springs', 'pistons', 'connecting_rods'), 'intake_camshaft', 'crankshaft'], around: engine, look: [.25, .7, 1], set: { pedal: 1, starter: 1 }, crank: .3,
      flows: [flow('air', 'air_box', 'maf_sensor', 'air_hose_1', 'air_pipe_1', 'air_hose_4', 'turbocharger', 'air_pipe_2', 'air_hose_3', 'air_pipe_1', 'air_hose_2', 'air_pipe_3', 'air_hose_5', 'air_pipe_4', 'air_hose_6', 'charge_air_cooler', 'air_hose_7', 'air_pipe_5', 'air_hose_8', 'throttle_elbow', 'throttle_body', 'intake_manifold')] },
    { do: 'The injectors add fuel', text: 'Each injector sprays fuel into the air in front of the two intake valves of its cylinder. The valves open, and the piston on its way down pulls in both.',
      part: 'intakeValves', parts: ['fuel_distributor_fittings', ...valves, ...crank], around: [...block, 'intake_manifold'], look: [-1, .5, .45], fit: ['fuel_distributor', ...valves, ...all('pistons')], set: { pedal: 1, starter: 1 }, crank: .3,
      flows: [flow('fuel', 'fuel_feed_hose_front', 'fuel_distributor'), ...Object.values(z).map(z => flow('fuel', 'fuel_distributor', 'fuel_distributor_fittings', [-.115, -2.15, z]))] },
    { do: 'Inside one cylinder', text: 'This is cylinder 1 from the front. Every cylinder repeats these four strokes, in two turns of the crankshaft.',
      parts: ['crankshaft', 'pistons_1', 'connecting_rods_1', 'intake_camshaft', 'exhaust_camshaft', ...one, 'spark_plugs'], around: ['engine_block', 'cylinder_head'], look: [-.35, .1, 1], fit: ['pistons_1', 'connecting_rods_1', ...one], set: { pedal: 1, starter: 1 }, crank: .12, strokes: [1] },
    { do: 'The spark plugs fire', text: 'The cylinders fire in the order 1, 3, 4, 2, so one of them is always pushing. Each ignition coil fires two plugs at the same time: 1 and 4, or 2 and 3. Only one of the two cylinders holds a mixture to burn. The other is letting out its burnt gas, and the spark there does nothing. Now the engine turns by itself.',
      part: 'coils', parts: [...inside, 'ignition_coils'], around: ['engine_block', 'cylinder_head'], look: [-1, .28, .4], fit: [...inside], set: { pedal: 1, starter: 1 }, crank: .16, strokes: [1, 2, 3, 4], flows: [flow('signal', 'pwr_pcm_plug', 'engine_harness', 'ignition_harness_branch')] },
    { do: 'Release the key', text: 'The key springs back to ON and the signal to the starter stops. A spring pushes the plunger back, the drive pinion comes out of the flywheel, and the starter stops. The engine keeps running.',
      part: 'starterPinion', parts: [...drive, 'flywheel', ...inside, ...timing, ...front], around: [...block, ...starter, 'pwr_starter_plug', 'pwr_start_e'], look: [-1, .4, .75], set: { pedal: 1 }, crank: .8 },
    { do: 'The alternator charges the battery', text: 'The alternator belt turns the alternator. The alternator supplies the car and charges the battery, and the charge warning light goes out.', specs: [['Idle speed', '750–850 rpm']],
      part: 'alternator', parts: [...battery, ...front], look: [-.75, .85, .5], set: { pedal: 1 }, crank: .8, flows: [wire('charge', 'charging', 0)] },
    { do: 'Let the clutch pedal up in neutral', text: 'The clutch presses its disc against the flywheel again, and the engine turns the first shaft in the transmission too. In neutral the wheels get no drive, and the car stands still. With a gear in, the propeller shaft and the differential pass the drive on to the rear wheels.',
      parts: [...pedal, ...rod, ...timing, ...front, 'flywheel', ...clutch, 'gearbox', 'propeller_shaft', 'differential', 'rear_drive_shaft', 'rear_drive_shaft_r'], look: [-.8, .6, .35], crank: .8 },
  ],
};
