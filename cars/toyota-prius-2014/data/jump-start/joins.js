export default {
  clampTerminal: { on: ['jumpTerminal'] }, clampPlus: { on: ['donorBattery'] }, cablePlus: { ends: ['clampTerminal', 'clampPlus'] },
  clampMinus: { on: ['donorBattery'] }, clampEngine: { on: ['engineLug'] }, cableMinus: { ends: ['clampMinus', 'clampEngine'] },
};
