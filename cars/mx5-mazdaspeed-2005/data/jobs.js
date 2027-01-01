import battery from './battery/jobs.js';
import brakeFluid from './brake-fluid/jobs.js';
import jacking from './jacking/jobs.js';
import spare from './spare/jobs.js';
import pedals from './pedals/jobs.js';
import { bodyPanels, crossmemberSet } from './sets.js';
import speakers from './speakers/jobs.js';
import conlock from './conlock/jobs.js';
import vents from './vents/jobs.js';
import cluster from './cluster/jobs.js';
import dash from './dash/jobs.js';
import mods from './mods.js';
import mirrors from './mirrors/jobs.js';
import locks from './locks/jobs.js';
import windows from './windows/jobs.js';
// A job replaces one thing. `also` holds small work worth adding while the car is apart:
// it can insert procedures after another one, or only add a part to the list.
// `related` names other jobs that reach the same place. They stay jobs of their own and are only linked.
// with an undertray on the car
const tray = proc => ({ proc, ifFitted: 'undertray' }), drain = [tray('openTrayDoor'), 'drainCoolant', tray('closeTrayDoor')], trayFile = { file: 'undertray', ifFitted: 'undertray' };
const before = ['disconnectBattery', 'raiseFront', tray('removeUnderCover'), 'drainCoolant', 'removeAirHose1', 'removeStrutBar', 'removeAirPipe1', 'removePsBelt', 'loosenPumpPulley', 'removeAltBelt', 'disconnectRadiatorHoses', 'removeCoilsPlugs', 'removeValveCover', 'removeFrontPulleys', 'removeTimingCovers', 'removeTimingBelt'];
const after = ['fitTimingBelt', 'setBeltTension', 'fitTimingCovers', 'fitFrontPulleys', 'fitValveCover', 'fitCoilsPlugs', 'connectRadiatorHoses'];
const last = ['fitStrutBar', 'fitAirHose1', 'refillCoolant', 'checkAltBelt', 'checkPsBelt', 'checkFront', tray('fitUnderCover'), 'lowerFront', 'checkEngineOil'];
const faint = [...bodyPanels, 'frontHarness', 'headlampHarness', 'engineHarness', 'radiator', 'radiatorCap', 'fans', 'condenser', 'intercooler', 'reservoir', 'reservoirHose', 'upperRadiatorHose', 'throttleHose', 'bypassHose', 'tee', 'thermostat', 'airHose1', 'airHose2', 'airHose8', 'airPipe1', 'airPipe5', 'airBypassValve', 'airBypassHose', 'vacuumHose', 'wastegateTee', 'wastegatePressure', 'wastegateActuator', 'wastegateValve', 'throttleElbow', 'psBelt', 'altBelt', 'waterPumpPulley', 'waterPumpPulleyBolts', 'crankPulley', 'crankPulleyBolts', 'crankSensorPlate', 'timingCoverUpper', 'timingCoverUpperBolts', 'timingCoverMiddle', 'timingCoverMiddleBolts', 'timingCoverLower', 'timingCoverLowerBolts', 'valveCover'];

export default {
  bypassHose: {
    name: 'Coolant bypass hose', part: 'bypassHose', parts: ['bypassHose'], view: { from: [1.9, 1.3, 4.6], at: [0.8, -2.1, 0.6] }, seeThrough: ['airHose1'],
    files: [trayFile, 'jacking', 'rear_floor'], procedures: ['disconnectBattery', 'raiseFront', ...drain, 'lowerFront', 'removeAirHose1', 'removeBypassHose', 'fitBypassHose', 'fitAirHose1', 'refillCoolant'],
    also: [{ id: 'throttleHose', part: 'throttleHose', why: 'It connects to the same tee. The coolant only has to be drained once.',
      insert: [['removeBypassHose', ['removeThrottleHose', 'fitThrottleHose']]] }], was: { bypassHose: [0.83, -2.74, 0.54] },
  },
  psBelt: {
    name: 'Power steering belt', part: 'psBelt', parts: ['psBelt'], view: { from: [1.4, 1.0, 5.4], at: [0.85, -3.2, 0.7] }, seeThrough: ['airHose1', 'airHose2', 'radiator', 'fans', 'condenser', 'intercooler', 'reservoirHose'],
    procedures: ['disconnectBattery', 'removeAirHose1', 'removePsBelt', 'fitPsBelt', 'fitAirHose1', 'runEngine', 'checkPsBelt'],
    related: [['altBelt', 'It sits right behind this belt.']], was: { psBelt: [0.84, -3.82, 0.7] },
  },
  altBelt: {
    name: 'Alternator belt', part: 'altBelt', parts: ['altBelt'], view: { from: [-0.6, 1.0, 5.6], at: [-0.6, -3.3, 0.5] }, seeThrough: ['radiator', 'radiatorCap', 'reservoir', 'fans', 'upperRadiatorHose', 'throttleHose', 'vacuumHose', 'airBypassValve', 'airBypassHose', 'airHose1', 'psBelt', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'],
    files: [trayFile, 'jacking', 'rear_floor'], procedures: ['disconnectBattery', 'raiseFront', tray('removeUnderCover'), 'removeAirHose1', 'removePsBelt', 'removeAltBelt', 'fitAltBelt', 'fitPsBelt', 'fitAirHose1', 'runEngine', 'checkAltBelt', 'checkPsBelt', tray('fitUnderCover'), 'lowerFront'],
    related: [['psBelt', 'It comes off for this job.']], was: { altBelt: [-0.59, -3.67, 0.45] },
  },
  oilChange: {
    name: 'Engine oil and filter', files: ['jacking', 'rear_floor'], part: 'oilFilter', parts: ['oilFilter', 'oilDrainWasher'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'],
    procedures: ['raiseFront', 'drainOil', 'removeOilFilter', 'fitOilFilter', 'refillOil', 'lowerFront', 'checkOilLevel'], was: { oilFilter: [-1.93, -3.85, -1.4] },
  },
  transFluid: {
    name: 'Transmission fluid', files: ['jacking', 'rear_floor'], part: 'gearbox', parts: [], view: { from: [5.2, -8.6, -5.0], at: [0.7, -5.2, -6.2] }, seeThrough: ['catalyticConverter', 'oxygenSensorFront', 'oxygenSensorRear', ...bodyPanels],
    procedures: ['raiseWholeCar', 'drainTransmission', 'fillTransmission', 'lowerWholeCar', 'checkTransmission'], was: { gearbox: [-0.41, -4.39, -7.16] },
  },
  timingBelt: {
    name: 'Timing belt', files: [trayFile, 'jacking', 'rear_floor'], part: 'timingBelt', parts: ['timingBelt', 'valveCoverGasket'], view: { from: [-0.6, -0.9, 6.6], at: [0.07, -2.7, 0.1] }, seeThrough: faint,
    procedures: [...before, ...after, 'fitAltBelt', 'fitPsBelt', 'fitAirPipe1', ...last],
    also: [
      { id: 'tensioner', part: 'tensioner', why: 'It only comes off with the timing belt off.', insert: [['removeTimingBelt', ['removeTensioner', 'fitTensioner']]] },
      { id: 'idler', part: 'idler', why: 'It only comes off with the timing belt off.', insert: [['removeTimingBelt', ['removeIdler', 'fitIdler']]] },
      { id: 'altBelt', part: 'altBelt', why: 'It comes off for this job. Put a new one on instead of the old one.' },
      { id: 'psBelt', part: 'psBelt', why: 'It comes off for this job. Put a new one on instead of the old one.' },
    ],
    related: [['waterPump', 'It sits behind this belt and needs the same parts removed.']], was: { timingBelt: [0.1, -2.78, -0.12] },
  },
  waterPump: {
    name: 'Water pump', files: [trayFile, 'jacking', 'rear_floor'], part: 'waterPump', parts: ['waterPump', 'waterPumpGasket', 'waterPumpSeal', 'waterInletGasket', 'waterInletRing', 'valveCoverGasket'], view: { from: [1.0, -1.9, 5.4], at: [0.2, -3.0, 0.1] }, seeThrough: [...faint, 'timingBelt', 'psPump', 'psAdjuster'],
    procedures: [...before, 'removeTensioner', 'removeIdler', 'removeAirCleaner', 'removeHeatShield', 'movePsPump', 'moveAcCompressor', 'removeWaterPump', 'fitWaterPump', 'returnAcCompressor', 'returnPsPump', 'fitHeatShield', 'fitTensioner', 'fitIdler', ...after, 'fitAltBelt', 'fitPsBelt', 'fitAirPipe1', 'fitAirCleaner', ...last],
    also: [
      { id: 'timingBelt', part: 'timingBelt', why: 'It comes off for this job. Put a new one on instead of the old one.' },
      { id: 'tensioner', part: 'tensioner', why: 'It comes off for this job.' },
      { id: 'idler', part: 'idler', why: 'It comes off for this job.' },
      { id: 'altBelt', part: 'altBelt', why: 'It comes off for this job. Put a new one on instead of the old one.' },
      { id: 'psBelt', part: 'psBelt', why: 'It comes off for this job. Put a new one on instead of the old one.' },
    ],
    related: [['timingBelt', 'It comes off for this job.']], was: { waterPump: [0.07, -3.13, 0.06] },
  },
  latchCaps: {
    name: 'Soft top latch caps', area: 'cabin', files: ['roof', 'exterior'], part: 'roofCap', installs: 'latchCaps/fitted', parts: ['roofCap', 'roofCapR'], view: { from: [3.47, 4.56, -12.29], at: [4.42, 3.78, -13.79] }, seeThrough: ['windshieldFrame', 'windshieldMolding', 'roofBow', 'softTop', 'softTopWindow', 'roofStriker'],
    procedures: ['lowerTop', 'fitCapDriver', 'fitCapPassenger', 'closeTop'],
    related: [['latchAdjust', 'If a gap is still off.']], was: { roofCap: [4.49, 3.71, -13.68] },
  },
  latchAdjust: {
    name: 'Soft top latch adjustment', area: 'cabin', files: ['roof', 'exterior'], part: 'roofLatchNut', parts: [], view: { from: [3.52, 2.88, -15.81], at: [4.44, 3.67, -13.87] },
    procedures: ['adjustLatch'],
    related: [['latchCaps', 'Fit missing caps first.']], was: { roofLatchNut: [4.47, 3.69, -13.81] },
  },
  ...windows,
  ...locks,
  ...mirrors,
  ...mods('jobs'),
  ...dash,
  ...cluster,
  ...vents,
  ...conlock,
  ...speakers,
  ...pedals,
  ...battery,
  ...jacking,
  ...spare,
  ...brakeFluid,
};
