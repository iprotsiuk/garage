// Outside bulbs: owner's manual, "Light bulbs". Inside ones: guides for this generation. See car-src/toyota-prius-2014/README.md, "Where the values come from"
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] }), turn = deg => ({ kind: 'turn', deg });
const hold = (id, ...move) => ({ parts: [id], move });
const clean = ['lintCloth'], grip = 'The base is hard to see. Feel for it behind the headlight.', seated = 'If it won’t turn, pull it out and line its tabs up with the notches again.';
const low = { from: [4.5, 10.8, 1.2], at: [6.7, 7.3, 4.8] }, high = { from: [3.6, 10.8, 2.2], at: [5.55, 7.1, 5.7] }, parking = { from: [4.4, 11, 2.2], at: [6.05, 7.7, 5.2] }, marker = { from: [4.6, 11.2, 1.6], at: [7.2, 7.75, 3.95] };
const lowOut = [[-.045, -.01, -.18], [-.5, 1.9, -.7]], highOut = [[-.22, -.04, -.87], [-.6, 1.2, -2]], lampFaint = ['headlights', 'baySidePanels'], markerFaint = [...lampFaint, 'fuseBox', 'fuseBoxCover', 'bayBody', 'coolantTank'];
const well = { from: [15.5, 6.4, 7.5], at: [7.3, 4, 1.6] }, liner = { from: [13, 3, 2.4], at: [7.2, 4.3, 5.4] }, corner = { from: [14, 1.8, 8.5], at: [7.2, 3.3, 4.2] }, below = { from: [11.5, -3.2, 8.5], at: [6.9, 1.8, 4.6] }, linerFaint = ['body', 'frontBumper', 'wheelLiners', 'linerClips', 'linerPinClips', 'frontMudStrips', 'frontMarkers'];
const wheel = deg => ({ parts: ['frontTires', 'frontWheels'], pivot: [7.62, 3.07, 0], axis: [0, 1, 0], deg });
const console0 = { from: [.5, 10.9, -12.6], at: [.52, 13.6, -10.6] }, dome = { from: [0, 11.6, -20.4], at: [0, 14.3, -18.4] }, visor = { from: [2.6, 10.6, -13.6], at: [2.95, 13.3, -10.3] }, vanity = { from: [2.7, 11.9, -12.3], at: [2.95, 13.7, -10.4] }, sill = { from: [3.6, 5.2, -11], at: [7.3, 3.6, -10.1] };
const tail = { from: [2.4, 11.8, -28.6], at: [6.2, 8.8, -32.3] }, tailFaint = ['cargoSides'], coverOut = [[-.01, .01, .05], [-1, .6, 1.8]];
const gate = { from: [1.2, 12.4, -30], at: [0, 17.9, -34.3] }, cargo = { from: [1.6, 12.4, -30.4], at: [6.2, 10.2, -28.7] };
const mirrorDown = deg => ({ parts: ['sunVisors', 'vanityMirrors'], pivot: [3, 13.35, -9.78], axis: [1, 0, 0], deg });

export default {
  swapLowBeam: { name: 'Replace the low beam bulb', safety: ['bulbHeat', 'bulbGlass', 'highVoltage'], supplies: ['H11 bulb, 55 W'], steps: [
    { part: 'lowBeamBulbs', do: 'Reach behind the outer part of the headlight, to the bulb in the round rubber boot. Turn its base counterclockwise until it stops.', tools: ['flashlight'], stuck: [grip, 'On the passenger’s side there is little room beside the coolant tank.'], view: low, seeThrough: lampFaint, motion: turn(60), was: { lowBeamBulbs: [6.52, 7.24, 3.89] } },
    { part: 'lowBeamBulbs', do: 'Pull the bulb straight out. Press the tab on its connector and unplug it.', tools: [], view: low, seeThrough: lampFaint, motion: pull(...lowOut), removes: ['lowBeamBulbs'], was: { lowBeamBulbs: [6.52, 7.24, 3.89] } },
    { part: 'lowBeamBulbs', do: 'Hold the new bulb by its base, line its tabs up with the notches, and push it straight in.', tools: clean, specs: [['Bulb', 'H11'], ['Power', '55 W']], view: low, seeThrough: lampFaint, motion: fit(...lowOut), fits: ['lowBeamBulbs'], was: { lowBeamBulbs: [6.52, 7.24, 3.89] } },
    { part: 'lowBeamBulbs', do: 'Turn the base clockwise until it stops. Push the connector on until it clicks.', tools: [], stuck: [seated], view: low, seeThrough: lampFaint, motion: turn(-60), was: { lowBeamBulbs: [6.52, 7.24, 3.89] } },
  ] },
  swapHighBeam: { name: 'Replace the high beam bulb', safety: ['bulbHeat', 'bulbGlass', 'highVoltage'], supplies: ['9005 (HB3) bulb, 60 W'], steps: [
    { part: 'highBeamBulbs', do: 'Reach behind the inner part of the headlight, to the bulb in the round rubber boot. Turn its base counterclockwise until it stops.', tools: ['flashlight'], stuck: ['The ring around it is marked OFF and ON. Turn toward OFF, and leave its two small screws alone.'], view: high, seeThrough: lampFaint, motion: turn(60), was: { highBeamBulbs: [5.49, 7.05, 5.49] } },
    { part: 'highBeamBulbs', do: 'Pull the bulb straight out. Press the tab on its connector and unplug it.', tools: [], view: high, seeThrough: lampFaint, motion: pull(...highOut), removes: ['highBeamBulbs'], was: { highBeamBulbs: [5.49, 7.05, 5.49] } },
    { part: 'highBeamBulbs', do: 'Hold the new bulb by its base, line its tabs up with the notches, and push it straight in.', tools: clean, specs: [['Bulb', '9005 (HB3)'], ['Power', '60 W']], view: high, seeThrough: lampFaint, motion: fit(...highOut), fits: ['highBeamBulbs'], was: { highBeamBulbs: [5.49, 7.05, 5.49] } },
    { part: 'highBeamBulbs', do: 'Turn the base clockwise until it stops. Push the connector on until it clicks.', tools: [], stuck: [seated], view: high, seeThrough: lampFaint, motion: turn(-60), was: { highBeamBulbs: [5.49, 7.05, 5.49] } },
  ] },
  swapParkingBulb: { name: 'Replace the parking light bulb', safety: ['bulbHeat', 'highVoltage'], supplies: ['W5W bulb, sold as 168 or 194'], steps: [
    { part: 'parkingBulbs', do: 'Find the small socket above the high beam, between the two rubber boots. It points up. Turn it counterclockwise until it stops.', tools: ['flashlight'], view: parking, seeThrough: lampFaint, motion: turn(60), was: { parkingBulbs: [6.02, 7.75, 4.7] } },
    { part: 'parkingBulbs', do: 'Pull the socket down and out of the headlight. Its wire stays on.', tools: [], view: parking, seeThrough: lampFaint, pose: hold('parkingBulbs', -.3, -.35, -.75), was: { parkingBulbs: [6.02, 7.75, 4.7] } },
    { part: 'parkingBulbs', do: 'Pull the old bulb straight out of the socket, and push the new one straight in.', tools: clean, specs: [['Bulb', 'W5W'], ['Power', '5 W'], ['Number in US stores', '168 or 194', 'check']], view: parking, seeThrough: lampFaint, was: { parkingBulbs: [6.02, 7.75, 4.7] } },
    { part: 'parkingBulbs', do: 'Put the socket back into the headlight from below.', tools: [], view: parking, seeThrough: lampFaint, pose: hold('parkingBulbs', 0, 0, 0), was: { parkingBulbs: [6.02, 7.75, 4.7] } },
    { part: 'parkingBulbs', do: 'Turn the socket clockwise until it stops.', tools: [], stuck: [seated], view: parking, seeThrough: lampFaint, motion: turn(-60), was: { parkingBulbs: [6.02, 7.75, 4.7] } },
  ] },
  swapSideMarker: { name: 'Replace the side marker bulb', safety: ['bulbHeat', 'highVoltage'], supplies: ['W5W bulb, sold as 168 or 194'], steps: [
    { part: 'sideMarkerBulbs', do: 'Reach past the low beam to the outer end of the headlight. The small socket sits beside the low beam’s rubber boot. Turn it counterclockwise until it stops.', tools: ['flashlight'], stuck: ['There is little room for a hand here. Work by feel.'], view: marker, seeThrough: markerFaint, motion: turn(60), was: { sideMarkerBulbs: [7.23, 7.47, 3.53] } },
    { part: 'sideMarkerBulbs', do: 'Pull the socket straight out of the headlight. Its wire stays on.', tools: [], view: marker, seeThrough: markerFaint, pose: hold('sideMarkerBulbs', -.15, .25, -.5), was: { sideMarkerBulbs: [7.23, 7.47, 3.53] } },
    { part: 'sideMarkerBulbs', do: 'Pull the old bulb straight out of the socket, and push the new one straight in.', tools: clean, specs: [['Bulb', 'W5W'], ['Power', '5 W'], ['Number in US stores', '168 or 194', 'check']], view: marker, seeThrough: markerFaint, was: { sideMarkerBulbs: [7.23, 7.47, 3.53] } },
    { part: 'sideMarkerBulbs', do: 'Put the socket back into the headlight.', tools: [], view: marker, seeThrough: markerFaint, pose: hold('sideMarkerBulbs', 0, 0, 0), was: { sideMarkerBulbs: [7.23, 7.47, 3.53] } },
    { part: 'sideMarkerBulbs', do: 'Turn the socket clockwise until it stops.', tools: [], stuck: [seated], view: marker, seeThrough: markerFaint, motion: turn(-60), was: { sideMarkerBulbs: [7.23, 7.47, 3.53] } },
  ] },
  tryFrontLights: { name: 'Test the lights', steps: [
    { part: 'headlights', do: 'Turn the car on and switch on the light you worked on. Compare both sides.', tools: [], stuck: ['If the new bulb stays dark, check its connector or socket, then its fuse.'], area: 'car', side: 'both', view: { from: [9, 9.5, 23], at: [0, 6.6, 5] }, was: { headlights: [0, 7.08, 4.47] } },
  ] },
  openFenderLiner: { name: 'Get to the back of the light', safety: ['bulbHeat'], steps: [
    { part: 'frontTires', with: ['frontWheels'], do: 'Turn the steering wheel all the way toward the other side. Put the car in P, set the parking brake, and turn it off.', tools: [], view: well, pose: wheel(-32), was: { frontTires: [0, 3.08, 0] } },
    { part: 'linerCornerScrews', do: 'Take the screw out of the front of the fender liner, under the corner of the front bumper.', tools: ['socket10?', 'ratchet', 'flashlight'], specs: [['Quantity', '1']], view: below, seeThrough: ['frontBumper', 'frontTires', 'frontWheels'], motion: pull([0, -.3, 0], [0, -1.2, 0]), removes: ['linerCornerScrews'], was: { linerCornerScrews: [0, 1.74, 5.66] } },
    { part: 'linerCornerClips', do: 'Take out the clip at the lower edge of the bumper, just in front of the tire.', tools: ['trimTool'], specs: [['Quantity', '1', 'check']], stuck: ['Pry the center pin of the clip out first.'], view: below, seeThrough: ['frontBumper', 'frontTires', 'frontWheels'], motion: pull([0, -.3, 0], [0, -1.2, 0]), removes: ['linerCornerClips'], was: { linerCornerClips: [0, 1.77, 3.89] } },
    { part: 'wheelLiners', do: 'Pull the front of the liner down, far enough to get a hand in behind the light.', tools: [], stuck: ['If it is too tight, look for more fasteners along its edge.'], view: corner, seeThrough: ['frontBumper', 'frontTires', 'frontWheels'], was: { wheelLiners: [0, 4.2, 1.14] } },
  ] },
  swapFrontTurn: { name: 'Replace the turn signal bulb', safety: ['bulbHeat'], supplies: ['WY21W bulb, amber, sold as 7440A'], steps: [
    { part: 'frontTurnBulbs', do: 'Turn the socket behind the light counterclockwise until it stops.', tools: ['flashlight'], view: liner, seeThrough: linerFaint, motion: turn(60), was: { frontTurnBulbs: [7.24, 4.78, 5.91] } },
    { part: 'frontTurnBulbs', do: 'Pull the socket out of the light. Its wire stays on.', tools: [], view: liner, seeThrough: linerFaint, pose: hold('frontTurnBulbs', -.2, -.5, -1.6), was: { frontTurnBulbs: [7.24, 4.78, 5.91] } },
    { part: 'frontTurnBulbs', do: 'Pull the old bulb straight out of the socket, and push the new amber one straight in.', tools: clean, specs: [['Bulb', 'WY21W, amber'], ['Power', '21 W'], ['Number in US stores', '7440A', 'check']], view: liner, seeThrough: linerFaint, was: { frontTurnBulbs: [7.24, 4.78, 5.91] } },
    { part: 'frontTurnBulbs', do: 'Put the socket back into the light.', tools: [], view: liner, seeThrough: linerFaint, pose: hold('frontTurnBulbs', 0, 0, 0), was: { frontTurnBulbs: [7.24, 4.78, 5.91] } },
    { part: 'frontTurnBulbs', do: 'Turn the socket clockwise until it stops.', tools: [], stuck: [seated], view: liner, seeThrough: linerFaint, motion: turn(-60), was: { frontTurnBulbs: [7.24, 4.78, 5.91] } },
    { part: 'frontMarkers', do: 'Turn the car on and test the turn signal before you close the liner. Turn the car off again.', tools: [], stuck: ['If the new bulb stays dark, check that it sits all the way in the socket.'], view: { from: [13, 6.5, 15], at: [7.3, 4.3, 6.2] }, was: { frontMarkers: [0, 4.16, 6.12] } },
  ] },
  closeFenderLiner: { name: 'Close the fender liner', steps: [
    { part: 'wheelLiners', do: 'Push the front of the liner back into place, so that its holes line up with those of the bumper.', tools: [], view: corner, seeThrough: ['frontBumper', 'frontTires', 'frontWheels'], was: { wheelLiners: [0, 4.2, 1.14] } },
    { part: 'linerCornerClips', do: 'Push the clip in, then its center pin.', tools: [], view: below, seeThrough: ['frontBumper', 'frontTires', 'frontWheels'], motion: fit([0, -.3, 0], [0, -1.2, 0]), fits: ['linerCornerClips'], was: { linerCornerClips: [0, 1.77, 3.89] } },
    { part: 'linerCornerScrews', do: 'Put the screw in.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], view: below, seeThrough: ['frontBumper', 'frontTires', 'frontWheels'], motion: fit([0, -.3, 0], [0, -1.2, 0]), fits: ['linerCornerScrews'], was: { linerCornerScrews: [0, 1.74, 5.66] } },
    { part: 'frontTires', with: ['frontWheels'], do: 'Turn the steering wheel straight again. Listen for the tire rubbing on the liner.', tools: [], view: well, pose: wheel(0), was: { frontTires: [0, 3.08, 0] } },
  ] },
  openTaillightCover: { name: 'Open the cover behind the taillight', safety: ['bulbHeat'], steps: [
    { part: 'taillightCovers', do: 'Press the latch at the top of the cover in the side trim down, and take the cover off.', tools: [], view: tail, motion: pull(...coverOut), removes: ['taillightCovers'], was: { taillightCovers: [6.25, 8.82, -32.24] } },
  ] },
  swapRearTurn: { name: 'Replace the turn signal bulb', supplies: ['WY21W bulb, amber, sold as 7440A'], steps: [
    { part: 'rearTurnBulbs', do: 'Reach in to the upper socket. Turn it counterclockwise until it stops.', tools: ['flashlight'], view: tail, seeThrough: tailFaint, motion: turn(60), was: { rearTurnBulbs: [6.2, 9.18, -32.72] } },
    { part: 'rearTurnBulbs', do: 'Pull the socket out of the light. Its wire stays on.', tools: [], view: tail, seeThrough: tailFaint, pose: hold('rearTurnBulbs', -.5, .2, 1.3), was: { rearTurnBulbs: [6.2, 9.18, -32.72] } },
    { part: 'rearTurnBulbs', do: 'Pull the old bulb straight out of the socket, and push the new amber one straight in.', tools: clean, specs: [['Bulb', 'WY21W, amber'], ['Power', '21 W'], ['Number in US stores', '7440A', 'check']], view: tail, seeThrough: tailFaint, was: { rearTurnBulbs: [6.2, 9.18, -32.72] } },
    { part: 'rearTurnBulbs', do: 'Put the socket back into the light.', tools: [], view: tail, seeThrough: tailFaint, pose: hold('rearTurnBulbs', 0, 0, 0), was: { rearTurnBulbs: [6.2, 9.18, -32.72] } },
    { part: 'rearTurnBulbs', do: 'Turn the socket clockwise until it stops.', tools: [], stuck: [seated], view: tail, seeThrough: tailFaint, motion: turn(-60), was: { rearTurnBulbs: [6.2, 9.18, -32.72] } },
    { part: 'taillights', do: 'Turn the hazard lights on to test the new bulb before you close the cover.', tools: [], stuck: ['If it stays dark, check that it sits all the way in the socket.'], view: { from: [12, 13, -46], at: [6.6, 9.4, -32.4] }, area: 'car', was: { taillights: [0, 9.57, -32.18] } },
  ] },
  swapBackupBulb: { name: 'Replace the backup light bulb', supplies: ['W21W bulb, sold as 7440'], steps: [
    { part: 'backupBulbs', do: 'Reach in to the lower socket. Turn it counterclockwise until it stops.', tools: ['flashlight'], view: tail, seeThrough: tailFaint, motion: turn(60), was: { backupBulbs: [6.28, 8.4, -32.85] } },
    { part: 'backupBulbs', do: 'Pull the socket out of the light. Its wire stays on.', tools: [], view: tail, seeThrough: tailFaint, pose: hold('backupBulbs', -.5, .5, 1.3), was: { backupBulbs: [6.28, 8.4, -32.85] } },
    { part: 'backupBulbs', do: 'Pull the old bulb straight out of the socket, and push the new one straight in.', tools: clean, specs: [['Bulb', 'W21W'], ['Power', '21 W'], ['Number in US stores', '7440', 'check']], view: tail, seeThrough: tailFaint, was: { backupBulbs: [6.28, 8.4, -32.85] } },
    { part: 'backupBulbs', do: 'Put the socket back into the light.', tools: [], view: tail, seeThrough: tailFaint, pose: hold('backupBulbs', 0, 0, 0), was: { backupBulbs: [6.28, 8.4, -32.85] } },
    { part: 'backupBulbs', do: 'Turn the socket clockwise until it stops.', tools: [], stuck: [seated], view: tail, seeThrough: tailFaint, motion: turn(-60), was: { backupBulbs: [6.28, 8.4, -32.85] } },
  ] },
  closeTaillightCover: { name: 'Close the cover', steps: [
    { part: 'taillightCovers', do: 'Set the lower edge of the cover in first, then press the top in until the latch snaps.', tools: [], view: tail, motion: fit(...coverOut), fits: ['taillightCovers'], was: { taillightCovers: [6.25, 8.82, -32.24] } },
  ] },
  swapPlateBulb: { name: 'Replace a license plate bulb', safety: ['bulbHeat'], supplies: ['W5W bulb, sold as 168 or 194'], steps: [
    { part: 'plateBulbCovers', do: 'There is a bulb on each side of the plate. Pry off the square cover in the liftgate trim on the side that is out.', tools: ['flatSmall'], stuck: ['Wrap the screwdriver in cloth, or it marks the trim.'], view: gate, motion: pull([0, -.05, .03], [0, -1.6, .6]), removes: ['plateBulbCovers'], was: { plateBulbCovers: [0, 8.89, -33.57] } },
    { part: 'plateBulbs', do: 'Reach in, turn the socket counterclockwise, and pull it out. Its wire stays on.', tools: ['flashlight'], view: gate, seeThrough: ['liftgateTrim', 'plateLights', 'tailgate', 'plateRecess'], was: { plateBulbs: [0, 8.9, -34.12] } },
    { part: 'plateBulbs', do: 'Pull the old bulb straight out of the socket, and push the new one straight in.', tools: clean, specs: [['Bulb', 'W5W'], ['Power', '5 W'], ['Number in US stores', '168 or 194', 'check']], view: gate, seeThrough: ['liftgateTrim', 'plateLights', 'tailgate', 'plateRecess'], was: { plateBulbs: [0, 8.9, -34.12] } },
    { part: 'plateBulbs', do: 'Put the socket back in, and turn it clockwise until it stops.', tools: [], view: gate, seeThrough: ['liftgateTrim', 'plateLights', 'tailgate', 'plateRecess'], was: { plateBulbs: [0, 8.9, -34.12] } },
    { part: 'plateBulbs', do: 'Switch the parking lights on to test the bulb, then switch them off.', tools: [], view: gate, seeThrough: ['liftgateTrim', 'plateLights', 'tailgate', 'plateRecess'], was: { plateBulbs: [0, 8.9, -34.12] } },
    { part: 'plateBulbCovers', do: 'Press the cover back into the trim until it snaps.', tools: [], view: gate, motion: fit([0, -.05, .03], [0, -1.6, .6]), fits: ['plateBulbCovers'], was: { plateBulbCovers: [0, 8.89, -33.57] } },
  ] },
  tryBackupLights: { name: 'Test the lights', safety: ['carCanMove'], steps: [
    { part: 'taillights', do: 'Have a helper stand beside the car and watch. Press the brake pedal firmly, turn the car on, and shift to R for a moment. Then shift back to P.', tools: ['helper'], specs: [['Parking brake', 'On']], stuck: ['If the new bulb stays dark, check that it sits all the way in the socket.'], view: { from: [7, 13, -52], at: [0, 9, -33] }, area: 'car', side: 'both', was: { taillights: [0, 9.57, -32.18] } },
  ] },
  swapCargoBulb: { name: 'Replace the cargo light bulb', safety: ['bulbHeat'], supplies: ['Double end bulb, 5 W'], steps: [
    { part: 'cargoLight', do: 'Switch the light off. Pry it out of the trim on the driver’s side, at its notched end, and unplug it.', tools: ['trimTool'], view: cargo, motion: pull([-.03, .01, 0], [-1.6, .5, 0]), removes: ['cargoLight'], was: { cargoLight: [6.28, 10.21, -28.7] } },
    { part: 'cargoBulb', do: 'Bend one of the metal clips outward a little, and take the bulb out of the light.', tools: [], view: cargo, motion: pull([-.03, .01, 0], [-1.2, .5, 0]), removes: ['cargoBulb'], was: { cargoBulb: [6.26, 10.22, -28.62] } },
    { part: 'cargoBulb', do: 'Set one end of the new bulb in its clip, then snap the other end in.', tools: clean, specs: [['Power', '5 W']], stuck: ['If it sits loosely, bend the clip inward a little.'], view: cargo, motion: fit([-.03, .01, 0], [-1.2, .5, 0]), fits: ['cargoBulb'], was: { cargoBulb: [6.26, 10.22, -28.62] } },
    { part: 'cargoLight', do: 'Plug the light in, switch it on to test it, and set the switch the way you like it. Then press the light into the trim until it snaps.', tools: [], view: cargo, motion: fit([-.03, .01, 0], [-1.6, .5, 0]), fits: ['cargoLight'], was: { cargoLight: [6.28, 10.21, -28.7] } },
  ] },
  swapReadingBulb: { name: 'Replace the reading light bulb', safety: ['bulbHeat'], supplies: ['Wedge base bulb, 5 W, sold as 168 or 194'], steps: [
    { part: 'overheadConsole', do: 'Turn the car and the light off. Pry the clear lens out of the console, a little at a time around its edge.', tools: ['trimTool', 'flatSmall'], specs: [['Lens', 'Clipped in, no screws', 'check']], stuck: ['Wrap the screwdriver in cloth, or it marks the console.'], view: console0, side: 'both', was: { overheadConsole: [0, 13.45, -10.33] } },
    { part: 'mapBulbs', do: 'Pull the bulb straight out of its socket.', tools: [], view: console0, seeThrough: ['overheadConsole', 'headliner'], motion: pull([0, 0, .2], [0, -.9, .5]), removes: ['mapBulbs'], was: { mapBulbs: [0.52, 13.62, -10.6] } },
    { part: 'mapBulbs', do: 'Push the new bulb straight in.', tools: clean, specs: [['Power', '5 W'], ['Number in US stores', '168 or 194', 'check']], view: console0, seeThrough: ['overheadConsole', 'headliner'], motion: fit([0, 0, .2], [0, -.9, .5]), fits: ['mapBulbs'], was: { mapBulbs: [0.52, 13.62, -10.6] } },
    { part: 'overheadConsole', do: 'Test the light, then press the lens back in until it snaps.', tools: [], view: console0, side: 'both', was: { overheadConsole: [0, 13.45, -10.33] } },
  ] },
  swapDomeBulb: { name: 'Replace the dome light bulb', safety: ['bulbHeat'], supplies: ['Double end bulb, 8 W'], steps: [
    { part: 'domeLight', do: 'Switch the light off. Pry the lens out at the notches in its front edge.', tools: ['flatSmall'], specs: [['Claws', '4'], ['Notches', '2, in the front edge', 'check']], stuck: ['Wrap the screwdriver in cloth, or it marks the plastic.'], view: dome, was: { domeLight: [0, 14.3, -18.5] } },
    { part: 'domeBulb', do: 'Bend one of the metal clips outward a little, and take the bulb out.', tools: [], view: dome, seeThrough: ['domeLight'], motion: pull([0, 0, 0], [0, -1, -.3]), removes: ['domeBulb'], was: { domeBulb: [0, 14.32, -18.52] } },
    { part: 'domeBulb', do: 'Set one end of the new bulb in its clip, then snap the other end in.', tools: clean, specs: [['Power', '8 W'], ['Check', 'As long as the old one']], stuck: ['If it sits loosely, bend the clip inward a little.'], view: dome, seeThrough: ['domeLight'], motion: fit([0, 0, 0], [0, -1, -.3]), fits: ['domeBulb'], was: { domeBulb: [0, 14.32, -18.52] } },
    { part: 'domeLight', do: 'Test the light. Hook the rear edge of the lens in, and press the front edge until it snaps.', tools: [], stuck: ['Set the switch back to the position you had.'], view: dome, was: { domeLight: [0, 14.3, -18.5] } },
  ] },
  swapVanityBulb: { name: 'Replace the vanity mirror bulb', safety: ['bulbHeat'], supplies: ['Wedge base bulb, 8 W'], steps: [
    { part: 'sunVisors', with: ['vanityMirrors'], do: 'Turn the sun visor down, and keep the cover of its mirror closed.', tools: [], view: visor, pose: mirrorDown(-100), was: { sunVisors: [3.01, 13.5, -10.45] } },
    { part: 'vanityLights', do: 'Pry the lens out of the light in the roof.', tools: ['trimTool', 'flatSmall'], specs: [['Lens', 'Clipped in, no screws', 'check']], stuck: ['Wrap the screwdriver in cloth to protect the roof lining.'], view: vanity, was: { vanityLights: [2.92, 13.72, -10.46] } },
    { part: 'vanityBulbs', do: 'Pull the bulb straight out of its socket.', tools: [], view: vanity, seeThrough: ['vanityLights', 'headliner'], motion: pull([.2, 0, 0], [.4, -.9, -.2]), removes: ['vanityBulbs'], was: { vanityBulbs: [2.98, 13.76, -10.45] } },
    { part: 'vanityBulbs', do: 'Push the new bulb straight in.', tools: clean, specs: [['Power', '8 W'], ['Check', 'The same base as the old one']], view: vanity, seeThrough: ['vanityLights', 'headliner'], motion: fit([.2, 0, 0], [.4, -.9, -.2]), fits: ['vanityBulbs'], was: { vanityBulbs: [2.98, 13.76, -10.45] } },
    { part: 'vanityLights', do: 'Slide the mirror cover open to test the light, then press the lens back in until it snaps.', tools: [], view: vanity, was: { vanityLights: [2.92, 13.72, -10.46] } },
    { part: 'sunVisors', with: ['vanityMirrors'], do: 'Close the mirror cover and fold the visor up.', tools: [], view: visor, pose: mirrorDown(0), was: { sunVisors: [3.01, 13.5, -10.45] } },
  ] },
  swapDoorBulb: { name: 'Replace the door light bulb', safety: ['bulbHeat'], supplies: ['Wedge base bulb, 5 W'], steps: [
    { part: 'courtesyLights', do: 'Open the door. Pry the light out of the lower edge of the door panel.', tools: ['trimTool'], view: sill, seeThrough: ['frontSeats'], motion: pull([-.02, -.01, 0], [-.9, -.3, 0]), removes: ['courtesyLights'], was: { courtesyLights: [7.32, 3.57, -10.09] } },
    { part: 'courtesyBulbs', do: 'Unplug the light, and take the bulb out from behind.', tools: [], specs: [['Way out', 'Pull it straight out of its socket', 'check']], view: sill, seeThrough: ['frontSeats', 'frontDoorPanels'], motion: pull([-.15, -.1, .15], [-1, -.3, .5]), removes: ['courtesyBulbs'], was: { courtesyBulbs: [7.33, 3.51, -10.08] } },
    { part: 'courtesyBulbs', do: 'Push the new bulb into the light, and plug the light in.', tools: clean, specs: [['Power', '5 W']], view: sill, seeThrough: ['frontSeats', 'frontDoorPanels'], motion: fit([-.15, -.1, .15], [-1, -.3, .5]), fits: ['courtesyBulbs'], was: { courtesyBulbs: [7.33, 3.51, -10.08] } },
    { part: 'courtesyLights', do: 'Check that the light is on while the door is open. Then press it into the door panel until it snaps.', tools: [], view: sill, seeThrough: ['frontSeats'], motion: fit([-.02, -.01, 0], [-.9, -.3, 0]), fits: ['courtesyLights'], was: { courtesyLights: [7.32, 3.57, -10.09] } },
  ] },
};
