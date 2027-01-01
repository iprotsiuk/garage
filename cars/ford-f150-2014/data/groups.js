// Parts that belong together in the view.
// the hood and what swings up with it
export const hood = { file: 'body', parts: ['hood', 'hoodStriker'], pose: { pivot: [0, 12.5, -3.3], axis: [1, 0, 0], deg: -52 }, part: 'hoodHinge' };
// ---- doors and the tailgate, see js/opens.js
const inDoor = ['inside_handle', 'window_switch', 'watershield', 'door_speaker', 'window_regulator', 'window_motor', 'regulator_bolts', 'door_latch', 'latch_bolts', 'latch_rods', 'latch_cable', 'door_bracket', 'door_hinge_leaves', 'door_check', 'door_wiring'];
const door = (w, name, z, more = []) => ({ id: w + 'Door', name, sides: true, nodes: ['door_' + w, `door_${w}_trim`, `door_${w}_card`, 'glass_door_' + w, 'handle_' + w, ...inDoor.map(n => `${n}_${w}`), ...more], pose: { pivot: [9.5, 0, z], axis: [0, 1, 0], deg: -62 }, faces: [1, 0, 0], time: 1 });
export const opens = [
  door('front', 'Front door', -6.2, ['mirror', 'mirror_glass', 'door_tweeter', 'lock_cylinder']),
  door('rear', 'Rear door', -17.15),
  { id: 'tailgate', name: 'Tailgate', nodes: ['tailgate', 'tailgate_handle', 'badge_tail', 'tailgate_access_panel', 'tailgate_latch', 'tailgate_latch_r', 'tailgate_latch_control', 'tailgate_latch_rod', 'tailgate_latch_rod_r'], pose: { pivot: [0, 8.0, -47.75], axis: [1, 0, 0], deg: -90 }, faces: [0, 0, -1], time: 1.1,
    cables: [{ nodes: ['tailgate_cable_box', 'tailgate_cable_gate'], from: [8.3, 12.2, -47.36], to: [8.3, 12.2, -47.48], fold: [8.3, 8.9, -47.4] }] },
];
// if one of these is in the way of a job on something else, all of them go see-through
export const together = [['battery', 'batteryTray', 'batteryClamp', 'batteryCableNegative', 'batteryCablePositive', 'batteryCurrentSensor', 'highCurrentFuses', 'batteryTerminalCover'], ['fuseBox', 'fuseBoxLid', 'fuseBoxFuses', 'fuseBoxCable'], ['pcm', 'pcmBolts', 'pcmBracket', 'pcmCover', 'pcmEngineConnector'], ['cabFusePanel', 'cabFuses', 'cabFuseWires', 'cabFuseCover'],
  ['acDischargeLine', 'acSuctionLine', 'txvLines', 'acFittingNuts', 'acSeals', 'acServiceCapHigh', 'acServiceCapLow', 'acPressureSensor', 'acPressureConnector'],
  ['heaterBox', 'evaporatorCore', 'heaterCore', 'blowerMotor', 'plenumChamber', 'dashDucts', 'floorDuct', 'defrostDuct', 'heaterWiring'],
  ['fuelPumpModule', 'fuelPumpRing', 'fuelPumpSeal', 'fuelSupplyLine', 'tankVaporLine'], ['washerTank', 'washerPump', 'washerHose'], ['wiperLinkage', 'wiperMotor'],
  ['dash', 'dashEndCaps', 'dashPanelLeft', 'steeringColumnPanel', 'dashPanelCenterLeft', 'dashPanelCenterRight', 'dashPanelRight', 'gaugeHood', 'gauges', 'radio', 'climateControls', 'dashTray', 'gloveBox', 'airbagCover', 'passengerAirbag', 'dashBeam', 'dashBeamBolts', 'dashBeamFeet', 'dashHarness'],
  ['steeringWheel', 'driverAirbag', 'steeringWheelBolt', 'clockspring', 'columnCover', 'wiperLever', 'ignitionLock'], ['console', 'armrest', 'shiftLever'],
  ...['Front', 'Rear'].map(w => ['door', 'glassDoor', 'doorTrim', 'insideHandle', 'windowSwitch', 'watershield', 'doorSpeaker', 'windowRegulator', 'windowMotor', 'regulatorBolts', 'doorLatch', 'latchBolts', 'latchRods', 'latchCable', 'doorBracket', 'doorCheck', 'doorWiring', 'handle'].map(k => k + w)),
  ['headliner', 'overheadConsole', 'rearDomeLamp', 'sunVisor', 'sunVisorClip', 'garmentHook'], ['frontSeat', 'seatTrack', 'seatTrackMotor', 'seatWires']];
export { isWiring } from '../../shared/wiring.js';
