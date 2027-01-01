// What the A/C refresh brings along. All shapes: car-src/toyota-prius-2014/kit.py
const kit = { file: 'kit', spare: true };
export default {
  drainHoseOut: { ...kit, name: 'A/C drain hose, pulled out', nodes: ['drain_hose_out'] },
  foamCone: { ...kit, name: 'Cone with its tube', nodes: ['foam_cone'] },
  foamCan: { ...kit, name: 'Foam cleaner, can 1', nodes: ['foam_can'], specs: [['Size', '18 oz']] },
  catchPan: { ...kit, name: 'Shallow pan', nodes: ['catch_pan'] },
  towels: { ...kit, name: 'Old towels', nodes: ['towels'] },
  sprayCan: { ...kit, name: 'Vent spray, can 2', nodes: ['spray_can'], specs: [['Size', '4 oz']] },
};
