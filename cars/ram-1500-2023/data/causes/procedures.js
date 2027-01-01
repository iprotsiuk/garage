// Steps that only the jobs in this folder use
const front = { from: [22, 7, 7], at: [9.2, 4.1, 0] }, rear = { from: [22, 7, -28], at: [9.2, 4.1, -36.7] }, rails = { from: [15, 5.754, 17], at: [4.4, 4.854, 6.5] };
const battery = { from: [2.2, 15.454, 2.6], at: [5.7, 11.554, -1.2] };
export default {
  cleanClamps: { name: 'Clean the battery clamps', safety: ['batteryGas', 'batterySpark'], steps: [
    { part: 'batterySensor', do: 'Unplug the sensor on the negative clamp.', tools: [], stuck: ['Don’t pry on the sensor. It breaks easily.'], view: battery },
    { part: 'batteryClampNegative', do: 'Take the negative clamp off the post, then the positive one.', tools: ['sockets', 'ratchet', 'terminalPuller'], specs: [['Order', 'Negative first']], stuck: ['If a clamp sticks, use the puller. Don’t pry or hammer.'], view: battery },
    { part: 'batteryClampPositive', with: ['batteryClampNegative'], do: 'Brush both posts and the inside of both clamps until the metal is bright.', tools: ['terminalBrush', 'gloves', 'glasses'], view: battery },
    { part: 'batteryClampPositive', do: 'Push the positive clamp all the way down on its post and tighten the nut. Close the cover.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '62 in-lb (7 N·m)']], view: battery },
    { part: 'batteryClampNegative', do: 'Push the negative clamp all the way down on its post and tighten the nut.', tools: ['sockets', 'torqueIn'], specs: [['Torque', '44 in-lb (5 N·m)', 'check']], stuck: ['Hold the sensor still while you tighten. It must not turn against the battery.'], view: battery },
  ] },
  liftFront: { name: 'Raise the front, wheels on', safety: ['stands', 'wheels'], steps: [
    { part: 'tireRear', do: 'Park on level ground, shift to Park and set the parking brake. Block both rear wheels in front and behind.', tools: ['chocks'], view: rear },
    { part: 'frame', do: 'Lift the front of the truck by the frame.', tools: ['truckJack'], stuck: ['Never lift under the engine, the transmission, the transfer case, the fuel tank, a driveshaft, the steering, the sill or a front suspension arm.'], view: rails },
    { part: 'frame', do: 'Put a stand under the front end of each frame rail. Lower the truck onto the stands.', tools: ['truckStands', 'truckJack'], stuck: ['Push against the truck. It must not move.'], view: rails },
  ] },
  dropFront: { name: 'Lower the front', safety: ['stands'], steps: [
    { part: 'frame', do: 'Lift the truck off the stands, take them away and lower it to the ground.', tools: ['truckJack'], view: rails },
  ] },
  tightenLugs: { name: 'Tighten the lug nuts', steps: [
    { part: 'lugNutsFront', with: ['lugNutsRear'], do: 'With the truck on its wheels, tighten the lug nuts of all four wheels.', tools: ['lugSocket', 'torqueFt'], specs: [['Torque', '130 ft-lb (176 N·m)'], ['Order', 'In a star, crossing over each time']],
      stuck: ['If holes in the wheel are worn oval or a stud is damaged, don’t drive. The wheel can come off.', 'Check them again after about 25 miles.'], view: front },
  ] },
  tryStart: { name: 'Plug the sensor in and start the engine', steps: [
    { part: 'batterySensor', do: 'Plug the sensor back in.', tools: [], view: battery },
    { part: 'battery', do: 'Start the engine. No battery warning may stay on.', stuck: ['Set the clock and the windows again if they need it.'], view: battery },
  ] },
  fixPressure: { name: 'Set the tire pressure', steps: [
    { part: 'tireFront', with: ['tireRear'], do: 'Set each tire to the value on the label in the driver’s door opening.', tools: ['tireGauge'], specs: [['Measure', 'Cold, after 3 hours without driving']], stuck: ['Front and rear can differ.'], view: front },
  ] },
  resetTransmission: { name: 'Reset the transmission', safety: ['stopSafe'], steps: [
    { part: 'shifter', do: 'Stop the truck where it can stay, and shift to Park.', tools: [], stuck: ['If a message says that the transmission may not engage again, leave the engine on. Do the reset only at home or at a shop.', 'If Park doesn’t engage, shift to Neutral and set the parking brake.'], area: 'cabin', view: { from: [1.6, 13.454, -14.6], at: [2.2, 11.854, -9] } },
    { part: 'dashSwitches', do: 'Hold the start button until the engine turns off. Then wait 30 seconds.', tools: [], area: 'cabin', view: { from: [2.4, 14.654, -16.4], at: [0.6, 11.454, -8.8] } },
    { part: 'shifter', do: 'Start the engine again and shift to the gear you want.', tools: [], area: 'cabin', view: { from: [1.6, 13.454, -14.6], at: [2.2, 11.854, -9] } },
  ] },
};
