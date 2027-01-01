// The fuse box and the OBD-II port under the driver's side of the dashboard: [name on the cover, object, amperage]
const list = {
  cabinEcuIg1: ['ECU-IG NO.1', 'ecu_ig_no1', '10 A'], cabinEcuIg2: ['ECU-IG NO.2', 'ecu_ig_no2', '10 A'], cabinGauge: ['GAUGE', 'gauge', '10 A'], cabinAc: ['A/C', 'ac', '10 A'], cabinWasher: ['WASHER', 'washer', '15 A'], cabinRearWip: ['RR WIP', 'rr_wip', '20 A'], cabinWip: ['WIP', 'wip', '30 A'], cabinMet: ['MET', 'met', '7.5 A'], cabinIgn: ['IGN', 'ign', '10 A'], cabinPanel: ['PANEL', 'panel', '10 A'], cabinTail: ['TAIL', 'tail', '10 A'],
  cabinSeatLeft: ['PWR SEAT FL', 'pwr_seat_fl', '30 A'], cabinObd: ['OBD', 'obd', '7.5 A'], cabinRearFog: ['RR FOG', 'rr_fog', '7.5 A'], cabinStop: ['STOP', 'stop', '10 A'], cabinDoorFrontRight: ['P FR DOOR', 'p_fr_door', '25 A'], cabinDoorFrontLeft: ['D FR DOOR', 'd_fr_door', '25 A'], cabinDoorRearRight: ['DOOR RR', 'door_rr', '25 A'], cabinDoorRearLeft: ['DOOR RL', 'door_rl', '25 A'], cabinRoof: ['S/ROOF', 's_roof', '30 A'],
  cabinCig: ['CIG', 'cig', '15 A'], cabinEcuAcc: ['ECU-ACC', 'ecu_acc', '10 A'], cabinOutlet: ['PWR OUTLET', 'pwr_outlet', '15 A'], cabinHeatRight: ['SEAT HTR FR', 'seat_htr_fr', '10 A'], cabinHeatLeft: ['SEAT HTR FL', 'seat_htr_fl', '10 A'], cabinDoorLock: ['DOOR NO.1', 'door_no1', '25 A'], cabinPsb: ['PSB', 'psb', '30 A'], cabinSeatRight: ['PWR SEAT FR', 'pwr_seat_fr', '30 A'], cabinDblLock: ['DBL LOCK', 'dbl_lock', '25 A'], cabinFrontFog: ['FR FOG', 'fr_fog', '7.5 A'],
};
export default {
  cabinFuseBox: { name: 'Fuse box under the dash', file: 'footwell', nodes: ['cabin_fuse_box'] },
  cabinFuseCover: { name: 'Cover of the fuse box under the dash', file: 'footwell', nodes: ['cabin_fuse_cover'] },
  ...Object.fromEntries(Object.entries(list).map(([id, [name, node, amps]]) => [id, { name: name + ' fuse', file: 'footwell', nodes: ['cabin_fuse_' + node], specs: [['Rating', amps]] }])),
  obdPort: { name: 'OBD-II port', file: 'footwell', nodes: ['obd_port'], specs: [['Pins', '16']] },
  obdPanel: { name: 'Panel around the OBD-II port', file: 'footwell', nodes: ['obd_panel'] },
  tireResetSwitch: { name: 'Tire pressure warning reset switch', file: 'footwell', nodes: ['tire_reset_switch'] },
};
