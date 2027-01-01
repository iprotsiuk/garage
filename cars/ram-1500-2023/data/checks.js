// Jobs that start with finding the cause. Rules: docs/checks.md
import { front } from './procedures.js';
import causes from './causes/checks.js';

const both = { part: 'accessoryBelt', with: ['waterPumpBelt'], view: front };
const stop = { from: [2.6, 9.454, 6.8], at: [1.6, 8.754, 2.0] }, hydraulic = { from: [2.4, 8.654, 7.6], at: [1.4, 8.154, 2.3] }, spring = { from: [3.6, 10.054, 8.4], at: [2.0, 9.154, 2.3] };
const beltsOff = ['disconnectBattery', 'removePumpBelt', 'removeMainBelt'], beltsOn = ['checkPulleys', 'fitMainBelt', 'fitPumpBelt', 'connectBattery', 'checkBelts'];
const quietNow = { ask: 'Is the noise gone?', no: 'wobble' };

const springTest = { part: 'beltTensionerSpring', view: spring, do: 'Turn the spring tensioner slowly clockwise and let it back slowly.', tools: ['beltTool'],
  specs: [['Tool goes on', 'Bolt in the middle of its pulley']], stuck: ['Don’t turn the bolt in the lower, round end. It holds the tensioner.'],
  motion: { kind: 'swing', pivot: [2.25, 8.554, 2.0], axis: [0, 0.054, 0.999], deg: -14 }, ask: 'How does it move?' };

export default {
  ...causes,
  beltNoise: {
    start: 'look', safety: ['cold', 'running', 'outside', 'batterySpark', 'power48', 'springBack', 'pumpBeltOnce'],
    steps: {
      look: { ...both, do: 'Turn the ignition off, take the key fob out and open the hood. Look at both belts without touching them.', tools: ['flashlight'],
        specs: [['Can be tightened', 'No, neither belt']], stuck: ['Small cracks across the ribs are normal. So is fraying at the edges of the main belt.', 'The main belt has two tensioners. If it slips, the usual causes are a worn belt, tensioner or pulley, oil or coolant, or a tensioner stop fitted upside down.'],
        ask: 'How do the belts look?', answers: [['Cracks along a rib, missing pieces or shiny ribs', 'wornBelts'], ['Wet with oil or coolant', 'wet'], ['None of these', 'bracket']] },
      bracket: { part: 'beltTensionerStop', view: stop, do: 'Look at the stop between the two tensioners, without touching the belts. Its two bolts must be at the top.', tools: ['flashlight'],
        ask: 'Where are the two bolts?', answers: [['At the top', 'wobble'], ['At the bottom', 'stopTurned']] },
      wobble: { part: 'crankPulley', view: front, do: 'Have a helper start the engine in Park. Watch the big pulley on the crankshaft from the side of the truck.', tools: ['helper', 'flashlight'],
        ask: 'Does it wobble?', answers: [['Yes', 'crank'], ['No', 'listen']] },
      listen: { ...both, do: 'Listen from the side of the truck while the engine idles.', tools: [],
        specs: [['Squeal', 'High, lasts for seconds'], ['Chirp', 'Short, again and again']], ask: 'What do you hear?', answers: [['Squeal or chirp', 'reach'], ['Rumble, grinding or rattle', 'stetho'], ['Nothing', 'load']] },
      load: { ...both, do: 'Turn on the A/C at full cold, the headlights and the rear defroster. Have the helper rev the engine gently a few times.', tools: ['helper'],
        stuck: ['Slip often shows only when the belt has to pull hard, or after a cold, damp night.'], ask: 'Any noise now?', answers: [['Squeal or chirp', 'reach'], ['Rumble, grinding or rattle', 'stetho'], ['Nothing', 'quiet']] },
      stetho: { part: 'beltTensionerSpring', with: ['beltTensionerHydraulic', 'acCompressor', 'waterPump'], view: front, do: 'With the engine idling, listen at the bolt of each tensioner, then at the other pulleys.', tools: ['stethoscope'],
        stuck: ['Listen again at 1,500 rpm.', 'The motor generator hums under a heavy electric load. That is normal.'],
        ask: 'Which one is loudest?', answers: [['Hydraulic tensioner', 'hydraulicWorn'], ['Spring tensioner', 'springWorn'], ['A/C or water pump', 'drivenOn'], ['Can’t tell', 'ready']] },
      reach: { ...both, do: 'Stop the engine. See if the spray reaches the ribs of both belts from an arm’s length.', tools: ['waterSpray'], specs: [['Use', 'Plain water only']], ask: 'Does it?', answers: [['Yes', 'water'], ['No', 'beltAge']] },
      water: { ...both, do: 'Let the engine idle. Mist water on the ribs of one belt, then the other.', tools: ['waterSpray', 'glasses'],
        stuck: ['Keep the water off the motor generator.'], ask: 'What does the water do?',
        answers: [['Main belt gets louder', 'beltAge'], ['Pump belt gets louder', 'pumpBeltAge'], ['Quiet for a moment', 'track'], ['No change', 'ready']] },
      track: { ...both, do: 'Watch the pulleys from the side while the engine idles.', tools: ['flashlight'], ask: 'Does one wobble?', answers: [['The big one on the crankshaft', 'crank'], ['Another one', 'ready'], ['None', 'grooves']] },
      grooves: { ...both, do: 'Stop the engine. Look at how the ribs sit on each pulley.', tools: ['flashlight'], ask: 'How do the belts sit?', answers: [['One groove off, or over an edge', 'offGroove'], ['Straight, in all grooves', 'crooked']] },
      beltAge: { ...both, do: 'Stop the engine. Find out if both belts were replaced lately, by you or by a shop.', ask: 'Are both belts new?', answers: [['No, or not sure', 'powerOff'], ['Yes', 'ready']] },
      pumpBeltAge: { ...both, do: 'Stop the engine. Find out if the water pump belt was replaced lately, by you or by a shop.', ask: 'Is it new?', answers: [['No, or not sure', 'pumpBelt'], ['Yes', 'ready']] },
      powerOff: { run: 'disconnectBattery', to: 'strut' },
      strut: { part: 'beltTensionerHydraulic', with: ['beltTensionerStrut'], view: hydraulic, do: 'Look at the strut of the hydraulic tensioner and at its arm. Don’t turn it: the stop is in the way.', tools: ['flashlight'],
        ask: 'How does the strut look?', answers: [['Dry, no damage', 'springArm'], ['Oil on it, or damage', 'hydraulicWorn']] },
      springArm: { ...springTest, answers: [['Smooth and firm', 'wornBelts'], ['Sticks, jerks or feels loose', 'springWorn']] },
      ready: { ...both, do: 'Stop the engine. For the next check both belts have to come off.', specs: [['You need', 'A new water pump belt and the stretch belt tool'], ['Old water pump belt', 'Can’t go back on']],
        ask: 'Do you have both?', answers: [['Yes', 'powerOffAll'], ['No', 'getBelt']] },
      powerOffAll: { run: 'disconnectBattery', to: 'springFirst' },
      springFirst: { ...springTest, answers: [['Smooth and firm', 'pumpBeltOff'], ['Sticks, jerks or feels loose', 'springWorn']] },
      pumpBeltOff: { run: 'removePumpBelt', to: 'mainBeltOff' },
      mainBeltOff: { run: 'removeMainBelt', to: 'hydraulicFree' },
      hydraulicFree: { part: 'beltTensionerHydraulic', with: ['beltTensionerStrut'], view: hydraulic, do: 'Turn the hydraulic tensioner slowly clockwise and let it back slowly.', tools: ['halfBar'],
        specs: [['Drive', '1/2 in only'], ['Square hole', 'In the arm, just below its pulley']], motion: { kind: 'swing', pivot: [2.05, 7.794, 2.0], axis: [0, 0.054, 0.999], deg: -9 },
        ask: 'How does it move?', answers: [['Smooth and firm, strut dry', 'spin'], ['Sticks, feels loose or leaks oil', 'hydraulicWorn']] },
      spin: { part: 'motorGenerator', with: ['acCompressor', 'waterPump', 'beltTensionerHydraulic', 'beltTensionerSpring'], view: front, do: 'Turn and rock every pulley by hand, but not the big one on the crankshaft.', tools: [],
        ask: 'Which one is rough, loose or noisy?', answers: [['Hydraulic tensioner', 'hydraulicWorn'], ['Spring tensioner', 'springWorn'], ['Another one', 'driven'], ['None of them', 'none']] },
    },
    ends: {
      wornBelts: { name: 'Worn belts', why: 'The belts show wear, or a belt squeals although the spring tensioner moves well and the strut of the other one is dry. Then worn belts are likely. The water pump belt has to come off too, so both get replaced.', part: 'accessoryBelt', parts: ['accessoryBelt', 'waterPumpBelt'], procedures: [...beltsOff, ...beltsOn], after: quietNow },
      pumpBelt: { name: 'Water pump belt slips', why: 'It got louder with water on it. It has no tensioner, so a worn one can only be replaced.', part: 'waterPumpBelt', parts: ['waterPumpBelt'], procedures: ['disconnectBattery', 'removePumpBelt', 'checkPump', 'fitPumpBelt', 'connectBattery', 'checkBelts'], after: quietNow },
      stopTurned: { name: 'Tensioner stop upside down', why: 'The bolts of the stop are at the bottom. That makes the belt squeal or slip.', part: 'beltTensionerStop', parts: [], procedures: ['disconnectBattery', 'turnStop', 'connectBattery', 'checkBelts'], after: quietNow },
      hydraulicWorn: { name: 'Hydraulic tensioner', why: 'It is noisy, sticks, feels loose, leaks oil or is damaged, or its pulley is rough. Then it may not keep the main belt tight.', part: 'beltTensionerHydraulic', parts: ['beltTensionerHydraulic', 'waterPumpBelt'], procedures: [...beltsOff, 'removeHydraulicTensioner', 'fitHydraulicTensioner', ...beltsOn], after: quietNow },
      springWorn: { name: 'Spring tensioner', why: 'It is noisy, sticks or feels loose, or its pulley is rough. Then it may not keep the main belt tight.', part: 'beltTensionerSpring', parts: ['beltTensionerSpring', 'waterPumpBelt'], procedures: [...beltsOff, 'removeSpringTensioner', 'fitSpringTensioner', ...beltsOn], after: quietNow },
      offGroove: { name: 'Belt in the wrong grooves', why: 'A belt doesn’t sit in all grooves of its pulleys. It gets damaged that way, so both are replaced.', part: 'accessoryBelt', parts: ['accessoryBelt', 'waterPumpBelt'], procedures: [...beltsOff, ...beltsOn], after: quietNow },
      wet: { name: 'Oil or coolant on the belts', why: 'A wet belt slips.', part: 'accessoryBelt', advice: ['Find the leak and have it repaired first. Look above the wet place.', 'Oil: replace both belts. Oil soaks into them and can’t be washed out.', 'Coolant: disconnect the battery, then rinse the belts and pulleys with clean water. Keep the water off the motor generator and its cable.', 'Replace belts that had coolant on them only if they still slip once they are dry.', 'If it is coolant, check its level with a cold engine and don’t drive with too little.'] },
      crooked: { name: 'A pulley may be out of line', why: 'Water stopped the noise for a moment, and the belts sit right. That points to a pulley that isn’t in line with the others.', part: 'motorGenerator', advice: ['Have a shop measure the pulleys with a laser.', 'If the motor generator was off before, have its bolts checked first. They set the place of its pulley.', 'If the spring tensioner was off before, check that the pin on its back sits in its hole.'] },
      crank: { name: 'Crankshaft pulley wobbles', why: 'It drives both belts. It may be loose or coming apart.', part: 'crankPulley', advice: ['Stop the engine and don’t drive. The pulley can come off or throw the belts.', 'Have a shop check the pulley and its bolt. It is pressed on and needs a puller.'] },
      driven: { name: 'Rough pulley on a driven part', why: 'A pulley that is rough, loose or noisy without a belt points to a worn bearing.', part: 'waterPump', advice: ['Both belts are off now. Don’t start the engine like this: without its belt the water pump stands still.', 'If the part gets replaced here, do that first and fit the belts afterwards. The new water pump belt can be fitted only once.', 'If the truck goes to a shop, have it towed. “Start” only puts the belts and the battery cable back.', 'The motor generator works with 48 V, and the A/C holds refrigerant under pressure. Leave these two to a shop.'] },
      drivenOn: { name: 'A driven part is noisy', why: 'The noise is loudest at the A/C compressor or the water pump. A worn bearing is likely.', part: 'waterPump', advice: ['Have a shop confirm it before you buy a part. Noise travels through the metal.', 'The A/C holds refrigerant under pressure. Leave it to a shop.', 'Don’t drive with a grinding noise. If the bearing locks up, the belt comes off.'] },
      getBelt: { name: 'Get the belt and the tool first', why: 'The water pump belt can’t be used again, and the engine must not run without it.', part: 'waterPumpBelt', advice: ['Order the belt by your VIN. Get the main belt too, so that you can replace it while it is off.', 'A shop can do this check for you.', 'Don’t drive with a grinding noise or a pulley that wobbles. A bearing may be about to lock up.', 'When you have both, start the checks again.'] },
      quiet: { name: 'No noise right now', why: 'The belts look good and stay quiet.', part: 'accessoryBelt', advice: ['Record the noise with your phone the next time.', 'Write down whether the engine was cold, the weather was wet, the A/C was on, or the engine had just restarted at a light.', 'Then come back and start the checks while it makes the noise.', 'If the check engine light or a battery warning comes on, have the codes read. A slipping belt doesn’t charge well.'] },
      none: { name: 'Cause not found', part: 'accessoryBelt', advice: ['Put the belts back. Use a new water pump belt.', 'Then start the engine outside and watch both belts from the side for a minute. If one wanders or makes noise, stop the engine at once.', 'Write down what each check showed.', 'Have a shop listen for the noise. It may not come from the belts.'] },
    },
    undo: { disconnectBattery: 'connectBattery', removePumpBelt: 'fitPumpBelt', removeMainBelt: 'fitMainBelt' },
  },
  flatTire: {
    ask: 'Which tire is flat?',
    ends: {
      front: { name: 'A front tire', part: 'tireFront', procedures: ['secureForFlat', 'lowerSpare', 'raiseFront', 'lowerFront', 'stowFlat', 'setTirePressure'] },
      rear: { name: 'A rear tire', part: 'tireRear', procedures: ['secureForFlat', 'lowerSpare', 'blockFront', 'raiseRear', 'lowerRear', 'stowFlat', 'setTirePressure'] },
    },
  },
};
