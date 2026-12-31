// Goes into data/parts.js. Center panel job and everything on the dashboard and console. Ids are the names of the model objects.
const dashDriver = ['Tool', 'Phillips screwdriver, No.\u00a02', 'check'], dashOut = [0, 0.1736, -0.9848];
const dash = (id, name, more = {}) => ({ [id]: { name, file: 'dash', nodes: [id], ...more } });
const dashNow = { until: 'centerPanel/factory' }, dashNew = { spare: 'centerPanel/factory' };

export default {
  // dashboard
  ...dash('dash_upper', 'Dashboard, upper', { anchor: [-1.4, 0.9, -10.55], was: { dash_upper: [0, 0.32, -9.12] } }),
  ...dash('dash_lower', 'Dashboard, lower', { anchor: [-1.4, -1.108, -11.218], was: { dash_lower: [0, -1.42, -9.87] } }),
  ...dash('dash_crossbar', 'Dashboard crossbar'),
  ...dash('dash_glovebox', 'Glovebox', { anchor: [-3.3, -0.91, -10.63], specs: [['Hinge pins', '2']], was: { dash_glovebox: [-3.35, -1.45, -9.83] } }),
  ...dash('dash_airbag_door', 'Passenger airbag cover', { anchor: [-3.39, 0.15, -10.51], specs: [['Behind it', 'Passenger airbag']], was: { dash_airbag_door: [-3.12, 0.45, -9.61] } }),
  ...dash('dash_lower_panel', 'Lower panel', { anchor: [3.1, -1.36, -10.32], specs: [['Location', 'Under the steering column'], ['Screws', '1', 'check'], ['Also held by', 'Tabs and pins']], was: { dash_lower_panel: [3.74, -1.41, -9.84] } }),
  ...dash('dash_lower_panel_screw', 'Lower panel screw', { axis: [0, -0.95, -0.3], specs: [dashDriver, ['Quantity', '1', 'check'], ['Torque', 'No value given. Snug, by hand']], manual: [3119] }),
  ...dash('dash_hazard_switch', 'Hazard warning switch', { axis: dashOut, number: 'NC10-66-4H0', manual: [636] }),
  ...dash('dash_center_frame', 'Center panel frame', { anchor: [0.95, -1.211, -11.001], was: { dash_center_frame: [0, -1.36, -10.22] } }),
  // center panel
  ...dash('dash_center_panel_cut', 'Center panel, cut', { ...dashNow, anchor: [1.05, -0.83, -11.133], specs: [['Lower opening', 'Cut out for the transceiver'], ['Clips', '4 at the sides, 2 at the top'], ['Screws', '2, at the bottom']], was: { dash_center_panel_cut: [0, -1.41, -11.18] } }),
  ...dash('dash_center_panel', 'Center panel', { ...dashNew, replaces: ['dash_center_panel_cut'], number: 'NE45-55-210', anchor: [1.05, -0.83, -11.133], specs: [['Fits', '2004–2005 with turbo'], ['Clips', '4 at the sides, 2 at the top'], ['Clip number', 'J001-64-345', 'check'], ['Screws', '2, at the bottom']], was: { dash_center_panel: [0, -1.42, -11.19] } }),
  ...dash('dash_center_panel_screws', 'Center panel screws', { axis: dashOut, anchor: [0.72, -2.688, -11.505], specs: [dashDriver, ['Quantity', '2'], ['Location', 'Bottom edge, behind the console'], ['Torque', 'No value given. Snug, by hand']], manual: [4514], was: { dash_center_panel_screws: [0, -2.69, -11.42] } }),
  ...dash('dash_radio', 'Radio', { anchor: [0, -0.802, -11.241], specs: [['Make', 'Dual DCPA724W'], ['Size', 'Double DIN']], was: { dash_radio: [0.01, -0.84, -10.91] } }),
  ...dash('dash_radio_trim', 'Radio trim ring', { anchor: [0.93, -0.753, -11.251], specs: [['Held by', 'Clips', 'check']], was: { dash_radio_trim: [0, -0.8, -11.13] } }),
  ...dash('dash_radio_plug', 'Radio connectors', { specs: [['Quantity', '2', 'check'], ['Location', 'Behind the radio']] }),
  ...dash('dash_heater_panel', 'Heater control panel', { anchor: [0.3, -1.598, -11.378], specs: [['Location', 'Below the radio']], was: { dash_heater_panel: [0, -1.5, -10.68] } }),
  ...dash('dash_heater_covers', 'Heater panel end covers', { ...dashNew, anchor: [0.88, -1.667, -11.364], specs: [['Quantity', '2'], ['Location', 'Left and right end of the heater control panel'], ['Print material', 'ABS']], was: { dash_heater_covers: [0, -1.67, -11.31] } }),
  // passenger airbag switch and lighter
  ...dash('dash_airbag_switch', 'Passenger airbag switch', { ...dashNew, number: 'NC72-66-6H0', anchor: [0, -2.261, -11.514], specs: [['Fits', '2001–2005'], ['Also switches off', 'Passenger’s seat belt pretensioner'], ['Bulbs', '2'], ['Held by', 'Tabs']], was: { dash_airbag_switch: [0.25, -2.3, -11.12] } }),
  ...dash('dash_airbag_switch_key', 'Airbag switch key cylinder', { ...dashNew, axis: dashOut, specs: [['Turned with', 'Ignition key', 'check'], ['Positions', 'ON and OFF']] }),
  ...dash('dash_airbag_switch_plug', 'Airbag switch connector', { anchor: [0.12, -2.443, -10.688], specs: [['Places', '8'], ['Wires', '6'], ['Location', 'Behind the lower opening of the center panel', 'check']], was: { dash_airbag_switch_plug: [0.54, -1.87, -10.49] } }),
  ...dash('dash_lighter_socket', 'Cigarette lighter socket', { ...dashNew, number: 'F146-66-250', axis: dashOut, specs: [['Fuse', 'CIGAR, 20\u00a0A'], ['Light ring', 'N066-66-251', 'check']] }),
  ...dash('dash_lighter_plug', 'Cigarette lighter', { ...dashNew, axis: dashOut, specs: [['Sold with', 'The socket, F146-66-250']] }),
  ...dash('dash_lighter_connector', 'Cigarette lighter connector', { anchor: [-0.66, -2.348, -10.912], specs: [['Wires', '2, yellow and black'], ['Location', 'Behind the lower opening of the center panel', 'check']], was: { dash_lighter_connector: [-0.78, -1.82, -10.56] } }),
  // transceiver
  ...dash('dash_transceiver', 'Transceiver front panel', { ...dashNow, anchor: [0.02, -2.209, -11.606], specs: [['Make', 'Icom IC-706MKIIG'], ['Main unit', 'Somewhere else in the car', 'check']], was: { dash_transceiver: [0.02, -2.23, -11.48] } }),
  ...dash('dash_transceiver_bracket', 'Transceiver bracket', { ...dashNow, specs: [['Screws', '2', 'check']] }),
  ...dash('dash_transceiver_screws', 'Transceiver bracket screws', { ...dashNow, axis: dashOut, anchor: [0.33, -2.609, -11.419], specs: [['Tool', 'Phillips screwdriver', 'check'], ['Quantity', '2', 'check'], ['Torque', 'No value given. Snug, by hand']], was: { dash_transceiver_screws: [0.02, -2.63, -11.34] } }),
  ...dash('dash_transceiver_cable', 'Transceiver cable', { ...dashNow, specs: [['Runs to', 'Main unit of the transceiver', 'check']] }),
  // console
  ...dash('dash_console', 'Console', { anchor: [0.8, -2.51, -14.6], specs: [['Screws', '5'], ['Cup holders', '2, under the small lids']], was: { dash_console: [0, -2.97, -15.45] } }),
  ...dash('dash_tunnel', 'Console bracket'),
  ...dash('dash_shift_boot', 'Shift lever boot', { anchor: [0.27, -2.39, -12.93], was: { dash_shift_boot: [0, -2.46, -12.69] } }),
  ...dash('dash_shift_knob', 'Shift knob', { axis: [-0.037, 0.986, 0.165], specs: [['Fits on', 'Thread of the shift lever']] }),
  ...dash('dash_shift_lever', 'Shift lever', { nodes: ['dash_shift_lever', 'dash_shift_lever_plate'], anchor: [-0.01, -2.05, -12.19], was: { dash_shift_lever: [0, -3.12, -12.4] } }),
  ...dash('dash_shift_dust_boot', 'Shift lever dust boot', { anchor: [0.2, -3.75, -12.2], specs: [['Location', 'On the transmission, under the console']], number: 'M513-17-480A', was: { dash_shift_dust_boot: [0, -3.72, -12.4] } }),
  ...dash('dash_shift_lever_bolts', 'Shift lever bolts', { axis: [0, 1, 0], anchor: [0.275, -3.8, -12.19], specs: [['Quantity', '3'], ['Torque', '70–95 in-lb (7.9–10.7 N·m)']], manual: [2485], was: { dash_shift_lever_bolts: [0, -3.9, -12.43] } }),
  ...dash('dash_fuel_lever', 'Fuel door lever', { anchor: [0.094, -3.257, -18.05], specs: [['Location', 'In the storage box of the console, driver’s side', 'check'], ['To open', 'Lift the front of the lever']] }),
  ...dash('dash_trunk_lever', 'Trunk lever', { anchor: [-0.094, -3.257, -18.05], specs: [['Location', 'In the storage box of the console, passenger’s side', 'check'], ['To open', 'Lift the front of the lever']] }),
  ...dash('dash_opener_bracket', 'Release lever bracket', { anchor: [0.13, -3.36, -18.49], specs: [['Location', 'On the floor, under the console', 'check'], ['Bolts', '1']] }),
  ...dash('dash_opener_bolt', 'Release lever bracket bolt', { axis: [0, 0.4675, 0.884], specs: [['Quantity', '1'], ['Torque', 'No value given. Snug, by hand']] }),
  ...dash('dash_console_screws_bin', 'Console screws, storage box', { axis: [0, 1, 0], anchor: [0.36, -3.65, -17.3], specs: [dashDriver, ['Quantity', '2'], ['Location', 'Bottom of the storage box'], ['Torque', 'No value given. Snug, by hand']], was: { dash_console_screws_bin: [0, -3.7, -17.3] } }),
  ...dash('dash_console_screw_switch', 'Console screw, window switch', { axis: [0, 1, 0], specs: [dashDriver, ['Location', 'Under the power window switch'], ['Torque', 'No value given. Snug, by hand']] }),
  ...dash('dash_console_screw_side_l', 'Console screw, driver’s side', { axis: [1, 0, 0], specs: [dashDriver, ['Location', 'Front of the console'], ['Torque', 'No value given. Snug, by hand']] }),
  ...dash('dash_console_screw_side_r', 'Console screw, passenger’s side', { axis: [-1, 0, 0], specs: [dashDriver, ['Location', 'Front of the console'], ['Torque', 'No value given. Snug, by hand']] }),
  ...dash('dash_console_screw_cover_l', 'Screw cover, driver’s side', { axis: [1, 0, 0] }),
  ...dash('dash_console_screw_cover_r', 'Screw cover, passenger’s side', { axis: [-1, 0, 0] }),
};
