// The camshaft timing jobs that come in versions. Rules: docs/checks.md
const open = ['parkTruck', 'disconnectBattery', 'engineCoverOff', 'outletPipeOff'], close = ['outletPipeOn', 'engineCoverOn', 'connectBattery'];
// with the fuel pump opened, the leaks are looked for before the engine cover goes back on
const closeFuel = ['outletPipeOn', 'connectBattery', 'fuelPressureOn', 'engineCoverOn'];
const right = ['airPipesOffRight', 'coilsOffRight', 'camCoverOffRight', 'vctSwapRight', 'camCoverOnRight', 'coilsOnRight', 'airPipesOnRight'];
const leftOff = ['raiseFront', 'shieldsOff', 'airPipesOffLeft', 'fuelPumpOff', 'coilsOffLeft', 'camCoverOffLeft', 'vctSwapLeft', 'camCoverOnLeft', 'coilsOnLeft', 'fuelPumpOn', 'airPipesOnLeft', 'shieldsOn', 'lowerFront'];
const parts = s => [`vctSolenoids${s}`, `camCoverGasket${s}`];
export default {
  vctSolenoids: {
    ask: 'Which solenoids do you replace?',
    ends: {
      right: { name: 'Passenger’s side, cylinders 1 to 3', part: 'vctSolenoidsRight', parts: parts('Right'), procedures: [...open, ...right, ...close, 'tryEngine'] },
      left: { name: 'Driver’s side, cylinders 4 to 6', part: 'vctSolenoidsLeft', parts: [...parts('Left'), 'fuelPumpBolts'], procedures: ['parkTruck', 'fuelPressureOff', ...open.slice(1), ...leftOff, ...closeFuel, 'tryEngine'] },
      both: { name: 'Both sides', part: 'vctSolenoidsLeft', parts: [...parts('Left'), ...parts('Right'), 'fuelPumpBolts'], procedures: ['parkTruck', 'fuelPressureOff', ...open.slice(1), ...right, ...leftOff, ...closeFuel, 'tryEngine'] },
    },
  },
};
