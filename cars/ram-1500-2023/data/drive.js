// What moves when someone drives the truck, for js/drive.js. Points are in model units (1 = 10 cm), on the driver's side: the right-hand twins (_r) are worked out.
// `by`: what turns it. `on`, or `start` and `end` for a part between two others: what it goes along with, the front wheel ('hub'), the rear axle or the stabilizer bar, or how far out on the front arm it sits (0 to 1). Turning is right-handed around `axis`
const hub = [9, 4.05, 0], rear = [9, 4.05, -36.7], column = [0, -.471, .882], S = Math.SQRT1_2;
const each = [[1, 45, 45, 4.55], [2, 135, 45, 4.31], [3, 45, 315, 3.417], [4, 135, 315, 3.177], [5, 45, 135, 2.284], [6, 135, 135, 2.044], [7, 45, 225, 1.151], [8, 135, 225, .911]]; // cylinder, its bank, its crank pin, its place along the engine
// each valve and what moves it. `peak`: how far the crank turns until it is wide open. `to`: a direction on a bank, up along the cylinders and across them
const fires = { 1: 0, 8: 90, 4: 180, 3: 270, 6: 360, 5: 450, 7: 540, 2: 630 };
const valves = each.flatMap(([n, bank, , z]) => [['intake', 466, -1, .22, .086], ['exhaust', 254, 1, .27, .079]].map(([kind, peak, s, seat, high]) => {
  const f = bank < 90 ? 1 : -1, k = n + kind[0], to = (u, v, z = 0) => [(u + v) * S * f, (u - v) * S, z], lean = [.9766, s * .2149], arm = (seat + .2815 - .27) / 1.6;
  return { peak: fires[n] + peak, high, parts: [
    { nodes: ['lifters_' + k], slide: to(.9806, .1961) }, { nodes: ['pushrods_' + k], slide: to(1, 0) }, { nodes: ['rocker_arms_' + k], at: to(3.78, s * .27, z), turn: -s * f / arm },
    { nodes: [`${kind}_valves_${n}`], slide: to(-1.6 * lean[0], -1.6 * lean[1]) }, { nodes: ['valve_springs_' + k], at: to(2.42 + .72 * lean[0], s * seat + .72 * lean[1], z), along: to(...lean), long: .5, squeeze: 1.6 },
  ] };
}));
const engine = ['pistons', 'pistonRings', 'pistonPins', 'connectingRods', 'connectingRodBolts', 'crankshaft', 'camshaft', 'camPhaser', 'camPhaserBolt', 'crankSprocket', 'timingChain', 'crankPulley', 'crankPulleyBolt', 'waterPump', 'motorGenerator', 'acCompressor', 'beltTensionerHydraulic', 'beltTensionerSpring', 'accessoryBelt', 'waterPumpBelt', 'lifters', 'pushrods', 'rockerArms', 'rockerShafts', 'valveSprings', 'intakeValves', 'exhaustValves'];
const feet = ['brakePedal', 'gasPedal', 'steeringWheel', 'steeringWheelSwitches', 'steeringColumn', 'steeringShaftUpper', 'steeringShaft', 'steeringGear', 'steeringBoot', 'tieRodInner', 'tieRodJamNut', 'tieRodOuter', 'brakeBooster', 'masterCylinder', 'brakeReservoir', 'frontKnuckle', 'frontHub', 'frontRotor', 'frontCaliper', 'frontAdapter', 'tireFront', 'wheelFront', 'wheelCapFront', 'lugNutsFront'];
const running = ['tireFront', 'wheelFront', 'wheelCapFront', 'lugNutsFront', 'tireRear', 'wheelRear', 'wheelCapRear', 'lugNutsRear', 'frontRotor', 'frontCaliper', 'frontPadInner', 'frontPadOuter', 'frontAdapter', 'frontHub', 'frontKnuckle', 'frontHalfshaft', 'frontHubNut', 'frontLowerArm', 'frontUpperArm',
  'rearRotor', 'rearCaliper', 'rearAdapter', 'rearAxleShaft', 'rearAxleHousing', 'rearAxleCover', 'rearDriveshaft', 'rearPinionFlange', 'rearDriveshaftBolts', 'frontDriveshaft', 'frontAxleHousing', 'frontAxleTube', 'transferCase', 'transmissionCase', 'steeringGear', 'steeringBoot', 'tieRodInner', 'tieRodJamNut', 'tieRodOuter', 'tieRodEndNut', 'steeringShaft', 'steeringWheel', 'brakePedal', 'gasPedal'];
export default {
  // gearbox: 8 forward gears; axle ratio 3.21, as on the label of the truck's front axle
  gears: [4.71, 3.14, 2.1, 1.67, 1.29, 1, .84, .67], reverse: 3.3, axle: 3.21, idle: 650, most: 5800, top: 46.9, back: 11, // the last two: the most it does ahead and back, in m/s
  radius: .405, base: 3.672, track: 1.735, lock: 36.4, turns: 3.1, half: 10.4, nose: 9.8, // meters, degrees and turns of the steering wheel. The last two in model units: half the width, and from the front axle to the bumper
  // the engine: torque (N·m) by rpm, how fast it turns with the truck held still, how much the converter multiplies its torque then, seconds for a shift, what the gears let through, its drag and its inertia
  power: { torque: [[600, 330], [1000, 430], [2000, 480], [3000, 525], [3950, 556], [4800, 540], [5600, 496], [5800, 470]], stall: 2600, boost: 2.1, shift: .2, keeps: .82, drag: 70, inertia: .14 },
  // the truck with its driver (kg), the share on the front wheels, the height of its weight (m), what it takes to turn it (kg·m²), swings a second and their damping, how much less it turns at speed (rad per m/s²), stabilizer bars (N/m), where each axle holds the body sideways (m above the road), the travel of a wheel (m), and one wheel with what hangs on it (kg)
  chassis: { mass: 2500, front: .57, high: .74, spin: 7000, pitch: 5600, roll: 1050, swing: { front: 1.3, rear: 1.5 }, damping: .32, heavyNose: .003, bar: { front: 30000, rear: 0 }, center: { front: .1, rear: .4 }, travel: .1, wheels: { front: 58, rear: 80 }, brakes: 1.1 },
  // the tires: grip, how much of it is left sideways, how it fades with load, the slip angle with the most grip (degrees; the rear ones need less), the shape of the curve, the spring and damper in them, how hard they roll and the drag of the air
  tires: { grip: .95, side: .82, fades: .1, peak: 10, rear: .85, shape: 1.35, spring: 260000, damper: 400, roll: .012, air: .95 },
  pivot: { low: [7.85, 2.78, 0], high: [6.82, 7.14, -.1] }, axis: rear.map((v, i) => i ? v : 0), bar: .52, // the ends of the stabilizer bar go this far with the arms
  moves: [
    { nodes: ['tire_front', 'rim_front', 'barrel_front', 'cap_front', 'lug_nuts_front', 'front_rotor', 'front_rotor_bolt', 'front_hub', 'front_hub_nut', 'front_halfshaft_outer'], by: 'front', at: hub, axis: [1, 0, 0], on: 'hub' },
    { nodes: ['front_knuckle', 'front_hub_bolts', 'front_adapter', 'front_adapter_bolts', 'front_caliper', 'front_caliper_bolts', 'front_pad_inner', 'front_pad_outer', 'front_shield', 'front_banjo_bolt', 'front_upper_ball_nut', 'front_lower_ball_nut', 'steering_tie_rod_end_nut'], on: 'hub' },
    { nodes: ['front_shock_bolt'], on: .72 }, { nodes: ['front_stabilizer_link_nut_lower'], on: .52 }, { nodes: ['front_stabilizer_link_nut_upper'], on: 'bar' },
    { nodes: ['front_stabilizer_bar'], by: 'bar', times: -.242, at: [0, 4.2, -3.1], axis: [1, 0, 0] },
    { nodes: ['tire_rear', 'rim_rear', 'barrel_rear', 'cap_rear', 'lug_nuts_rear', 'rear_rotor', 'rear_rotor_bolt', 'rear_axle_flange'], by: 'rear', at: rear, axis: [1, 0, 0], on: 'axle' },
    { nodes: ['rear_axle_housing', 'rear_axle_cover', 'rear_axle_cover_bolts', 'rear_axle_drain_plug', 'rear_axle_fill_plug', 'rear_adapter', 'rear_adapter_bolts', 'rear_caliper', 'rear_caliper_bolts', 'rear_pad_inner', 'rear_pad_outer', 'rear_shield', 'rear_banjo_bolt', 'rear_parking_brake_actuator', 'rear_parking_brake_screws', 'rear_shock_bolt', 'rear_stabilizer_bar', 'rear_stabilizer_bolts', 'rear_stabilizer_brackets', 'rear_stabilizer_bushings', 'rear_stabilizer_link_nut', 'rear_track_bar_bolt_axle'], on: 'axle' },
    { nodes: ['rear_pinion_flange', 'rear_driveshaft_bolts'], by: 'shaft', at: [0, 4.05, -34.7], axis: [0, 0, 1], on: 'axle' },
    { nodes: ['front_axle_flange', 'front_driveshaft_bolts'], by: 'fore', at: [1.9, 4.4, -2], axis: [0, 0, 1] }, { nodes: ['front_driveshaft'], by: 'fore', at: [1.9, 4.4, -2.72], axis: [-.45, -.8, 11.03] },
    { nodes: ['steering_wheel', 'steering_wheel_switches', 'steering_wheel_nut', 'driver_airbag'], by: 'steering', at: [4.2, 12.804, -11.35], axis: column },
    { nodes: ['tachometer_needle'], by: 'rpm', times: 270 / 7000, at: [5.25, 12.974, -8.15], axis: [0, 0, 1] },
    { nodes: ['speedometer_needle'], by: 'mph', times: 270 / 120, at: [3.15, 12.974, -8.15], axis: [0, 0, 1] },
    { nodes: ['brake_pedal'], by: 'brake', times: -11, at: [3.68, 11.454, -5.5], axis: [1, 0, 0] },
    { nodes: ['accelerator_pedal'], by: 'gas', times: -15, at: [2.95, 9.854, -5.05], axis: [1, 0, 0] },
    { nodes: ['crank_pulley', 'crank_pulley_bolt', 'crankshaft', 'crank_sprocket'], by: 'crank', at: [0, 6.334, -3.75], axis: [0, .0541, .9985] },
    { nodes: ['camshaft', 'cam_phaser', 'cam_phaser_bolt'], by: 'cam', at: [0, 7.682, -3.823], axis: [0, .0541, .9985] },
    // the pulleys, each as fast as its size makes it. The belt runs over the tensioners with its back, so they turn the other way. The plate in front of the A/C compressor stands still: the A/C is off
    { nodes: ['water_pump_pulley'], by: 'crank', times: 1.382, at: [-0.1, 8.251, -3.854], axis: [0, .0541, .9985] },
    { nodes: ['motor_generator_pulley'], by: 'crank', times: 3.357, at: [1.45, 10.678, -3.985], axis: [0, .0541, .9985] },
    { nodes: ['ac_compressor_pulley'], by: 'crank', times: 1.343, at: [2.2, 6.334, -3.75], axis: [0, .0541, .9985] },
    { nodes: ['belt_tensioner_hydraulic_pulley'], by: 'crank', times: -2.686, at: [1.1, 7.362, -3.806], axis: [0, .0541, .9985] },
    { nodes: ['belt_tensioner_spring_pulley'], by: 'crank', times: -2.541, at: [2.25, 9.33, -3.912], axis: [0, .0541, .9985] },
    { nodes: ['cooling_fan_blades'], by: 'fan', at: [0, 9.204, 4.35], axis: [0, 0, 1] },
  ],
  links: [
    { nodes: ['front_lower_arm'], from: [3.7, 3.004, 0], to: [7.85, 2.78, 0] }, { nodes: ['front_upper_arm'], from: [5.15, 7.404, 0], to: [6.82, 7.14, -.1] },
    { nodes: ['front_shock', 'front_spring'], from: [5.8, 8.0, .35], to: [6.7, 2.95, .5], end: .72 }, { nodes: ['front_stabilizer_link'], from: [5.85, 4.35, -.95], start: 'bar', to: [5.85, 2.65, -.95], end: .52 },
    { nodes: ['front_halfshaft'], by: 'front', from: [3.1, 4.328, 0], to: [7.2, 4.053, 0] },
    { nodes: ['rear_driveshaft'], by: 'shaft', times: -1, from: [0, 5.732, -20.45], to: [0, 4.065, -33.7], end: 'axle' },
    { nodes: ['rear_lower_arm', 'rear_lower_arm_bolts'], from: [4.92, 3.954, -30.4], to: [4.9, 3.55, -35.8], end: 'axle' }, { nodes: ['rear_upper_arm', 'rear_upper_arm_bolts'], from: [4.6, 5.004, -32.2], to: [4.6, 4.8, -36.2], end: 'axle' },
    { nodes: ['rear_track_bar'], from: [-4.7, 5.504, -38.05], to: [4.9, 5.1, -38.05], end: 'axle' }, { nodes: ['rear_shock'], from: [6.1, 7.454, -34.6], to: [6.1, 3.35, -35.75], end: 'axle' }, { nodes: ['rear_spring'], from: [5.75, 7.2, -36.8], to: [5.75, 4.6, -36.8], end: 'axle' },
    { nodes: ['rear_stabilizer_link'], from: [6.05, 6.604, -39.2], to: [6.2, 4, -39.2], end: 'axle' }, { nodes: ['rear_hose'], from: [5, 6.5, -38.3], to: [7.75, 3.5, -38.9], end: 'axle' }, { nodes: ['rear_wheel_speed_sensor'], from: [5.42, 6.654, -37.85], to: [6.72, 4.42, -36.42], end: 'axle' }, { nodes: ['rear_axle_vent_hose'], from: [4.1, 7.8, -35.5], to: [4.2, 4.35, -36.7], end: 'axle' },
    { nodes: ['steering_tie_rod_inner', 'steering_tie_rod_nut', 'steering_tie_rod_outer'], from: [3.3, 4.554, 2.2], to: [7.55, 4.3, 1.55], slides: true, sleeves: [{ nodes: ['steering_boot'], from: [3.15, 4.554, 2.2], to: [4.29, 4.495, 2.05] }] },
    { nodes: ['front_hose'], from: [4.95, 6.454, -1.95], to: [7.82, 5.5, -1.75] },
    { nodes: ['front_wheel_speed_sensor', 'front_wheel_speed_sensor_bolt'], from: [5.22, 6.754, -1.9], to: [7.5, 4.92, .46] },
  ],
  engine: { at: [0, 6.334, -3.75], tilt: 3.1, stroke: .909, rod: 1.58, pistons: ['pistons_', 'piston_rings_', 'piston_pins_'], rods: ['connecting_rods_', 'connecting_rod_bolts_'], cylinders: each.map(([name, bank, pin, z]) => ({ name, bank, throw: pin, z })), valves },
  belts: [
    { node: 'accessory_belt', turn: .94, z: 6.25, wide: .16, pulleys: [[1.45, 4.35, .28, 1], [1.1, 1.03, .35, -1], [0, 0, .94, 1], [2.2, 0, .7, 1], [2.25, 3, .37, -1]] },
    { node: 'water_pump_belt', turn: .94, z: 6.53, wide: .13, pulleys: [[-.1, 1.92, .68, 1], [0, 0, .94, 1]] },
  ],
  // lamps: `nodes` and `on` (their materials) light up, `at` is the glare in front, `by` is the switch. The red lights at the back brake and signal at once
  lamps: [
    { nodes: ['headlight_led_low'], on: ['led'], by: 'low', color: 0xf4f8ff, power: 6, at: [8.1, 10.654, 8.1], faces: [.12, 0, 1], size: 4.2 },
    { nodes: ['headlight_led_high'], on: ['led'], by: 'high', color: 0xf4f8ff, power: 6, at: [6.85, 10.654, 8.7], faces: [0, 0, 1], size: 4.8 },
    { nodes: ['headlight_reflector'], on: ['lamp', 'chrome'], by: 'low', color: 0xeaf1ff, power: .5 },
    { nodes: ['headlight_led_strip'], on: ['led'], by: 'park', color: 0xffffff, power: 2 },
    { nodes: ['fog_light_led'], on: ['led'], by: 'fog', color: 0xf4f8ff, power: 5, at: [8.2, 6.224, 7.9], faces: [0, 0, 1], size: 2.4 },
    { nodes: ['marker_light'], on: ['lamp_amber'], by: 'park', color: 0xff8a10, power: 1.8, at: [9.42, 10.584, 5.5], faces: [1, 0, .5], size: 1.3 },
    { nodes: ['instrument_cluster'], on: ['marks'], by: 'dash', color: 0xffffff, power: .9, one: true },
    { nodes: ['instrument_cluster'], on: ['marks_blue'], by: 'dash', color: 0x2f8cff, power: 1, one: true },
    { nodes: ['tachometer_needle', 'speedometer_needle'], on: ['lamp_red'], by: 'dash', color: 0xff2a10, power: 1.2, one: true },
    { nodes: ['radio'], on: ['screen'], by: 'dash', color: 0x1c3a5c, power: .5, one: true },
    { nodes: ['radio'], on: ['marks_blue'], by: 'dash', color: 0x2f8cff, power: 1, one: true },
    { nodes: ['headlight_led_strip'], on: [], by: 'turn', color: 0xff8a10, at: [7.9, 9.854, 8.35], faces: [.1, 0, 1], size: 3 },
    { nodes: ['taillight_led'], on: ['lens_glow'], by: 'tail', color: 0xff1208, power: 2.6 },
    { nodes: ['taillight'], on: ['lamp_red', 'lens_deep_red'], by: 'tail', color: 0xff0800, power: .95, at: [8.95, 12.454, -48.6], faces: [.15, 0, -1], size: 3 },
    { nodes: ['reverse_light'], on: ['lens', 'chrome'], by: 'back', color: 0xf4f7ff, power: 1.4, at: [8.95, 10.854, -48.6], faces: [0, 0, -1], size: 2.4 },
    { nodes: ['stop_light'], on: ['lamp_red'], by: 'stop', color: 0xff0800, power: 1, one: true, at: [0, 18.554, -28.35], faces: [0, 0, -1], size: 2.4 },
  ],
  views: [
    { name: 'Truck', from: [44, 22.254, 40], at: [0, 7.254, -16] },
    { name: 'Front wheel', from: [24, 10, 16], at: [7.5, 4.6, 0] },
    { name: 'Behind', from: [26, 19.254, -84], at: [0, 8.254, -34] },
    { name: 'Driver’s seat', inside: true, from: [4.2, 16.454, -18.6], at: [4.1, 12.654, -9] },
    { name: 'Pedals and steering', from: [17, 17.254, -27], at: [1.6, 8.254, -4], only: feet },
    { name: 'Engine', from: [11, 13.254, 7.5], at: [0, 7.454, -1], only: engine },
    { name: 'Driveline', from: [40, 26.254, 26], at: [0, 4.654, -17], only: [...engine, ...running] },
  ],
};
