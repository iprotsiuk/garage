// Order of the cables, places of the clamps, and times: owner's manual, "If the 12-volt battery is discharged"
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const box = { from: [4.2, 12.4, 7.4], at: [6.2, 7.6, 1.9] }, plate = { from: [5.2, 9.8, 3.9], at: [6.3, 7.8, 1.05] }, lug = { from: [-1.7, 10.4, 7.4], at: [-3.1, 7.9, 3.2] }, post = { from: [5.6, 6.2, 19.5], at: [2.9, 1.7, 14] }, both = { from: [17, 17, 30], at: [2.2, 3.8, 9] }, button = { from: [.2, 9.2, -10.6], at: [1.75, 8.1, -7.3] };
const lidOut = [[-.13, .22, 0], [0, 2.6, 0]], red = deg => ({ parts: ['jumpTerminalCover'], pivot: [6.395, 7.739, .993], axis: [0, 0, 1], deg });
const off = [[.02, .3, .06], [.1, 1.6, .7]];

export default {
  jumpReady: { name: 'Get ready', safety: ['batteryGas', 'batteryAcid'], supplies: ['Jumper cables'], steps: [
    { part: 'donorBattery', do: 'Park a car with a good 12-volt battery close by, without the cars touching. Turn both cars and everything electrical off.', tools: ['glasses'], specs: [['This car', 'P, parking brake on']], view: both, fits: ['donorBattery'], motion: fit([0, .3, 0], [0, .8, 3]), was: { donorBattery: [2.85, 0.95, 14.25] } },
  ] },
  openJumpTerminal: { name: 'Open the jump start terminal', safety: ['jumpHighVoltage', 'onlyReceive'], steps: [
    { part: 'fuseBoxCover', do: 'Push in the tab at the front of the fuse box cover and lift the cover off.', tools: [], view: box, motion: pull(...lidOut), removes: ['fuseBoxCover'], was: { fuseBoxCover: [6.13, 7.65, 2.07] } },
    { part: 'jumpTerminalCover', do: 'Release the catch at the inner end of the red cover, then flip the cover open toward the fender.', tools: [], stuck: ['It turns on a hinge and stays on the box.'], view: plate, pose: red(-140), was: { jumpTerminalCover: [6.24, 7.67, 0.99] } },
  ] },
  connectCables: { name: 'Connect the cables in this order', safety: ['clampsApart', 'batteryGas', 'cablesClear', 'jumpHighVoltage'], steps: [
    { part: 'clampTerminal', with: ['cablePlus'], do: '1. Put a red clamp on the metal plate of the jump start terminal.', tools: ['jumperCables'], stuck: ['The clamp must touch only the plate.'], view: plate, fits: ['clampTerminal', 'cablePlus'], motion: fit(...off), was: { clampTerminal: [6.26, 8.3, 1.27] } },
    { part: 'clampPlus', do: '2. Put the other red clamp on the positive (+) terminal of the good battery.', tools: ['jumperCables'], view: post, fits: ['clampPlus'], motion: fit([.05, .15, 0], [.4, 1.2, .6]), was: { clampPlus: [4.04, 2.4, 13.58] } },
    { part: 'clampMinus', with: ['cableMinus'], do: '3. Put a black clamp on the negative (-) terminal of the good battery.', tools: ['jumperCables'], view: post, fits: ['clampMinus', 'cableMinus'], motion: fit([-.05, .15, 0], [-.4, 1.2, .6]), was: { clampMinus: [1.66, 2.4, 13.58] } },
    { part: 'clampEngine', do: '4. Put the last black clamp on the bare metal block at the front right corner of the engine.', tools: ['jumperCables'], stuck: ['If it won’t hold, use another solid, unpainted metal point that doesn’t move, away from the red clamp. Painted body metal makes a poor contact.'], view: lug, fits: ['clampEngine'], motion: fit([0, .15, .1], [0, 1.2, 1]), was: { clampEngine: [-3.14, 8.2, 3.32] } },
  ] },
  startFromCables: { name: 'Charge and start', safety: ['selfStart', 'running', 'fumes'], steps: [
    { part: 'donorBattery', do: 'Start the other car. Hold its engine a little above idle to charge this car’s battery.', specs: [['Time', 'About 5 minutes']], view: both, was: { donorBattery: [2.85, 0.95, 14.25] } },
    { part: 'startButton', do: 'Keep the other engine at that speed. Press the brake pedal and this car’s POWER button, and wait for the READY light.', tools: [], specs: [['Check', 'READY is lit']], stuck: ['If READY doesn’t come on, turn the car off, check that all four clamps grip metal, and charge longer.', 'If it still doesn’t, have the car looked at by a dealer.'], view: button, area: 'cabin', was: { startButton: [1.82, 8.08, -7.27] } },
  ] },
  removeCables: { name: 'Take the cables off in reverse', safety: ['clampsApart', 'selfStart', 'cablesClear'], steps: [
    { part: 'clampEngine', do: 'With READY lit, take the black clamp off the engine first.', tools: [], view: lug, removes: ['clampEngine'], motion: pull([0, .15, .1], [0, 1.2, 1]), was: { clampEngine: [-3.14, 8.2, 3.32] } },
    { part: 'clampMinus', with: ['cableMinus'], do: 'Take the black clamp off the other battery.', tools: [], view: post, removes: ['clampMinus', 'cableMinus'], motion: pull([-.05, .15, 0], [-.4, 1.2, .6]), was: { clampMinus: [1.66, 2.4, 13.58] } },
    { part: 'clampPlus', do: 'Take the red clamp off the other battery. Don’t let it touch any metal.', tools: [], view: post, removes: ['clampPlus'], motion: pull([.05, .15, 0], [.4, 1.2, .6]), was: { clampPlus: [4.04, 2.4, 13.58] } },
    { part: 'clampTerminal', with: ['cablePlus'], do: 'Take the red clamp off the jump start terminal.', tools: [], view: plate, removes: ['clampTerminal', 'cablePlus'], motion: pull(...off), was: { clampTerminal: [6.26, 8.3, 1.27] } },
  ] },
  closeJumpTerminal: { name: 'Close the fuse box', safety: ['selfStart'], steps: [
    { part: 'jumpTerminalCover', do: 'Flip the red cover back over the plate until it catches.', tools: [], view: plate, removes: ['donorBattery'], pose: red(0), was: { jumpTerminalCover: [6.24, 7.67, 0.99] } },
    { part: 'fuseBoxCover', do: 'Hook the fuse box cover onto its two rear tabs, then press the front down until it clicks.', tools: [], view: box, motion: fit(...lidOut), fits: ['fuseBoxCover'], was: { fuseBoxCover: [6.13, 7.65, 2.07] } },
  ] },
  afterJump: { name: 'Charge the battery', steps: [
    { part: 'startButton', do: 'Leave the car on with READY lit, or drive it. That charges the 12-volt battery. Have the battery tested soon.', specs: [['Check', 'Each position of the shifter works']], stuck: ['An old battery will be flat again soon and needs to be replaced.'], view: button, area: 'cabin', was: { startButton: [1.82, 8.08, -7.27] } },
  ] },
};
