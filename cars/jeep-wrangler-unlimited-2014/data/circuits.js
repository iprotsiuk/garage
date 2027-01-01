// Factory-referenced wiring circuits for the 2014 Jeep Wrangler Unlimited (JK, 3.6L).
// Connector IDs, wire colors, gauges and ground codes come from the 2014 Wrangler Unlimited
// connector end views on lemon-manuals.la and TIPM fuses from the 2014 Owner's Manual.
// Physical 3D routing paths are estimates (no interior/bay scan yet).
export { colors } from '../../shared/wiring.js';

export default {
  powerDistribution: {
    name: 'Battery & TIPM main power distribution',
    system: 'Power & grounds',
    look: [-0.85, 0.75, 0.55],
    does: 'Battery positive feeds the Totally Integrated Power Module (TIPM) through fusible link F100A. J- and M-series fuses and PCB relays inside the TIPM distribute power to the engine, chassis, lamps and cabin.',
    legs: [
      {
        name: 'Battery + -> TIPM B+ (F100A)',
        path: [
          'battery',
          { node: 'wire_bat_pos', name: 'Fusible link F100A (A1 LB 08 / A801 RD/GY 04F)' },
          { node: 'tipm', name: 'TIPM (J13 60 A IOD main, J- & M-series fuses)' },
        ],
      },
      {
        name: 'Battery - -> G101 (G902A)',
        branch: true,
        path: [
          'battery',
          'wire_bat_neg',
          { node: 'ground_g101', name: 'G101 / G902A (Z902 BK 04F)' },
        ],
      },
    ],
  },

  groundDistribution: {
    name: 'Factory ground points (G101–G916A)',
    system: 'Power & grounds',
    look: [0.8, 0.85, -0.5],
    does: 'Main chassis grounds return engine bay, instrument panel and rear body loads back to the negative battery terminal. Inspect these lugs first when multiple circuits fail together.',
    legs: [
      {
        name: 'Engine bay grounds (G101, G904A, G905A, G907A)',
        path: ['battery', 'wire_bat_neg', 'ground_g101', 'wire_ground_bus', 'ground_g904', 'ground_g905', 'ground_g907'],
      },
      {
        name: 'Interior & IP grounds (G911A, G914A, G916A)',
        branch: true,
        path: ['ground_g907', 'wire_ground_bus', 'ground_g911', 'ground_g916', 'ground_g914'],
      },
      {
        name: 'Rear body grounds (G912A left, G812A right)',
        branch: true,
        path: ['ground_g914', 'wire_ground_bus', 'ground_g912', 'ground_g812'],
      },
    ],
  },

  startingCharging: {
    name: 'Starting & charging (3.6L)',
    system: 'Starting & charging',
    look: [-0.9, 0.75, 0.45],
    does: 'Heavy B+ cable A0 feeds the starter directly from the battery. Fuse J17 (40 A) and starter relay D879 energize the solenoid on T750 (YL/GY). The alternator charges through A801 (RD/GY) under PCM regulation.',
    legs: [
      {
        name: 'Cranking: Battery -> Starter B+ & solenoid',
        path: [
          'battery',
          { node: 'wire_starter_bplus', name: 'A0 RD 04F starter feed' },
          { node: 'starter_motor', name: 'Starter motor (D6637A B+)' },
        ],
      },
      {
        name: 'Starter relay control (TIPM J17 / D879)',
        branch: true,
        path: [
          'tipm',
          { node: 'wire_starter_sol', name: 'T750 YL/GY 12 ga' },
          { node: 'starter_motor', name: 'Solenoid trigger (D6637B)' },
        ],
      },
      {
        name: 'Charging: Alternator -> Battery & PCM control',
        path: [
          { node: 'alternator', name: 'Generator C1 (D3000A)' },
          { node: 'wire_alt_bplus', name: 'A801 RD/GY 04F' },
          'battery',
        ],
      },
      {
        name: 'Alternator field/sense -> PCM',
        branch: true,
        path: [
          { node: 'alternator', name: 'Generator C2 (D3000B)' },
          { node: 'wire_alt_ctrl', name: 'K20 BR/GY & A804 RD/VT 18 ga' },
          'pcm',
        ],
      },
    ],
  },

  headlights: {
    name: 'Headlights (low & high beams)',
    system: 'Lighting',
    look: [0.5, 0.4, 1.0],
    does: 'The TIPM drives left and right round 7-inch headlamps directly over dedicated low- and high-beam wires without separate underhood headlamp relays.',
    legs: [
      {
        name: 'Left headlamp (D4539A)',
        path: [
          'tipm',
          { node: 'wire_headlight_l', name: 'L43 WT/DB (low), L33 WT/LG (high)' },
          { node: 'headlight', name: 'Left headlamp (D4539A, return L911 BK/LB)' },
        ],
      },
      {
        name: 'Right headlamp (D4540A)',
        branch: true,
        path: [
          'tipm',
          { node: 'wire_headlight_r', name: 'L44 WT/OR (low), L34 WT/GY (high)' },
          { node: 'headlight_r', name: 'Right headlamp (D4540A, return L910 BK/LG)' },
        ],
      },
    ],
  },

  fogAndTurnFront: {
    name: 'Front fog lamps, park/turn & side markers',
    system: 'Lighting',
    look: [0.6, 0.35, 1.0],
    does: 'TIPM drivers feed bumper fog lamps (grounded at G905A) and front grille turn/park and flare marker lamps (grounded at G904A).',
    legs: [
      {
        name: 'Left & right fog lamps (D4531A, D4532A)',
        path: ['tipm', { node: 'wire_fog_l', name: 'L89 WT/YL 18 ga' }, 'front_bumper', 'ground_g905'],
      },
      {
        name: 'Right fog branch',
        branch: true,
        path: ['tipm', { node: 'wire_fog_r', name: 'L90 WT/OR 18 ga' }, 'front_bumper'],
      },
      {
        name: 'Left front park/turn & marker (D4555A, D4571)',
        path: ['tipm', { node: 'wire_turn_front_l', name: 'L61 WT/LG, L161 WT/GY' }, 'turn_signal', 'ground_g904'],
      },
      {
        name: 'Right front park/turn & marker (D4557A, D4572)',
        branch: true,
        path: ['tipm', { node: 'wire_turn_front_r', name: 'L60 WT/TN, L160 WT/PK' }, 'turn_signal_r'],
      },
    ],
  },

  rearLighting: {
    name: 'Taillights, brake lights (CHMSL) & license lamp',
    system: 'Lighting',
    look: [0.65, 0.5, -1.0],
    does: 'Rear lighting runs through both door sills from the TIPM. Fuses M1 (CHMSL/stop), M17 (left tail/license), M18 (right tail) and M31 (backup) protect the lamps. Left rear loads ground at G912A; right taillight grounds at G812A.',
    legs: [
      {
        name: 'Left rear harness (D6641A)',
        path: [
          'tipm',
          { node: 'wire_rear_body_l', name: 'L17 WT/OR (park), L63 WT/DG (turn), L1 WT/GY (rev)' },
          { node: 'taillight', name: 'Left taillight (D6641A)' },
          'ground_g912',
        ],
      },
      {
        name: 'License lamp & CHMSL branches (D4544, D4509A)',
        branch: true,
        path: [
          'taillight',
          { node: 'wire_rear_branches_l', name: 'L217 WT/VT (license), L51 WT/BR (CHMSL)' },
          'license_lamp',
          'chmsl_lamp',
        ],
      },
      {
        name: 'Right rear harness (D6642A)',
        path: [
          'tipm',
          { node: 'wire_rear_body_r', name: 'L217 WT/VT (park), L62 WT/YL (turn), L1 WT/GY (rev)' },
          { node: 'taillight_r', name: 'Right taillight (D6642A)' },
          'ground_g812',
        ],
      },
      {
        name: 'Stop lamp switch signal (D2293A)',
        path: [
          { node: 'stop_lamp_switch', name: 'Stop lamp switch (D2293A, A108 LG/RD)' },
          { node: 'wire_stop_switch', name: 'B15 DG/WT, L51 WT/TN' },
          'ground_g914',
        ],
      },
    ],
  },

  coolingFan: {
    name: 'Radiator cooling fan',
    system: 'Engine & chassis',
    look: [0.35, 0.45, 1.0],
    does: 'Fed by 60 A fuse J19 through heavy 08F red wire A924. Fan speed is controlled over K175 (BR/LB) and N173/N23 circuits and grounds at G904A.',
    legs: [
      {
        path: [
          { node: 'tipm', name: 'TIPM fuse J19 (60 A) / relays D838, D812A' },
          { node: 'wire_rad_fan', name: 'A924 RD 08F & K175 BR/LB 18 ga' },
          { node: 'radiator_fan', name: 'Fan module D3022A / fan D6632A' },
          'ground_g904',
        ],
      },
    ],
  },

  fuelPump: {
    name: 'Fuel pump & level sender',
    system: 'Engine & chassis',
    look: [-0.85, 0.3, -0.5],
    does: 'Fuel pump relay D823 (fuses M25 20 A / M37 10 A) feeds the in-tank pump module over N1 (DB/OR) and returns to G905A.',
    legs: [
      {
        path: [
          { node: 'tipm', name: 'TIPM fuse M25 (20 A) / relay D823' },
          { node: 'wire_fuel_pump', name: 'N1 DB/OR 16 ga, F342 BR/WT, K365 DB/BR' },
          { node: 'fuel_pump_module', name: 'Fuel pump module (D6602A / D3014)' },
          'ground_g905',
        ],
      },
    ],
  },

  canBusAndAbs: {
    name: 'CAN-C data bus, ABS/ESC & OBD-II DLC',
    system: 'Engine & chassis',
    look: [0.7, 0.75, 0.3],
    does: 'Twisted CAN-C bus wires (D64/D65, D71/D72) link the PCM, ABS module, instrument cluster (CCN) and OBD-II port (D7405A, pins 6/14). ABS high-current feeds come from J6 (40 A) and J7 (30 A).',
    legs: [
      {
        name: 'CAN-C & CAN-IHS backbone',
        path: ['pcm', { node: 'wire_can_c', name: 'CAN-C D64/D65 & D71/D72, IHS D264/D265' }, 'radio_unit', 'cluster_ccn', 'dlc_port', 'ground_g914'],
      },
      {
        name: 'ABS module power & bus branch (D3863A)',
        branch: true,
        path: ['tipm', { node: 'wire_abs_power', name: 'A107 TN/RD (J6 40 A), A111 DG/RD (J7 30 A)' }, 'abs_module', 'wire_can_abs', 'ground_g907'],
      },
    ],
  },

  wipersAndWasher: {
    name: 'Front & rear wipers and washer pump',
    system: 'Wipers, horn & HVAC',
    look: [0.5, 0.8, 0.55],
    does: 'Front wiper uses fuses J20 (30 A) and M30 (15 A), washer pump uses J21 (20 A), and the rear hardtop wiper uses M24 (25 A).',
    legs: [
      {
        name: 'Front wiper motor (D3044A)',
        path: ['tipm', { node: 'wire_wiper_front', name: 'W3 BR/LB, W4 BR/OR, W7 BR/GY' }, 'wiper_front_motor', 'ground_g905'],
      },
      {
        name: 'Washer pump (D3038A)',
        branch: true,
        path: ['tipm', { node: 'wire_washer_pump', name: 'W10 BR (front), W20 BR/YL (rear)' }, 'washer_pump'],
      },
      {
        name: 'Rear liftglass wiper (D3045)',
        path: ['tipm', { node: 'wire_rear_branches_l', name: 'W13 BR/LG, W17 BR/DB' }, 'wiper_rear_motor', 'ground_g912'],
      },
    ],
  },

  hornCircuit: {
    name: 'Horns (Horn 1 & Horn 2)',
    system: 'Wipers, horn & HVAC',
    look: [-0.45, 0.4, 1.0],
    does: 'Separate 10 A fuses M22 (right) and M23 (left) feed the dual horns behind the front grille on X21 (GY/YL) and X22 (GY/LB).',
    legs: [
      {
        path: ['tipm', { node: 'wire_horn', name: 'X21 GY/YL & X22 GY/LB 20 ga' }, 'horn_unit'],
      },
    ],
  },

  hvacBlower: {
    name: 'HVAC blower motor (PWM)',
    system: 'Wipers, horn & HVAC',
    look: [-0.7, 0.7, -0.35],
    does: 'Fuse J15 (40 A) feeds the cabin blower motor over 12 ga dark blue wire C7 with PWM speed control on C56 (DG/WT), grounded at G911A.',
    legs: [
      {
        path: ['tipm', { node: 'wire_blower_hvac', name: 'C7 DB 12 ga, C56 DG/WT 18 ga' }, 'blower_motor', 'ground_g911'],
      },
    ],
  },

  radioAndSpeakers: {
    name: 'Radio & four speakers',
    system: 'Interior, doors & audio',
    look: [0.55, 0.8, -0.45],
    does: 'Fuse M10 (15 A IOD) powers the radio head unit (pin 1 YL/RD 14 ga; optional amplifier uses M12 30 A). Front and sport-bar speakers are wired directly from Radio C2 (D3843B).',
    legs: [
      {
        name: 'Radio power & ground',
        path: ['tipm', { node: 'wire_radio_power', name: 'A116 YL/RD 14 ga (M10 15 A IOD)' }, 'radio_unit', 'ground_g916'],
      },
      {
        name: 'Front door/dash speakers',
        branch: true,
        path: ['radio_unit', 'wire_speakers_front', 'door_speaker_l'],
      },
      {
        name: 'Right front speaker',
        branch: true,
        path: ['radio_unit', 'wire_speakers_front_r', 'door_speaker_r'],
      },
      {
        name: 'Sport-bar overhead speakers (X205/X295, X206/X296)',
        branch: true,
        path: ['radio_unit', 'wire_speakers_rear', 'rear_speaker_l'],
      },
      {
        name: 'Right sport-bar speaker',
        branch: true,
        path: ['radio_unit', 'wire_speakers_rear_r', 'rear_speaker_r'],
      },
    ],
  },

  interiorDome: {
    name: 'Dome & reading lamp',
    system: 'Interior, doors & audio',
    look: [0.7, 0.85, -0.65],
    does: 'The Cabin Compartment Node (CCN) drives the overhead sport-bar courtesy and reading lamps on fuse M20 (15 A), returning to left rear ground G912A.',
    legs: [
      {
        path: ['cluster_ccn', { node: 'wire_dome', name: 'M24 YL/WT (courtesy), M27 YL/LB (reading)' }, 'dome_lamp', 'ground_g912'],
      },
    ],
  },

  powerWindows: {
    name: 'Power windows (4 doors)',
    system: 'Interior, doors & audio',
    look: [0.85, 0.65, -0.45],
    does: 'Driver and passenger door circuits are protected by J4 (25 A), J5 (25 A) and M26 (10 A). Window motors D3040A–D3043A sit inside each removable door.',
    legs: [
      {
        name: 'Driver side (D3040A front, D3042A rear)',
        path: ['wire_windows_l', 'window_motor_lf', 'window_motor_lr'],
      },
      {
        name: 'Passenger side (D3041A front, D3043A rear)',
        path: ['wire_windows_r', 'window_motor_rf', 'window_motor_rr'],
      },
    ],
  },
};
