// The rear axle fluid comes in versions: the amount and the friction modifier depend on the differential. Rules: docs/checks.md
const start = ['parkLevel', 'checkFillPlug', 'diffCoverOff', 'diffFacesClean', 'diffCoverOn'];
export default {
  rearAxleFluid: {
    ask: 'Which differential is in the axle? The axle tag says it.',
    ends: {
      open: { name: 'Open, tag letter C', why: 'The letter in the ratio on the axle tag is C.', part: 'rearDiffCover', parts: [], procedures: [...start, 'fillRearAxleOpen', 'checkRearAxle'] },
      lok: { name: 'Traction-Lok limited slip, tag letter L', why: 'The letter in the ratio on the axle tag is L. Its clutches need friction modifier in the fluid.', part: 'rearDiffCover', parts: [], procedures: [...start, 'fillRearAxleLok', 'checkRearAxle'] },
      eld: { name: 'Electronic locking, tag letter E', why: 'The letter in the ratio on the axle tag is E. A wire plugs into the axle, and pulling out the 4x4 knob in 4H or 4L locks it.', part: 'rearDiffCover', parts: [], procedures: [...start, 'fillRearAxleEld', 'checkRearAxle'] },
    },
  },
};
