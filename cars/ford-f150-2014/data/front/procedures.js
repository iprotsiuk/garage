// The front of the engine: the intake manifold on top, the crankshaft pulley, the generator and the belt tensioner, and the front cover over the timing chains.
import { V, pull, fit, up, ahead } from '../views.js';

const top = V([6, 17, 7], [0, 10.2, -1.2]), throttle = V([5, 13.5, 8], [0, 10.1, .8]), rear = V([7, 16, -8], [1, 10.5, -3.6]), pipe = V([-6, 14, 11], [-1, 9, 3.5]);
const crank = V([-4, 7, 14], [-.2, 6.3, 1.2]), gen = V([9, 10.5, 6.5], [2.3, 7.4, .8]), cover = V([3, 10, 12], [0, 7.4, .6]), below = V([4, 2.5, 7], [0, 5, .4]), cooler = V([-6, 5, 9], [-1.6, 5.6, .6]);
const dash = V([1, 9.5, -7], [3.2, 8.9, -8.6]);
const rtv = ['Sealant', 'Motorcraft TA-357 High Performance Engine RTV. Another sealant can make the oil foam and ruin the engine'];
const hover = [0, 0, 2.2], held = ['frontCover'], off = { parts: held, move: hover }, set = { parts: held, move: [0, 0, 0] };
const order = ['Order', 'As the manual shows'], clamp = ['Torque', '44 in-lb (5 N·m)'];

export default {
  intakeManifoldOff: {
    name: 'Take the intake manifold off', safety: ['openEngine', 'openTurbo'],
    steps: [
      { part: 'throttlePipe', with: ['boostSensor'], do: 'Unplug the boost sensor. Open the clamp at the throttle body and the spring clip at the charge air cooler, and take the pipe out.', tools: ['sockets', 'flatSmall'], stuck: ['Close the throttle body with tape at once.'], view: pipe, motion: pull([[0, .1, 0], [0, 3, 1]]), removes: ['throttlePipe', 'boostSensor'], was: { throttlePipe: [-1.63, 8.07, 3.68] } },
      { part: 'throttleBody', do: 'Unplug the throttle body and free its harness retainer.', tools: [], view: throttle, was: { throttleBody: [0.18, 10.15, 0.8] } },
      { part: 'intakeManifold', do: 'Unlock the PCV tube at the manifold and take it off.', tools: [], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'purgeHose', do: 'Pull the purge hose off the manifold.', tools: [], view: rear, was: { purgeHose: [1.88, 10.83, -0.6] } },
      { part: 'purgeValve', do: 'Unplug the purge valve and the pressure sensor of the manifold.', tools: [], view: rear, was: { purgeValve: [1.11, 10.46, -3.82] } },
      { part: 'purgeValve', do: 'Remove the bolt of the purge valve and lay the valve aside.', tools: ['sockets', 'ratchet'], view: rear, was: { purgeValve: [1.11, 10.46, -3.82] } },
      { part: 'intakeManifold', do: 'Remove the three bolts of the engine cover bracket and take the bracket off.', tools: ['sockets', 'ratchet'], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeManifold', do: 'Free the wire retainer from the manifold.', tools: ['trimTool'], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeManifold', do: 'Pull the push pin of the turbocharger vacuum regulator and lay the regulator aside.', tools: ['trimTool'], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeBolts', do: 'Loosen all eight manifold bolts. They stay in the manifold.', tools: ['sockets', 'extension', 'ratchet'], specs: [['Count', '8']], view: top, was: { intakeBolts: [0, 10.47, -1.62] } },
      { part: 'intakeManifold', with: ['intakeBolts', 'throttleBody'], do: 'Lift the manifold off.', tools: [], stuck: ['Look for a hose or a wire that still holds it before you pull harder.'], view: top, motion: pull(up), removes: ['intakeManifold', 'intakeBolts', 'throttleBody'], was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeGaskets', do: 'Take the gaskets out and throw them away.', tools: ['picks'], view: top, motion: pull(up), removes: ['intakeGaskets'], was: { intakeGaskets: [0, 9.36, -1.6] } },
      { part: 'headLeft', with: ['headRight'], seeThrough: ['camCoverLeft', 'camCoverRight', 'coilsLeft', 'coilsRight'], do: 'Clean the sealing faces of the heads and the manifold. Stuff clean rags into the ports.', tools: ['lintCloth', 'rags'], stuck: ['Nothing may fall into a port.'], view: top, was: { headLeft: [1.48, 8.91, -1.84] } },
    ],
  },
  intakeManifoldOn: {
    name: 'Fit the intake manifold', safety: ['openEngine', 'openTurbo'], supplies: ['Intake manifold gaskets, new'],
    steps: [
      { part: 'intakeGaskets', do: 'Take the rags out of the ports. Fit new gaskets.', tools: [], view: top, motion: fit(up), fits: ['intakeGaskets'], was: { intakeGaskets: [0, 9.36, -1.6] } },
      { part: 'intakeManifold', with: ['intakeBolts', 'throttleBody'], do: 'Set the manifold down on the heads.', tools: [], stuck: ['Keep the gaskets in their grooves.'], view: top, motion: fit(up), fits: ['intakeManifold', 'intakeBolts', 'throttleBody'], was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeBolts', do: 'Tighten the eight bolts in order. Then turn each by the angle, in the same order.', tools: ['sockets', 'extension', 'torqueIn', 'angleGauge'], specs: [['Torque', '89 in-lb (10 N·m), then 45°'], order], view: top, was: { intakeBolts: [0, 10.47, -1.62] } },
      { part: 'intakeManifold', do: 'Push the pin of the turbocharger vacuum regulator back in.', tools: [], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeManifold', do: 'Clip the wire retainer onto the manifold.', tools: [], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'intakeManifold', do: 'Fit the engine cover bracket and tighten its three bolts.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'purgeValve', do: 'Put the purge valve back and tighten its bolt.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], view: rear, was: { purgeValve: [1.11, 10.46, -3.82] } },
      { part: 'purgeValve', do: 'Plug the purge valve and the pressure sensor in.', tools: [], view: rear, was: { purgeValve: [1.11, 10.46, -3.82] } },
      { part: 'purgeHose', do: 'Push the purge hose onto the manifold.', tools: [], view: rear, was: { purgeHose: [1.88, 10.83, -0.6] } },
      { part: 'intakeManifold', do: 'Push the PCV tube on until it locks.', tools: [], view: top, was: { intakeManifold: [0, 10.07, -1.26] } },
      { part: 'throttleBody', do: 'Plug the throttle body in and clip its harness retainer on.', tools: [], view: throttle, was: { throttleBody: [0.18, 10.15, 0.8] } },
      { part: 'throttlePipe', with: ['boostSensor'], do: 'Take the tape off the throttle body. Fit the pipe to it and to the charge air cooler, close the spring clip and tighten the clamp. Plug the boost sensor in.', tools: ['sockets', 'torqueIn'], specs: [clamp], view: pipe, motion: fit([[0, .1, 0], [0, 3, 1]]), fits: ['throttlePipe', 'boostSensor'], was: { throttlePipe: [-1.63, 8.07, 3.68] } },
    ],
  },
  crankPulleyOff: {
    name: 'Take the crankshaft pulley and its seal off', safety: ['stands'],
    steps: [
      { part: 'crankPulleyBolt', do: 'Hold the pulley with the strap wrench and loosen the bolt.', tools: ['strapWrench', 'sockets', 'breakerBar', 'helper'], stuck: ['Reach it from below, with the splash shield off.'], view: crank, was: { crankPulleyBolt: [0, 6.3, 1.63] } },
      { part: 'crankPulleyBolt', do: 'Remove the bolt and the washer. Keep the old bolt to turn the crankshaft with, and throw it away when the new one goes in.', tools: ['sockets', 'ratchet'], view: crank, motion: pull(ahead), removes: ['crankPulleyBolt'], was: { crankPulleyBolt: [0, 6.3, 1.63] } },
      { part: 'crankPulley', do: 'Pull the pulley off with the 3-jaw puller.', tools: ['jawPuller', 'sockets', 'ratchet'], stuck: ['Set the jaws behind the hub, never on the outer rim.'], view: crank, motion: pull(ahead), removes: ['crankPulley'], was: { crankPulley: [0, 6.3, 1.39] } },
      { part: 'crankSeal', do: 'Pull the seal out with the seal remover and throw it away.', tools: ['sealRemover'], view: crank, motion: pull(ahead), removes: ['crankSeal'], was: { crankSeal: [0, 6.3, 0.84] } },
      { part: 'frontCover', do: 'Clean the seal bore with metal surface prep.', tools: ['lintCloth', 'gloves'], view: crank, was: { frontCover: [0, 7.35, 0.43] } },
    ],
  },
  crankPulleyOn: {
    name: 'Fit a new crankshaft seal and the pulley', safety: ['stands'], supplies: ['Crankshaft front seal, new', 'Crankshaft pulley bolt, new'],
    steps: [
      { part: 'frontCover', do: 'Oil the seal bore in the front cover with clean engine oil.', tools: ['gloves'], view: crank, was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'crankSeal', do: 'Press the new seal in with the seal installer and the damper installer.', tools: ['crankSealTools'], view: crank, motion: fit(ahead), fits: ['crankSeal'], was: { crankSeal: [0, 6.3, 0.84] } },
      { part: 'crankPulley', do: 'Oil the inner lip of the seal and the sealing faces of the pulley hub with clean engine oil.', tools: ['gloves'], view: crank, pose: { parts: ['crankPulley'], move: [0, 0, 1.2] }, fits: ['crankPulley'], was: { crankPulley: [0, 6.3, 1.39] } },
      { part: 'crankPulley', do: 'Press the pulley on with the seal installer and the damper replacer.', tools: ['pulleyTools'], view: crank, motion: fit(ahead), pose: { parts: ['crankPulley'], move: [0, 0, 0] }, was: { crankPulley: [0, 6.3, 1.39] } },
      { part: 'crankPulleyBolt', do: 'Fit the washer and a new bolt. Hold the pulley with the strap wrench and tighten the bolt.', tools: ['strapWrench', 'sockets', 'torqueFt', 'helper'], specs: [['Torque', '89 ft-lb (120 N·m)']], view: crank, motion: fit(ahead), fits: ['crankPulleyBolt'], was: { crankPulleyBolt: [0, 6.3, 1.63] } },
      { part: 'crankPulleyBolt', do: 'Loosen the bolt one full turn.', tools: ['strapWrench', 'sockets', 'breakerBar'], view: crank, was: { crankPulleyBolt: [0, 6.3, 1.63] } },
      { part: 'crankPulleyBolt', do: 'Tighten the bolt again. Then turn it by the angle.', tools: ['strapWrench', 'sockets', 'torqueFt', 'angleGauge', 'breakerBar'], specs: [['Torque', '37 ft-lb (50 N·m), then 90°']], view: crank, was: { crankPulleyBolt: [0, 6.3, 1.63] } },
    ],
  },
  frontDriveOff: {
    name: 'Take the belt tensioner and the generator off', safety: ['cold'],
    steps: [
      { part: 'tensionerBolts', with: ['beltTensioner'], do: 'Remove the two bolts and take the belt tensioner off.', tools: ['sockets', 'ratchet'], view: gen, motion: pull(ahead), removes: ['tensionerBolts', 'beltTensioner'], was: { tensionerBolts: [1.44, 7.16, 0.79] } },
      { part: 'generatorBolt', seeThrough: ['generator'], do: 'Remove the generator bolt.', tools: ['sockets', 'extension', 'ratchet'], view: gen, motion: pull(ahead), removes: ['generatorBolt'], was: { generatorBolt: [2.25, 7.28, 0.47] } },
      { part: 'generator', do: 'Lift the generator off its stud and lay it aside, its cable still on.', tools: [], stuck: ['Don’t let it hang from the cable. Tie it up.'], view: gen, motion: pull([[.4, 0, 0], [2.5, .3, 1.5]]), removes: ['generator'], was: { generator: [2.57, 7.43, 1.03] } },
      { part: 'generatorStud', do: 'Unscrew the generator stud.', tools: ['sockets', 'ratchet'], view: gen, motion: pull(ahead), removes: ['generatorStud'], was: { generatorStud: [1.73, 7.28, 0.6] } },
    ],
  },
  frontDriveOn: {
    name: 'Fit the belt tensioner and the generator',
    steps: [
      { part: 'generatorStud', do: 'Screw the generator stud in and tighten it.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '71 in-lb (8 N·m)']], view: gen, motion: fit(ahead), fits: ['generatorStud'], was: { generatorStud: [1.73, 7.28, 0.6] } },
      { part: 'generator', do: 'Put the generator back on its stud.', tools: [], view: gen, motion: fit([[.4, 0, 0], [2.5, .3, 1.5]]), fits: ['generator'], was: { generator: [2.57, 7.43, 1.03] } },
      { part: 'generatorBolt', seeThrough: ['generator'], do: 'Fit the generator bolt and tighten it.', tools: ['sockets', 'extension', 'torqueFt'], specs: [['Torque', '35 ft-lb (48 N·m)']], view: gen, motion: fit(ahead), fits: ['generatorBolt'], was: { generatorBolt: [2.25, 7.28, 0.47] } },
      { part: 'tensionerBolts', with: ['beltTensioner'], do: 'Fit the belt tensioner and tighten its two bolts.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '18 ft-lb (25 N·m)']], view: gen, motion: fit(ahead), fits: ['tensionerBolts', 'beltTensioner'], was: { tensionerBolts: [1.44, 7.16, 0.79] } },
    ],
  },
  frontCoverOff: {
    name: 'Take the front cover off', safety: ['openEngine', 'stands'],
    steps: [
      { part: 'oilPan', do: 'Pull the push pin out of the oil pan at the front cover.', tools: ['trimTool'], view: below, was: { oilPan: [0.13, 4.67, -2.29] } },
      { part: 'coolerLines', do: 'Remove the nut and take the transmission cooler line bracket off the stud bolt of the cover.', tools: ['sockets', 'ratchet'], view: cooler, was: { coolerLines: [-1.71, 5.59, -0.57] } },
      { part: 'generatorCable', do: 'Free the generator harness from the cover and its stud bolt.', tools: ['trimTool'], view: gen, was: { generatorCable: [-0.11, 6.2, 0.36] } },
      { part: 'frontCoverBolts', do: 'Remove all 22 cover bolts. Lay them out in their places: they come in four lengths.', tools: ['sockets', 'extension', 'ratchet'], specs: [['Count', '22']], view: cover, motion: pull(ahead), removes: ['frontCoverBolts'], was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCover', do: 'Pry the cover loose at its seven pry pads only, and take it off.', tools: ['pryBar'], specs: [['Pry pads', '7']], stuck: ['Never pry between the sealing faces.'], view: cover, motion: pull(ahead), removes: ['frontCover'], was: { frontCover: [0, 7.35, 0.43] } },
    ],
  },
  frontCoverOn: {
    name: 'Fit the front cover', safety: ['openEngine', 'stands'],
    supplies: ['Motorcraft TA-357 High Performance Engine RTV', 'Motorcraft Silicone Gasket Remover ZC-30-A', 'Motorcraft Metal Surface Prep ZC-31-B', 'Front cover radial seal, if the old one is damaged'],
    steps: [
      { part: 'frontCover', do: 'Clean the cover with the white bristle disc, then wash it until no grit is left.', tools: ['bristleDisc'], stuck: ['Never use a metal scraper, a wire brush or any other abrasive disc on it.'], view: cover, fits: held, pose: off, was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'frontCover', do: 'Look at the radial seal at the back of the cover. If it is damaged, press it out, and press a new one in from the back.', tools: ['bearingInstaller', 'flashlight'], view: cover, pose: off, was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'engineBlock', seeThrough: held, do: 'Lay clean lint-free towels over every opening of the engine.', tools: ['lintCloth'], view: cover, pose: off, was: { engineBlock: [-0.31, 6.95, -2.31] } },
      { part: 'engineBlock', seeThrough: held, with: ['headLeft', 'headRight', 'oilPan'], do: 'Scrape the big bits of old sealant off the faces of the heads, the block and the oil pan.', tools: ['scraper'], stuck: ['No wire brush, abrasive disc or bristle disc on these faces.'], view: cover, pose: off, was: { engineBlock: [-0.31, 6.95, -2.31] } },
      { part: 'engineBlock', seeThrough: held, with: ['headLeft', 'headRight', 'oilPan'], do: 'Put silicone gasket remover on the faces, let it work a few minutes and wipe it off. Do it again if sealant is left.', tools: ['lintCloth', 'gloves'], view: cover, pose: off, was: { engineBlock: [-0.31, 6.95, -2.31] } },
      { part: 'engineBlock', seeThrough: held, with: ['headLeft', 'headRight', 'oilPan'], do: 'Wipe the faces with metal surface prep. They need not shine.', tools: ['lintCloth', 'gloves'], view: cover, pose: off, was: { engineBlock: [-0.31, 6.95, -2.31] } },
      { part: 'engineBlock', seeThrough: held, do: 'Lift the towels out slowly, so that nothing falls into the engine. Check that both locating pins sit in the block.', tools: ['flashlight'], view: cover, pose: off, was: { engineBlock: [-0.31, 6.95, -2.31] } },
      { part: 'frontCover', do: 'Lay a bead of RTV along the inside edge of the sealing face and around the two bolt bosses. Start the clock.', tools: ['gloves'], specs: [['Bead', '0.11 in (3.0 mm)'], rtv], view: cover, pose: off, was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'frontCover', do: 'Lay a thicker bead at the five places where the oil pan meets the block and the heads meet the block.', tools: ['gloves'], specs: [['Bead', '0.21 in (5.5 mm)']], view: cover, pose: off, was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'frontCover', with: ['frontCoverBolts'], do: 'Set the cover onto the locating pins. Start bolts 1, 2, 7, 8, 15 and 17 to 21 by hand.', tools: [], specs: [['In time', 'Within 10 minutes of the first bead']], stuck: ['Too late? Take the sealant off with gasket remover and metal surface prep, and start again.'], view: cover, motion: fit(ahead), pose: set, fits: ['frontCoverBolts'], was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'frontCoverBolts', do: 'Tighten bolts 1, 2, 7, 8, 15 and 17 to 21 in order.', tools: ['sockets', 'extension', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)'], order], view: cover, was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCoverBolts', do: 'Tighten bolts 1, 2, 7, 8, 15 and 17 to 20 again in order. Then turn each by the angle.', tools: ['sockets', 'extension', 'torqueIn', 'angleGauge'], specs: [['Torque', '177 in-lb (20 N·m), then 45°'], order], view: cover, was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCoverBolts', do: 'Tighten bolt 21 again, then turn it by the angle.', tools: ['sockets', 'extension', 'torqueIn', 'angleGauge'], specs: [['Torque', '177 in-lb (20 N·m), then 90°']], view: cover, was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCoverBolts', do: 'Fit the other 12 bolts. Tighten bolts 3 to 6, 9 to 14 and 16 in order.', tools: ['sockets', 'extension', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)'], order, ['In time', 'All bolts within 35 minutes of the first bead']], view: cover, was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCoverBolts', do: 'Tighten those 11 bolts again in order. Then turn each by the angle.', tools: ['sockets', 'extension', 'torqueIn', 'angleGauge'], specs: [['Torque', '177 in-lb (20 N·m), then 45°'], order], view: cover, was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCoverBolts', do: 'Tighten bolt 22, then turn it by the angle.', tools: ['sockets', 'extension', 'torqueIn', 'angleGauge'], specs: [['Torque', '89 in-lb (10 N·m), then 45°']], view: cover, was: { frontCoverBolts: [0, 7.31, 0.36] } },
      { part: 'frontCover', do: 'Note the time. No oil may touch the sealant for 90 minutes after the first bead.', tools: ['phone'], view: cover, was: { frontCover: [0, 7.35, 0.43] } },
      { part: 'generatorCable', do: 'Lay the generator harness on the stud bolt and clip it onto the cover.', tools: [], view: gen, was: { generatorCable: [-0.11, 6.2, 0.36] } },
      { part: 'coolerLines', do: 'Fit the cooler line bracket on the stud bolt and tighten its nut.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '106 in-lb (12 N·m)']], view: cooler, was: { coolerLines: [-1.71, 5.59, -0.57] } },
      { part: 'oilPan', do: 'Push the push pin into the oil pan.', tools: [], view: below, was: { oilPan: [0.13, 4.67, -2.29] } },
    ],
  },
  misfireRelearn: {
    name: 'Teach the engine computer the new pulley', safety: ['running', 'fumes'],
    steps: [
      { part: 'obdConnector', do: 'Shift to Park and set the parking brake. The engine revs during this test.', tools: [], view: dash, was: { obdConnector: [3.2, 8.88, -8.62] } },
      { part: 'obdConnector', do: 'Plug the scan tool in and run the misfire monitor neutral profile correction, as the tool shows.', tools: ['scanTool'], view: dash, was: { obdConnector: [3.2, 8.88, -8.62] } },
    ],
  },
};
