// The camshaft timing jobs. Their steps are in procedures.js next to this file, and in ../access/ and ../service/. The job with versions is in checks.js.
export default {
  vctSolenoids: {
    name: 'Camshaft timing solenoids', area: 'bay', files: ['engine'], part: 'vctSolenoidsLeft', parts: [], procedures: [],
    view: { from: [2.5, 16.5, 7], at: [1.9, 9.8, 0.3] },
    related: [['sparkPlugs', 'The coils come off for this job. New plugs are quick to fit now.']], was: { vctSolenoidsLeft: [2.09, 9.92, 0.13] },
  },
};
