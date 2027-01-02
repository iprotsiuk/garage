// The rear axle fluid: the cover comes off to drain it, as the 9.75 in axle has no drain plug.
import { V, pull, fit, on, off } from '../views.js';

const behind = V([1, 3.2, -43], [0, 4.6, -36.9]), top = V([1.5, 5.6, -42.5], [0, 5.2, -37.3]), plug = V([-3.2, 2.85, -31.6], [-0.62, 3.8, -35.35]), vent = V([7, 3.2, -42], [3.3, 5, -36.5]), rearWheel = V([22, 7, -28], [9.2, 4.1, -36.7]);
const back = [[0, 0, -.2], [0, 0, -1.6]], coverOut = [[0, 0, -.3], [0, -.4, -2.2]], plugOut = [[-.03, -.03, .15], [-.25, -.28, 1.2]];

// the fill: the same for each differential, but for the amount and the friction modifier
const fill = (amount, modifier) => ({
  name: 'Fill the rear axle', safety: ['axleOil'],
  supplies: [`Motorcraft SAE 75W-140 synthetic rear axle lubricant, XY-75W140-QL: ${amount}`, ...(modifier ? ['Motorcraft XL-3 friction modifier, 4 oz (118 ml)'] : [])],
  steps: [
    { part: 'rearAxleFillPlug', do: 'Clean around the fill plug and take it out.', tools: ['fillPlugTool?', 'rags'], view: plug, motion: pull(plugOut), removes: ['rearAxleFillPlug'], was: { rearAxleFillPlug: [-0.63, 3.77, -35.33] } },
    ...(modifier ? [{ part: 'rearAxle', do: 'Pump the friction modifier in through the fill hole first.', tools: ['fluidPump'], specs: [['Friction modifier', '4 oz (118 ml), Motorcraft XL-3 (EST-M2C118-A)']], stuck: ['The clutches of the Traction-Lok need it to work right.'], view: plug, was: { rearAxle: [0, 4.07, -35.89] } }] : []),
    { part: 'rearAxle', do: 'Pump the new fluid in through the fill hole until the amount is in.', tools: ['fluidPump', 'rags', 'gloves'], specs: [['Fluid', 'SAE 75W-140 synthetic, Motorcraft XY-75W140-QL'], ['Amount', amount], ['Level', '1/4–9/16 in (6–14 mm) below the hole']], stuck: ['If it runs out of the hole early, stop: the axle is full.', ...(modifier ? [] : ['No friction modifier in this axle.'])], view: plug, was: { rearAxle: [0, 4.07, -35.89] } },
    { part: 'rearAxleFillPlug', do: 'Screw the fill plug in and tighten it.', tools: ['fillPlugTool?', 'torqueFt', 'rags'], specs: [['Torque', '22 ft-lb (30 N·m)']], view: plug, motion: fit(plugOut), fits: ['rearAxleFillPlug'], was: { rearAxleFillPlug: [-0.63, 3.77, -35.33] } },
  ],
});

export default {
  parkLevel: {
    name: 'Park the truck level',
    steps: [
      { part: 'tireRear', do: 'Park on hard, level ground, shift to Park and set the parking brake. Block both front wheels.', tools: ['chocks2'], specs: [['Level', 'The fill level is only right with the truck level']], view: rearWheel, was: { tireRear: [8.51, 4.07, -36.7] } },
      { part: 'rearDiffCoverBolts', with: ['rearDiffCoverStuds'], do: 'Count the fasteners around the cover. This job is for the 9.75 in axle, with 12 of them.', tools: ['flashlight'], specs: [['9.75 in axle', '9 bolts and 3 stud bolts, the studs with the brake tube clips']], stuck: ['An 8.8 in axle has 10 bolts and a different fill plug torque. Don’t use this job for it.'], view: behind, was: { rearDiffCoverBolts: [0, 4.07, -37.2] } },
    ],
  },
  checkFillPlug: {
    name: 'Make sure the fill plug comes out', safety: ['axleOil'],
    steps: [
      { part: 'rearAxleFillPlug', do: 'Clean around the fill plug. Loosen it, then turn it back in by hand.', tools: ['fillPlugTool?', 'rags'], stuck: ['If it won’t turn, don’t drain the axle until it does. Without it you can’t fill the axle again.'], view: plug, motion: off, was: { rearAxleFillPlug: [-0.63, 3.77, -35.33] } },
    ],
  },
  diffCoverOff: {
    name: 'Drain the axle and take the cover off', safety: ['axleOil'],
    steps: [
      { part: 'rearBrakeTubeClips', with: ['rearAxleBrakeTubes'], do: 'Pull the 3 brake tube clips off the ends of the cover studs.', tools: ['trimTool'], stuck: ['The brake tube stays closed. Move it only as far as the clips need, and don’t kink it.'], view: top, motion: pull(back), removes: ['rearBrakeTubeClips'], was: { rearBrakeTubeClips: [-0.25, 5.19, -37.46] } },
      { part: 'rearDiffCoverBolts', do: 'Set the drain pan under the cover. Remove the 9 bolts.', tools: ['oilDrainPan', 'sockets', 'ratchet', 'extension'], view: behind, motion: pull(back), removes: ['rearDiffCoverBolts'], was: { rearDiffCoverBolts: [0, 4.07, -37.2] } },
      { part: 'rearDiffCoverStuds', do: 'Loosen the 3 stud bolts a few turns, but leave them in.', tools: ['sockets', 'ratchet'], view: top, motion: off, was: { rearDiffCoverStuds: [-0.18, 5.01, -37.29] } },
      { part: 'rearDiffCover', do: 'Tap the bottom of the cover loose and let the fluid run into the pan.', tools: ['softMallet', 'gloves', 'glasses'], stuck: ['If it is stuck, pry gently at a lower corner with a plastic scraper. Never pry between the faces with a screwdriver: a scratch leaks.', 'The fluid comes out fast. Keep your face away from it.'], view: behind, was: { rearDiffCover: [0, 4.07, -37.66] } },
      { part: 'rearDiffCover', with: ['rearDiffCoverStuds'], do: 'When it only drips, hold the cover, remove the 3 stud bolts and take the cover off.', tools: ['sockets', 'ratchet', 'gloves'], view: behind, motion: pull(coverOut), removes: ['rearDiffCover', 'rearDiffCoverStuds'], was: { rearDiffCover: [0, 4.07, -37.66] } },
      { part: 'rearRingGear', do: 'Look at the old fluid in the pan and at the teeth of the ring gear.', tools: ['flashlight'], stuck: ['Milky fluid means water got in. Look at the vent at the end of this job.', 'A fine gray haze in the fluid is normal wear. Chips, broken teeth or pitted faces are not: have the gears checked.'], view: behind, was: { rearRingGear: [-0.35, 4.07, -36.7] } },
      { part: 'rearDiffPinionShaftBolt', with: ['rearDiffPinionShaft'], do: 'Look through the window of the differential case at the pinion shaft and its lock bolt.', tools: ['flashlight'], specs: [['Lock bolt', '22 ft-lb (30 N·m)']], stuck: ['If the shaft has moved out or the bolt is loose, don’t drive the truck: the shaft keeps the axle shafts in. Have it repaired.'], view: behind, was: { rearDiffPinionShaftBolt: [0, 4.54, -37.11] } },
    ],
  },
  diffFacesClean: {
    name: 'Clean the sealing faces',
    supplies: ['Brake parts cleaner'],
    steps: [
      { part: 'rearRingGear', with: ['rearDiffCase'], do: 'Cover the gears with a clean plastic bag, so that nothing falls in while you clean.', tools: [], view: behind, was: { rearRingGear: [-0.35, 4.07, -36.7] } },
      { part: 'rearAxle', do: 'Scrape all the old sealant off the face of the axle and off the cover.', tools: ['scraper', 'gloves'], stuck: ['Scrape along the face, not into it. A gouge leaks.'], view: behind, was: { rearAxle: [0, 4.07, -35.89] } },
      { part: 'rearAxle', do: 'Wipe both faces with brake parts cleaner until they are free of oil. Clean the inside of the cover too.', tools: ['lintCloth', 'gloves', 'glasses'], view: behind, was: { rearAxle: [0, 4.07, -35.89] } },
      { part: 'rearAxle', do: 'Take the bag out. Wipe the fluid and dirt out of the bottom of the housing.', tools: ['lintCloth', 'flashlight'], view: behind, was: { rearAxle: [0, 4.07, -35.89] } },
    ],
  },
  diffCoverOn: {
    name: 'Fit the cover', safety: ['axleOil'], supplies: ['Motorcraft TA-30 silicone gasket and sealant (WSE-M4G323-A4)'],
    steps: [
      { part: 'rearDiffSealant', do: 'Put a continuous bead of sealant on the flange of the cover, inside the bolt holes. Loop it around the inner side of each hole.', tools: ['gloves'], specs: [['Bead', '0.16 in (4 mm)'], ['Sealant', 'Motorcraft TA-30']], stuck: ['The cover has to be on within 15 minutes. Later, clean the sealant off and start again.'], view: behind, fits: ['rearDiffSealant'], was: { rearDiffSealant: [0, 4.07, -37.21] } },
      { part: 'rearDiffCover', with: ['rearDiffCoverStuds'], do: 'Hold the cover on the axle. Start the 3 stud bolts by hand in the holes under the brake tube.', tools: [], specs: [['Within', '15 minutes of the sealant']], stuck: ['Don’t slide the cover around on the axle: that smears the bead.'], view: behind, motion: fit(coverOut), fits: ['rearDiffCover', 'rearDiffCoverStuds'], was: { rearDiffCover: [0, 4.07, -37.66] } },
      { part: 'rearDiffCoverBolts', do: 'Start the 9 bolts by hand.', tools: [], view: behind, motion: fit(back), fits: ['rearDiffCoverBolts'], was: { rearDiffCoverBolts: [0, 4.07, -37.2] } },
      { part: 'rearDiffCoverBolts', with: ['rearDiffCoverStuds'], do: 'Snug all 12 evenly, then tighten them.', tools: ['sockets', 'torqueFt', 'extension'], specs: [['Torque', '33 ft-lb (45 N·m)'], ['Count', '9 bolts and 3 stud bolts']], view: behind, motion: on, was: { rearDiffCoverBolts: [0, 4.07, -37.2] } },
      { part: 'rearBrakeTubeClips', with: ['rearAxleBrakeTubes'], do: 'Press the 3 brake tube clips onto the ends of the studs.', tools: [], view: top, motion: fit(back), fits: ['rearBrakeTubeClips'], was: { rearBrakeTubeClips: [-0.25, 5.19, -37.46] } },
      { part: 'rearDiffCover', do: 'Wait an hour before you fill the axle, so that the sealant can set.', specs: [['Wait', '1 hour, if you can']], view: behind, was: { rearDiffCover: [0, 4.07, -37.66] } },
    ],
  },
  fillRearAxleOpen: fill('5.5 pt (2.60 L)', false),
  fillRearAxleLok: fill('5.25 pt (2.48 L)', true),
  fillRearAxleEld: fill('6.0 pt (2.84 L)', false),
  checkRearAxle: {
    name: 'Check for leaks',
    steps: [
      { part: 'rearAxleVent', do: 'Follow the vent hose from the top of the axle up to the frame. It must not be kinked, pinched or plugged.', tools: ['flashlight'], stuck: ['A plugged vent builds pressure and pushes fluid out past the seals. Clear it, or fit a new vent.'], view: vent, was: { rearAxleVent: [3.64, 5.6, -36.3] } },
      { part: 'rearDiffCover', with: ['rearAxleFillPlug'], do: 'Drive a few miles. Then look for wet spots at the edge of the cover and at the fill plug.', tools: ['flashlight'], view: behind, was: { rearDiffCover: [0, 4.07, -37.66] } },
    ],
  },
};
