// Every hose, pipe, cable and harness that isn't already listed with its job in parts.js.
// [name, carries, runs from, runs to, options]. Options: number, nodes, check ('from' | 'to' | 'both': not confirmed on this car).
const L = {
  // intake air
  airPipe2: ['Air pipe No. 2', 'Boost air', 'Turbocharger outlet', 'Air hose No. 3', { nodes: ['air_pipe_2'] }],
  airHose3: ['Air hose No. 3', 'Boost air', 'Air pipe No. 2', 'Air pipe No. 1', { nodes: ['air_hose_3', 'air_hose_3_clamps'] }],
  airHose4: ['Air hose No. 4', 'Filtered air', 'Air pipe No. 1', 'Turbocharger inlet', { nodes: ['air_hose_4', 'air_hose_4_clamps'] }],
  airHose5: ['Air hose No. 5', 'Boost air', 'Air pipe No. 3', 'Air pipe No. 4', { nodes: ['air_hose_5', 'air_hose_5_clamps'] }],
  airPipe4: ['Air pipe No. 4', 'Boost air', 'Air hose No. 5', 'Air hose No. 6', { nodes: ['air_pipe_4'] }],
  airHose6: ['Air hose No. 6', 'Boost air', 'Air pipe No. 4', 'Intercooler', { nodes: ['air_hose_6', 'air_hose_6_clamps'] }],
  airHose7: ['Air hose No. 7', 'Cooled boost air', 'Intercooler', 'Air pipe No. 5', { nodes: ['air_hose_7', 'air_hose_7_clamps'] }],
  airPipe5: ['Air pipe No. 5', 'Cooled boost air', 'Air hose No. 7', 'Air hose No. 8', { nodes: ['air_pipe_5'] }],
  airHose8: ['Air hose No. 8', 'Cooled boost air', 'Air pipe No. 5', 'Air pipe No. 6', { nodes: ['air_hose_8', 'air_hose_8_clamps'] }],
  // crankcase ventilation
  ventilationPipe: ['Ventilation pipe', 'Crankcase gas', 'Oil separator', 'Ventilation hose', { nodes: ['breather_pipe'] }],
  ventilationHose: ['Ventilation hose', 'Crankcase gas', 'Ventilation pipe', 'Air hose No. 1', { nodes: ['breather_hose', 'breather_hose_clamps'] }],
  separatorHose: ['Oil separator hose, upper', 'Crankcase gas', 'Oil separator', 'Ventilation pipe', { nodes: ['oil_separator_hose', 'oil_separator_hose_clamps'] }],
  separatorDrain: ['Oil separator hose, lower', 'Crankcase gas and oil', 'Oil separator', 'Breather pipe', { nodes: ['oil_separator_drain_hose', 'oil_separator_drain_hose_clamps'] }],
  breatherPipe: ['Breather pipe', 'Crankcase gas and oil', 'Oil separator hose', 'Engine block', { nodes: ['crankcase_breather_pipe'], check: 'to' }],
  coverHose: ['Valve cover ventilation hose', 'Crankcase gas', 'Valve cover', 'Ventilation pipe', { nodes: ['cover_breather_hose', 'cover_breather_hose_clamps', 'cover_breather_hose_fittings'] }],
  ventBranch: ['Ventilation pipe side hose', 'Crankcase gas', 'Ventilation pipe', 'Under the strut tower bar', { nodes: ['ventilation_branch_hose', 'ventilation_branch_hose_clamps'], check: 'to' }],
  pcvHose: ['PCV hose', 'Crankcase gas', 'PCV valve', 'Intake manifold', { nodes: ['pcv_hose', 'pcv_hose_clamps'] }],
  // cooling
  throttleHoseOut: ['Throttle body coolant hose, outlet', 'Coolant', 'Throttle body', 'Oil cooler', { nodes: ['throttle_body_hose_out', 'throttle_body_hose_out_clamps'] }],
  waterInlet: ['Water inlet pipe', 'Coolant', 'Lower radiator hose', 'Water pump', { nodes: ['water_inlet_pipe'] }],
  lowerRadiatorHose: ['Lower radiator hose', 'Coolant', 'Radiator', 'Water inlet pipe', { nodes: ['lower_radiator_hose', 'lower_radiator_hose_clamps'] }],
  heaterSupply: ['Heater hose, inlet', 'Coolant', 'Rear of the cylinder head', 'Heater core', { nodes: ['heater_hose_supply', 'heater_hose_supply_clamps'], number: 'NC10-61-211' }],
  heaterReturn: ['Heater hose, outlet', 'Coolant', 'Heater core', 'Water bypass pipe', { nodes: ['heater_hose_return', 'heater_hose_return_clamps'], number: 'NC10-61-212' }],
  waterBypassPipe: ['Water bypass pipe', 'Coolant', 'Heater hose', 'Water inlet pipe', { nodes: ['water_bypass_pipe'], check: 'from' }],
  turboCoolantIn: ['Turbocharger coolant pipe, inlet', 'Coolant', 'Engine', 'Turbocharger', { nodes: ['turbo_coolant_in', 'turbo_coolant_in_fittings'], number: 'BP8J-13-530A', check: 'from' }],
  turboCoolantOut: ['Turbocharger coolant pipe, outlet', 'Coolant', 'Turbocharger', 'Engine block', { nodes: ['turbo_coolant_out', 'turbo_coolant_out_fittings'], number: 'BP8J-13-590B' }],
  reservoirHose: ['Coolant reservoir hose', 'Coolant overflow', 'Radiator filler neck', 'Coolant reservoir', { nodes: ['overflow_hose', 'reservoir_hose_fittings'] }],
  // boost control and vacuum
  wastegatePressure: ['Wastegate hose, boost supply', 'Boost pressure', 'Air pipe No. 6', 'Wastegate hose tee', { nodes: ['idle_air_hose', 'idle_air_hose_clamps', 'idle_air_hose_fittings'] }],
  wastegateActuator: ['Wastegate hose, actuator', 'Boost pressure', 'Wastegate hose tee', 'Wastegate actuator', { nodes: ['wastegate_actuator_hose', 'wastegate_actuator_hose_clamps', 'wastegate_actuator_hose_fittings'] }],
  wastegateValve: ['Wastegate hose, solenoid valve', 'Boost pressure', 'Wastegate hose tee', 'Wastegate solenoid valve', { nodes: ['wastegate_valve_hose', 'wastegate_valve_hose_clamps', 'wastegate_valve_hose_fittings'] }],
  wastegateVent: ['Wastegate hose, vent', 'Air', 'Wastegate solenoid valve', 'Air pipe No. 1', { nodes: ['wastegate_vent_hose', 'wastegate_vent_hose_clamps'] }],
  egrBoostSolenoidHose: ['EGR boost sensor hose', 'Intake manifold pressure', 'EGR boost sensor solenoid valve', 'Intake manifold', { nodes: ['boost_sensor_solenoid_hose', 'boost_sensor_solenoid_hose_clamps'] }],
  vtcsSwitchHose: ['VTCS vacuum switch hose', 'Vacuum', 'VTCS vacuum switch', 'VTCS hose', { nodes: ['vtcs_switch_hose'], check: 'to' }],
  vtcsControlHose: ['VTCS actuator hose', 'Vacuum', 'VTCS solenoid valve', 'Shutter valve actuator', { nodes: ['vtcs_control_hose', 'vtcs_control_hose_fittings'] }],
  vtcsSupplyHose: ['VTCS supply hose', 'Vacuum', 'Vacuum chamber', 'VTCS solenoid valve', { nodes: ['vtcs_supply_hose'] }],
  vtcsCheckHose: ['VTCS check valve hose', 'Vacuum', 'Intake manifold', 'Vacuum chamber', { nodes: ['vtcs_check_valve_hose', 'vtcs_check_valve_hose_fittings', 'vtcs_check_valve_hose_clamps'] }],
  // brake booster vacuum
  boosterHoseEngine: ['Brake vacuum hose, engine side', 'Vacuum', 'Intake manifold', 'Brake vacuum pipe', { nodes: ['brake_vacuum_hose_engine', 'brake_vacuum_hose_engine_clamps'] }],
  boosterPipe: ['Brake vacuum pipe', 'Vacuum', 'Brake vacuum hose, engine side', 'Brake vacuum hose, booster side', { nodes: ['brake_vacuum_pipe', 'brake_vacuum_pipe_fittings'] }],
  boosterHose: ['Brake vacuum hose, booster side', 'Vacuum', 'Brake vacuum pipe', 'Brake booster', { nodes: ['brake_vacuum_hose_booster', 'brake_vacuum_hose_booster_clamps'] }],
  // evaporative emissions and fuel
  purgeTankHose: ['Purge hose, catch tank', 'Fuel vapor', 'Catch tank', 'Purge solenoid valve', { nodes: ['purge_tank_hose', 'purge_tank_hose_clamps', 'purge_tank_hose_fittings'] }],
  purgeIntakeHose: ['Purge hose, check valve', 'Fuel vapor', 'Purge solenoid valve', 'Purge check valve', { nodes: ['purge_intake_hose', 'purge_intake_hose_clamps', 'purge_intake_hose_fittings'] }],
  purgeManifoldHose: ['Purge hose, intake manifold', 'Fuel vapor', 'Purge check valve', 'Intake manifold', { nodes: ['purge_check_valve_hose', 'purge_check_valve_hose_clamps'] }],
  vaporHose: ['Fuel vapor hose', 'Fuel vapor', 'Fuel vapor pipe', 'Catch tank', { nodes: ['canister_vapor_hose', 'canister_vapor_hose_clamps'] }],
  vaporPipe: ['Fuel vapor pipe', 'Fuel vapor', 'Charcoal canister', 'Fuel vapor hose', { nodes: ['canister_vapor_pipe'] }],
  fuelHoseRear: ['Fuel hose, rear', 'Fuel', 'Fuel pipe under the car', 'Pulsation damper', { nodes: ['fuel_feed_hose_rear', 'fuel_feed_hose_rear_fittings'] }],
  fuelHoseFront: ['Fuel hose, front', 'Fuel', 'Pulsation damper', 'Fuel rail', { nodes: ['fuel_feed_hose_front', 'fuel_feed_hose_front_fittings'] }],
  fuelRail: ['Fuel rail', 'Fuel', 'Fuel hose', 'Fuel injectors', { nodes: ['fuel_distributor', 'fuel_distributor_fittings'], anchor: [-1.457, -.77, -1.7], number: 'BP6Z-13-150' }],
  // oil, power steering, A/C
  turboOilIn: ['Turbocharger oil pipe, inlet', 'Engine oil', 'Engine block', 'Turbocharger', { nodes: ['turbo_oil_feed_pipe', 'turbo_oil_feed_pipe_fittings'], number: 'BP8J-14-270A' }],
  turboOilOut: ['Turbocharger oil pipe, outlet', 'Engine oil', 'Turbocharger', 'Engine block', { nodes: ['turbo_oil_drain_pipe', 'turbo_oil_drain_pipe_fittings'], number: 'BP8J-14-260' }],
  psSuction: ['Power steering inlet hose', 'Power steering fluid', 'Power steering reservoir', 'Power steering pump', { nodes: ['ps_suction_hose', 'ps_suction_hose_clamps', 'ps_suction_hose_fittings'], number: 'NC10-32-688' }],
  psPressurePipe: ['Power steering pressure pipe', 'Power steering fluid', 'Power steering pump', 'Pressure hose', { nodes: ['ps_pressure_pipe', 'ps_pressure_pipe_fittings'] }],
  psPressureHose: ['Power steering pressure hose', 'Power steering fluid', 'Pressure pipe', 'Steering gear', { nodes: ['ps_pressure_hose', 'ps_pressure_hose_fittings'], number: 'N115-32-490' }],
  psReturn: ['Power steering return hose', 'Power steering fluid', 'Steering gear', 'Cooler pipe', { nodes: ['ps_return_hose', 'ps_return_hose_clamps', 'ps_return_hose_fittings'] }],
  psCooler: ['Power steering cooler pipe', 'Power steering fluid', 'Return hose', 'Reservoir hose', { nodes: ['ps_cooler_pipe', 'ps_cooler_pipe_fittings'] }],
  psReservoirHose: ['Power steering reservoir hose', 'Power steering fluid', 'Cooler pipe', 'Power steering reservoir', { nodes: ['ps_reservoir_return_hose', 'ps_reservoir_return_hose_clamps', 'ps_reservoir_return_hose_fittings'] }],
  acHigh: ['A/C high-pressure hose', 'Refrigerant', 'A/C compressor', 'Condenser', { nodes: ['ac_flexible_hose_hi', 'ac_flexible_hose_hi_fittings'], number: 'NC72-61-461E' }],
  acCharge: ['A/C high-side service port', 'Refrigerant', 'Condenser', 'Service cap', { nodes: ['ac_high_side_charging_pipe', 'ac_high_side_charging_pipe_fittings'] }],
  acLow: ['A/C low-pressure hose', 'Refrigerant', 'Cooler pipe No. 2', 'A/C compressor', { nodes: ['ac_flexible_hose_lo', 'ac_flexible_hose_lo_fittings'], number: 'NC72-61-4T0F' }],
  acPipe1: ['A/C cooler pipe No. 1', 'Refrigerant', 'Cooler pipe No. 3', 'Evaporator', { nodes: ['ac_cooler_pipe_1', 'ac_cooler_pipe_1_fittings'] }],
  acPipe2: ['A/C cooler pipe No. 2', 'Refrigerant', 'Evaporator', 'Low-pressure hose', { nodes: ['ac_cooler_pipe_2', 'ac_cooler_pipe_2_fittings'] }],
  acPipe3: ['A/C cooler pipe No. 3', 'Refrigerant', 'Condenser', 'Cooler pipe No. 1', { nodes: ['ac_cooler_pipe_3', 'ac_cooler_pipe_3_fittings'] }],
  acSwitchWire: ['A/C pressure switch wire', null, 'Pressure switch', 'Front light harness', { nodes: ['pressure_switch_lead', 'pressure_switch_lead_fittings'] }],
  // brakes and clutch
  brakePipeA: ['Brake pipe, ABS supply 1', 'Brake fluid', 'Brake pipe joint', 'ABS unit', { nodes: ['brake_pipe_primary', 'brake_pipe_primary_fittings'] }],
  brakePipeB: ['Brake pipe, ABS supply 2', 'Brake fluid', 'Brake pipe joint', 'ABS unit', { nodes: ['brake_pipe_secondary', 'brake_pipe_secondary_fittings'] }],
  brakePipeFL: ['Brake pipe, left front', 'Brake fluid', 'ABS unit', 'Left front brake', { nodes: ['brake_pipe_front_left', 'brake_pipe_front_left_fittings'], check: 'to' }],
  brakePipeFR: ['Brake pipe, right front', 'Brake fluid', 'ABS unit', 'Right front brake', { nodes: ['brake_pipe_front_right', 'brake_pipe_front_right_fittings'], check: 'to' }],
  brakePipeR: ['Brake pipe, rear', 'Brake fluid', 'ABS unit', 'Rear brakes', { nodes: ['brake_pipe_rear', 'brake_pipe_rear_fittings'], check: 'to' }],
  brakePipeMC: ['Brake pipe, master cylinder', 'Brake fluid', 'Brake master cylinder', 'Brake pipe joint', { nodes: ['brake_pipe_mc_a', 'brake_pipe_mc_a_fittings', 'brake_pipe_mc_b', 'brake_pipe_mc_b_fittings'] }],
  clutchPipe: ['Clutch pipe', 'Brake fluid', 'Clutch master cylinder', 'Clutch hose', { nodes: ['clutch_pipe', 'clutch_pipe_fittings'] }],
  clutchHose: ['Clutch hose', 'Brake fluid', 'Clutch pipe', 'Clutch release cylinder', { nodes: ['clutch_hose', 'clutch_hose_fittings'], number: 'NC10-41-380', manual: [1045] }],
  // cables and wiring
  accelerator: ['Accelerator cable', null, 'Accelerator pedal', 'Throttle body', { nodes: ['accelerator_cable', 'accelerator_cable_fittings'], number: 'NC10-41-660A' }],
  hoodCable: ['Hood release cable', null, 'Hood release lever', 'Hood latch', { nodes: ['hood_release_cable', 'hood_release_cable_fittings'], check: 'both' }],
  washerHose: ['Windshield washer hose', 'Washer fluid', 'Washer tank', 'Washer nozzles', { nodes: ['washer_hose', 'washer_hose_fittings'], check: 'from' }],
  engineHarness: ['Engine wiring harness', null, 'Firewall', 'Engine sensors and coils', { nodes: ['engine_harness', 'engine_harness_fittings', 'engine_harness_front', 'engine_harness_front_fittings', 'ignition_harness_branch', 'ignition_harness_branch_fittings', 'throttle_sensor_branch', 'throttle_sensor_branch_fittings', 'cam_sensor_lead', 'cam_sensor_lead_fittings', 'crank_sensor_lead', 'crank_sensor_lead_fittings', 'wastegate_valve_lead', 'wastegate_valve_lead_fittings'] }],
  absHarness: ['ABS wiring harness', null, 'ABS unit', 'Front wiring harness', { nodes: ['abs_harness', 'abs_harness_fittings'] }],
  frontHarness: ['Fan wiring harness', null, 'Front light harness', 'Fans', { nodes: ['fan_harness', 'fan_harness_fittings', 'iat_sensor_2_lead'], check: 'to' }],
  headlampHarness: ['Xenon headlight harness', null, 'Right headlight', 'Left headlight', { nodes: ['headlamp_relay_harness', 'headlamp_relay_harness_fittings', 'xenon_igniter_lead_1', 'xenon_igniter_lead_1_fittings', 'xenon_igniter_lead_2', 'xenon_igniter_lead_2_fittings'], until: 'headlights/factory' }],
};

export default Object.fromEntries(Object.entries(L).map(([id, [name, carries, from, to, o]]) => {
  const tag = end => (o.check === end || o.check === 'both' ? ['check'] : []);
  const specs = [['Runs from', from, ...tag('from')], ['Runs to', to, ...tag('to')]];
  if (carries) specs.push(['Carries', carries]);
  return [id, { name, number: o.number, nodes: o.nodes, ...(o.until && { until: o.until }), ...(o.anchor && { anchor: o.anchor }), specs }];
}));
