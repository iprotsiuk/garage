// Places on the car where one of several parts can sit. Fields: docs/jobs.md
const off = ['hardtop', 'rearWindow', 'headliner', 'wireDefrost', 'wireDefrostGround'];
export default {
  roof: { name: 'Roof', now: 'Hardtop', options: { open: 'Open', soft: 'Soft top' }, takesOff: { open: [...off, 'roofLatch'], soft: off } },
};
