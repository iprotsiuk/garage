// Service manual of the 2014 Prius Two: "Front wiper rubber" and "Rear wiper rubber", Replacement. How an arm lifts is not in it, see car-src/toyota-prius-2014/README.md
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const leftArm = ['wiperArmLeft', 'wiperBladeLeft'], rightArm = ['wiperArmRight', 'wiperBladeRight'], rearArm = ['rearWiper', 'rearWiperBlade'];
// each arm folds up at its hinge
const left = deg => ({ parts: leftArm, pivot: [4.55, 10.62, -.83], axis: [.09, 0, -1], deg }), right = deg => ({ parts: rightArm, pivot: [.22, 10.44, .11], axis: [.264, 0, -.965], deg }), rear = deg => ({ parts: rearArm, pivot: [2.72, 12.5, -32.3], axis: [-.93, 0, .37], deg });
const glass = { from: [7, 20, 13], at: [.6, 11.4, -1.1] }, leftUp = { from: [9, 19, 13], at: [3, 13.8, -1] }, rightUp = { from: [-9, 19, 13], at: [-1.6, 13, -.4] };
const leftOut = [[.17, -.36, .02], [1.2, -2, 1.4]], rightOut = [[.12, -.38, .03], [1, -2, 1.6]], rearOut = [[.05, -.4, 0], [.9, .1, 1.8]];
const back = { from: [13, 20, -42], at: [3.6, 13, -30] }, backUp = { from: [13, 20, -43], at: [3.5, 14.8, -30.6] }, unclip = deg => ({ kind: 'swing', pivot: [3.6, 15.9, -30.4], axis: [-.93, 0, .37], deg });
const fallback = [['If it touches the closed hood', 'Stop the wipers halfway up first', 'check']], halfway = 'To stop them halfway, lower the arm, turn the car on, start the wipers, and turn the car off when they are halfway up.';

export default {
  swapLeftBlade: { name: 'Driver’s side blade', safety: ['hoodShut', 'wipersOff', 'wiperSnap'], supplies: ['Windshield wiper blade, left'], steps: [
    { part: 'windshield', do: 'Close the hood, and turn the wipers and the car off. Lay a folded towel on the windshield below the arms.', tools: ['towel'], view: glass, was: { windshield: [0, 12.02, -4.97] } },
    { part: 'wiperArmLeft', with: ['wiperBladeLeft'], do: 'Hold the driver’s side arm, not the blade, and lift it off the glass until it stays up.', tools: [], specs: fallback, stuck: [halfway], view: leftUp, pose: left(65), was: { wiperArmLeft: [2.41, 10.7, -0.99] } },
    { part: 'wiperBladeLeft', do: 'Flip open the small holder in the middle of the blade.', tools: ['flatSmall'], stuck: ['If it is stiff, lift its tab with the screwdriver.'], view: leftUp, was: { wiperBladeLeft: [0.3, 10.65, -1.21] } },
    { part: 'wiperBladeLeft', do: 'Slide the blade down along the arm, out of the hook, and take it off.', tools: [], view: leftUp, motion: pull(...leftOut), removes: ['wiperBladeLeft'], was: { wiperBladeLeft: [0.3, 10.65, -1.21] } },
    { part: 'wiperBladeLeft', do: 'Slide the new blade up into the hook until it clicks. Close the holder.', tools: [], specs: [['Length', '26 in']], stuck: ['Hold the new blade next to the old one first. Both have to be the same length.'], view: leftUp, motion: fit(...leftOut), fits: ['wiperBladeLeft'], was: { wiperBladeLeft: [0.3, 10.65, -1.21] } },
    { part: 'wiperArmLeft', with: ['wiperBladeLeft'], do: 'Tug on the blade once, then lower the arm gently onto the glass.', tools: [], view: leftUp, pose: left(0), was: { wiperArmLeft: [2.41, 10.7, -0.99] } },
  ] },
  swapRightBlade: { name: 'Passenger’s side blade', safety: ['hoodShut', 'wipersOff', 'wiperSnap'], supplies: ['Windshield wiper blade, right'], steps: [
    { part: 'wiperArmRight', with: ['wiperBladeRight'], do: 'Lift the long arm on the passenger’s side off the glass until it stays up. The short arms and the plate that joins them stay down.', tools: [], specs: fallback, stuck: [halfway], view: rightUp, pose: right(65), was: { wiperArmRight: [-1.84, 10.54, -0.42] } },
    { part: 'wiperBladeRight', do: 'Flip open the small holder in the middle of the blade.', tools: ['flatSmall'], stuck: ['If it is stiff, lift its tab with the screwdriver.'], view: rightUp, was: { wiperBladeRight: [-3.85, 10.55, -1.03] } },
    { part: 'wiperBladeRight', do: 'Slide the blade down along the arm, out of the hook, and take it off.', tools: [], view: rightUp, motion: pull(...rightOut), removes: ['wiperBladeRight'], was: { wiperBladeRight: [-3.85, 10.55, -1.03] } },
    { part: 'wiperBladeRight', do: 'Slide the new blade up into the hook until it clicks. Close the holder.', tools: [], specs: [['Length', '19 in']], stuck: ['Hold the new blade next to the old one first. Both have to be the same length.'], view: rightUp, motion: fit(...rightOut), fits: ['wiperBladeRight'], was: { wiperBladeRight: [-3.85, 10.55, -1.03] } },
    { part: 'wiperArmRight', with: ['wiperBladeRight'], do: 'Tug on the blade once, then lower the arm gently onto the glass.', tools: [], view: rightUp, pose: right(0), was: { wiperArmRight: [-1.84, 10.54, -0.42] } },
  ] },
  tryWipers: { name: 'Test the wipers', steps: [
    { part: 'windshield', do: 'Take the towel away. Turn the car on, spray washer fluid, and let the wipers run.', tools: [], specs: [['Check', 'No streaks, and the blades touch neither the hood nor each other']], stuck: ['Never run new blades on dry glass.'], view: glass, was: { windshield: [0, 12.02, -4.97] } },
  ] },
  swapRearBlade: { name: 'Rear wiper blade', safety: ['wiperSnap'], supplies: ['Rear wiper blade'], steps: [
    { part: 'rearWiper', do: 'Turn the car off. Open the small cover at the foot of the arm. It swings on a hinge.', tools: [], specs: [['Why', 'With it closed, the arm won’t lift far enough', 'check']], view: back, was: { rearWiper: [3.59, 12.92, -29.96] } },
    { part: 'rearWiper', with: ['rearWiperBlade'], do: 'Lift the arm off the glass.', tools: [], view: backUp, pose: rear(50), was: { rearWiper: [3.59, 12.92, -29.96] } },
    { part: 'rearWiperBlade', do: 'Hold the arm. Tilt the blade away from it until the claw lets go with a click.', tools: [], stuck: ['Don’t force it past the click, or the claw breaks.'], view: backUp, motion: unclip(-35), was: { rearWiperBlade: [4.38, 13.1, -28.73] } },
    { part: 'rearWiperBlade', do: 'Pull the blade straight off the arm.', tools: [], view: backUp, motion: pull(...rearOut), removes: ['rearWiperBlade'], was: { rearWiperBlade: [4.38, 13.1, -28.73] } },
    { part: 'rearWiperBlade', do: 'Push the new blade straight onto the arm, then tilt it back until the claw clicks.', tools: [], specs: [['Length', '16 in']], view: backUp, motion: fit(...rearOut), fits: ['rearWiperBlade'], was: { rearWiperBlade: [4.38, 13.1, -28.73] } },
    { part: 'rearWiper', with: ['rearWiperBlade'], do: 'Lower the arm gently onto the glass and close the cover at its foot.', tools: [], view: back, pose: rear(0), was: { rearWiper: [3.59, 12.92, -29.96] } },
    { part: 'hatchGlass', do: 'Turn the car on, spray washer fluid on the rear window, and let the wiper run.', tools: [], specs: [['Check', 'No streaks']], view: back, was: { hatchGlass: [0, 12.84, -29.35] } },
  ] },
};
