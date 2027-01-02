// Reusable blocks of steps: id: { name, safety: ['id'], supplies: ['...'], steps: [{ part, do, tools, specs, stuck, view, motion, removes, fits }] }. Example: cars/mx5-mazdaspeed-2005/data/battery/procedures.js
import brakes from './brakes/procedures.js';
import battery from './battery/procedures.js';
import cabinAir from './cabin-air/procedures.js';
import cowl from './cowl/procedures.js';
import egrIntake from './egr-intake/procedures.js';
import jumpStart from './jump-start/procedures.js';
import liftgate from './liftgate/procedures.js';
import oilChange from './oil-change/procedures.js';
import sparkPlugs from './spark-plugs/procedures.js';
import underCover from './under-cover/procedures.js';
import lightBulbs from './light-bulbs/procedures.js';
import wiperBlades from './wiper-blades/procedures.js';

const hoodView = { from: [20, 19, 25], at: [0, 8.5, 2] }, box = { from: [1.6, 13.5, 10.5], at: [-.1, 7.5, 4.4] }, plug = { from: [-2.6, 11.4, 6.6], at: [-1.1, 7.9, 3.6] }, inside = { from: [.6, 14, 8.5], at: [.1, 7.3, 4.5] };
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] }), hoodAt = deg => ({ parts: ['hood', 'hoodHook', 'hoodRod'], pivot: [0, 10.1, -1.2], axis: [1, 0, 0], deg });
const capParts = ['airFlowMeter'], capOut = [[.36, .1, .04], [.5, 2.8, 1.2]];
const hoodUp = [{ part: 'hood', do: 'Pull the hood release lever inside the car, lift the hood, and set its support rod.', tools: [], view: hoodView, pose: hoodAt(-52), was: { hood: [0, 8.87, 3.29] } }];
const hoodDown = [{ part: 'hood', do: 'Check that no tool or rag is left in the engine bay. Put the support rod back and close the hood.', tools: [], view: hoodView, pose: hoodAt(0), was: { hood: [0, 8.87, 3.29] } }];

// the cap of the air cleaner, off and on. The same steps with a new filter, or with the one that was in
const capOff = [
  { part: 'airFlowPlug', do: 'Press the tab and pull the connector off the air flow meter.', tools: [], stuck: ['Pull on the plug, not on the wires.'], view: plug, motion: pull([0, .1, -.06], [-.1, .9, .3]), removes: ['airFlowPlug'], was: { airFlowPlug: [-0.92, 8.55, 3.71] } },
  { part: 'airHoseClampScrew', do: 'Loosen the clamp of the air hose at the cap. It stays on the hose.', tools: ['phillips'], view: plug, motion: { kind: 'turn', deg: 360 }, was: { airHoseClampScrew: [-1.18, 7.94, 4.33] } },
  { part: 'airCleanerClips', do: 'Open the two clips at the front of the cap.', tools: [], specs: [['Quantity', '2']], stuck: ['If a clip is stiff, lift it with a flat-blade screwdriver.'], view: box, motion: pull([0, .2, 0], [0, 1.0, .3]), removes: ['airCleanerClips'], was: { airCleanerClips: [0.1, 7.47, 5.23] } },
  { part: 'airCleanerCap', with: capParts, do: 'Pull the cap out of the air hose. Lift its front, unhook the two tabs at the rear, and take it off.', tools: [], stuck: ['Twist the hose a little to free it from the cap.'], view: box, motion: pull(...capOut), removes: ['airCleanerCap', ...capParts], was: { airCleanerCap: [-0.1, 7.8, 4.55] } },
];
const capOn = [
  { part: 'airCleanerCap', with: capParts, do: 'Hook the two tabs in at the rear, push the outlet into the air hose, and lower the cap.', tools: [], view: box, motion: fit(...capOut), fits: ['airCleanerCap', ...capParts], was: { airCleanerCap: [-0.1, 7.8, 4.55] } },
  { part: 'airCleanerClips', do: 'Close both clips.', tools: [], stuck: ['If a clip won’t close, the filter or a rear tab isn’t seated.'], view: box, motion: fit([0, .2, 0], [0, 1.0, .3]), fits: ['airCleanerClips'], was: { airCleanerClips: [0.1, 7.47, 5.23] } },
  { part: 'airHoseClampScrew', do: 'Check that the hose is all the way on, then tighten its clamp.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand']], view: plug, seeThrough: ['airHose', 'airHoseClamp'], motion: { kind: 'turn', deg: -360 }, was: { airHoseClampScrew: [-1.18, 7.94, 4.33] } },
  { part: 'airFlowPlug', do: 'Push the connector onto the air flow meter until it clicks.', tools: [], view: plug, motion: fit([0, .1, -.06], [-.1, .9, .3]), fits: ['airFlowPlug'], was: { airFlowPlug: [-0.92, 8.55, 3.71] } },
];

export default {
  ...oilChange,
  ...brakes,
  ...cowl,
  ...sparkPlugs,
  ...underCover,
  ...cabinAir,
  ...egrIntake,
  ...jumpStart,
  ...battery,
  ...liftgate,
  ...lightBulbs,
  ...wiperBlades,
  openHood: { name: 'Open the hood', safety: ['carOff', 'cold'], steps: hoodUp },
  openHoodWarm: { name: 'Open the hood', safety: ['carOff', 'warmEngine'], steps: hoodUp },
  closeHood: { name: 'Close the hood', steps: hoodDown },
  closeHoodOn: { name: 'Close the hood', safety: ['selfStart', 'running'], steps: hoodDown },
  removeAirFilter: { name: 'Take the old filter out', safety: ['highVoltage', 'openEngine'], steps: [
    ...capOff,
    { part: 'airFilter', do: 'Lift the old filter out.', tools: [], stuck: ['Note which side faces up.'], view: inside, motion: pull([0, .5, 0], [0, 2.4, .6]), removes: ['airFilter'], was: { airFilter: [0.1, 7.3, 4.55] } },
  ] },
  fitAirFilter: { name: 'Fit the new filter', safety: ['highVoltage', 'openEngine'], supplies: ['Engine air filter'], steps: [
    { part: 'airCleanerCase', do: 'Wipe leaves and dust out of the case.', tools: ['rags', 'flashlight'], stuck: ['Let nothing fall into the air hose.'], view: inside, was: { airCleanerCase: [0.1, 6.86, 4.29] } },
    { part: 'airFilter', do: 'Lay the new filter in the case. Its rubber edge has to sit flat all around.', tools: [], view: inside, motion: fit([0, .5, 0], [0, 2.4, .6]), fits: ['airFilter'], was: { airFilter: [0.1, 7.3, 4.55] } },
    ...capOn,
  ] },
  openAirCleaner: { name: 'Open the air cleaner', safety: ['highVoltage', 'openEngine'], steps: [
    ...capOff,
    { part: 'airFilter', do: 'Lift the filter out and keep it clean.', tools: [], stuck: ['Note which side faces up.'], view: inside, motion: pull([0, .5, 0], [0, 2.4, .6]), removes: ['airFilter'], was: { airFilter: [0.1, 7.3, 4.55] } },
  ] },
  closeAirCleaner: { name: 'Close the air cleaner', safety: ['highVoltage', 'openEngine'], steps: [
    { part: 'airFilter', do: 'Lay the filter in the case. Its rubber edge has to sit flat all around.', tools: [], view: inside, motion: fit([0, .5, 0], [0, 2.4, .6]), fits: ['airFilter'], was: { airFilter: [0.1, 7.3, 4.55] } },
    ...capOn,
  ] },
};
