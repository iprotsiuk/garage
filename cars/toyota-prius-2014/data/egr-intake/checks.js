// The under cover goes back on last, after the look for leaks. On ramps the car stays up until the engine has coolant again: it can't roll off without starting
const off = ['removeWipers', 'removeCowl', 'removeEngineCover', 'openAirCleaner', 'removeAirCleanerCase', 'removeEgrPipe', 'removeEgrCooler', 'removeThrottleBody', 'removeIntakeManifold'];
const clean = ['cleanEgrCooler', 'cleanEgrValve', 'cleanIntakeManifold'];
const on = ['fitIntakeManifold', 'fitThrottleBody', 'fitEgrCooler', 'fitEgrPipe', 'fitAirCleanerCase', 'closeAirCleaner', 'fitEngineCover', 'refillCoolant', 'bleedCoolant', 'fitCowl', 'fitWipers'];
const parts = ['egrValveGasket', 'egrCoolerGasket', 'egrExhaustNuts', 'egrPipeGasketValve', 'egrPipeGasketIntake', 'intakeGasket', 'throttleGasket', 'dipstickGuideSeal'];
export default {
  egrCleaning: {
    ask: 'How do you raise the front?',
    ends: {
      ramps: { name: 'On ramps', part: 'ramps', parts, procedures: ['driveOntoRamps', 'removeUnderCover', 'openHood', 'drainCoolant', ...off, ...clean, ...on, 'closeHood', 'tryFittedWipers', 'fitUnderCover', 'rollOffRamps', 'checkCoolantLevel'] },
      stands: { name: 'With a jack and stands', part: 'jackStands', parts, procedures: ['raiseFront', 'removeUnderCover', 'openHood', 'drainCoolant', 'lowerFront', ...off, ...clean, ...on, 'closeHood', 'tryFittedWipers', 'raiseFront', 'fitUnderCover', 'lowerFront', 'checkCoolantLevel'] },
    },
  },
};
