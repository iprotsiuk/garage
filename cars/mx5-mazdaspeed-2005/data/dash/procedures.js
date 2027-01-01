// Goes into data/procedures.js. Center panel job. disconnectBattery and connectBattery are shared,
// removeWindowSwitch and fitWindowSwitch come from the power window job: they run right before removeConsole and right after refitConsole.
const dashSnug = ['Torque', 'No value given. Snug, by hand'];
const dashFront = { from: [0.9, 0.986, -17.479], at: [0, -1.364, -11.479] }, dashLow = { from: [2, -0.495, -14.803], at: [0.15, -2.195, -11.303] }, dashLowR = { from: [-1.9, -0.495, -14.803], at: [-0.2, -2.195, -11.303] }, dashFoot = { from: [0.9, -0.929, -14.426], at: [0, -2.579, -11.426] };
const dashSide = { from: [-3.6, 0.1, -14.744], at: [0, -2, -11.344] }, dashOff = { from: [-4.2, 0.588, -16.564], at: [0, -2.012, -12.364] };
const dashConsoleAll = { from: [-4.6, 3.69, -20.6], at: [0, -2.11, -14.4] }, dashKnob = { from: [-1.7, 0.79, -16.5], at: [0.15, -1.46, -12.8] }, dashSwitchHole = { from: [1.4, 0.51, -16.4], at: [0, -2.69, -13.9] };
const dashBox = { from: [1.2, 1.45, -19.7], at: [0, -2.95, -17.3] }, dashScrewL = { from: [5.4, -1.91, -14.2], at: [1.2, -3.21, -11.7] }, dashScrewR = { from: [-5.4, -1.91, -14.2], at: [-1.2, -3.21, -11.7] };
const dashUnscrew = { kind: 'turn', deg: 360, lift: 0.4 }, dashScrewIn = { kind: 'turn', deg: -360, lift: 0.4, fit: true };
// off the console and back on it: everything of the storage box lid stays on the console
const dashLid = ['conlock_lid_outer', 'conlock_latch', 'conlock_latch_base', 'conlock_latch_spring', 'conlock_latch_screw', 'conlock_lid_inner', 'conlock_cushions', 'conlock_stay', 'conlock_stay_screws'];
const dashOnConsole = ['dash_shift_boot', ...dashLid, 'conlock_hinge_pin', 'conlock_lock_body', 'conlock_lock_barrel', 'conlock_lock_pin', 'conlock_lock_screws'];
const dashLidAt = deg => ({ parts: dashLid, pivot: [-0.71, -2.32, -17.7], axis: [0, 0, 1], deg });
const dashConsolePath = [[0, 0.1, -0.1], [0, 1.0, -0.1], [0, 3.6, -0.4]];
// straight out of the dashboard, toward the user: n units along the normal of the center panel
const dashTo = n => [0, 0.1736 * n, -0.9848 * n], dashHeld = (parts, n) => ({ parts, pivot: [0, 0, -0.9], axis: [0, 1, 0], deg: 0, move: dashTo(n) });
const dashNewPanel = ['dash_center_panel', 'dash_airbag_switch', 'dash_airbag_switch_key', 'dash_lighter_socket', 'dash_lighter_plug'], dashRadio = ['dash_radio', 'dash_radio_plug'];
const dashKeyAt = deg => ({ parts: ['dash_airbag_switch_key'], pivot: [0.515, -2.288, -11.458], axis: [0, 0.1736, -0.9848], deg });
const dashSwitchView = { from: [2, -0.337, -13.998], at: [0.3, -2.237, -11.498] }, dashLighterView = { from: [-2.1, -0.337, -13.998], at: [-0.5, -2.237, -11.498] };

export default {
  // ---- console: also used by the console lid lock job
  removeConsole: {
    name: 'Remove the console', safety: ['battery'],
    steps: [
      { part: 'dash_shift_knob', do: 'Unscrew the shift knob.', tools: [], specs: [['Turn', 'Counterclockwise']], stuck: ['Wrap a cloth around the knob for a better grip.'], view: dashKnob, motion: { kind: 'turn', deg: 360, lift: 0.9 }, removes: ['dash_shift_knob'], was: { dash_shift_knob: [-0.01, -1.91, -12.11] } },
      { part: 'dash_shift_lever', do: 'Wrap tape around the thread of the shift lever.', tools: ['tape'], stuck: ['The bare thread scratches the panels as they come out.'], label: [-0.01, -2.07, -12.18], view: { from: [0.62, -1.45, -13.75], at: [0.02, -2.2, -12.2] }, was: { dash_shift_lever: [0, -3.12, -12.4] } },
      { part: 'dash_console_screw_switch', do: 'Remove the screw under the window switch.', tools: ['phillips?'], specs: [['Quantity', '1']], stuck: ['Push the window switch connector aside to reach it.'], view: dashSwitchHole, motion: dashUnscrew, removes: ['dash_console_screw_switch'], was: { dash_console_screw_switch: [0, -2.96, -13.74] } },
      { part: 'conlock_latch', do: 'Open the lid of the storage box.', tools: [], stuck: ['If the lid is locked, turn the key back first.'], view: dashBox, pose: dashLidAt(88), was: { conlock_latch: [0.74, -2.25, -17.7] } },
      { part: 'dash_console_screws_bin', do: 'Remove the 2 screws from the bottom of the storage box.', tools: ['phillips?'], specs: [['Quantity', '2']], stuck: ['Empty the box first. The screws can be hidden under a mat.'], view: dashBox, motion: { kind: 'pull', out: [[0, 0.3, 0], [0, 1.6, 0]] }, removes: ['dash_console_screws_bin'], was: { dash_console_screws_bin: [0, -3.7, -17.3] } },
      { part: 'dash_console_screw_cover_l', do: 'Pry off the screw cover on the driver’s side.', tools: ['flatSmall', 'tape'], specs: [['Location', 'Front of the console', 'check']], stuck: ['Put tape on the blade so that it doesn’t scratch.', 'If there is no cover, go to the next step.'], view: dashScrewL, motion: { kind: 'pull', out: [[0.15, 0, 0], [0.9, 0.2, 0]] }, removes: ['dash_console_screw_cover_l'], was: { dash_console_screw_cover_l: [1.21, -3.26, -11.65] } },
      { part: 'dash_console_screw_side_l', do: 'Remove the driver’s side screw.', tools: ['phillips?'], stuck: ['Move the driver’s seat all the way back.'], view: dashScrewL, motion: dashUnscrew, removes: ['dash_console_screw_side_l'], was: { dash_console_screw_side_l: [1.13, -3.26, -11.65] } },
      { part: 'dash_console_screw_cover_r', do: 'Pry off the screw cover on the passenger’s side.', tools: ['flatSmall', 'tape'], specs: [['Location', 'Front of the console', 'check']], stuck: ['Put tape on the blade so that it doesn’t scratch.', 'If there is no cover, go to the next step.'], view: dashScrewR, motion: { kind: 'pull', out: [[-0.15, 0, 0], [-0.9, 0.2, 0]] }, removes: ['dash_console_screw_cover_r'], was: { dash_console_screw_cover_r: [-1.21, -3.26, -11.65] } },
      { part: 'dash_console_screw_side_r', do: 'Remove the passenger’s side screw.', tools: ['phillips?'], stuck: ['Move the passenger’s seat all the way back.'], view: dashScrewR, motion: dashUnscrew, removes: ['dash_console_screw_side_r'], was: { dash_console_screw_side_r: [-1.13, -3.26, -11.65] } },
      { part: 'conlock_lid_outer', do: 'Close the lid of the storage box.', tools: [], stuck: [], view: dashConsoleAll, pose: dashLidAt(0), was: { conlock_lid_outer: [0, -2.18, -17.7] } },
      { part: 'dash_console', with: dashOnConsole, do: 'Lift the rear of the console, then lift it off over the shift lever.', tools: [], specs: [['Shift lever', 'Third or fifth gear', 'check']], stuck: ['If it holds, check that all 5 screws are out.', 'Feed the window switch connector down through its opening.'], view: dashConsoleAll, motion: { kind: 'pull', out: dashConsolePath }, removes: ['dash_console', ...dashOnConsole], was: { dash_console: [0, -2.97, -15.45] } },
    ],
  },
  refitConsole: {
    name: 'Fit the console', safety: ['battery'],
    steps: [
      { part: 'dash_console', with: dashOnConsole, do: 'Lower the console over the shift lever, front end first.', tools: [], specs: [['Front edge', 'Over the bottom of the center panel']], stuck: ['Feed the window switch connector up through its opening.', 'The boot goes over the shift lever.'], view: dashConsoleAll, motion: { kind: 'fit', out: dashConsolePath }, fits: ['dash_console', ...dashOnConsole], was: { dash_console: [0, -2.97, -15.45] } },
      { part: 'dash_console_screw_side_l', do: 'Fit the driver’s side screw.', tools: ['phillips?'], specs: [dashSnug], stuck: ['Start all 5 screws before you tighten the first one.'], view: dashScrewL, motion: dashScrewIn, fits: ['dash_console_screw_side_l'], was: { dash_console_screw_side_l: [1.13, -3.26, -11.65] } },
      { part: 'dash_console_screw_cover_l', do: 'Press in the screw cover.', tools: [], stuck: ['If there was no cover, go to the next step.'], view: dashScrewL, motion: { kind: 'fit', out: [[0.15, 0, 0], [0.9, 0.2, 0]] }, fits: ['dash_console_screw_cover_l'], was: { dash_console_screw_cover_l: [1.21, -3.26, -11.65] } },
      { part: 'dash_console_screw_side_r', do: 'Fit the passenger’s side screw.', tools: ['phillips?'], specs: [dashSnug], stuck: ['If the hole is off center, push the console forward.'], view: dashScrewR, motion: dashScrewIn, fits: ['dash_console_screw_side_r'], was: { dash_console_screw_side_r: [-1.13, -3.26, -11.65] } },
      { part: 'dash_console_screw_cover_r', do: 'Press in the screw cover.', tools: [], stuck: ['If there was no cover, go to the next step.'], view: dashScrewR, motion: { kind: 'fit', out: [[-0.15, 0, 0], [-0.9, 0.2, 0]] }, fits: ['dash_console_screw_cover_r'], was: { dash_console_screw_cover_r: [-1.21, -3.26, -11.65] } },
      { part: 'conlock_latch', do: 'Open the lid of the storage box.', tools: [], stuck: [], view: dashBox, pose: dashLidAt(88), was: { conlock_latch: [0.74, -2.25, -17.7] } },
      { part: 'dash_console_screws_bin', do: 'Fit the 2 screws in the storage box.', tools: ['phillips?'], specs: [dashSnug, ['Quantity', '2']], stuck: ['Stop when the screw is snug. The console is plastic and can crack.'], view: dashBox, motion: { kind: 'fit', out: [[0, 0.3, 0], [0, 1.6, 0]] }, fits: ['dash_console_screws_bin'], was: { dash_console_screws_bin: [0, -3.7, -17.3] } },
      { part: 'conlock_lid_outer', do: 'Close the lid.', tools: [], stuck: [], view: dashConsoleAll, pose: dashLidAt(0), was: { conlock_lid_outer: [0, -2.18, -17.7] } },
      { part: 'dash_console_screw_switch', do: 'Fit the screw in the window switch opening.', tools: ['phillips?'], specs: [dashSnug], stuck: ['Hold the connector aside so it isn’t pinched.'], view: dashSwitchHole, motion: dashScrewIn, fits: ['dash_console_screw_switch'], was: { dash_console_screw_switch: [0, -2.96, -13.74] } },
      { part: 'dash_shift_lever', do: 'Take the tape off the shift lever.', tools: [], stuck: ['Wipe off glue that stayed on the thread.'], label: [-0.01, -2.07, -12.18], view: { from: [0.62, -1.45, -13.75], at: [0.02, -2.2, -12.2] }, was: { dash_shift_lever: [0, -3.12, -12.4] } },
      { part: 'dash_shift_knob', do: 'Screw on the shift knob.', tools: [], specs: [['Shift pattern', 'Facing you']], stuck: ['Move the lever through all gears. The knob must not turn.'], view: dashKnob, motion: { kind: 'turn', deg: -360, lift: 0.9, fit: true }, fits: ['dash_shift_knob'], was: { dash_shift_knob: [-0.01, -1.91, -12.11] } },
    ],
  },

  // ---- center panel
  removeCenterPanel: {
    name: 'Remove the center panel', needs: ['removeConsole'], safety: ['battery'],
    steps: [
      { part: 'dash_center_panel_screws', do: 'Remove the 2 screws at the bottom of the center panel.', tools: ['phillips?'], specs: [['Quantity', '2']], stuck: ['They sit where the console covered the panel.'], view: dashFoot, motion: { kind: 'pull', out: [dashTo(0.3), dashTo(1.2)] }, removes: ['dash_center_panel_screws'], was: { dash_center_panel_screws: [0, -2.69, -11.42] } },
      { part: 'dash_center_panel_cut', do: 'Pull the center panel straight toward you until the 6 clips let go.', tools: [], specs: [['Clips', '4 at the sides, 2 at the top']], stuck: ['Start at the bottom and pull close to each clip.', 'The radio and the heater control panel stay in the dashboard.', 'If the edge of the transceiver holds it, remove the transceiver first.'], view: dashFront, motion: { kind: 'pull', out: [dashTo(0.4), dashTo(2.6)] }, removes: ['dash_center_panel_cut'], was: { dash_center_panel_cut: [0, -1.41, -11.18] } },
    ],
  },
  removeTransceiver: {
    name: 'Remove the transceiver', needs: ['removeCenterPanel'], supplies: ['Heat-shrink tubing', 'Rubber plugs'], safety: ['battery', 'airbagMeter'],
    steps: [
      { part: 'dash_transceiver_screws', do: 'Remove the 2 bracket screws.', tools: ['phillips?'], specs: [['Quantity', '2', 'check']], stuck: ['The bracket isn’t a factory part. It can be fastened another way.', 'Hold the transceiver front panel as the last screw comes out.'], view: dashFoot, motion: { kind: 'pull', out: [dashTo(0.3), dashTo(1.2)] }, removes: ['dash_transceiver_screws'], was: { dash_transceiver_screws: [0.02, -2.63, -11.34] } },
      { part: 'dash_transceiver', with: ['dash_transceiver_bracket', 'dash_transceiver_cable'], do: 'Pull the transceiver front panel out far enough to reach its cable.', tools: [], stuck: ['Stop when the cable gets tight.'], view: dashSide, pose: dashHeld(['dash_transceiver', 'dash_transceiver_bracket', 'dash_transceiver_cable'], 0.32), was: { dash_transceiver: [0.02, -2.23, -11.48] } },
      { part: 'dash_transceiver', with: ['dash_transceiver_bracket'], do: 'Unplug the cable and take the front panel out.', tools: [], stuck: ['Press the release tab on the plug.', 'Pull on the plug, not on the cable.'], view: dashOff, motion: { kind: 'pull', out: [[0, 0.04, -0.16], [0, 0.89, -0.52]] }, removes: ['dash_transceiver', 'dash_transceiver_bracket'], was: { dash_transceiver: [0.02, -2.23, -11.48] } },
      { part: 'dash_transceiver_cable', do: 'Follow the cable to the main unit of the transceiver.', tools: ['flashlight'], specs: [['Location', 'Under the dashboard, behind a seat or in the trunk', 'check']], stuck: ['Look for a black metal box with a fan and an antenna cable.'], view: dashLow, was: { dash_transceiver_cable: [0.64, -2.45, -10.68] } },
      { do: 'Unplug the cables from the main unit.', specs: [['Cables', 'Power, antenna and front panel', 'check']], stuck: ['The antenna plug has a threaded ring. Unscrew it by hand.', 'A tuner, microphone or speaker can be connected too. Take it out as well.'], area: 'cabin', view: dashFront },
      { do: 'Unscrew the main unit and take it out.', tools: ['phillips?'], stuck: ['Take its bracket out too.', 'Close open screw holes in the body with rubber plugs or sealant so no water gets in.'], area: 'cabin', view: dashFront },
      { do: 'Follow the power cable to where it gets its power.', tools: ['flashlight'], specs: [['Location', 'Battery, fuse box or lighter wires', 'check'], ['Wires', 'Usually red and black', 'check']], stuck: ['Look for a fuse holder in the cable. The cable goes on past it.', 'Don’t touch the airbag switch connector.'], area: 'cabin', view: dashFront },
      { do: 'Disconnect the power cable there, both wires.', tools: ['sideCutters'], specs: [['Battery', 'Still disconnected']], stuck: ['On a battery terminal, take off only the added ring terminal.', 'If it’s joined to a factory wire, take the joint apart and cover the factory wire with heat-shrink tubing.', 'If it’s joined to an airbag wire, stop and have a shop repair the wiring.'], area: 'cabin', view: dashFront },
      { do: 'Pull the power cable and its fuse holder out of the car.', tools: [], stuck: ['Cut only the cable ties that hold this cable.', 'Close the hole it went through with a rubber plug.'], area: 'cabin', view: dashFront },
      { do: 'Remove the transceiver’s antenna and its cable.', specs: [['Location', 'Follow the cable from the main unit', 'check']], stuck: ['Leave the car’s own antenna in place. Its cable goes to the radio in the dashboard.', 'Close the mounting hole with a rubber plug.'], area: 'cabin', view: dashFront },
      { part: 'dash_transceiver_cable', do: 'Pull the cable out of the dashboard.', tools: [], stuck: ['If it’s tied to the car’s wiring, cut only the cable ties.', 'If it’s stuck, look for a cable tie further back.'], view: dashLow, motion: { kind: 'pull', out: [dashTo(0.6), dashTo(2)] }, removes: ['dash_transceiver_cable'], was: { dash_transceiver_cable: [0.64, -2.45, -10.68] } },
    ],
  },
  inspectAirbagPlug: {
    name: 'Check the connectors', needs: ['removeCenterPanel'], safety: ['airbagWait', 'airbagMeter', 'airbagLive'],
    steps: [
      { part: 'dash_airbag_switch_plug', do: 'Find the airbag switch connector in the opening.', tools: ['flashlight'], specs: [['Places', '8'], ['Wires', '6'], ['Location', 'Behind the opening', 'check']], stuck: ['It can be taped to the wiring behind the heater control panel.', 'Don’t pull on the wires.'], view: dashLow, was: { dash_airbag_switch_plug: [0.54, -1.87, -10.49] } },
      { part: 'dash_airbag_switch_plug', do: 'Look for cut wires, added wires or a jumper in the connector.', tools: ['flashlight'], specs: [['Good', '6 wires, none cut or joined']], stuck: ['If you find any, don’t plug the switch in and don’t repair the wires yourself.', 'Have the airbag wiring replaced by a shop. Leave the battery disconnected until then.'], view: dashLow, was: { dash_airbag_switch_plug: [0.54, -1.87, -10.49] } },
      { part: 'dash_airbag_switch_plug', do: 'Compare the connector with the socket on the new switch.', specs: [['Switch', 'NC72-66-6H0']], stuck: ['A switch from a 1999 or 2000 car has another part number. Don’t use it.'], view: dashLow, was: { dash_airbag_switch_plug: [0.54, -1.87, -10.49] } },
      { part: 'dash_lighter_connector', do: 'Find the lighter connector.', tools: ['flashlight'], specs: [['Wires', '2, yellow and black'], ['Location', 'Behind the opening', 'check']], stuck: ['If the wires are cut, fit a new connector before you connect the battery.', 'If something else was connected to these wires, disconnect it.'], view: dashLowR, was: { dash_lighter_connector: [-0.78, -1.82, -10.56] } },
    ],
  },
  fitHeaterCovers: {
    name: 'Fit the heater panel covers', safety: [],
    steps: [
      { part: 'dash_heater_covers', do: 'Press the 2 covers into the ends of the heater control panel.', tools: [], specs: [['Quantity', '2']], stuck: ['If you don’t have the covers, go to the next step. They can be fitted later with the center panel off.'], view: dashFront, motion: { kind: 'fit', out: [dashTo(0.3), dashTo(1.5)] }, fits: ['dash_heater_covers'], was: { dash_heater_covers: [0, -1.67, -11.31] } },
    ],
  },
  buildCenterPanel: {
    name: 'Fit the switch and the lighter', safety: ['airbagMeter'],
    steps: [
      { part: 'dash_center_panel', do: 'Check that the new center panel has all 6 clips.', specs: [['Clips', '4 at the sides, 2 at the top'], ['Clip number', 'J001-64-345', 'check']], stuck: ['Clips can stay behind in the dashboard. Move them from there to the new panel.'], fits: ['dash_center_panel'], pose: dashHeld(dashNewPanel, 2.2), view: { from: [1.5, 1.656, -18.971], at: [0, -1.144, -13.571] }, was: { dash_center_panel: [0, -1.42, -11.19] } },
      { part: 'dash_airbag_switch', with: ['dash_airbag_switch_key'], do: 'Push the airbag switch into the left opening until its tabs click.', tools: [], specs: [['Key cylinder', 'On the left']], stuck: ['Push from the front of the panel.', 'If a tab is broken, don’t glue the switch in. Use another one.'], fits: ['dash_airbag_switch', 'dash_airbag_switch_key'], view: { from: [1.1, -0.369, -16.811], at: [0, -1.919, -13.611] }, motion: { kind: 'fit', out: [dashTo(0.25), dashTo(1.4)] }, was: { dash_airbag_switch: [0.25, -2.3, -11.12] } },
      { part: 'dash_lighter_socket', do: 'Push the lighter socket into the right opening until it clicks.', tools: [], stuck: ['Turn the socket until its rib lines up with the notch in the hole.'], fits: ['dash_lighter_socket'], view: { from: [-1.1, -0.369, -16.811], at: [-0.3, -1.919, -13.611] }, motion: { kind: 'fit', out: [dashTo(0.25), dashTo(1.4)] }, was: { dash_lighter_socket: [-0.66, -2.29, -11.21] } },
      { part: 'dash_lighter_plug', do: 'Put the lighter into its socket.', tools: [], stuck: [], fits: ['dash_lighter_plug'], view: { from: [-1.1, -0.369, -16.811], at: [-0.3, -1.919, -13.611] }, motion: { kind: 'fit', out: [dashTo(0.25), dashTo(1.2)] }, was: { dash_lighter_plug: [-0.66, -2.27, -11.42] } },
    ],
  },
  fitCenterPanel: {
    name: 'Fit the center panel', safety: ['airbagWait', 'airbagMeter'],
    steps: [
      { part: 'dash_center_panel', with: dashNewPanel.slice(1), do: 'Hold the center panel in front of its opening.', tools: [], stuck: ['Rest its bottom edge on the tunnel so your hands are free.'], view: dashSide, pose: dashHeld(dashNewPanel, 0.6), was: { dash_center_panel: [0, -1.42, -11.19] } },
      { part: 'dash_airbag_switch_plug', do: 'Plug in the airbag switch until it clicks.', tools: [], specs: [['Places', '8']], stuck: ['The connector fits one way only. Don’t force it.', 'Pull lightly on the connector. It must stay in.'], view: dashSide, seeThrough: ['dash_center_panel', 'dash_airbag_switch', 'dash_airbag_switch_key', 'dash_lighter_socket', 'dash_lighter_plug'], pose: dashHeld(['dash_airbag_switch_plug'], 0.6), was: { dash_airbag_switch_plug: [0.54, -1.87, -10.49] } },
      { part: 'dash_lighter_connector', do: 'Plug in the lighter.', tools: [], specs: [['Wires', '2']], stuck: ['No bare metal may touch the frame.'], view: { from: [-3.6, 0.1, -14.744], at: [0, -2, -11.344] }, seeThrough: ['dash_center_panel', 'dash_lighter_socket', 'dash_lighter_plug', 'dash_airbag_switch', 'dash_airbag_switch_key'], pose: dashHeld(['dash_lighter_connector'], 0.6), was: { dash_lighter_connector: [-0.78, -1.82, -10.56] } },
      { part: 'dash_center_panel', with: dashNewPanel.slice(1), do: 'Press the center panel in until all 6 clips click.', tools: [], specs: [['Clips', '4 at the sides, 2 at the top']], stuck: ['Check that no wire is caught behind the panel.', 'If a corner stands out, pull the panel off and straighten the clip.'], view: dashFront, pose: dashHeld([...dashNewPanel, 'dash_airbag_switch_plug', 'dash_lighter_connector'], 0), was: { dash_center_panel: [0, -1.42, -11.19] } },
      { part: 'dash_center_panel_screws', do: 'Fit the 2 screws at the bottom.', tools: ['phillips?'], specs: [dashSnug, ['Quantity', '2']], stuck: ['Stop when the screw is snug. The panel is plastic and can crack.'], view: dashFoot, motion: { kind: 'fit', out: [dashTo(0.3), dashTo(1.2)] }, fits: ['dash_center_panel_screws'], was: { dash_center_panel_screws: [0, -2.69, -11.42] } },
    ],
  },
  checkAirbagSwitch: {
    name: 'Check the airbag switch', needs: ['connectBattery'], safety: ['airbagLive'],
    steps: [
      { part: 'dash_airbag_switch_key', do: 'Turn the airbag switch to OFF and take the key out.', tools: ['key'], specs: [['Passenger’s seat', 'Empty']], stuck: ['A used switch can need the key of the car it came from.'], view: dashSwitchView, pose: dashKeyAt(-90), was: { dash_airbag_switch_key: [0.52, -2.29, -11.42] } },
      { part: 'dash_airbag_switch', do: 'Switch the ignition on. The OFF light must come on and stay on.', specs: [['Good', 'Light stays on']], stuck: ['If it stays dark, switch the ignition off, disconnect the battery, wait 1 minute and check the connector.', 'If it’s still dark, check the 15\u00a0A METER fuse, then the bulbs in the switch.'], label: [-0.02, -2.264, -11.482], view: dashSwitchView, was: { dash_airbag_switch: [0.25, -2.3, -11.12] } },
      { part: 'dash_airbag_switch_key', do: 'Switch the ignition off and turn the airbag switch to ON.', specs: [['Child seat in the passenger’s seat', 'Leave it at OFF']], stuck: [], view: dashSwitchView, pose: dashKeyAt(0), was: { dash_airbag_switch_key: [0.52, -2.29, -11.42] } },
      { part: 'dash_airbag_switch', do: 'Switch the ignition on. The OFF light must go out after about 6 seconds.', specs: [['Time', 'About 6 seconds']], stuck: ['If it stays on, the airbag is off. Have the airbag system tested.'], label: [-0.02, -2.264, -11.482], view: dashSwitchView, was: { dash_airbag_switch: [0.25, -2.3, -11.12] } },
      { do: 'Watch the airbag warning light in the gauge cluster. It must go out after about 6 seconds.', specs: [['Location', 'Gauge cluster'], ['Time', 'About 6 seconds']], stuck: ['If it stays on, flashes or never comes on, have the airbag system scanned.', 'An old fault from the missing switch can stay stored until it’s cleared.'], area: 'cabin', view: { from: [3.6, 2.25, -15.55], at: [3.6, 0.45, -9.75] }, seeThrough: ['clusterSteeringWheel'] },
      { part: 'dash_lighter_plug', do: 'Push the lighter in. It must pop out hot.', specs: [['Time', 'Less than half a minute', 'check'], ['Fuse', 'CIGAR, 20\u00a0A']], stuck: ['If it stays cold, check the fuse, then the connector.', 'If it doesn’t pop out, pull it out by hand and don’t use it.'], view: dashLighterView, was: { dash_lighter_plug: [-0.66, -2.27, -11.42] } },
    ],
  },

  // ---- measurements for a printed insert
  measureConsoleGap: {
    name: 'Measure down to the console', safety: [],
    steps: [
      { part: 'dash_heater_panel', do: 'Measure from the heater control panel down to the front edge of the console.', tools: ['ruler'], specs: [['Write down', 'Left, middle and right']], stuck: ['Follow the surface of the center panel.', 'Take a photo from the side to show the angle between the panel and the console.'], view: { from: [2, -0.339, -14.019], at: [0.3, -2.139, -11.519] }, was: { dash_heater_panel: [0, -1.5, -10.68] } },
    ],
  },
  measureCenterPanel: {
    name: 'Measure for a printed insert', needs: ['removeCenterPanel'], safety: ['airbagWait', 'airbagMeter', 'airbagLive'],
    steps: [
      ...[
        ['dash_center_panel_cut', 'Lay the cut panel face down on paper and trace its lower opening.', ['paper', 'pencil', 'ruler'], [['Write down', 'Width at the top and bottom, height, corner radius'], ['Unit', 'mm']], ['Lay the ruler next to it and take a photo from straight above.', 'Trace the outside of the panel too.']],
        ['dash_center_panel_cut', 'Measure how thick the panel is at the cut edge.', ['caliper'], [['Write down', 'Left, right and top edge']], ['Measure a clean spot next to the saw marks.']],
        ['dash_center_panel_cut', 'Measure the rails that are left beside the opening.', ['caliper'], [['Write down', 'Width and depth of both rails'], ['Also', 'Distance from the rails to the screw holes']], ['The insert is glued or screwed to these rails.']],
        ['dash_center_panel_cut', 'Measure how far the panel curves.', ['ruler'], [['Lay the ruler', 'Across the panel'], ['Write down', 'Largest gap under the ruler']], ['Measure once across and once from top to bottom.']],
        ['dash_center_panel_cut', 'Measure the 2 screw holes at the bottom.', ['caliper'], [['Write down', 'Middle to middle, and diameter']], ['If an ear is cut off, measure to the threaded hole in the frame.']],
      ].map(([part, text, tools, specs, stuck], i) => ({ part, do: text, tools, specs, stuck, view: { from: [1, 0.918, -19.977], at: [0, -1.082, -13.277] }, ...(i ? {} : { fits: ['dash_center_panel_cut'], pose: dashHeld(['dash_center_panel_cut'], 2) }), was: { dash_center_panel_cut: [0, -1.41, -11.18] } })),
      { part: 'dash_heater_panel', do: 'Measure the 2 open slots at the ends of the heater control panel.', tools: ['caliper'], specs: [['Write down', 'Width, height and depth of both slots']], stuck: ['These are for the 2 end covers.'], label: [0.88, -1.667, -11.364], view: dashLow, seeThrough: ['dash_center_panel_cut'], was: { dash_heater_panel: [0, -1.5, -10.68] } },
      { part: 'dash_airbag_switch_plug', do: 'Check how far the airbag switch connector reaches.', tools: ['ruler'], specs: [['Write down', 'Distance from the panel to the connector']], stuck: ['Don’t pull on it. Don’t touch its terminals.', 'If the wires are cut or joined, have the airbag wiring replaced by a shop.'], view: dashLow, seeThrough: ['dash_center_panel_cut', 'dash_transceiver', 'dash_transceiver_bracket', 'dash_transceiver_cable'], was: { dash_airbag_switch_plug: [0.54, -1.87, -10.49] } },
      { part: 'dash_airbag_switch', with: ['dash_airbag_switch_key'], do: 'Measure the factory airbag switch.', tools: ['caliper'], specs: [['Write down', 'Front plate, body behind it, tab positions']], stuck: ['Measure the switch you bought. The size in the picture is not exact.', 'If you don’t have it yet, do this step before you print.'], fits: ['dash_airbag_switch', 'dash_airbag_switch_key'], pose: dashHeld(['dash_airbag_switch', 'dash_airbag_switch_key'], 3.2), removes: ['dash_airbag_switch', 'dash_airbag_switch_key'], view: { from: [1.2, 0.356, -17.876], at: [0, -1.694, -14.476] }, seeThrough: ['dash_center_panel_cut'], was: { dash_airbag_switch: [0.25, -2.3, -11.12] } },
      { part: 'dash_lighter_socket', do: 'Measure the lighter socket.', tools: ['caliper'], specs: [['Write down', 'Diameter, flat side or rib, depth']], stuck: ['If you don’t have it yet, do this step before you print.'], fits: ['dash_lighter_socket'], pose: dashHeld(['dash_lighter_socket'], 3.2), removes: ['dash_lighter_socket'], view: { from: [-1.6, 0.356, -17.876], at: [-0.6, -1.694, -14.476] }, seeThrough: ['dash_center_panel_cut'], was: { dash_lighter_socket: [-0.66, -2.29, -11.21] } },
      { part: 'dash_center_panel_cut', do: 'Print a thin test frame before the final insert.', specs: [['Material', 'ABS'], ['Second choice', 'PETG'], ['Don’t use', 'PLA. It bends in a hot car'], ['Test frame', '1\u00a0mm thick']], stuck: ['Hold the test frame in the opening and correct the size first.', 'The switch and its wiring must be factory parts.'], view: { from: [1, 0.918, -19.977], at: [0, -1.082, -13.277] }, was: { dash_center_panel_cut: [0, -1.41, -11.18] } },
    ],
  },
  refitCutPanel: {
    name: 'Refit the cut panel', safety: ['battery'],
    steps: [
      { part: 'dash_center_panel_cut', do: 'Press the center panel in until the clips click.', tools: [], specs: [['Clips', '4 at the sides, 2 at the top']], stuck: ['Check that no wire is caught behind the panel.'], view: dashFront, pose: dashHeld(['dash_center_panel_cut'], 0), was: { dash_center_panel_cut: [0, -1.41, -11.18] } },
      { part: 'dash_center_panel_screws', do: 'Fit the 2 screws at the bottom.', tools: ['phillips?'], specs: [dashSnug, ['Quantity', '2']], stuck: ['Stop when the screw is snug. The panel is plastic and can crack.'], view: dashFoot, motion: { kind: 'fit', out: [dashTo(0.3), dashTo(1.2)] }, fits: ['dash_center_panel_screws'], was: { dash_center_panel_screws: [0, -2.69, -11.42] } },
    ],
  },

  // ---- used by other jobs
  removeRadio: { // the battery stays connected and the connectors stay plugged in
    name: 'Pull the radio out', safety: [],
    steps: [
      { part: 'dash_radio_trim', do: 'Pry off the trim ring around the radio.', tools: ['trimTool'], specs: [['Clips', 'At the sides', 'check']], stuck: ['Start at a corner. Keep the tool off the screen.'], view: dashFront, motion: { kind: 'pull', out: [dashTo(0.25), dashTo(1.6)] }, removes: ['dash_radio_trim'], was: { dash_radio_trim: [0, -0.8, -11.13] } },
      { part: 'dash_radio', do: 'Push a removal key into the slot on each side of the radio.', tools: ['radioKeys?'], stuck: ['Push until both keys click.', 'If there are no slots, the radio is held by screws at its sides. The center panel has to come off first.'], view: dashFront, was: { dash_radio: [0.01, -0.84, -10.91] } },
      { part: 'dash_radio', with: ['dash_radio_plug'], do: 'Pull the radio out until you can reach the connectors behind it.', tools: [], specs: [['Connectors', 'Leave them plugged in']], stuck: ['Hold the radio by its sides, not by the screen.', 'Stop when the wires get tight.', 'Rest it on a cloth over the shift lever.'], view: { from: [-3.4, 2.709, -14.308], at: [0, -0.791, -11.908] }, pose: dashHeld(dashRadio, 1.2), was: { dash_radio: [0.01, -0.84, -10.91] } },
    ],
  },
  fitRadio: {
    name: 'Fit the radio', safety: [],
    steps: [
      { part: 'dash_radio', with: ['dash_radio_plug'], do: 'Slide the radio in until it clicks.', tools: [], stuck: ['Feed the wires in ahead of the radio.', 'Push on the frame, not on the screen.'], view: { from: [-3.4, 2.709, -14.308], at: [0, -0.791, -11.908] }, pose: dashHeld(dashRadio, 0), was: { dash_radio: [0.01, -0.84, -10.91] } },
      { part: 'dash_radio_trim', do: 'Press the trim ring on until it clicks.', tools: [], stuck: ['The gap around the radio must be even.'], view: dashFront, motion: { kind: 'fit', out: [dashTo(0.25), dashTo(1.6)] }, fits: ['dash_radio_trim'], was: { dash_radio_trim: [0, -0.8, -11.13] } },
    ],
  },
  removeLowerPanel: {
    name: 'Remove the lower panel', safety: [],
    steps: [
      { part: 'dash_lower_panel_screw', do: 'Remove the screw at the bottom of the lower panel.', tools: ['phillips?'], specs: [['Quantity', '1', 'check'], ['Location', 'Under the steering column']], stuck: ['Move the driver’s seat all the way back.'], view: { from: [3.85, -3.9, -13.62], at: [3.55, -1.9, -9.32] }, motion: dashUnscrew, removes: ['dash_lower_panel_screw'], was: { dash_lower_panel_screw: [3.55, -1.9, -9.31] } },
      { part: 'dash_lower_panel', do: 'Pull the lower panel toward you until its pins let go.', tools: [], stuck: ['Pull at the top corners first, then lift the panel off its tabs.'], view: { from: [4.9, -1.05, -15.4], at: [3.6, -1.45, -9.9] }, motion: { kind: 'pull', out: [[0, -0.05, -0.4], [0, -0.5, -2.2]] }, removes: ['dash_lower_panel'], was: { dash_lower_panel: [3.74, -1.41, -9.84] } },
    ],
  },
  fitLowerPanel: {
    name: 'Fit the lower panel', safety: [],
    steps: [
      { part: 'dash_lower_panel', do: 'Set the tabs of the lower panel in place and press it in until the pins click.', tools: [], stuck: ['Check that no wire is caught behind the panel.'], view: { from: [4.9, -1.05, -15.4], at: [3.6, -1.45, -9.9] }, motion: { kind: 'fit', out: [[0, -0.05, -0.4], [0, -0.5, -2.2]] }, fits: ['dash_lower_panel'], was: { dash_lower_panel: [3.74, -1.41, -9.84] } },
      { part: 'dash_lower_panel_screw', do: 'Fit the screw.', tools: ['phillips?'], specs: [dashSnug], stuck: ['Stop when the screw is snug.'], view: { from: [3.85, -3.9, -13.62], at: [3.55, -1.9, -9.32] }, motion: dashScrewIn, fits: ['dash_lower_panel_screw'], was: { dash_lower_panel_screw: [3.55, -1.9, -9.31] } },
    ],
  },
};
