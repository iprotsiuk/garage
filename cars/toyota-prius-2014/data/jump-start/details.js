const does = text => ({ does: text });
export default {
  donorBattery: does('Charges the discharged 12-volt battery through the cables.'),
  clampTerminal: does('Holds onto the plate of the jump start terminal.'), clampPlus: does('Holds onto the positive (+) terminal of the good battery.'), cablePlus: does('Joins the two positive (+) sides.'),
  clampMinus: does('Holds onto the negative (-) terminal of the good battery.'), clampEngine: does('Holds onto bare metal at the engine. It goes on last and comes off first.'), cableMinus: does('Joins the two negative (-) sides.'),
};
