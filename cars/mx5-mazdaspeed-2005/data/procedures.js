import brakeFluid from './brake-fluid/procedures.js';
import battery from './battery/procedures.js';
import trunk from './trunk/procedures.js';
import jacking from './jacking/procedures.js';
import spare from './spare/procedures.js';
import pedals from './pedals/procedures.js';
import { bodyPanels, crossmemberSet } from './sets.js';
import speakers from './speakers/procedures.js';
import conlock from './conlock/procedures.js';
import vents from './vents/procedures.js';
import cluster from './cluster/procedures.js';
import dash from './dash/procedures.js';
import mods from './mods.js';
import mirrors from './mirrors/procedures.js';
import locks from './locks/procedures.js';
import windows from './windows/procedures.js';
// Reusable blocks of work. A job is a list of these.
// Step fields: part (what lights up), with (parts that move along), do, specs, stuck, view, seeThrough, motion.
// `removes` and `fits` on a step tell the 3D view what is on the car from then on.

const fillView = { from: [4.7, -7.9, -5.6], at: [0.8, -4.8, -6.2] };
const drainView = { from: [4.1, -7.7, -5.2], at: [0.7, -5.1, -6.6] };
const clear = ['catalyticConverter', 'oxygenSensorFront', 'oxygenSensorRear', ...crossmemberSet, ...bodyPanels];

const front = ['radiator', 'radiatorCap', 'fans', 'condenser', 'intercooler', 'reservoir', 'reservoirBracket', 'reservoirBolts', 'reservoirHose', 'upperRadiatorHose', 'lowerRadiatorHose', 'airHose8', 'airPipe5', 'airPipe3', 'throttleHose', 'throttleElbow'];
const hoses = [...front, 'tee', 'thermostat', 'thermostatValve', 'bypassHose', 'vacuumHose', 'wastegateTee', 'wastegateValve', 'wastegatePressure', 'wastegateActuator'];
const open = [...hoses, 'engineHarness', 'frontHarness', 'headlampHarness', 'psCooler', 'acLow', ...bodyPanels, ...crossmemberSet];
const pump = [...hoses, 'waterInlet', 'steeringGear', ...crossmemberSet, ...bodyPanels];
const whole = { from: [0.4, -0.4, 6.9], at: [0.07, -2.75, 0.1] }, cams = { from: [0.1, -0.7, 4.0], at: [0.1, -1.5, 0.05] }, marks = { from: [0.1, -1.1, 3.0], at: [0.1, -1.5, 0.05] }, crank = { from: [0.5, -3.7, 3.4], at: [0.07, -4.4, 0.1] }, turning = { from: [0.5, -3.6, 5.2], at: [0.07, -4.3, 0.1] }, middle = { from: [0.3, -2.1, 3.7], at: [0.07, -2.75, 0.1] };
const off = (y = 1.2, z = 1.4) => [[0, 0, 0.45], [0, y, z]];
const pumpPulley = [[0, -0.085, 0.04], [0, -0.1, 1.6]]; // down first: the thermostat housing overhangs the rim

// The same work on both latches: written for the driver's side, `side` mirrors ids, places and turns.
const top = ['softTop', 'softTopWindow'], lowered = [0, 0.5, -1.2]; // the front of the top is up and back, clear of the windshield frame. The cover is then left out, the front bow stays with both latches
const bow = low => ({ parts: ['roofBow', ...top], pivot: [0, 4.4, -13.8], axis: [1, 0, 0], deg: 0, move: low ? lowered : [0, 0, 0] });
const latchSide = R => {
  const id = p => R ? p + 'R' : p, x = v => R ? [-v[0], v[1], v[2]] : v, ax = v => R ? [v[0], -v[1], -v[2]] : v, hinge = ax([0.9695, -0.2327, -0.0762]);
  const off = [-0.3654, -1.3269, -0.5965]; // the latch in the hand, below the bow
  // each group of latch parts has its own turning point. deg 0 is shut
  const groups = (open, away, low) => [[['roofLatchLock'], [4.4984, 3.8783, -14.0361], 0, [0, 0, 0]], [['roofLatchHandle'], [4.476, 3.7643, -13.9723], 125, [0, 0, 0]], [['roofLatchHook', 'roofLatchNut', 'roofLatchProtector'], [4.4758, 3.7792, -14.0204], 62, [0.0104, 0.0148, 0.0874]], [['roofLatchSpring'], [4.3462, 3.7025, -13.6773], -24.1, [0, 0, 0]], ...(away == null ? [] : [[['roofLatchBase', 'roofLatchPins', 'roofCap', 'roofCapScrew'], [4.4951, 3.7462, -13.7878], 0, [0, 0, 0]]])]
    .map(([parts, pivot, deg, move]) => ({ parts: parts.map(id), pivot: x(pivot), axis: hinge, deg: open ? deg : 0, move: x(move.map((m, i) => (open ? m : 0) + (away ? off[i] : 0) + (low ? lowered[i] : 0))) }));
  return { id, x, groups, name: R ? 'passenger’s' : 'driver’s', view: (from, at) => ({ from: x(from), at: x(at) }) };
};
const latches = [latchSide(false), latchSide(true)];
const screws = (s, low) => ({ ...s.groups(false, false, low)[4], parts: [s.id('roofLatchScrews')] });
const fromSeat = s => s.view([3.52, 2.88, -15.81], [4.44, 3.67, -13.87]), fromBelow = s => s.view([3.52, 3.38, -17.01], [4.44, 4.17, -15.07]), inHand = s => s.view([2.9, 4.75, -14.3], [4.12, 2.9, -15.58]), roofOver = ['roofBow'];
const openLatch = s => ({ part: s.id('roofLatchHandle'), do: `Press the lock button on the ${s.name} latch and pull the handle down. Lift the hook off the striker.`, tools: [], stuck: ['The lock button is in the round opening behind the handle.', 'Pull the front of the top down with one hand to take the load off the hook.'], view: fromSeat(s), pose: s.groups(true), was: { roofLatchHandle: [4.46, 3.65, -13.74], roofLatchHandleR: [-4.46, 3.65, -13.74] } });
const shutLatch = s => ({ part: s.id('roofLatchHandle'), do: `Hook the ${s.name} latch on the striker and push the handle up until the lock button clicks.`, tools: [], stuck: ['Pull the front of the top down with one hand as you push the handle.', 'Don’t force the handle. Open it and check that the cap points straight into the cup of the striker.'], view: fromSeat(s), pose: s.groups(false), was: { roofLatchHandle: [4.46, 3.65, -13.74], roofLatchHandleR: [-4.46, 3.65, -13.74] } });
const fitCap = s => ({
  name: `Fit the ${s.name} cap`, supplies: ['Threadlocker, medium strength'],
  steps: [
    { part: s.id('roofLatchScrews'), do: `Remove the 3 screws of the ${s.name} latch. Hold the latch as the last one comes out.`, tools: ['phillips3?'], specs: [['Screws', '3']], stuck: ['The screws are tight from the factory. Push hard on the screwdriver as you turn.', 'A JIS screwdriver fits these screws better and slips less.'], view: fromBelow(s), motion: { kind: 'pull', out: [s.x([-0.12, -0.44, -0.2]), s.x([-0.25, -0.88, -0.4])] }, removes: [s.id('roofLatchScrews')], was: { roofLatchScrews: [4.45, 3.85, -13.87], roofLatchScrewsR: [-4.45, 3.85, -13.87] } },
    { part: s.id('roofLatchBase'), do: 'Take the latch off the soft top and turn it so the flat side faces you.', tools: [], stuck: ['Two small pins on the latch sit in holes in the soft top. Pull it straight off.'], view: inHand(s), seeThrough: roofOver, pose: s.groups(true, true, true), was: { roofLatchBase: [4.44, 3.83, -13.97], roofLatchBaseR: [-4.44, 3.83, -13.97] } },
    { part: s.id('roofCapScrew'), do: 'Remove the screw next to the peg. Take off any pieces of the old cap.', tools: ['phillips?'], specs: [['Screws', '1']], stuck: ['Keep the screw. It holds the new cap.', 'If the screw is missing, get a short one with the same thread. A long screw hits the latch parts below.'], view: inHand(s), seeThrough: roofOver, motion: { kind: 'pull', out: [s.x([0.1, 0.35, 0.16]), s.x([0.09, 0.27, 0.13])] }, removes: [s.id('roofCapScrew')], was: { roofCapScrew: [4.5, 3.76, -13.75], roofCapScrewR: [-4.5, 3.76, -13.75] } },
    { part: s.id('roofCap'), do: 'Slide the new cap over the peg until its hole lines up with the screw hole.', specs: [['Tab', 'On the flat side of the latch'], ['End', 'Squared off']], stuck: ['The cap fits one way only. The hollow end goes over the peg.', 'If it sticks, clean the peg.'], view: inHand(s), seeThrough: roofOver, motion: { kind: 'fit', out: [s.x([0.02, -0.11, 0.6]), s.x([0.01, -0.01, 0.42])] }, fits: [s.id('roofCap')], was: { roofCap: [4.49, 3.71, -13.68], roofCapR: [-4.49, 3.71, -13.68] } },
    { part: s.id('roofCapScrew'), do: 'Fit the screw and tighten it until the cap can’t move.', tools: ['phillips?'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Stop as soon as the screw is snug. The plastic can crack.', 'The screw head must sit below the surface of the cap.'], view: inHand(s), seeThrough: roofOver, motion: { kind: 'fit', out: [s.x([0.1, 0.35, 0.16]), s.x([0.09, 0.27, 0.13])] }, fits: [s.id('roofCapScrew')], was: { roofCapScrew: [4.5, 3.76, -13.75], roofCapScrewR: [-4.5, 3.76, -13.75] } },
    { part: s.id('roofLatchBase'), do: 'Hold the latch in place on the soft top, with the cap toward the front edge.', tools: [], stuck: ['The two small pins go into their holes first. Then the latch lies flat.'], view: fromBelow(s), pose: s.groups(true, false, true), was: { roofLatchBase: [4.44, 3.83, -13.97], roofLatchBaseR: [-4.44, 3.83, -13.97] } },
    { part: s.id('roofLatchScrews'), do: 'Put a drop of threadlocker on the 3 screws. Start all of them by hand, then tighten them.', tools: ['phillips3?', 'torqueDriver'], specs: [['Torque', '38–54 in-lb (4.3–6.1 N·m)']], stuck: ['If a screw won’t start, move the latch a little until the holes line up.'], view: fromBelow(s), motion: { kind: 'fit', out: [s.x([-0.12, -0.44, -0.2]), s.x([-0.25, -0.88, -0.4])] }, fits: [s.id('roofLatchScrews')], was: { roofLatchScrews: [4.45, 3.85, -13.87], roofLatchScrewsR: [-4.45, 3.85, -13.87] } },
  ],
});

export default {
  drainCoolant: {
    name: 'Drain coolant', safety: ['cold', 'battery', 'stands', 'coolant'],
    steps: [
      { part: 'radiatorCap', do: 'Press down on the radiator cap and turn it counterclockwise to remove it.', tools: [],
        stuck: ['Stop if the upper radiator hose feels hot or firm. Wait until the engine is cold.'],
        view: { from: [-0.6, 1.4, 5.6], at: [-0.25, -1.4, 2.6] }, motion: { kind: 'turn', deg: 110, lift: 0.5 }, removes: ['radiatorCap'], was: { radiatorCap: [-0.27, -1.43, 2.83] } },
      { part: 'drainPlug', do: 'Put the drain pan under the radiator and open the drain plug.', tools: ['drainPan'], specs: [['Where', 'Bottom of the radiator', 'check'], ['Coolant', '6.6 qt in total']],
        stuck: ['Turn the plug slowly. The flow gets stronger as it opens.', 'Look at the plug before the job. An aftermarket radiator can have a different one that needs a wrench.'],
        view: { from: [3.4, -7.6, 0.0], at: [2.6, -5.6, 2.3] }, seeThrough: [...bodyPanels], motion: { kind: 'turn', deg: 240 }, was: { drainPlug: [2.7, -5.75, 2.4] } },
      { part: 'drainPlug', do: 'Let the coolant drain, then close the drain plug.', tools: [], specs: [['Torque', '7–10 in-lb (0.7–1.1 N·m), factory plug', 'check'], ['Where', 'Bottom of the radiator', 'check']],
        stuck: ['The torque is for the factory plastic plug. An aftermarket radiator can need another value.', 'The plug is easy to strip. Close it gently.'],
        view: { from: [3.4, -7.6, 0.0], at: [2.6, -5.6, 2.3] }, seeThrough: [...bodyPanels], motion: { kind: 'turn', deg: -240 }, was: { drainPlug: [2.7, -5.75, 2.4] } },
    ],
  },

  removeAirHose1: {
    name: 'Remove air hose No. 1', safety: ['cold', 'battery'],
    steps: [
      { part: 'airClampPipe', do: 'Loosen the clamp where the hose meets the air pipe.', tools: ['socket10?', 'ratchet'],
        stuck: ['Loosen the screw only until the clamp slides. It doesn’t have to come out.', 'If the screw has a slot, a screwdriver works too.'],
        view: { from: [2.6, 1.7, 3.6], at: [1.35, -0.75, 0.45] }, was: { airClampPipe: [1.23, -0.71, 0.5] } },
      { part: 'airHose1', do: 'Pull the hose off the MAF sensor.', tools: ['socket10?', 'ratchet'], specs: [['Clamp at the sensor', 'If there is one, loosen it first', 'check']],
        stuck: ['Work the end loose with a twist.', 'Hold the sensor with your other hand.'],
        view: { from: [3.5, 1.6, 4.0], at: [3.0, -0.95, 0.55] }, seeThrough: ['ventilationHose', 'airHose2'], was: { airHose1: [2.1, -1.02, 0.97] } },
      { part: 'ventilationHose', do: 'Squeeze the ventilation hose clamp and pull the ventilation hose off air hose No. 1.', tools: ['clampPliers'], specs: [['Where', 'Near the MAF sensor', 'check']],
        stuck: ['Twist the hose to break it loose before you pull.'],
        view: { from: [3.4, 2.3, 4.6], at: [2.75, -0.6, 0.6] }, was: { ventilationHose: [2.58, -0.2, -0.43] } },
      { part: 'airHose1', do: 'Pull the hose off the air pipe and lift it out.', tools: [],
        stuck: ['Work the end loose with a twist.', 'Squeeze the ribbed section to get more room.'],
        view: { from: [2.2, 3.0, 5.6], at: [1.7, -1.0, 0.7] }, motion: { kind: 'pull', out: [[-0.05, -0.12, 0.35], [0.1, 1.9, 1.0]] }, removes: ['airHose1'], was: { airHose1: [2.1, -1.02, 0.97] } },
      { part: 'airPipe1', do: 'Cover the open ends of the air pipe and the MAF sensor with clean rags.', tools: ['rags'],
        stuck: ['Anything that drops into the pipe can damage the turbocharger.'], label: [1.24, -0.72, 0.5],
        view: { from: [2.3, 1.4, 4.4], at: [1.7, -0.7, 0.4] }, was: { airPipe1: [1.28, -1.2, -0.5] } },
    ],
  },
  fitAirHose1: {
    name: 'Fit air hose No. 1',
    steps: [
      { part: 'airHose1', do: 'Take out the rags and push the hose onto the air pipe.', tools: [],
        stuck: ['Turn the hose so its other end points at the MAF sensor.'], fits: ['airHose1'],
        view: { from: [2.2, 3.0, 5.6], at: [1.7, -1.0, 0.7] }, motion: { kind: 'fit', out: [[-0.05, -0.12, 0.35], [0.1, 1.9, 1.0]] }, was: { airHose1: [2.1, -1.02, 0.97] } },
      { part: 'ventilationHose', do: 'Push the ventilation hose onto air hose No. 1 and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Near the MAF sensor', 'check']],
        stuck: ['Set the clamp where the old mark is on the hose.'], view: { from: [3.4, 2.3, 4.6], at: [2.75, -0.6, 0.6] }, was: { ventilationHose: [2.58, -0.2, -0.43] } },
      { part: 'airClampPipe', do: 'Tighten the clamp at the air pipe.', tools: ['socket10?', 'torqueIn'], manual: [2282], specs: [['Torque', '23–30 in-lb (2.5–3.4 N·m)']],
        stuck: ['Check that the hose is pushed on all the way around before you tighten.'], view: { from: [2.6, 1.7, 3.6], at: [1.35, -0.75, 0.45] }, was: { airClampPipe: [1.23, -0.71, 0.5] } },
      { part: 'airHose1', do: 'Push the hose all the way onto the MAF sensor.', tools: ['socket10?', 'torqueIn'], specs: [['Clamp at the sensor', 'If there is one: 23–30 in-lb (2.5–3.4 N·m)', 'check']],
        stuck: ['An air leak here makes the engine run badly. Check that the hose sits square.'], view: { from: [3.5, 1.6, 4.0], at: [3.0, -0.95, 0.55] }, seeThrough: ['ventilationHose', 'airHose2'], was: { airHose1: [2.1, -1.02, 0.97] } },
    ],
  },

  removeBypassHose: {
    name: 'Remove bypass hose', needs: ['drainCoolant', 'removeAirHose1'], safety: ['cold', 'coolant'],
    steps: [
      { part: 'upperClamp', do: 'Squeeze the upper clamp tabs and slide the clamp 1\u00a0inch along the hose.', tools: ['clampPliers'], specs: [['Where', 'At the coolant tee']],
        stuck: ['Turn the clamp first so the tabs face up.', 'Peel off any tape or dirt in the clamp’s way.'],
        view: { from: [1.15, 0.55, 3.7], at: [0.72, -2.25, 0.55] }, motion: { kind: 'slide', along: 'bypass_hose', from: 0.057, to: 0.31 }, was: { upperClamp: [0.55, -2.26, 0.69] } },
      { part: 'lowerClamp', do: 'Squeeze the lower clamp tabs and slide the clamp 1\u00a0inch up the hose.', tools: ['clampPliers'], specs: [['Where', 'Behind the power steering belt', 'check']],
        stuck: ['Work from above, between the belt and the engine.', 'Long-nose hose clamp pliers give more room here.'],
        view: { from: [1.2, -0.45, 3.05], at: [0.93, -2.9, 0.25] }, seeThrough: ['psBelt', 'radiator', 'radiatorCap', 'fans'], motion: { kind: 'slide', along: 'bypass_hose', from: 'end-0.08', to: 'end-0.33' }, was: { lowerClamp: [1.13, -3.24, 0.42] } },
      { part: 'bypassHose', with: ['upperClamp', 'lowerClamp'], do: 'Twist the hose to break it loose, then pull it off both fittings.', tools: ['knife', 'rags'], specs: [['Catch', 'Rag under the tee']],
        stuck: ['Slit the end of the hose lengthwise with a utility knife and peel it off.', 'Don’t pry against the tee.'],
        view: { from: [1.7, 0.9, 4.4], at: [0.9, -2.2, 0.5] }, motion: { kind: 'pull', pivot: [0.435, -2.215, 0.67], axis: [1, -0.25, -0.06], twist: 14, out: [[0.28, 0.02, 0.05], [0.55, 1.1, 0.75]] },
        removes: ['bypassHose', 'upperClamp', 'lowerClamp'], was: { bypassHose: [0.83, -2.74, 0.54] } },
    ],
  },
  fitBypassHose: {
    name: 'Fit new bypass hose',
    steps: [
      { part: 'tee', do: 'Wipe both fittings clean and check them for cracks and heavy corrosion.', tools: ['rags'],
        stuck: ['Rub off old rubber with a plastic scouring pad. Don’t scrape the fittings with metal.'], view: { from: [1.15, 0.55, 3.7], at: [0.72, -2.25, 0.55] }, was: { tee: [0.44, -2.3, 0.66] } },
      { part: 'newBypassHose', with: ['upperClamp', 'lowerClamp'], do: 'Slide both clamps onto the new hose. Then push the hose onto both fittings until it stops.', tools: [],
        stuck: ['Wet the inside of the hose ends with coolant so they slide on.', 'Fit the lower end first.'], fits: ['newBypassHose', 'upperClamp', 'lowerClamp'],
        view: { from: [1.7, 0.9, 4.4], at: [0.9, -2.2, 0.5] }, motion: { kind: 'fit', out: [[0.28, 0.02, 0.05], [0.55, 1.1, 0.75]] }, was: { newBypassHose: [0.83, -2.74, 0.53] } },
      { part: 'lowerClamp', do: 'Squeeze the lower clamp and slide it over the fitting.', tools: ['clampPliers'], specs: [['Where', 'Behind the power steering belt', 'check']],
        stuck: ['Turn the clamp so the tabs can’t touch the belt.'], view: { from: [1.2, -0.45, 3.05], at: [0.93, -2.9, 0.25] }, seeThrough: ['psBelt', 'radiator', 'radiatorCap', 'fans'], motion: { kind: 'slide', along: 'bypass_hose', from: 'end-0.33', to: 'end-0.08', home: 'end-0.08' }, was: { lowerClamp: [1.13, -3.24, 0.42] } },
      { part: 'upperClamp', do: 'Squeeze the upper clamp and slide it over the tee fitting.', tools: ['clampPliers'], specs: [['Where', 'At the coolant tee']],
        stuck: ['Replace the clamp if it’s cracked or no longer grips hard.'], view: { from: [1.15, 0.55, 3.7], at: [0.72, -2.25, 0.55] }, motion: { kind: 'slide', along: 'bypass_hose', from: 0.31, to: 0.057, home: 0.057 }, was: { upperClamp: [0.55, -2.26, 0.69] } },
    ],
  },

  removeThrottleHose: {
    name: 'Remove throttle body coolant hose', needs: ['drainCoolant'], safety: ['cold', 'coolant'],
    steps: [
      { part: 'throttleClampFront', do: 'Squeeze the front clamp and slide it 1\u00a0inch down the hose.', tools: ['clampPliers'], specs: [['Where', 'Under the coolant tee']],
        stuck: ['Turn the clamp first so you can reach the tabs.'], view: { from: [0.7, 0.4, 3.9], at: [0.3, -2.4, 0.75] }, motion: { kind: 'slide', along: 'throttle_body_hose', from: 0.08, to: 0.33 }, was: { throttleClampFront: [0.3, -2.46, 0.75] } },
      { part: 'throttleClampRear', do: 'Squeeze the rear clamp and slide it 1\u00a0inch down the hose.', tools: ['clampPliers'], specs: [['Where', 'At the throttle body', 'check']],
        stuck: ['Follow the hose from the tee to find the end.'], view: { from: [-3.2, 1.6, 2.9], at: [-2.1, -1.4, 0.0] }, seeThrough: ['throttleElbow', 'throttleBody', 'airBypassHose', 'upperRadiatorHose', 'vacuumHose', 'airHose8', 'airPipe5', 'reservoirHose'], motion: { kind: 'slide', along: 'throttle_body_hose', from: 'end-0.15', to: 'end-0.4' }, was: { throttleClampRear: [-2.1, -1.4, -0.05] } },
      { part: 'throttleHose', with: ['throttleClampFront', 'throttleClampRear'], do: 'Twist the hose loose at both ends, then pull it off and lift it out.', tools: ['knife', 'rags'], specs: [['Catch', 'Rag under each end']],
        stuck: ['Slit the end of the hose lengthwise with a utility knife and peel it off.'], view: { from: [-0.9, 1.4, 5.2], at: [-0.8, -2.0, 0.7] }, seeThrough: ['upperRadiatorHose', 'airBypassHose', 'vacuumHose', 'throttleElbow', 'airHose8', 'airPipe5', 'reservoirHose'],
        motion: { kind: 'pull', out: [[0, -0.22, 0.12], [0.2, 0.3, 1.3]] }, removes: ['throttleHose', 'throttleClampFront', 'throttleClampRear'], was: { throttleHose: [-0.88, -1.99, 0.46] } },
    ],
  },
  fitThrottleHose: {
    name: 'Fit new throttle body coolant hose',
    steps: [
      { part: 'throttleHose', with: ['throttleClampFront', 'throttleClampRear'], do: 'Slide both clamps onto the new hose. Then push the hose onto both fittings until it stops.', tools: [],
        stuck: ['Wet the inside of the hose ends with coolant so they slide on.'], fits: ['throttleHose', 'throttleClampFront', 'throttleClampRear'],
        view: { from: [-0.9, 1.4, 5.2], at: [-0.8, -2.0, 0.7] }, seeThrough: ['upperRadiatorHose', 'airBypassHose', 'vacuumHose', 'throttleElbow', 'airHose8', 'airPipe5', 'reservoirHose'], motion: { kind: 'fit', out: [[0, -0.22, 0.12], [0.2, 0.3, 1.3]] }, was: { throttleHose: [-0.88, -1.99, 0.46] } },
      { part: 'throttleClampRear', do: 'Squeeze the rear clamp and slide it over the fitting.', tools: ['clampPliers'], specs: [['Where', 'At the throttle body', 'check']],
        stuck: ['Check that the hose isn’t kinked or twisted.'], view: { from: [-3.2, 1.6, 2.9], at: [-2.1, -1.4, 0.0] }, seeThrough: ['throttleElbow', 'throttleBody', 'airBypassHose', 'upperRadiatorHose', 'vacuumHose', 'airHose8', 'airPipe5', 'reservoirHose'], motion: { kind: 'slide', along: 'throttle_body_hose', from: 'end-0.4', to: 'end-0.15', home: 'end-0.15' }, was: { throttleClampRear: [-2.1, -1.4, -0.05] } },
      { part: 'throttleClampFront', do: 'Squeeze the front clamp and slide it over the tee fitting.', tools: ['clampPliers'], specs: [['Where', 'Under the coolant tee']],
        stuck: ['Turn the clamp so the tabs clear the water pump pulley.'], view: { from: [0.7, 0.4, 3.9], at: [0.3, -2.4, 0.75] }, motion: { kind: 'slide', along: 'throttle_body_hose', from: 0.33, to: 0.08, home: 0.08 }, was: { throttleClampFront: [0.3, -2.46, 0.75] } },
    ],
  },

  refillCoolant: {
    name: 'Refill and check for leaks', supplies: ['Ethylene glycol coolant and demineralized water, 6.6 qt mixed'], safety: ['fumes', 'coolant', 'running'],
    steps: [
      { part: 'radiator', do: 'Pour coolant slowly into the radiator until it reaches the filler neck.', tools: ['funnel'], specs: [['Speed', '1 qt per minute at most'], ['Total', '6.6 qt'], ['Good to 3\u00a0°F', '35% coolant, 65% water'], ['Good to −15\u00a0°F', '45% coolant, 55% water'], ['Good to −40\u00a0°F', '55% coolant, 45% water']], label: [-0.27, -1.6, 2.83],
        manual: [6238], stuck: ['Stop when the level rises. Let the air bubble out, then keep pouring.', 'It takes less than 6.6 qt if some coolant stayed in the engine.', 'Don’t add water to premixed coolant.'], view: { from: [-0.6, 1.4, 5.6], at: [-0.25, -1.4, 2.6] }, was: { radiator: [-0.19, -3.68, 2.92] } },
      { part: 'reservoir', do: 'Fill the coolant reservoir to the FULL mark.', tools: ['funnel'], specs: [['Level', 'FULL mark']], stuck: ['Look at the side of the tank to see the marks.'], view: { from: [-6.6, 3.2, 4.2], at: [-5.2, -1.4, -0.2] }, was: { reservoir: [-5.86, -1.67, -0.67] } },
      { part: 'radiatorCap', do: 'Fit the radiator cap. Press down and turn it clockwise until it stops.', tools: [], stuck: ['Line up the tabs under the cap with the notches in the filler neck.'], fits: ['radiatorCap'],
        view: { from: [-0.6, 1.4, 5.6], at: [-0.25, -1.4, 2.6] }, motion: { kind: 'turn', deg: -110, lift: 0.5, fit: true }, was: { radiatorCap: [-0.27, -1.43, 2.83] } },
      { do: 'Connect the negative battery cable.', tools: ['wrench10?'], specs: [['Where', 'Battery, in the trunk']], stuck: ['Push the clamp all the way down the post before you tighten it.'] },
      { do: 'Start the engine and let it warm up.', specs: [['Shifter', 'Neutral, parking brake set'], ['Watch', 'Temperature gauge']], stuck: ['Stop the engine if the gauge climbs above normal.', 'Stop the engine if coolant drips or sprays.'] },
      { do: 'Run the engine at 2,500\u00a0rpm for 5\u00a0minutes, then at 3,000\u00a0rpm for 5\u00a0minutes. Repeat several times.', specs: [['Watch', 'Temperature gauge']], stuck: ['This pushes trapped air out of the system.'] },
      { part: 'bypassHose', do: 'Stop the engine and look for coolant around the hose ends and the drain plug.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']], stuck: ['If a hose end is wet, let the engine cool. Then move the clamp over the fitting.'], view: { from: [1.7, 0.9, 4.4], at: [0.9, -2.2, 0.5] }, seeThrough: ['airHose1'], was: { bypassHose: [0.83, -2.74, 0.54] } },
      { part: 'radiatorCap', do: 'Let the engine cool completely. Then open the radiator cap and check the coolant level.', tools: ['rags'], specs: [['Level', 'At the filler neck'], ['Reservoir', 'Between LOW and FULL']], stuck: ['If the level is low, add coolant and warm the engine up again.'], view: { from: [-0.6, 1.4, 5.6], at: [-0.25, -1.4, 2.6] }, was: { radiatorCap: [-0.27, -1.43, 2.83] } },
      { part: 'radiatorCap', do: 'Fit the radiator cap. Press down and turn it clockwise until it stops.', tools: [], stuck: ['Line up the tabs under the cap with the notches in the filler neck.'],
        view: { from: [-0.6, 1.4, 5.6], at: [-0.25, -1.4, 2.6] }, motion: { kind: 'turn', deg: -110, lift: 0.5, fit: true }, was: { radiatorCap: [-0.27, -1.43, 2.83] } },
    ],
  },

  removePsBelt: {
    name: 'Remove power steering belt', safety: ['battery', 'cold'],
    steps: [
      { part: 'psBoltA', do: 'Loosen pump bolt A one turn.', tools: ['socket14?', 'ratchet'], specs: [['Where', 'Left end of the pump bracket']], stuck: ['Spray the threads with penetrating oil and wait 10 minutes.'], view: { from: [2.0, 0.5, 3.8], at: [1.6, -2.3, 0.5] }, motion: { kind: 'turn', deg: 90 }, was: { psBoltA: [1.47, -2.18, 0.25] } },
      { part: 'psNutC', do: 'Loosen pump nut C one turn.', tools: ['socket12?', 'ratchet'], specs: [['Where', 'Pump bracket', 'check']], stuck: ['The nut locks the adjusting rod in place.'], view: { from: [2.2, 0.2, 3.8], at: [1.9, -2.5, 0.5] }, seeThrough: ['airHose2'], motion: { kind: 'turn', deg: 90 }, was: { psNutC: [2.14, -2.58, 0.42] } },
      { part: 'psBoltB', do: 'Loosen pump bolt B one turn. Reach it through an opening in the pulley.', tools: ['socket14?', 'extension', 'ratchet'], specs: [['Where', 'Behind the pulley', 'check']], stuck: ['Turn the pulley by hand until an opening lines up with the bolt.', 'Use a long socket extension.'], view: { from: [1.35, 0.35, 3.5], at: [1.42, -2.85, 0.5] }, seeThrough: ['psPump', 'radiator', 'fans', 'psBelt', 'condenser', 'intercooler', 'reservoirHose'], motion: { kind: 'turn', deg: 90 }, was: { psBoltB: [1.38, -2.96, 0.22] } },
      { part: 'psAdjust', do: 'Turn the adjusting bolt until the belt goes slack.', tools: ['socket12?', 'ratchet'], specs: [['Where', 'End of the threaded rod', 'check']], stuck: ['If the belt gets tighter, turn the bolt the other way.', 'If the pump doesn’t move, loosen A, B and C a little more.'], view: { from: [4.1, 0.3, 2.9], at: [2.35, -2.3, 0.5] }, seeThrough: ['airHose2', 'ventilationHose', 'maf', 'airPipe3', 'airBox'], motion: { kind: 'turn', deg: 270 }, was: { psAdjust: [2.27, -2.23, 0.54] } },
      { part: 'psBelt', do: 'Lift the belt off the power steering pulley, then off the A/C and crankshaft pulleys.', tools: [], stuck: ['Push the pump toward the engine to get more slack.', 'Feed the belt out between the fan and the pulleys.'], view: { from: [1.4, 0.6, 5.0], at: [0.85, -3.4, 0.7] }, seeThrough: ['radiator', 'fans', 'airHose2', 'condenser', 'intercooler', 'reservoirHose'],
        motion: { kind: 'pull', out: [[0, 0.05, 0.3], [0, 1.6, 0.35]] }, removes: ['psBelt'], was: { psBelt: [0.84, -3.82, 0.7] } },
    ],
  },
  fitPsBelt: {
    name: 'Fit power steering belt',
    steps: [
      { part: 'psBelt', do: 'Fit the belt around the crankshaft, A/C and power steering pulleys.', tools: [], specs: [['Check', 'Every rib sits in a groove']], stuck: ['Loop it over the crankshaft pulley first and the power steering pulley last.'], fits: ['psBelt'],
        view: { from: [1.4, 0.6, 5.0], at: [0.85, -3.4, 0.7] }, seeThrough: ['radiator', 'fans', 'airHose2', 'condenser', 'intercooler', 'reservoirHose'], motion: { kind: 'fit', out: [[0, 0.05, 0.3], [0, 1.6, 0.35]] }, was: { psBelt: [0.84, -3.82, 0.7] } },
      { part: 'psAdjust', do: 'Turn the adjusting bolt until the belt is tight.', tools: ['socket12?', 'ratchet'], specs: [['Where', 'End of the threaded rod', 'check']], stuck: ['Tighten a little at a time and check the belt after each turn.'], view: { from: [4.1, 0.3, 2.9], at: [2.35, -2.3, 0.5] }, seeThrough: ['airHose2', 'ventilationHose', 'maf', 'airPipe3', 'airBox'], motion: { kind: 'turn', deg: -270 }, was: { psAdjust: [2.27, -2.23, 0.54] } },
      { part: 'psBelt', do: 'Press the belt halfway between the power steering and crankshaft pulleys. Measure how far it moves.', tools: ['ruler'], specs: [['New belt', '0.28–0.31 in at 22\u00a0lb'], ['Used belt', '0.36–0.39 in at 22\u00a0lb']], stuck: ['Lay a straightedge across both pulleys and measure from it.', '22\u00a0lb is a firm push with your thumb.'], view: { from: [1.0, 0.2, 4.4], at: [0.8, -3.0, 0.7] }, seeThrough: ['radiator', 'fans', 'condenser', 'intercooler', 'reservoirHose'], was: { psBelt: [0.84, -3.82, 0.7] } },
      { part: 'psBoltA', do: 'Tighten pump bolt A.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '28–38 ft-lb (38–51 N·m)']], stuck: ['Check the belt again if the pump moved.'], view: { from: [2.0, 0.5, 3.8], at: [1.6, -2.3, 0.5] }, motion: { kind: 'turn', deg: -90 }, was: { psBoltA: [1.47, -2.18, 0.25] } },
      { part: 'psBoltB', do: 'Tighten pump bolt B.', tools: ['socket14?', 'extension', 'torqueFt'], specs: [['Torque', '27–39 ft-lb (37–53 N·m)'], ['Where', 'Behind the pulley', 'check']], stuck: ['Turn the pulley until an opening lines up with the bolt.'], view: { from: [1.35, 0.35, 3.5], at: [1.42, -2.85, 0.5] }, seeThrough: ['psPump', 'radiator', 'fans', 'psBelt', 'condenser', 'intercooler', 'reservoirHose'], motion: { kind: 'turn', deg: -90 }, was: { psBoltB: [1.38, -2.96, 0.22] } },
      { part: 'psNutC', do: 'Tighten pump nut C.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)'], ['Where', 'Pump bracket', 'check']], stuck: ['Measure the belt again after the last nut is tight.'], view: { from: [2.2, 0.2, 3.8], at: [1.9, -2.5, 0.5] }, seeThrough: ['airHose2'], motion: { kind: 'turn', deg: -90 }, was: { psNutC: [2.14, -2.58, 0.42] } },
    ],
  },

  removeAltBelt: {
    name: 'Remove alternator belt', needs: ['removePsBelt'], safety: ['battery', 'cold', 'stands'],
    steps: [
      { part: 'altBoltB', do: 'Loosen alternator bolt B one turn.', tools: ['socket12?', 'ratchet'], specs: [['Where', 'Slotted bracket above the alternator', 'check']], stuck: ['Reach it from above, behind the upper radiator hose.'], view: { from: [-1.7, 0.3, 4.0], at: [-1.5, -2.6, 0.3] }, seeThrough: ['upperRadiatorHose', 'fans', 'radiator', 'airBypassHose', 'vacuumHose', 'throttleHose', 'throttleElbow', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], motion: { kind: 'turn', deg: 90 }, was: { altBoltB: [-1.48, -2.64, 0.08] } },
      { part: 'altBoltA', do: 'Loosen alternator bolt A one turn.', tools: ['socket14?', 'ratchet'], specs: [['Where', 'Below the alternator pulley', 'check']], stuck: ['Reach it from under the car.'], view: { from: [-1.7, -3.0, 2.3], at: [-1.3, -4.1, 0.3] }, seeThrough: ['radiator', 'fans', ...bodyPanels, 'condenser', 'intercooler', 'reservoirHose'], motion: { kind: 'turn', deg: 90 }, was: { altBoltA: [-1.26, -4.34, -0.17] } },
      { part: 'altAdjust', do: 'Turn the adjusting bolt until the belt goes slack.', tools: ['socket12?', 'ratchet'], specs: [['Where', 'End of the slotted bracket', 'check']], stuck: ['If the belt gets tighter, turn the bolt the other way.', 'If the alternator doesn’t move, loosen A and B a little more.'], view: { from: [-3.7, -0.3, 2.9], at: [-1.95, -2.8, 0.3] }, seeThrough: ['upperRadiatorHose', 'fans', 'radiator', 'throttleElbow', 'throttleHose', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], motion: { kind: 'turn', deg: 270 }, was: { altAdjust: [-1.86, -2.76, 0.26] } },
      { part: 'altBelt', do: 'Lift the belt off the alternator pulley, then off the water pump and crankshaft pulleys.', tools: [], stuck: ['Push the alternator toward the engine to get more slack.'], view: { from: [-0.6, 0.7, 5.2], at: [-0.6, -3.5, 0.5] }, seeThrough: ['radiator', 'radiatorCap', 'reservoir', 'reservoirBracket', 'reservoirBolts', 'fans', 'upperRadiatorHose', 'throttleHose', 'vacuumHose', 'airBypassValve', 'airBypassHose', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'],
        motion: { kind: 'pull', out: [[0, 0.05, 0.55], [0, 1.6, 0.35]] }, removes: ['altBelt'], was: { altBelt: [-0.59, -3.67, 0.45] } },
    ],
  },
  fitAltBelt: {
    name: 'Fit alternator belt',
    steps: [
      { part: 'altBelt', do: 'Fit the belt around the crankshaft, water pump and alternator pulleys.', tools: [], specs: [['Check', 'Every rib sits in a groove']], stuck: ['Loop it over the crankshaft pulley first and the alternator pulley last.'], fits: ['altBelt'],
        view: { from: [-0.6, 0.7, 5.2], at: [-0.6, -3.5, 0.5] }, seeThrough: ['radiator', 'radiatorCap', 'reservoir', 'reservoirBracket', 'reservoirBolts', 'fans', 'upperRadiatorHose', 'throttleHose', 'vacuumHose', 'airBypassValve', 'airBypassHose', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], motion: { kind: 'fit', out: [[0, 0.05, 0.55], [0, 1.6, 0.35]] }, was: { altBelt: [-0.59, -3.67, 0.45] } },
      { part: 'altAdjust', do: 'Turn the adjusting bolt until the belt is tight.', tools: ['socket12?', 'ratchet'], specs: [['Where', 'End of the slotted bracket', 'check']], stuck: ['Tighten a little at a time and check the belt after each turn.'], view: { from: [-3.7, -0.3, 2.9], at: [-1.95, -2.8, 0.3] }, seeThrough: ['upperRadiatorHose', 'fans', 'radiator', 'throttleElbow', 'throttleHose', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], motion: { kind: 'turn', deg: -270 }, was: { altAdjust: [-1.86, -2.76, 0.26] } },
      { part: 'altBelt', do: 'Press the belt halfway between the alternator and crankshaft pulleys. Measure how far it moves.', tools: ['ruler'], specs: [['New belt', '0.22–0.27 in at 22\u00a0lb'], ['Used belt', '0.24–0.29 in at 22\u00a0lb']], stuck: ['Lay a straightedge across both pulleys and measure from it.', '22\u00a0lb is a firm push with your thumb.'], label: [-1.12, -4.3, 0.45], view: { from: [-1.0, 0.2, 4.9], at: [-0.8, -3.6, 0.5] }, seeThrough: ['radiator', 'radiatorCap', 'reservoir', 'reservoirBracket', 'reservoirBolts', 'fans', 'upperRadiatorHose', 'throttleHose', 'vacuumHose', 'airBypassValve', 'airBypassHose', 'psBelt', 'airHose1', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], was: { altBelt: [-0.59, -3.67, 0.45] } },
      { part: 'altBoltA', do: 'Tighten alternator bolt A.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '28–36 ft-lb (38–50 N·m)'], ['Where', 'Below the alternator pulley', 'check']], stuck: ['Reach it from under the car.'], view: { from: [-1.7, -3.0, 2.3], at: [-1.3, -4.1, 0.3] }, seeThrough: ['radiator', 'fans', ...bodyPanels, 'condenser', 'intercooler', 'reservoirHose'], motion: { kind: 'turn', deg: -90 }, was: { altBoltA: [-1.26, -4.34, -0.17] } },
      { part: 'altBoltB', do: 'Tighten alternator bolt B.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)'], ['Where', 'Slotted bracket above the alternator', 'check']], stuck: ['Measure the belt again after the last bolt is tight.'], view: { from: [-1.7, 0.3, 4.0], at: [-1.5, -2.6, 0.3] }, seeThrough: ['upperRadiatorHose', 'fans', 'radiator', 'airBypassHose', 'vacuumHose', 'throttleHose', 'throttleElbow', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], motion: { kind: 'turn', deg: -90 }, was: { altBoltB: [-1.48, -2.64, 0.08] } },
    ],
  },

  runEngine: {
    name: 'Run the engine', safety: ['fumes', 'running'],
    steps: [
      { do: 'Connect the negative battery cable.', tools: ['wrench10?'], specs: [['Where', 'Battery, in the trunk']], stuck: ['Push the clamp all the way down the post before you tighten it.'] },
      { do: 'Check that no tools or rags are near the belts and fans. Then start the engine.', specs: [['Shifter', 'Neutral, parking brake set'], ['Listen for', 'Squeal or slapping']], stuck: ['A squeal usually means the belt is loose. Stop the engine and check it.'] },
      { do: 'Let the engine run for 5\u00a0minutes, then stop it.', specs: [['Time', '5 minutes']], stuck: ['Stop the engine right away if a belt moves sideways on a pulley.'] },
      { do: 'Wait at least 30\u00a0minutes for the engine to cool.', specs: [['Time', '30 minutes']], stuck: ['A warm belt gives a wrong reading.'] },
    ],
  },
  checkPsBelt: {
    name: 'Check power steering belt', steps: [
      { part: 'psBelt', do: 'Measure the power steering belt again and adjust it if needed.', tools: ['ruler'], specs: [['After running', '0.36–0.39 in at 22\u00a0lb'], ['Between', 'Power steering and crankshaft']], stuck: ['Loosen A, B and C before you turn the adjusting bolt.'], view: { from: [1.0, 0.2, 4.4], at: [0.8, -3.0, 0.7] }, seeThrough: ['radiator', 'fans', 'airHose1', 'condenser', 'intercooler', 'reservoirHose'], was: { psBelt: [0.84, -3.82, 0.7] } },
    ],
  },
  checkAltBelt: {
    name: 'Check alternator belt', steps: [
      { part: 'altBelt', do: 'Measure the alternator belt again and adjust it if needed.', tools: ['ruler'], specs: [['After running', '0.24–0.29 in at 22\u00a0lb'], ['Between', 'Alternator and crankshaft']], stuck: ['Loosen A and B before you turn the adjusting bolt.'], label: [-1.12, -4.3, 0.45], view: { from: [-1.0, 0.2, 4.9], at: [-0.8, -3.6, 0.5] }, seeThrough: ['radiator', 'radiatorCap', 'reservoir', 'reservoirBracket', 'reservoirBolts', 'fans', 'upperRadiatorHose', 'throttleHose', 'vacuumHose', 'airBypassValve', 'airBypassHose', 'psBelt', 'airHose1', 'condenser', 'intercooler', 'reservoirHose', 'airHose8', 'airPipe5'], was: { altBelt: [-0.59, -3.67, 0.45] } },
    ],
  },

  drainTransmission: {
    name: 'Drain the fluid', needs: ['raiseWholeCar'], safety: ['exhaust', 'gearOil'],
    steps: [
      { part: 'transFillPlug', do: 'Remove the fill plug before you touch the drain plug.', tools: ['socket24?', 'ratchet'], specs: [['Where', 'Driver’s side of the transmission']],
        stuck: ['If the fill plug won’t come out, stop. Once the fluid is drained, this is the only way to refill.', 'Use a wrench if the exhaust pipe blocks the ratchet.', 'Remove the undertray if it’s in the way.'],
        view: fillView, seeThrough: clear, motion: { kind: 'turn', deg: 300, lift: 0.5 }, removes: ['transFillPlug'], was: { transFillPlug: [0.9, -4.65, -5.97] } },
      { part: 'transDrainPlug', do: 'Put the drain pan under the drain plug and remove the plug.', tools: ['drainPan', 'socket24?', 'ratchet'], specs: [['Where', 'Lower and behind the fill hole']],
        stuck: ['Loosen it with the tool, then turn it out by hand.', 'Push the plug in as you turn it, then pull it away quickly.'],
        view: drainView, seeThrough: clear, motion: { kind: 'turn', deg: 300, lift: 0.5 }, removes: ['transDrainPlug'], was: { transDrainPlug: [0.73, -5.22, -6.73] } },
      { part: 'gearbox', do: 'Let the fluid drain until it only drips.', specs: [['Amount', 'About 1.8 qt']], label: [0.8, -5.22, -6.72],
        stuck: ['Cold fluid is thick and drains slowly. Give it more time.'], view: drainView, seeThrough: clear, was: { gearbox: [-0.41, -4.39, -7.16] } },
      { part: 'gearbox', do: 'Wipe the drain plug clean and look at what was stuck to it.', tools: ['rags'], specs: [['Normal', 'Fine gray paste'], ['Not normal', 'Metal chips or flakes']],
        stuck: ['Metal chips can mean gear or bearing damage. Have the transmission checked.'], label: [0.8, -5.22, -6.72], view: drainView, seeThrough: clear, was: { gearbox: [-0.41, -4.39, -7.16] } },
      { part: 'transDrainPlug', do: 'Put a new gasket on the drain plug and screw it in by hand.', tools: [], specs: [['Gasket', '18 mm']], fits: ['transDrainPlug'],
        stuck: ['If the plug binds, back it out and start again. Don’t force it with a tool.', 'Check that the old gasket isn’t stuck to the transmission.'], view: drainView, seeThrough: clear, motion: { kind: 'turn', deg: -300, lift: 0.5, fit: true }, was: { transDrainPlug: [0.73, -5.22, -6.73] } },
      { part: 'transDrainPlug', do: 'Tighten the drain plug.', tools: ['socket24?', 'torqueFt'], specs: [['Torque', '20–35 ft-lb (27–48 N·m)']],
        stuck: ['If the torque wrench doesn’t fit, use a crowfoot wrench at a right angle to it.'], view: drainView, seeThrough: clear, motion: { kind: 'turn', deg: -90 }, was: { transDrainPlug: [0.73, -5.22, -6.73] } },
    ],
  },
  fillTransmission: {
    name: 'Fill the transmission', needs: ['drainTransmission'], supplies: ['Transmission fluid, SAE 75W-90, API GL\u20114, 2 qt', '2 plug gaskets, 18 mm'], safety: ['gearOil'],
    steps: [
      { part: 'gearbox', do: 'Pump new fluid into the fill hole until it starts to run out.', tools: ['fluidPump'], specs: [['Fluid', 'SAE 75W-90, API GL\u20114'], ['Total', '1.8–1.9 qt']], label: [0.87, -4.65, -5.97],
        stuck: ['Keep the drain pan under the hole.', 'If it overflows long before 1.8 qt, wait a few minutes, then check that the car is level.'], view: fillView, seeThrough: clear, was: { gearbox: [-0.41, -4.39, -7.16] } },
      { part: 'gearbox', do: 'Wait until the fluid stops running out of the hole.', specs: [['Level', 'Bottom edge of the fill hole']], label: [0.87, -4.65, -5.97],
        stuck: ['You should feel the fluid with a fingertip at the bottom of the hole. If you don’t, add more.'], view: fillView, seeThrough: clear, was: { gearbox: [-0.41, -4.39, -7.16] } },
      { part: 'transFillPlug', do: 'Put a new gasket on the fill plug and screw it in by hand.', tools: [], specs: [['Gasket', '18 mm']], fits: ['transFillPlug'],
        stuck: ['If the plug binds, back it out and start again. Don’t force it with a tool.'], view: fillView, seeThrough: clear, motion: { kind: 'turn', deg: -300, lift: 0.5, fit: true }, was: { transFillPlug: [0.9, -4.65, -5.97] } },
      { part: 'transFillPlug', do: 'Tighten the fill plug.', tools: ['socket24?', 'torqueFt'], specs: [['Torque', '20–35 ft-lb (27–48 N·m)']],
        stuck: ['If the torque wrench doesn’t fit, use a crowfoot wrench at a right angle to it.'], view: fillView, seeThrough: clear, motion: { kind: 'turn', deg: -90 }, was: { transFillPlug: [0.9, -4.65, -5.97] } },
      { part: 'gearbox', do: 'Wipe both plugs and the transmission dry.', tools: ['rags'], stuck: ['Leaks are easy to see on dry metal.', 'Wipe the exhaust pipe too. Fluid on it will smoke.'], view: { from: [5.2, -8.6, -5.0], at: [0.7, -5.2, -6.2] }, seeThrough: clear, was: { gearbox: [-0.41, -4.39, -7.16] } },
    ],
  },
  checkTransmission: {
    name: 'Check for leaks', safety: ['exhaust'],
    steps: [
      { do: 'Drive for about 10\u00a0minutes and use every gear.', specs: [['Check', 'Every gear engages']], stuck: ['Stop driving if you hear grinding or whining that wasn’t there before.'] },
      { do: 'Park on level ground, stop the engine and look for drips under the transmission.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']],
        stuck: ['Slide a sheet of cardboard under the car for a few minutes. Drips show up on it.', 'If a plug leaks, put the car back on stands and check its gasket and torque.'] },
      { do: 'Take the used fluid to a recycling center or parts store.', specs: [['Container', 'Sealed, labeled bottle']], stuck: ['Don’t mix it with coolant or brake fluid. Mixed fluid may be refused.'] },
    ],
  },
  drainOil: {
    name: 'Drain engine oil', safety: ['coldOil', 'stands', 'usedOil', 'oilSpill'],
    steps: [
      { part: 'oilCap', do: 'Turn the oil filler cap counterclockwise and take it off.', tools: [], stuck: ['Put a clean rag over the opening so nothing falls in.', 'Grip the cap with a rubber glove if it’s tight.'],
        view: { from: [1.6, 3.4, 2.6], at: [0.65, 0.05, -0.91] }, motion: { kind: 'turn', deg: 110, lift: 0.5 }, removes: ['oilCap'], was: { oilCap: [0.65, 0.04, -0.91] } },
      { part: 'oilDrainPlug', do: 'Put the drain pan under the oil pan. Loosen the drain plug with a socket.', tools: ['drainPan', 'gloves', 'socket17?', 'ratchet'], specs: [['Where', 'Passenger side of the oil pan']],
        stuck: ['Try a 19\u00a0mm socket if 17\u00a0mm is too small.', 'Turn it counterclockwise as you face the plug.', 'Use a six-point socket and a longer handle if it’s tight.'], view: { from: [-4.6, -8.2, -1.6], at: [-0.8, -5.75, -3.3] }, motion: { kind: 'turn', deg: 120 }, was: { oilDrainPlug: [-0.74, -5.82, -3.4] } },
      { part: 'oilDrainPlug', with: ['oilDrainWasher'], do: 'Unscrew the plug by hand and let the oil drain until it only drips.', tools: [], specs: [['Catch', 'Drain pan']],
        stuck: ['Oil shoots out sideways at first. Keep the drain pan toward the passenger side.', 'Push the plug in as you unscrew it, then pull it away quickly.'], view: { from: [-4.6, -8.2, -1.6], at: [-0.8, -5.75, -3.3] }, motion: { kind: 'pull', out: [[-0.35, 0, 0], [-0.5, -0.35, 0]] }, removes: ['oilDrainPlug', 'oilDrainWasher'], was: { oilDrainPlug: [-0.74, -5.82, -3.4] } },
      { part: 'oilPan', do: 'Wipe the area around the drain hole clean. Check that the old washer isn’t stuck to the oil pan.', tools: ['rags'], label: [-0.8, -5.82, -3.4], stuck: ['Pry a stuck washer off with a fingernail or a plastic tool. Metal scratches the seat.'], view: { from: [-4.6, -8.2, -1.6], at: [-0.8, -5.75, -3.3] }, was: { oilPan: [0.07, -5.35, -2.1] } },
      { part: 'oilDrainPlug', with: ['oilDrainWasher'], do: 'Put a new washer on the drain plug and screw the plug in by hand.', tools: [], specs: [['Washer', 'New, 14\u00a0mm']],
        stuck: ['If the plug binds, back it out and start again. Forcing it damages the threads in the oil pan.'], fits: ['oilDrainPlug', 'oilDrainWasher'], view: { from: [-4.6, -8.2, -1.6], at: [-0.8, -5.75, -3.3] }, motion: { kind: 'fit', out: [[-0.35, 0, 0], [-0.5, -0.35, 0]] }, was: { oilDrainPlug: [-0.74, -5.82, -3.4] } },
      { part: 'oilDrainPlug', do: 'Tighten the drain plug.', tools: ['socket17?', 'torqueFt'], specs: [['Torque', '22–30 ft-lb (30–41 N·m)']], stuck: ['The oil pan is aluminum. Stop at the torque, even if the plug feels loose.'], view: { from: [-4.6, -8.2, -1.6], at: [-0.8, -5.75, -3.3] }, motion: { kind: 'turn', deg: -120 }, was: { oilDrainPlug: [-0.74, -5.82, -3.4] } },
    ],
  },
  removeOilFilter: {
    name: 'Remove oil filter', safety: ['coldOil', 'stands', 'usedOil', 'oilSpill'],
    steps: [
      { part: 'oilFilter', do: 'Put the drain pan under the oil filter. Loosen the filter with the wrench.', tools: ['drainPan', 'filterWrench'], specs: [['Where', 'Passenger side, under the intake manifold']],
        stuck: ['Reach it through the right front wheel opening with the steering turned all the way left, or from below.', 'Turn it counterclockwise as you face the end of the filter.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], motion: { kind: 'turn', deg: 120 }, was: { oilFilter: [-1.93, -3.85, -1.4] } },
      { part: 'oilFilter', do: 'Unscrew the filter by hand and take it out with the open end up.', tools: ['rags'], specs: [['Catch', 'Rag under the filter']],
        stuck: ['The filter is full of oil. Keep a rag around it as you take it out.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], motion: { kind: 'pull', out: [[-0.45, 0, 0], [-0.5, -0.6, 0.2]] }, removes: ['oilFilter'], was: { oilFilter: [-1.93, -3.85, -1.4] } },
      { part: 'oilCooler', do: 'Check that the old O-ring came off with the filter. Wipe the mounting surface clean.', tools: ['rags'], specs: [['Where', 'Face of the oil cooler']], label: [-1.47, -3.6, -1.3],
        stuck: ['If the old O-ring is stuck to the surface, peel it off. Two O-rings leak badly.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], was: { oilCooler: [-1.29, -3.76, -1.34] } },
    ],
  },
  fitOilFilter: {
    name: 'Fit new oil filter',
    steps: [
      { part: 'oilFilter', do: 'Spread clean engine oil on the O-ring of the new filter.', tools: [], stuck: ['A thin film all the way around is enough.', 'Hold the old and new filters side by side. The O-rings must be the same size.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], motion: { kind: 'fit', out: [[-0.45, 0, 0], [-0.5, -0.6, 0.2]] }, fits: ['oilFilter'], was: { oilFilter: [-1.93, -3.85, -1.4] } },
      { part: 'oilFilter', do: 'Screw the filter on by hand until the O-ring touches.', tools: [], stuck: ['If the filter binds, take it off and start again.', 'Mark the filter with a pen so you can count the turns that follow.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], motion: { kind: 'turn', deg: -120 }, was: { oilFilter: [-1.93, -3.85, -1.4] } },
      { part: 'oilFilter', do: 'Tighten the filter another 1\u00a01/6\u00a0turns.', tools: ['filterWrench', 'torqueFt'], specs: [['Turn', '1\u00a01/6\u00a0turns after contact'], ['Torque', '8.7–11.5 ft-lb (11.7–15.7 N·m)']], stuck: ['1/6 turn is one flat of a hex nut.', 'Wipe off spilled oil now, so a new leak is easy to see.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], motion: { kind: 'turn', deg: -300 }, was: { oilFilter: [-1.93, -3.85, -1.4] } },
    ],
  },
  refillOil: {
    name: 'Refill engine oil', supplies: ['Engine oil, 4.0 qt'], safety: ['fumes', 'running', 'stands'],
    steps: [
      { part: 'valveCover', do: 'Pour the new oil into the filler opening with a funnel.', tools: ['funnel', 'rags'], specs: [['Amount', '4.0 qt'], ['Oil', '5W-20', 'check']], label: [0.65, 0.05, -0.91], stuck: ['Check that the drain plug and the oil filter are tight before you pour.', 'A high-capacity filter can take a little more. The dipstick shows it later.'], view: { from: [1.6, 3.4, 2.6], at: [0.65, 0.05, -0.91] }, was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'oilCap', do: 'Fit the oil filler cap and turn it clockwise until it stops.', tools: [], stuck: ['Wipe the rim of the opening first so the cap seals.'], fits: ['oilCap'], view: { from: [1.6, 3.4, 2.6], at: [0.65, 0.05, -0.91] }, motion: { kind: 'turn', deg: -110, lift: 0.5, fit: true }, was: { oilCap: [0.65, 0.04, -0.91] } },
      { do: 'Start the engine and let it idle. Watch the oil pressure gauge.', specs: [['Shifter', 'Neutral, parking brake set'], ['Watch', 'Oil pressure gauge']], stuck: ['Stop the engine if the pressure doesn’t rise within a few seconds.', 'Don’t rev the engine until the pressure is up.'] },
      { part: 'oilDrainPlug', do: 'Stop the engine and look for oil around the drain plug.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']], stuck: ['Keep away from the exhaust. It’s hot after a short run.', 'If it’s wet, wipe it dry and check the torque. If it still leaks, drain the oil and fit another new washer.'], view: { from: [-4.6, -8.2, -1.6], at: [-0.8, -5.75, -3.3] }, was: { oilDrainPlug: [-0.74, -5.82, -3.4] } },
      { part: 'oilFilter', do: 'Look for oil around the oil filter.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']], stuck: ['If it leaks, take the filter off and look for a second O-ring.'], view: { from: [-5.6, -7.6, -1.9], at: [-1.9, -3.85, -1.4] }, seeThrough: [...crossmemberSet, 'engineMounts', 'steeringGear'], was: { oilFilter: [-1.93, -3.85, -1.4] } },
    ],
  },
  checkOilLevel: {
    name: 'Check the oil level', safety: ['fumes', 'running'],
    steps: [
      { do: 'On level ground, warm the engine up to normal temperature. Stop it and wait 5\u00a0minutes.', specs: [['Time', '5 minutes'], ['Watch', 'Temperature gauge']], stuck: ['The oil needs the 5\u00a0minutes to run back down into the oil pan.'] },
      { part: 'dipstick', label: [1.76, 0, -3.62], do: 'Pull the dipstick out and wipe it clean.', tools: ['rags'], stuck: ['The heat shield beside it is hot. Don’t touch it.'], view: { from: [3.6, 2.6, 0.6], at: [1.75, -0.2, -3.6] }, seeThrough: ['strutBar', 'ventilationPipe'], motion: { kind: 'pull', out: [[0.02, 0.09, 0.05], [0.08, 0.45, 0.26]] }, was: { dipstick: [1.75, -0.37, -3.64] } },
      { part: 'dipstick', label: [1.76, 0, -3.62], do: 'Push the dipstick all the way in, pull it out again and read the level.', specs: [['Level', 'Between L and F']], stuck: ['Read both sides. The lower reading is the right one.'], view: { from: [3.6, 2.6, 0.6], at: [1.75, -0.2, -3.6] }, seeThrough: ['strutBar', 'ventilationPipe'], motion: { kind: 'fit', out: [[0.02, 0.09, 0.05], [0.08, 0.45, 0.26]] }, was: { dipstick: [1.75, -0.37, -3.64] } },
      { part: 'dipstick', label: [1.76, 0, -3.62], do: 'If the level is low, add a little oil and check again. Then push the dipstick all the way in.', tools: ['funnel'], specs: [['Level', 'Between L and F']], stuck: ['Wait a minute after adding oil before you check.', 'Don’t fill above F.'], view: { from: [3.6, 2.6, 0.6], at: [1.75, -0.2, -3.6] }, seeThrough: ['strutBar', 'ventilationPipe'], was: { dipstick: [1.75, -0.37, -3.64] } },
      { do: 'Pour the used oil into a sealed container. Take it and the old filter to a recycling point.', specs: [['Next change', '5,000 miles']], stuck: ['Many auto parts stores take used oil and filters.', 'Change the oil every 3,000 miles in severe use.'] },
    ],
  },

  checkEngineOil: {
    name: 'Check engine oil',
    steps: [
      { part: 'dipstick', do: 'Check the engine oil level.', tools: ['rags'], specs: [['Level', 'Between L and F'], ['Wait', '5 minutes after the engine stops']], stuck: ['Wipe the dipstick, push it all the way in, then pull it out and read it.'], label: [1.76, 0, -3.62], view: { from: [3.6, 2.6, 0.6], at: [1.75, -0.2, -3.6] }, seeThrough: ['strutBar', 'ventilationPipe'], was: { dipstick: [1.75, -0.37, -3.64] } },
    ],
  },
  checkFront: {
    name: 'Check front of engine', safety: ['fumes', 'running'],
    steps: [
      { part: 'timingCoverUpper', with: ['timingCoverMiddle', 'timingCoverLower'], do: 'Run the engine and watch the belts and pulleys turn.', specs: [['Shifter', 'Neutral, parking brake set'], ['Look for', 'Wobble or rubbing'], ['Listen for', 'Slapping or scraping']], stuck: ['If you hear slapping or scraping, stop the engine and check the timing belt.'], label: [0.07, -2.5, 0.2], view: whole, seeThrough: open, was: { timingCoverUpper: [0.1, -1.47, -0.05] } },
      { part: 'valveCover', do: 'Stop the engine and look for oil around the valve cover and below the timing belt covers.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']], stuck: ['If the valve cover leaks, check the gasket and the bolt torque.'], view: { from: [1.6, 2.0, 4.6], at: [0.05, -0.8, -0.8] }, was: { valveCover: [0.04, -0.51, -1.98] } },
    ],
  },

  removeStrutBar: {
    name: 'Remove strut tower bar', safety: ['cold'],
    steps: [
      { part: 'coverHose', do: 'Slide the clamp back and pull the ventilation hose off the valve cover.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side of the valve cover']],
        stuck: ['Twist the hose to break it loose before you pull.'], view: { from: [3.4, 2.4, 1.2], at: [1.2, -0.2, -1.6] }, seeThrough: ['airPipe1', 'airHose3'], was: { coverHose: [1.36, -0.26, -2.19] } },
      { part: 'separatorDrain', do: 'Slide the clamp back and pull the oil separator drain hose off the breather pipe.', tools: ['clampPliers'], specs: [['Where', 'Passenger side, under the strut tower bar', 'check']],
        stuck: ['Follow the hose down from the bottom of the oil separator.'], view: { from: [-5.6, 2.0, -0.2], at: [-3.9, -0.7, -2.2] }, was: { separatorDrain: [-4.13, -1.24, -3.14] } },
      { part: 'strutBar', with: ['ventilationPipe', 'ventilationHose', 'separatorHose', 'oilSeparator', 'separatorDrain', 'ventBranch', 'coverHose'], do: 'Remove the bolts at both ends and lift the strut tower bar out with its pipe and oil separator.', tools: ['socket12?', 'ratchet'], specs: [['Bolts', '2 at each end']],
        stuck: ['Check that no hose is still attached before you lift.'], view: { from: [0, 5.2, 6.0], at: [0, -0.2, -2.0] }, motion: { kind: 'pull', out: [[0, 0.5, 0], [0, 2.4, 0.4]] },
        removes: ['strutBar', 'ventilationPipe', 'ventilationHose', 'separatorHose', 'oilSeparator', 'separatorDrain', 'ventBranch', 'coverHose'], was: { strutBar: [0.03, -0.04, -2.55] } },
    ],
  },
  fitStrutBar: {
    name: 'Fit strut tower bar', supplies: ['New clamps for the strut tower bar hoses'],
    steps: [
      { part: 'strutBar', with: ['ventilationPipe', 'ventilationHose', 'separatorHose', 'oilSeparator', 'separatorDrain', 'ventBranch', 'coverHose'], do: 'Set the strut tower bar in place and tighten the bolts at both ends.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '12–16 ft-lb (16–22 N·m)'], ['Bolts', '2 at each end']],
        stuck: ['Start all the bolts by hand before you tighten any of them.'], view: { from: [0, 5.2, 6.0], at: [0, -0.2, -2.0] }, motion: { kind: 'fit', out: [[0, 0.5, 0], [0, 2.4, 0.4]] },
        fits: ['strutBar', 'ventilationPipe', 'ventilationHose', 'separatorHose', 'oilSeparator', 'separatorDrain', 'ventBranch', 'coverHose'], was: { strutBar: [0.03, -0.04, -2.55] } },
      { part: 'separatorDrain', do: 'Push the drain hose onto the breather pipe and fit a new clamp.', tools: ['clampPliers'], specs: [['Where', 'Passenger side, under the strut tower bar', 'check']],
        stuck: ['Push the hose on until it stops.'], view: { from: [-5.6, 2.0, -0.2], at: [-3.9, -0.7, -2.2] }, was: { separatorDrain: [-4.13, -1.24, -3.14] } },
      { part: 'coverHose', do: 'Push the ventilation hose onto the valve cover and fit a new clamp.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side of the valve cover']],
        stuck: ['Check that the hose isn’t kinked.'], view: { from: [3.4, 2.4, 1.2], at: [1.2, -0.2, -1.6] }, seeThrough: ['airPipe1', 'airHose3'], was: { coverHose: [1.36, -0.26, -2.19] } },
    ],
  },

  removeAirPipe1: {
    name: 'Remove air pipe No. 1', needs: ['removeAirHose1'], safety: ['cold'],
    steps: [
      { part: 'airHose2', do: 'Slide both clamps back and pull air hose No. 2 off.', tools: ['clampPliers'], stuck: ['Twist each end loose before you pull.'],
        view: { from: [3.4, 1.8, 4.4], at: [2.5, -0.9, 0.9] }, motion: { kind: 'pull', out: [[0, 0.1, 0.35], [0.3, 1.6, 1.0]] }, removes: ['airHose2'], was: { airHose2: [2.52, -0.97, 1.14] } },
      { part: 'airHose3', do: 'Slide the front clamp back and twist air hose No. 3 loose on air pipe No. 1.', tools: ['clampPliers'], specs: [['Where', 'Rear end of air pipe No. 1']], stuck: ['The hose can stay on air pipe No. 2.'],
        view: { from: [4.2, 2.0, 0.6], at: [2.2, -0.5, -1.7] }, seeThrough: ['airBox', 'maf'], was: { airHose3: [2.19, -0.65, -1.92] } },
      { part: 'airHose4', do: 'Loosen the upper clamp of air hose No. 4.', tools: ['socket10?', 'ratchet'], specs: [['Where', 'Lower end of air pipe No. 1', 'check']], stuck: ['Turn the clamp until you can reach the screw.', 'If the screw has a slot, a screwdriver works too.'],
        view: { from: [4.0, 1.6, 1.6], at: [2.0, -1.4, -1.8] }, seeThrough: ['airBox', 'maf', 'airPipe1'], was: { airHose4: [2.05, -2.66, -1.1] } },
      { part: 'wastegateVent', do: 'Pull the wastegate vent hose off air pipe No. 1.', tools: ['clampPliers'], stuck: ['Hold the thin pipe with one hand so it doesn’t bend.'], view: { from: [1.6, 1.4, 3.4], at: [0.7, -0.5, 0.35] }, was: { wastegateVent: [0.62, -0.5, 0.42] } },
      { part: 'vacuumHose', label: [-0.13, -1.2, 1.75], do: 'Slide the clamp back and pull the vacuum hose off the air bypass valve.', tools: ['clampPliers'], specs: [['Where', 'Front of the air bypass valve']], stuck: ['Twist the hose, don’t pry on the valve.'], view: { from: [-0.4, 0.6, 5.0], at: [-0.1, -1.2, 1.5] }, was: { vacuumHose: [-1.18, -0.89, -1.14] } },
      { part: 'airBypassHose', do: 'Slide the clamp back and pull the air bypass hose off air pipe No. 6.', tools: ['clampPliers'], specs: [['Where', 'Passenger side end']], stuck: ['Leave the other end on the air bypass valve.'], view: { from: [-2.4, 1.0, 4.4], at: [-1.6, -1.1, 0.9] }, was: { airBypassHose: [-0.95, -1.12, 0.91] } },
      { part: 'airPipe1', do: 'Remove the 2 bolts that hold air pipe No. 1.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '2'], ['Where', 'Top and side of the pipe', 'check']], stuck: ['Feel along the bottom of the pipe to find the brackets.'], view: { from: [3.0, 2.2, 3.4], at: [1.5, -0.7, -0.4] }, was: { airPipe1: [1.28, -1.2, -0.5] } },
      { part: 'airPipe1', with: ['airBypassValve', 'airBypassHose'], do: 'Lift out air pipe No. 1 with the air bypass valve and its hose.', tools: [], stuck: ['Look for a hose clip that still holds the pipe.'],
        view: { from: [2.2, 3.4, 6.0], at: [0.7, -0.6, 0.0] }, motion: { kind: 'pull', out: [[0.25, 0.3, 0.15], [0.1, 2.0, 0.7]] }, removes: ['airPipe1', 'airBypassValve', 'airBypassHose'], was: { airPipe1: [1.28, -1.2, -0.5] } },
      { part: 'airHose4', do: 'Cover every open pipe and hose end with clean rags.', tools: ['rags'], specs: [['Air hoses', 'No. 3 and No. 4'], ['Air pipes', 'No. 3 and No. 6']], stuck: ['Anything that drops in can damage the turbocharger or the engine.', 'Count the rags so none is left inside.'], view: { from: [4.0, 1.6, 1.6], at: [2.0, -1.4, -1.8] }, seeThrough: ['airBox', 'maf'], was: { airHose4: [2.05, -2.66, -1.1] } },
    ],
  },
  fitAirPipe1: {
    name: 'Fit air pipe No. 1',
    steps: [
      { part: 'airPipe1', with: ['airBypassValve', 'airBypassHose'], do: 'Take out all the rags and set air pipe No. 1 into air hoses No. 3 and No. 4.', tools: [], stuck: ['Guide the lower end into air hose No. 4 first.'],
        view: { from: [2.2, 3.4, 6.0], at: [0.7, -0.6, 0.0] }, motion: { kind: 'fit', out: [[0.25, 0.3, 0.15], [0.1, 2.0, 0.7]] }, fits: ['airPipe1', 'airBypassValve', 'airBypassHose'], was: { airPipe1: [1.28, -1.2, -0.5] } },
      { part: 'airPipe1', do: 'Tighten the 2 bolts that hold air pipe No. 1.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.8–10.8 N·m)'], ['Bolts', '2'], ['Where', 'Top and side of the pipe', 'check']], stuck: ['Start both bolts by hand first.'], view: { from: [3.0, 2.2, 3.4], at: [1.5, -0.7, -0.4] }, was: { airPipe1: [1.28, -1.2, -0.5] } },
      { part: 'airHose4', do: 'Tighten the upper clamp of air hose No. 4.', tools: ['socket10?', 'torqueIn'], manual: [2282], specs: [['Torque', 'About 43 in-lb (4.9 N·m)'], ['Where', 'Lower end of air pipe No. 1', 'check']], stuck: ['Check that the hose sits square on the pipe.'],
        view: { from: [4.0, 1.6, 1.6], at: [2.0, -1.4, -1.8] }, seeThrough: ['airBox', 'maf', 'airPipe1'], was: { airHose4: [2.05, -2.66, -1.1] } },
      { part: 'airHose3', do: 'Push air hose No. 3 onto air pipe No. 1 and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Rear end of air pipe No. 1']], stuck: ['Set the clamp where the old mark is on the hose.'], view: { from: [4.2, 2.0, 0.6], at: [2.2, -0.5, -1.7] }, seeThrough: ['airBox', 'maf'], was: { airHose3: [2.19, -0.65, -1.92] } },
      { part: 'wastegateVent', do: 'Push the wastegate vent hose onto air pipe No. 1.', tools: ['clampPliers'], stuck: ['Push it on until it stops.'], view: { from: [1.6, 1.4, 3.4], at: [0.7, -0.5, 0.35] }, was: { wastegateVent: [0.62, -0.5, 0.42] } },
      { part: 'airBypassHose', do: 'Push the air bypass hose onto air pipe No. 6 and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Passenger side end']], stuck: ['Check that the hose isn’t twisted.'], view: { from: [-2.4, 1.0, 4.4], at: [-1.6, -1.1, 0.9] }, was: { airBypassHose: [-0.95, -1.12, 0.91] } },
      { part: 'vacuumHose', label: [-0.13, -1.2, 1.75], do: 'Push the vacuum hose onto the air bypass valve and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Front of the air bypass valve']], stuck: ['Push it on until it stops.'], view: { from: [-0.4, 0.6, 5.0], at: [-0.1, -1.2, 1.5] }, was: { vacuumHose: [-1.18, -0.89, -1.14] } },
      { part: 'airHose2', do: 'Push air hose No. 2 onto both pipes and set its clamps.', tools: ['clampPliers'], stuck: ['Fit the air pipe No. 1 end first.'], view: { from: [3.4, 1.8, 4.4], at: [2.5, -0.9, 0.9] }, motion: { kind: 'fit', out: [[0, 0.1, 0.35], [0.3, 1.6, 1.0]] }, fits: ['airHose2'], was: { airHose2: [2.52, -0.97, 1.14] } },
    ],
  },

  loosenPumpPulley: {
    name: 'Loosen water pump pulley', needs: ['removePsBelt'],
    steps: [
      { part: 'waterPumpPulleyBolts', do: 'Loosen the 3 water pump pulley bolts half a turn.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '3']], stuck: ['Do this while the alternator belt is still tight. The belt keeps the pulley from turning.'], view: middle, seeThrough: hoses, was: { waterPumpPulleyBolts: [0.08, -3.01, 0.45] } },
    ],
  },
  disconnectRadiatorHoses: {
    name: 'Disconnect coolant hoses', needs: ['drainCoolant'], safety: ['coolant'],
    steps: [
      { part: 'upperRadiatorHose', do: 'Loosen both clamps and take off the upper radiator hose.', tools: ['flat', 'rags'], specs: [['Catch', 'Rag under each end']], stuck: ['Twist the hose to break it loose before you pull.'], view: { from: [-1.2, 1.2, 5.8], at: [-1.5, -1.7, 1.6] }, motion: { kind: 'pull', out: [[0, 0.2, 0.1], [-0.2, 1.8, 0.6]] }, removes: ['upperRadiatorHose'], was: { upperRadiatorHose: [-1.67, -1.63, 1.72] } },
      { part: 'bypassHose', with: ['upperClamp'], do: 'Slide the upper clamp back and pull the bypass hose off the coolant tee.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side of the coolant tee']], stuck: ['Leave the lower end on.'], view: { from: [1.15, 0.55, 3.7], at: [0.72, -2.25, 0.55] }, was: { bypassHose: [0.83, -2.74, 0.54] } },
      { part: 'throttleHose', with: ['throttleClampFront'], do: 'Slide the front clamp back and pull the throttle body coolant hose off the coolant tee.', tools: ['clampPliers'], specs: [['Where', 'Under the coolant tee']], stuck: ['Leave the end at the throttle body on.'], view: { from: [0.7, 0.4, 3.9], at: [0.3, -2.4, 0.75] }, seeThrough: ['radiator', 'radiatorCap', 'fans'], was: { throttleHose: [-0.78, -1.89, 0.75] } },
    ],
  },
  connectRadiatorHoses: {
    name: 'Connect coolant hoses',
    steps: [
      { part: 'throttleHose', with: ['throttleClampFront'], do: 'Push the throttle body coolant hose onto the coolant tee and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Under the coolant tee']], stuck: ['Turn the clamp so the tabs clear the water pump pulley.'], view: { from: [0.7, 0.4, 3.9], at: [0.3, -2.4, 0.75] }, seeThrough: ['radiator', 'radiatorCap', 'fans'], was: { throttleHose: [-0.78, -1.89, 0.75] } },
      { part: 'bypassHose', with: ['upperClamp'], do: 'Push the bypass hose onto the coolant tee and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side of the coolant tee']], stuck: ['Push the hose on until it stops.'], view: { from: [1.15, 0.55, 3.7], at: [0.72, -2.25, 0.55] }, was: { bypassHose: [0.83, -2.74, 0.54] } },
      { part: 'upperRadiatorHose', do: 'Fit the upper radiator hose and tighten both clamps.', tools: ['flat'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Tighten until the hose just starts to bulge beside the clamp.'], view: { from: [-1.2, 1.2, 5.8], at: [-1.5, -1.7, 1.6] }, motion: { kind: 'fit', out: [[0, 0.2, 0.1], [-0.2, 1.8, 0.6]] }, fits: ['upperRadiatorHose'], was: { upperRadiatorHose: [-1.67, -1.63, 1.72] } },
    ],
  },

  removeCoilsPlugs: {
    name: 'Remove coils and spark plugs', safety: ['battery', 'cold', 'openEngine', 'stands'],
    steps: [
      { part: 'coils', do: 'Unplug both ignition coils.', tools: [], specs: [['Connectors', '2']], stuck: ['Press the tab on the connector, then pull on the connector and not on the wires.'], view: { from: [0.6, 3.0, 1.6], at: [0.1, -0.1, -2.6] }, was: { coils: [0.18, -0.53, -2.7] } },
      { part: 'coils', with: ['coilBolts'], do: 'Remove the coil bolts and pull the coils and leads straight up.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '4'], ['Leads', '4 spark plugs']], stuck: ['Twist each plug cap half a turn before you pull.', 'Number the leads so they go back in the same places.'], view: { from: [0.6, 3.6, 2.2], at: [0.1, 0.1, -2.6] }, motion: { kind: 'pull', out: [[0, 0.4, 0], [0, 1.5, 0.2]] }, removes: ['coils', 'coilBolts'], was: { coils: [0.18, -0.53, -2.7] } },
      { part: 'valveCover', do: 'Blow the dirt out of the four spark plug holes, then remove the spark plugs.', tools: ['sparkSocket?', 'extension', 'ratchet'], specs: [['Plugs', '4']], label: [0.1, -0.2, -2.6], stuck: ['Keep the socket square on the plug so the plug doesn’t crack.', 'With the plugs out, the engine turns easily by hand.'], view: { from: [0.6, 3.4, 1.6], at: [0.1, -0.2, -2.6] }, was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'crankSensor', do: 'Unplug the crankshaft position sensor.', tools: [], specs: [['Where', 'Driver’s side of the timing belt cover']], stuck: ['Don’t pull hard on the sensor wire.'], view: { from: [2.0, -0.6, 3.2], at: [1.0, -1.9, 0.3] }, seeThrough: ['airHose2'], was: { crankSensor: [1.01, -1.97, 0.31] } },
      { part: 'crankSensorBody', with: ['crankSensorBolt'], do: 'Remove the sensor bolt and take the sensor off.', tools: ['socket10?', 'ratchet'], specs: [['Where', 'Beside the crankshaft pulley', 'check']], stuck: ['Reach it from under the car.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.45], [0.1, 0.5, 1.0]] }, removes: ['crankSensorBody', 'crankSensorBolt'], was: { crankSensorBody: [0.89, -3.27, 0.1] } },
    ],
  },
  fitCoilsPlugs: {
    name: 'Fit coils and spark plugs', safety: ['stands'],
    steps: [
      { part: 'crankSensorBody', with: ['crankSensorBolt'], do: 'Fit the crankshaft position sensor and leave its bolt loose.', tools: [], specs: [['Where', 'Beside the crankshaft pulley', 'check']], stuck: ['The sensor must still slide so you can set the gap.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: [[0, 0, 0.45], [0.1, 0.5, 1.0]] }, fits: ['crankSensorBody', 'crankSensorBolt'], was: { crankSensorBody: [0.89, -3.27, 0.1] } },
      { part: 'crankSensorPlate', do: 'Set the gap between the sensor and a projection on the sensor plate.', tools: ['feeler'], specs: [['Gap', '0.020–0.059 in (0.5–1.5 mm)']], stuck: ['Turn the crankshaft clockwise until a projection faces the sensor.'], view: crank, seeThrough: [...pump, 'crankPulley', 'crankPulleyBolts'], was: { crankSensorPlate: [0.07, -4.45, 0.31] } },
      { part: 'crankSensorBolt', do: 'Tighten the sensor bolt.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.9–10.7 N·m)']], stuck: ['Hold the sensor still while you tighten.'], view: crank, seeThrough: pump, was: { crankSensorBolt: [0.84, -4.28, -0.02] } },
      { part: 'crankSensorPlate', do: 'Turn the crankshaft clockwise and check the gap at all four projections.', tools: ['socket21?', 'ratchet', 'feeler'], specs: [['Gap', '0.020–0.059 in (0.5–1.5 mm)'], ['Projections', '4']], stuck: ['If one gap is wrong, set the sensor again.', 'If the gaps can’t all be right, the plate or the sensor has to be replaced.'], view: crank, seeThrough: [...pump, 'crankPulley', 'crankPulleyBolts'], was: { crankSensorPlate: [0.07, -4.45, 0.31] } },
      { part: 'crankSensor', do: 'Plug in the crankshaft position sensor.', tools: [], specs: [['Where', 'Driver’s side of the timing belt cover']], stuck: ['Push until the connector clicks.'], view: { from: [2.0, -0.6, 3.2], at: [1.0, -1.9, 0.3] }, seeThrough: ['airHose2'], was: { crankSensor: [1.01, -1.97, 0.31] } },
      { part: 'valveCover', do: 'Screw in the four spark plugs by hand, then tighten them.', tools: ['feeler', 'sparkSocket?', 'extension', 'torqueFt'], manual: [5569], specs: [['Torque', '11–16 ft-lb (15–22 N·m)'], ['Gap', '0.028–0.031 in']], label: [0.1, -0.2, -2.6], stuck: ['Stop if a plug turns hard at the start. Back it out and try again.'], view: { from: [0.6, 3.4, 1.6], at: [0.1, -0.2, -2.6] }, was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'coils', with: ['coilBolts'], do: 'Push the coils and leads onto the spark plugs and tighten the coil bolts.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.9–10.7 N·m)'], ['Bolts', '4']], stuck: ['Push each plug cap down until it seats.'], view: { from: [0.6, 3.6, 2.2], at: [0.1, 0.1, -2.6] }, motion: { kind: 'fit', out: [[0, 0.4, 0], [0, 1.5, 0.2]] }, fits: ['coils', 'coilBolts'], was: { coils: [0.18, -0.53, -2.7] } },
      { part: 'coils', do: 'Plug in both ignition coils.', tools: [], specs: [['Connectors', '2']], stuck: ['Push until each connector clicks.'], view: { from: [0.6, 3.0, 1.6], at: [0.1, -0.1, -2.6] }, was: { coils: [0.18, -0.53, -2.7] } },
    ],
  },

  removeValveCover: {
    name: 'Remove valve cover', needs: ['removeStrutBar', 'removeAirPipe1', 'removeCoilsPlugs'], safety: ['cold', 'openEngine'],
    steps: [
      { part: 'pcvValve', with: ['pcvHose'], do: 'Pull the PCV valve out of the valve cover with its hose attached.', tools: [], specs: [['Where', 'Passenger side of the valve cover']], stuck: ['Twist the valve while you pull it out of its rubber seal.'], view: { from: [-2.6, 2.6, 0.6], at: [-1.1, -0.3, -2.4] }, was: { pcvValve: [-1.15, -0.3, -2.34] } },
      { part: 'wastegateTee', with: ['wastegatePressure', 'wastegateActuator', 'wastegateValve'], do: 'Pull the wastegate hoses off air pipe No. 6 and the wastegate actuator.', tools: ['clampPliers'], specs: [['Tag', 'Each hose, so it goes back in place']], stuck: ['Leave the third hose on the solenoid valve.'], view: { from: [0.5, 2.4, 1.6], at: [0.45, -1.0, 0.6] }, was: { wastegateTee: [0.51, -1.08, 0.9] } },
      { part: 'wastegateSolenoid', do: 'Unplug the wastegate solenoid valve and move the wiring off the valve cover.', tools: [], specs: [['Where', 'Front of the valve cover']], stuck: ['Press the tab on the connector, then pull on the connector and not on the wires.'], view: { from: [0.8, 1.4, 3.2], at: [0.2, -0.3, 0.2] }, was: { wastegateSolenoid: [0.02, -0.65, 0.4] } },
      { part: 'valveCover', do: 'Loosen the 11 valve cover bolts a little at a time, then take them out.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '11']], stuck: ['Start at the ends and work toward the middle.', '4 bolts are on each side and 3 are down the middle.'], view: { from: [0.4, 3.8, 2.6], at: [0.05, -0.3, -2.0] }, was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'valveCover', with: ['valveCoverGasket', 'wastegateSolenoid', 'wastegateSolenoidBolt', 'oilCap', 'wastegateTee', 'wastegatePressure', 'wastegateActuator', 'wastegateValve', 'wastegateVent'], do: 'Lift the valve cover off with its gasket.', tools: [], stuck: ['Tap the side of the cover with a rubber mallet to break it loose.', 'Don’t pry between the cover and the head.'], view: { from: [0.8, 3.6, 5.2], at: [0.05, -0.3, -1.4] }, motion: { kind: 'pull', out: [[0, 0.5, 0], [0, 2.4, 0.3]] },
        removes: ['valveCover', 'valveCoverGasket', 'wastegateSolenoid', 'wastegateSolenoidBolt', 'oilCap', 'wastegateTee', 'wastegatePressure', 'wastegateActuator', 'wastegateValve', 'wastegateVent'], was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'cylinderHead', do: 'Cover the open cylinder head with a clean, lint-free cloth.', tools: ['rags'], stuck: ['Keep the cloth away from the camshaft sprockets.'], view: { from: [0.8, 3.0, 3.6], at: [0.05, -0.8, -1.8] }, was: { cylinderHead: [0, -1.3, -2.37] } },
    ],
  },
  fitValveCover: {
    name: 'Fit valve cover', supplies: ['Silicone sealant for engines'],
    steps: [
      { part: 'cylinderHead', do: 'Take off the cloth. Wipe the old sealant and oil off the cylinder head and the valve cover.', tools: ['scraper', 'rags'], stuck: ['The groove in the valve cover must be clean and dry too.'], view: { from: [0.8, 3.0, 3.6], at: [0.05, -0.8, -1.8] }, was: { cylinderHead: [0, -1.3, -2.37] } },
      { part: 'valveCoverGasket', do: 'Press the new gasket into the groove in the valve cover.', specs: [['Part number', 'BP8J-10-235']], stuck: ['Go all the way around and check that no part of the gasket stands up.'], fits: ['valveCoverGasket'], view: { from: [0.8, 3.0, 3.6], at: [0.05, -0.8, -1.8] }, was: { valveCoverGasket: [0.1, -0.7, -2.2] } },
      { part: 'cylinderHead', do: 'Put silicone sealant on the cylinder head beside both front camshaft caps and the rear cap on the driver’s side.', specs: [['Where', 'Where the caps meet the head']], stuck: ['A small dab in each corner is enough.'], view: { from: [0.8, 3.0, 3.6], at: [0.05, -0.8, -1.8] }, was: { cylinderHead: [0, -1.3, -2.37] } },
      { part: 'valveCover', with: ['valveCoverGasket', 'wastegateSolenoid', 'wastegateSolenoidBolt', 'oilCap', 'wastegateTee', 'wastegatePressure', 'wastegateActuator', 'wastegateValve', 'wastegateVent'], do: 'Set the valve cover on and start all 11 bolts by hand.', tools: [], specs: [['Bolts', '11']], stuck: ['Check that no hose or wire is caught under the cover.'], view: { from: [0.8, 3.6, 5.2], at: [0.05, -0.3, -1.4] }, motion: { kind: 'fit', out: [[0, 0.5, 0], [0, 2.4, 0.3]] },
        fits: ['valveCover', 'wastegateSolenoid', 'wastegateSolenoidBolt', 'oilCap', 'wastegateTee', 'wastegatePressure', 'wastegateActuator', 'wastegateValve', 'wastegateVent'], was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'valveCover', do: 'Tighten the bolts in two or three rounds.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '44–78 in-lb (5.0–8.8 N·m)'], ['1st', 'Middle row: center, then front'], ['2nd', 'Driver’s side: front to rear'], ['3rd', 'Middle row: rear'], ['4th', 'Passenger side: rear to front'], ['5th', 'Middle row again: front, center, rear']], stuck: ['Overtightening makes the cover leak.'], view: { from: [0.4, 3.8, 2.6], at: [0.05, -0.3, -2.0] }, was: { valveCover: [0.04, -0.51, -1.98] } },
      { part: 'wastegateSolenoid', do: 'Plug in the wastegate solenoid valve and put the wiring back.', tools: [], specs: [['Where', 'Front of the valve cover']], stuck: ['Push until the connector clicks.'], view: { from: [0.8, 1.4, 3.2], at: [0.2, -0.3, 0.2] }, was: { wastegateSolenoid: [0.02, -0.65, 0.4] } },
      { part: 'wastegateTee', with: ['wastegatePressure', 'wastegateActuator', 'wastegateValve'], do: 'Push the wastegate hoses onto air pipe No. 6 and the wastegate actuator.', tools: ['clampPliers'], stuck: ['A hose left off lets boost rise too high.'], view: { from: [0.5, 2.4, 1.6], at: [0.45, -1.0, 0.6] }, was: { wastegateTee: [0.51, -1.08, 0.9] } },
      { part: 'pcvValve', with: ['pcvHose'], do: 'Push the PCV valve back into the valve cover.', tools: [], specs: [['Where', 'Passenger side of the valve cover']], stuck: ['Wet the rubber seal with a little oil if the valve won’t go in.'], view: { from: [-2.6, 2.6, 0.6], at: [-1.1, -0.3, -2.4] }, was: { pcvValve: [-1.15, -0.3, -2.34] } },
    ],
  },

  removeFrontPulleys: {
    name: 'Remove pulleys', needs: ['removeAltBelt', 'loosenPumpPulley'], safety: ['battery', 'stands'],
    steps: [
      { part: 'waterPumpPulley', with: ['waterPumpPulleyBolts'], do: 'Remove the 3 bolts and take off the water pump pulley.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '3']], stuck: ['Hold the pulley with a strap wrench if it turns.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: pumpPulley }, removes: ['waterPumpPulley', 'waterPumpPulleyBolts'], was: { waterPumpPulley: [0.07, -2.94, 0.45] } },
      { part: 'crankPulleyBolts', do: 'Remove the 4 small bolts from the crankshaft pulley.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '4']], stuck: ['Leave the large center bolt in for now.', 'Hold the center bolt with a wrench if the pulley turns.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.4], [0, 0.3, 1.3]] }, removes: ['crankPulleyBolts'], was: { crankPulleyBolts: [0.07, -4.45, 0.51] } },
      { part: 'crankPulley', do: 'Pull the crankshaft pulley off.', tools: [], stuck: ['Tap the back of the pulley with a rubber mallet if it’s stuck.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.4, 1.6) }, removes: ['crankPulley'], was: { crankPulley: [0.07, -4.45, 0.55] } },
      { part: 'crankSensorPlate', do: 'Mark the front of the sensor plate and take it off.', tools: ['paintMarker'], stuck: ['Don’t bend the plate. The crankshaft position sensor reads its rim.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.4, 1.4) }, removes: ['crankSensorPlate'], was: { crankSensorPlate: [0.07, -4.45, 0.31] } },
      { part: 'crankLockBolt', do: 'Hold the pulley boss and remove the center bolt.', tools: ['holdingTool', 'socket21?', 'breakerBar'], specs: [['Hold with', 'Mazda tool 49 D011 102']], stuck: ['Bolt the tool to the threaded holes in the boss.', 'This bolt is very tight. Use a long breaker bar.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.6], [0, 0.3, 1.25]] }, removes: ['crankLockBolt'], was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'crankBoss', do: 'Pull the pulley boss straight off the crankshaft.', tools: [], stuck: ['Work it off evenly from side to side.', 'Use a puller if it’s stuck. Don’t pry against the engine.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.3, 1.4) }, removes: ['crankBoss'], was: { crankBoss: [0.07, -4.45, 0.35] } },
    ],
  },
  fitFrontPulleys: {
    name: 'Fit pulleys', safety: ['stands'],
    steps: [
      { part: 'crankBoss', with: ['crankLockBolt'], do: 'Fit the pulley boss with its pin straight up. Fit the center bolt by hand.', tools: [], specs: [['Pin', 'Straight up']], stuck: ['Line up the slot in the boss with the key on the crankshaft.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.3, 1.4) }, fits: ['crankBoss', 'crankLockBolt'], was: { crankBoss: [0.07, -4.45, 0.35] } },
      { part: 'crankLockBolt', do: 'Hold the pulley boss and tighten the center bolt.', tools: ['holdingTool', 'socket21?', 'torqueFt'], specs: [['Torque', '116–122 ft-lb (157–166 N·m)'], ['Hold with', 'Mazda tool 49 D011 102']], stuck: ['Don’t hold the engine by the timing belt or the camshafts.'], view: turning, seeThrough: pump, motion: { kind: 'turn', deg: -60 }, was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'crankSensorPlate', do: 'Fit the sensor plate over the pin on the pulley boss, marked side out.', tools: [], stuck: ['The plate only lies flat when the pin is in its hole.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.4, 1.4) }, fits: ['crankSensorPlate'], was: { crankSensorPlate: [0.07, -4.45, 0.31] } },
      { part: 'crankPulley', do: 'Fit the crankshaft pulley over the pin.', tools: [], stuck: ['Turn the pulley until the pin and all four bolt holes line up.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.4, 1.6) }, fits: ['crankPulley'], was: { crankPulley: [0.07, -4.45, 0.55] } },
      { part: 'crankPulleyBolts', do: 'Fit the 4 pulley bolts and tighten them crosswise.', tools: ['socket10?', 'torqueFt'], specs: [['Torque', '9.1–12.6 ft-lb (12.3–17.1 N·m)'], ['Bolts', '4']], stuck: ['Hold the large center bolt with a wrench so the pulley can’t turn.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: [[0, 0, 0.4], [0, 0.3, 1.3]] }, fits: ['crankPulleyBolts'], was: { crankPulleyBolts: [0.07, -4.45, 0.51] } },
      { part: 'waterPumpPulley', with: ['waterPumpPulleyBolts'], do: 'Fit the water pump pulley and tighten its 3 bolts.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.9–10.7 N·m)'], ['Bolts', '3']], stuck: ['Hold the pulley with a strap wrench.'], view: middle, seeThrough: hoses, motion: { kind: 'fit', out: pumpPulley }, fits: ['waterPumpPulley', 'waterPumpPulleyBolts'], was: { waterPumpPulley: [0.07, -2.94, 0.45] } },
    ],
  },

  removeTimingCovers: {
    name: 'Remove timing belt covers', needs: ['removeValveCover', 'removeFrontPulleys'], safety: ['openEngine', 'stands'],
    steps: [
      { part: 'camSensor', do: 'Unplug the camshaft position sensor.', tools: [], specs: [['Where', 'Front of the upper cover, passenger side'], ['Connectors', '1']], manual: [5608], stuck: ['Press the tab on the connector, then pull on the connector and not on the wires.'], view: { from: [-1.7, 0.7, 3.2], at: [-1.0, -0.9, 0.2] }, seeThrough: hoses, was: { camSensor: [-1, -0.72, 0] } },
      { part: 'timingCoverUpper', with: ['timingCoverUpperBolts', 'camSensor', 'camSensorBolt', 'crankSensor', 'crankSensorConnectorBolt'], do: 'Remove the bolts and lift off the upper cover.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '4', 'check']], stuck: ['Keep the bolts of each cover together. They may differ in length.'], view: cams, seeThrough: [...hoses, 'engineHarness'], motion: { kind: 'pull', out: off(1.4, 1.2) }, removes: ['timingCoverUpper', 'timingCoverUpperBolts', 'camSensor', 'camSensorBolt', 'crankSensor', 'crankSensorConnectorBolt'], was: { timingCoverUpper: [0.1, -1.47, -0.05] } },
      { part: 'timingCoverMiddle', with: ['timingCoverMiddleBolts'], do: 'Remove the bolts and take off the middle cover.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '2', 'check']], stuck: ['Look for a bolt behind the coolant hoses if it won’t come off.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: [[0, 0, 0.3], [0, 1.2, 1.8]] }, removes: ['timingCoverMiddle', 'timingCoverMiddleBolts'], was: { timingCoverMiddle: [0.07, -2.82, -0.1] } },
      { part: 'timingCoverLower', with: ['timingCoverLowerBolts'], do: 'Remove the bolts and take off the lower cover.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '2', 'check']], stuck: ['Take the pulley boss off first if it’s still on the crankshaft.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.4, 1.5) }, removes: ['timingCoverLower', 'timingCoverLowerBolts'], was: { timingCoverLower: [0.05, -3.96, -0.02] } },
    ],
  },
  fitTimingCovers: {
    name: 'Fit timing belt covers',
    steps: [
      { part: 'timingCoverLower', with: ['timingCoverLowerBolts'], do: 'Fit the lower cover and start its bolts by hand.', tools: [], specs: [['Bolts', '2', 'check']], stuck: ['Check that the rubber strip sits in the edge of the cover.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.4, 1.5) }, fits: ['timingCoverLower', 'timingCoverLowerBolts'], was: { timingCoverLower: [0.05, -3.96, -0.02] } },
      { part: 'timingCoverMiddle', with: ['timingCoverMiddleBolts'], do: 'Fit the middle cover and start its bolts by hand.', tools: [], specs: [['Bolts', '2', 'check']], stuck: ['Its lower edge sits against the lower cover.'], view: middle, seeThrough: hoses, motion: { kind: 'fit', out: [[0, 0, 0.3], [0, 1.2, 1.8]] }, fits: ['timingCoverMiddle', 'timingCoverMiddleBolts'], was: { timingCoverMiddle: [0.07, -2.82, -0.1] } },
      { part: 'timingCoverUpper', with: ['timingCoverUpperBolts', 'camSensor', 'camSensorBolt', 'crankSensor', 'crankSensorConnectorBolt'], do: 'Fit the upper cover and start its bolts by hand.', tools: [], specs: [['Bolts', '4', 'check']], stuck: ['The cover must not touch the belt or the sprockets.'], view: cams, seeThrough: [...hoses, 'engineHarness'], motion: { kind: 'fit', out: off(1.4, 1.2) }, fits: ['timingCoverUpper', 'timingCoverUpperBolts', 'camSensor', 'camSensorBolt', 'crankSensor', 'crankSensorConnectorBolt'], was: { timingCoverUpper: [0.1, -1.47, -0.05] } },
      { part: 'timingCoverUpperBolts', with: ['timingCoverMiddleBolts', 'timingCoverLowerBolts'], do: 'Tighten the cover bolts in order.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.9–10.7 N·m)'], ['1st', 'Right of the water pump', 'check'], ['2nd, 3rd', 'Lower cover: left, right', 'check'], ['4th', 'Middle cover: lower left', 'check'], ['5th to 8th', 'Upper cover: top left, bottom right, top right, bottom left', 'check']], stuck: ['Left and right are as you see them from the front of the car.'], label: [0.07, -2.5, 0.2], view: whole, seeThrough: open, was: { timingCoverUpperBolts: [0.11, -1.53, -0.06] } },
      { part: 'camSensor', do: 'Plug in the camshaft position sensor.', tools: [], specs: [['Where', 'Front of the upper cover, passenger side'], ['Connectors', '1']], manual: [5608], stuck: ['Push until the connector clicks.', 'Keep the wire away from the belts.'], view: { from: [-1.7, 0.7, 3.2], at: [-1.0, -0.9, 0.2] }, seeThrough: hoses, was: { camSensor: [-1, -0.72, 0] } },
    ],
  },

  removeTimingBelt: {
    name: 'Remove timing belt', needs: ['removeTimingCovers'], safety: ['timing', 'stands'],
    steps: [
      { part: 'crankBoss', with: ['crankLockBolt'], do: 'Fit the pulley boss back on the crankshaft and snug the center bolt.', tools: ['socket21?', 'ratchet'], stuck: ['It’s only for turning the crankshaft now. It comes off again before the belt.', 'Line up the slot in the boss with the key on the crankshaft.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.3, 1.4) }, fits: ['crankBoss', 'crankLockBolt'], was: { crankBoss: [0.07, -4.45, 0.35] } },
      { part: 'crankLockBolt', do: 'Turn the crankshaft clockwise until the pin on the pulley boss points straight up.', tools: ['socket21?', 'ratchet'], specs: [['Direction', 'Clockwise, seen from the front']], stuck: ['Turn slowly and only clockwise.', 'If you go past the mark, keep going around to it.'], view: turning, seeThrough: pump, motion: { kind: 'turn', deg: -120 }, was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'camSprocketIntake', with: ['camSprocketExhaust'], do: 'Check that the marks on both camshaft sprockets line up with the slanted ribs on the plate between them.', specs: [['Where', 'Tip of each slanted rib'], ['Letters', 'E on the left, I on the right', 'check'], ['Pin', 'Straight up']], stuck: ['The right sprocket has a second mark lower down. Ignore it.', 'If the marks are nowhere near the ribs, turn the crankshaft one more full turn clockwise.', 'Take a photo of the marks.'], label: [-0.15, -1.56, 0.05], view: marks, seeThrough: [...hoses, 'engineHarness'], was: { camSprocketIntake: [-0.54, -1.36, -0.13] } },
      { part: 'crankLockBolt', do: 'Hold the pulley boss and remove the center bolt.', tools: ['holdingTool', 'socket21?', 'breakerBar'], specs: [['Hold with', 'Mazda tool 49 D011 102']], stuck: ['Check afterward that the camshaft marks still line up.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.6], [0, 0.3, 1.25]] }, removes: ['crankLockBolt'], was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'crankBoss', do: 'Pull the pulley boss straight off the crankshaft.', tools: [], stuck: ['Work it off evenly from side to side.', 'Use a puller if it’s stuck. Don’t pry against the engine.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.3, 1.4) }, removes: ['crankBoss'], was: { crankBoss: [0.07, -4.45, 0.35] } },
      { part: 'timingBelt', do: 'If you will use the belt again, draw an arrow on it to show which way it turns.', tools: ['paintMarker'], specs: [['Direction', 'Clockwise, seen from the front']], stuck: ['Replace the belt if it’s cracked, shiny, or has oil or coolant on it.'], view: whole, seeThrough: open, was: { timingBelt: [0.1, -2.78, -0.12] } },
      { part: 'tensionerBolt', do: 'Loosen the tensioner lock bolt.', tools: ['socket14?', 'ratchet'], specs: [['Where', 'Passenger side, below the cylinder head']], stuck: ['Loosen it only until the tensioner moves.'], view: middle, seeThrough: hoses, motion: { kind: 'turn', deg: 180 }, was: { tensionerBolt: [-0.72, -2.75, -0.13] } },
      { part: 'tensioner', with: ['tensionerBolt'], do: 'Push the tensioner away from the belt and tighten its lock bolt by hand.', tools: [], specs: [['Direction', 'Toward the passenger side']], stuck: ['The spring pulls against you. Hold the tensioner while you tighten the bolt.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: [[-0.05, 0, 0], [0, 0, 0]] }, was: { tensioner: [-0.71, -2.78, -0.16] } },
      { part: 'timingBelt', do: 'Slide the belt off the sprockets toward the front.', tools: [], stuck: ['Start at the camshaft sprockets.', 'Don’t twist the belt, turn it inside out or fold it tighter than 1 inch.'], view: whole, seeThrough: open, motion: { kind: 'pull', out: [[0, 0, 0.25], [0, 0, 1.6]] }, removes: ['timingBelt'], was: { timingBelt: [0.1, -2.78, -0.12] } },
    ],
  },
  removeTensioner: {
    name: 'Remove tensioner', needs: ['removeTimingBelt'], safety: ['timing'],
    steps: [
      { part: 'tensionerSpring', do: 'Unhook the tensioner spring.', tools: ['pliers'], stuck: ['Hold the spring with a rag so it can’t fly off.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: [[0, 0, 0.3], [0.2, 0.6, 1.2]] }, removes: ['tensionerSpring'], was: { tensionerSpring: [-0.15, -2.56, -0.18] } },
      { part: 'tensioner', with: ['tensionerBolt'], do: 'Remove the lock bolt and take the tensioner off.', tools: ['socket14?', 'ratchet'], stuck: ['Spin the pulley by hand. Replace the tensioner if it feels rough or loose.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: off() }, removes: ['tensioner', 'tensionerBolt'], was: { tensioner: [-0.71, -2.78, -0.16] } },
    ],
  },
  fitTensioner: {
    name: 'Fit tensioner',
    steps: [
      { part: 'tensionerSpring', do: 'Measure the length of the tensioner spring while it’s off the engine.', tools: ['ruler'], specs: [['Free length', '2.33 in (59.2 mm)']], stuck: ['Measure from the outside of one hook to the outside of the other.', 'Replace the spring if the length is different.'], fits: ['tensionerSpring'], view: middle, seeThrough: hoses, was: { tensionerSpring: [-0.15, -2.56, -0.18] } },
      { part: 'tensioner', with: ['tensionerBolt'], do: 'Fit the tensioner and start its lock bolt by hand.', tools: [], specs: [['Where', 'Passenger side, below the cylinder head']], stuck: ['Leave the bolt loose enough that the tensioner still moves.'], view: middle, seeThrough: hoses, motion: { kind: 'fit', out: off() }, fits: ['tensioner', 'tensionerBolt'], was: { tensioner: [-0.71, -2.78, -0.16] } },
      { part: 'tensionerSpring', do: 'Hook on the spring with the beveled end of its rubber sleeve on the right.', tools: ['pliers'], specs: [['Right', 'Driver’s side, seen from the front']], stuck: ['Hook one end on the tensioner arm and the other on the pin above the water pump.'], view: middle, seeThrough: hoses, was: { tensionerSpring: [-0.15, -2.56, -0.18] } },
      { part: 'tensioner', do: 'Push the tensioner all the way toward the passenger side and tighten its lock bolt by hand.', tools: [], specs: [['Spring', 'Stretched as far as it goes']], stuck: ['This leaves room to put the belt on.'], view: middle, seeThrough: hoses, was: { tensioner: [-0.71, -2.78, -0.16] } },
    ],
  },
  removeIdler: {
    name: 'Remove idler', needs: ['removeTimingBelt'], safety: ['timing'],
    steps: [
      { part: 'idler', with: ['idlerBolt'], do: 'Remove the bolt and take the idler off.', tools: ['socket14?', 'ratchet'], specs: [['Where', 'Driver’s side, below the cylinder head']], stuck: ['Spin the pulley by hand. Replace the idler if it feels rough or loose.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: [[0, 0, 0.25], [-0.8, 0.2, 1.6]] }, removes: ['idler', 'idlerBolt'], was: { idler: [0.86, -2.75, -0.16] } },
    ],
  },
  fitIdler: {
    name: 'Fit idler',
    steps: [
      { part: 'idler', with: ['idlerBolt'], do: 'Fit the idler and tighten its bolt.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '28–38 ft-lb (38–51 N·m)'], ['Where', 'Driver’s side, below the cylinder head']], stuck: ['The pulley must spin freely after you tighten the bolt.'], view: middle, seeThrough: hoses, motion: { kind: 'fit', out: [[0, 0, 0.25], [-0.8, 0.2, 1.6]] }, fits: ['idler', 'idlerBolt'], was: { idler: [0.86, -2.75, -0.16] } },
    ],
  },
  fitTimingBelt: {
    name: 'Fit timing belt', safety: ['timing'],
    steps: [
      { part: 'crankSprocket', do: 'Check that the mark on the crankshaft sprocket lines up with the mark on the engine at the top.', specs: [['Mark', 'Straight up']], stuck: ['If it’s off by a few degrees, fit the pulley boss and center bolt and turn the crankshaft back to the mark.', 'Wipe the sprockets clean. Oil shortens the life of the belt.'], view: crank, seeThrough: pump, was: { crankSprocket: [0.07, -4.45, -0.12] } },
      { part: 'camSprocketIntake', with: ['camSprocketExhaust'], do: 'Check that both camshaft sprocket marks still line up with the slanted ribs.', specs: [['Where', 'Tip of each slanted rib'], ['Letters', 'E on the left, I on the right', 'check']], stuck: ['The right sprocket has a second mark lower down. Ignore it.', 'If a sprocket moved a few degrees, turn it back with a wrench. Never turn it farther.'], label: [-0.15, -1.56, 0.05], view: marks, seeThrough: [...hoses, 'engineHarness'], was: { camSprocketIntake: [-0.54, -1.36, -0.13] } },
      { part: 'timingBelt', do: 'Fit the belt onto the crankshaft sprocket, past the idler, over both camshaft sprockets and down past the tensioner.', specs: [['Order', 'Crankshaft, idler, exhaust, intake, tensioner'], ['Keep tight', 'Idler side and between the camshafts']], stuck: ['If you use the old belt, point its arrow clockwise.', 'All the slack belongs on the tensioner side.'], view: whole, seeThrough: open, motion: { kind: 'fit', out: [[0, 0, 0.25], [0, 0, 1.6]] }, fits: ['timingBelt'], was: { timingBelt: [0.1, -2.78, -0.12] } },
      { part: 'camSprocketExhaust', with: ['camSprocketIntake', 'crankSprocket'], do: 'Check all three marks again.', specs: [['Camshafts', 'Marks on the slanted ribs'], ['Crankshaft', 'Mark straight up']], stuck: ['If one mark is off by a tooth, take the belt off and fit it again.'], label: [0.39, -1.56, 0.05], view: whole, seeThrough: open, was: { camSprocketExhaust: [0.74, -1.36, -0.13] } },
    ],
  },
  setBeltTension: {
    name: 'Set timing belt tension', needs: ['fitTimingBelt'], safety: ['stands'],
    steps: [
      { part: 'crankBoss', with: ['crankLockBolt'], do: 'Fit the pulley boss with its pin straight up. Fit the center bolt and snug it.', tools: ['holdingTool', 'socket21?', 'ratchet'], specs: [['Pin', 'Straight up']], stuck: ['Line up the slot in the boss with the key on the crankshaft.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.3, 1.4) }, fits: ['crankBoss', 'crankLockBolt'], was: { crankBoss: [0.07, -4.45, 0.35] } },
      { part: 'crankLockBolt', do: 'Turn the crankshaft clockwise 1 and 5/6 turns.', tools: ['socket21?', 'ratchet'], specs: [['Line up', 'Mark on the crankshaft sprocket'], ['With', 'Tension mark on the engine'], ['Where', 'Left of the crankshaft, about 60° from the top']], stuck: ['Turn slowly. Stop if you feel hard resistance and check the marks.', 'If you go past the mark, turn two more full turns clockwise and stop at it. One turn isn’t enough.'], view: turning, seeThrough: pump, motion: { kind: 'turn', deg: -300 }, was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'crankLockBolt', do: 'Hold the pulley boss and remove the center bolt.', tools: ['holdingTool', 'socket21?', 'breakerBar'], specs: [['Hold with', 'Mazda tool 49 D011 102']], stuck: ['Don’t let the crankshaft turn.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.6], [0, 0.3, 1.25]] }, removes: ['crankLockBolt'], was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'crankBoss', do: 'Pull the pulley boss straight off the crankshaft.', tools: [], stuck: ['It hides the mark on the crankshaft sprocket.', 'Work it off evenly from side to side.', 'Use a puller if it’s stuck. Don’t pry against the engine.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.3, 1.4) }, removes: ['crankBoss'], was: { crankBoss: [0.07, -4.45, 0.35] } },
      { part: 'crankSprocket', do: 'Check that the mark on the crankshaft sprocket lines up with the tension mark on the engine.', specs: [['Where', 'Left of the crankshaft, about 60° from the top']], manual: [6484], stuck: ['If it’s off, fit the pulley boss and center bolt again and turn two more full turns clockwise, up to the mark.'], view: crank, seeThrough: pump, was: { crankSprocket: [0.07, -4.45, -0.12] } },
      { part: 'tensionerBolt', do: 'Loosen the tensioner lock bolt and let the spring pull the tensioner against the belt.', tools: ['socket14?', 'ratchet'], specs: [['Tension', 'Spring only']], stuck: ['Don’t push or pry on the tensioner.'], view: middle, seeThrough: hoses, motion: { kind: 'turn', deg: 180 }, was: { tensionerBolt: [-0.72, -2.75, -0.13] } },
      { part: 'tensionerBolt', do: 'Tighten the tensioner lock bolt.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '28–38 ft-lb (38–51 N·m)']], stuck: ['The tensioner must not move with the bolt. If it does, loosen the bolt and start again.'], view: middle, seeThrough: hoses, motion: { kind: 'turn', deg: -180 }, was: { tensionerBolt: [-0.72, -2.75, -0.13] } },
      { part: 'crankBoss', with: ['crankLockBolt'], do: 'Fit the pulley boss again. Fit the center bolt and snug it.', tools: ['holdingTool', 'socket21?', 'ratchet'], stuck: ['Line up the slot in the boss with the key on the crankshaft.'], view: crank, seeThrough: pump, motion: { kind: 'fit', out: off(0.3, 1.4) }, fits: ['crankBoss', 'crankLockBolt'], was: { crankBoss: [0.07, -4.45, 0.35] } },
      { part: 'crankLockBolt', do: 'Turn the crankshaft clockwise 2 and 1/6 turns.', tools: ['socket21?', 'ratchet'], specs: [['Stop at', 'Pin on the pulley boss straight up']], stuck: ['Stop if you feel hard resistance. The belt may be a tooth off.', 'If you go past the pin position, turn two more full turns clockwise and stop at it.'], view: turning, seeThrough: pump, motion: { kind: 'turn', deg: -300 }, was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'camSprocketIntake', with: ['camSprocketExhaust'], do: 'Check that both camshaft sprocket marks line up with the slanted ribs.', specs: [['Where', 'Tip of each slanted rib'], ['Letters', 'E on the left, I on the right', 'check'], ['Pin', 'Straight up']], stuck: ['The right sprocket has a second mark lower down. Ignore it.', 'If a mark is off, don’t go on. Take the belt off and fit it again.'], label: [-0.15, -1.56, 0.05], view: marks, seeThrough: [...hoses, 'engineHarness'], was: { camSprocketIntake: [-0.54, -1.36, -0.13] } },
      { part: 'timingBelt', do: 'Press the belt down halfway between the camshaft sprockets. Measure how far it moves.', tools: ['ruler'], specs: [['Deflection', '0.34–0.45 in (8.5–11.5 mm)'], ['Force', '22\u00a0lb']], stuck: ['Lay a straightedge across both sprockets and measure from it.', 'If it’s out of range, set the tension again. Start from the step with 1 and 5/6 turns.'], view: cams, seeThrough: [...hoses, 'engineHarness'], was: { timingBelt: [0.1, -2.78, -0.12] } },
      { part: 'crankLockBolt', do: 'Hold the pulley boss and remove the center bolt.', tools: ['holdingTool', 'socket21?', 'breakerBar'], specs: [['Hold with', 'Mazda tool 49 D011 102']], stuck: ['Don’t let the crankshaft turn.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.6], [0, 0.3, 1.25]] }, removes: ['crankLockBolt'], was: { crankLockBolt: [0.07, -4.45, 0.28] } },
      { part: 'crankBoss', do: 'Pull the pulley boss straight off the crankshaft.', tools: [], stuck: ['The lower timing belt cover doesn’t fit over the boss.', 'Work it off evenly from side to side.', 'Use a puller if it’s stuck. Don’t pry against the engine.'], view: crank, seeThrough: pump, motion: { kind: 'pull', out: off(0.3, 1.4) }, removes: ['crankBoss'], was: { crankBoss: [0.07, -4.45, 0.35] } },
    ],
  },

  removeAirCleaner: {
    name: 'Remove air cleaner', needs: ['removeAirHose1'],
    steps: [
      { part: 'maf', do: 'Unplug the MAF sensor and the intake air temperature sensor on the air cleaner.', tools: [], specs: [['Connectors', '2']], stuck: ['Press the tab on the connector, then pull on the connector and not on the wires.'], view: { from: [4.4, 2.0, 3.0], at: [3.5, -0.6, -0.4] }, was: { maf: [3.26, -0.98, -0.01] } },
      { part: 'airBox', with: ['maf', 'mafSensorBolts', 'iatSensor1', 'airBoxBolt', 'airBoxNut'], do: 'Remove the mounting bolt and nut and lift the air cleaner out with the MAF sensor.', tools: ['socket12?', 'ratchet'], specs: [['Fasteners', '1 bolt, 1 nut'], ['Where', 'Base of the air cleaner', 'check']], stuck: ['Pull it off the fresh-air duct before you lift.'], view: { from: [4.8, 3.2, 3.8], at: [3.6, -0.8, -1.0] }, motion: { kind: 'pull', out: [[-0.2, 0.3, 0], [0, 2.2, 0.4]] }, removes: ['airBox', 'maf', 'mafSensorBolts', 'iatSensor1', 'airBoxBolt', 'airBoxNut'], was: { airBox: [3.95, -1.66, -0.79] } },
    ],
  },
  fitAirCleaner: {
    name: 'Fit air cleaner',
    steps: [
      { part: 'airBox', with: ['maf', 'mafSensorBolts', 'iatSensor1', 'airBoxBolt', 'airBoxNut'], do: 'Set the air cleaner in place and tighten its mounting bolt and nut.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '14–16 ft-lb (19–22 N·m)'], ['Where', 'Base of the air cleaner', 'check'], ['Fasteners', '1 bolt, 1 nut']], stuck: ['Push it onto the fresh-air duct first.'], view: { from: [4.8, 3.2, 3.8], at: [3.6, -0.8, -1.0] }, motion: { kind: 'fit', out: [[-0.2, 0.3, 0], [0, 2.2, 0.4]] }, fits: ['airBox', 'maf', 'mafSensorBolts', 'iatSensor1', 'airBoxBolt', 'airBoxNut'], was: { airBox: [3.95, -1.66, -0.79] } },
      { part: 'maf', do: 'Plug in the MAF sensor and the intake air temperature sensor.', tools: [], specs: [['Connectors', '2']], stuck: ['Push until each connector clicks.'], view: { from: [4.4, 2.0, 3.0], at: [3.5, -0.6, -0.4] }, was: { maf: [3.26, -0.98, -0.01] } },
    ],
  },
  removeHeatShield: {
    name: 'Remove exhaust heat shield', needs: ['removeAirCleaner', 'removeAirPipe1'], supplies: ['Penetrating oil'], safety: ['cold'],
    steps: [
      { part: 'airHose3', do: 'Slide the lower clamp back and pull air hose No. 3 off air pipe No. 2.', tools: ['clampPliers'], specs: [['Where', 'Above the turbocharger']], stuck: ['Move the windshield washer tank aside if you need more room.'], view: { from: [4.8, 1.8, 0.4], at: [2.1, -1.4, -2.3] }, motion: { kind: 'pull', out: [[0, 0.4, 0], [0.4, 1.9, 0.2]] }, removes: ['airHose3'], was: { airHose3: [2.19, -0.65, -1.92] } },
      { part: 'airPipe2', do: 'Remove the bolts and take off air pipe No. 2 with its gasket.', tools: ['torx45?', 'ratchet'], specs: [['Bolts', '2'], ['Where', 'Turbocharger outlet']], stuck: ['If the bolts have a hex head, try a 12 mm socket.', 'Spray the bolts with penetrating oil and wait 10 minutes.', 'Cover the open turbocharger outlet with a clean rag.'], view: { from: [4.8, 1.8, 0.4], at: [2.1, -1.4, -2.3] }, motion: { kind: 'pull', out: [[0.3, 0.2, 0], [0.9, 1.9, 0.2]] }, removes: ['airPipe2'], was: { airPipe2: [2.2, -1.73, -1.92] } },
      { part: 'airHose4', do: 'Loosen the lower clamp and pull air hose No. 4 off the turbocharger.', tools: ['socket10?', 'ratchet'], specs: [['Where', 'Turbocharger inlet']], stuck: ['Cover the open turbocharger inlet with a clean rag.'], view: { from: [4.8, 1.8, 0.4], at: [2.1, -1.4, -2.3] }, motion: { kind: 'pull', out: [[0.1, 0.4, 0.1], [0.5, 1.9, 0.3]] }, removes: ['airHose4'], was: { airHose4: [2.05, -2.66, -1.1] } },
      { part: 'heatShield', label: [1.6, -1.1, -2.2], do: 'Remove the bolts and lift the exhaust heat shield off.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '5: 2 on top, 3 on the side', 'check'], ['Where', 'Top and side of the exhaust manifold']], stuck: ['Spray the bolts with penetrating oil and wait 10 minutes.', 'Wear gloves. The edges are sharp.'], view: { from: [4.8, 1.8, 1.0], at: [1.9, -1.8, -2.6] }, motion: { kind: 'pull', out: [[0, 0.45, 0], [0.4, 2.1, 0.2]] }, removes: ['heatShield'], was: { heatShield: [2.04, -2.97, -2.76] } },
    ],
  },
  fitHeatShield: {
    name: 'Fit exhaust heat shield', supplies: ['New gasket for air pipe No. 2'],
    steps: [
      { part: 'heatShield', label: [1.6, -1.1, -2.2], do: 'Set the exhaust heat shield in place and tighten its bolts.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.8–10.8 N·m)'], ['Bolts', '5: 2 on top, 3 on the side', 'check']], stuck: ['Start all the bolts by hand first.'], view: { from: [4.8, 1.8, 1.0], at: [1.9, -1.8, -2.6] }, motion: { kind: 'fit', out: [[0, 0.45, 0], [0.4, 2.1, 0.2]] }, fits: ['heatShield'], was: { heatShield: [2.04, -2.97, -2.76] } },
      { part: 'airHose4', do: 'Take out the rag. Push air hose No. 4 onto the turbocharger and tighten its lower clamp.', tools: ['socket10?', 'torqueIn'], manual: [2282], specs: [['Torque', 'About 43 in-lb (4.9 N·m)'], ['Where', 'Turbocharger inlet']], stuck: ['Look inside the inlet with a flashlight first. It must be empty.'], view: { from: [4.8, 1.8, 0.4], at: [2.1, -1.4, -2.3] }, motion: { kind: 'fit', out: [[0.1, 0.4, 0.1], [0.5, 1.9, 0.3]] }, fits: ['airHose4'], was: { airHose4: [2.05, -2.66, -1.1] } },
      { part: 'airPipe2', do: 'Take out the rag. Bolt air pipe No. 2 to the turbocharger with a new gasket.', tools: ['torx45?', 'torqueFt'], manual: [2282], specs: [['Torque', '14–19 ft-lb (18–26 N·m)'], ['Where', 'Turbocharger outlet'], ['Bolts', '2']], stuck: ['Scrape the old gasket off both faces first.'], view: { from: [4.8, 1.8, 0.4], at: [2.1, -1.4, -2.3] }, motion: { kind: 'fit', out: [[0.3, 0.2, 0], [0.9, 1.9, 0.2]] }, fits: ['airPipe2'], was: { airPipe2: [2.2, -1.73, -1.92] } },
      { part: 'airHose3', do: 'Push air hose No. 3 onto air pipe No. 2 and set its lower clamp.', tools: ['clampPliers'], specs: [['Where', 'Above the turbocharger']], stuck: ['Push the hose on until it stops.'], view: { from: [4.8, 1.8, 0.4], at: [2.1, -1.4, -2.3] }, motion: { kind: 'fit', out: [[0, 0.4, 0], [0.4, 1.9, 0.2]] }, fits: ['airHose3'], was: { airHose3: [2.19, -0.65, -1.92] } },
    ],
  },
  movePsPump: {
    name: 'Move power steering pump', needs: ['removePsBelt'],
    steps: [
      { part: 'psPump', do: 'Unplug the power steering pressure switch.', tools: [], specs: [['Where', 'On the pump']], stuck: ['Leave both fluid hoses connected.'], view: { from: [3.2, -0.4, 4.4], at: [1.8, -2.7, 0.2] }, seeThrough: front, was: { psPump: [1.75, -2.83, 0.17] } },
      { part: 'psPump', with: ['psAdjuster', 'psBoltA', 'psBoltB', 'psNutC', 'psAdjust'], do: 'Remove the 2 bolts that hold the pump bracket to the engine. Lift the pump away and tie it up.', tools: ['socket14?', 'ratchet', 'strongWire'], specs: [['Bolts', '2'], ['Hoses', 'Stay connected']], stuck: ['Don’t let the pump hang by its hoses.', 'Keep the pump upright so it doesn’t leak.', 'Remove the cooling fan if you need more room.'], view: { from: [3.2, -0.4, 4.4], at: [1.8, -2.7, 0.2] }, seeThrough: front, motion: { kind: 'pull', out: [[0.3, 0, 0.2], [1.2, 0.7, 0.3]] }, removes: ['psPump', 'psAdjuster', 'psBoltA', 'psBoltB', 'psNutC', 'psAdjust'], was: { psPump: [1.75, -2.83, 0.17] } },
    ],
  },
  returnPsPump: {
    name: 'Fit power steering pump',
    steps: [
      { part: 'psPump', with: ['psAdjuster', 'psBoltA', 'psBoltB', 'psNutC', 'psAdjust'], do: 'Set the pump and its bracket on the engine and tighten the 2 bolts.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '28–38 ft-lb (38–51 N·m)'], ['Bolts', '2']], stuck: ['Start both bolts by hand first.'], view: { from: [3.2, -0.4, 4.4], at: [1.8, -2.7, 0.2] }, seeThrough: front, motion: { kind: 'fit', out: [[0.3, 0, 0.2], [1.2, 0.7, 0.3]] }, fits: ['psPump', 'psAdjuster', 'psBoltA', 'psBoltB', 'psNutC', 'psAdjust'], was: { psPump: [1.75, -2.83, 0.17] } },
      { part: 'psPump', do: 'Plug in the power steering pressure switch.', tools: [], specs: [['Where', 'On the pump']], stuck: ['Push until the connector clicks.'], view: { from: [3.2, -0.4, 4.4], at: [1.8, -2.7, 0.2] }, seeThrough: front, was: { psPump: [1.75, -2.83, 0.17] } },
    ],
  },
  moveAcCompressor: {
    name: 'Move A/C compressor', needs: ['removePsBelt'], safety: ['refrigerant', 'stands'],
    steps: [
      { part: 'acCompressor', do: 'Unplug the A/C compressor.', tools: [], specs: [['Connectors', '1']], stuck: ['Follow the wire from the pulley end of the compressor.'], view: { from: [3.4, -3.4, 3.6], at: [1.7, -4.5, 0.1] }, seeThrough: pump, was: { acCompressor: [1.7, -4.57, 0] } },
      { part: 'acCompressor', with: ['acCompressorBolts'], do: 'Remove the 4 mounting bolts. Move the compressor aside and tie it to the car.', tools: ['socket12?', 'ratchet', 'strongWire'], specs: [['Bolts', '4'], ['Hoses', 'Stay connected']], stuck: ['Hold the compressor up while you take out the last bolt.', 'Don’t let it hang by its hoses, and don’t kink them.'], view: { from: [3.4, -3.4, 3.6], at: [1.7, -4.5, 0.1] }, seeThrough: pump, motion: { kind: 'pull', out: [[0.15, 0, 0.1], [0, -0.7, 0.07]] }, removes: ['acCompressor', 'acCompressorBolts'], was: { acCompressor: [1.7, -4.57, 0] } },
    ],
  },
  returnAcCompressor: {
    name: 'Fit A/C compressor', safety: ['stands'],
    steps: [
      { part: 'acCompressor', with: ['acCompressorBolts'], do: 'Set the compressor on its bracket and tighten the 4 mounting bolts.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '15–22 ft-lb (20–30 N·m)'], ['Bolts', '4']], stuck: ['Start all four bolts by hand first.'], view: { from: [3.4, -3.4, 3.6], at: [1.7, -4.5, 0.1] }, seeThrough: pump, motion: { kind: 'fit', out: [[0.15, 0, 0.1], [0, -0.7, 0.07]] }, fits: ['acCompressor', 'acCompressorBolts'], was: { acCompressor: [1.7, -4.57, 0] } },
      { part: 'acCompressor', do: 'Plug in the A/C compressor.', tools: [], specs: [['Connectors', '1']], stuck: ['Keep the wire away from the belt.'], view: { from: [3.4, -3.4, 3.6], at: [1.7, -4.5, 0.1] }, seeThrough: pump, was: { acCompressor: [1.7, -4.57, 0] } },
    ],
  },
  removeWaterPump: {
    name: 'Remove water pump', needs: ['drainCoolant', 'removeTimingBelt', 'removeTensioner', 'removeIdler', 'movePsPump', 'moveAcCompressor'], safety: ['coolant', 'timing', 'stands'],
    steps: [
      { part: 'bypassHose', with: ['upperClamp', 'lowerClamp'], do: 'Slide the lower clamp back and pull the bypass hose off the water inlet pipe.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side of the water pump', 'check']], stuck: ['Twist the hose to break it loose before you pull.'], view: { from: [1.9, -1.4, 2.4], at: [0.95, -2.85, 0.3] }, seeThrough: [...front, 'radiatorSupport', 'radiatorSupportBolts'], motion: { kind: 'pull', out: [[0, 0.35, 0.03], [0.5, 1.3, 0.9]] }, removes: ['bypassHose', 'upperClamp', 'lowerClamp'], was: { bypassHose: [0.83, -2.74, 0.54] } },
      { part: 'lowerRadiatorHose', do: 'Put the drain pan under the engine. Pull the lower radiator hose off the water inlet pipe.', tools: ['drainPan', 'clampPliers', 'rags'], specs: [['Where', 'Driver’s side, below the power steering pump']], stuck: ['More coolant runs out here.'], label: [2.2, -3.6, -0.9], view: { from: [3.4, -1.4, 3.7], at: [2.2, -3.7, 0.2] }, seeThrough: [...front.filter(p => p !== 'lowerRadiatorHose'), ...bodyPanels], was: { lowerRadiatorHose: [2.58, -4.58, 0.47] } },
      { part: 'waterPumpBolts', do: 'Remove the water pump bolts.', tools: ['socket12?', 'ratchet'], specs: [['Bolts', '4', 'check']], stuck: ['Note where each bolt goes. They may differ in length.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: [[0, 0, 0.22], [0, 0, 1.63]] }, removes: ['waterPumpBolts'], was: { waterPumpBolts: [0.01, -2.97, -0.13] } },
      { part: 'waterPump', with: ['waterInlet', 'waterInletBolts', 'waterInletGasket', 'waterPumpSeal', 'waterInletRing'], do: 'Work the pump loose and pull it forward with the water inlet pipe attached.', tools: [], specs: [['Pulls off', 'The water bypass pipe']], stuck: ['Tap the pump with a rubber mallet to break the gasket loose.', 'The water bypass pipe sits in the inlet pipe with an O-ring. Pull straight.'], view: { from: [1.7, -1.9, 3.8], at: [0.6, -3.1, 0.0] }, seeThrough: pump, motion: { kind: 'pull', out: [[0, 0, 0.35], [0, -1.2, 1.0]] }, removes: ['waterPump', 'waterInlet', 'waterInletBolts', 'waterInletGasket', 'waterPumpSeal', 'waterInletRing'], was: { waterPump: [0.07, -3.13, 0.06] } },
      { part: 'waterPumpGasket', do: 'Take off the old gasket and scrape the engine block clean.', tools: ['scraper'], stuck: ['Stuff a rag in the opening first so nothing falls in.', 'Old gasket left behind causes leaks.'], view: middle, seeThrough: hoses, motion: { kind: 'pull', out: off(0.6, 1.2) }, removes: ['waterPumpGasket'], was: { waterPumpGasket: [0.09, -2.97, -0.15] } },
    ],
  },
  fitWaterPump: {
    name: 'Fit new water pump', safety: ['stands'], supplies: ['Rubber adhesive for the water pump seal'],
    steps: [
      { part: 'waterInlet', do: 'Unbolt the water inlet pipe from the old pump and scrape its flange clean.', tools: ['socket12?', 'ratchet', 'scraper'], specs: [['Bolts', '2']], stuck: ['Keep the two bolts for the new pump.'], fits: ['waterInlet'], view: { from: [2.6, -2.0, 3.6], at: [1.4, -3.4, -0.3] }, seeThrough: pump.filter(p => p !== 'waterInlet'), was: { waterInlet: [1.51, -3.5, -0.45] } },
      { part: 'waterInlet', with: ['waterPump', 'waterInletGasket', 'waterInletBolts'], do: 'Bolt the water inlet pipe to the new pump with a new gasket.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)'], ['Bolts', '2']], stuck: ['Start both bolts by hand before you tighten.'], fits: ['waterPump', 'waterInletGasket', 'waterInletBolts'], view: { from: [2.4, -2.0, 4.0], at: [0.9, -3.2, 0.0] }, seeThrough: pump.filter(p => p !== 'waterInlet'), was: { waterInlet: [1.51, -3.5, -0.45] } },
      { part: 'waterPumpSeal', do: 'Glue the new rubber seal to the top edge of the new pump.', specs: [['Glue', 'Rubber adhesive']], stuck: ['Clean the edge first and let the glue set.', 'Skip this if the new pump came with the seal on it.'], fits: ['waterPumpSeal'], view: { from: [0.6, -1.1, 2.3], at: [0.12, -2.5, -0.1] }, seeThrough: [...hoses, 'radiatorSupport', 'radiatorSupportBolts'], was: { waterPumpSeal: [0.15, -2.39, -0.27] } },
      { part: 'waterInletRing', do: 'Fit a new O-ring on the end of the water bypass pipe and wet it with coolant.', specs: [['Where', 'Behind the water inlet pipe']], stuck: ['Clean the end of the pipe before you fit the O-ring.'], fits: ['waterInletRing'], removes: ['waterPump', 'waterInlet', 'waterInletBolts', 'waterInletGasket', 'waterPumpSeal'], view: { from: [2.8, -2.0, 2.2], at: [1.5, -3.6, -0.9] }, seeThrough: [...pump, 'waterPump', 'waterInletBolts', 'waterInletGasket', 'waterPumpSeal'], was: { waterInletRing: [1.55, -3.52, -0.84] } },
      { part: 'waterPumpGasket', do: 'Hold the new pump gasket in place on the engine block.', specs: [['Surfaces', 'Clean and dry']], stuck: ['Check that every hole in the gasket lines up with a hole in the block.'], view: middle, seeThrough: hoses, motion: { kind: 'fit', out: off(0.6, 1.2) }, fits: ['waterPumpGasket'], was: { waterPumpGasket: [0.09, -2.97, -0.15] } },
      { part: 'waterPump', with: ['waterInlet', 'waterInletBolts', 'waterInletGasket', 'waterPumpSeal'], do: 'Take the rag out. Push the inlet pipe onto the water bypass pipe and seat the pump on the gasket.', tools: [], stuck: ['If the pump doesn’t sit flat, the O-ring may be pinched. Pull it off and look.'], view: { from: [1.7, -1.9, 3.8], at: [0.6, -3.1, 0.0] }, seeThrough: pump, motion: { kind: 'fit', out: [[0, 0, 0.35], [0, -1.2, 1.0]] }, fits: ['waterPump', 'waterInlet', 'waterInletBolts', 'waterInletGasket', 'waterPumpSeal'], was: { waterPump: [0.07, -3.13, 0.06] } },
      { part: 'waterPumpBolts', do: 'Start all the pump bolts by hand, then tighten them evenly.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)'], ['Bolts', '4', 'check']], stuck: ['Turn the pump shaft by hand. It must spin freely.'], view: middle, seeThrough: hoses, motion: { kind: 'fit', out: [[0, 0, 0.22], [0, 0, 1.63]] }, fits: ['waterPumpBolts'], was: { waterPumpBolts: [0.01, -2.97, -0.13] } },
      { part: 'lowerRadiatorHose', do: 'Push the lower radiator hose onto the water inlet pipe and set its clamp.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side, below the power steering pump']], stuck: ['Push the hose on until it stops.'], label: [2.2, -3.6, -0.9], view: { from: [3.4, -1.4, 3.7], at: [2.2, -3.7, 0.2] }, seeThrough: [...front.filter(p => p !== 'lowerRadiatorHose'), ...bodyPanels], was: { lowerRadiatorHose: [2.58, -4.58, 0.47] } },
      { part: 'bypassHose', with: ['upperClamp', 'lowerClamp'], do: 'Push the bypass hose onto the water inlet pipe and set its lower clamp.', tools: ['clampPliers'], specs: [['Where', 'Driver’s side of the water pump', 'check']], stuck: ['Turn the clamp so the tabs can’t touch the belts.'], view: { from: [1.9, -1.4, 2.4], at: [0.95, -2.85, 0.3] }, seeThrough: [...front, 'radiatorSupport', 'radiatorSupportBolts'], motion: { kind: 'fit', out: [[0, 0.35, 0.03], [0.5, 1.3, 0.9]] }, fits: ['bypassHose', 'upperClamp', 'lowerClamp'], was: { bypassHose: [0.83, -2.74, 0.54] } },
    ],
  },
  // shared by the jobs in the interior and the doors
  disconnectBattery: {
    name: 'Disconnect the battery', safety: [],
    steps: [
      { do: 'Switch the ignition off and take the key out.', stuck: ['Switch the lights and the radio off too.'] },
      { do: 'Disconnect the negative battery cable.', tools: ['wrench10?'], specs: [['Where', 'Battery, in the trunk']], stuck: ['The negative terminal is marked with a minus sign.', 'Tuck the cable away so it can’t touch the post.'] },
      { do: 'Wait at least 1 minute.', specs: [['Time', '1 minute or more']], stuck: ['The airbag system keeps some charge for a short time after the battery is disconnected.'] },
    ],
  },
  connectBattery: {
    name: 'Connect the battery', safety: [],
    steps: [
      { do: 'Check that the ignition is off.', stuck: ['Check that every connector you opened is plugged in again.'] },
      { do: 'Connect the negative battery cable.', tools: ['wrench10?'], specs: [['Where', 'Battery, in the trunk']], stuck: ['Push the clamp all the way down the post before you tighten it.'] },
    ],
  },
  // soft top latch caps
  lowerTop: {
    name: 'Lower the soft top', safety: ['topFingers'],
    steps: [
      ...latches.map(openLatch),
      { part: 'softTop', do: 'Lower the soft top all the way.', tools: [], stuck: ['Fold it only when it’s dry and not stiff from cold.', 'Open both windows first.'], view: { from: [9, 10.5, -2.5], at: [0, 3, -17], wide: true }, removes: top, pose: [bow(true), ...latches.flatMap(s => [...s.groups(true, false, true), screws(s, true)])], was: { softTop: [0, 2.43, -19.36] } },
    ],
  },
  fitCapDriver: fitCap(latches[0]),
  fitCapPassenger: fitCap(latches[1]),
  closeTop: {
    name: 'Close and check the top', safety: ['topFingers'],
    steps: [
      { part: 'softTop', do: 'Raise the top and set its front edge on the windshield frame.', tools: [], stuck: ['Guide both caps into the cups of the strikers.'], view: { from: [9, 10.5, -2.5], at: [0, 3, -17], wide: true }, fits: top, pose: [bow(false), ...latches.flatMap(s => [...s.groups(true, false), screws(s, false)])], was: { softTop: [0, 2.43, -19.36] } },
      ...latches.map(shutLatch),
      { part: 'windshieldFrame', do: 'From outside, measure the gap between the windshield frame and the front edge of the top.', tools: ['ruler'], specs: [['Gap', '3–7 mm'], ['Height difference', '2 mm or less']], stuck: ['Measure near both latches.', 'If a value is off, do the job “Soft top latch adjustment”.'], view: { from: [3.4, 7.6, -11.6], at: [2.8, 4.3, -13.6] }, was: { windshieldFrame: [0, 2.28, -11.2] } },
      { part: 'softTop', do: 'Push the front of the top up and down by hand. It must not rattle.', stuck: ['If one side still moves, shorten the hook on that side half a turn.'], view: { from: [9, 10.5, -2.5], at: [0, 3, -17], wide: true } },
    ],
  },
  adjustLatch: {
    name: 'Adjust the latch', safety: ['topFingers'],
    steps: [
      { part: 'windshieldFrame', do: 'From outside, measure the gap between the windshield frame and the front edge of the top, near both latches.', tools: ['ruler'], specs: [['Gap', '3–7 mm'], ['Height difference', '2 mm or less']], stuck: ['The top must be latched on both sides.'], view: { from: [3.4, 7.6, -11.6], at: [2.8, 4.3, -13.6] }, was: { windshieldFrame: [0, 2.28, -11.2] } },
      { part: 'roofLatchHandle', do: 'Open the latch on the side that is off.', tools: [], stuck: ['The driver’s side is shown. The passenger’s side works the same way.'], view: fromSeat(latches[0]), pose: latches[0].groups(true), was: { roofLatchHandle: [4.46, 3.65, -13.74] } },
      { part: 'roofLatchProtector', do: 'Lift the plastic protector off the adjusting nut.', tools: [], stuck: ['It’s brittle. Lift it at the tab.'], view: latches[0].view([3.66, 3.11, -14.8], [4.41, 3.52, -13.86]), motion: { kind: 'pull', out: [[-0.01, -0.01, -0.15], [0, -0.02, -0.3]] }, removes: ['roofLatchProtector'], was: { roofLatchProtector: [4.46, 3.66, -13.8] } },
      { part: 'roofLatchNut', do: 'Turn the adjusting nut half a turn.', tools: ['wrench10?'], specs: [['Clockwise', 'Smaller gap, tighter'], ['Counterclockwise', 'Larger gap, looser']], stuck: ['Turn it only half a turn before you try the latch again.'], view: latches[0].view([3.66, 3.11, -14.8], [4.41, 3.52, -13.86]), was: { roofLatchNut: [4.47, 3.69, -13.81] } },
      { part: 'roofLatchProtector', do: 'Turn a corner of the nut toward the protector and press the protector back on.', tools: [], stuck: ['The nut must not turn once the protector is on.'], view: latches[0].view([3.66, 3.11, -14.8], [4.41, 3.52, -13.86]), motion: { kind: 'fit', out: [[-0.01, -0.01, -0.15], [0, -0.02, -0.3]] }, fits: ['roofLatchProtector'], was: { roofLatchProtector: [4.46, 3.66, -13.8] } },
      { ...shutLatch(latches[0]), do: 'Close the latch and measure the gap again.', tools: ['ruler'], specs: [['Gap', '3–7 mm'], ['Height difference', '2 mm or less']], stuck: ['Repeat until both values are in range and the handle closes firmly without force.'], was: { roofLatchHandle: [4.46, 3.65, -13.74] } },
    ],
  },
  ...windows,
  ...locks,
  ...mirrors,
  ...mods('procedures'),
  ...dash,
  ...cluster,
  ...vents,
  ...conlock,
  ...speakers,
  ...pedals,
  ...battery,
  ...trunk,
  ...jacking,
  ...spare,
  ...brakeFluid,
};
