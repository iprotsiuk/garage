// App units: 1 = 10 cm. x driver's side, y up, z forward. -x points into the cabin.
const doorIn = { from: [-2.4, 1.413, -13.524], at: [6.9, -1.487, -13.324] };                 // whole inner side
const doorNear = (at, d = 2.8, up = 0.7, side = 0) => ({ from: [at[0] - d, at[1] + up, at[2] + side], at });
const doorSpeaker = { from: [3.3, -2.943, -10.8], at: [6.9, -2.943, -9.035] };             // from the seat, clear of the dashboard
const doorWide = { from: [-1.6, 2.221, -13.968], at: [7.1, 0.521, -13.968] };               // with the raised glass
const doorLow = { from: [5, -6.977, -13.775], at: [7.3, -4.577, -14.075] };               // lower edge
const doorBench = { from: [-3.6, -0.796, -12.081], at: [4.2, -2.196, -12.681] };             // regulator in front of the door
const doorDrum = { from: [1.9, -1.475, -13.589], at: [4.1, -2.175, -14.289] };
const doorOutside = { from: [14.4, 4.0, -18.6], at: [7.0, 1.4, -15.2] };
const doorSkin = ['door_shell'], doorGlass = ['door_glass', 'door_glass_bushing', 'door_glass_bushing_bolt'], doorCarrier = ['door_regulator_carrier'], doorGlassBolts = ['door_glass_bolts_rear', 'door_glass_bolt_front'];
// how far the window is open, in cm. The glass runs on a curve
export const doorWindow = (cm, parts = [...doorGlass, ...doorCarrier, ...doorGlassBolts]) => ({ parts, pivot: [-4.650, -3.269, 0], axis: [0, 0, -1], deg: cm * 0.4584, move: [0, 0, cm * 0.0214] });
const doorRegulator = ['door_regulator', 'door_regulator_carrier', 'door_regulator_cables', 'door_regulator_adjusters', 'door_regulator_drum', 'door_regulator_drum_cover', 'door_window_motor'];
// the regulator in front of the door, turned so that the drum faces you
const doorOut = (parts, extra = [0, 0, 0], home) => ({ parts, pivot: [7.35, -2.196, -12.681], axis: [0, 1, 0], deg: home ? 0 : 180, move: home ? [0, 0, 0] : [-3.2 + extra[0], extra[1], extra[2]] });
const pullIn = (a = 0.4, b = 1.8) => [[-a, 0, 0], [-b, 0.1, 0]];
const screenOut = [[-0.35, 0, 0], [-2.4, 0.2, 0]];
const frontGuideOut = [[-0.0, -0.4, 0.1], [-2.6, -1.0, 0.4]], rearGuideOut = [[0.2, -0.3, 0.1], [-2.8, -0.5, 0.5]];
const switchUp = deg => ({ parts: ['door_window_switch', 'door_window_switch_connector'], pivot: [0, -2.39, -13.9], axis: [1, 0, 0], deg, move: deg ? [0, 0.5, 0] : [0, 0, 0] });
const switchView = { from: [1.6, 0.71, -16.6], at: [0, -2.39, -13.9] };

export default {
  closeWindow: {
    name: 'Close the window', safety: ['windowPinch'],
    steps: [
      { part: 'door_glass', do: 'Raise the window all the way, then switch the ignition off.', stuck: ['If the glass stops partway, help it up with your palms on both sides.'], view: doorWide, pose: doorWindow(0), was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  cleanRuns: {
    name: 'Clean and lubricate the glass runs', supplies: ['Silicone spray, safe for rubber', 'Glass cleaner'], safety: ['windowPinch', 'spray'],
    steps: [
      { part: 'door_glass', do: 'Open the door and lower the window all the way. Switch the ignition off.', stuck: ['If the glass stops partway, push it down gently by hand.'], view: doorOutside, pose: doorWindow(35), was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_front_guide', do: 'Wipe the rubber run of the front guide with a damp cloth.', tools: ['rags'], specs: [['Location', 'Behind the quarter glass']], stuck: ['Wrap the cloth around a plastic trim tool to reach the bottom of the run.', 'Repeat until the cloth stays clean.'], view: { from: [4.3, 2.615, -16.285], at: [6.8, 1.615, -13.485] }, was: { door_front_guide: [6.92, -0.22, -13.09] } },
      { part: 'door_front_guide', do: 'Spray silicone into the run from top to bottom.', specs: [['Use', 'Silicone spray, safe for rubber'], ['Don’t use', 'Grease or WD-40']], stuck: ['Use the straw and spray down into the door as well.', 'Hold a cloth behind the run to keep spray off the trim and paint.'], view: { from: [4.3, 2.615, -16.285], at: [6.8, 1.615, -13.485] }, was: { door_front_guide: [6.92, -0.22, -13.09] } },
      { part: 'door_belt_molding', do: 'Wipe the lip of the belt molding, then wipe it again with a little silicone on the cloth.', tools: ['rags'], specs: [['Location', 'Outside, where the glass enters the door']], stuck: ['Lift the lip slightly with a finger and clean below it.', 'A hard or cracked lip drags on the glass. Replace the molding.'], view: { from: [11.8, 3.221, -14.568], at: [7.6, 0.521, -13.968] }, was: { door_belt_molding: [7.35, 0.5, -14.68] } },
      { part: 'door_glass', do: 'Raise the window and wipe both sides of the glass clean.', tools: ['rags'], specs: [['Ignition', 'On']], stuck: ['Wipe off silicone at once. It smears on glass.'], view: doorOutside, pose: doorWindow(0), was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_glass', do: 'Run the window down and up 5 times.', specs: [['Pause', '10 seconds between runs']], stuck: ['The first runs spread the silicone. The window gets faster with each one.'], view: doorOutside, was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  removeDoorTrim: {
    name: 'Remove the door trim', safety: ['windowPinch'],
    steps: [
      { do: 'Switch the ignition off and take the key out.', stuck: ['The window switch must have no power while your hands are near the glass.'], view: doorIn },
      { part: 'door_trim_handle_screw_cover', do: 'Pry off the cover beside the inner handle.', tools: ['flatSmall', 'tape'], stuck: ['Put tape on the blade so that it doesn’t scratch.', 'Pull the inner handle to see the edge of the cover.'], view: doorNear([6.65, -0.365, -11.18], 2.4), motion: { kind: 'pull', out: pullIn(0.05, 1.35) }, removes: ['door_trim_handle_screw_cover'], was: { door_trim_handle_screw_cover: [6.68, -0.36, -11.16] } },
      { part: 'door_trim_screw_handle', do: 'Remove the screw behind the cover.', tools: ['phillips'], stuck: ['Push hard on the screwdriver so the head doesn’t strip.'], view: doorNear([6.7, -0.264, -11.288], 2.2), motion: { kind: 'turn', deg: 360, lift: 0.5 }, removes: ['door_trim_screw_handle'], was: { door_trim_screw_handle: [6.75, -0.27, -11.3] } },
      { part: 'door_trim_pull_cover', do: 'Pry off the cover at the top of the pull handle.', tools: ['flatSmall', 'tape'], stuck: ['Put tape on the blade so that it doesn’t scratch.', 'Look for a small slot at the edge of the cover.'], view: doorNear([6.2, -0.918, -10.866], 2.4), motion: { kind: 'pull', out: pullIn(0.2, 1.2) }, removes: ['door_trim_pull_cover'], was: { door_trim_pull_cover: [6.21, -0.91, -10.9] } },
      { part: 'door_trim_screw_pull', do: 'Remove the screw in the pull handle.', tools: ['phillips'], stuck: ['A magnetic screwdriver keeps the screw from falling into the handle.'], view: doorNear([6.4, -0.869, -10.859], 2.4), motion: { kind: 'turn', deg: 360, lift: 0.8 }, removes: ['door_trim_screw_pull'], was: { door_trim_screw_pull: [6.79, -0.88, -10.9] } },
      { part: 'door_trim_screw_holder', do: 'Remove the screw in the cup holder.', tools: ['phillips'], stuck: ['Come in from above, at an angle.', 'Lift the mat out of the cup holder if it has one.'], view: { from: [4.6, -1.018, -11.766], at: [6.7, -3.318, -10.966] }, seeThrough: ['door_trim'], motion: { kind: 'turn', deg: 360, lift: 0.5 }, removes: ['door_trim_screw_holder'], was: { door_trim_screw_holder: [6.85, -3.4, -11.03] } },
      { part: 'door_trim_clips', do: 'Work the trim tool behind the edge and release the 8 clips.', tools: ['trimTool'], specs: [['Clips', '8']], stuck: ['Pry right beside each clip, not between them.', 'Replace a clip that breaks. A loose trim rattles.'], view: doorIn, seeThrough: ['door_trim'], was: { door_trim_clips: [6.95, -2.44, -12.98] } },
      { part: 'door_trim', do: 'Pull the trim up until its 3 tabs come off the door.', specs: [['Tabs', '3, top edge']], stuck: ['Bump the lower edge up with your palms.', 'Hold the trim close to the door. Wires are still connected on the driver’s side.'], view: doorIn, with: ['door_trim_clips', 'door_inner_handle_cover', 'lock_switch'], pose: { parts: ['door_trim', 'door_trim_clips', 'door_inner_handle_cover', 'lock_switch'], pivot: [6.8, -1.584, -13.539], axis: [0, 0, 1], deg: 0, move: [-0.5, 0.3, 0] }, was: { door_trim: [6.49, -1.95, -13.27] } },
      { part: 'door_trim', do: 'Driver’s side: unplug the lock switch at the pull handle.', specs: [['Connector', 'Driver’s side only']], stuck: ['Press the lock tab on the connector, then pull it off.', 'The passenger’s trim has no connector. Go to the next step.'], view: doorIn, was: { door_trim: [6.49, -1.95, -13.27] } },
      { part: 'door_inner_handle_cover', do: 'Release the 2 tabs of the inner handle cover and take the cover off the handle.', specs: [['Tabs', '2']], stuck: ['Pull the inner handle and turn the cover to pass it over the lever.'], view: doorNear([6.2, -0.062, -11.448], 2.6), motion: { kind: 'pull', out: pullIn(0.3, 1.4) }, removes: ['door_inner_handle_cover'], was: { door_inner_handle_cover: [6.57, -0.36, -11.45] } },
      { part: 'door_trim', with: ['door_trim_clips', 'lock_switch'], do: 'Take the trim off.', tools: [], stuck: ['Lay it on a soft cloth, face up.', 'Move any clip that stayed in the door back to the trim.'], view: doorIn, motion: { kind: 'pull', out: [[-0.4, 0, 0], [-2.4, 0.3, 0]] }, removes: ['door_trim', 'door_trim_clips', 'lock_switch'], was: { door_trim: [6.49, -1.95, -13.27] } },
    ],
  },
  fitDoorTrim: {
    name: 'Fit the door trim', safety: ['windowPinch'],
    steps: [
      { part: 'door_trim', with: ['door_trim_clips', 'lock_switch'], do: 'Hold the trim in front of the door. Driver’s side: plug in the lock switch.', specs: [['Connector', 'Driver’s side only']], stuck: ['Check that all 8 clips are on the trim.', 'The ignition must be off.'], view: doorIn, motion: { kind: 'fit', out: [[-0.4, 0, 0], [-2.4, 0.3, 0]] }, fits: ['door_trim', 'door_trim_clips', 'lock_switch'], was: { door_trim: [6.49, -1.95, -13.27] } },
      { part: 'door_inner_handle_cover', do: 'Pass the inner handle cover over the handle and snap in its 2 tabs.', specs: [['Tabs', '2']], stuck: ['Pull the inner handle to get the cover past it.'], view: doorNear([6.2, -0.062, -11.448], 2.6), pose: { parts: ['door_inner_handle_cover'], pivot: [6.8, -1.584, -13.539], axis: [0, 0, 1], deg: 0, move: [-0.5, 0.3, 0] }, motion: { kind: 'fit', out: pullIn(0.3, 1.4) }, fits: ['door_inner_handle_cover'], was: { door_inner_handle_cover: [6.57, -0.36, -11.45] } },
      { part: 'door_trim', with: ['door_trim_clips', 'door_inner_handle_cover', 'lock_switch'], do: 'Hook the 3 tabs over the top edge of the door and push the trim down.', specs: [['Tabs', '3, top edge']], stuck: ['Check that no wire is caught behind the trim.', 'Turn the lock knob so it passes through the cover.'], view: doorIn, pose: { parts: ['door_trim', 'door_trim_clips', 'door_inner_handle_cover', 'lock_switch'], pivot: [6.8, -1.584, -13.539], axis: [0, 0, 1], deg: 0 }, was: { door_trim: [6.49, -1.95, -13.27] } },
      { part: 'door_trim_clips', do: 'Press the edge of the trim until all 8 clips snap in.', specs: [['Clips', '8']], stuck: ['Line up each clip with its hole before you press.'], view: doorIn, seeThrough: ['door_trim'], was: { door_trim_clips: [6.95, -2.44, -12.98] } },
      { part: 'door_trim_screw_holder', do: 'Fit the screw in the cup holder.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Start all 3 screws by hand before you tighten them.'], view: { from: [4.6, -1.018, -11.766], at: [6.7, -3.318, -10.966] }, seeThrough: ['door_trim'], motion: { kind: 'turn', deg: -360, lift: 0.5, fit: true }, fits: ['door_trim_screw_holder'], was: { door_trim_screw_holder: [6.85, -3.4, -11.03] } },
      { part: 'door_trim_screw_pull', do: 'Fit the screw in the pull handle.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Don’t overtighten it. The plastic can crack.'], view: doorNear([6.4, -0.869, -10.859], 2.4), motion: { kind: 'turn', deg: -360, lift: 0.8, fit: true }, fits: ['door_trim_screw_pull'], was: { door_trim_screw_pull: [6.79, -0.88, -10.9] } },
      { part: 'door_trim_pull_cover', do: 'Press the cover into the pull handle.', tools: [], stuck: ['The slot for the screwdriver points the same way as before.'], view: doorNear([6.2, -0.918, -10.866], 2.4), motion: { kind: 'fit', out: pullIn(0.2, 1.2) }, fits: ['door_trim_pull_cover'], was: { door_trim_pull_cover: [6.21, -0.91, -10.9] } },
      { part: 'door_trim_screw_handle', do: 'Fit the screw beside the inner handle.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Pull the inner handle for more room.'], view: doorNear([6.7, -0.264, -11.288], 2.2), motion: { kind: 'turn', deg: -360, lift: 0.5, fit: true }, fits: ['door_trim_screw_handle'], was: { door_trim_screw_handle: [6.75, -0.27, -11.3] } },
      { part: 'door_trim_handle_screw_cover', do: 'Press the cover in beside the inner handle.', tools: [], stuck: ['Work the inner handle and the lock knob. Both must move freely.'], view: doorNear([6.65, -0.365, -11.18], 2.4), motion: { kind: 'fit', out: pullIn(0.05, 1.35) }, fits: ['door_trim_handle_screw_cover'], was: { door_trim_handle_screw_cover: [6.68, -0.36, -11.16] } },
    ],
  },
  removeDoorSpeaker: {
    name: 'Remove the door speaker', safety: [],
    steps: [
      { part: 'door_speaker_screws', do: 'Remove the 4 speaker screws.', tools: ['phillips'], specs: [['Screws', '4']], stuck: ['Hold the speaker as the last screw comes out.'], view: doorSpeaker, motion: { kind: 'pull', out: pullIn() }, removes: ['door_speaker_screws'], was: { door_speaker_screws: [6.94, -2.94, -9.01] } },
      { part: 'door_speaker', with: ['door_speaker_connector'], do: 'Pull the speaker out a little and unplug it.', specs: [['Terminals', 'Face down']], stuck: ['Press the lock tab on the connector.'], view: doorSpeaker, pose: { parts: ['door_speaker'], pivot: [6.9, -2.943, -9.035], axis: [0, 1, 0], deg: 0, move: [-0.7, 0, 0] }, was: { door_speaker: [7.14, -2.94, -9.01] } },
      { part: 'door_speaker', do: 'Take the speaker out.', tools: [], stuck: ['Don’t touch the cone. It tears easily.'], view: doorSpeaker, motion: { kind: 'pull', out: [[-0.5, 0, 0], [-2, 0.2, 0]] }, removes: ['door_speaker'], was: { door_speaker: [7.14, -2.94, -9.01] } },
    ],
  },
  fitDoorSpeaker: {
    name: 'Fit the door speaker', safety: [],
    steps: [
      { part: 'door_speaker', do: 'Plug in the speaker and set it in the door with the terminals facing down.', specs: [['Terminals', 'Face down']], stuck: ['The connector clicks when it is in all the way.'], view: doorSpeaker, pose: { parts: ['door_speaker'], pivot: [6.9, -2.943, -9.035], axis: [0, 1, 0], deg: 0 }, motion: { kind: 'fit', out: [[-0.5, 0, 0], [-2, 0.2, 0]] }, fits: ['door_speaker'], was: { door_speaker: [7.14, -2.94, -9.01] } },
      { part: 'door_speaker_screws', do: 'Fit the 4 screws.', tools: ['phillips'], specs: [['Screws', '4'], ['Torque', 'No value given. Snug, by hand']], stuck: ['Start all 4 by hand, then tighten them crosswise.'], view: doorSpeaker, motion: { kind: 'fit', out: pullIn() }, fits: ['door_speaker_screws'], was: { door_speaker_screws: [6.94, -2.94, -9.01] } },
    ],
  },
  removeDoorScreen: {
    name: 'Remove the door screen', safety: ['doorEdges'],
    steps: [
      { part: 'door_inner_handle_screw', do: 'Remove the inner handle screw.', tools: ['phillips'], stuck: ['The screw is at the front end of the handle.'], view: doorNear([6.9, -0.317, -11.073], 2.4), motion: { kind: 'turn', deg: 360, lift: 0.5 }, removes: ['door_inner_handle_screw'], was: { door_inner_handle_screw: [6.93, -0.32, -10.99] } },
      { part: 'door_inner_handle', do: 'Lift the inner handle off the door and unhook its 2 cables.', specs: [['Cables', '2']], stuck: ['Slide the handle to free its hooks from the door.', 'Turn each cable until its end lines up with the slot in the lever. Mark which cable goes where.'], view: doorNear([6.8, -0.361, -11.502], 2.8), motion: { kind: 'pull', out: pullIn(0.4, 1.8) }, removes: ['door_inner_handle'], was: { door_inner_handle: [6.8, -0.36, -11.45] } },
      { part: 'door_pad_bolts', do: 'Remove the bolts of pads A and B.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '4', 'check']], stuck: ['The pads sit on the door screen, below the middle.'], view: doorNear([6.9, -3.163, -15.147], 7.5), motion: { kind: 'pull', out: pullIn() }, removes: ['door_pad_bolts'], was: { door_pad_bolts: [6.93, -3.16, -15.24] } },
      { part: 'door_pads', do: 'Take off both pads.', specs: [['Pads', '2']], stuck: ['Pad A is the front one. Mark them.'], view: doorNear([6.8, -3.163, -15.147], 7.5), motion: { kind: 'pull', out: pullIn(0.4, 2) }, removes: ['door_pads'], was: { door_pads: [6.8, -3.26, -15.13] } },
      { part: 'door_screen', do: 'Peel the door screen off slowly, from the top down.', tools: ['scraper'], specs: [['Sealant', 'Black and sticky']], stuck: ['Cut stubborn sealant with a plastic scraper, close to the metal.', 'Pass the cables and connectors through their slots.', 'Keep the sealant clean. It can go back on.'], view: doorIn, motion: { kind: 'pull', out: screenOut }, removes: ['door_screen'], was: { door_screen: [6.79, -1.91, -13.91] } },
    ],
  },
  fitDoorScreen: {
    name: 'Fit the door screen', supplies: ['Butyl sealant'], safety: ['doorEdges'],
    steps: [
      { part: 'door_screen', do: 'Pass the cables and connectors through the screen and press it onto its sealant.', specs: [['Sealant', 'All around, without gaps']], stuck: ['Water gets into the cabin through a gap in the sealant.', 'Add butyl sealant where the old one tore.', 'Warm the sealant with a hair dryer if it won’t stick.'], view: doorIn, motion: { kind: 'fit', out: screenOut }, fits: ['door_screen'], was: { door_screen: [6.79, -1.91, -13.91] } },
      { part: 'door_pads', do: 'Set both pads in place.', specs: [['Pads', '2']], stuck: ['Pad A goes to the front.'], view: doorNear([6.8, -3.163, -15.147], 7.5), motion: { kind: 'fit', out: pullIn(0.4, 2) }, fits: ['door_pads'], was: { door_pads: [6.8, -3.26, -15.13] } },
      { part: 'door_pad_bolts', do: 'Fit the pad bolts.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '4', 'check'], ['Torque', 'No value given. Snug, by hand']], stuck: ['Start each bolt by hand.'], view: doorNear([6.9, -3.163, -15.147], 7.5), motion: { kind: 'fit', out: pullIn() }, fits: ['door_pad_bolts'], was: { door_pad_bolts: [6.93, -3.16, -15.24] } },
      { part: 'door_inner_handle', do: 'Hook the 2 cables onto the inner handle and set the handle in place.', specs: [['Cables', '2']], stuck: ['Each cable end clicks into its lever.', 'Work the handle and the lock knob before you go on. The latch must follow both.'], view: doorNear([6.8, -0.361, -11.502], 2.8), motion: { kind: 'fit', out: pullIn(0.4, 1.8) }, fits: ['door_inner_handle'], was: { door_inner_handle: [6.8, -0.36, -11.45] } },
      { part: 'door_inner_handle_screw', do: 'Fit the inner handle screw.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Check that the hooks of the handle sit in the door first.'], view: doorNear([6.9, -0.317, -11.073], 2.4), motion: { kind: 'turn', deg: -360, lift: 0.5, fit: true }, fits: ['door_inner_handle_screw'], was: { door_inner_handle_screw: [6.93, -0.32, -10.99] } },
    ],
  },
  freeGlass: {
    name: 'Free the glass from the regulator', safety: ['glassDrop', 'windowPinch', 'doorEdges'],
    steps: [
      { part: 'door_glass', do: 'Lower the window until the glass bolts line up with the openings in the door.', tools: ['ruler'], specs: [['Ignition', 'On'], ['Glass above the molding', '8.86 in (225 mm)']], stuck: ['Measure at the highest point of the glass.', 'If the motor doesn’t move the glass, push it by hand.'], view: doorWide, pose: doorWindow(13), was: { door_glass: [6.71, 1.45, -16.01] } },
      { do: 'Switch the ignition off and take the key out.', stuck: ['The motor must not start while your hands are in the door.'], view: doorWide },
      { part: 'door_glass_bolts_rear', do: 'Hold the glass and remove the 2 rear bolts.', tools: ['socket10?', 'extension', 'ratchet'], specs: [['Bolts', '2']], stuck: ['Reach them through the large upper opening.', 'Stuff a cloth below them so they can’t fall into the door.'], view: doorNear([7.4, -1.562, -15.254], 3.4, 0.5), seeThrough: doorSkin, motion: { kind: 'pull', out: pullIn(0.4, 2.2) }, removes: ['door_glass_bolts_rear'], was: { door_glass_bolts_rear: [7.46, -0.27, -15.45] } },
      { part: 'door_glass_bolt_front', do: 'Remove the front bolt.', tools: ['socket10?', 'extension', 'ratchet'], stuck: ['Reach it through the small oval opening.', 'Move the window slightly if the bolt isn’t in the middle of the opening.'], view: doorNear([7.4, -1.877, -14.075], 3, 0.4), seeThrough: doorSkin, motion: { kind: 'pull', out: pullIn(0.4, 2.2) }, removes: ['door_glass_bolt_front'], was: { door_glass_bolt_front: [7.54, -0.63, -14.14] } },
      { part: 'door_glass', do: 'Slide the glass all the way up by hand. Tape it to the door and wedge it.', tools: ['strongTape', 'wedge'], specs: [['Tape', 'Over the top edge, down both sides']], stuck: ['Push the foam wedge between the glass and the door.', 'Check that the glass can’t slide down before you let go.'], view: doorWide, pose: doorWindow(0, doorGlass), was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  boltGlass: {
    name: 'Bolt the glass to the regulator', safety: ['glassDrop', 'windowPinch', 'doorEdges'],
    steps: [
      { part: 'door_regulator_carrier', do: 'Move the carrier plate with the window switch until its holes line up with the openings.', specs: [['Ignition', 'On'], ['Below the top', 'About 5 in (13 cm)', 'check']], stuck: ['Keep the glass wedged at the top.'], view: doorNear([7.4, -1.668, -14.825], 3.6, 0.5), seeThrough: doorSkin, pose: doorWindow(13, doorCarrier), was: { door_regulator_carrier: [7.37, -0.29, -14.84] } },
      { do: 'Switch the ignition off and take the key out.', stuck: ['The motor must not start while your hands are in the door.'], view: doorIn },
      { part: 'door_glass', do: 'Hold the glass, take off the tape and lower it onto the carrier plate.', specs: [['Holes', '3']], stuck: ['The guide bushing must stay in the rear guide.', 'The front edge must stay in the front run.'], view: doorWide, seeThrough: doorSkin, pose: doorWindow(13, [...doorGlass, ...doorGlassBolts]), was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_glass_bolts_rear', do: 'Fit the 2 rear bolts by hand.', tools: ['socket10?', 'extension'], specs: [['Bolts', '2']], stuck: ['Move the glass a little until the holes line up.'], view: doorNear([7.4, -1.562, -15.254], 3.4, 0.5), seeThrough: doorSkin, motion: { kind: 'fit', out: pullIn(0.4, 2.2) }, fits: ['door_glass_bolts_rear'], was: { door_glass_bolts_rear: [7.46, -0.27, -15.45] } },
      { part: 'door_glass_bolt_front', do: 'Fit the front bolt by hand.', tools: ['socket10?', 'extension'], specs: [['Bolts', '1']], stuck: ['Hold the bolt in the socket with a piece of tape.'], view: doorNear([7.4, -1.877, -14.075], 3, 0.4), seeThrough: doorSkin, motion: { kind: 'fit', out: pullIn(0.4, 2.2) }, fits: ['door_glass_bolt_front'], was: { door_glass_bolt_front: [7.54, -0.63, -14.14] } },
      { part: 'door_glass_bolts_rear', with: ['door_glass_bolt_front'], do: 'Tighten all 3 bolts.', tools: ['socket10?', 'extension', 'torqueIn'], specs: [['Torque', '18–26 in-lb (2.0–2.9 N·m)']], stuck: ['Use a torque wrench. Too much force cracks the glass.'], view: doorNear([7.4, -1.668, -14.825], 3.4, 0.5), seeThrough: doorSkin, was: { door_glass_bolts_rear: [7.46, -0.27, -15.45] } },
      { part: 'door_glass', do: 'Raise the window slowly to the top.', specs: [['Ignition', 'On']], stuck: ['Stop if the glass tips or scrapes. Check the bushing and the front run.'], view: doorWide, pose: doorWindow(0), was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  removeDoorGlass: {
    name: 'Remove the glass', safety: ['glassDrop', 'doorEdges'],
    steps: [
      { part: 'door_glass_stoppers', do: 'Mark where both glass stoppers sit.', tools: ['paintMarker'], specs: [['Stoppers', '2']], stuck: ['The bolt holes are slotted. The marks save you the height adjustment later.'], view: doorNear([6.9, -0.161, -15.361], 8), seeThrough: doorSkin, was: { door_glass_stoppers: [7.19, -0.17, -15.39] } },
      { part: 'door_glass_stopper_bolts', do: 'Remove the 2 stopper bolts.', tools: ['socket10?', 'ratchet'], specs: [['Bolts', '2']], stuck: ['Hold each stopper from behind so it can’t fall into the door.'], view: doorNear([6.9, -0.161, -15.361], 8), motion: { kind: 'pull', out: pullIn() }, removes: ['door_glass_stopper_bolts'], was: { door_glass_stopper_bolts: [6.94, -0.06, -15.39] } },
      { part: 'door_glass_stoppers', do: 'Take out both stoppers.', specs: [['Stoppers', '2']], stuck: ['Reach them through the upper openings.', 'Mark which one is the front one.'], view: doorNear([7.2, -0.261, -15.361], 8), seeThrough: doorSkin, motion: { kind: 'pull', out: [[0.1, -0.5, 0], [-2.4, -1.2, 0]] }, removes: ['door_glass_stoppers'], was: { door_glass_stoppers: [7.19, -0.17, -15.39] } },
      { part: 'door_glass', with: ['door_glass_bushing', 'door_glass_bushing_bolt'], do: 'Take off the tape and lift the glass straight up out of the door.', tools: ['helper', 'blanket'], specs: [['People', '2']], stuck: ['Tip the front edge down a little to clear the front guide.', 'Lay the glass on a blanket.'], view: { from: [-2.4, 3.824, -14.382], at: [7, 2.224, -14.182] }, motion: { kind: 'pull', out: [[-0.25, 1.4, 0], [-1.6, 4.0, 0]] }, removes: ['door_glass', 'door_glass_bushing', 'door_glass_bushing_bolt'], was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  fitDoorGlass: {
    name: 'Fit the glass', safety: ['glassDrop', 'doorEdges'],
    steps: [
      { part: 'door_glass', with: ['door_glass_bushing', 'door_glass_bushing_bolt'], do: 'Lower the glass into the door from above. Guide the front edge into its run and the bushing into the rear guide.', tools: ['helper'], specs: [['People', '2']], stuck: ['Look through the upper rear opening to see the bushing enter the guide.'], view: { from: [-2.4, 3.824, -14.382], at: [7, 2.224, -14.182] }, motion: { kind: 'fit', out: [[-0.25, 1.4, 0], [-1.6, 4.0, 0]] }, fits: ['door_glass', 'door_glass_bushing', 'door_glass_bushing_bolt'], was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_glass', do: 'Tape the glass to the door and wedge it at the top.', tools: ['strongTape', 'wedge'], specs: [['Tape', 'Over the top edge, down both sides']], stuck: ['Check that the glass can’t slide down before you let go.'], view: doorWide, was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_glass_stoppers', do: 'Set both stoppers in the door at your marks.', specs: [['Stoppers', '2']], stuck: ['The arm of each stopper points toward the glass.'], view: doorNear([7.2, -0.261, -15.361], 8), seeThrough: doorSkin, motion: { kind: 'fit', out: [[0.1, -0.5, 0], [-2.4, -1.2, 0]] }, fits: ['door_glass_stoppers'], was: { door_glass_stoppers: [7.19, -0.17, -15.39] } },
      { part: 'door_glass_stopper_bolts', do: 'Fit and tighten the 2 stopper bolts.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '79–112 in-lb (8.9–12.7 N·m)']], stuck: ['Hold the stopper on its marks while you tighten the bolt.'], view: doorNear([6.9, -0.161, -15.361], 8), motion: { kind: 'fit', out: pullIn() }, fits: ['door_glass_stopper_bolts'], was: { door_glass_stopper_bolts: [6.94, -0.06, -15.39] } },
    ],
  },
  cleanGuides: {
    name: 'Clean the glass guides', supplies: ['Silicone spray, safe for rubber', 'Silicone grease'], safety: ['doorEdges', 'spray'],
    steps: [
      { part: 'door_front_guide', do: 'Wipe the front guide from inside the door until the cloth stays clean.', tools: ['flashlight', 'rags'], specs: [['Location', 'Below the quarter glass']], stuck: ['Reach it through the front openings. A damp cloth on a stick helps.'], view: { from: [3.6, -0.198, -15.62], at: [7.4, -1.398, -12.52] }, seeThrough: ['door_shell', 'door_glass'], was: { door_front_guide: [6.92, -0.22, -13.09] } },
      { part: 'door_front_guide', do: 'Spray silicone into the full length of the front run.', specs: [['Use', 'Silicone spray, safe for rubber']], stuck: ['Replace the run if the rubber is torn or has come out of the guide.'], view: { from: [3.6, -0.198, -15.62], at: [7.4, -1.398, -12.52] }, seeThrough: ['door_shell', 'door_glass'], was: { door_front_guide: [6.92, -0.22, -13.09] } },
      { part: 'door_rear_guide', do: 'Wipe the old grease and dirt out of the rear guide.', tools: ['flashlight', 'smallBrush', 'rags'], specs: [['Location', 'Behind the rear openings']], stuck: ['Push the cloth into the channel with a small brush.', 'Check the channel for dents.'], view: doorNear([7.4, -1.934, -17.398], 4, 0.4), seeThrough: ['door_shell', 'door_glass'], was: { door_rear_guide: [7.3, -2.14, -17.45] } },
      { part: 'door_rear_guide', do: 'Spread a thin film of silicone grease inside the rear guide.', tools: ['smallBrush'], specs: [['Use', 'Silicone grease'], ['Don’t use', 'Petroleum grease']], stuck: ['Petroleum grease can make the plastic bushing swell and stick.'], view: doorNear([7.4, -1.934, -17.398], 4, 0.4), seeThrough: ['door_shell', 'door_glass'], was: { door_rear_guide: [7.3, -2.14, -17.45] } },
    ],
  },
  removeRearGuide: {
    name: 'Remove the rear glass guide', safety: ['doorEdges'],
    steps: [
      { part: 'door_rear_guide_nut_upper', do: 'Mark where the upper guide nut sits, then remove it.', tools: ['paintMarker', 'socket14?', 'ratchet'], specs: [['Location', 'Upper rear corner']], stuck: ['The hole is slotted. The mark saves you the adjustment later.'], view: doorNear([6.85, 0.123, -17.934], 2.8), motion: { kind: 'turn', deg: 360, lift: 0.5 }, removes: ['door_rear_guide_nut_upper'], was: { door_rear_guide_nut_upper: [6.85, 0.12, -17.9] } },
      { part: 'door_rear_guide_nut_lower', do: 'Mark where the lower guide nut sits, then remove it.', tools: ['paintMarker', 'socket14?', 'ratchet'], specs: [['Location', 'Lower edge of the door']], stuck: ['Hold the guide as the nut comes off.'], view: { from: [5.6, -6.54, -16.369], at: [7.5, -4.44, -16.969] }, motion: { kind: 'turn', deg: 360, lift: 0.5 }, removes: ['door_rear_guide_nut_lower'], was: { door_rear_guide_nut_lower: [7.5, -4.47, -16.93] } },
      { part: 'door_rear_guide', do: 'Slide the guide down off the bushing and take it out through the rear opening.', tools: [], stuck: ['Push the studs out of their holes first.', 'Turn the guide until it fits through the opening.'], view: doorNear([7.2, -1.934, -17.398], 4.4, 0.4), seeThrough: ['door_shell'], motion: { kind: 'pull', out: rearGuideOut }, removes: ['door_rear_guide'], was: { door_rear_guide: [7.3, -2.14, -17.45] } },
    ],
  },
  fitRearGuide: {
    name: 'Fit the rear glass guide', safety: ['doorEdges'],
    steps: [
      { part: 'door_rear_guide', do: 'Put the guide in through the rear opening and slide it up over the bushing.', tools: [], stuck: ['Look in through the upper opening. The bushing must sit inside the channel.'], view: doorNear([7.2, -1.934, -17.398], 4.4, 0.4), seeThrough: ['door_shell'], motion: { kind: 'fit', out: rearGuideOut }, fits: ['door_rear_guide'], was: { door_rear_guide: [7.3, -2.14, -17.45] } },
      { part: 'door_rear_guide_nut_upper', do: 'Fit the upper nut by hand.', tools: [], specs: [['Position', 'At your mark']], stuck: ['Leave it loose until the lower nut is on.'], view: doorNear([6.85, 0.123, -17.934], 2.8), motion: { kind: 'turn', deg: -360, lift: 0.5, fit: true }, fits: ['door_rear_guide_nut_upper'], was: { door_rear_guide_nut_upper: [6.85, 0.12, -17.9] } },
      { part: 'door_rear_guide_nut_lower', do: 'Fit the lower nut and tighten it.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)'], ['Position', 'At your mark']], stuck: ['Push the guide to its mark while you tighten.'], view: { from: [5.6, -6.54, -16.369], at: [7.5, -4.44, -16.969] }, motion: { kind: 'turn', deg: -360, lift: 0.5, fit: true }, fits: ['door_rear_guide_nut_lower'], was: { door_rear_guide_nut_lower: [7.5, -4.47, -16.93] } },
      { part: 'door_rear_guide_nut_upper', do: 'Tighten the upper nut.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)']], stuck: ['Slide the glass by hand first. It should move without catching.'], view: doorNear([6.85, 0.123, -17.934], 2.8), motion: { kind: 'turn', deg: -90 }, was: { door_rear_guide_nut_upper: [6.85, 0.12, -17.9] } },
    ],
  },
  replaceGuideBushing: {
    name: 'Replace the guide bushing', supplies: ['Silicone grease'], safety: ['glassDrop', 'doorEdges'],
    steps: [
      { part: 'door_glass_bushing_bolt', do: 'Remove the bolt of the guide bushing.', tools: ['torx30?', 'ratchet'], stuck: ['Hold the glass still with your other hand.', 'Reach it through the upper rear opening.'], view: doorNear([7.4, 0.173, -17.934], 2.6, 0.3), seeThrough: doorSkin, motion: { kind: 'pull', out: [[-0.35, 0, 0], [-1.4, -0.2, 0]] }, removes: ['door_glass_bushing_bolt'], was: { door_glass_bushing_bolt: [7.34, 0.15, -17.91] } },
      { part: 'door_glass_bushing', do: 'Take off the old bushing.', tools: [], stuck: ['Look for broken pieces at the bottom of the door and take them out.'], view: doorNear([7.4, 0.173, -17.934], 2.6, 0.3), seeThrough: doorSkin, motion: { kind: 'pull', out: [[-0.17, 0, 0], [-1.58, -0.3, 0]] }, removes: ['door_glass_bushing'], was: { door_glass_bushing: [7.31, 0.15, -17.91] } },
      { part: 'door_glass_bushing', do: 'Set the new bushing on the glass.', specs: [['Fits', 'Same way around as the old one']], stuck: ['Compare the new bushing with the old one first.'], view: doorNear([7.4, 0.173, -17.934], 2.6, 0.3), seeThrough: doorSkin, motion: { kind: 'fit', out: [[-0.17, 0, 0], [-1.58, -0.3, 0]] }, fits: ['door_glass_bushing'], was: { door_glass_bushing: [7.31, 0.15, -17.91] } },
      { part: 'door_glass_bushing_bolt', do: 'Fit the bolt and tighten it.', tools: ['torx30?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand', 'check']], stuck: ['Stop when it’s snug. The bolt goes through the glass.'], view: doorNear([7.4, 0.173, -17.934], 2.6, 0.3), seeThrough: doorSkin, motion: { kind: 'fit', out: [[-0.35, 0, 0], [-1.4, -0.2, 0]] }, fits: ['door_glass_bushing_bolt'], was: { door_glass_bushing_bolt: [7.34, 0.15, -17.91] } },
      { part: 'door_glass_bushing', do: 'Put a thin film of silicone grease on the bushing.', specs: [['Use', 'Silicone grease']], stuck: ['Petroleum grease can make the plastic swell.'], view: doorNear([7.4, 0.173, -17.934], 2.6, 0.3), seeThrough: doorSkin, was: { door_glass_bushing: [7.31, 0.15, -17.91] } },
    ],
  },
  greaseRail: {
    name: 'Clean and grease the rail', supplies: ['White lithium grease', 'Brake cleaner'], safety: ['windowPinch', 'doorEdges', 'spray'],
    steps: [
      { part: 'door_regulator_carrier', do: 'Lower the carrier plate all the way. Switch the ignition off.', specs: [['Ignition', 'On, then off']], stuck: ['Keep the glass wedged at the top.'], view: doorIn, seeThrough: doorSkin, pose: doorWindow(35, doorCarrier), was: { door_regulator_carrier: [7.37, -0.29, -14.84] } },
      { part: 'door_regulator', do: 'Wipe the old grease off the upper part of the rail and the pulley.', tools: ['rags'], specs: [['Use', 'Cloth with a little brake cleaner']], stuck: ['Hold the cloth in long pliers to reach the corners of the rail.', 'Keep brake cleaner off rubber, paint and plastic.'], view: doorNear([7.3, -0.768, -14.825], 3.4, 0.4), seeThrough: doorSkin, was: { door_regulator: [7.26, -2.28, -14.67] } },
      { part: 'door_regulator_carrier', do: 'Raise the carrier plate to just below the glass. Switch the ignition off.', specs: [['Ignition', 'On, then off']], stuck: ['Stop before it touches the glass.'], view: doorIn, seeThrough: doorSkin, pose: doorWindow(6, doorCarrier), was: { door_regulator_carrier: [7.37, -0.29, -14.84] } },
      { part: 'door_regulator', do: 'Wipe the lower part of the rail.', tools: ['rags'], specs: [['Use', 'Cloth with a little brake cleaner']], stuck: ['Reach it through the lower opening.', 'Look at the rail for dents and rust while you clean it.'], view: doorNear([7.3, -3.175, -14.289], 3.4, 0.4), seeThrough: doorSkin, was: { door_regulator: [7.26, -2.28, -14.67] } },
      { part: 'door_grease', do: 'Brush a thin layer of white lithium grease on the rail and the pulley.', tools: ['smallBrush', 'needlePliers'], specs: [['Use', 'White lithium grease']], stuck: ['Keep the grease off the glass and the rubber runs.'], view: doorIn, seeThrough: [...doorSkin, 'door_regulator', 'door_window_motor'], fits: ['door_grease'], was: { door_grease: [7.46, -2.14, -12.61] } },
      { part: 'door_regulator_cables', do: 'Wipe both cables and put a thin film of grease on them.', tools: ['rags'], specs: [['Cables', '2']], stuck: ['Wear gloves. Broken strands are sharp.', 'A cable with broken strands needs a new regulator.'], view: doorNear([7.3, -1.99, -13.11], 4.2, 0.4), seeThrough: doorSkin, was: { door_regulator_cables: [7.45, -2.14, -12.54] } },
      { part: 'door_regulator_carrier', do: 'Run the carrier plate down and up 5 times.', specs: [['Ignition', 'On']], stuck: ['Stop below the glass each time.'], view: doorIn, seeThrough: doorSkin, removes: ['door_grease'], was: { door_regulator_carrier: [7.37, -0.29, -14.84] } },
    ],
  },
  alignRail: {
    name: 'Align the rail and rear guide', safety: ['windowPinch', 'doorEdges'],
    steps: [
      { part: 'door_regulator_nuts', with: ['door_rear_guide_nuts'], do: 'Mark where the 4 regulator nuts and 2 rear guide nuts sit.', tools: ['paintMarker'], specs: [['Nuts', '6']], stuck: ['The marks let you go back if the window gets worse.'], view: doorIn, seeThrough: ['door_weatherstrip', 'door_shell', 'door_regulator'], was: { door_regulator_nuts: [7.1, -2.3, -14.7] } },
      { part: 'door_regulator_nuts_upper', with: ['door_rear_guide_nut_upper'], do: 'Loosen the 3 upper nuts half a turn.', tools: ['socket14?', 'ratchet'], specs: [['Nuts', '3']], stuck: ['Loosen them only until the rail can move.'], view: doorNear([6.9, 0.001, -16.219], 8), was: { door_regulator_nuts_upper: [6.85, -0.01, -15.1] } },
      { part: 'door_regulator_nuts_lower', with: ['door_rear_guide_nut_lower'], do: 'Loosen the 3 lower nuts half a turn.', tools: ['socket14?', 'ratchet'], specs: [['Nuts', '3']], stuck: ['They are on the lower edge of the door.'], view: { from: [2.6, -10.162, -15.054], at: [7.4, -4.562, -15.254] }, was: { door_regulator_nuts_lower: [7.3, -4.68, -13.98] } },
      { part: 'door_glass', do: 'Lower the window halfway. The rail and guide settle in line with the glass.', specs: [['Ignition', 'On']], stuck: ['Run it up and down a little around the middle.', 'Switch the ignition off before you go on.'], view: doorWide, seeThrough: doorSkin, pose: doorWindow(17), was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_regulator_nuts_lower', with: ['door_rear_guide_nut_lower'], do: 'Tighten the 3 lower nuts.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)']], stuck: ['Don’t push the rail sideways as you tighten.'], view: { from: [2.6, -10.162, -15.054], at: [7.4, -4.562, -15.254] }, was: { door_regulator_nuts_lower: [7.3, -4.68, -13.98] } },
      { part: 'door_regulator_nuts_upper', with: ['door_rear_guide_nut_upper'], do: 'Tighten the 3 upper nuts.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)']], stuck: ['Hold the rail still while you tighten.'], view: doorNear([6.9, 0.001, -16.219], 8), was: { door_regulator_nuts_upper: [6.85, -0.01, -15.1] } },
      { part: 'door_glass', do: 'Run the window down and up. Leave it at the top.', specs: [['Ignition', 'On']], stuck: ['If it still catches, loosen the nuts and move the rail a little toward the side that catches.'], view: doorWide, seeThrough: doorSkin, pose: doorWindow(0), was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  removeFrontGuide: {
    name: 'Remove the front glass guide', safety: ['doorEdges'],
    steps: [
      { part: 'door_front_guide_screw', do: 'Remove the screw at the top of the front guide.', tools: ['phillips'], stuck: ['Peel the corner of the weatherstrip aside to reach it.'], view: { from: [3.4, 3.964, -14.978], at: [5.98, 3.094, -13.378] }, seeThrough: ['door_weatherstrip'], motion: { kind: 'pull', out: [[0, 0.3, -0.3], [-0.6, 0.8, -1.0]] }, removes: ['door_front_guide_screw'], was: { door_front_guide_screw: [5.97, 3.09, -13.41] } },
      { part: 'door_front_guide_bolt', do: 'Remove the bolt at the bottom of the front guide.', tools: ['socket10?', 'ratchet'], specs: [['Location', 'Below the window motor']], stuck: ['The hole is slotted. Mark where the bolt sits.'], view: doorNear([6.9, -3, -12.306], 2.8), motion: { kind: 'turn', deg: 360, lift: 0.5 }, removes: ['door_front_guide_bolt'], was: { door_front_guide_bolt: [6.94, -3, -12.35] } },
      { part: 'door_front_guide', do: 'Pull the guide down and take it out through the opening in the door.', tools: [], stuck: ['Turn it as you go. It’s longer than the opening.', 'Keep the rubber run in the guide.'], view: doorWide, seeThrough: doorSkin, motion: { kind: 'pull', out: frontGuideOut }, removes: ['door_front_guide'], was: { door_front_guide: [6.92, -0.22, -13.09] } },
    ],
  },
  fitFrontGuide: {
    name: 'Fit the front glass guide', safety: ['doorEdges'],
    steps: [
      { part: 'door_front_guide', do: 'Put the guide in through the opening and push it up behind the quarter glass.', tools: [], stuck: ['The open side of the rubber run faces the rear.'], view: doorWide, seeThrough: doorSkin, motion: { kind: 'fit', out: frontGuideOut }, fits: ['door_front_guide'], was: { door_front_guide: [6.92, -0.22, -13.09] } },
      { part: 'door_front_guide_screw', do: 'Fit the screw at the top of the guide.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Put the corner of the weatherstrip back over it.'], view: { from: [3.4, 3.964, -14.978], at: [5.98, 3.094, -13.378] }, seeThrough: ['door_weatherstrip'], motion: { kind: 'fit', out: [[0, 0.3, -0.3], [-0.6, 0.8, -1.0]] }, fits: ['door_front_guide_screw'], was: { door_front_guide_screw: [5.97, 3.09, -13.41] } },
      { part: 'door_front_guide_bolt', do: 'Fit the bolt at the bottom of the guide and tighten it.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '79–112 in-lb (8.9–12.7 N·m)']], stuck: ['Set the bolt at your mark.'], view: doorNear([6.9, -3, -12.306], 2.8), motion: { kind: 'turn', deg: -360, lift: 0.5, fit: true }, fits: ['door_front_guide_bolt'], was: { door_front_guide_bolt: [6.94, -3, -12.35] } },
    ],
  },
  removeRegulator: {
    name: 'Remove the window regulator', safety: ['doorEdges'],
    steps: [
      { part: 'door_window_motor_connector', do: 'Unplug the window motor.', specs: [['Pins', '2']], stuck: ['Press the lock tab and pull on the connector, not on the wires.'], view: doorNear([7, -3.226, -10.323], 2.8), seeThrough: doorSkin, was: { door_window_motor_connector: [7.06, -3.22, -10.29] } },
      { part: 'door_motor_nuts', do: 'Remove the 3 motor nuts.', tools: ['socket10?', 'ratchet'], specs: [['Nuts', '3']], stuck: ['The motor stays in place until the regulator nuts are off. Don’t let it hang on its cables.'], view: doorNear([6.9, -2.324, -10.537], 3), motion: { kind: 'pull', out: pullIn() }, removes: ['door_motor_nuts'], was: { door_motor_nuts: [6.86, -2.28, -10.51] } },
      { part: 'door_regulator_nuts_upper', do: 'Mark where the 2 upper regulator nuts sit, then remove them.', tools: ['paintMarker', 'socket14?', 'ratchet'], specs: [['Nuts', '2']], stuck: ['The holes are slotted. The marks save you the adjustment later.'], view: doorNear([6.9, -0.015, -15.04], 3), motion: { kind: 'pull', out: pullIn() }, removes: ['door_regulator_nuts_upper'], was: { door_regulator_nuts_upper: [6.85, -0.01, -15.1] } },
      { part: 'door_regulator_nuts_lower', do: 'Hold the regulator, then mark and remove the 2 lower nuts.', tools: ['paintMarker', 'socket14?', 'ratchet'], specs: [['Nuts', '2'], ['Location', 'Lower edge of the door']], stuck: ['Reach into the door and hold the rail before the last nut comes off.'], view: doorLow, motion: { kind: 'pull', out: [[0, -0.35, 0], [-0.8, -1.4, 0]] }, removes: ['door_regulator_nuts_lower'], was: { door_regulator_nuts_lower: [7.3, -4.68, -13.98] } },
      { part: 'door_regulator', with: doorRegulator.slice(1), do: 'Take the regulator out through the lower opening, together with the motor.', tools: [], stuck: ['Bring the motor out first, then the lower end of the rail.', 'Don’t bend the cables sharply.'], view: { from: [-4.4, -0.193, -11.896], at: [5, -2.093, -12.896] }, seeThrough: doorSkin, pose: doorOut(doorRegulator), was: { door_regulator: [7.26, -2.28, -14.67] } },
    ],
  },
  splitMotor: {
    name: 'Take the motor off the regulator', safety: ['cableLoose'],
    steps: [
      { part: 'door_regulator_adjusters', do: 'Turn both adjusting bolts all the way in to slacken the cables.', tools: ['pliers'], stuck: ['Turn them a little at a time, one after the other.', 'Break the old threadlocker loose first.'], view: doorDrum, was: { door_regulator_adjusters: [7.35, -2.21, -11.19] } },
      { part: 'door_regulator_drum_cover', do: 'Release the drum cover and lift it off.', tools: ['flatSmall'], stuck: ['Hold the drum down with a thumb so the cable stays on it.', 'Don’t bend the tabs far. They break.'], view: doorDrum, motion: { kind: 'pull', out: [[-0.35, 0, 0], [-1.0, 0.5, 0]] }, removes: ['door_regulator_drum_cover'], was: { door_regulator_drum_cover: [7.4, -2.18, -10.74] } },
      { part: 'door_regulator_drum', do: 'Tape the cable to the drum, then lift the drum off the motor.', tools: ['tape'], specs: [['Cable', '3 turns and 2 turns']], stuck: ['Take a photo of the cable on the drum first.'], view: doorDrum, pose: doorOut(['door_regulator_drum'], [-0.5, 0, 0]), was: { door_regulator_drum: [7.36, -2.18, -10.6] } },
      { part: 'door_window_motor', do: 'Take the motor away.', tools: [], stuck: ['Turn the motor shaft by hand if the drum sticks on it.'], view: doorDrum, motion: { kind: 'pull', out: [[0.4, -0.2, 0], [0.4, -2.0, 0]] }, removes: ['door_window_motor'], was: { door_window_motor: [7.15, -2.18, -10.51] } },
    ],
  },
  swapRegulator: {
    name: 'Change the regulator', safety: [],
    steps: [
      { part: 'door_regulator', with: ['door_regulator_carrier', 'door_regulator_cables', 'door_regulator_adjusters', 'door_regulator_drum'], do: 'Lay the new regulator beside the old one and compare them.', specs: [['Studs', '4'], ['Cables', '2']], stuck: ['Return it if the studs or the carrier plate differ.', 'If the new one came with a motor, go straight to fitting it in the door.'], view: doorBench, was: { door_regulator: [7.26, -2.28, -14.67] } },
      { part: 'door_regulator_drum', do: 'Check that the cable sits in the grooves of the new drum.', specs: [['Upper part of the drum', '3 turns'], ['Lower part of the drum', '2 turns']], stuck: ['2 turns above and 3 below is right too.'], view: doorDrum, was: { door_regulator_drum: [7.36, -2.18, -10.6] } },
    ],
  },
  joinMotor: {
    name: 'Fit the motor to the regulator', supplies: ['White lithium grease', 'Threadlocker, medium strength'], safety: ['cableLoose'],
    steps: [
      { part: 'door_window_motor', do: 'Set the motor behind the drum.', specs: [['Motor', 'Same side of the car']], stuck: ['The left and right motors are different. Check the part number.'], view: doorDrum, motion: { kind: 'fit', out: [[0.4, -0.2, 0], [0.4, -2.0, 0]] }, fits: ['door_window_motor'], was: { door_window_motor: [7.15, -2.18, -10.51] } },
      { part: 'door_window_motor', do: 'Wipe out the drum housing and put a little grease on the shaft and around the housing.', specs: [['Use', 'White lithium grease']], stuck: ['Old, hard grease slows the drum. Take all of it out.'], view: doorDrum, was: { door_window_motor: [7.15, -2.18, -10.51] } },
      { part: 'door_regulator_drum', do: 'Slide the drum onto the motor shaft and take off the tape.', specs: [['Cable', 'In its grooves']], stuck: ['Check that no cable is caught between the drum and the housing.'], view: doorDrum, pose: doorOut(['door_regulator_drum']), was: { door_regulator_drum: [7.36, -2.18, -10.6] } },
      { part: 'door_regulator_drum_cover', do: 'Fit the drum cover.', specs: [['Cable ends', 'Seated in the adjusting bolts']], stuck: ['All tabs must click in.', 'Turn both adjusting bolts all the way in first.'], view: doorDrum, motion: { kind: 'fit', out: [[-0.35, 0, 0], [-1.0, 0.5, 0]] }, fits: ['door_regulator_drum_cover'], was: { door_regulator_drum_cover: [7.4, -2.18, -10.74] } },
      { part: 'door_regulator_adjusters', do: 'Pull each cable by hand and turn its adjusting bolt out until the slack is gone.', tools: ['pliers', 'ruler'], specs: [['Gap A', '0.02–0.30 in (0.5–7.5 mm)'], ['Coil springs', 'Not bent']], stuck: ['Gap A is between the adjusting bolt and the end of the cable sleeve.', 'Stop as soon as the slack is gone.'], view: doorDrum, was: { door_regulator_adjusters: [7.35, -2.21, -11.19] } },
      { part: 'door_regulator_adjusters', do: 'Lock both adjusting bolts with threadlocker.', specs: [['Use', 'Threadlocker, medium strength']], stuck: ['Keep it off the cables.'], view: doorDrum, was: { door_regulator_adjusters: [7.35, -2.21, -11.19] } },
      { part: 'door_regulator', do: 'Grease the rail, the pulley and the cable ends.', specs: [['Use', 'White lithium grease']], stuck: ['The cable ends sit in the carrier plate.'], view: doorBench, was: { door_regulator: [7.26, -2.28, -14.67] } },
    ],
  },
  fitRegulator: {
    name: 'Fit the window regulator', safety: ['doorEdges'],
    steps: [
      { part: 'door_regulator', with: doorRegulator.slice(1), do: 'Put the regulator into the door through the lower opening and push its studs into their holes.', specs: [['Studs', '4 on the rail, 3 on the motor']], stuck: ['Put the rail in first, upper end up. Then the motor.', 'Check that the cables aren’t twisted.'], view: { from: [-4.4, -0.193, -11.896], at: [5, -2.093, -12.896] }, seeThrough: doorSkin, pose: doorOut(doorRegulator, [0, 0, 0], true), was: { door_regulator: [7.26, -2.28, -14.67] } },
      { part: 'door_regulator_nuts_upper', do: 'Fit the 2 upper nuts by hand.', tools: [], specs: [['Position', 'At your marks']], stuck: ['Start every nut before you tighten any.'], view: doorNear([6.9, -0.015, -15.04], 3), motion: { kind: 'fit', out: pullIn() }, fits: ['door_regulator_nuts_upper'], was: { door_regulator_nuts_upper: [6.85, -0.01, -15.1] } },
      { part: 'door_regulator_nuts_lower', do: 'Fit the 2 lower nuts by hand.', tools: [], specs: [['Position', 'At your marks']], stuck: ['Reach into the door and push the studs down through the holes.'], view: doorLow, motion: { kind: 'fit', out: [[0, -0.35, 0], [-0.8, -1.4, 0]] }, fits: ['door_regulator_nuts_lower'], was: { door_regulator_nuts_lower: [7.3, -4.68, -13.98] } },
      { part: 'door_motor_nuts', do: 'Fit and tighten the 3 motor nuts.', tools: ['socket10?', 'torqueIn'], specs: [['Torque', '79–112 in-lb (8.9–12.7 N·m)']], stuck: ['Hold the motor against the door until the first nut is on.'], view: doorNear([6.9, -2.324, -10.537], 3), motion: { kind: 'fit', out: pullIn() }, fits: ['door_motor_nuts'], was: { door_motor_nuts: [6.86, -2.28, -10.51] } },
      { part: 'door_regulator_nuts', do: 'Tighten the 4 regulator nuts.', tools: ['socket14?', 'torqueFt'], specs: [['Torque', '14–18 ft-lb (19–25 N·m)']], stuck: ['Keep the nuts at your marks as you tighten.'], view: doorIn, seeThrough: ['door_weatherstrip', 'door_shell', 'door_regulator'], was: { door_regulator_nuts: [7.1, -2.3, -14.7] } },
      { part: 'door_window_motor_connector', do: 'Plug in the window motor.', specs: [['Pins', '2']], stuck: ['The connector clicks when it is in all the way.'], view: doorNear([7, -3.226, -10.323], 2.8), seeThrough: doorSkin, was: { door_window_motor_connector: [7.06, -3.22, -10.29] } },
    ],
  },
  adjustGlass: {
    name: 'Check the position of the glass', safety: ['windowPinch'],
    steps: [
      { part: 'door_glass', do: 'With the roof up, shut the door and raise the window. Check that the glass meets the weatherstrip all around.', tools: ['ruler'], specs: [['Top front corner', 'Level with the quarter glass weatherstrip, 0–0.04 in (0–1 mm)']], stuck: ['Go through the next 3 steps only if the glass doesn’t seal or sits crooked.'], view: doorOutside, was: { door_glass: [6.71, 1.45, -16.01] } },
      { part: 'door_glass_stoppers', do: 'Too high or too low: move both glass stoppers.', tools: ['ruler', 'socket10?', 'torqueIn'], manual: [3076, 4098], specs: [['Glass to retainer, top', '0.26–0.50 in (6.6–12.6 mm)'], ['Torque', '79–112 in-lb (8.9–12.7 N·m)']], stuck: ['Loosen the 2 stopper bolts, move the stoppers, then tighten the bolts.', 'The retainer is the metal strip that holds the roof weatherstrip. Pull the weatherstrip out of it to measure.'], view: doorNear([6.9, -0.161, -15.361], 8), seeThrough: doorSkin, was: { door_glass_stoppers: [7.19, -0.17, -15.39] } },
      { part: 'door_regulator_nuts_upper', with: ['door_rear_guide_nut_upper'], do: 'Too far forward or back: move the upper ends of the rail and rear guide.', tools: ['ruler', 'socket14?', 'torqueFt'], specs: [['Glass to retainer, rear edge', '0.37–0.60 in (9.5–15.1 mm)'], ['Torque', '14–18 ft-lb (19–25 N·m)']], stuck: ['Loosen the 3 upper nuts, move both parts by the same amount, then tighten the nuts.'], view: doorNear([6.9, 0.001, -16.219], 8), was: { door_regulator_nuts_upper: [6.85, -0.01, -15.1] } },
      { part: 'door_regulator_nuts_lower', with: ['door_rear_guide_nut_lower'], do: 'Tilted in or out: move the lower ends of the rail and rear guide.', tools: ['ruler', 'socket14?', 'torqueFt'], specs: [['Glass to retainer, front of top', '0.26–0.50 in (6.6–12.6 mm)'], ['Glass to retainer, rear of top', '0.19–0.43 in (4.8–10.8 mm)'], ['Torque', '14–18 ft-lb (19–25 N·m)']], stuck: ['Loosen the 3 lower nuts, move both parts, then tighten the nuts.', 'Moving the lower ends outward tips the top of the glass inward.'], view: { from: [2.6, -10.162, -15.054], at: [7.4, -4.562, -15.254] }, was: { door_regulator_nuts_lower: [7.3, -4.68, -13.98] } },
      { part: 'door_glass', do: 'Run the window down and up with the door shut.', specs: [['Movement', 'Smooth, without stops']], stuck: ['Put the roof weatherstrip back in its retainer first if you pulled it out.'], view: doorOutside, was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  testWindow: {
    name: 'Test the window', safety: ['windowPinch', 'fumes'],
    steps: [
      { part: 'door_glass', do: 'Start the engine and run the window down and up 3 times.', specs: [['Compare with', 'The other window']], stuck: ['Run the engine outdoors only.', 'The movement should be even from top to bottom.'], view: doorOutside, pose: doorWindow(0), was: { door_glass: [6.71, 1.45, -16.01] } },
    ],
  },
  liftWindowSwitch: {
    name: 'Lift out the window switch', safety: ['ignitionOff'],
    steps: [
      { area: 'cabin', do: 'Switch the ignition off.', stuck: ['The switch terminals carry power with the ignition on.'], view: switchView },
      { part: 'door_window_switch', with: ['door_window_switch_connector'], do: 'Pry the window switch up out of the console. Leave it plugged in.', tools: ['flatSmall', 'tape'], specs: [['Location', 'Console, behind the shift lever']], stuck: ['Put tape on the blade so that it doesn’t scratch.', 'Pull the parking brake up and shift into a gear that gives you room.', 'Pry at the edge, a little on each side.'], view: switchView, pose: switchUp(-25), was: { door_window_switch: [0, -2.53, -13.9] } },
    ],
  },
  seatWindowSwitch: {
    name: 'Seat the window switch', safety: ['ignitionOff'],
    steps: [
      { part: 'door_window_switch', with: ['door_window_switch_connector'], do: 'Switch the ignition off and press the switch into the console until it clicks.', tools: [], stuck: ['Push the slack of the wires down first.'], view: switchView, pose: switchUp(0), was: { door_window_switch: [0, -2.53, -13.9] } },
    ],
  },
  removeWindowSwitch: {
    name: 'Remove the window switch', safety: ['ignitionOff'],
    steps: [
      { part: 'door_window_switch', with: ['door_window_switch_connector'], do: 'Switch the ignition off. Pry the window switch up out of the console.', tools: ['flatSmall', 'tape'], specs: [['Location', 'Console, behind the shift lever']], stuck: ['Put tape on the blade so that it doesn’t scratch.', 'Pry at the edge, a little on each side.'], view: switchView, pose: switchUp(-25), was: { door_window_switch: [0, -2.53, -13.9] } },
      { part: 'door_window_switch', do: 'Press the lock tab and unplug the switch.', tools: [], specs: [['Terminals', '6']], stuck: ['Pull on the connector, not on the wires.'], view: switchView, motion: { kind: 'pull', out: [[0, 0.4, 0], [0.4, 1.4, -0.4]] }, removes: ['door_window_switch'], was: { door_window_switch: [0, -2.53, -13.9] } },
    ],
  },
  fitWindowSwitch: {
    name: 'Fit the window switch', safety: ['ignitionOff'],
    steps: [
      { part: 'door_window_switch', do: 'Plug in the window switch.', tools: [], specs: [['Terminals', '6'], ['Ignition', 'Off']], stuck: ['The connector clicks when it is in all the way.'], view: switchView, motion: { kind: 'fit', out: [[0, 0.4, 0], [0.4, 1.4, -0.4]] }, fits: ['door_window_switch'], was: { door_window_switch: [0, -2.53, -13.9] } },
      { part: 'door_window_switch', with: ['door_window_switch_connector'], do: 'Press the switch into the console until it clicks.', tools: [], stuck: ['Push the slack of the wires down first.', 'Try both windows.'], view: switchView, pose: switchUp(0), was: { door_window_switch: [0, -2.53, -13.9] } },
    ],
  },
  replaceWindowSwitch: {
    name: 'Replace the window switch', safety: ['ignitionOff'],
    steps: [
      { part: 'door_window_switch', do: 'Switch the ignition off and unplug the old switch.', specs: [['Terminals', '6']], stuck: ['Press the lock tab and pull on the connector, not on the wires.'], view: switchView, motion: { kind: 'pull', out: [[0, 0.4, 0], [0.4, 1.4, -0.4]] }, removes: ['door_window_switch'], was: { door_window_switch: [0, -2.53, -13.9] } },
      { part: 'door_window_switch_connector', do: 'Look at the connector for burned or loose terminals.', specs: [['Terminals', 'Clean and tight']], stuck: ['Brown or melted plastic means a bad contact. The connector needs repair before you plug in the new switch.'], view: switchView, was: { door_window_switch_connector: [0, -2.95, -13.98] } },
      { part: 'door_window_switch', do: 'Plug in the new switch.', specs: [['Part number', 'NC72-66-350-02'], ['Don’t use', 'A switch from a 1999 or 2000 car']], stuck: ['The 1999–2000 switch is wired differently and can burn out a motor.'], view: switchView, motion: { kind: 'fit', out: [[0, 0.4, 0], [0.4, 1.4, -0.4]] }, fits: ['door_window_switch'], was: { door_window_switch: [0, -2.53, -13.9] } },
    ],
  },
  cleanWindowSupply: {
    name: 'Clean the switch supply', supplies: ['Electrical contact cleaner'], safety: ['ignitionOff', 'spray'],
    steps: [
      { area: 'cabin', do: 'Switch the ignition off and pull the power window fuse.', tools: ['fusePuller'], specs: [['Fuse', 'P.WIND, 30 A'], ['Location', 'Fuse box in the cabin']], stuck: ['The label inside the cover shows its place.'], view: switchView },
      { area: 'cabin', do: 'Look at the fuse and its contacts. Clean them, or fit a new fuse if the old one is brown or loose.', specs: [['Fuse', '30 A only']], stuck: ['Never fit a stronger fuse.'], view: switchView },
      { part: 'door_window_switch_connector', do: 'Unplug the window switch, spray contact cleaner on the terminals and plug it in again.', tools: ['smallBrush'], specs: [['Power', 'Brown wire'], ['Ground', 'Black wire']], stuck: ['Wait until the cleaner is dry before you switch the ignition on.'], view: switchView, seeThrough: ['door_window_switch'], was: { door_window_switch_connector: [0, -2.95, -13.98] } },
      { part: 'door_window_switch_connector', do: 'Switch the ignition on. Hold the window switch up and measure from the black wire to bare metal on the body.', tools: ['multimeter'], specs: [['Voltage', '0.1 V or less', 'check']], stuck: ['A higher value means a bad ground. Follow the black wire to its ground bolt and clean it.', 'If the ground is good, the loss is in the brown wire. Have it repaired.'], view: switchView, seeThrough: ['door_window_switch'], was: { door_window_switch_connector: [0, -2.95, -13.98] } },
    ],
  },
  repairMotorWiring: {
    name: 'Repair the door wiring', supplies: ['Electrical contact cleaner', 'Automotive wire', 'Heat-shrink crimp connectors'], safety: ['ignitionOff', 'doorEdges'],
    steps: [
      { part: 'door_window_motor_connector', do: 'Switch the ignition off, unplug the motor and clean its terminals.', tools: ['smallBrush'], specs: [['Pins', '2']], stuck: ['Green or black terminals cause a voltage loss.'], view: doorNear([7, -3.226, -10.323], 2.8), seeThrough: doorSkin, was: { door_window_motor_connector: [7.06, -3.22, -10.29] } },
      { part: 'door_grommet', do: 'Open the door wide and bend the wiring boot. Feel for broken wires inside it.', specs: [['Location', 'Between the pillar and the door']], stuck: ['Slide the boot off the door to look at the wires.', 'Wires break inside their insulation. Pull each one gently. A broken one stretches.'], view: { from: [2.6, 0.543, -12.764], at: [7.7, -1.657, -7.964] }, seeThrough: ['door_shell'], was: { door_grommet: [7.74, -1.64, -7.96] } },
      { part: 'door_harness', do: 'Measure both motor wires from the window switch to the motor connector.', tools: ['multimeter'], specs: [['Resistance', '1 Ω or less', 'check'], ['Both connectors', 'Unplugged']], stuck: ['Move the door while you measure. The reading must not jump.'], view: doorNear([7.2, -2.243, -9.435], 3.4), seeThrough: doorSkin, was: { door_harness: [7.3, -2.16, -9.31] } },
      { part: 'door_harness', do: 'If a wire is broken, cut out the damaged piece and crimp in new wire. Plug in the motor and the switch.', tools: ['crimper'], specs: [['Wire', 'Same thickness as the old one'], ['Connectors', 'Heat-shrink crimp']], stuck: ['Put the splice inside the door or the car, not in the boot, where it bends.', 'If both wires measure good, leave them as they are. The dirty connector was the cause.'], view: doorNear([7.2, -2.243, -9.435], 3.4), seeThrough: doorSkin, was: { door_harness: [7.3, -2.16, -9.31] } },
    ],
  },
  checkBattery: {
    name: 'Check the battery and charging', safety: ['fumes'],
    steps: [
      { do: 'With the engine off for an hour, measure the voltage at the battery.', tools: ['multimeter'], specs: [['Location', 'Battery, in the trunk'], ['Fully charged', '12.6 V'], ['Too low', 'Under 12.4 V']], stuck: ['Set the multimeter to DC volts, 20 V range.'], view: doorOutside },
      { do: 'Clean and tighten both battery terminals.', tools: ['wrench10?', 'terminalBrush'], specs: [['Torque', 'No value given. Snug, by hand'], ['First off, last on', 'Negative terminal']], stuck: ['You shouldn’t be able to turn the clamps by hand.'], view: doorOutside },
      { do: 'Start the engine and measure the voltage at the battery.', tools: ['multimeter'], specs: [['Engine running', '13.5–14.8 V', 'check']], stuck: ['A lower value means the alternator isn’t charging the battery well.'], view: doorOutside },
      { do: 'Charge the battery. Have it tested if it was low.', tools: ['charger'], stuck: ['Most parts stores test a battery for free.', 'Replace the battery if it fails the test.'], view: doorOutside },
    ],
  },
};
