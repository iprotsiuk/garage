// Glove box: service manual. Filter: guides for this generation. Foam and spray: car-src/toyota-prius-2014/README.md, "Where the values come from".
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const box = { from: [-3.6, 9.2, -12.4], at: [-3.9, 7.1, -6.8] }, peg = { from: [-4.3, 8.6, -10.2], at: [-6.0, 6.9, -6.8] }, slot = { from: [-3.6, 7.9, -10.6], at: [-3.95, 7.3, -6.2] };
const foot = { from: [-4.0, 8.0, -11.6], at: [-3.5, 4.6, -5.2] }, panel = { from: [-5.2, 6.6, -10.4], at: [-1.5, 4.0, -5.6] }, hose = { from: [-3.5, 6.9, -10.0], at: [-3.0, 4.0, -5.2] }, end = { from: [-3.2, 5.9, -9.6], at: [-3.4, 3.4, -6.0] }, floor = { from: [-3.4, 8.2, -11.8], at: [-3.6, 3.2, -6.4] };
const intake = { from: [-9.5, 15.5, 7.5], at: [-4.0, 9.6, .3] }, power = { from: [.2, 9.2, -10.6], at: [1.75, 8.1, -7.3] }, side = { from: [30, 16, 8], at: [0, 7, -9] }, seat = { from: [.2, 11.6, -14.6], at: [0, 8.2, -7.4] };
// the lower glove box turns around its two rods, and the damper follows its peg
const boxAt = deg => ({ parts: ['gloveBox'], pivot: [0, 6.36, -6.2], axis: [1, 0, 0], deg: -deg }), damperAt = (...move) => ({ parts: ['gloveBoxDamper'], move });
const HALF = 28, OPEN = 55, followed = [0, -.32, -.22], off = [-.16, -.1, 0];
const boxOut = [[0, 0, -.4], [0, -.4, -3.4]], coverOut = [[0, 0, -.3], [-.5, -.3, -2.6]], filterOut = [[0, 0, -.5], [0, 0, -3]], underOut = [[0, -.3, -.1], [0, -.7, -2.6]], sideOut = [[-.3, 0, 0], [-1.2, .2, -1.6]], rugOut = [[0, .3, -.3], [-.6, 1.2, -2.6]];
const spray = done => ({ part: 'sprayCan', do: 'Spray into the intake in one even go.', tools: ['gloves', 'glasses'], specs: [['Spray', done, 'check']], view: intake, area: 'bay', was: { sprayCan: [-4.21, 10.66, 1.22] } });
const flow = where => ({ part: 'centerPanel', do: `Open a front door, set the air flow to ${where}, and close the door again.`, tools: [], specs: [['Air flow', where[0].toUpperCase() + where.slice(1), 'check']], stuck: ['Reach in only for a moment, and don’t breathe the spray.'], view: seat, was: { centerPanel: [0.39, 7.99, -8.4] } });

export default {
  removeGloveBox: { name: 'Take the lower glove box out', safety: ['carOff'], steps: [
    { part: 'gloveBox', with: ['gloveBoxDamper'], do: 'Turn the car off. Open the lower glove box and empty it.', tools: [], view: box, pose: [boxAt(HALF), damperAt(...followed)], was: { gloveBox: [-4.35, 7.07, -6.8] } },
    { part: 'gloveBoxDamper', do: 'Slide the damper off its peg on the right side of the box.', tools: ['trimTool'], stuck: ['If it sits tight, push its end off with the trim tool.'], view: peg, pose: damperAt(...off), was: { gloveBoxDamper: [-6.1, 7.46, -6.21] } },
    { part: 'gloveBox', do: 'Press both side walls in until the two stoppers slip past the dash. Let the box swing down.', tools: [], specs: [['Open', 'About 55°']], stuck: ['Free one side first, then the other.'], view: box, pose: boxAt(OPEN), was: { gloveBox: [-4.35, 7.07, -6.8] } },
    { part: 'gloveBox', do: 'Pull the box straight toward you, level, until its hinges let go.', tools: [], stuck: ['Don’t pull it upward. That bends the hinges.'], view: box, motion: pull(...boxOut), removes: ['gloveBox'], was: { gloveBox: [-4.35, 7.07, -6.8] } },
  ] },
  removeCabinFilter: { name: 'Take the old filter out', steps: [
    { part: 'cabinFilterCover', do: 'Press the tab on the right end of the white cover, swing that end toward you, and unhook the left end.', tools: [], view: slot, motion: pull(...coverOut), removes: ['cabinFilterCover'], was: { cabinFilterCover: [-3.94, 7.47, -6.26] } },
    { part: 'cabinFilter', do: 'Slide the old filter straight out.', tools: [], stuck: ['Keep it level, so that leaves and dust stay on it.'], view: slot, motion: pull(...filterOut), removes: ['cabinFilter'], was: { cabinFilter: [-3.92, 7.47, -5.22] } },
  ] },
  fitCabinFilter: { name: 'Fit the new filter', supplies: ['Cabin air filter'], steps: [
    { part: 'blowerHousing', do: 'Look into the slot and take out leaves and dirt.', tools: ['flashlight', 'rags'], stuck: ['Let nothing fall into the blower below.'], view: slot, was: { blowerHousing: [-3.31, 6.53, -5.11] } },
    { part: 'cabinFilter', do: 'Slide the new filter in with its UP arrows pointing up.', tools: [], specs: [['Arrow marked UP', 'Points up'], ['Arrow marked AIR FLOW', 'Points down']], view: slot, motion: fit(...filterOut), fits: ['cabinFilter'], was: { cabinFilter: [-3.92, 7.47, -5.22] } },
    { part: 'cabinFilterCover', do: 'Hook the left end of the cover in, then press the right end until it clicks.', tools: [], view: slot, motion: fit(...coverOut), fits: ['cabinFilterCover'], was: { cabinFilterCover: [-3.94, 7.47, -6.26] } },
  ] },
  fitGloveBox: { name: 'Fit the lower glove box', steps: [
    { part: 'gloveBox', do: 'Hold the box open and level, and push its hinges onto the two rods until they snap in.', tools: [], specs: [['Open', 'About 55°']], view: box, motion: fit(...boxOut), fits: ['gloveBox'], pose: boxAt(OPEN), was: { gloveBox: [-4.35, 7.07, -6.8] } },
    { part: 'gloveBox', do: 'Swing the box up. Press its side walls in so that both stoppers go back behind the dash.', tools: [], view: box, pose: boxAt(HALF), was: { gloveBox: [-4.35, 7.07, -6.8] } },
    { part: 'gloveBoxDamper', do: 'Push the damper back onto its peg.', tools: [], stuck: ['If it doesn’t reach, open or close the box a little.'], view: peg, pose: damperAt(...followed), was: { gloveBoxDamper: [-6.1, 7.46, -6.21] } },
    { part: 'gloveBox', with: ['gloveBoxDamper'], do: 'Close the box, then open it once. It has to sink slowly and stop by itself.', tools: [], view: box, pose: [boxAt(0), damperAt(0, 0, 0)], was: { gloveBox: [-4.35, 7.07, -6.8] } },
  ] },
  openFootwell: { name: 'Get to the drain hose', safety: ['carOff'], steps: [
    { part: 'dashUnderCover', do: 'Turn the car off and take the floor mat out. Pull the cover under the dash down, and unplug anything that is on it.', tools: ['trimTool', 'flashlight'], specs: [['Claws', '3']], view: foot, motion: pull(...underOut), removes: ['dashUnderCover'], was: { dashUnderCover: [-4.33, 5.88, -5.25] } },
    { part: 'consoleSidePanel', do: 'Pull the front panel at the side of the console toward you. It is only clipped in.', tools: ['trimTool'], stuck: ['Start at the upright seam, and ease the clips out one by one.'], view: panel, motion: pull(...sideOut), removes: ['consoleSidePanel'], was: { consoleSidePanel: [-1.36, 4.01, -5.68] } },
    { part: 'carpetCorner', do: 'Pull the carpet back from the front. It is held by hook-and-loop strips.', tools: [], stuck: ['Pull it off the strips slowly, close to them.'], view: foot, motion: pull(...rugOut), removes: ['carpetCorner'], was: { carpetCorner: [-3.46, 3.85, -5.4] } },
  ] },
  foamEvaporator: { name: 'Clean the evaporator with foam', safety: ['sprayFire', 'sprayBreath', 'dryPlugs'], supplies: ['Toyota A/C refresher kit 00289-ACRKT, two cans and a cone'], steps: [
    { part: 'towels', do: 'Open the doors. Lay old towels over the floor below the hose.', tools: ['oldTowels'], view: floor, fits: ['towels'], motion: fit([0, .3, 0], [0, 1.5, -1]), was: { towels: [-3.38, 2.69, -6.63] } },
    { part: 'drainHoseOut', do: 'Pull the end of the drain hose out of the floor.', tools: [], stuck: ['Twist it to loosen it. Pull at its end, not at the white case.'], view: hose, removes: ['drainHose'], fits: ['drainHoseOut'], motion: fit([0, 0, .2], [0, -.1, .5]), was: { drainHoseOut: [-2.69, 4.05, -5.2] } },
    { part: 'foamCone', with: ['foamCan'], do: 'Put the tube on can 1, and push the cone firmly into the hose. It has to hold the pressure.', tools: ['gloves', 'glasses'], view: end, fits: ['foamCone', 'foamCan'], motion: fit([0, -.12, -.3], [0, -.3, -1.6]), was: { foamCone: [-3.86, 4.05, -6.66] } },
    { part: 'foamCan', do: 'Shake the can well and spray half of it into the hose. Hold the cone in place.', tools: ['gloves', 'glasses'], specs: [['Amount', 'Half the can']], stuck: ['If the cone slips out, stop, wipe up, and push it in harder.'], view: floor, was: { foamCan: [-4.45, 3.75, -7.5] } },
    { part: 'foamCone', do: 'Leave the cone in. The foam works inside, and nothing drains yet.', specs: [['Wait', 'About 10 minutes']], view: end, was: { foamCone: [-3.86, 4.05, -6.66] } },
    { part: 'catchPan', do: 'Set a shallow pan under the end of the hose. A bottle works too.', tools: ['shallowPan'], view: floor, fits: ['catchPan'], motion: fit([0, 0, -.3], [0, 0, -2]), was: { catchPan: [-3.38, 2.91, -6.2] } },
    { part: 'foamCone', with: ['foamCan'], do: 'Pull the cone out, and hold the end of the hose low over the pan.', tools: ['gloves', 'glasses'], stuck: ['The hose is under pressure. Point it into the pan before you pull.'], view: end, removes: ['foamCone', 'foamCan'], motion: pull([0, -.05, -.3], [-.3, .3, -1.8]), was: { foamCone: [-3.86, 4.05, -6.66] } },
    { part: 'drainHoseOut', do: 'Let it drain until it stops dripping.', specs: [['Drain', 'Into the pan, never onto the ground']], stuck: ['If nothing comes out, squeeze the hose along its length to loosen a clog.'], view: floor, was: { drainHoseOut: [-2.69, 4.05, -5.2] } },
    { part: 'foamCone', with: ['foamCan'], do: 'Push the cone firmly back into the hose.', tools: ['gloves', 'glasses'], view: end, fits: ['foamCone', 'foamCan'], motion: fit([0, -.12, -.3], [0, -.3, -1.6]), was: { foamCone: [-3.86, 4.05, -6.66] } },
    { part: 'foamCan', do: 'Shake the can again and spray the rest into the hose.', tools: ['gloves', 'glasses'], specs: [['Amount', 'Until it is empty']], view: floor, was: { foamCan: [-4.45, 3.75, -7.5] } },
    { part: 'foamCone', do: 'Leave the cone in and let the foam work once more.', specs: [['Wait', 'About 10 minutes']], view: end, was: { foamCone: [-3.86, 4.05, -6.66] } },
    { part: 'foamCone', with: ['foamCan'], do: 'Pull the cone out again, and hold the end of the hose low over the pan.', tools: ['gloves', 'glasses'], stuck: ['The hose is under pressure. Point it into the pan before you pull.'], view: end, removes: ['foamCone', 'foamCan'], motion: pull([0, -.05, -.3], [-.3, .3, -1.8]), was: { foamCone: [-3.86, 4.05, -6.66] } },
    { part: 'drainHoseOut', do: 'Let it drain again until it stops dripping.', specs: [['Drain', 'Into the pan, never onto the ground']], stuck: ['If nothing comes out, squeeze the hose along its length to loosen a clog.'], view: floor, was: { drainHoseOut: [-2.69, 4.05, -5.2] } },
    { part: 'catchPan', do: 'Take the pan away. Get rid of the liquid as the can’s label says.', tools: ['gloves'], view: floor, removes: ['catchPan'], motion: pull([0, .1, -.3], [0, .4, -2.4]), was: { catchPan: [-3.38, 2.91, -6.2] } },
    { part: 'drainHose', do: 'Push the end of the hose back into the floor as far as it goes.', tools: [], specs: [['Check', 'Firmly in, with no kink']], stuck: ['A loose hose lets the water run into the carpet.'], view: hose, removes: ['drainHoseOut'], fits: ['drainHose'], motion: fit([0, .25, -.2], [0, .7, -.8]), was: { drainHose: [-2.77, 3.58, -4.74] } },
    { part: 'towels', do: 'Wipe everything dry and take the towels out.', tools: ['rags'], view: floor, removes: ['towels'], motion: pull([0, .2, 0], [0, 1.2, -1.6]), was: { towels: [-3.38, 2.69, -6.63] } },
  ] },
  closeFootwell: { name: 'Close the footwell', steps: [
    { part: 'floorFoam', do: 'Leave the carpet open until the floor is dry. Look for drops below the case.', tools: ['flashlight'], specs: [['Wait', '30 minutes', 'check']], view: hose, was: { floorFoam: [-3.78, 2.67, -5.55] } },
    { part: 'carpetCorner', do: 'Lay the carpet back over the hose and press it onto its strips.', tools: [], view: foot, motion: fit(...rugOut), fits: ['carpetCorner'], was: { carpetCorner: [-3.46, 3.85, -5.4] } },
    { part: 'consoleSidePanel', do: 'Press the side panel of the console on until all its clips snap in.', tools: [], view: panel, motion: fit(...sideOut), fits: ['consoleSidePanel'], was: { consoleSidePanel: [-1.36, 4.01, -5.68] } },
    { part: 'dashUnderCover', do: 'Plug in what you unplugged, then press the cover back up under the dash.', tools: [], specs: [['Claws', '3']], view: foot, motion: fit(...underOut), fits: ['dashUnderCover'], was: { dashUnderCover: [-4.33, 5.88, -5.25] } },
    { part: 'carpetCorner', do: 'Put the floor mat back.', tools: [], view: foot, was: { carpetCorner: [-3.46, 3.85, -5.4] } },
  ] },
  sprayIntake: { name: 'Spray the air intake', safety: ['sprayFire', 'sprayBreath', 'selfStart', 'fumes'], steps: [
    { part: 'cabinFilterCover', do: 'Leave the filter out, but put its cover back on.', tools: [], stuck: ['Without the cover the spray blows straight into the car.'], view: slot, motion: fit(...coverOut), fits: ['cabinFilterCover'], was: { cabinFilterCover: [-3.94, 7.47, -6.26] } },
    { part: 'startButton', do: 'Press the power button twice without touching the brake. The car is on, but READY stays dark.', specs: [['READY light', 'Off', 'check']], stuck: ['If the fan won’t run like this, press the brake and the button. Then the engine can start by itself.'], view: power, was: { startButton: [1.82, 8.08, -7.27] } },
    { part: 'centerPanel', do: 'Set the fan to high, the air to outside, and the air flow to face. Turn A/C off and set the coldest temperature.', specs: [['Fan', 'High'], ['Air', 'Outside, not recirculated', 'check'], ['Air flow', 'Face', 'check'], ['A/C', 'Off'], ['Temperature', 'Coldest']], view: seat, was: { centerPanel: [0.39, 7.99, -8.4] } },
    { part: 'frontDoors', with: ['frontDoorGlass'], do: 'Get people and pets out of the car, and close all windows and doors.', specs: [['Windows', 'Closed']], view: side, area: 'car', was: { frontDoors: [0, 6.55, -9.97] } },
    { part: 'cowlTray', do: 'Find the air intake: the grille at the rear edge of the engine bay, on the passenger’s side.', tools: ['flashlight'], view: intake, area: 'bay', was: { cowlTray: [-0.03, 9.39, -1.11] } },
    { ...spray('A third of the can'), fits: ['sprayCan'], motion: fit([0, .15, .15], [0, 1, 1]) },
    flow('floor'),
    spray('A third of the can'),
    flow('defrost'),
    { ...spray('Until it is empty'), removes: ['sprayCan'], motion: pull([0, .15, .15], [0, 1, 1]) },
  ] },
  airOut: { name: 'Air the car out', safety: ['sprayBreath', 'fumes'], steps: [
    { part: 'frontDoorGlass', do: 'Open all windows. Let the fan run on high.', specs: [['Time', '6 minutes', 'check']], view: side, area: 'car', was: { frontDoorGlass: [0, 11.74, -10.98] } },
    { part: 'centerPanel', do: 'While it runs, switch the air flow between face, floor, and defrost.', specs: [['Each', '2 minutes', 'check']], view: seat, was: { centerPanel: [0.39, 7.99, -8.4] } },
    { part: 'startButton', do: 'Turn the car off.', specs: [['Display', 'Dark']], stuck: ['If it still smells strongly, leave the windows open longer.'], view: power, was: { startButton: [1.82, 8.08, -7.27] } },
    { part: 'cabinFilterCover', do: 'Take the cover of the filter slot off again.', tools: [], view: slot, motion: pull(...coverOut), removes: ['cabinFilterCover'], was: { cabinFilterCover: [-3.94, 7.47, -6.26] } },
  ] },
};
