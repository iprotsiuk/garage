const work = ['openHoodWarm', 'openOilAccess', 'drainOil', 'changeOilFilter', 'refillOil', 'checkOilLeaks', 'closeOilAccess'], parts = ['oilFilter', 'oilFilterRing', 'oilDrainGasket'];
export default {
  oilChange: {
    ask: 'How do you raise the front?',
    ends: {
      ramps: { name: 'On ramps', part: 'ramps', parts, procedures: ['warmOil', 'driveOntoRamps', ...work, 'driveOffRamps', 'openHoodWarm', 'checkOilLevel', 'closeHood', 'resetOilReminder'] },
      stands: { name: 'With a jack and stands', part: 'jackStands', parts, procedures: ['warmOil', 'raiseFront', ...work, 'lowerFront', 'checkOilLevel', 'closeHood', 'resetOilReminder'] },
    },
  },
};
