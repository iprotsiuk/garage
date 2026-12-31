// What happens from the key to the running engine, step by step, for js/start.js.
// kinds: what runs along the wires and pipes: [name, color, 'wide' if the pipes are].
// moves, belts, engine: what turns, written as in the data/drive.js of a car that drives. `reach`: how far a part goes that `set` of a step moves, in degrees.
// steps: `do` and `text` are read. `part` is the one that is marked, `parts` stay solid, and so does everything on a flow. `around`: what is seen through, without it the whole car.
// look: from where it is seen, [driver's side, up, forward]. fit: what the picture has to hold, 3D objects or a point, else all solid parts. crank: turns of the crankshaft in a second, slowed down. flows: 3D object names in the order it takes them, `beat` = pulses in one turn of the crankshaft. strokes: the cylinders to look into. cold: without the flame. sway: this goes back and forth. gears: 1 has a button for each gear. key: turns the key, see cluster/start.js.
import power from './power/circuits.js';
import engineWiring from './engine-wiring/circuits.js';
import * as dash from './cluster/start.js';
import inner from './engine/inside.js';

const circuits = { ...power, ...engineWiring }, leg = (circuit, i) => circuits[circuit].legs[i].path.map(s => typeof s === 'string' ? s : s.node).filter(Boolean);
const flow = (kind, ...path) => ({ kind, path }), wire = (kind, circuit, i) => flow(kind, ...leg(circuit, i)), order = (circuit, i) => flow('signal', ...leg(circuit, i).reverse()); // order: what the engine computer switches by grounding a wire, drawn from the computer
const CRANK = .7, turns = (x, y, r, ...nodes) => ({ nodes, by: 'crank', at: [x, y, 0], axis: [0, 0, 1], times: CRANK / r });

const battery = ['pwr_battery', 'pwr_battery_tray', 'pwr_battery_clamp', 'pwr_battery_mounts'], starter = ['pwr_starter', 'pwr_starter_housing', 'pwr_starter_boot'];
const pedal = ['pedal_clutch', 'pedal_pad', 'pedal_pad_nuts', 'pedal_stopper', 'pedal_bushings', 'pedal_clevis_pin', 'pedal_clevis_spacer', 'pedal_clevis_washer', 'pedal_clevis_clip'], rod = ['pedal_clevis', 'pedal_push_rod', 'pedal_push_rod_locknut', 'pedal_master_piston'];
const pulley = ['crank_pulley', 'crank_pulley_bolts', 'crank_pulley_boss', 'crank_pulley_lock_bolt', 'crank_sensor_plate'], sprocket = ['crank_sprocket', 'crank_sprocket_key'];
const timing = [...sprocket, 'cam_sprocket_exhaust', 'cam_sprocket_intake', 'timing_belt', 'timing_idler', 'timing_tensioner'], front = [...pulley, 'alternator_belt', 'water_pump_pulley', 'water_pump_pulley_bolts', 'alternator_pulley', 'power_steering_belt', 'power_steering_pulley', 'ac_pulley'];
const block = ['engine_block', 'cylinder_head', 'valve_cover', 'oil_pan'], engine = [...block, 'intake_manifold', 'exhaust_manifold', 'alternator', 'gearbox'];
// inside the engine. The crankshaft stands at 0 with cylinder 1 at the top as it fires. Then follow cylinders 3, 4 and 2, half a turn apart
const all = (...names) => [1, 2, 3, 4].flatMap(n => names.map(name => `${name}_${n}`)), FIRES = { 1: 0, 3: 180, 4: 360, 2: 540 };
const crank = ['crankshaft', 'main_bearings', ...all('connecting_rods', 'pistons')], valves = ['intake_camshaft', 'exhaust_camshaft', ...all('intake_valves', 'intake_valve_springs', 'exhaust_valves', 'exhaust_valve_springs')], inside = [...crank, ...valves, 'spark_plugs'];
const cutaway = ['head_section', 'block_section'], one = ['intake_valves_1', 'intake_valve_springs_1', 'exhaust_valves_1', 'exhaust_valve_springs_1'], lone = ['crankshaft', 'pistons_1', 'connecting_rods_1', 'intake_camshaft', 'exhaust_camshaft', ...one, ...cutaway, 'spark_plugs'];
const clutch = ['clutch_disc', 'clutch_pressure_plate', 'clutch_cover', 'clutch_diaphragm', 'clutch_release_bearing', 'clutch_fork_arm', 'clutch_release_fork'], drive = ['starter_pinion', 'starter_armature', 'starter_plunger', 'starter_fork', 'starter_winding', 'starter_contacts', 'starter_brushes'];
// transmission: `in` turns with the clutch disc, `out` with the propeller shaft. Teeth: 22 to 32 between the two shafts, then the pair of each gear
const shaft = ['clutch_disc', 'gear_input'], counter = ['gear_counter_drive', 'gear_countershaft'], main = ['gear_mainshaft'], K = 22 / 32, hubs = ['5r', '12', '34', '6'], ringed = ['1', '2', '3', '4', '5', '6', 'r'], onMain = { at: inner.at, axis: [0, 0, 1] }, onCounter = { at: inner.counter, axis: [0, 0, 1] };
const linkage = ['gear_control_rod', 'gear_shift_rod_upper', 'gear_interlock', 'gear_shift_rod_lower', 'gear_shift_arm', 'gear_counter_lever'], lever = ['dash_shift_lever', 'dash_shift_knob'];
const gearing = [...linkage, ...shaft, ...counter, ...main, 'gear_counter_r', 'gear_counter_1', 'gear_counter_2', 'gear_main_3', 'gear_main_4', 'gear_main_6', 'gear_1', 'gear_2', 'gear_3', 'gear_4', 'gear_6', 'gear_r', 'gear_idler', 'gear_bearings', ...hubs.flatMap(h => ['gear_sleeve_' + h, 'gear_fork_' + h]), ...ringed.map(r => 'gear_ring_' + r)];
// how the lever finds the fork: how far it goes sideways, where the finger and the arm for 5th and 6th go, and what is between
const row = (gate, fork, ...via) => (to, arm) => ({ gate, fork, along: { fore: to, ...(arm ? { arm } : {}) }, hand: ['dash_shift_lever', 'gear_control_rod', 'gear_shift_rod_upper', ...via] });
const rows = { 12: row(-1, 'the notch of the 1st and 2nd gear fork', 'gear_fork_12'), 34: row(0, 'the notch of the 3rd and 4th gear fork', 'gear_fork_34'), 5: row(1, 'the arm for 5th and 6th gear', 'gear_shift_arm', 'gear_shift_rod_lower', 'gear_counter_lever', 'gear_fork_5r'), 6: row(1, 'the arm for 5th and 6th gear', 'gear_shift_arm', 'gear_fork_6'), r: row(2, 'the arm for reverse', 'gear_shift_rod_lower', 'gear_counter_lever', 'gear_fork_5r') };
const gear = (n, name, ratio, hub, to, on, text, turns) => ({ ...(n === '5' ? rows[5](-1, -1) : n === '6' ? rows[6](1, 1) : n === 'r' ? rows.r(1) : rows[hub](to)), name, ratio, sleeve: 's' + hub, to, ring: 'gear_ring_' + n, lit: [...shaft, ...on, 'gear_sleeve_' + hub, ...main, 'propeller_shaft'], text, turns: turns && `The engine turns ${turns} times for one turn of the propeller shaft.` });
const opens = kind => { const { slide, foot, long, high, peak } = inner.valves[kind]; return Object.keys(FIRES).map(n => ({ peak: (FIRES[n] + peak) % 720, high, parts: [{ nodes: [`${kind}_valves_${n}`], slide }, { nodes: [`${kind}_valve_springs_${n}`], at: foot, along: slide.map(v => -v), long, squeeze: 1 }] })); };

export default {
  name: 'Starting the engine',
  kinds: { battery: ['Battery power', '#e0342b'], signal: ['Signal', '#1f7be0'], charge: ['Charging current', '#1f9d4d'], fluid: ['Clutch fluid', '#9a5a1c'], fuel: ['Fuel', '#e07a12'], air: ['Air', '#1ba0b8', 'wide'] },
  engine: {
    at: inner.at, tilt: 0, stroke: .85, rod: 1.329, pistons: ['pistons_'], rods: ['connecting_rods_'], cylinders: Object.keys(FIRES).map(n => ({ name: +n, bank: 90, throw: 90 + FIRES[n], z: inner.cylinders[n - 1] })),
    valves: [...opens('intake'), ...opens('exhaust')],
  },
  burn: inner.burn,
  moves: [
    ...dash.moves,
    { nodes: [...pulley, ...sprocket, 'crankshaft', 'flywheel', 'clutch_cover'], by: 'crank', at: inner.at, axis: [0, 0, 1] },
    { nodes: ['cam_sprocket_exhaust', 'exhaust_camshaft'], by: 'cam', at: inner.cams.exhaust, axis: [0, 0, 1] }, { nodes: ['cam_sprocket_intake', 'intake_camshaft'], by: 'cam', at: inner.cams.intake, axis: [0, 0, 1] },
    turns(.07, -2.94, .74, 'water_pump_pulley', 'water_pump_pulley_bolts'), turns(-1.7, -3.5, .3, 'alternator_pulley'), turns(1.7, -3.02, .57, 'power_steering_pulley'), turns(1.7, -4.6, .59, 'ac_pulley'),
    { nodes: pedal, by: 'pedal', at: [5.74, -.831, -6.39], axis: [1, 0, 0] },
    { nodes: rod, goes: { with: 'pedal', far: [0, 0, .16] } },
    // clutch: the fork pushes the bearing, the bearing pushes the fingers, and their outer edge lets the pressure plate go back. The plate and the disc go about three times as far as in the car, or nobody would see it
    { nodes: ['clutch_release_fork', 'clutch_fork_arm'], by: 'pedal', at: [-.55, -4.45, -5.2], axis: [0, 1, 0], times: .3 },
    { nodes: ['clutch_release_bearing'], goes: { with: 'pedal', far: [0, 0, .075] } }, { nodes: ['clutch_release_rod'], goes: { with: 'pedal', far: [0, 0, -.165] } },
    { nodes: ['clutch_diaphragm'], by: 'crank', at: inner.at, axis: [0, 0, 1], goes: { with: 'pedal', z: -4.72, to: .4 } }, { nodes: ['clutch_pressure_plate'], by: 'crank', at: inner.at, axis: [0, 0, 1], goes: { with: 'pedal', far: [0, 0, -.065] } },
    { nodes: ['clutch_disc'], by: 'in', at: inner.at, axis: [0, 0, 1], goes: { with: 'pedal', far: [0, 0, -.03] } },
    // transmission. A gear that turns freely follows the one it meshes with, a sleeve and its fork go to the gear they lock
    { nodes: ['gear_input'], by: 'in', ...onMain }, { nodes: ['gear_countershaft', 'gear_counter_drive', 'gear_counter_r', 'gear_counter_1', 'gear_counter_2', 'gear_ring_3', 'gear_ring_4', 'gear_ring_6'], by: 'in', ...onCounter, times: -K },
    { nodes: ['gear_1'], by: 'in', ...onMain, times: K * 12 / 31 }, { nodes: ['gear_2'], by: 'in', ...onMain, times: K * 18 / 28 }, { nodes: ['gear_r'], by: 'in', ...onMain, times: -K * 13 / 32 }, { nodes: ['gear_idler'], by: 'in', at: inner.idler, axis: [0, 0, 1], times: K * 13 / 15 },
    { nodes: ['gear_mainshaft', 'gear_main_3', 'gear_main_4', 'gear_main_6', 'gear_ring_1', 'gear_ring_2', 'gear_ring_5', 'gear_ring_r'], by: 'out', ...onMain }, { nodes: ['propeller_shaft'], by: 'out', at: [.0685, -4.687, -12.63], axis: [.008, .0109, 1] },
    { nodes: ['gear_3'], by: 'out', ...onCounter, times: -26 / 23 }, { nodes: ['gear_4'], by: 'out', ...onCounter, times: -25 / 29 }, { nodes: ['gear_6'], by: 'out', ...onCounter, times: -18 / 31 },
    ...hubs.flatMap(h => [{ nodes: ['gear_sleeve_' + h], ...(h === '5r' || h === '12' ? { by: 'out', ...onMain } : { by: 'in', ...onCounter, times: -K }), goes: { with: 's' + h, far: [0, 0, .1] } }, { nodes: ['gear_fork_' + h], goes: { with: 's' + h, far: [0, 0, .1] } }]),
    // from the shift lever to the forks: sideways it turns the upper rod, forward and back it slides it. The arm for 5th and 6th takes the lower rod along only for 5th, and the counter lever turns that way around
    { nodes: lever, by: 'gate', at: inner.shift.lever, axis: [0, 0, 1], times: inner.shift.swing[2] / inner.shift.swing[0], and: { by: 'fore', axis: [1, 0, 0] } },
    { nodes: ['gear_control_rod'], by: 'gate', at: inner.shift.control, axis: [0, 0, 1], times: inner.shift.swing[1] / inner.shift.swing[0], goes: { with: 'fore', far: [0, 0, .1] } },
    { nodes: ['gear_shift_rod_upper'], by: 'gate', at: inner.shift.upper, axis: [0, 0, 1], goes: { with: 'fore', far: [0, 0, .1] } }, { nodes: ['gear_interlock'], by: 'gate', at: inner.shift.upper, axis: [0, 0, 1] },
    { nodes: ['gear_shift_arm'], goes: { with: 'arm', far: [0, 0, .1] } }, { nodes: ['gear_shift_rod_lower'], goes: { with: 's5r', far: [0, 0, -.1] } }, { nodes: ['gear_counter_lever'], by: 's5r', at: inner.shift.counter, axis: [1, 0, 0] },
    // starter: the plunger goes in, the fork pushes the pinion into the ring gear of the flywheel, and 126 teeth turn 9
    { nodes: ['starter_plunger'], goes: { with: 'starter', far: [0, 0, .11] } }, { nodes: ['starter_fork'], by: 'starter', at: inner.fork, axis: [1, 0, 0] },
    { nodes: ['starter_pinion'], by: 'starter.on', at: inner.starter, axis: [0, 0, 1], times: -14, goes: { with: 'starter', far: [0, 0, -.18] } }, { nodes: ['starter_armature'], by: 'starter.on', at: inner.starter, axis: [0, 0, 1], times: -14 },
  ],
  // written for js/gears.js. The ratios come from the teeth of the 3D gears, `turns` has the published ones
  gearbox: {
    clutch: ['pedal_clutch', 'pedal_pad', 'clutch_disc'],
    order: ['1', '2', '3', '4', '5', '6', 'R'],
    gears: {
      1: gear('1', '1st gear', 1 / K * 31 / 12, '12', -1, [...counter, 'gear_counter_1', 'gear_1'], '1st gear: the smallest gear on the countershaft drives the largest one on the mainshaft. The propeller shaft turns slowly, but with the most force.', '3.76'),
      2: gear('2', '2nd gear', 1 / K * 28 / 18, '12', 1, [...counter, 'gear_counter_2', 'gear_2'], '2nd gear: the same sleeve as for 1st, pushed the other way.', '2.27'),
      3: gear('3', '3rd gear', 1 / K * 26 / 23, '34', -1, [...counter, 'gear_3', 'gear_main_3'], '3rd gear: this sleeve is on the countershaft. It locks 3rd gear there, and the gear drives the mainshaft.', '1.65'),
      4: gear('4', '4th gear', 1 / K * 25 / 29, '34', 1, [...counter, 'gear_4', 'gear_main_4'], '4th gear: the same sleeve as for 3rd, pushed the other way.', '1.26'),
      5: gear('5', '5th gear', 1, '5r', 1, [], '5th gear: the sleeve locks the input shaft straight to the mainshaft. The countershaft turns along without work.', '1.00'),
      6: gear('6', '6th gear', 1 / K * 18 / 31, '6', 1, [...counter, 'gear_6', 'gear_main_6'], '6th gear: a large gear on the countershaft drives a small one on the mainshaft. The propeller shaft turns faster than the engine.', '0.84'),
      R: gear('r', 'reverse gear', -1 / K * 32 / 13, '5r', -1, [...counter, 'gear_counter_r', 'gear_idler', 'gear_r'], 'Reverse: a third gear sits between the two others. It turns the mainshaft the other way around.'),
    },
  },
  reach: { pedal: -23.5, starter: 26.4, gate: inner.shift.swing[0], fore: -24.6, s5r: 18.7, ...dash.reach }, pace: dash.pace, lamps: dash.lamps,
  // pulleys: x and y from the crankshaft, radius and 1 for counterclockwise or -1, in order around the belt. `turn`: how far the belt goes for a turn of the crankshaft by one radian. `teeth`: of a toothed belt, on the sprocket of the crankshaft
  belts: [
    { node: 'timing_belt', turn: .24, teeth: 22, z: -.124, wide: .2, long: .14, pulleys: [[0, 0, .22, 1], [.795, 1.7, .29, -1], [.67, 3.09, .43, 1], [-.605, 3.085, .43, 1], [-.795, 1.7, .29, -1]] },
    { node: 'alternator_belt', turn: CRANK, z: .45, wide: .12, long: .14, pulleys: [[0, 0, .66, 1], [0, 1.51, .69, 1], [-1.77, .95, .23, 1]] },
    { node: 'power_steering_belt', turn: CRANK, z: .7, wide: .12, long: .14, pulleys: [[0, 0, .64, 1], [1.63, -.15, .54, 1], [1.63, 1.43, .53, 1]] },
  ],
  steps: dash.turnKey([
    { do: 'The key is off', text: 'The battery in the trunk always feeds three things: the starter cable, the engine bay fuse box and the ignition switch.',
      parts: [...battery, ...starter, 'wire_fuses', 'cluster_column', ...dash.lock], look: [-.75, .85, -.5], flows: [wire('battery', 'mainPower', 0), wire('battery', 'startKey', 0)] },
    { do: 'Turn the key to ON', text: 'The key turns the lock cylinder in the steering column, from LOCK past ACC to ON. The warning lights come on, so you can see that they work. The fuel gauge shows how much is in the tank.', specs: [['ABS and brake lights', 'Go out after 3 seconds'], ['Airbag light', 'Goes out after about 6 seconds'], ['Charge and check engine lights', 'Stay on until the engine runs']],
      ...dash.seat, key: 'ON' },
    { do: 'The ignition switch passes the power on', text: 'With the key at ON, it feeds the interior fuse box. The engine computer switches on the main relay, which gives it full power. The computer also grounds the charge warning light, and the light stays on.',
      parts: ['wire_fuses', 'cluster_column', ...dash.seat.parts, 'pwr_pcm', 'pwr_pcm_plug'], look: [-.2, .8, -1], key: 'ON', was: 'LOCK', fit: ['pwr_pcm', 'wire_x03', 'wire_fuse_block', 'cluster_column', ...dash.lock, ...dash.cases], flows: [wire('battery', 'mainPower', 4), wire('signal', 'charging', 3)] },
    { do: 'Press the clutch pedal all the way down', text: 'The pedal pushes fluid to the release cylinder, which moves the release fork. The fork pushes the release bearing against the spring fingers. The pressure plate comes off, and the clutch disc is free on both sides. The gaps are drawn larger than they are. The pedal also closes the starter interlock switch. Without it, the starter gets no signal.',
      parts: [...pedal, ...rod, 'pedal_bracket', 'pedal_interlock_switch', ...clutch.filter(n => n !== 'clutch_cover'), 'clutch_release_rod', 'clutch_release_cylinder', 'flywheel'], around: ['clutch_cover', 'gearbox', 'clutch_master_cylinder'], look: [-1, .25, -.4], fit: ['pedal_clutch', 'flywheel', 'clutch_release_bearing'], sway: 'pedal', flows: [flow('fluid', 'clutch_master_cylinder', 'clutch_pipe', 'clutch_hose', 'clutch_release_cylinder')] },
    { do: 'Turn the key to START', text: 'Turn the key against its spring and hold it there until the engine runs. The brake light comes on again as a test. The tachometer needle lifts just off zero, because the starter turns the engine slowly.', specs: [['Hold the key', '10 seconds at most']],
      ...dash.seat, key: 'START', set: { pedal: 1 } },
    { do: 'The signal goes to the starter', text: 'The ignition switch sends 12 V through the closed interlock switch to terminal S of the starter.',
      parts: [...pedal, ...rod, ...starter, 'cluster_column', ...dash.lock], look: [-.5, 1, .7], set: { pedal: 1 }, flows: [wire('signal', 'startKey', 1), wire('signal', 'startKey', 2)] },
    { do: 'The starter engages', text: 'The magnetic switch pulls in its plunger. The fork pushes the drive pinion, a small gear, into the teeth around the flywheel. Then the plunger connects the battery cable to the motor, and the motor turns.',
      part: 'starterPinion', parts: [...drive, 'flywheel'], around: [...starter, 'pwr_starter_plug', 'pwr_start_e', 'engine_block', 'oil_pan'], look: [-1, .3, .2], fit: starter, set: { pedal: 1, starter: 1 }, crank: .1, flows: [flow('signal', 'pwr_start_e', 'pwr_starter_plug', 'starter_winding'), flow('battery', 'pwr_cable_battery', 'pwr_starter_boot', 'starter_contacts', 'starter_brushes')] },
    { do: 'The starter turns the engine', text: 'The crankshaft moves the pistons. The timing belt turns both camshafts, which open the valves. A camshaft turns once for every two turns of the crankshaft.',
      parts: [...timing, 'crank_pulley', ...inside, 'flywheel'], around: block, look: [-1, .3, .75], set: { pedal: 1, starter: 1 }, crank: .3 },
    { do: 'The sensors find the position', text: 'A toothed plate turns with the crankshaft. Each tooth that passes the crankshaft position sensor gives a pulse. The camshaft position sensor does the same for the camshafts. From both signals the engine computer works out which cylinder needs fuel and spark next.',
      part: 'crankSensorBody', parts: ['crank_sensor_plate', 'crankshaft', 'intake_camshaft', 'exhaust_camshaft', 'crank_sensor', 'cam_sensor', ...timing], around: engine, look: [-.4, .3, 1], fit: ['crank_sensor_plate', 'crank_sensor', 'cam_sensor', 'timing_belt', 'intake_camshaft', 'exhaust_camshaft'], set: { pedal: 1, starter: 1 }, crank: .2,
      flows: [{ ...flow('signal', 'crank_sensor', 'crank_sensor_wire', ...leg('engineSensors', 1)), beat: 4 }, { ...wire('signal', 'engineSensors', 3), beat: .5 }] },
    { do: 'The fuel pump runs', text: 'The engine computer switches on the fuel pump. The pump in the tank pushes fuel through the filter and the pipe under the car to the fuel rail on the engine, which holds the four injectors. A regulator beside the pump lets what is too much go back into the tank.', specs: [['Fuel line pressure', '53–61 psi (370–420 kPa)']],
      parts: ['fuel_pump', 'fuel_distributor_fittings', ...valves, ...crank], look: [-.8, .75, .25], set: { pedal: 1, starter: 1 }, crank: .3, flows: [order('fuelPump', 1), wire('battery', 'fuelPump', 0), flow('fuel', 'fuel_pump', 'fuel_pump_cover', 'fuel_tank_hoses', 'fuel_filter', 'underbody_fuel_pipe', 'fuel_feed_hose_rear', 'pulsation_damper', 'fuel_feed_hose_front', 'fuel_distributor')] },
    { do: 'The engine takes in air', text: 'The pistons pull in air through the air filter, the turbocharger and the intercooler. The throttle is closed, so the air takes the idle air passage around it.',
      parts: [...all('intake_valves', 'intake_valve_springs', 'pistons', 'connecting_rods'), 'intake_camshaft', 'crankshaft'], around: engine, look: [.25, .7, 1], set: { pedal: 1, starter: 1 }, crank: .3,
      flows: [flow('air', 'air_box', 'maf_sensor', 'air_hose_1', 'air_pipe_1', 'air_hose_4', 'turbocharger', 'air_pipe_2', 'air_hose_3', 'air_pipe_1', 'air_hose_2', 'air_pipe_3', 'air_hose_5', 'air_pipe_4', 'air_hose_6', 'charge_air_cooler', 'air_hose_7', 'air_pipe_5', 'air_hose_8', 'throttle_elbow', 'throttle_body', 'intake_manifold')] },
    { do: 'The injectors add fuel', text: 'This is cylinder 1, cut open. The fuel does not go straight into the cylinder. Each injector sprays it into the intake port, the passage that brings the air, right in front of the two intake valves. When the valves open, the piston on its way down pulls in the air and the fuel together.',
      parts: ['fuel_distributor', 'fuel_distributor_fittings', ...lone], around: ['intake_manifold'], look: [-.4, .22, 1], fit: ['fuel_distributor_fittings', 'head_section', 'pistons_1'], set: { pedal: 1, starter: 1 }, crank: .3, strokes: [1], cold: 1,
      flows: [flow('fuel', 'fuel_feed_hose_front', 'fuel_distributor'), order('fuelInjectors', 1)] },
    { do: 'Inside one cylinder', text: 'This is cylinder 1 from the front. The intake valves are on the left, the exhaust valves on the right. The red faces are where the metal is cut. Every cylinder repeats these four strokes, in two turns of the crankshaft.',
      parts: ['fuel_distributor', 'fuel_distributor_fittings', ...lone], around: ['intake_manifold'], look: [-.35, .1, 1], fit: ['pistons_1', 'connecting_rods_1', ...one, ...cutaway], set: { pedal: 1, starter: 1 }, crank: .12, strokes: [1] },
    { do: 'The spark plugs fire', text: 'The cylinders fire in the order 1, 3, 4, 2, so one of them is always pushing. Each ignition coil fires two plugs at the same time: 1 and 4, or 2 and 3. Only one of the two cylinders holds a mixture to burn. The other is letting out its burnt gas, and the spark there does nothing. Now the engine turns by itself.',
      part: 'coils', parts: [...inside, 'ignition_coils'], around: ['intake_manifold'], look: [-1, .28, .4], fit: [...inside], set: { pedal: 1, starter: 1 }, crank: .45, strokes: [1, 2, 3, 4], flows: [wire('signal', 'ignitionCoils', 1), wire('signal', 'ignitionCoils', 2)] },
    { do: 'Release the key', text: 'The key springs back to ON. The engine runs by itself now, and the tachometer climbs to idle speed. The oil pressure needle rises to about the middle. The charge and check engine lights go out.', specs: [['Idle speed', '750–850 rpm']],
      ...dash.seat, key: 'RUNS', set: { pedal: 1 }, crank: .8 },
    { do: 'The starter lets go', text: 'The signal to the starter has stopped. A spring pushes the plunger back, the drive pinion comes out of the flywheel, and the starter stops. The engine keeps running.',
      part: 'starterPinion', parts: [...drive, 'flywheel', ...inside, ...timing, ...front], around: [...block, ...starter, 'pwr_starter_plug', 'pwr_start_e'], look: [-1, .4, .75], set: { pedal: 1 }, crank: .8 },
    { do: 'The alternator charges the battery', text: 'The alternator belt turns the alternator. The alternator supplies the car and charges the battery through the fuse box under the hood. As long as it charges, the charge warning light stays off.',
      part: 'alternator', parts: [...battery, ...front], look: [-.75, .85, .5], set: { pedal: 1 }, crank: .8, flows: [wire('charge', 'charging', 0)] },
    { do: 'Let the clutch pedal up in neutral', text: 'The clutch presses its disc against the flywheel again, and the engine turns the gears in the transmission. In neutral none of them is locked to the shaft that goes to the rear wheels, and the car stands still.',
      parts: [...pedal, ...rod, ...timing, ...front, ...inside, 'flywheel', ...clutch.filter(n => n !== 'clutch_cover'), 'clutch_release_rod', ...gearing, 'propeller_shaft', 'differential', 'rear_drive_shaft', 'rear_drive_shaft_r'], look: [-.8, .5, .35], fit: ['crank_pulley', 'intake_camshaft', ...clutch, 'gear_bearings'], crank: .8 },
    { do: 'How the clutch lets go', text: 'The release bearing pushes on the spring fingers. Their outer ends pull back, and the pressure plate comes off the disc. Now the flywheel turns alone, and the disc with its shaft slows down. When the pedal comes up, the plate squeezes the disc against the flywheel, and both turn together.',
      part: 'clutchDisc', parts: ['flywheel', ...clutch.filter(n => n !== 'clutch_cover'), 'gear_input', 'clutch_release_cylinder', 'clutch_release_rod'], around: ['clutch_cover', 'gearbox'], look: [-1, .35, -.75], fit: ['flywheel', 'clutch_release_bearing'], crank: .35, sway: 'pedal', flows: [flow('fluid', 'clutch_hose', 'clutch_release_cylinder')] },
    { do: 'Shift through the gears', text: 'Pick a gear. Sideways, the shift lever picks one of four forks. Forward or back, it slides that fork and its sleeve in one push.',
      parts: [...pedal, ...rod, ...lever, 'dash_shift_lever_plate', 'flywheel', ...clutch.filter(n => n !== 'clutch_cover'), 'clutch_release_rod', ...gearing, 'propeller_shaft'], around: ['clutch_cover', 'gearbox', 'pedal_bracket'], look: [-1, .45, .15], fit: ['pedal_clutch', 'dash_shift_knob', [0, -2.3, -13.4], 'flywheel', 'gearbox'], crank: .4, gears: 1 },
  ]),
};
