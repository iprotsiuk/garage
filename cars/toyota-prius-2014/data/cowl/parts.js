// What is below the cowl cover. Shapes: cowl.py in car-src/toyota-prius-2014
const at = { file: 'cowl' }, size = ['Socket', '10 mm', 'check'], torque = ['Torque', '9 ft-lb (12 N·m)'];
export default {
  cowlCoverClips: { ...at, name: 'Cowl cover clips', number: '90467-07076-C0', nodes: ['cowl_cover_clips'], specs: [['Quantity', '2']] },
  cowlPanel: { ...at, name: 'Cowl panel', number: '55701-47031', nodes: ['cowl_panel'], specs: [['Also called', 'Outer cowl top panel']] },
  cowlPanelBolts: { ...at, name: 'Cowl panel bolts', nodes: ['cowl_panel_bolts'], specs: [['Quantity', '9'], size, torque] },
  cowlPad: { ...at, name: 'Cowl insulator pad', nodes: ['cowl_pad'], specs: [['Part number', '55767-47010', 'check'], ['Where it is fixed', 'Under the front of the cowl panel', 'check']] },
  cowlBrace: { ...at, name: 'Cowl brace', number: '55736-47030', nodes: ['cowl_brace'], specs: [['Also called', 'Cowl body mounting reinforcement, left']] },
  cowlBraceBolts: { ...at, name: 'Cowl brace bolts', nodes: ['cowl_brace_bolts'], specs: [['Quantity', '3'], size, torque] },
  wiperMotorPlug: { ...at, name: 'Wiper motor connector', nodes: ['wiper_motor_plug'] },
};
