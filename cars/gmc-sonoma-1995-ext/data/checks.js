// Guided fault-finding checks for the 1995 GMC Sonoma Extended Cab (Mitchell 1995 wiring diagrams).
export default {
  hornDiag: {
    start: 'fuse2',
    steps: {
      fuse2: {
        part: 'fuseBlock',
        view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] },
        seeThrough: ['door'],
        area: 'cabin',
        do: 'Check interior Fuse 2 (HORN-DIM 20 A) on the left end of the dash. Also check if the dome light or power outlets work (all share fusible link D).',
        tools: ['testLight', 'flashlight'],
        ask: 'Is Fuse 2 intact and showing 12 V on both test tabs?',
        answers: [
          ['Yes, 12 V on both sides', 'relayFeed'],
          ['No, fuse is blown or dead', 'badFuse'],
        ],
      },
      relayFeed: {
        part: 'relayCenter',
        view: { from: [-4, 10.5, -13.5], at: [-4.8, 8.2, -7.8] },
        seeThrough: ['dashboard'],
        area: 'cabin',
        do: 'Open the access panel behind the glove box, pull the horn relay (GM 12077866), and probe socket pins C3 and C4 to body ground with a test light.',
        tools: ['testLight', 'flashlight'],
        ask: 'Do both C3 and C4 light the test light?',
        answers: [
          ['Yes, both have 12 V', 'columnGround'],
          ['No power at C3 or C4', 'openS210'],
        ],
      },
      columnGround: {
        part: 'relayCenter',
        view: { from: [-4, 10.5, -13.5], at: [-4.8, 8.2, -7.8] },
        seeThrough: ['dashboard'],
        area: 'cabin',
        do: 'Clip the test light to +12 V and probe relay socket pin A3 while a helper presses the steering wheel horn pad.',
        tools: ['testLight', 'helper'],
        ask: 'Does the test light illuminate when the horn pad is pressed?',
        answers: [
          ['Yes — column switch works', 'hornPower'],
          ['No — no ground from column', 'badColumn'],
        ],
      },
      hornPower: {
        part: 'horn',
        view: { from: [8, 11, 12], at: [5.6, 7.2, 5.75] },
        seeThrough: ['hood', 'headlight', 'grille'],
        area: 'bay',
        do: 'Reinstall (or swap) the horn relay and probe the dark green wire at the horn plug to battery negative while pressing the horn pad.',
        tools: ['testLight', 'helper'],
        ask: 'Does the dark green wire get 12 V when the horn is pressed?',
        answers: [
          ['Yes — power reaches the horns', 'badGroundOrHorn'],
          ['No — relay or DK GRN wire open', 'badRelay'],
        ],
      },
    },
    ends: {
      badFuse: {
        name: 'Fuse 2 or fusible link D fault',
        advice: ['Replace Fuse 2 (20 A). If both sides of Fuse 2 have 0 V and fuses 1, 7, and 13 are also dead, inspect fusible link D at the left rear engine-bay junction block.'],
      },
      openS210: {
        name: 'Open orange feed between Fuse 2 and relay center (splice S210)',
        advice: ['Trace the orange wire from Fuse 2 through splice S210 behind the instrument panel to relay center pins C3 and C4.'],
      },
      badColumn: {
        name: 'Steering column horn button, pin, or airbag coil open',
        part: 'steeringColumn',
        advice: ['Inspect the horn contact pin under the steering wheel, connector C206 pin A11 (black wire), and the steering column airbag clockspring coil (GM 26034560).'],
      },
      badRelay: {
        name: 'Faulty horn relay or open dark green wire',
        part: 'relayCenter',
        advice: ['Swap the horn relay with an identical Omron GM 12077866 relay in the relay center. If still 0 V at the horn plug, check connectors C200 C6, C104 A, and splice S145.'],
      },
      badGroundOrHorn: {
        name: 'Corroded radiator support ground (G108/G109) or seized horn',
        part: 'groundG108',
        procedures: ['cleanHornGrounds'],
        after: { ask: 'Do both horns sound cleanly after cleaning G108 and G109?', no: 'none' },
      },
      none: {
        name: 'Replace the horn assembly or inspect splice S145',
        advice: ['If 12 V reaches the dark green wire and G108/G109 are clean bare metal, bench-test each horn directly to 12 V and replace any failed horn.'],
      },
    },
  },

  blinkerDiag: {
    start: 'backupCheck',
    steps: {
      backupCheck: {
        part: 'taillight',
        view: { from: [13, 11, -52], at: [7.6, 8.5, -40.8] },
        area: 'bed',
        do: 'Key ON (engine off), foot on brake, shift to Reverse and check if the white backup lights come on (they share Fuse 16 TURN-B/U 15 A). Also check if 4-way hazards flash (separate Fuse 1 flasher).',
        tools: ['key', 'helper'],
        ask: 'Do the backup lights come on?',
        answers: [
          ['Yes — Fuse 16 feed is good', 'flasherCheck'],
          ['No — backup lights are dead too', 'badFuse16'],
        ],
      },
      flasherCheck: {
        part: 'convenienceCenter',
        view: { from: [0.3, 10.5, -14], at: [0.3, 7.8, -8] },
        seeThrough: ['dashboard'],
        area: 'cabin',
        do: 'Locate the convenience center behind the center of the dash and swap or test the turn signal flasher (pin E PNK input -> pin D PPL output).',
        tools: ['testLight', 'flashlight'],
        ask: 'Do turn signals work after swapping the turn flasher, or is 12 V present on pin D (PPL)?',
        answers: [
          ['Pin D (PPL) has flashing 12 V', 'c206Check'],
          ['No output from flasher despite 12 V on pin E (PNK)', 'badFlasher'],
        ],
      },
      c206Check: {
        part: 'multifunctionSwitch',
        area: 'cabin',
        do: 'Probe column connector C206 pin A2 (purple wire) with a test light with the key ON and turn stalk switched left or right.',
        tools: ['testLight', 'key', 'flashlight'],
        ask: 'Does flashing 12 V reach C206 pin A2?',
        answers: [
          ['Yes — fault is inside the column switch', 'badSwitch'],
          ['No — wire open between convenience center and C206', 'none'],
        ],
      },
    },
    ends: {
      badFuse16: {
        name: 'Fuse 16 (TURN-B/U 15 A) or ignition switch feed fault',
        part: 'fuseBlock',
        advice: ['Test both tabs of Fuse 16 (15 A) with the key in RUN. If both sides read 0 V, check fusible links B/C at the junction block and ignition switch RUN output.'],
      },
      badFlasher: {
        name: 'Failed turn signal flasher on convenience center',
        part: 'convenienceCenter',
        advice: ['Replace the turn signal flasher module plugged into the convenience center behind the center dash (hazards use a separate flasher).'],
      },
      badSwitch: {
        name: 'Multifunction switch or column housing fault',
        part: 'multifunctionSwitch',
        advice: ['Power reaches C206 pin A2, so the column multifunction switch or its mounting is at fault. Use the Steering column & multifunction switch job.'],
      },
      none: {
        name: 'Trace open purple wire or clean G117 cluster ground',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
      },
    },
  },

  wiperDiag: {
    start: 'fuse17',
    steps: {
      fuse17: {
        part: 'fuseBlock',
        view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] },
        seeThrough: ['door'],
        area: 'cabin',
        do: 'Turn key to ACC/RUN and probe both tabs of interior Fuse 17 (WIPER 25 A) with a test light.',
        tools: ['testLight', 'key'],
        ask: 'Does Fuse 17 show 12 V on both tabs?',
        answers: [
          ['Yes, 12 V on both sides', 'modulePower'],
          ['No, fuse blown or no feed', 'badFuse17'],
        ],
      },
      modulePower: {
        part: 'wiperMotor',
        view: { from: [3.5, 14, 2], at: [1.3, 9.5, -3.1] },
        seeThrough: ['hood'],
        area: 'bay',
        do: 'With the key in RUN, probe pin C (yellow wire) of the wiper module.',
        stuck: ['The connector is at the firewall. Clip the test light to battery negative.'],
        tools: ['testLight', 'key', 'flashlight'],
        ask: 'Does the test light come on?',
        answers: [
          ['Yes, the module gets 12 V', 'moduleGround'],
          ['No, the yellow wire is open', 'openYellow'],
        ],
      },
      moduleGround: {
        part: 'groundG117',
        view: { from: [-5, 14, 2], at: [-2, 7.5, -3.2] },
        seeThrough: ['hood', 'oilFillCap', 'valveCover'],
        area: 'bay',
        do: 'Clip the test light to +12 V and probe pin B (black wire) of the wiper motor module.',
        stuck: ['The black wire goes to ground G117, on the rear of the right cylinder head.'],
        tools: ['testLight', 'flashlight'],
        ask: 'Does the test light glow brightly on pin B?',
        answers: [
          ['No — weak or open ground', 'badG117'],
          ['Yes — ground is solid', 'none'],
        ],
      },
    },
    ends: {
      badFuse17: {
        name: 'Fuse 17 (WIPER 25 A) or ignition ACC/RUN feed',
        part: 'fuseBlock',
        advice: ['Replace Fuse 17 (25 A). If both tabs are dead in ACC/RUN, inspect fusible links B/C and the ignition switch.'],
      },
      openYellow: {
        name: 'Open yellow feed wire between Fuse 17 and wiper module pin C',
        part: 'wiperMotor',
        advice: ['Trace the yellow wire from Fuse 17 through the firewall bulkhead connector to wiper motor module pin C.'],
      },
      badG117: {
        name: 'Corroded ground G117 (rear of right cylinder head)',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
        after: { ask: 'Do the wipers run normally after cleaning G117?', no: 'none' },
      },
      none: {
        name: 'Inspect wiper pulse board or column switch (BRN low / PPL high)',
        part: 'wiperMotor',
        advice: ['With 12 V on pin C and a solid ground on pin B, probe pin E (BRN low) and pin D (PPL high) while moving the wiper stalk. If signals arrive, replace the wiper pulse board/motor; if not, check the column multifunction switch.'],
      },
    },
  },

  domeDiag: {
    start: 'domeFuse',
    steps: {
      domeFuse: {
        part: 'fuseBlock',
        view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] },
        seeThrough: ['door'],
        area: 'cabin',
        do: 'Check Fuse 2 (HORN-DIM 20 A) on the left dash fuse block. It supplies constant 12 V on the orange wire to the dome lamp and courtesy lamps.',
        tools: ['testLight', 'flashlight'],
        ask: 'Does Fuse 2 have 12 V on both sides?',
        answers: [
          ['Yes, 12 V on both sides', 'domePower'],
          ['No, blown or dead', 'badFuse2'],
        ],
      },
      domePower: {
        part: 'sunVisor',
        view: { from: [2, 12.5, -18], at: [3.5, 14, -10.8] },
        area: 'cabin',
        do: 'If the interior lights glow dimly, probe Pin A (ORG +12 V) and Pin B (BLK ground) at the driver visor, Pin C/D/A/B (ORG/YEL/WHT/BLK) at the rearview mirror, and white 10-pin connector C208 near the left A-pillar for water-leak green corrosion.',
        tools: ['testLight', 'flashlight'],
        ask: 'Is full 12 V present on the orange wire at the dome lamp and driver visor?',
        answers: [
          ['Yes — check shared BLK / switched WHT ground path', 'badGround'],
          ['No — corroded C208 connector or broken ORG splice', 'none'],
        ],
      },
    },
    ends: {
      badFuse2: {
        name: 'Fuse 2 (HORN-DIM 20 A) or fusible link D fault',
        part: 'fuseBlock',
        advice: ['Replace Fuse 2 (20 A) or test fusible link D at the engine-bay junction block.'],
      },
      badGround: {
        name: 'Door jamb switch, dimmer switch, or G117 dash ground bus',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
        after: { ask: 'Does the dome light work brightly with the doors open or dimmer clicked up?', no: 'none' },
      },
      none: {
        name: 'Inspect white 10-pin connector C208 at left A-pillar and door jamb switches',
        part: 'dashboard',
        advice: ['Cab water leaks frequently corrode connector C208 (white 10-pin near left A-pillar) and door jamb switches. Clean green corrosion and test jumpering the WHT wire to bare metal.'],
      },
    },
  },
};
