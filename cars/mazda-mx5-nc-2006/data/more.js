// Bolts, nuts and small parts for the jobs on discs, shocks, doors, seats, console and hardtop. Torques: the workshop manual of the 2006 2.0 for North America. None was found for the 1.8, so each one says 'check'.
const T = v => ['Torque', v, 'check'], n = q => ['Quantity', q], est = ['Where', 'Estimate', 'check'];
const parts = {
  // brakes
  frontBracketBolts: { name: 'Front caliper bracket bolts', nodes: ['front_bracket_bolts'], axis: [-1, 0, 0], does: 'Hold the bracket of the front brake. They come out to change the disc.', holds: ['frontCaliperBrackets'], specs: [n('2 per side'), T('58–75 ft-lb (78–102 N·m)')] },
  rearBracketBolts: { name: 'Rear caliper bracket bolts', nodes: ['rear_bracket_bolts'], axis: [-1, 0, 0], does: 'Hold the bracket of the rear brake. They come out to change the disc.', holds: ['rearCaliperBrackets'], specs: [n('2 per side'), T('36–51 ft-lb (49–69 N·m)')] },
  frontDiscScrews: { name: 'Front disc screws', nodes: ['front_disc_screws'], axis: [1, 0, 0], does: 'Keep the disc on the hub while the wheel is off.', holds: ['frontDiscs'], specs: [n('2 per side'), T('87–130 in-lb (9.8–14.7 N·m)')] },
  // suspension
  frontShockNuts: { name: 'Front shock upper nuts', nodes: ['front_shock_nuts'], axis: [0, 1, 0], does: 'Hold the top of the shock and spring to the body. The nut in the middle is another one: leave it alone.', holds: ['frontShocks'], specs: [n('3 per side'), T('34–46 ft-lb (46–63 N·m)')] },
  frontShockBolt: { name: 'Front shock lower bolt', nodes: ['front_shock_bolt'], axis: [0, 0, 1], does: 'Joins the shock to the lower arm.', holds: ['frontShocks'], specs: [T('58–76 ft-lb (78–103 N·m)')] },
  frontUpperArmBolts: { name: 'Front upper arm bolts', nodes: ['front_upper_arm_bolts'], axis: [0, 0, 1], does: 'The upper arm swings on them.', holds: ['frontUpperArms'], specs: [n('2 per side'), T('62–72 ft-lb (84–98 N·m)')] },
  frontUpperJointNut: { name: 'Front upper ball joint nut', nodes: ['front_upper_joint_nut'], axis: [0, -1, 0], does: 'Holds the upper arm to the knuckle.', holds: ['frontUpperArms'], specs: [T('42–53 ft-lb (56–72 N·m)')] },
  rearShockNuts: { name: 'Rear shock upper nuts', nodes: ['rear_shock_nuts'], axis: [0, 1, 0], does: 'Hold the top of the shock and spring to the body.', holds: ['rearShocks'], specs: [n('2 per side, and one bolt'), T('34–46 ft-lb (46–63 N·m)'), ['Bolt', '17–23 ft-lb (24–32 N·m)', 'check']] },
  rearShockBolt: { name: 'Rear shock lower bolt', nodes: ['rear_shock_bolt'], axis: [0, 0, -1], does: 'Joins the shock to the knuckle.', holds: ['rearShocks'], specs: [T('65–88 ft-lb (88–119 N·m)')] },
  rearUpperLinkBolt: { name: 'Rear upper link bolt', nodes: ['rear_upper_link_bolt'], axis: [0, 0, -1], does: 'The rear one of the upper links swings on it.', holds: ['rearLinks'], specs: [T('56–75 ft-lb (76–102 N·m)')] },
  frontStabilizerLinks: { name: 'Front stabilizer links', nodes: ['front_link'], does: 'Join the ends of the stabilizer bar to the suspension. Worn ones knock on small bumps.', ends: ['frontStabilizer', 'frontLowerArms'], specs: [n('1 per side'), ['Turns with', '2–17 in-lb (0.2–2.0 N·m)', 'check']] },
  frontLinkNuts: { name: 'Front stabilizer link nuts', nodes: ['front_link_nuts'], axis: [-1, 0, 0], does: 'Hold the link at both ends.', holds: ['frontStabilizerLinks'], specs: [n('2 per side'), T('32–45 ft-lb (43–61 N·m)')] },
  rearStabilizerLinks: { name: 'Rear stabilizer links', nodes: ['rear_link'], does: 'Join the ends of the rear stabilizer bar to the suspension.', ends: ['rearStabilizer', 'rearKnuckles'], specs: [n('1 per side')] },
  rearLinkNuts: { name: 'Rear stabilizer link nuts', nodes: ['rear_link_nuts'], axis: [-1, 0, 0], does: 'Hold the link at both ends.', holds: ['rearStabilizerLinks'], specs: [n('2 per side'), T('32–45 ft-lb (43–61 N·m)')] },
  // starter and alternator
  starterBolts: { name: 'Starter bolts', nodes: ['starter_bolts'], axis: [0, 0, 1], does: 'Hold the starter to the gearbox housing.', holds: ['starter'], specs: [n('2'), T('29–37 ft-lb (39–51 N·m)'), est] },
  alternatorBolts: { name: 'Alternator bolts', nodes: ['alternator_bolts'], axis: [0, 0, 1], does: 'Hold the alternator to the engine.', holds: ['alternator'], specs: [n('3'), T('29–37 ft-lb (39–51 N·m)'), est] },
  alternatorTerminals: { name: 'Alternator terminals', nodes: ['alternator_terminals'], axis: [0, 0, -1], does: 'B sends the current to the battery and is always live. The small plug talks to the engine computer.', on: ['alternator'], specs: [['Nut on B', '87–130 in-lb (9.8–14.7 N·m)', 'check'], est] },
  alternatorDuct: { name: 'Alternator heat duct', nodes: ['alternator_duct'], does: 'Keeps the heat of the exhaust off the alternator. Never leave it out.', on: ['alternator'], specs: [['Bolts', '69–96 in-lb (7.8–10.8 N·m)', 'check'], ['Shape', 'Estimate', 'check']] },
  hornBolt: { name: 'Horn bolt', nodes: ['horn_bolt'], axis: [0, 0, 1], does: 'Holds the horn.', holds: ['horn'], specs: [est] },
  wiperNuts: { name: 'Wiper arm nuts', nodes: ['wiper_nuts'], axis: [0, 1, 0], does: 'Hold the arms to their shafts. Each has a cap on it.', holds: ['wipers'], specs: [n('2'), T('17–20 ft-lb (23–27 N·m)')] },
  clutchPushrod: { name: 'Clutch pedal push rod', nodes: ['clutch_pushrod'], axis: [0, .05, 1], does: 'Joins the clutch pedal to its cylinder. Its length sets the free play of the pedal.', ends: ['pedals', 'frontBody'], specs: [['Lock nut', '105–147 in-lb (11.8–16.7 N·m)', 'check'], ['Free play', '5–15 mm (0.2–0.6 in)', 'check']] },
  // doors
  doorTrimScrews: { name: 'Door panel screws', nodes: ['door_trim_screws'], axis: [-1, 0, 0], does: 'Hold the door panel. Small covers hide them.', holds: ['doorTrims'], specs: [n('3 per door'), ['Clips', '8 or so, round the edge', 'check']] },
  doorWoofers: { name: 'Bose door woofers', number: 'NE6266960', nodes: ['door_woofer'], does: 'Play the low notes. Each has 1 ohm, so a normal speaker doesn’t suit the amplifier.', on: ['doorModules'], specs: [['Size', '200 mm', 'check'], ['Resistance', '1 ohm'], ['Number', 'NE6266960', 'check']] },
  doorTweeters: { name: 'Upper door speakers', nodes: ['door_tweeter'], does: 'Play the high notes.', on: ['doorTrims'], specs: [['Size', '80 mm', 'check'], ['Resistance', '3.6 ohm', 'check']] },
  doorSpeakerPlugs: { name: 'Door speaker plugs', nodes: ['door_speaker_plugs'], does: 'Bring the sound from the Bose amplifier.', on: ['doorWoofers'], specs: [est] },
  doorModules: { name: 'Door inner plates', nodes: ['door_module'], does: 'Close the door towards the cabin. The woofer sits on them, and the window parts are behind.', on: ['doors'], specs: [['Shape', 'Estimate', 'check']] },
  doorModuleScrews: { name: 'Door inner plate screws', nodes: ['door_module_screws'], axis: [-1, 0, 0], does: 'Hold the inner plate to the door.', holds: ['doorModules'], specs: [['Quantity', 'Count them. The two lowest differ from the rest', 'check']] },
  glassNuts: { name: 'Window glass nuts', nodes: ['glass_nuts'], axis: [-1, 0, 0], does: 'Hold the glass to the regulator. How tight they sit in their slots sets the place of the glass.', holds: ['doorGlass'], specs: [n('2 per door')] },
  mirrorBolts: { name: 'Outside mirror bolts', nodes: ['mirror_bolts'], axis: [0, 1, 0], does: 'Hold the mirror to the door. The mirror hides them until you turn it.', holds: ['mirrors'], specs: [n('2 per side'), T('37–54 in-lb (4.2–6.1 N·m)')] },
  doorLatchScrews: { name: 'Door latch screws', nodes: ['door_latch_screws'], axis: [0, 0, -1], does: 'Hold the latch to the rear edge of the door.', holds: ['doorLatches'], specs: [n('3 per door'), est] },
  // radiator, throttle body, steering
  radiatorLowerBrackets: { name: 'Radiator lower brackets', nodes: ['radiator_lower_brackets'], axis: [0, -1, 0], does: 'Carry the radiator from below. With them off it comes down.', holds: ['radiator'], specs: [n('2'), T('13.7–18.8 ft-lb (18.6–25.5 N·m)'), est] },
  radiatorUpperBrackets: { name: 'Radiator upper brackets', nodes: ['radiator_upper_brackets'], axis: [0, 1, 0], does: 'Hold the top of the radiator in rubber.', holds: ['radiator'], specs: [n('2'), T('69–96 in-lb (7.8–10.8 N·m)'), est] },
  throttleBolts: { name: 'Throttle body bolts', nodes: ['throttle_bolts'], axis: [.12, 0, .99], does: 'Hold the throttle body to the intake manifold.', holds: ['throttleBody'], specs: [['Quantity', '4', 'check'], T('71–101 in-lb (8.0–11.5 N·m)')] },
  tieRodEnds: { name: 'Tie rod ends', nodes: ['tie_rod_end'], does: 'Joints between the steering rack and the front wheels. Worn ones make the steering loose.', ends: ['steeringRack', 'frontKnuckles'], specs: [n('1 per side')] },
  tieRodNuts: { name: 'Tie rod end nuts', nodes: ['tie_rod_nut'], axis: [0, 1, 0], does: 'Hold the tie rod ends to the knuckles. A split pin keeps each from turning.', holds: ['tieRodEnds'], specs: [n('1 per side'), T('35–44 ft-lb (47–59 N·m)')] },
  tieRodLockNuts: { name: 'Tie rod lock nuts', nodes: ['tie_rod_locknut'], axis: [1, 0, -.13], does: 'Keep the wheel alignment where it was set.', holds: ['tieRodEnds'], specs: [n('1 per side'), T('51–72 ft-lb (69–98 N·m)')] },
  trunkLatch: { name: 'Trunk latch', nodes: ['trunk_latch'], does: 'Keeps the trunk shut. An electric opener is part of it.', on: ['trunkLid'], specs: [['Bolts', '70–95 in-lb (7.9–10.7 N·m)', 'check'], ['Where', 'Estimate', 'check']] },
  // cabin
  shiftKnob: { name: 'Shift knob', file: 'cabin', nodes: ['shift_knob'], axis: [0, 1, .05], does: 'Shows the gears. It screws off.', on: ['shifter'] },
  seatBolts: { name: 'Seat bolts', nodes: ['seat_bolts'], axis: [0, 1, 0], does: 'Hold the seat to the floor.', holds: ['seats'], specs: [n('4 per seat'), T('27–40 ft-lb (36–54 N·m)')] },
  consoleScrews: { name: 'Center console screws', nodes: ['console_screws'], axis: [0, 1, 0], does: 'Hold the console. Two covers and the boots hide them.', holds: ['console'], specs: [['Quantity', '4 or 5', 'check'], est] },
  amplifierBolts: { name: 'Bose amplifier bolts', nodes: ['amplifier_bolts'], axis: [0, 0, 1], does: 'Hold the amplifier to the wall behind the seats.', holds: ['boseAmplifier'], specs: [n('4'), T('61–87 in-lb (6.9–9.8 N·m)')] },
  amplifierPlug: { name: 'Bose amplifier plug', nodes: ['amplifier_plug'], does: 'Brings power and the signal of the radio, and takes the sound to all speakers.', on: ['boseAmplifier'] },
  sideLocks: { name: 'Hardtop side latches', nodes: ['side_locks'], does: 'Hold the hardtop behind each seat.', holds: ['hardtop'], specs: [n('2'), ['Bolts', '87–155 in-lb (9.8–17.5 N·m)', 'check'], ['Shape', 'Estimate', 'check']] },
  softTopUp: { name: 'Soft top, up', file: 'body', nodes: ['soft_top', 'soft_top_border', 'soft_top_window'], spare: 'roof/soft', does: 'The cloth roof over your heads, with a heated glass window. Here it has the shape of the hardtop, the real one may differ a little.', specs: [['Gap at the front latch', '3–7 mm (0.12–0.27 in)', 'check']] },
};
for (const id in parts) parts[id].file ||= 'service';
export default parts;
