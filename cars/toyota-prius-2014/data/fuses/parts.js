// The engine room fuse box: [name on its cover, what stands there, amperage]. What each one protects is in details.js.
const list = {
  fuseHtr: ['HTR', 'htr', '50 A'], fuseRdi: ['RDI', 'rdi', '30 A'], fuseCds: ['CDS', 'cds', '30 A'], fuseEngWp: ['ENG W/P', 'eng_wp', '30 A'], fuseAbsMain2: ['ABS MAIN NO.2', 'abs_main_no2', '7.5 A'],
  fusePConMtr: ['P-CON MTR', 'p_con_mtr', '30 A'], fuseIgct: ['IGCT', 'igct', '30 A'], fuseDcdcS: ['DC/DC-S', 'dcdc_s', '5 A'], fusePConMain: ['P CON MAIN', 'p_con_main', '7.5 A'], fuseAm2: ['AM2', 'am2', '7.5 A'], fuseEcuB2: ['ECU-B2', 'ecu_b2', '7.5 A'], fuseEcuB3: ['ECU-B3', 'ecu_b3', '10 A'], fuseTurnHaz: ['TURN & HAZ', 'turn_haz', '10 A'], fuseEtcs: ['ETCS', 'etcs', '10 A'], fuseAbsMain1: ['ABS MAIN NO.1', 'abs_main_no1', '20 A'],
  fusePi2: ['P/I 2', 'pi_2', '40 A'], fuseAbsMtr1: ['ABS MTR 1', 'abs_mtr_1', '30 A'], fuseAbsMtr2: ['ABS MTR 2', 'abs_mtr_2', '30 A'], fuseHighMain: ['H-LP HI MAIN', 'h_lp_hi_main', '20 A'], fuseDrl: ['DRL', 'drl', '7.5 A'], fusePi1: ['P/I 1', 'pi_1', '60 A'], fuseEps: ['EPS', 'eps', '60 A'],
  fusePcu: ['PCU', 'pcu', '10 A'], fuseIgct2: ['IGCT NO.2', 'igct_no2', '10 A'], fuseMirHtr: ['MIR HTR', 'mir_htr', '10 A'], fuseRad1: ['RAD NO.1', 'rad_no1', '15 A'], fuseDome: ['DOME', 'dome', '10 A'], fuseEcuB: ['ECU-B', 'ecu_b', '7.5 A'], fuseHighLeft: ['H-LP LH HI', 'h_lp_lh_hi', '10 A'], fuseHighRight: ['H-LP RH HI', 'h_lp_rh_hi', '10 A'], fuseEfi2: ['EFI NO.2', 'efi_no2', '10 A'], fuseIgct3: ['IGCT NO.3', 'igct_no3', '10 A'],
  fuseEfiMain: ['EFI MAIN', 'efi_main', '20 A'], fuseBattFan: ['BATT FAN', 'batt_fan', '10 A'], fuseIg2: ['IG2', 'ig2', '20 A'],
};
const relays = { relayFan1: ['FAN NO.1', 'fan_no1'], relayFan2: ['FAN NO.2', 'fan_no2'], relayFan3: ['FAN NO.3', 'fan_no3'], relayPConMtr: ['P-CON MTR', 'p_con_mtr'], relayEngWp: ['ENG W/P', 'eng_wp'], relayDrl: ['DRL', 'drl'], relayDim: ['DIM/DRL', 'dim'], relayIgct: ['IGCT', 'igct'] };
// empty places: their circuits belong to equipment that this car doesn't have
const empty = { socketMayday: ['MAYDAY fuse', 'socket_mayday', '10 A'], socketAmp1: ['AMP NO.1 fuse', 'socket_amp_no1', '30 A'], socketAmp2: ['AMP NO.2 fuse', 'socket_amp_no2', '30 A'], socketLowLeft: ['H-LP LH LO fuse', 'socket_h_lp_lh_lo', '15 A'], socketLowRight: ['H-LP RH LO fuse', 'socket_h_lp_rh_lo', '15 A'], socketCleaner: ['H-LP CLN fuse', 'socket_h_lp_cln', '30 A'], socketHorn: ['S-HORN fuse', 'socket_s_horn', '10 A'], socketHornRelay: ['S-HORN relay', 'relay_s_horn'], socketLowRelay: ['H-LP relay', 'relay_h_lp'] };
const each = (from, make) => Object.fromEntries(Object.entries(from).map(([id, v]) => [id, { file: 'bay', ...make(...v) }]));

export default {
  fuseBoxCover: { name: 'Fuse box cover', file: 'bay', nodes: ['fuse_box_cover'] },
  jumpTerminalCover: { name: 'Jump start terminal cover', file: 'bay', nodes: ['jump_terminal_cover'] },
  jumpTerminal: { name: 'Jump start terminal', file: 'bay', nodes: ['jump_terminal'], specs: [['Polarity', 'Positive (+)']] },
  ...each(list, (name, node, amps) => ({ name: name + ' fuse', nodes: ['fuse_' + node], specs: [['Rating', amps]] })),
  ...each(relays, (name, node) => ({ name: name + ' relay', nodes: ['relay_' + node] })),
  ...each(empty, (name, node, amps) => ({ name: name + ' socket', nodes: [node], specs: [...(amps ? [['Rating', amps]] : []), ['Fitted', 'No']] })),
  fuseSpares: { name: 'Spare fuses', file: 'bay', nodes: ['fuse_spare_30', 'fuse_spare_10', 'fuse_spare_7_5'], specs: [['Ratings', '30 A, 10 A, 7.5 A']] },
  fusePuller: { name: 'Fuse puller', file: 'bay', nodes: ['fuse_puller'] },
  engineLug: { name: 'Bare metal block at the engine', file: 'bay', nodes: ['engine_lug'] },
  shortPin: { name: 'Short pin', file: 'bay', nodes: ['fuse_short_pin'] },
  relayBlock: { name: 'Integration relay', file: 'bay', nodes: ['relay_block'], specs: [['Name on the cover', 'P/I']] },
  converterCable: { name: 'DC/DC converter cable', file: 'bay', nodes: ['converter_cable'], specs: [['DC/DC fuse', '125 A']] },
  mainTerminalCover: { name: 'Main terminal cover', file: 'bay', nodes: ['main_terminal_cover'] },
  fuseBoxWires: { name: 'Fuse box wires', file: 'bay', nodes: ['fuse_box_wires'] },
};
