// What a jump start brings along. All shapes: car-src/toyota-prius-2014/jump.py
const jump = { file: 'jump', spare: true };
export default {
  donorBattery: { ...jump, name: '12-volt battery of the other car', nodes: ['donor_battery'] },
  clampTerminal: { ...jump, name: 'Red clamp, this car', nodes: ['clamp_terminal'] },
  cablePlus: { ...jump, name: 'Red jumper cable', nodes: ['cable_plus'] },
  clampPlus: { ...jump, name: 'Red clamp, other car', nodes: ['clamp_plus'] },
  clampMinus: { ...jump, name: 'Black clamp, other car', nodes: ['clamp_minus'] },
  cableMinus: { ...jump, name: 'Black jumper cable', nodes: ['cable_minus'] },
  clampEngine: { ...jump, name: 'Black clamp, this car', nodes: ['clamp_engine'] },
};
