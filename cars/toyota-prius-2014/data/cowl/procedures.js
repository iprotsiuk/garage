// The wipers, the cowl, and the engine cover, off and back on. Order of work, counts, and torques: repair manual of the 2014 Prius, "Front Wiper Motor", "Brake Booster", and "Engine Assembly"
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const arms = { from: [6, 17.5, -9], at: [.4, 10.1, -.2] }, cap = { from: [7.4, 13.2, -4.4], at: [5.1, 10.5, -.7] }, nuts = { from: [4.5, 14.5, 7.5], at: [2, 9.7, .3] };
const cowl = { from: [1.6, 17, 12], at: [.3, 9, .2], wide: true }, end = { from: [9, 13.5, 6.5], at: [5.9, 9.4, .4] };
const motor = { from: [1.4, 13.6, 4.6], at: [2, 8.9, -1.2] }, brace = { from: [.8, 13.6, 4.4], at: [.6, 8.8, -2.5] }, cover = { from: [-1, 15, 9.5], at: [-1.2, 8, 2] };
const armParts = ['wiperArmRight', 'wiperArmBases', 'wiperBladeLeft', 'wiperBladeRight'], coverParts = ['cowl'], linkParts = ['wiperMotor', 'wiperMotorBolts', 'wiperCrank', 'wiperCrankNut'];
const out = { cap: [[0, .35, -.35], [.3, 1.2, -1.6]], up: [[0, .25, 0], [0, 1.6, .5]], arm: [[0, .1, 0], [0, 3, -3]], cover: [[0, .25, 0], [0, 2.2, 5]], plug: [[0, .05, -.3], [-.5, .9, -.3]], link: [[0, .4, .2], [0, 2.4, 4.5]], panel: [[0, .3, .2], [0, 2.4, 5]], engine: [[0, .6, -.2], [0, 2.6, 2.5]], nut: [[0, .1, .1], [0, 1.6, .5]] };
const size = ['socket10?', 'extension', 'ratchet'], tight = ['socket10?', 'extension', 'torqueFt'], nine = ['Torque', '9 ft-lb (12 N·m)'];

export default {
  removeWipers: { name: 'Take the windshield wipers off', safety: ['carOff', 'glassEdge'], steps: [
    { part: 'wiperBladeLeft', with: ['wiperBladeRight'], do: 'Check that the wipers lie at the bottom of the windshield. Mark with tape where the tip of each blade rests.', tools: ['tape'], stuck: ['If they stopped higher up, close the hood first. Turn the car on without pressing the brake pedal, run the wipers once, switch them off, and turn the car off. Then open the hood again.'], view: arms, was: { wiperBladeLeft: [0.3, 10.65, -1.21] } },
    { part: 'wiperCaps', do: 'Pry the cap off the nut of the left wiper arm.', tools: ['flatSmall', 'tape'], stuck: ['Wrap the tip of the screwdriver in tape. Three claws hold the cap.'], view: cap, motion: pull(...out.cap), removes: ['wiperCaps'], was: { wiperCaps: [5.2, 10.6, -0.62] } },
    { part: 'wiperNuts', do: 'Take off the nuts: one on the left arm, two on the right.', tools: ['socket14', 'extension', 'ratchet'], specs: [['Quantity', '3']], stuck: ['The two nuts of the right arm sit under the rear edge of the hood.'], view: nuts, motion: pull(...out.nut), removes: ['wiperNuts'], was: { wiperNuts: [2.39, 10.02, 0.19] } },
    { part: 'wiperArmLeft', with: armParts, do: 'Rock each arm where its nut was until it comes loose, then lift that end off. The right arm comes off both pivots at once.', tools: [], stuck: ['Don’t fold an arm up off the glass. The open hood is in its way.', 'If an arm sticks, use a small wiper arm puller. Don’t pry against the glass.'], view: arms, motion: pull(...out.arm), removes: ['wiperArmLeft', ...armParts], was: { wiperArmLeft: [2.41, 10.7, -0.99] } },
  ] },
  removeCowl: { name: 'Take the cowl off', safety: ['carOff', 'highVoltage', 'glassEdge'], steps: [
    { part: 'cowl', do: 'At each end of the cowl cover, unclip the small side piece with a taped screwdriver. Lift it and pull it off.', tools: ['flatSmall', 'tape'], specs: [['Quantity', '2']], view: end, was: { cowl: [0, 10.23, -0.69] } },
    { part: 'cowlCoverClips', do: 'Take out the two clips, one at each end of the cowl cover.', tools: ['trimTool'], specs: [['Quantity', '2']], view: end, motion: pull(...out.up), removes: ['cowlCoverClips'], was: { cowlCoverClips: [0, 8.96, 0.48] } },
    { part: 'cowlTray', with: coverParts, do: 'Free the claws along the front edge of the cover. Then lift the front and pull the cover forward, out from under the windshield.', tools: [], specs: [['Claws', '5']], stuck: ['Work from one end to the other. Old plastic breaks easily.'], view: cowl, motion: pull(...out.cover), removes: ['cowlTray', ...coverParts] },
    { part: 'wiperMotorPlug', do: 'Pull the connector off the wiper motor and free its cable from the two clamps.', tools: [], specs: [['Clamps', '2']], view: motor, motion: pull(...out.plug), removes: ['wiperMotorPlug'], was: { wiperMotorPlug: [1.72, 8.78, -1.78] } },
    { part: 'wiperLinkageBolts', do: 'Take out the bolts of the wiper linkage.', tools: size, specs: [['Quantity', '4']], view: cowl, motion: pull(...out.up), removes: ['wiperLinkageBolts'] },
    { part: 'wiperLinkage', with: linkParts, do: 'Slide the linkage out of its rubber grommet and lift it out together with the motor.', tools: [], view: cowl, motion: pull(...out.link), removes: ['wiperLinkage', ...linkParts] },
    { part: 'cowlBraceBolts', do: 'Take out the bolts of the brace.', tools: size, specs: [['Quantity', '3']], view: brace, motion: pull(...out.up), removes: ['cowlBraceBolts'], was: { cowlBraceBolts: [0.73, 8.82, -2.59] } },
    { part: 'cowlBrace', do: 'Lift the brace out.', tools: [], view: brace, motion: pull(...out.up), removes: ['cowlBrace'], was: { cowlBrace: [0.75, 8.78, -2.58] } },
    { part: 'cowlPanel', do: 'Free the wiring harness from the panel. Then unhook the seal at each end of the panel and fold it out of the way.', tools: [], specs: [['Harness', '2 clamps and a guide']], view: cowl },
    { part: 'cowlPanelBolts', do: 'Take out the bolts of the panel.', tools: [...size, 'flashlight'], specs: [['Quantity', '9']], stuck: ['One of them goes into the bracket of the brake fluid reservoir.'], view: cowl, motion: pull(...out.up), removes: ['cowlPanelBolts'] },
    { part: 'cowlPanel', with: ['cowlPad'], do: 'Lift the panel and work it out toward the front. Don’t catch the brake fluid reservoir or the hoses.', tools: ['gloves'], stuck: ['If it won’t move, look for a bolt or a cable that is still in place. The edges are sharp.'], view: cowl, motion: pull(...out.panel), removes: ['cowlPanel', 'cowlPad'] },
  ] },
  removeEngineCover: { name: 'Take the engine cover off', safety: ['cold', 'highVoltage'], steps: [
    { part: 'engineCover', do: 'Pull the cover straight up, first at the front, then at the rear, until it comes off its three clips.', tools: [], specs: [['Clips', '3']], stuck: ['Don’t pull front and rear up at once, and don’t pull the cover forward. Both can break it.'], view: cover, motion: pull(...out.engine), removes: ['engineCover'], was: { engineCover: [-1.19, 8.02, 2] } },
  ] },
  fitEngineCover: { name: 'Put the engine cover back', safety: ['highVoltage'], steps: [
    { part: 'engineCover', do: 'Set the cover on its three clips and press it down by hand above each one until it snaps in.', tools: [], specs: [['Clips', '3']], stuck: ['Don’t hit the cover. If a clip won’t snap in, it isn’t above its pin.'], view: cover, motion: fit(...out.engine), fits: ['engineCover'], was: { engineCover: [-1.19, 8.02, 2] } },
  ] },
  fitCowl: { name: 'Put the cowl back', safety: ['carOff', 'highVoltage', 'glassEdge'], steps: [
    { part: 'cowlPanel', with: ['cowlPad'], do: 'Check that no tool or rag is left on the engine. Slide the panel back into its place. No cable or hose may be caught under it.', tools: ['flashlight', 'gloves'], view: cowl, motion: fit(...out.panel), fits: ['cowlPanel', 'cowlPad'] },
    { part: 'cowlPanelBolts', do: 'Start all the bolts by hand, then tighten them.', tools: tight, specs: [['Quantity', '9'], nine], view: cowl, motion: fit(...out.up), fits: ['cowlPanelBolts'] },
    { part: 'cowlPanel', do: 'Fold the seals at both ends of the panel back up and hook them in. Clip the wiring harness to the panel.', tools: [], specs: [['Harness', '2 clamps and a guide']], view: cowl },
    { part: 'cowlBrace', do: 'Set the brace in place.', tools: [], view: brace, motion: fit(...out.up), fits: ['cowlBrace'], was: { cowlBrace: [0.75, 8.78, -2.58] } },
    { part: 'cowlBraceBolts', do: 'Start its bolts by hand, then tighten them.', tools: tight, specs: [['Quantity', '3'], nine], view: brace, motion: fit(...out.up), fits: ['cowlBraceBolts'], was: { cowlBraceBolts: [0.73, 8.82, -2.59] } },
    { part: 'wiperLinkage', with: linkParts, do: 'Lower the linkage with the motor into place and push it into its rubber grommet.', tools: [], view: cowl, motion: fit(...out.link), fits: ['wiperLinkage', ...linkParts] },
    { part: 'wiperLinkageBolts', do: 'Start the bolts by hand, then tighten them.', tools: ['socket10?', 'extension', 'torqueIn'], specs: [['Quantity', '4'], ['Torque', '49 in-lb (5.5 N·m)']], view: cowl, motion: fit(...out.up), fits: ['wiperLinkageBolts'] },
    { part: 'wiperMotorPlug', do: 'Push the connector onto the wiper motor until it clicks. Clip its cable into the two clamps.', tools: [], specs: [['Clamps', '2']], view: motor, motion: fit(...out.plug), fits: ['wiperMotorPlug'], was: { wiperMotorPlug: [1.72, 8.78, -1.78] } },
    { part: 'cowlTray', with: coverParts, do: 'Slide the rear edge of the cover in under the windshield. Lower the front and press in the claws along it.', tools: [], specs: [['Claws', '5']], view: cowl, motion: fit(...out.cover), fits: ['cowlTray', ...coverParts] },
    { part: 'cowlCoverClips', do: 'Push in the two clips.', tools: [], specs: [['Quantity', '2']], view: end, motion: fit(...out.up), fits: ['cowlCoverClips'], was: { cowlCoverClips: [0, 8.96, 0.48] } },
    { part: 'cowl', do: 'Clip the small side piece onto each end of the cowl cover, its rear end first.', tools: [], specs: [['Quantity', '2']], view: end, was: { cowl: [0, 10.23, -0.69] } },
  ] },
  fitWipers: { name: 'Put the windshield wipers back', safety: ['glassEdge'], steps: [
    { part: 'cowlTray', do: 'Turn the car on without pressing the brake pedal. Run the wipers once, switch them off, and turn the car off. The pivots are now in their park position.', tools: [], specs: [['Check', 'READY stays off']], stuck: ['Keep your hands away from the pivots while they turn.'], view: nuts, was: { cowlTray: [0, 9.6, -1.11] } },
    { part: 'cowlTray', do: 'Clean the teeth of the three pivots and of the arms.', tools: ['wireBrush'], view: nuts, was: { cowlTray: [0, 9.6, -1.11] } },
    { part: 'wiperArmLeft', with: armParts, do: 'Set the right arm on its two pivots, then the left arm on its own, with the blades at your tape marks.', tools: [], stuck: ['Slide each arm in from the glass, without folding it up. The open hood is in its way.'], view: arms, motion: fit(...out.arm), fits: ['wiperArmLeft', ...armParts], was: { wiperArmLeft: [2.41, 10.7, -0.99] } },
    { part: 'wiperNuts', do: 'Hold each arm with one hand while you tighten its nuts.', tools: ['socket14', 'extension', 'torqueFt'], specs: [['Quantity', '3'], ['Torque', '17 ft-lb (23 N·m)']], view: nuts, motion: fit(...out.nut), fits: ['wiperNuts'], was: { wiperNuts: [2.39, 10.02, 0.19] } },
    { part: 'wiperCaps', do: 'Press the cap onto the nut of the left arm. Take the tape off the glass.', tools: [], view: cap, motion: fit(...out.cap), fits: ['wiperCaps'], was: { wiperCaps: [5.2, 10.6, -0.62] } },
  ] },
  tryFittedWipers: { name: 'Test the wipers', steps: [
    { part: 'windshield', do: 'With the hood closed, turn the car on without pressing the brake pedal. Spray washer fluid, let the wipers run, and turn the car off.', tools: [], specs: [['Check', 'They touch neither the hood, the sides, nor each other']], stuck: ['If one hits something, open the hood, take its arm off, and set it a tooth lower.'], view: { from: [7, 20, 13], at: [.6, 11.4, -1.1] }, area: 'car', was: { windshield: [0, 12.02, -4.97] } },
  ] },
};
