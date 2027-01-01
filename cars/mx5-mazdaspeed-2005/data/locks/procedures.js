import { lidOpen, lidShut } from '../trunk/procedures.js';
// Views and motions are in app units (10 cm; x driver's side, y up, z forward), for the driver's side. The app mirrors them for the passenger's side.
const bothDoors = { from: [0, 23, -38], at: [0, -1.5, -14.5], wide: true };
const doorInside = { from: [4.6, 0.9, -15.79], at: [6.4, -1.117, -11.071] };
const lockFace = { from: [6.5, -0.45, -21.19], at: [7.4, -1.464, -18.899] };
const lockInside = { from: [2.4, 0.274, -15.441], at: [7.2, -1.426, -18.041] };
const plugInside = { from: [3.4, -1.126, -16.041], at: [7.1, -2.126, -18.041] };
const upperInside = { from: [3.4, 1.077, -16.256], at: [7.3, -0.723, -18.256] };
const doorOutside = { from: [13.4, 0.873, -20.034], at: [8.2, -0.927, -17.834] };
const doorHinge = { from: [4.4, -1.5, -11.79], at: [7.7, -1.75, -7.74] };
const footwell = { from: [4.4, -1.7, -11.39], at: [7.7, -1.8, -7.49] };
const doorFront = ['door_trim', 'door_shell', 'door_screen', 'frontPillarLeft', 'frontPillarRight', 'door_weatherstrip', 'door_speaker'];
const underDash = { from: [3.69, -2.97, -10.546], at: [4.99, -1.37, -6.446] };
const fuseBox = { from: [4.5, -3, -12], at: [6.1, -2.5, -7] };
const trunkOutside = { from: [-1.8, 6, -41.5], at: [-0.3, -0.3, -30.8] };
// the key cylinder sits behind the bumper cover
const trunkKeyView = { from: [-3.5, 0, -35.8], at: [-1.9, -1.25, -32] }, keyCover = ['rearBumper', 'rearBumperBeam', 'rearPanel'];
const switchView = { from: [3.7, -0.2, -13.6], at: [6.1, -1.2, -11.1] };
const trunkLock = { from: [0.9, 0.95, -27.61], at: [-0.5, -0.5, -31.41] };
const trunkTrim = { from: [0, 0.8, -26], at: [0, -0.6, -31.41] };
const trunkStriker = { from: [-0.9, 7.2, -30.9], at: [0, 7.3, -27.3] };
const trunkClawView = { from: [0.9, 1.7, -29.71], at: [0.05, -0.2, -31.41] };

// what hides the lock: the body behind the open door, and the door with its trim off
const switchOut = [[-0.29, 0.07, 0.02], [-1.16, 0.28, 0.1]];
const pillar = ['rearPillar', 'rearPillarR', 'lock_striker', 'lock_striker_screws'], shell = ['door_shell', 'door_glass', 'door_screen', 'door_rear_guide', 'door_weatherstrip'];
// the shut door goes faint in front of the striker
const strikerView = { from: [4.7, -0.4, -15.6], at: [7.25, -1.46, -18.95] }, strikerCover = ['door_trim', 'lock_latch', 'lock_latch_claw', 'lock_latch_pawl', 'lock_actuator', 'lock_actuator_plug', ...shell];

const latchLube = ['Lubricant', 'Lithium or silicone spray, solvent-free'], keyLube = ['Lubricant', 'Dry graphite or PTFE'];
const cleaner = ['Cleaner', 'Electrical contact cleaner'];
const wireSupplies = ['Automotive wire, same thickness as the old one', 'Heat-shrink butt connectors'];

const command = ['Use', 'Key in the other door, held 1 second'];
const door = { unplug: [[0, -0.15, 0], [-0.35, -0.35, 0.1]], keyPlug: [[0, 0.12, 0], [-0.5, 0.2, 0.2]], keySwitch: [[-0.25, 0, 0], [-0.7, 0.2, 0.3]], nut: [[-0.2, 0, 0], [-1, 0.1, 0.2]], screws: [[0, 0, -0.35], [0, 0.1, -1.1]], lockOut: [[-0.1, 0, 2.2], [-2.6, 0.2, 0.3]], rod: [[-0.1, 0, 0], [-0.15, -0.05, 0]] };
const lockParts = ['lock_latch_claw', 'lock_latch_pawl', 'lock_actuator', 'lock_cable_open', 'lock_cable_lock', 'lock_bellcrank', 'lock_rod_handle', 'lock_rod_key', 'lock_rod_bellcrank'];
// the claw is shut in the model; it turns open around its own pin
const claw = deg => ({ parts: ['lock_latch_claw'], pivot: [7.43, -1.175, -18.845], axis: [0, 0, -1], deg }), clawOpen = claw(45), clawShut = claw(0);
const modulePull = [[0, -0.25, 0], [0, -0.7, -0.5]], moduleOff = [[0, 0, -0.24], [0, -0.8, -0.24]];
const trunk = { trim: [[0, 0, 0.4], [0, 0.7, 0.6]], fasteners: [[0, 0, 0.3], [0, 0.3, 1.2]], bolts: [[0, 0, 0.3], [0, 0.2, 0.7]], unplug: [[-0.2, 0, 0], [0, 0.1, 0.4]], relayPlug: [[0.2, 0, 0], [0, 0, 0.4]], relay: [[0, -0.24, 0], [0, 0, 0.6]], lock: [[0, 0, 0.8], [0, 0.2, 0.3]], cable: [[0, 0, 0.1], [0, 0, 0.1]], rod: [[0, 0, 0.08], [0, 0, 0.08]] };
const trunkParts = ['lock_trunk_claw', 'lock_trunk_actuator'];
const trunkClaw = deg => ({ parts: ['lock_trunk_claw'], pivot: [0.13, -0.135, -31.388], axis: [0, 0, -1], deg }), trunkClawOpen = trunkClaw(60), trunkClawShut = trunkClaw(0);

export default {
  // ---- one door; the check or cause names the side
  lubeLatch: { name: 'Clean and lubricate the door latch', supplies: ['Lithium or silicone spray lubricant, solvent-free'], safety: ['spray', 'doorEdges'],
    steps: [
      { part: 'lock_latch_claw', do: 'Open the door. Brush the old grease and dirt out of the latch.', tools: ['smallBrush', 'rags'], specs: [['Location', 'Rear edge of the door']], stuck: ['Hold a rag under the latch to catch the dirt.'], view: lockFace, seeThrough: pillar, pose: clawOpen, was: { lock_latch_claw: [7.43, -1.33, -18.85] } },
      { part: 'lock_latch_claw', do: 'Spray lubricant into the latch slot.', specs: [latchLube, ['Amount', '2 short sprays', 'check']], stuck: ['Use the thin tube on the can.', 'Cover the door trim with a rag.'], view: lockFace, seeThrough: pillar, was: { lock_latch_claw: [7.43, -1.33, -18.85] } },
      { part: 'lock_latch_claw', do: 'Push the claw closed with a screwdriver.', tools: ['phillips'], specs: [['Closed', 'After 2 clicks', 'check']], stuck: ['Push it the way the striker does when the door shuts.'], view: lockFace, seeThrough: pillar, pose: clawShut, was: { lock_latch_claw: [7.43, -1.33, -18.85] } },
      { part: 'door_inner_handle', do: 'Push the inside lock knob in and pull it out 10 times.', tools: [], stuck: ['Spray again if the knob is still stiff.'], view: doorInside, was: { door_inner_handle: [6.8, -0.36, -11.45] } },
      { part: 'lock_latch_claw', do: 'Pull the lock knob out, then pull the outside handle to open the claw.', specs: [['Normal', 'Claw springs open']], stuck: ['Never shut the door with the claw closed. The latch would hit the striker.'], view: lockFace, seeThrough: pillar, pose: clawOpen, was: { lock_latch_claw: [7.43, -1.33, -18.85] } },
      { part: 'lock_striker', do: 'Wipe the striker clean and put a thin film of lubricant on it.', tools: ['rags'], specs: [latchLube, ['Location', 'Body, behind the door']], stuck: ['Don’t loosen the striker screws. The striker sets how the door shuts.'], view: strikerView, seeThrough: strikerCover, was: { lock_striker: [7.27, -1.46, -18.9] } },
    ] },
  lubeKey: { name: 'Lubricate the door key cylinder', supplies: ['Dry graphite or PTFE lubricant for locks'], safety: ['spray'],
    steps: [
      { part: 'lock_key_cylinder', do: 'Blow a little dry lubricant into the key slot.', specs: [keyLube], stuck: ['Push the dust flap open with the nozzle.', 'Don’t use grease or oil here. It collects dirt.'], view: doorOutside, was: { lock_key_cylinder: [8.1, -0.89, -18] } },
      { part: 'lock_key_cylinder', do: 'Push the key in and out 10 times, then turn it both ways 10 times.', tools: ['key'], stuck: ['Wipe the key clean each time dirt comes out.', 'If one key turns badly, try the second key.'], view: doorOutside, was: { lock_key_cylinder: [8.1, -0.89, -18] } },
    ] },
  hookLockCable: { name: 'Refit the door lock cable', safety: ['doorEdges'],
    steps: [
      { part: 'lock_cable_lock', do: 'Hook the end of the lock cable into its lever on the latch.', tools: ['flashlight', 'needlePliers'], stuck: ['Check the other end, at the inside handle, too.', 'Replace the door lock if the cable or its end is broken. The cable is part of it.'], view: upperInside, seeThrough: shell, was: { lock_cable_lock: [7.06, -0.37, -14.92] } },
      { part: 'lock_cable_lock', do: 'Snap the cable sheath into its holder.', tools: [], stuck: ['The sheath must not move when the inner cable is pulled.'], view: upperInside, seeThrough: shell, was: { lock_cable_lock: [7.06, -0.37, -14.92] } },
      { part: 'lock_cable_lock', do: 'Pull and push the inner cable at the handle end.', specs: [['Normal', 'Lock lever follows both ways']], stuck: ['Straighten any sharp bend in the cable.'], view: upperInside, seeThrough: shell, was: { lock_cable_lock: [7.06, -0.37, -14.92] } },
    ] },
  cleanDoorConnector: { name: 'Clean the door connector', supplies: ['Electrical contact cleaner'], safety: ['spray'],
    steps: [
      { part: 'wireX10', do: 'Unplug the door connector.', tools: ['flashlight'], specs: [['Connector', 'Driver’s X-10, passenger’s X-11'], ['Location', 'Footwell, at the front pillar', 'check']], stuck: ['Press the latch tab before you pull.', 'Pull on the plug, not on the wires.'], view: footwell, seeThrough: doorFront, was: { wireX10: [7.74, -1.73, -7.25] } },
      { part: 'wireX10', do: 'Spray both halves with contact cleaner and brush the pins clean.', tools: ['smallBrush'], specs: [cleaner], stuck: ['If a pin is burned or eaten away, have the connector replaced.', 'Find the leak if the connector was wet.'], view: footwell, seeThrough: doorFront, was: { wireX10: [7.74, -1.73, -7.25] } },
      { part: 'wireX10', do: 'Let both halves dry, then push them together until they click.', specs: [['Drying time', 'About 10 minutes', 'check']], stuck: ['Check that no pin is bent or pushed back.'], view: footwell, seeThrough: doorFront, was: { wireX10: [7.74, -1.73, -7.25] } },
    ] },
  repairDoorWire: { name: 'Repair the door wire', supplies: [...wireSupplies, 'Cloth tape for wiring'], safety: ['battery', 'doorEdges'],
    steps: [
      { part: 'wireX10', do: 'Unplug the door connector.', specs: [['Connector', 'Driver’s X-10, passenger’s X-11'], ['Location', 'Footwell, at the front pillar', 'check']], stuck: ['Press the latch tab before you pull.'], view: footwell, seeThrough: doorFront, was: { wireX10: [7.74, -1.73, -7.25] } },
      { part: 'lock_actuator_plug', do: 'Unplug the lock actuator.', specs: [['Plug', 'Gray, 2 wires']], stuck: ['Press the latch tab before you pull.'], view: plugInside, seeThrough: shell, motion: { kind: 'pull', out: door.unplug }, removes: ['lock_actuator_plug'], was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
      { part: 'lock_actuator', do: 'Measure each lock wire from the actuator plug to the door connector.', tools: ['multimeter'], specs: [['Lock wire', 'Red/yellow'], ['Unlock wire', 'Light green'], ['Good', 'Under 1 Ω', 'check'], ['Broken', 'Open circuit']], stuck: ['Move the door while you measure. A cracked wire can still touch.', 'If both wires are good, look for the break between the door connector and the lock control module.'], view: plugInside, seeThrough: shell, was: { lock_actuator: [7.36, -1.79, -18.4] } },
      { part: 'door_grommet', do: 'Slide the rubber boot off at the hinge and look for the broken wire.', specs: [['Location', 'Between the door and the front pillar']], stuck: ['Pull lightly on each wire. A broken one stretches.', 'Check every wire in the boot, not only the lock wires.'], view: doorHinge, seeThrough: doorFront, was: { door_grommet: [7.74, -1.64, -7.96] } },
      { part: 'door_grommet', do: 'Cut out the damaged piece and crimp in a new piece of wire.', tools: ['crimper'], specs: [['Wire', 'Same thickness as the old one'], ['Joints', '2 heat-shrink butt connectors']], stuck: ['Leave enough slack for the door to open fully.', 'Place the joints away from the bend.'], view: doorHinge, seeThrough: doorFront, was: { door_grommet: [7.74, -1.64, -7.96] } },
      { part: 'door_grommet', do: 'Shrink both connectors with the heat gun and wrap the wires with cloth tape.', tools: ['heatGun'], stuck: ['Keep the heat away from paint and trim.'], view: doorHinge, seeThrough: doorFront, was: { door_grommet: [7.74, -1.64, -7.96] } },
      { part: 'door_grommet', do: 'Refit the rubber boot and plug in the door connector.', specs: [['Check', 'Boot seated all around']], stuck: ['Open and shut the door slowly. The boot must not get pinched.'], view: doorHinge, seeThrough: doorFront, was: { door_grommet: [7.74, -1.64, -7.96] } },
      { part: 'lock_actuator_plug', do: 'Push the actuator plug in until it clicks.', specs: [['Plug', 'Gray, 2 wires']], stuck: ['Pull lightly on the plug. It must stay in.'], view: plugInside, seeThrough: shell, motion: { kind: 'fit', out: door.unplug }, fits: ['lock_actuator_plug'], pose: clawOpen, was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
    ] },
  cleanLockPlug: { name: 'Clean the door lock plug', supplies: ['Electrical contact cleaner'], safety: ['spray', 'doorEdges'],
    steps: [
      { part: 'lock_actuator_plug', do: 'Unplug the lock actuator.', tools: ['flashlight'], specs: [['Plug', 'Gray, 2 wires']], stuck: ['Press the latch tab before you pull.'], view: plugInside, seeThrough: shell, motion: { kind: 'pull', out: door.unplug }, removes: ['lock_actuator_plug'], was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
      { part: 'lock_actuator', do: 'Spray the pins on both sides with contact cleaner and brush them clean.', tools: ['smallBrush'], specs: [cleaner], stuck: ['If a pin is loose in the plug, have the plug replaced.'], view: plugInside, seeThrough: shell, was: { lock_actuator: [7.36, -1.79, -18.4] } },
      { part: 'lock_actuator_plug', do: 'Let it dry, then push the plug in until it clicks.', specs: [['Drying time', 'About 10 minutes', 'check']], stuck: ['Pull lightly on the plug. It must stay in.'], view: plugInside, seeThrough: shell, motion: { kind: 'fit', out: door.unplug }, fits: ['lock_actuator_plug'], pose: clawOpen, was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
    ] },
  removeDoorLock: { name: 'Remove the door lock', safety: ['battery', 'doorEdges'],
    steps: [
      { part: 'lock_actuator_plug', do: 'Unplug the lock actuator.', tools: ['flashlight'], specs: [['Plug', 'Gray, 2 wires']], stuck: ['Press the latch tab before you pull.'], view: plugInside, seeThrough: shell, motion: { kind: 'pull', out: door.unplug }, removes: ['lock_actuator_plug'], was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
      { part: 'lock_bellcrank_nut', do: 'Remove the nut from the small cable bracket.', tools: ['socket10?', 'ratchet'], specs: [['Nuts', '1']], stuck: ['The bracket is on the inner panel.', 'Hold a magnet beside the nut so it can’t fall into the door.'], view: upperInside, seeThrough: shell, motion: { kind: 'pull', out: door.nut }, removes: ['lock_bellcrank_nut'], was: { lock_bellcrank_nut: [6.87, -0.42, -17.88] } },
      { part: 'lock_rod_handle', do: 'Turn the clip open and take the rod off the outside handle.', tools: ['needlePliers'], stuck: ['Take a photo of the rods and clips first.', 'The clip swings off the rod. Don’t pull the rod against it.'], view: lockInside, seeThrough: shell, motion: { kind: 'pull', out: door.rod }, was: { lock_rod_handle: [7.86, -1.31, -17.98] } },
      { part: 'lock_rod_key', do: 'Turn the clip open and take the rod off the key cylinder.', tools: ['needlePliers'], stuck: ['Turn the key a little to move the rod into reach.'], view: upperInside, seeThrough: shell, motion: { kind: 'pull', out: door.rod }, was: { lock_rod_key: [7.91, -1.1, -18.33] } },
      { part: 'lock_latch_screws', do: 'Remove the latch screws from the rear edge of the door.', tools: ['phillips3?'], specs: [['Screws', '3', 'check']], stuck: ['Press the screwdriver in hard. The screw heads strip easily.', 'Hold the lock from inside while the last screw comes out.'], view: lockFace, seeThrough: pillar, motion: { kind: 'pull', out: door.screws }, removes: ['lock_latch_screws'], was: { lock_latch_screws: [7.41, -1.5, -18.85] } },
      { part: 'lock_latch', with: lockParts, do: 'Take the lock out through the opening in the inner panel, with its cables and rods.', tools: [], stuck: ['Turn the lock until the rods clear the edge of the opening.', 'Wear gloves. The edges inside the door are sharp.'], view: { from: [0.6, 1.06, -13.179], at: [6.6, -1.24, -16.779] }, seeThrough: shell, motion: { kind: 'pull', out: door.lockOut }, removes: ['lock_latch', ...lockParts], was: { lock_latch: [7.46, -1.5, -18.35] } },
    ] },
  fitDoorLock: { name: 'Fit the new door lock', supplies: ['Lithium or silicone spray lubricant, solvent-free'], safety: ['doorEdges'],
    steps: [
      { part: 'lock_latch', with: lockParts, do: 'Put the new lock into the door through the opening in the inner panel.', tools: ['flashlight'], specs: [['Compare first', 'Plug, cables, rods and screw holes with the old lock']], stuck: ['Move over any cable, rod or clip that isn’t on the new lock.', 'Put the rods in first and point them up.', 'Keep both cables clear of the window regulator.'], view: { from: [0.6, 1.06, -13.179], at: [6.6, -1.24, -16.779] }, seeThrough: shell, motion: { kind: 'fit', out: door.lockOut }, fits: ['lock_latch', ...lockParts], was: { lock_latch: [7.46, -1.5, -18.35] } },
      { part: 'lock_latch_screws', do: 'Start the latch screws by hand.', tools: [], specs: [['Screws', '3', 'check']], stuck: ['Push the lock against the rear edge of the door from inside.'], view: lockFace, seeThrough: pillar, motion: { kind: 'fit', out: door.screws }, fits: ['lock_latch_screws'], was: { lock_latch_screws: [7.41, -1.5, -18.85] } },
      { part: 'lock_latch_screws', do: 'Tighten the latch screws.', tools: ['phillips3?', 'torqueIn'], specs: [['Torque', '38–54 in-lb (4.3–6.1 N·m)']], stuck: ['Without a torque wrench that fits, tighten firmly by hand.'], view: lockFace, seeThrough: pillar, was: { lock_latch_screws: [7.41, -1.5, -18.85] } },
      { part: 'lock_rod_key', do: 'Put the rod into the key cylinder lever and turn the clip shut.', tools: [], stuck: ['The clip must snap around the rod.'], view: upperInside, seeThrough: shell, motion: { kind: 'fit', out: door.rod }, was: { lock_rod_key: [7.91, -1.1, -18.33] } },
      { part: 'lock_rod_handle', do: 'Put the rod into the outside handle and turn the clip shut.', tools: [], stuck: ['The clip must snap around the rod.', 'The rod must not hold the handle lever down.'], view: lockInside, seeThrough: shell, motion: { kind: 'fit', out: door.rod }, was: { lock_rod_handle: [7.86, -1.31, -17.98] } },
      { part: 'lock_bellcrank_nut', do: 'Put the small cable bracket on the inner panel and tighten its nut.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '38–57 in-lb (4.3–6.4 N·m)']], stuck: ['Check that the cable isn’t kinked or twisted.'], view: upperInside, seeThrough: shell, motion: { kind: 'fit', out: door.nut }, fits: ['lock_bellcrank_nut'], was: { lock_bellcrank_nut: [6.87, -0.42, -17.88] } },
      { part: 'lock_actuator_plug', do: 'Push the actuator plug in until it clicks.', specs: [['Plug', 'Gray, 2 wires']], stuck: ['Pull lightly on the plug. It must stay in.'], view: plugInside, seeThrough: shell, motion: { kind: 'fit', out: door.unplug }, fits: ['lock_actuator_plug'], pose: clawOpen, was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
    ] },
  checkDoorLock: { name: 'Check the door lock with the door open',
    steps: [
      { part: 'lock_latch_claw', do: 'Leave the door open. Push the claw closed with a screwdriver.', tools: ['phillips'], specs: [['Closed', 'After 2 clicks', 'check']], stuck: ['Push it the way the striker does when the door shuts.'], view: lockFace, seeThrough: pillar, pose: clawShut, was: { lock_latch_claw: [7.43, -1.33, -18.85] } },
      { part: 'lock_actuator', do: 'Lock and unlock 5 times.', specs: [command, ['Normal', 'Firm click every time']], stuck: ['If the lock stays silent, check that its plug is in.', 'The door lock switch is unplugged while the driver’s trim is off.'], view: plugInside, seeThrough: shell, was: { lock_actuator: [7.36, -1.79, -18.4] } },
      { part: 'lock_latch_claw', do: 'Unlock, then pull the outside handle to open the claw.', specs: [['Normal', 'Claw springs open']], stuck: ['If the claw stays closed, check the rod to the outside handle.', 'Don’t shut the door until this works. It could stay locked shut.'], view: lockFace, seeThrough: pillar, pose: clawOpen, was: { lock_latch_claw: [7.43, -1.33, -18.85] } },
    ] },
  replaceKeySwitch: { name: 'Replace the key cylinder switch', safety: ['battery', 'doorEdges'],
    steps: [
      { part: 'lock_key_switch_plug', do: 'Unplug the key cylinder switch.', tools: ['flashlight'], specs: [['Plug', '2 wires, short cable']], stuck: ['Press the latch tab before you pull.'], view: upperInside, seeThrough: shell, motion: { kind: 'pull', out: door.keyPlug }, removes: ['lock_key_switch_plug'], was: { lock_key_switch_plug: [7.02, 0.17, -17.85] } },
      { part: 'lock_key_switch', do: 'Unclip the switch from the back of the key cylinder.', tools: ['flatSmall'], specs: [['Location', 'Rear end of the outside handle']], stuck: ['Note which way the cable points.', 'If there’s no room, take the door lock out first.'], view: upperInside, seeThrough: shell, motion: { kind: 'pull', out: door.keySwitch }, removes: ['lock_key_switch'], was: { lock_key_switch: [7.57, -0.46, -18.15] } },
      { part: 'lock_key_switch', do: 'Snap the new switch onto the key cylinder.', tools: [], stuck: ['Turn the switch until it lines up with the end of the cylinder.', 'It must sit flat all around.'], view: upperInside, seeThrough: shell, motion: { kind: 'fit', out: door.keySwitch }, fits: ['lock_key_switch'], was: { lock_key_switch: [7.57, -0.46, -18.15] } },
      { part: 'lock_key_switch_plug', do: 'Push the plug in until it clicks.', specs: [['Plug', '2 wires, short cable']], stuck: ['Keep the cable clear of the lock rods.'], view: upperInside, seeThrough: shell, motion: { kind: 'fit', out: door.keyPlug }, fits: ['lock_key_switch_plug'], was: { lock_key_switch_plug: [7.02, 0.17, -17.85] } },
    ] },

  testLocks: {
    name: 'Test the central locking',
    steps: [
      { do: 'Shut both doors. Press lock on the remote once.', specs: [['Normal', 'Both lock knobs go in']], stuck: ['Keep a key with you, outside the trunk.'], view: bothDoors, side: 'both' },
      { do: 'Press unlock on the remote twice within 4 seconds.', specs: [['Normal', 'Both lock knobs come out'], ['One press', 'Driver’s door only']], stuck: ['Press firmly and point the remote at the car.'], view: bothDoors, side: 'both' },
      { part: 'lock_switch', do: 'Lock and unlock both doors 10 times with the door lock switch.', specs: [['Normal', 'Both knobs move every time']], stuck: ['Pause a few seconds after every third try.'], view: switchView, side: 'driver', was: { lock_switch: [6.43, -1.18, -10.52] } },
    ],
  },

  // ---- fuses, remote, module, switch
  replaceLockFuse: {
    name: 'Replace the D.LOCK fuse', supplies: ['Blade fuse, 10 A'], safety: ['ignitionOff'],
    steps: [
      { do: 'Switch the ignition off and pull the D.LOCK fuse.', tools: ['fusePuller'], specs: [['Position', '19', 'check'], ['Fuse box', 'Left of the steering column, at the bottom of the dash', 'check']], stuck: ['The names are on the fuse box cover.'], view: fuseBox, area: 'cabin' },
      { do: 'Push in a new fuse of the same rating.', tools: [], specs: [['Fuse', '10 A']], stuck: ['Never fit a larger fuse. The wiring can overheat.'], view: fuseBox, area: 'cabin' },
    ],
  },
  replaceKeylessFuse: {
    name: 'Replace the blown fuse', supplies: ['Blade fuse, 10 A for ROOM or 15 A for METER'], safety: ['ignitionOff'],
    steps: [
      { do: 'Switch the ignition off and pull the blown fuse.', tools: ['fusePuller'], specs: [['ROOM', 'Position 22', 'check'], ['METER', 'Position 12', 'check']], stuck: ['The names are on the fuse box cover.'], view: fuseBox, area: 'cabin' },
      { do: 'Push in a new fuse of the same rating.', tools: [], specs: [['ROOM', '10 A'], ['METER', '15 A']], stuck: ['Never fit a larger fuse. If the new fuse blows too, have the wiring tested.'], view: fuseBox, area: 'cabin' },
    ],
  },
  replaceRemoteBattery: {
    name: 'Replace the remote battery', supplies: ['Coin battery, same type as the old one'],
    steps: [
      { do: 'Pry the remote open along its seam.', tools: ['flatSmall'], stuck: ['Start at the notch near the key ring.', 'Look for a small screw first.'] },
      { do: 'Take out the old battery and read its type.', specs: [['Type', 'Printed on the battery'], ['Note', 'Which side faces up']], stuck: ['Don’t touch the circuit board with the screwdriver.'] },
      { do: 'Put the new battery in the same way up.', specs: [['Type', 'Same as the old one']], stuck: ['Hold the battery by its edge. Skin oil weakens the contact.'] },
      { do: 'Press the two halves together until they click.', specs: [['Check', 'No gap along the seam']], stuck: ['Check that the rubber buttons sit flat.'] },
    ],
  },
  cleanModulePlug: {
    name: 'Clean the lock control module plug', supplies: ['Electrical contact cleaner'], safety: ['battery', 'spray'],
    steps: [
      { part: 'lock_module_plug', do: 'Unplug the lock control module.', tools: ['flashlight'], specs: [['Location', 'Under the dash, above the pedals']], stuck: ['Remove the lower panel if it blocks the module.', 'Press the latch tab before you pull.'], view: underDash, motion: { kind: 'pull', out: modulePull }, removes: ['lock_module_plug'], was: { lock_module_plug: [4.99, -1.84, -6.42] } },
      { part: 'lock_module', do: 'Spray the pins on both sides with contact cleaner and brush them clean.', tools: ['smallBrush'], specs: [cleaner], stuck: ['If a pin is burned or loose, have the plug replaced.'], view: underDash, was: { lock_module: [4.99, -1.3, -6.75] } },
      { part: 'lock_module_plug', do: 'Let it dry, then push the plug in until it clicks.', specs: [['Drying time', 'About 10 minutes', 'check']], stuck: ['Pull lightly on the plug. It must stay in.'], view: underDash, motion: { kind: 'fit', out: modulePull }, fits: ['lock_module_plug'], was: { lock_module_plug: [4.99, -1.84, -6.42] } },
    ],
  },
  replaceLockModule: {
    name: 'Replace the lock control module', safety: ['battery'],
    steps: [
      { part: 'lock_module_plug', do: 'Unplug the lock control module.', tools: ['flashlight'], specs: [['Location', 'Under the dash, above the pedals']], stuck: ['Remove the lower panel if it blocks the module.', 'Press the latch tab before you pull.'], view: underDash, motion: { kind: 'pull', out: modulePull }, removes: ['lock_module_plug'], was: { lock_module_plug: [4.99, -1.84, -6.42] } },
      { part: 'lock_module', do: 'Unclip the module from its bracket.', tools: [], stuck: ['Press the clip on top of the module and slide it off.', 'Leave the bracket bolt in.', 'The larger unit beside it stays in place.'], view: underDash, motion: { kind: 'pull', out: moduleOff }, removes: ['lock_module'], was: { lock_module: [4.99, -1.3, -6.75] } },
      { part: 'lock_module', do: 'Clip the new module onto the bracket.', specs: [['Compare', 'Same plug and same number as the old module']], stuck: ['The clip must snap in.'], view: underDash, motion: { kind: 'fit', out: moduleOff }, fits: ['lock_module'], was: { lock_module: [4.99, -1.3, -6.75] } },
      { part: 'lock_module_plug', do: 'Push the plug in until it clicks.', tools: [], stuck: ['Pull lightly on the plug. It must stay in.', 'Keep the wires clear of the pedals.'], view: underDash, motion: { kind: 'fit', out: modulePull }, fits: ['lock_module_plug'], was: { lock_module_plug: [4.99, -1.84, -6.42] } },
    ],
  },
  replaceLockSwitch: {
    name: 'Replace the door lock switch',
    steps: [
      { part: 'lock_switch', with: ['door_trim'], do: 'Lay the trim on a soft cloth, back side up.', tools: ['towel'], specs: [['Switch', 'Top end of the pull handle']], stuck: ['Note which end of the switch points up.'], view: switchView, fits: ['door_trim', 'lock_switch'], was: { lock_switch: [6.43, -1.18, -10.52] } },
      { part: 'lock_switch', do: 'Unplug the lock switch at the back of the trim.', specs: [['Plug', 'White, 2 wires', 'check']], stuck: ['Press the latch tab before you pull.'], view: switchView, seeThrough: ['door_trim'], was: { lock_switch: [6.43, -1.18, -10.52] } },
      { part: 'lock_switch', do: 'Pry the switch out of the pull handle and draw its wires through.', tools: ['flatSmall'], stuck: ['Put tape on the handle beside the switch.'], view: switchView, motion: { kind: 'pull', out: switchOut }, removes: ['lock_switch'], was: { lock_switch: [6.43, -1.18, -10.52] } },
      { part: 'lock_switch', do: 'Feed the new wires through the handle and push the switch in until it clicks.', tools: [], stuck: ['Check which end is lock before you push it in.'], view: switchView, motion: { kind: 'fit', out: switchOut }, fits: ['lock_switch'], was: { lock_switch: [6.43, -1.18, -10.52] } },
      { part: 'lock_switch', do: 'Push the plug in until it clicks.', tools: [], stuck: ['Pull lightly on the plug. It must stay in.'], view: switchView, seeThrough: ['door_trim'], removes: ['door_trim', 'lock_switch'], was: { lock_switch: [6.43, -1.18, -10.52] } },
    ],
  },

  // ---- trunk
  removeTrunkTrim: {
    name: 'Remove trunk end trim', safety: ['trunkKeys'],
    steps: [
      { part: 'lock_trunk_trim', do: 'Open the trunk and unclip the cover around the inside release handle.', tools: ['trimTool'], specs: [['Location', 'Rear wall of the trunk']], stuck: ['Swing the handle until it passes through the cover.'], view: trunkTrim, pose: lidOpen, was: { lock_trunk_trim: [0, -0.74, -31.27] } },
      { part: 'lock_trunk_trim_fasteners', do: 'Remove the fasteners along the trim.', tools: ['trimTool'], stuck: ['Lift the center of each fastener first if it has one.'], view: trunkTrim, motion: { kind: 'pull', out: trunk.fasteners }, removes: ['lock_trunk_trim_fasteners'], was: { lock_trunk_trim_fasteners: [0, -0.66, -31.64] } },
      { part: 'lock_trunk_trim', do: 'Lift the trim out of the trunk.', tools: [], stuck: ['Guide the inside release handle through its opening.', 'Look for a fastener you missed if the trim sticks.'], view: trunkTrim, motion: { kind: 'pull', out: trunk.trim }, removes: ['lock_trunk_trim'], was: { lock_trunk_trim: [0, -0.74, -31.27] } },
    ],
  },
  fitTrunkTrim: {
    name: 'Fit trunk end trim',
    steps: [
      { part: 'lock_trunk_trim', do: 'Pass the inside release handle through its opening and set the trim in place.', tools: [], stuck: ['Check that the cable, rod and wires aren’t caught behind the trim.'], view: trunkTrim, motion: { kind: 'fit', out: trunk.trim }, fits: ['lock_trunk_trim'], was: { lock_trunk_trim: [0, -0.74, -31.27] } },
      { part: 'lock_trunk_trim_fasteners', do: 'Push in all fasteners.', tools: [], stuck: ['Start at the middle and work outward.'], view: trunkTrim, motion: { kind: 'fit', out: trunk.fasteners }, fits: ['lock_trunk_trim_fasteners'], was: { lock_trunk_trim_fasteners: [0, -0.66, -31.64] } },
      { part: 'lock_trunk_trim', do: 'Clip the cover around the inside release handle.', specs: [['Check', 'Handle folds flat and pulls freely']], stuck: ['Fold the handle back into its recess.'], view: trunkTrim, was: { lock_trunk_trim: [0, -0.74, -31.27] } },
    ],
  },
  lubeTrunkLatch: {
    name: 'Clean and lubricate the trunk latch', supplies: ['Lithium or silicone spray lubricant, solvent-free'], safety: ['spray', 'trunkKeys'],
    steps: [
      { part: 'lock_trunk_claw', do: 'Brush the old grease and dirt out of the latch.', tools: ['smallBrush', 'rags'], stuck: ['Hold a rag under the latch to catch the dirt.'], view: trunkClawView, pose: trunkClawOpen, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
      { part: 'lock_trunk_claw', do: 'Spray lubricant into the latch slot and onto the levers.', specs: [latchLube], stuck: ['Use the thin tube on the can.', 'Keep the spray off the plug and the relay.'], view: trunkClawView, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
      { part: 'lock_trunk_claw', do: 'Push the claw closed with a screwdriver, then pull the console lever. Repeat 5 times.', tools: ['phillips'], specs: [['Normal', 'Claw springs open each time']], stuck: ['Open the claw with the key if the lever doesn’t.', 'Leave the claw open before you shut the lid.'], view: trunkClawView, pose: trunkClawShut, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
      { part: 'lock_trunk_striker', do: 'Wipe the striker on the lid and check that it’s tight and straight.', tools: ['rags'], specs: [['Location', 'Underside of the trunk lid']], stuck: ['If the lid catches on one side, the striker is out of line.'], view: trunkStriker, pose: trunkClawOpen, was: { lock_trunk_striker: [0.06, 0.51, -31.38] } },
    ],
  },
  hookTrunkCable: {
    name: 'Hook in the trunk lever cable', safety: ['trunkKeys'],
    steps: [
      { part: 'lock_trunk_cable', do: 'Hook the cable end into its lever on the trunk lock.', tools: ['needlePliers'], stuck: ['Push the lock lever toward the cable to get slack.'], view: trunkLock, motion: { kind: 'fit', out: trunk.cable }, pose: trunkClawOpen, was: { lock_trunk_cable: [2.72, -1.95, -25.02] } },
      { part: 'lock_trunk_cable', do: 'Seat the cable sheath in its holder.', tools: [], stuck: ['The sheath must stay put when the lever is pulled.', 'Bend the holder back if it no longer grips.'], view: trunkLock, was: { lock_trunk_cable: [2.72, -1.95, -25.02] } },
      { part: 'lock_trunk_claw', do: 'Push the claw closed with a screwdriver, then pull the console lever.', tools: ['phillips'], specs: [['Normal', 'Claw springs open']], stuck: ['If nothing moves, switch the lever on: turn the key clockwise.', 'Leave the claw open before you shut the lid.'], view: trunkClawView, pose: trunkClawShut, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
    ],
  },
  clipTrunkRod: {
    name: 'Refit the trunk key rod', safety: ['trunkKeys'],
    steps: [
      { part: 'lock_trunk_rod', do: 'Put the loose end of the rod back in its lever and close the clip.', tools: ['needlePliers'], stuck: ['Replace the clip if it’s cracked. The rod will come off again.'], view: trunkLock, motion: { kind: 'fit', out: trunk.rod }, pose: trunkClawOpen, was: { lock_trunk_rod: [-0.94, -0.87, -31.49] } },
      { part: 'lock_trunk_claw', do: 'Push the claw closed with a screwdriver, then turn the key clockwise.', tools: ['phillips', 'key'], specs: [['Normal', 'Claw springs open']], stuck: ['Have a helper turn the key while you watch the rod.'], view: trunkClawView, pose: trunkClawShut, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
      { part: 'lock_trunk_key_bolts', do: 'Check that the key cylinder is tight.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '70–95 in-lb (7.9–10.7 N·m)'], ['Bolts', '2']], stuck: ['A loose key cylinder can let the rod come off.'], view: trunkLock, was: { lock_trunk_key_bolts: [-2, -1.3, -31.64] } },
    ],
  },
  lubeTrunkKey: {
    name: 'Lubricate the trunk key cylinder', supplies: ['Dry graphite or PTFE lubricant for locks'], safety: ['spray', 'trunkKeys'],
    steps: [
      { part: 'lock_trunk_key_cylinder', do: 'Blow a little dry lubricant into the key slot.', specs: [keyLube], stuck: ['Push the dust flap open with the nozzle.', 'Don’t use grease or oil here. It collects dirt.'], view: trunkKeyView, seeThrough: keyCover, was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
      { part: 'lock_trunk_key_cylinder', do: 'Push the key in and out 10 times, then turn it both ways 10 times.', tools: ['key'], stuck: ['Wipe the key clean each time dirt comes out.'], view: trunkKeyView, seeThrough: keyCover, was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
      { part: 'lock_trunk_key_cylinder', do: 'Open the lid with the key turned clockwise.', tools: ['key'], specs: [['Result', 'Console lever is switched on']], stuck: ['The key switches the lever off when it’s turned counterclockwise with the lid shut.'], view: trunkOutside, seeThrough: keyCover, pose: lidOpen, was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
    ],
  },
  cleanTrunkPlug: {
    name: 'Clean the trunk actuator plug', supplies: ['Electrical contact cleaner'], safety: ['battery', 'spray'],
    steps: [
      { part: 'lock_trunk_actuator_plug', do: 'Unplug the trunk lock actuator.', tools: ['flashlight'], specs: [['Wires', 'Red and black']], stuck: ['Press the latch tab before you pull.'], view: trunkLock, motion: { kind: 'pull', out: trunk.unplug }, removes: ['lock_trunk_actuator_plug'], was: { lock_trunk_actuator_plug: [-1.63, -0.39, -31.54] } },
      { part: 'lock_trunk_actuator', do: 'Spray the pins on both sides with contact cleaner and brush them clean.', tools: ['smallBrush'], specs: [cleaner], stuck: ['If a pin is loose in the plug, have the plug replaced.'], view: trunkLock, was: { lock_trunk_actuator: [-0.72, -0.31, -31.45] } },
      { part: 'lock_trunk_actuator_plug', do: 'Let it dry, then push the plug in until it clicks.', specs: [['Drying time', 'About 10 minutes', 'check']], stuck: ['Pull lightly on the plug. It must stay in.'], view: trunkLock, motion: { kind: 'fit', out: trunk.unplug }, fits: ['lock_trunk_actuator_plug'], was: { lock_trunk_actuator_plug: [-1.63, -0.39, -31.54] } },
    ],
  },
  removeTrunkLock: {
    name: 'Remove the trunk lock', safety: ['battery', 'trunkKeys'],
    steps: [
      { part: 'lock_trunk_actuator_plug', do: 'Unplug the trunk lock actuator.', specs: [['Wires', 'Red and black']], stuck: ['Press the latch tab before you pull.'], view: trunkLock, motion: { kind: 'pull', out: trunk.unplug }, removes: ['lock_trunk_actuator_plug'], was: { lock_trunk_actuator_plug: [-1.63, -0.39, -31.54] } },
      { part: 'lock_trunk_relay_plug', do: 'Unplug the relay under the lock.', tools: [], stuck: ['Press the latch tab before you pull.'], view: trunkLock, motion: { kind: 'pull', out: trunk.relayPlug }, removes: ['lock_trunk_relay_plug'], was: { lock_trunk_relay_plug: [0.79, -0.94, -31.36] } },
      { part: 'lock_trunk_relay', do: 'Slide the relay off its clip.', tools: [], stuck: ['Keep the relay. It goes onto the new lock.'], view: trunkLock, motion: { kind: 'pull', out: trunk.relay }, removes: ['lock_trunk_relay'], was: { lock_trunk_relay: [0.17, -0.87, -31.18] } },
      { part: 'lock_trunk_cable', do: 'Unhook the lever cable from the lock.', tools: ['needlePliers'], stuck: ['Push the lock lever toward the cable to get slack.'], view: trunkLock, motion: { kind: 'pull', out: trunk.cable }, was: { lock_trunk_cable: [2.72, -1.95, -25.02] } },
      { part: 'lock_trunk_rod', do: 'Open the clip and take the key rod off the lock.', tools: ['needlePliers'], stuck: ['The clip swings off the rod. Don’t pull the rod against it.'], view: trunkLock, motion: { kind: 'pull', out: trunk.rod }, was: { lock_trunk_rod: [-0.94, -0.87, -31.49] } },
      { part: 'lock_trunk_bolts', do: 'Remove the 2 bolts from the lock.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '2']], stuck: ['Mark around the lock with a felt pen. It goes back in the same place.'], view: trunkLock, motion: { kind: 'pull', out: trunk.bolts }, removes: ['lock_trunk_bolts'], was: { lock_trunk_bolts: [0.03, -0.07, -31.64] } },
      { part: 'lock_trunk_latch', with: trunkParts, do: 'Lift the lock out.', tools: [], stuck: ['Look for the inside release handle’s cable if the lock is still held.'], view: trunkLock, motion: { kind: 'pull', out: trunk.lock }, removes: ['lock_trunk_latch', ...trunkParts], was: { lock_trunk_latch: [-0.02, -0.28, -31.45] } },
    ],
  },
  fitTrunkLock: {
    name: 'Fit the new trunk lock', safety: ['trunkKeys'],
    steps: [
      { part: 'lock_trunk_latch', with: trunkParts, do: 'Set the new lock on the old marks.', specs: [['Compare', 'Plug, levers and bolt holes']], stuck: ['Move over any clip that isn’t on the new lock.'], view: trunkLock, motion: { kind: 'fit', out: trunk.lock }, fits: ['lock_trunk_latch', ...trunkParts], pose: trunkClawOpen, was: { lock_trunk_latch: [-0.02, -0.28, -31.45] } },
      { part: 'lock_trunk_bolts', do: 'Fit the 2 bolts and tighten them.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '79–112 in-lb (8.9–12.7 N·m)']], stuck: ['Start both bolts by hand before you tighten either one.'], view: trunkLock, motion: { kind: 'fit', out: trunk.bolts }, fits: ['lock_trunk_bolts'], was: { lock_trunk_bolts: [0.03, -0.07, -31.64] } },
      { part: 'lock_trunk_rod', do: 'Put the key rod into its lever and close the clip.', tools: [], stuck: ['The clip must snap around the rod.'], view: trunkLock, motion: { kind: 'fit', out: trunk.rod }, was: { lock_trunk_rod: [-0.94, -0.87, -31.49] } },
      { part: 'lock_trunk_cable', do: 'Hook in the lever cable and seat its sheath in the holder.', tools: ['needlePliers'], stuck: ['Push the lock lever toward the cable to get slack.', 'Hook the inside release handle’s cable in too, if it came off.'], view: trunkLock, motion: { kind: 'fit', out: trunk.cable }, was: { lock_trunk_cable: [2.72, -1.95, -25.02] } },
      { part: 'lock_trunk_relay', do: 'Clip the relay under the lock.', tools: [], stuck: ['The clip must hold it tight, so it doesn’t rattle.'], view: trunkLock, motion: { kind: 'fit', out: trunk.relay }, fits: ['lock_trunk_relay'], was: { lock_trunk_relay: [0.17, -0.87, -31.18] } },
      { part: 'lock_trunk_relay_plug', do: 'Push the relay plug in until it clicks.', tools: [], stuck: ['Keep the wires clear of the latch and the lid.'], view: trunkLock, motion: { kind: 'fit', out: trunk.relayPlug }, fits: ['lock_trunk_relay_plug'], was: { lock_trunk_relay_plug: [0.79, -0.94, -31.36] } },
      { part: 'lock_trunk_actuator_plug', do: 'Push the actuator plug in until it clicks.', specs: [['Wires', 'Red and black']], stuck: ['Pull lightly on the plug. It must stay in.'], view: trunkLock, motion: { kind: 'fit', out: trunk.unplug }, fits: ['lock_trunk_actuator_plug'], was: { lock_trunk_actuator_plug: [-1.63, -0.39, -31.54] } },
    ],
  },
  checkTrunkLatch: {
    name: 'Check the trunk lock with the lid open', safety: ['trunkKeys'],
    steps: [
      { part: 'lock_trunk_claw', do: 'Leave the lid open. Push the claw closed with a screwdriver.', tools: ['phillips'], stuck: ['Push the claw the way the striker does when the lid shuts.'], view: trunkClawView, pose: trunkClawShut, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
      { part: 'lock_trunk_actuator', do: 'Press the trunk button on the remote.', specs: [['Normal', 'Claw springs open']], stuck: ['Shut both doors if the remote doesn’t respond.'], view: trunkLock, pose: trunkClawOpen, was: { lock_trunk_actuator: [-0.72, -0.31, -31.45] } },
      { part: 'lock_trunk_claw', do: 'Close the claw again and open it with the key.', tools: ['phillips', 'key'], specs: [['Key', 'Clockwise'], ['Normal', 'Claw springs open']], stuck: ['Don’t shut the lid until the key opens the claw.'], view: trunkClawView, pose: trunkClawShut, was: { lock_trunk_claw: [0.08, -0.04, -31.39] } },
    ],
  },
  replaceTrunkRelay: {
    name: 'Replace the trunk lid opener relay', safety: ['battery'],
    steps: [
      { part: 'lock_trunk_relay_plug', do: 'Unplug the relay under the trunk lock.', tools: [], stuck: ['Press the latch tab before you pull.'], view: trunkLock, motion: { kind: 'pull', out: trunk.relayPlug }, removes: ['lock_trunk_relay_plug'], was: { lock_trunk_relay_plug: [0.79, -0.94, -31.36] } },
      { part: 'lock_trunk_relay', do: 'Slide the relay off its clip.', tools: [], stuck: ['Hold the clip and push the relay down.'], view: trunkLock, motion: { kind: 'pull', out: trunk.relay }, removes: ['lock_trunk_relay'], was: { lock_trunk_relay: [0.17, -0.87, -31.18] } },
      { part: 'lock_trunk_relay', do: 'Clip the new relay under the lock.', specs: [['Compare', 'Same pins and same number as the old relay']], stuck: ['The clip must hold it tight, so it doesn’t rattle.'], view: trunkLock, motion: { kind: 'fit', out: trunk.relay }, fits: ['lock_trunk_relay'], was: { lock_trunk_relay: [0.17, -0.87, -31.18] } },
      { part: 'lock_trunk_relay_plug', do: 'Push the plug in until it clicks.', tools: [], stuck: ['Keep the wires clear of the latch and the lid.'], view: trunkLock, motion: { kind: 'fit', out: trunk.relayPlug }, fits: ['lock_trunk_relay_plug'], was: { lock_trunk_relay_plug: [0.79, -0.94, -31.36] } },
    ],
  },
  testTrunk: {
    name: 'Test the trunk', safety: ['trunkKeys'],
    steps: [
      { part: 'trunkLid', do: 'Shut the trunk and pull up on the lid.', specs: [['Normal', 'Lid stays shut']], stuck: ['Open it again and look for trim or wires caught in the latch.'], view: trunkOutside, pose: lidShut, was: { trunkLid: [0, 0.82, -28.96] } },
      { part: 'lock_trunk_key_cylinder', do: 'Open the lid with the key turned clockwise.', tools: ['key'], specs: [['Normal', 'Lid opens, console lever is switched on']], stuck: ['Press down on the lid while you turn the key.'], view: trunkOutside, seeThrough: keyCover, pose: lidOpen, was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
      { do: 'Shut the lid and open it with the console lever.', specs: [['Normal', 'Lid opens']], stuck: ['If the lever does nothing, open the lid with the key turned clockwise first.'], view: trunkOutside, pose: lidShut },
      { do: 'Shut the lid and open it with the remote’s trunk button.', specs: [['Normal', 'Lid opens']], stuck: ['Shut both doors and take the key out of the ignition.'], view: trunkOutside },
    ],
  },
};
