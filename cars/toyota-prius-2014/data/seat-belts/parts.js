// The seat belts with their buckles, guides, anchors, and retractors. Shapes: belts.py in car-src/toyota-prius-2014
const belts = { file: 'belts' };
const pair = (...ids) => ids.flatMap(id => [id, id + '_r']);
const big = ['Torque', '31 ft-lb (42 N·m)'];
export default {
  frontBelts: { ...belts, name: 'Front seat belts', number: '73220-47180 left, 73210-47230 right', nodes: pair('front_belt', 'front_belt_inner'), specs: [['Car built before Oct 2013', '73220-47092 left, 73210-47122 right', 'check'], ['Color', 'Add the code for your trim. Dark gray is B0, before Oct 2013 B1', 'check']] },
  frontBeltCovers: { ...belts, name: 'Front belt height adjuster covers', nodes: pair('front_belt_cover') },
  frontBeltAdjusters: { ...belts, name: 'Front belt height adjusters', nodes: pair('front_belt_adjuster') },
  frontBeltAdjusterBolts: { ...belts, name: 'Height adjuster bolts', nodes: pair('front_belt_adjuster_bolts'), specs: [['Quantity', '2 on each side'], big] },
  frontBeltLoops: { ...belts, name: 'Front belt shoulder anchors', nodes: pair('front_belt_loop') },
  frontBeltLoopNuts: { ...belts, name: 'Shoulder anchor nuts', nodes: pair('front_belt_loop_nut'), specs: [big] },
  frontBeltAnchorCovers: { ...belts, name: 'Front belt floor anchor covers', number: '73233-60020-C0', nodes: pair('front_belt_anchor_cover'), specs: [['Held by', '3 claws']] },
  frontBeltAnchorBolts: { ...belts, name: 'Front belt floor anchor bolts', nodes: pair('front_belt_anchor_bolt'), specs: [big] },
  frontBeltRetractors: { ...belts, name: 'Front belt retractors with tensioner', nodes: pair('front_belt_retractor'), specs: [['Comes with', 'The front seat belt']] },
  frontBeltRetractorUpperBolts: { ...belts, name: 'Front retractor upper bolts', nodes: pair('front_belt_retractor_upper_bolt'), specs: [['Torque', '66 in-lb (7.5 N·m)']] },
  frontBeltRetractorLowerBolts: { ...belts, name: 'Front retractor lower bolts', nodes: pair('front_belt_retractor_lower_bolt'), specs: [big] },
  frontBuckles: { ...belts, name: 'Front seat belt buckles', nodes: pair('front_buckle'), specs: [['Number, driver', '73230-47360 or 73230-47370', 'check'], ['Number, passenger', '73240-47160'], ['Passenger, car built before Oct 2013', '73240-47080', 'check']] },
  frontBuckleNuts: { ...belts, name: 'Front buckle nuts', nodes: pair('front_buckle_nut'), specs: [big] },
  rearBelts: { ...belts, name: 'Rear outer seat belts', number: '73360-47061', nodes: pair('rear_belt'), specs: [['Car built from Aug 2014', '73360-47062', 'check'], ['Torque of the floor bolt', '31 ft-lb (42 N·m)']] },
  rearBeltGuides: { ...belts, name: 'Rear belt guides', nodes: pair('rear_belt_guide') },
  rearBeltOutlets: { ...belts, name: 'Rear belt openings in the side trim', nodes: pair('rear_belt_outlet') },
  rearBeltRetractors: { ...belts, name: 'Rear belt retractors', nodes: pair('rear_belt_retractor'), specs: [['Comes with', 'The rear outer seat belt']] },
  rearBeltRetractorBolts: { ...belts, name: 'Rear retractor bolts', nodes: pair('rear_belt_retractor_bolt'), specs: [big] },
  rearBeltBrackets: { ...belts, name: 'Rear retractor brackets', nodes: pair('rear_belt_bracket') },
  rearBeltBracketBolts: { ...belts, name: 'Rear retractor bracket bolts', nodes: pair('rear_belt_bracket_bolts'), specs: [['Quantity', '2 on each side'], big] },
  centerBelt: { ...belts, name: 'Rear center seat belt', number: '73350-47030', nodes: ['rear_belt_center'], specs: [['Car built from Aug 2014', '73350-47031', 'check'], ['Torque of the floor bolt', '31 ft-lb (42 N·m)']] },
  centerBeltGuide: { ...belts, name: 'Center belt guide', nodes: ['rear_belt_center_guide'] },
  centerBeltRetractor: { ...belts, name: 'Center belt retractor', nodes: ['rear_belt_center_retractor'], specs: [['Comes with', 'The rear center seat belt']] },
  centerBeltRetractorNut: { ...belts, name: 'Center belt retractor nut', nodes: ['rear_belt_center_nut'], specs: [big] },
  rearBuckles: { ...belts, name: 'Rear buckles, left and center', nodes: ['rear_buckles'], specs: [['Torque of the floor bolt', '31 ft-lb (42 N·m)']] },
  rearBuckleRight: { ...belts, name: 'Rear buckle, right', nodes: ['rear_buckle_r'], specs: [['Torque of the floor bolt', '31 ft-lb (42 N·m)']] },
  rearSeatKnobs: { ...belts, name: 'Rear backrest release knobs', nodes: pair('rear_seat_knob') },
};
