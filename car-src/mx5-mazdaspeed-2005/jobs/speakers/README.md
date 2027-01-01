# Silent windbreaker speakers

Job key `windbreakerSpeakers`, area cabin, file key `speakers`. Starts with checks (CHECKS.md format).

## Merge
- `jobs.js, safety.js, procedures.js, checks.js, parts.js, details.js`: snippets, each goes inside the object of the same file in `data/`.
- `speakers.glb.txt` to `model/`, and in `areas.js`: `speakers: { area: 'cabin', model: 'model/speakers.glb.txt' }`.
- Merge center-trim (`dash`) as well: `removeRadio`, `fitRadio` and the radio parts come from there. The job loads `speakers` and `dash`.
- Views on the dashboard here already include the 9 cm shift. Don't run shift.py on this job.
- next-tools/merge.py skips center-trim/parts.js as empty, because its lines start with `...dash(`. Without that file the app stops in data/parts.js. In my copy I only skip a file as empty if it also has no `...`.
- merge_test.py is the old test script with stand-ins for the radio steps. Don't use it.
- Model, joints and estimates: MODEL.md, anchors.json.

## Checks
1. fader to the rear: clear music = fine; quiet or nothing = 2
2. doors with the fader at the front: loud at lowest volume = 3 (radio out); normal = 4 (radio out); silent = 9
3. doorWires: radio speaker wires = speakerLevel; RCA = 4; none of these = none
4. rearWires: nothing = noRearSignal; radio speaker wires = rearSpeakerLevel; rear RCA = 5 (radio back in, bay open); none of these = none
5. power, 12 V at the 6-wire connector: yes = 7; no = 6
6. ground, same test against the body: 12 V = badGround; no = noSupply (advice only)
7. signal, AC volts: yes = 8 (end covers off); no = brokenSignal (advice only)
8. coils: both fine = badAmp; open = badSpeaker; none of these = none
9. fuse: burned = blownFuse; good = 10 (radio out)
10. turnOn, light green/black wire: 12 V = badRelay; 0 V = noTurnOn

## Facts from the manual
Pages 3607-3609 (wiring with Bose), 3036 and 6838 (connector places), 6837-6839 (audio relay). The unit has its own amplifier. Its 6-wire connector: blue/orange 12 V from the audio relay, black ground, blue/yellow, yellow, green/orange, green/black signal. Left and right inputs are joined inside the unit, so the fix uses one rear RCA channel on blue/yellow and yellow only. Radio connector: doors black, green, red, white; light green/black switches the relay; 20 A AUDIO fuse.

## Not confirmed (tagged "*" where the app states it)
Amplifier screw count (1 seen in a photo), 5 cover tabs, speaker size and 4 screws, amplifier number, RCA center and shield assignment, blue/white turn-on wire, exact place of relay and ground point, a few ohms for a good speaker. The cause on the owner's car is not confirmed either; speakerLevel is the most likely one.

## Tested, 2026-12-26, on garage-app/next of 06:12 UTC with center-trim merged and moved 9 cm
- check-data.mjs: all right. 10 checks, 9 causes with fix steps, 99 paths, longest 7, every end reached.
- shoot.mjs, split in four parts: 151 pictures, no TOO WIDE, no errors.
- 12 pictures along real paths: covers stay open and the radio stays out where it should.
- Not tested: with cluster, vents, conlock or seats loaded, dark mode, a real phone.
- Known: relay, ground point and fuse box aren't modeled, so those steps show the area without a label. When a radio check is opened on its own in shoot.mjs, the radio is still in the dash. On rearWires the sheet scrolls 13 px; all buttons are in view.
