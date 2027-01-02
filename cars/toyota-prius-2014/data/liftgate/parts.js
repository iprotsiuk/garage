// What the liftgate hangs on: hinges, gas struts, and the opening with its seal. Shapes: gate.py in car-src/toyota-prius-2014
const gate = { file: 'gate' };
const pair = id => [id, id + '_r'];
export default {
  liftgateHinges: { ...gate, name: 'Liftgate hinges', nodes: pair('liftgate_hinge') },
  liftgateHingeLeaves: { ...gate, name: 'Liftgate hinges, upper half', nodes: pair('liftgate_hinge_leaf') },
  liftgateHingeBolts: { ...gate, name: 'Liftgate hinge bolts', nodes: pair('liftgate_hinge_bolts') },
  liftgateStruts: { ...gate, name: 'Liftgate gas struts', nodes: [...pair('liftgate_strut'), ...pair('liftgate_strut_rod')] },
  liftgateStrutMounts: { ...gate, name: 'Liftgate strut mounts, lower', nodes: pair('liftgate_strut_bracket') },
  liftgateStrutStuds: { ...gate, name: 'Liftgate strut mounts, upper', nodes: pair('liftgate_strut_stud') },
  liftgateStrutBolts: { ...gate, name: 'Liftgate strut mount bolts', nodes: pair('liftgate_strut_bracket_bolts') },
  liftgateGuides: { ...gate, name: 'Liftgate side guides', nodes: pair('liftgate_guide') },
  liftgateGuideCatches: { ...gate, name: 'Liftgate side guides, body side', nodes: pair('liftgate_guide_catch') },
  liftgateChannel: { ...gate, name: 'Liftgate opening', nodes: ['liftgate_channel'] },
  liftgateSeal: { ...gate, name: 'Liftgate seal', nodes: ['liftgate_seal'] },
  liftgateHarness: { ...gate, name: 'Liftgate wiring harness', nodes: ['liftgate_harness', 'liftgate_harness_end', 'liftgate_harness_boot'] },
  rearWasherHose: { ...gate, name: 'Rear washer hose', nodes: ['liftgate_washer_hose', 'liftgate_washer_hose_end', 'liftgate_washer_hose_boot'] },
};
