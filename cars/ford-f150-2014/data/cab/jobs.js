// Lifting the cab. The steps are in procedures.js next to this file and in ../access/.
export default {
  liftCab: {
    name: 'Lift the cab off the frame', area: 'bay', files: ['mounts', 'gear'], part: 'cabMount1', parts: ['steeringShaftBolt'],
    view: { from: [40, 13, 8], at: [0, 9, -12] },
    procedures: ['cabReady', 'parkTruck', 'disconnectBattery', 'engineCoverOff', 'drainCoolant', 'outletPipeOff', 'airPipesOffLeft', 'airPipesOffRight', 'driveBeltOff', 'truckUp', 'cabBoltsLoose', 'shieldsOff', 'cabBelow', 'compressorUp', 'truckDown', 'cabCoolantLines', 'cabBrakesFree', 'cabSteeringFree', 'cabWiresFree', 'cabArms', 'cabBoltsOut', 'cabRaise',
      'cabLower', 'cabBoltsIn', 'cabWiresBack', 'cabSteeringBack', 'cabBrakesBack', 'cabCoolantBack', 'truckUp', 'compressorBack', 'cabBelowBack', 'shieldsOn', 'truckDown', 'driveBeltOn', 'airPipesOnLeft', 'airPipesOnRight', 'outletPipeOn', 'engineCoverOn', 'connectBattery', 'fillCoolant', 'cabCheck', 'testBrakes', 'leakCheck', 'cabLater'],
    related: [['manifolds', 'Broken rear studs are much easier to reach with the cab up.'], ['turbos', 'With the cab up, both turbochargers are open from above.']], was: { cabMount1: [5.85, 5.81, -5.42] },
  },
};
