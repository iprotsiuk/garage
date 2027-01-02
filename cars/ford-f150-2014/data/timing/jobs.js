// The camshaft timing jobs. Their steps are in procedures.js next to this file, and in ../access/ and ../service/. The job with versions is in checks.js.
export default {
  vctSolenoids: {
    name: 'Camshaft timing solenoids', area: 'bay', files: ['engine'], part: 'vctSolenoidsLeft', parts: [], procedures: [],
    view: { from: [2.5, 16.5, 7], at: [1.9, 9.8, 0.3] },
    related: [['sparkPlugs', 'The coils come off for this job. New plugs are quick to fit now.']], was: { vctSolenoidsLeft: [2.09, 9.92, 0.13] },
  },
  timingChains: {
    name: 'Timing chains and camshaft phasers', area: 'bay', files: ['engine', 'front', 'timing'], part: 'intakeVctLeft',
    parts: ['primaryChain', 'secondaryChainLeft', 'secondaryChainRight', 'intakeVctLeft', 'exhaustVctLeft', 'intakeVctRight', 'exhaustVctRight', 'vctBoltsLeft', 'vctBoltsRight', 'primaryGuideLeft', 'primaryGuideUpper', 'primaryGuideRight', 'primaryTensionerArm', 'primaryTensioner',
      'secondaryTensionerLeft', 'secondaryTensionerRight', 'secondaryShoeLeft', 'secondaryShoeRight', 'crankSprocket', 'timingGearGasket', 'crankSeal', 'crankPulleyBolt', 'intakeGaskets', 'camCoverGasketLeft', 'camCoverGasketRight', 'waterPumpGasket', 'thermostatHousingGasket', 'thermostatSeal', 'fuelPumpBolts'],
    view: { from: [5.5, 12, 8], at: [1.5, 9.1, 0.1] },
    procedures: ['parkTruck', 'fuelPressureOff', 'disconnectBattery', 'engineCoverOff', 'outletPipeOff', 'raiseFront', 'shieldsOff', 'drainEngineOil', 'drainCoolant', 'airPipesOffLeft', 'airPipesOffRight', 'intakeManifoldOff',
      'fuelPumpOff', 'coilsOffLeft', 'camCoverOffLeft', 'coilsOffRight', 'camCoverOffRight', 'pumpBeltOff', 'acBeltOff', 'thermostatHousingOff', 'waterPumpOff', 'crankPulleyOff', 'frontDriveOff', 'frontCoverOff',
      'timingOff', 'timingOn',
      'frontCoverOn', 'crankPulleyOn', 'frontDriveOn', 'waterPumpRefit', 'thermostatHousingOn', 'pumpBeltOn', 'acBeltOn', 'camCoverOnRight', 'coilsOnRight', 'camCoverOnLeft', 'coilsOnLeft', 'fuelPumpOn', 'intakeManifoldOn',
      'airPipesOnRight', 'airPipesOnLeft', 'shieldsOn', 'lowerFront', 'outletPipeOn', 'fillEngineOil', 'connectBattery', 'fuelPressureOn', 'fillCoolant', 'engineCoverOn', 'misfireRelearn', 'leakCheck'],
    related: [['vctSolenoids', 'The timing solenoids come out in this job. Old ones are quick to replace now.'], ['waterPump', 'The water pump comes off too. A new one fits the same way.']], was: { intakeVctLeft: [1.26, 9.38, 0.14] },
  },
};
