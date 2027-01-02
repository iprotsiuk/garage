// Pads alone, or pads and rotors: the same work, with the brackets and rotors left on or taken off
const ask = 'What do you replace?';
const front = work => ['readyForBattery', 'openBatteryBay', 'openHood', 'loosenFrontNuts', 'raiseFront', 'calmBrakes', 'disconnectBattery', 'emptyBrakePressure', 'frontWheelsOff', ...work, 'frontWheelsOn', 'lowerFront', 'tightenFrontNuts', 'fillBrakeFluid', 'connectBattery', 'wakeBrakes', 'closeBatteryBay', 'closeHood', 'tryBrakes', 'afterBrakes'];
const rear = work => ['readyForBattery', 'openBatteryBay', 'openHood', 'loosenRearNuts', 'calmBrakes', 'disconnectBattery', 'emptyBrakePressure', 'raiseRear', 'rearWheelsOff', ...work, 'rearWheelsOn', 'lowerRear', 'tightenRearNuts', 'fillBrakeFluid', 'connectBattery', 'wakeBrakes', 'checkParkingBrake', 'closeBatteryBay', 'closeHood', 'tryBrakes', 'afterBrakes'];
export default {
  frontBrakes: { ask, ends: {
    pads: { name: 'Front pads only', part: 'frontBrakePads', parts: ['frontBrakePads'], procedures: front(['frontPadsLeft', 'frontPadsRight']) },
    rotors: { name: 'Front pads and rotors', part: 'frontBrakeDiscs', parts: ['frontBrakePads', 'frontBrakeDiscs'], procedures: front(['frontRotorLeft', 'frontRotorRight']) },
  } },
  rearBrakes: { ask, ends: {
    pads: { name: 'Rear pads only', part: 'rearBrakePads', parts: ['rearBrakePads', 'rearPadSprings'], procedures: rear(['rearPadsLeft', 'rearPadsRight']) },
    rotors: { name: 'Rear pads and rotors', part: 'rearBrakeDiscs', parts: ['rearBrakePads', 'rearPadSprings', 'rearBrakeDiscs'], procedures: rear(['rearRotorLeft', 'rearRotorRight']) },
  } },
};
