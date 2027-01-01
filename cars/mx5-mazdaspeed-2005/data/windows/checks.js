import { doorWindow } from './procedures.js';
const NOTHING = ['None of these', 'none'];
const inside = { from: [-2.4, 1.413, -13.524], at: [6.9, -1.487, -13.324] }, outside = { from: [14.4, 4.0, -18.6], at: [7.0, 1.4, -15.2] }, withGlass = { from: [-1.6, 2.221, -13.968], at: [7.1, 0.521, -13.968] };
const console_ = { from: [1.6, 0.71, -16.6], at: [0, -2.39, -13.9] }, motorPlug = { from: [4.2, -2.526, -10.323], at: [7, -3.226, -10.323] };
const open = ['removeDoorTrim', 'removeDoorScreen'], shut = ['fitDoorScreen', 'fitDoorTrim', 'testWindow'];
const smooth = { ask: 'Does the window move smoothly now?', no: 'none' };

export default {
  powerWindows: {
    start: 'compare', safety: ['windowPinch', 'fumes'],
    steps: {
      compare: { part: 'door_glass', do: 'Switch the ignition on. Run both windows down and up, one at a time.', specs: [['Doors', 'Open']], stuck: ['Hold the switch until each window stops.'], view: outside,
        ask: 'Which window is slow or jerky?', answers: [['Only this one', 'watch'], ['Both', 'engine'], ['Neither', 'fine']], was: { door_glass: [6.71, 1.45, -16.01] } },
      engine: { part: 'door_glass', do: 'Start the engine and run both windows again.', specs: [['Engine', 'Running']], stuck: ['Switch off the lights, fan and radio.'], view: outside,
        ask: 'How do the windows move now?', answers: [['Clearly faster', 'weakBattery'], ['No change', 'watch']], was: { door_glass: [6.71, 1.45, -16.01] } },
      watch: { part: 'door_glass', do: 'Watch the glass while a helper runs the window down and up.', tools: ['helper'], specs: [['Look at', 'The top edge of the glass']], stuck: ['Listen at the door for the motor.'], view: outside,
        ask: 'What does the glass do?', answers: [['Moves, but slowly or in jerks', 'runs'], ['Stays still while the motor runs', 'trimCable'], ['Stays still, motor silent', 'trimVolts'], ['Moves smoothly', 'none']], was: { door_glass: [6.71, 1.45, -16.01] } },
      runs: { run: 'cleanRuns', to: 'afterRuns' },
      afterRuns: { part: 'door_glass', do: 'Run the window down and up once more.', specs: [['Compare with', 'The other window']], stuck: ['Wait a minute if the motor is hot.'], view: outside,
        ask: 'How does it move now?', answers: [['Smoothly', 'dryRuns'], ['Better, but still slow or jerky', 'trimVolts'], ['No change', 'trimVolts']], was: { door_glass: [6.71, 1.45, -16.01] } },

      trimCable: { run: 'removeDoorTrim', to: 'screenCable' },
      screenCable: { run: 'removeDoorScreen', to: 'cableFirst' },
      cableFirst: { part: 'door_regulator_cables', do: 'Look at the regulator through the openings with a flashlight.', tools: ['flashlight'], specs: [['Ignition', 'Off']], stuck: ['Follow each cable from the drum to the carrier plate.'], view: inside, seeThrough: ['door_shell', 'door_glass'],
        ask: 'What do you see?', answers: [['Cable broken, frayed or off its pulley', 'wornRegulator'], ['Glass loose on the carrier plate', 'looseGlass'], NOTHING], was: { door_regulator_cables: [7.45, -2.14, -12.54] } },

      trimVolts: { run: 'removeDoorTrim', to: 'screenVolts' },
      screenVolts: { run: 'removeDoorScreen', to: 'volts' },
      volts: { part: 'door_window_motor_connector', do: 'Leave the motor plugged in. Measure across its two wires while a helper holds the window switch up.', tools: ['helper', 'multimeter'], specs: [['Ignition', 'On'], ['Compare with', 'Voltage at the battery'], ['Location', 'Lower front opening of the door']], stuck: ['Slide the probes in beside the wires at the back of the connector.', 'A minus sign only means the probes are swapped.', 'Measure while the glass moves, not at the end of its travel.'], view: motorPlug, seeThrough: ['door_shell'],
        ask: 'How much voltage does the motor get?', answers: [['Within 1.5 V of the battery', 'free'], ['More than 1.5 V less', 'switchOut'], ['None', 'switchOut']], was: { door_window_motor_connector: [7.06, -3.22, -10.29] } },

      switchOut: { run: 'liftWindowSwitch', to: 'supply' },
      supply: { part: 'door_window_switch_connector', do: 'Switch the ignition on. Measure between the brown and black wires while a helper holds the window switch up.', tools: ['helper', 'multimeter'], specs: [['Power', 'Brown'], ['Ground', 'Black'], ['Compare with', 'Voltage at the battery']], stuck: ['Leave the switch plugged in. Slide the probes in beside the wires.'], view: console_, seeThrough: ['door_window_switch'],
        ask: 'How much voltage does the switch get?', answers: [['Within 1 V of the battery', 'output'], ['More than 1 V less, or none', 'weakSupply']], was: { door_window_switch_connector: [0, -2.95, -13.98] } },
      output: { part: 'door_window_switch_connector', do: 'Measure across the two wires of this motor while a helper holds the window switch up.', tools: ['helper', 'multimeter'], specs: [['Driver’s motor', 'White/red and green/red'], ['Passenger’s motor', 'Red/green and red/black']], stuck: ['Leave the switch plugged in.', 'Compare with the voltage between brown and black.'], view: console_, seeThrough: ['door_window_switch'],
        ask: 'How much voltage comes out of the switch?', answers: [['Nearly the same as goes in', 'doorWiring'], ['Over 0.5 V less, or none', 'wornSwitch']], was: { door_window_switch_connector: [0, -2.95, -13.98] } },

      free: { run: 'freeGlass', to: 'glassByHand' },
      glassByHand: { part: 'door_glass', do: 'Take off the tape and slide the glass down and up by hand.', specs: [['Hold', 'Both ends of the top edge']], stuck: ['Don’t let go. The glass isn’t bolted to anything.', 'Tape and wedge the glass at the top again afterward.'], view: withGlass, seeThrough: ['door_shell'],
        ask: 'How does the glass slide?', answers: [['Stiff all the way, but straight', 'dirtyGuides'], ['Tips or catches', 'bushing'], ['Easily', 'empty']], was: { door_glass: [6.71, 1.45, -16.01] } },
      bushing: { part: 'door_glass_bushing', do: 'Look at the guide bushing at the lower rear corner of the glass.', tools: ['flashlight'], specs: [['Location', 'Upper rear opening of the door']], stuck: ['Look at the bottom of the door for broken pieces.', 'Wiggle the rear of the glass. A good bushing has little play.'], view: { from: [4.8, 0.673, -17.934], at: [7.4, 0.173, -17.934] }, seeThrough: ['door_shell', 'door_rear_guide'],
        ask: 'What does the bushing look like?', answers: [['Worn, cracked, sticky or missing', 'wornBushing'], ['Good', 'outOfLine']], was: { door_glass_bushing: [7.31, 0.15, -17.91] } },
      empty: { part: 'door_regulator_carrier', do: 'With the glass wedged at the top, run the carrier plate down, then up to just below the glass.', specs: [['Ignition', 'On']], stuck: ['Check that the wedge and tape hold before you start.', 'Stop before the carrier plate touches the glass.'], view: inside, seeThrough: ['door_shell'], pose: doorWindow(30, ['door_regulator_carrier']),
        ask: 'How does the carrier plate move?', answers: [['Slowly all the way', 'cable'], ['Slows or jerks at one spot', 'rail'], ['Fast and smooth', 'outOfLine']], was: { door_regulator_carrier: [7.37, -0.29, -14.84] } },
      rail: { part: 'door_regulator', do: 'Look at the rail where the carrier plate slowed down.', tools: ['flashlight'], specs: [['Ignition', 'Off']], stuck: ['Shine a flashlight along the rail from above.'], view: inside, seeThrough: ['door_shell'],
        ask: 'What does the rail look like?', answers: [['Bent, dented or cracked', 'wornRegulator'], ['Dirty or dry', 'dryRail'], ['Straight and greased', 'outOfLine']], was: { door_regulator: [7.26, -2.28, -14.67] } },
      cable: { part: 'door_regulator_cables', do: 'Look at both cables, the pulley and the rail.', tools: ['flashlight'], specs: [['Ignition', 'Off']], stuck: ['Run a cloth along each cable. It catches on broken strands.'], view: inside, seeThrough: ['door_shell'],
        ask: 'What do you see?', answers: [['Frayed, kinked or slack cable', 'wornRegulator'], ['Dry or dirty grease', 'dryRail'], ['Everything clean and greased', 'weakMotor']], was: { door_regulator_cables: [7.45, -2.14, -12.54] } },
    },
    ends: {
      fine: { ok: true, name: 'Windows work', why: 'Both windows move smoothly.' },
      weakBattery: { name: 'Low battery voltage', why: 'Both windows are faster with the engine running.', part: 'door_glass', parts: [], view: outside,
        procedures: ['checkBattery', 'testWindow'], after: { ask: 'Are both windows fast with the engine off?', no: 'watch' }, was: { door_glass: [6.71, 1.45, -16.01] } },
      dryRuns: { name: 'Dry glass runs', why: 'The window moves smoothly after the runs were cleaned and lubricated.', part: 'door_front_guide', parts: [], view: outside,
        procedures: ['cleanRuns', 'testWindow'], after: { ask: 'Does the window move smoothly now?', no: 'trimVolts' }, was: { door_front_guide: [6.92, -0.22, -13.09] } },
      looseGlass: { name: 'Glass loose on the regulator', why: 'The motor moves the carrier plate, but the glass doesn’t follow.', part: 'door_regulator_carrier', parts: [],
        procedures: [...open, 'freeGlass', 'boltGlass', 'adjustGlass', ...shut], after: smooth },
      wornRegulator: { name: 'Window regulator worn or damaged', why: 'The cable or the rail of the regulator is damaged.', part: 'door_regulator', parts: ['door_regulator'],
        procedures: [...open, 'freeGlass', 'removeDoorGlass', 'removeFrontGuide', 'disconnectBattery', 'removeRegulator', 'splitMotor', 'swapRegulator', 'joinMotor', 'fitRegulator', 'fitFrontGuide', 'fitDoorGlass', 'connectBattery', 'boltGlass', 'adjustGlass', ...shut], after: smooth },
      weakMotor: { name: 'Window motor weak', why: 'The motor gets enough voltage, but moves the empty, clean rail slowly.', part: 'door_window_motor', parts: ['door_window_motor'],
        procedures: [...open, 'freeGlass', 'removeDoorGlass', 'removeFrontGuide', 'disconnectBattery', 'removeRegulator', 'splitMotor', 'joinMotor', 'fitRegulator', 'fitFrontGuide', 'fitDoorGlass', 'connectBattery', 'boltGlass', 'adjustGlass', ...shut], after: smooth },
      dirtyGuides: { name: 'Dirty glass guides', why: 'The glass slides stiffly by hand, without the regulator.', part: 'door_rear_guide', parts: [],
        procedures: [...open, 'freeGlass', 'cleanGuides', 'boltGlass', ...shut], after: smooth },
      wornBushing: { name: 'Glass guide bushing worn', why: 'The glass tips or catches, and the bushing is worn or missing.', part: 'door_glass_bushing', parts: ['door_glass_bushing'],
        procedures: [...open, 'freeGlass', 'removeRearGuide', 'replaceGuideBushing', 'fitRearGuide', 'cleanGuides', 'boltGlass', 'adjustGlass', ...shut], after: smooth },
      outOfLine: { name: 'Rail or rear guide out of line', why: 'The parts are in good shape, but the window binds.', part: 'door_regulator_nuts', parts: [],
        procedures: [...open, 'freeGlass', 'cleanGuides', 'boltGlass', 'alignRail', 'adjustGlass', ...shut], after: smooth },
      dryRail: { name: 'Dry or dirty regulator rail', why: 'The carrier plate moves slowly, and its grease is dry or dirty.', part: 'door_regulator', parts: [],
        procedures: [...open, 'freeGlass', 'greaseRail', 'boltGlass', ...shut], after: smooth },
      wornSwitch: { name: 'Window switch worn', why: 'The switch gets enough voltage, but passes on too little.', part: 'door_window_switch', parts: ['door_window_switch'], view: console_,
        procedures: [...open, 'liftWindowSwitch', 'replaceWindowSwitch', 'seatWindowSwitch', ...shut], after: smooth, was: { door_window_switch: [0, -2.53, -13.9] } },
      weakSupply: { name: 'Weak supply to the window switch', why: 'Too little voltage reaches the switch.', part: 'door_window_switch_connector', parts: [], view: console_,
        procedures: [...open, 'liftWindowSwitch', 'cleanWindowSupply', 'seatWindowSwitch', ...shut], after: smooth, was: { door_window_switch_connector: [0, -2.95, -13.98] } },
      doorWiring: { name: 'Door wiring damaged', why: 'The voltage is good at the switch, but too low at the motor.', part: 'door_harness', parts: [],
        procedures: [...open, 'liftWindowSwitch', 'repairMotorWiring', 'seatWindowSwitch', ...shut], after: smooth },
      none: { name: 'Cause not found', advice: ['Write down what each check showed.', 'Repeat the checks when the window is slow. Some faults show only in the cold or when the motor is hot.', 'If you fixed one cause already, go through the checks once more. Two causes at once are common.'] },
    },
    undo: { cleanRuns: 'testWindow', removeDoorTrim: 'fitDoorTrim', removeDoorScreen: 'fitDoorScreen', freeGlass: 'boltGlass', liftWindowSwitch: 'seatWindowSwitch' },
  },
};
