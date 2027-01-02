// The cam covers, the camshaft timing solenoids below them, and the high-pressure fuel pump that sits on the left cover.
import { banks, V, pull, fit, up, ahead } from '../views.js';

const pumpView = V([8, 15.5, -4], [1.9, 10.3, -3.1]), pumpClose = V([6.5, 14, -1.5], [2, 10.1, -2.9]), control = V([8, 2, -47.5], [4, 6.3, -43.6]), crank = V([-4, 7, 14], [-.2, 6.3, 1.2]);
const rtv = ['Sealant', 'Motorcraft TA-357 High Performance Engine RTV. Another sealant can make the oil foam and ruin the engine'];
const pumpOut = [[.05, .087, 0], [.9, 1.56, 0]], hoverPump = [.6, 1.04, 0], lifted = ['fuelPump', 'fuelPumpPlate', 'fuelPumpBolts', 'fuelPumpPlateBolt'], tubeAway = [[-.05, .05, 0], [-.5, .6, 0]];

const perBank = banks.map(b => {
  const { p, v, m } = b, view = v([8.5, 15.5, 4], [1.9, 9.9, -1.5]), front = v([2.5, 16.5, 7], [1.9, 9.8, .3]), rear = V([-4.5, 13.5, -6.5], [-2.1, 9.9, -3.2]);
  const count = b.left ? '11' : '12', lift = m([.125, .217, 0], [1.1, 1.9, 0]), onCover = b.left ? ['oilFillerCap', 'fuelPumpPlate', 'fuelPumpPlateBolt'] : [], hover = m([1.2, 2.2, 0])[0];
  return {
    ['camCoverOff' + b.S]: {
      name: `Take the ${b.word} cam cover off`, safety: ['openEngine'], supplies: ['Motorcraft Metal Surface Prep ZC-31-B'],
      steps: [
        ...(b.left ? [
          { part: 'dipstick', do: 'Pull the dipstick out and lay it aside.', tools: [], view: V([8, 14.5, 7], [3, 9.2, .2]), removes: ['dipstick'], was: { dipstick: [2.6, 7.85, -0.37] } },
        ] : [
          { part: p('camCover'), do: 'Unlock the PCV tube at the oil separator of the cover and take it off.', tools: [], view: front, was: { camCoverRight: [-1.82, 9.54, -1.34] } },
          { part: p('camCover'), do: 'Remove the two nuts of the charge air pipe bracket on the cover and take it off. Unclip the coolant hose from the cover stud.', tools: ['sockets', 'ratchet'], view, was: { camCoverRight: [-1.82, 9.54, -1.34] } },
        ]),
        { part: p('wastegateHose'), do: 'Cut the tie strap of the wastegate hose. Pull the hose off the turbocharger and lay it aside.', tools: ['sideCutters', 'needlePliers'], view: v([8.5, 15, 3.5], [2.2, 9.8, -1.3]), motion: pull(m([0, .3, 0], [-.4, 2, .4])), removes: [p('wastegateHose')], was: { wastegateHoseLeft: [2.29, 9.59, -1.22], wastegateHoseRight: [-2.29, 9.59, -1.22] } },
        ...(b.left ? [] : [
          { part: 'pcmEngineConnector', do: 'Unplug the engine harness at the engine computer. Free the connector next to it and the two wire retainers.', tools: [], stuck: ['Lift the lock lever all the way before you pull.'], view: V([-7, 15, 0], [-5.4, 10.2, -3.2]), was: { pcmEngineConnector: [-5.38, 10.35, -2.65] } },
        ]),
        { part: p('camTimingConnectors'), do: 'Cut the tie strap and unplug both camshaft timing solenoids.', tools: ['sideCutters', 'flatSmall'], view: front, motion: pull([[0, 0, .2], [0, .5, 1.5]]), removes: [p('camTimingConnectors')], was: { camTimingConnectorsLeft: [2.2, 10.11, 0.58], camTimingConnectorsRight: [-2.2, 10.11, 0.58] } },
        ...(b.left ? [] : [
          { part: 'camSensors', do: 'Unplug both camshaft sensors at the rear of the cover.', tools: [], view: rear, was: { camSensors: [-2.16, 9.92, -3.23] } },
          { part: 'camSensorBolts', do: 'Remove the bolt of each camshaft sensor.', tools: ['sockets', 'ratchet'], view: rear, motion: pull(lift), removes: ['camSensorBolts'], was: { camSensorBolts: [-2.06, 9.91, -3.14] } },
          { part: 'camSensors', do: 'Twist the sensors a little and pull them out of the cover.', tools: [], view: rear, motion: pull(lift), removes: ['camSensors'], was: { camSensors: [-2.16, 9.92, -3.23] } },
        ]),
        { part: 'engineHarness', do: 'Free every harness clip from the cover and its stud bolts, and lay the harness aside.', tools: ['trimTool'], view, was: { engineHarness: [-1.46, 8.5, -2.58] } },
        { part: p('camCoverBolts'), seeThrough: [p('camCover')], do: `Loosen all ${count} cover bolts. They stay in the cover.`, tools: ['sockets', 'extension', 'ratchet'], specs: [['Count', count]], view, was: { camCoverBoltsLeft: [1.81, 9.35, -1.27], camCoverBoltsRight: [-1.81, 9.35, -1.34] } },
        { part: p('camCover'), with: [p('camCoverBolts'), ...onCover], do: 'Lift the cover off squarely, along the line of the cylinders. If a solenoid seal holds it, wiggle the cover until the seal lets go. Never pry it off the solenoids.', tools: [], stuck: ['The plastic connector of a solenoid turns about 12° in its steel can. That is normal.'], view, motion: pull(lift), removes: [p('camCover'), p('camCoverBolts'), ...onCover], was: { camCoverLeft: [1.82, 9.54, -1.3], camCoverRight: [-1.82, 9.54, -1.34] } },
        { part: p('camCoverGasket'), do: 'Take the gasket out and throw it away.', tools: ['picks'], view, motion: pull(lift), removes: [p('camCoverGasket')], was: { camCoverGasketLeft: [1.79, 9.31, -1.35], camCoverGasketRight: [-1.79, 9.31, -1.35] } },
        { part: p('head'), seeThrough: [p('vctSolenoids')], do: 'Clean the sealing faces of the head and the front cover with metal surface prep. Then clean the groove of the cover.', tools: ['lintCloth', 'gloves', 'glasses'], stuck: ['Let no dirt or old sealant fall into the engine. Cover the open head with a clean cloth when you stop.'], view, was: { headLeft: [1.48, 8.91, -1.75], headRight: [-1.48, 8.91, -1.75] } },
      ],
    },
    ['camCoverOn' + b.S]: {
      name: `Fit the ${b.word} cam cover`, safety: ['openEngine'], supplies: ['Cam cover gasket, new', 'Motorcraft TA-357 High Performance Engine RTV', 'Motorcraft Silicone Gasket Remover ZC-30-A'],
      steps: [
        { part: p('camCover'), with: [p('camCoverBolts'), ...onCover], fits: [p('camCover'), p('camCoverBolts'), ...onCover], pose: { parts: [p('camCover'), p('camCoverBolts'), ...onCover], move: hover }, do: 'Look at the two solenoid seals and the three spark plug tube seals in the cover. Press out any that is torn or hard, and press in a new one.', tools: ['flashlight', 'sealDrivers'], stuck: ['New seals are needed only where an old one was taken out.'], view, was: { camCoverLeft: [1.82, 9.54, -1.3], camCoverRight: [-1.82, 9.54, -1.34] } },
        { part: p('camCoverGasket'), do: 'Press a new gasket into the groove of the cover all the way around.', tools: [], view, motion: fit(lift), fits: [p('camCoverGasket')], was: { camCoverGasketLeft: [1.79, 9.31, -1.35], camCoverGasketRight: [-1.79, 9.31, -1.35] } },
        { part: 'frontCover', with: [p('head')], do: 'Put a bead of RTV on both joints of the front cover and the head. Start the clock: the cover must be on and tight within 4 minutes.', tools: ['gloves'], specs: [['Bead', '0.31 in (8 mm)'], rtv], stuck: ['Too late? Take the sealant off with gasket remover and metal surface prep, and start again.'], view: front, was: { frontCover: [0, 7.35, 0.43] } },
        { part: p('camCover'), with: [p('camCoverBolts'), ...onCover], do: 'Set the cover straight down over the solenoids onto the head.', tools: [], view, pose: { parts: [p('camCover'), p('camCoverBolts'), ...onCover], move: [0, 0, 0] }, was: { camCoverLeft: [1.82, 9.54, -1.3], camCoverRight: [-1.82, 9.54, -1.34] } },
        { part: p('camCoverBolts'), seeThrough: [p('camCover')], do: `Tighten the ${count} cover bolts in order.`, tools: ['sockets', 'extension', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)'], ['Order', 'The four corners first, crosswise. Then along the sides, one side and then the other, and the ends last']], view, was: { camCoverBoltsLeft: [1.81, 9.35, -1.27], camCoverBoltsRight: [-1.81, 9.35, -1.34] } },
        { part: p('vctSolenoids'), seeThrough: [p('camCover'), 'oilFillerCap'], do: 'Look at both solenoid seals. Each must sit below the top of its solenoid connector, or it leaks oil.', tools: ['flashlight'], view: front, was: { vctSolenoidsLeft: [2.09, 9.92, 0.13], vctSolenoidsRight: [-2.09, 9.92, 0.13] } },
        { part: 'engineHarness', do: 'Clip the harness back onto the cover and its stud bolts.', tools: [], view, was: { engineHarness: [-1.46, 8.5, -2.58] } },
        ...(b.left ? [] : [
          { part: 'camSensors', do: 'Oil the O-rings of the camshaft sensors with clean engine oil and push the sensors in.', tools: [], view: rear, motion: fit(lift), fits: ['camSensors'], was: { camSensors: [-2.16, 9.92, -3.23] } },
          { part: 'camSensorBolts', do: 'Fit the sensor bolts and tighten them.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)', 'check']], view: rear, motion: fit(lift), fits: ['camSensorBolts'], was: { camSensorBolts: [-2.06, 9.91, -3.14] } },
          { part: 'camSensors', do: 'Plug both camshaft sensors in until they click.', tools: [], view: rear, was: { camSensors: [-2.16, 9.92, -3.23] } },
        ]),
        { part: p('camTimingConnectors'), do: 'Plug both timing solenoids in until they click, and fit a new tie strap.', tools: ['cableTie'], view: front, motion: fit([[0, 0, .2], [0, .5, 1.5]]), fits: [p('camTimingConnectors')], was: { camTimingConnectorsLeft: [2.2, 10.11, 0.58], camTimingConnectorsRight: [-2.2, 10.11, 0.58] } },
        ...(b.left ? [] : [
          { part: 'pcmEngineConnector', do: 'Plug the engine harness into the engine computer and close its lever. Fit the connector next to it and the two wire retainers.', tools: [], view: V([-7, 15, 0], [-5.4, 10.2, -3.2]), was: { pcmEngineConnector: [-5.38, 10.35, -2.65] } },
        ]),
        { part: p('wastegateHose'), do: 'Push the wastegate hose back on and fit a new tie strap.', tools: ['cableTie'], view: v([8.5, 15, 3.5], [2.2, 9.8, -1.3]), motion: fit(m([0, .3, 0], [-.4, 2, .4])), fits: [p('wastegateHose')], was: { wastegateHoseLeft: [2.29, 9.59, -1.22], wastegateHoseRight: [-2.29, 9.59, -1.22] } },
        ...(b.left ? [
          { part: 'dipstick', do: 'Push the dipstick all the way in.', tools: [], view: V([8, 14.5, 7], [3, 9.2, .2]), fits: ['dipstick'], was: { dipstick: [2.6, 7.85, -0.37] } },
        ] : [
          { part: p('camCover'), do: 'Clip the coolant hose back onto the cover stud. Fit the charge air pipe bracket and its two nuts.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '53 in-lb (6 N·m)']], view, was: { camCoverRight: [-1.82, 9.54, -1.34] } },
          { part: p('camCover'), do: 'Push the PCV tube onto the oil separator until it locks.', tools: [], view: front, was: { camCoverRight: [-1.82, 9.54, -1.34] } },
        ]),
      ],
    },
    ['vctSwap' + b.S]: {
      name: `Replace the ${b.word} camshaft timing solenoids`, safety: ['openEngine'],
      steps: [
        { part: p('vctSolenoids'), seeThrough: [p('head')], do: 'Look at the solenoids. Replace them one at a time, so that each bore stays open as short as you can.', tools: ['flashlight'], view: front, was: { vctSolenoidsLeft: [2.09, 9.92, 0.13], vctSolenoidsRight: [-2.09, 9.92, 0.13] } },
        { part: p('vctSolenoidBolts'), do: 'Remove the bolt of the solenoid.', tools: ['sockets', 'ratchet'], view: front, motion: pull([[0, 0, .2], [0, 0, 1.2]]), removes: [p('vctSolenoidBolts')], was: { vctSolenoidBoltsLeft: [1.9, 9.59, 0.35], vctSolenoidBoltsRight: [-1.9, 9.59, 0.35] } },
        { part: p('vctSolenoids'), do: 'Pull the solenoid straight forward out of its bore.', tools: [], stuck: ['If it sticks, turn it a little while you pull. Never pry on its connector.'], view: front, motion: pull([[0, 0, .3], [0, .8, 1.6]]), removes: [p('vctSolenoids')], was: { vctSolenoidsLeft: [2.09, 9.92, 0.13], vctSolenoidsRight: [-2.09, 9.92, 0.13] } },
        { part: p('vctSolenoids'), do: 'Push the new solenoid straight into the bore, its connector up.', tools: ['lintCloth'], stuck: ['Wipe the bore clean first. Let no dirt in.'], view: front, motion: fit([[0, 0, .3], [0, .8, 1.6]]), fits: [p('vctSolenoids')], was: { vctSolenoidsLeft: [2.09, 9.92, 0.13], vctSolenoidsRight: [-2.09, 9.92, 0.13] } },
        { part: p('vctSolenoidBolts'), do: 'Fit the bolt and tighten it in two stages.', tools: ['sockets', 'torqueIn', 'angleGauge'], specs: [['Torque', '71 in-lb (8 N·m), then 20°']], view: front, motion: fit([[0, 0, .2], [0, 0, 1.2]]), fits: [p('vctSolenoidBolts')], was: { vctSolenoidBoltsLeft: [1.9, 9.59, 0.35], vctSolenoidBoltsRight: [-1.9, 9.59, 0.35] } },
      ],
    },
  };
});

// the timing chains, with the front cover off: the steps of each bank, and the chain in the middle
const chain = V([3, 10.5, 11], [0, 7.8, .2]), guideTop = V([2.5, 10.5, 4], [.63, 8.87, .2]), sprocketView = V([-3, 6.5, 10], [0, 6.3, .2]), marks = ['Order', 'As the manual shows'];
const drive = banks.map(b => {
  const { p, v, m } = b, at = v([5.5, 12, 8], [1.5, 9.1, .1]), atTop = v([6, 15, 5], [1.8, 9.5, -.4]), lift = m([.125, .217, 0], [1.1, 1.9, 0]);
  const phasers = [p('intakeVct'), p('exhaustVct'), p('secondaryChain')], hold = { parts: phasers, move: [0, 0, 1.6] };
  return {
    tubeOut: [
      { part: p('valvetrainOilTubeBolts'), with: [p('valvetrainOilTube')], do: 'Remove the three bolts and the valve train oil tube.', tools: ['sockets', 'ratchet'], view: atTop, motion: pull(lift), removes: [p('valvetrainOilTubeBolts'), p('valvetrainOilTube')], was: { valvetrainOilTubeBoltsLeft: [1.79, 9.38, -0.34], valvetrainOilTubeBoltsRight: [-1.79, 9.38, -0.34] } },
      { part: p('intakeCam'), with: [p('exhaustCam')], do: 'Fit the camshaft holding tool onto the flats of both camshafts.', tools: ['camHolder'], view: atTop, was: { intakeCamLeft: [1.26, 9.38, -1.74], intakeCamRight: [-1.24, 9.38, -1.74] } },
    ],
    solenoidsOut: [
      { part: p('vctSolenoidBolts'), do: 'Remove the bolts of both timing solenoids.', tools: ['sockets', 'ratchet'], view: at, motion: pull([[0, 0, .2], [0, 0, 1.2]]), removes: [p('vctSolenoidBolts')], was: { vctSolenoidBoltsLeft: [1.9, 9.59, 0.27], vctSolenoidBoltsRight: [-1.9, 9.59, 0.27] } },
      { part: p('vctSolenoids'), do: 'Pull both solenoids out with a slight twist. Lay them on a clean cloth.', tools: ['lintCloth'], stuck: ['Keep dirt off them and out of their bores.'], view: at, motion: pull([[0, 0, .3], [0, .8, 1.6]]), removes: [p('vctSolenoids')], was: { vctSolenoidsLeft: [2.09, 9.92, 0.13], vctSolenoidsRight: [-2.09, 9.92, 0.13] } },
    ],
    phasersOut: [
      { part: p('secondaryTensioner'), with: [p('secondaryShoe')], do: 'Press the secondary tensioner down. Push the hold-down tool through the hole in the top of the mega cap into the back of the tensioner guide, so that it stays down.', tools: ['holdDown'], view: at, was: { secondaryTensionerLeft: [1.28, 8.53, 0.06], secondaryTensionerRight: [-1.28, 8.53, 0.06] } },
      { part: p('vctBolts'), do: 'Remove the two phaser bolts and throw them away.', tools: ['sockets', 'breakerBar'], stuck: ['The holding tool keeps the camshafts from turning.'], view: at, motion: pull(ahead), removes: [p('vctBolts')], was: { vctBoltsLeft: [1.65, 9.16, 0.12], vctBoltsRight: [-1.65, 9.16, 0.12] } },
      { part: p('intakeVct'), with: [p('exhaustVct'), p('secondaryChain')], do: 'Take both phasers off together with the secondary chain.', tools: [], view: at, motion: pull(ahead), removes: phasers, was: { intakeVctLeft: [1.26, 9.38, 0.14], intakeVctRight: [-1.26, 9.38, 0.14] } },
    ],
    tensionerOut: [
      { part: p('secondaryShoe'), do: 'Take the hold-down tool out and the tensioner shoe off.', tools: [], view: at, motion: pull(ahead), removes: [p('secondaryShoe')], was: { secondaryShoeLeft: [1.41, 8.74, 0.06], secondaryShoeRight: [-1.41, 8.74, 0.06] } },
      { part: p('secondaryTensioner'), do: 'Push the secondary tensioner up out of the mega cap from below. Never use it again.', tools: [], view: at, motion: pull(lift), removes: [p('secondaryTensioner')], was: { secondaryTensionerLeft: [1.28, 8.53, 0.06], secondaryTensionerRight: [-1.28, 8.53, 0.06] } },
    ],
    phasersIn: [
      { part: p('secondaryTensioner'), do: 'Oil the O-rings of the new secondary tensioner and its bore in the mega cap. Push it down until it snaps in and sits all the way down.', tools: ['gloves'], stuck: ['Leave its shipping clip on for now.'], view: at, motion: fit(lift), fits: [p('secondaryTensioner')], was: { secondaryTensionerRight: [-1.28, 8.53, 0.06], secondaryTensionerLeft: [1.28, 8.53, 0.06] } },
      { part: p('secondaryShoe'), do: 'Fit the tensioner shoe.', tools: [], view: at, motion: fit(ahead), fits: [p('secondaryShoe')], was: { secondaryShoeRight: [-1.41, 8.74, 0.06], secondaryShoeLeft: [1.41, 8.74, 0.06] } },
      { part: p('secondaryTensioner'), do: 'Pull the shipping clip out of the tensioner and throw it away.', tools: ['needlePliers'], view: at, was: { secondaryTensionerRight: [-1.28, 8.53, 0.06], secondaryTensionerLeft: [1.28, 8.53, 0.06] } },
      { part: p('secondaryChain'), with: [p('intakeVct'), p('exhaustVct')], do: 'Lay the secondary chain around both new phasers, its colored links on their timing marks.', tools: [], view: at, fits: phasers, pose: hold, was: { secondaryChainRight: [-1.65, 9.16, 0.06], secondaryChainLeft: [1.65, 9.16, 0.06] } },
      { part: p('intakeVct'), with: [p('exhaustVct'), p('secondaryChain')], do: 'Set the phasers and the chain onto the camshafts, the holes of the phasers over the dowel pins.', tools: [], stuck: ['Turn a camshaft a little if a pin doesn’t line up.'], view: at, motion: fit(ahead), pose: { parts: phasers, move: [0, 0, 0] }, was: { intakeVctRight: [-1.26, 9.38, 0.14], intakeVctLeft: [1.26, 9.38, 0.14] } },
      { part: p('vctBolts'), do: 'Fit two new phaser bolts and tighten them.', tools: ['sockets', 'torqueFt'], specs: [['Torque', '30 ft-lb (40 N·m)']], view: at, motion: fit(ahead), fits: [p('vctBolts')], was: { vctBoltsRight: [-1.65, 9.16, 0.12], vctBoltsLeft: [1.65, 9.16, 0.12] } },
      { part: p('vctBolts'), do: 'Loosen both bolts one full turn.', tools: ['sockets', 'breakerBar'], view: at, was: { vctBoltsRight: [-1.65, 9.16, 0.12], vctBoltsLeft: [1.65, 9.16, 0.12] } },
      { part: p('vctBolts'), do: 'Tighten both bolts again. Then turn each by the angle.', tools: ['sockets', 'torqueFt', 'angleGauge', 'breakerBar'], specs: [['Torque', '18 ft-lb (25 N·m), then 180°']], view: at, was: { vctBoltsRight: [-1.65, 9.16, 0.12], vctBoltsLeft: [1.65, 9.16, 0.12] } },
      { part: p('secondaryShoe'), do: 'Press the tensioner shoe down until it bottoms, then let go. The tensioner springs up and takes up the chain.', tools: [], view: at, was: { secondaryShoeRight: [-1.41, 8.74, 0.06], secondaryShoeLeft: [1.41, 8.74, 0.06] } },
    ],
    solenoidsIn: [
      { part: p('vctSolenoids'), do: 'Push both solenoids into their bores with a slight twist, their connectors up.', tools: ['lintCloth'], stuck: ['Never force one. If it is hard to push in, look for burrs or dirt on it and in its bore.'], view: at, motion: fit([[0, 0, .3], [0, .8, 1.6]]), fits: [p('vctSolenoids')], was: { vctSolenoidsLeft: [2.09, 9.92, 0.13], vctSolenoidsRight: [-2.09, 9.92, 0.13] } },
      { part: p('vctSolenoidBolts'), do: 'Fit both solenoid bolts and tighten them. Then turn each by the angle.', tools: ['sockets', 'torqueIn', 'angleGauge'], specs: [['Torque', '71 in-lb (8 N·m), then 20°']], view: at, motion: fit([[0, 0, .2], [0, 0, 1.2]]), fits: [p('vctSolenoidBolts')], was: { vctSolenoidBoltsLeft: [1.9, 9.59, 0.27], vctSolenoidBoltsRight: [-1.9, 9.59, 0.27] } },
    ],
    tubeIn: [
      { part: p('intakeCam'), with: [p('exhaustCam')], do: 'Take the camshaft holding tool off.', tools: [], view: atTop, was: { intakeCamRight: [-1.24, 9.38, -1.74], intakeCamLeft: [1.26, 9.38, -1.74] } },
      { part: p('valvetrainOilTubeBolts'), with: [p('valvetrainOilTube')], do: 'Fit the valve train oil tube and tighten its three bolts. Then turn each by the angle.', tools: ['sockets', 'torqueIn', 'angleGauge'], specs: [['Torque', '71 in-lb (8 N·m), then 45°']], view: atTop, motion: fit(lift), fits: [p('valvetrainOilTubeBolts'), p('valvetrainOilTube')], was: { valvetrainOilTubeBoltsRight: [-1.79, 9.38, -0.34], valvetrainOilTubeBoltsLeft: [1.79, 9.38, -0.34] } },
    ],
  };
});
const [L, R] = drive;

export default {
  ...perBank[0], ...perBank[1],
  timingOff: {
    name: 'Take the timing chains and the phasers off', safety: ['openEngine'],
    steps: [
      { part: 'crankSprocket', do: 'Screw the old pulley bolt and its washer into the crankshaft.', tools: ['sockets', 'ratchet'], stuck: ['If the bolt bottoms out before the washer is tight, put a spacer under the washer.'], view: sprocketView, was: { crankSprocket: [0, 6.3, 0.13] } },
      { part: 'crankSprocket', do: 'Turn the crankshaft clockwise by the bolt until the timing marks of both intake phasers line up.', tools: ['sockets', 'breakerBar', 'flashlight'], specs: [marks, ['Direction', 'Clockwise only']], view: chain, was: { crankSprocket: [0, 6.3, 0.13] } },
      ...L.tubeOut, ...R.tubeOut,
      { part: 'crankSprocket', do: 'Remove the old pulley bolt and its washer.', tools: ['sockets', 'breakerBar'], stuck: ['The camshaft holding tools keep the engine from turning. If it turns, stop and line the marks up again.'], view: sprocketView, was: { crankSprocket: [0, 6.3, 0.13] } },
      { part: 'primaryChain', do: 'If you can’t see the colored links, mark the link at the mark of each intake phaser, and the two links on either side of the mark of the crankshaft sprocket.', tools: ['paintMarker'], view: chain, was: { primaryChain: [0, 7.97, 0.2] } },
      { part: 'primaryTensionerBolts', with: ['primaryTensioner'], do: 'Remove the two bolts and the primary chain tensioner.', tools: ['sockets', 'ratchet'], view: chain, motion: pull(ahead), removes: ['primaryTensionerBolts', 'primaryTensioner'], was: { primaryTensionerBolts: [-0.94, 6.94, 0.11] } },
      { part: 'primaryTensionerArm', do: 'Pull the tensioner arm off its pin.', tools: [], view: chain, motion: pull(ahead), removes: ['primaryTensionerArm'], was: { primaryTensionerArm: [-1.04, 7.66, 0.14] } },
      { part: 'primaryGuideLeftBolts', with: ['primaryGuideLeft'], do: 'Remove the two bolts and the lower left guide.', tools: ['sockets', 'ratchet'], view: chain, motion: pull(ahead), removes: ['primaryGuideLeftBolts', 'primaryGuideLeft'], was: { primaryGuideLeftBolts: [0.81, 7.19, 0.14] } },
      ...L.solenoidsOut, ...R.solenoidsOut,
      { part: 'primaryChain', do: 'Take the primary chain off. Never turn the crankshaft now until the chain is back on: pistons and valves can touch.', tools: [], view: chain, motion: pull(ahead), removes: ['primaryChain'], was: { primaryChain: [0, 7.97, 0.2] } },
      { part: 'crankSprocket', do: 'Slide the crankshaft sprocket off.', tools: [], view: sprocketView, motion: pull(ahead), removes: ['crankSprocket'], was: { crankSprocket: [0, 6.3, 0.13] } },
      { part: 'primaryGuideUpperBolt', with: ['primaryGuideUpper'], do: 'Remove the bolt by hand and take the upper left guide off.', tools: ['sockets', 'ratchet'], stuck: ['No power tools here. They can break the guide.'], view: guideTop, motion: pull(ahead), removes: ['primaryGuideUpperBolt', 'primaryGuideUpper'], was: { primaryGuideUpperBolt: [0.63, 8.87, 0.14] } },
      ...L.phasersOut, ...R.phasersOut,
      { part: 'primaryGuideRightBolts', with: ['primaryGuideRight'], do: 'Remove the two bolts by hand and take the right guide off.', tools: ['sockets', 'ratchet'], stuck: ['No power tools here. They can break the guide.'], view: chain, motion: pull(ahead), removes: ['primaryGuideRightBolts', 'primaryGuideRight'], was: { primaryGuideRightBolts: [-0.63, 8.87, 0.14] } },
      { part: 'timingGearBolts', with: ['timingGear'], do: 'Remove the nine bolts and the timing chain gear.', tools: ['sockets', 'ratchet'], view: chain, motion: pull(ahead), removes: ['timingGearBolts', 'timingGear'], was: { timingGearBolts: [0, 8.1, -0.06] } },
      { part: 'timingGearGasket', do: 'Take the gasket off and throw it away.', tools: ['scraper'], view: chain, motion: pull(ahead), removes: ['timingGearGasket'], was: { timingGearGasket: [0, 8.11, 0] } },
      ...L.tensionerOut, ...R.tensionerOut,
    ],
  },
  timingOn: {
    name: 'Fit the new timing chains and phasers', safety: ['openEngine'],
    supplies: ['Timing chain kit: the primary chain, 2 secondary chains, the guides, the tensioner arm, the primary tensioner and 2 secondary tensioners with their shoes', '4 camshaft phasers', '4 phaser bolts, new', 'Timing chain gear gasket', 'Clean engine oil, 5W-30'],
    steps: [
      { part: 'timingGearGasket', do: 'Clean the face on the block and lay a new gasket on.', tools: ['lintCloth'], view: chain, motion: fit(ahead), fits: ['timingGearGasket'], was: { timingGearGasket: [0, 8.11, 0] } },
      { part: 'timingGearBolts', with: ['timingGear'], do: 'Fit the timing chain gear. Tighten its nine bolts in order, then turn each by the angle.', tools: ['sockets', 'torqueIn', 'angleGauge'], specs: [['Torque', '89 in-lb (10 N·m), then 45°'], marks], view: chain, motion: fit(ahead), fits: ['timingGearBolts', 'timingGear'], was: { timingGearBolts: [0, 8.1, -0.06] } },
      { part: 'primaryGuideRightBolts', with: ['primaryGuideRight'], do: 'Fit the right guide and tighten its two bolts by hand.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], view: chain, motion: fit(ahead), fits: ['primaryGuideRightBolts', 'primaryGuideRight'], was: { primaryGuideRightBolts: [-0.63, 8.87, 0.14] } },
      ...R.phasersIn, ...L.phasersIn,
      { part: 'primaryGuideUpperBolt', with: ['primaryGuideUpper'], do: 'Fit the upper left guide and tighten its bolt by hand.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], view: guideTop, motion: fit(ahead), fits: ['primaryGuideUpperBolt', 'primaryGuideUpper'], was: { primaryGuideUpperBolt: [0.63, 8.87, 0.14] } },
      { part: 'crankSprocket', do: 'Slide the crankshaft sprocket on, its timing dot facing out.', tools: [], view: sprocketView, motion: fit(ahead), fits: ['crankSprocket'], was: { crankSprocket: [0, 6.3, 0.13] } },
      { part: 'primaryChain', do: 'Lay the primary chain on, its colored links on the marks of both intake phasers and of the crankshaft sprocket.', tools: [], stuck: ['Turn a camshaft a little to line up a mark.'], view: chain, motion: fit(ahead), fits: ['primaryChain'], was: { primaryChain: [0, 7.97, 0.2] } },
      { part: 'primaryGuideLeftBolts', with: ['primaryGuideLeft'], do: 'Fit the lower left guide and tighten its two bolts.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], view: chain, motion: fit(ahead), fits: ['primaryGuideLeftBolts', 'primaryGuideLeft'], was: { primaryGuideLeftBolts: [0.81, 7.19, 0.14] } },
      { part: 'primaryTensionerArm', do: 'Slide the tensioner arm onto its pin.', tools: [], view: chain, motion: fit(ahead), fits: ['primaryTensionerArm'], was: { primaryTensionerArm: [-1.04, 7.66, 0.14] } },
      { part: 'primaryTensioner', do: 'Release the ratchet of the new tensioner. Press the plunger in with the soft-jawed vise and lock it with a pin through both holes.', tools: ['softVise', 'lockPin'], view: chain, fits: ['primaryTensioner'], pose: { parts: ['primaryTensioner'], move: [0, 0, 1.6] }, was: { primaryTensioner: [-0.95, 6.94, 0.12] } },
      { part: 'primaryTensionerBolts', with: ['primaryTensioner'], do: 'Fit the tensioner and tighten its two bolts.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], stuck: ['Turn a camshaft a little to take the slack out of the chain if it doesn’t fit.'], view: chain, motion: fit(ahead), pose: { parts: ['primaryTensioner'], move: [0, 0, 0] }, fits: ['primaryTensionerBolts'], was: { primaryTensionerBolts: [-0.94, 6.94, 0.11] } },
      { part: 'primaryTensioner', do: 'Pull the lock pin out.', tools: ['pliers'], view: chain, was: { primaryTensioner: [-0.95, 6.94, 0.12] } },
      { part: 'primaryChain', do: 'Check every timing mark. Then count the links between the colored ones.', tools: ['flashlight'], specs: [['Right to left intake phaser', '48 links'], ['Left intake phaser to the crankshaft', '35 links']], stuck: ['Another count: take the chain off and lay it on again.'], view: chain, was: { primaryChain: [0, 7.97, 0.2] } },
      ...L.solenoidsIn, ...R.solenoidsIn,
      ...R.tubeIn, ...L.tubeIn,
    ],
  },
  fuelPressureOff: {
    name: 'Let the fuel pressure off', safety: ['fuelSpray', 'running', 'fumes'],
    steps: [
      { part: 'fuelPumpControl', do: 'Unplug the fuel pump control module. It sits on the left frame rail above the spare tire.', tools: ['flashlight'], stuck: ['Reach up from behind the left rear wheel.'], view: control, was: { fuelPumpControl: [3.87, 6.3, -43.46] } },
      { part: 'engineCover', do: 'Start the engine and let it idle until it stalls. Then crank it for about 5 seconds more.', tools: [], view: V([13, 17, 12], [0, 8.5, -1]), was: { engineCover: [0, 10.63, -1.24] } },
      { part: 'engineCover', do: 'Switch the ignition off.', tools: [], view: V([13, 17, 12], [0, 8.5, -1]), was: { engineCover: [0, 10.63, -1.24] } },
    ],
  },
  fuelPressureOn: {
    name: 'Bring the fuel pressure back', safety: ['fuelSpray'],
    steps: [
      { part: 'fuelPumpControl', do: 'Plug the fuel pump control module back in.', tools: ['flashlight'], view: control, was: { fuelPumpControl: [3.87, 6.3, -43.46] } },
      { part: 'fuelPump', do: 'Switch the ignition on for 3 seconds, then off. Do it a few times to build the pressure.', tools: [], view: pumpView, was: { fuelPump: [1.71, 10.31, -2.12] } },
      { part: 'hpFuelTube', seeThrough: ['fuelPumpShield'], do: 'Look at every fuel connection you opened. Start the engine only if all are dry.', tools: ['flashlight'], stuck: ['A wet fitting: switch off at once and tighten or reseat it before you go on.'], view: pumpClose, was: { hpFuelTube: [1.03, 10.17, -2.1] } },
    ],
  },
  fuelPumpOff: {
    name: 'Take the high-pressure fuel pump off', safety: ['fuelSpray'],
    steps: [
      { part: 'fuelPumpShield', do: 'Spread the openings of the noise shield a little and lift it off.', tools: [], view: pumpView, motion: pull(up), removes: ['fuelPumpShield'], was: { fuelPumpShield: [1.7, 10.52, -2.12] } },
      { part: 'fuelPump', do: 'Unplug the fuel pump.', tools: [], view: pumpClose, was: { fuelPump: [1.71, 10.31, -2.12] } },
      { part: 'fuelSupplyLine', do: 'Press the tab of the quick connector and pull the fuel line off the pump.', tools: ['rags'], stuck: ['Close the open line with a clean cap or tape.'], view: pumpClose, was: { fuelSupplyLine: [2.7, 8.24, -13.82] } },
      { part: 'hpFuelTube', do: 'Remove the nut of the tube bracket and throw it away.', tools: ['sockets', 'ratchet'], view: pumpClose, was: { hpFuelTube: [1.03, 10.17, -2.1] } },
      { part: 'hpFuelTube', do: 'Wrap a shop towel around the flare nut at the pump. Loosen it slowly and undo it.', tools: ['crowfoot', 'ratchet', 'rags', 'glasses'], stuck: ['The tube can be used again if only this nut was undone.'], view: pumpClose, motion: pull(tubeAway), was: { hpFuelTube: [1.03, 10.17, -2.1] } },
      { part: 'fuelPumpBolts', do: 'Loosen the two pump bolts one full turn at a time, in turns, until they are out. Throw them away.', tools: ['sockets', 'extension', 'ratchet'], view: pumpClose, motion: pull(pumpOut), removes: ['fuelPumpBolts'], was: { fuelPumpBolts: [1.62, 10.1, -2.12] } },
      { part: 'fuelPump', do: 'Lift the pump off. Throw its O-ring away.', tools: [], stuck: ['Never loosen any fitting or plug on the pump itself.'], view: pumpClose, motion: pull(pumpOut), removes: ['fuelPump'], was: { fuelPump: [1.71, 10.31, -2.12] } },
      { part: 'fuelPumpTappet', seeThrough: ['camCoverLeft', 'fuelPumpPlate'], do: 'Lift the roller tappet out of its bore and look at it.', tools: ['flashlight'], stuck: ['A flat spot or scoring on it: look at the pump and the cam lobe too, and replace what is damaged.'], view: pumpClose, motion: pull(pumpOut), removes: ['fuelPumpTappet'], was: { fuelPumpTappet: [1.5, 9.88, -2.12] } },
    ],
  },
  fuelPumpOn: {
    name: 'Fit the high-pressure fuel pump', safety: ['fuelSpray'], supplies: ['Fuel pump O-ring, new', '2 fuel pump bolts, new', 'Bracket nut of the high-pressure fuel tube, new', 'Clean engine oil, 5W-30'],
    steps: [
      { part: 'fuelPumpPlateBolt', with: ['fuelPumpPlate'], do: 'Remove the bolt of the mounting plate and lift the plate off the cover.', tools: ['sockets', 'ratchet'], view: pumpClose, pose: { parts: ['fuelPumpPlate', 'fuelPumpPlateBolt'], move: hoverPump }, was: { fuelPumpPlateBolt: [1.33, 10.2, -2.12] } },
      { part: 'crankPulley', do: 'Turn the crankshaft clockwise by its pulley bolt until the pump lobe of the camshaft is at its lowest point. Look into the bore to see it.', tools: ['sockets', 'breakerBar', 'flashlight', 'helper'], specs: [['Direction', 'Clockwise only. The other way can damage the engine']], stuck: ['Reach the pulley bolt from below, with the splash shield off.'], view: crank, was: { crankPulley: [0, 6.3, 1.41] } },
      { part: 'fuelPumpTappet', seeThrough: ['camCoverLeft'], do: 'Oil the bore, the cam lobe and the tappet with clean engine oil. Put the tappet in.', tools: ['gloves'], view: pumpClose, motion: fit(pumpOut), fits: ['fuelPumpTappet'], was: { fuelPumpTappet: [1.5, 9.88, -2.12] } },
      { part: 'fuelPumpPlate', do: 'Look at the seal and the two O-rings of the plate. Replace any that is damaged, and oil them.', tools: ['flashlight'], view: pumpClose, was: { fuelPumpPlate: [1.5, 10.2, -2.12] } },
      { part: 'fuelPump', fits: ['fuelPump'], pose: { parts: lifted, move: hoverPump }, do: 'Oil a new O-ring and fit it on the pump.', tools: ['gloves'], view: pumpClose, was: { fuelPump: [1.71, 10.31, -2.12] } },
      { part: 'fuelPumpPlate', with: ['fuelPump'], fits: ['fuelPumpBolts'], seeThrough: ['fuelPump', 'fuelPumpBolts'], do: 'Put the plate on the pump and push the new pump bolts through both.', tools: [], stuck: ['The faces must be free of dirt.'], view: pumpClose, was: { fuelPumpPlate: [1.5, 10.2, -2.12] } },
      { part: 'fuelPump', with: ['fuelPumpPlate', 'fuelPumpBolts', 'fuelPumpPlateBolt'], pose: { parts: lifted, move: [0, 0, 0] }, do: 'Set the pump and its plate on the cover. Start both pump bolts and the plate bolt by hand.', tools: [], view: pumpClose, motion: fit(pumpOut), was: { fuelPump: [1.71, 10.31, -2.12] } },
      { part: 'fuelPumpBolts', do: 'Run the two pump bolts down one full turn at a time, in turns, until their heads sit. This pulls the pump down evenly.', tools: ['sockets', 'extension', 'ratchet'], view: pumpClose, was: { fuelPumpBolts: [1.62, 10.1, -2.12] } },
      { part: 'fuelPumpBolts', do: 'Tighten each pump bolt in two stages.', tools: ['sockets', 'extension', 'torqueIn', 'angleGauge'], specs: [['Torque', '177 in-lb (20 N·m), then 45°']], view: pumpClose, was: { fuelPumpBolts: [1.62, 10.1, -2.12] } },
      { part: 'fuelPumpPlateBolt', seeThrough: ['fuelPump'], do: 'Tighten the plate bolt.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '89 in-lb (10 N·m)']], view: pumpClose, was: { fuelPumpPlateBolt: [1.33, 10.2, -2.12] } },
      { part: 'hpFuelTube', do: 'Oil the threads of the flare nut. Start it on the pump by hand, and a new bracket nut too.', tools: ['gloves'], view: pumpClose, motion: fit(tubeAway), was: { hpFuelTube: [1.03, 10.17, -2.1] } },
      { part: 'hpFuelTube', do: 'Tighten the flare nut in three stages. Hold the crowfoot at a right angle to the wrench, so that the reading stays true.', tools: ['crowfoot', 'torqueIn', 'torqueFt', 'angleGauge'], specs: [['Torque', '133 in-lb (15 N·m), then 30°, then 24 ft-lb (32 N·m)']], view: pumpClose, was: { hpFuelTube: [1.03, 10.17, -2.1] } },
      { part: 'hpFuelTube', do: 'Tighten the new bracket nut.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '71 in-lb (8 N·m)']], view: pumpClose, was: { hpFuelTube: [1.03, 10.17, -2.1] } },
      { part: 'fuelSupplyLine', do: 'Push the fuel line onto the pump until it clicks. Pull on it to be sure.', tools: [], view: pumpClose, was: { fuelSupplyLine: [2.7, 8.24, -13.82] } },
      { part: 'fuelPump', do: 'Plug the fuel pump in.', tools: [], view: pumpClose, was: { fuelPump: [1.71, 10.31, -2.12] } },
      { part: 'fuelPumpShield', do: 'Spread the noise shield a little and fit it over the pump.', tools: [], view: pumpView, motion: fit(up), fits: ['fuelPumpShield'], was: { fuelPumpShield: [1.7, 10.52, -2.12] } },
    ],
  },
};
