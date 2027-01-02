// The liftgate as other jobs need it: open at the start, closed at the end. Opening it without power: owner's manual, "If the back door opener is inoperative"
const view = { from: [15, 16, -52], at: [0, 9.5, -31] };
// what swings up. The struts, the wires, and the washer hose follow by themselves
const parts = ['tailgate', 'hatchGlass', 'hatchLowGlass', 'spoiler', 'highBrakeLight', 'rearBadge', 'rearLetters', 'plateRecess', 'plateLights', 'plateBulbs', 'plateBulbCovers', 'liftgateTrim', 'liftgateButton', 'liftgateStriker', 'liftgateStrikerBolts', 'rearWiper', 'rearWiperBlade', 'rearWiperNut', 'rearWiperGrommet', 'rearWiperMotor', 'rearWiperMotorBolts', 'liftgateHingeLeaves', 'liftgateStrutStuds', 'liftgateGuides'];
const gateAt = deg => ({ parts, pivot: [0, 13.88, -25.2], axis: [1, 0, 0], deg });

export default {
  openLiftgate: { name: 'Open the liftgate', steps: [
    { part: 'tailgate', do: 'Press the liftgate opener and lift the liftgate all the way up.', tools: [], stuck: ['If the 12-volt battery is flat, the opener does nothing. Fold a rear seat back down, reach into the cargo area, turn the two locks of the large floor board, and lift the board.', 'Pull off the small cover at the rear edge of the storage bin. Move the lever of the liftgate latch behind it, and push the liftgate open.'], view, pose: gateAt(54), was: { tailgate: [0, 10.44, -29.9] } },
  ] },
  closeLiftgate: { name: 'Close the liftgate', steps: [
    { part: 'tailgate', do: 'Lower the liftgate and press it shut.', tools: [], view, pose: gateAt(0), was: { tailgate: [0, 10.44, -29.9] } },
  ] },
};
