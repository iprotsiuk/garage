// The large cover under the engine, off and back on. The parts, and the steps that raise the car: data/oil-change
const all = { from: [3.5, -9, -6.5], at: [0, 1.8, 2.8] }, nose = { from: [.5, -7, 10], at: [0, 1.7, 6], wide: true };
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const clipOut = [[0, -.25, 0], [0, -1.6, 0]], coverOut = [[0, -.1, -.6], [0, -1.2, -5]];
const tilt = down => ({ parts: ['underCover', 'oilAccessCover'], pivot: [0, 1.72, 7.5], axis: [1, 0, 0], deg: down ? -12 : 0 });

export default {
  removeUnderCover: { name: 'Take the under cover off', safety: ['onlyStands', 'cold', 'highVoltage'], steps: [
    { part: 'underCoverClips', with: ['oilAccessClips'], do: 'Take out the clips. Start at the rear and work toward the front.', tools: ['trimTool', 'flashlight'], specs: [['Quantity', '13, with the 3 of the access cover']], stuck: ['Pull the middle of a clip out first, then the clip.', 'The two clips of the small cover behind this one stay in.'], view: all, motion: pull(...clipOut), removes: ['underCoverClips', 'oilAccessClips'], was: { underCoverClips: [0, 1.81, 2.92] } },
    { part: 'underCoverBolts', do: 'Hold the cover up with one hand and take out the bolts at its front.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '6']], view: nose, motion: pull(...clipOut), removes: ['underCoverBolts'], was: { underCoverBolts: [-0.05, 1.7, 6.2] } },
    { part: 'underCover', with: ['oilAccessCover'], do: 'Lower the rear of the cover. Its front edge still lies on the front spoiler cover.', tools: [], view: all, pose: tilt(true), was: { underCover: [0, 1.71, 3.18] } },
    { part: 'underCover', with: ['oilAccessCover'], do: 'Pull the cover back and out.', tools: [], stuck: ['If its front edge stays caught, take the front spoiler cover off too. Six screws and a clip hold that one to the bumper.'], view: all, motion: pull(...coverOut), removes: ['underCover', 'oilAccessCover'], was: { underCover: [0, 1.71, 3.18] } },
  ] },
  fitUnderCover: { name: 'Put the under cover back', safety: ['onlyStands', 'cold', 'highVoltage'], steps: [
    { part: 'underCover', with: ['oilAccessCover'], do: 'Check that no tool or rag is left above. Slide the front edge of the cover in above the front spoiler cover.', tools: [], view: all, pose: tilt(true), motion: fit(...coverOut), fits: ['underCover', 'oilAccessCover'], was: { underCover: [0, 1.71, 3.18] } },
    { part: 'underCover', with: ['oilAccessCover'], do: 'Swing the rear up until the cover lies flat, and hold it there.', tools: [], view: all, pose: tilt(false), was: { underCover: [0, 1.71, 3.18] } },
    { part: 'underCoverBolts', do: 'Start all the bolts by hand, then tighten them.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '6'], ['Torque', 'No value given. Snug, by hand']], view: nose, motion: fit(...clipOut), fits: ['underCoverBolts'], was: { underCoverBolts: [-0.05, 1.7, 6.2] } },
    { part: 'underCoverClips', with: ['oilAccessClips'], do: 'Push in the clips, then press their middles in.', tools: [], specs: [['Quantity', '13, with the 3 of the access cover'], ['Check', 'No edge hangs down']], stuck: ['Replace a clip that no longer holds.'], view: all, motion: fit(...clipOut), fits: ['underCoverClips', 'oilAccessClips'], was: { underCoverClips: [0, 1.81, 2.92] } },
  ] },
};
