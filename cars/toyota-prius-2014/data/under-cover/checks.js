const work = ['removeUnderCover', 'fitUnderCover'];
export default {
  engineUnderCover: {
    ask: 'How do you raise the front?',
    ends: {
      ramps: { name: 'On ramps', part: 'ramps', parts: [], procedures: ['driveOntoRamps', ...work, 'rollOffRamps'] },
      stands: { name: 'With a jack and stands', part: 'jackStands', parts: [], procedures: ['raiseFront', ...work, 'lowerFront'] },
    },
  },
};
