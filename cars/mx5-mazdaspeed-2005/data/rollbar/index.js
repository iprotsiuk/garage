// The roll bar as a mod: its place on the car, its parts, and the job that installs it.
// The passenger's side mirrors the driver's side in the model (node name + _r). `both...` parts are the same thing on both sides, for steps that do both at once.
import brakes from '../brake-fluid/procedures.js';

const file = 'rollbar', spare = 'rollBar/m2sport', now = { file, spare }, check = 'check';
const both = (name, file, nodes, more) => ({ name, file, nodes: nodes.flatMap(n => [n, n + '_r']), hidden: true, ...more });
const mine = (name, node, more) => ({ name, ...now, nodes: ['rollbar_' + node], ...more });
const seat = ['seat_back', 'seat_hinge_bolt', 'seat_hinge_cover', 'seat_recliner', 'seat_recliner_bolts', 'seat_recliner_knuckle', 'seat_recliner_knuckle_screw'];
const seatBase = ['seat_cushion', 'seat_frame', 'seat_frame_bolts', 'seat_recliner_lever', 'seat_recliner_cover', 'seat_recliner_cover_screw', 'belt_buckle', 'belt_buckle_bolt'];
// the seats stand `forward` of where the model has them, with the backs turned `deg` more upright
const seats = (forward, deg, bases = ['bothSeatBases'], backs = ['bothSeatBacks']) => [{ parts: bases, move: [0, 0, forward] }, { parts: backs, pivot: [0, -3.475, -16.7], axis: [1, 0, 0], deg, move: [0, 0, forward] }];
const clear = [0, 10.1]; // the seats slide as before, and the headrest just reaches the padding
const seatIds = nodes => nodes.map(n => n.replace(/_(\w)/g, (_, c) => c.toUpperCase())); // seat_back -> seatBack

const windbreaker = ['housing', 'lid', 'net', 'net_strap', 'amp_cover', 'amp', 'amp_screw', 'amp_plug', 'harness', 'connector', ...['L', 'R'].flatMap(s => ['grille', 'driver', 'plug', 'end_cover', 'bracket', 'bracket_bolts', 'body_bolts'].map(n => `${n}_${s}`))].map(n => 'speaker_' + n);
const inHand = windbreaker.filter(id => !/body_bolts|amp_cover|end_cover/.test(id)); // what is still on it when it is lifted out
const carPlug = ['speaker_car_connector', 'speaker_car_harness'];

const parts = {
  rollBar: { name: 'Roll bar', number: '9S2D', ...now, nodes: ['rollbar'], anchor: [0, 3.81, -19.8], specs: [['Maker', 'Hard Dog'], ['Model', 'M2 Sport, double diagonals'], ['Tube', '1.5 in, 0.120 in wall'], ['Height', '19 in above the shelf'], ['Gap to the head', '2–6 in, stock seat', check]], was: { rollBar: [0, 0.11, -21.21] } },
  rollBarPadding: { name: 'Roll bar padding', ...now, nodes: ['rollbar_padding'], anchor: [0, 4.15, -19.8], specs: [['For', '1.5 in tube'], ['Sold', 'Separately from the bar']] },
  rollBarFrontBolts: mine('Front foot bolts', 'front_bolts', { axis: [0, 0, 1], specs: [['Size', '3/8 × 1.25 in'], ['Quantity', '3 per side'], ['Torque', '33 ft-lb (45 N·m)']] }),
  rollBarFrontNuts: mine('Front foot nuts', 'front_nuts', { axis: [0, 0, -1], specs: [['Size', '3/8 in, flanged lock nut'], ['Quantity', '3 per side']] }),
  rollBarFrontPlates: mine('Front back-up plate', 'front_backup', { specs: [['Shape', 'Bent'], ['Quantity', '1 per side']] }),
  rollBarRearBolts: mine('Rear foot bolts', 'rear_bolts', { axis: [0, 1, 0], specs: [['Size', '3/8 × 1.25 in'], ['Quantity', '3 per side'], ['Torque', '33 ft-lb (45 N·m)']] }),
  rollBarRearNuts: mine('Rear foot nuts', 'rear_nuts', { axis: [0, -1, 0], specs: [['Size', '3/8 in, flanged lock nut'], ['Quantity', '3 per side']] }),
  rollBarRearPlates: mine('Rear back-up plate', 'rear_backup', { specs: [['Shape', 'Flat'], ['Quantity', '1 per side']] }),
  rollBarTowerBolts: mine('Upper plate bolt', 'tower_bolt', { axis: [0, 1, 0], specs: [['Size', '7/16 × 2.25 in'], ['Quantity', '1 per side'], ['Torque', '40 ft-lb (54 N·m)']] }),
  rollBarTowerSpacers: mine('Upper plate spacer', 'tower_spacer', { specs: [['Quantity', '1 per side'], ['Place', 'Under the plate']] }),
  rollBarTowerCaps: mine('Upper plate bolt cap', 'tower_cap'),
  rollBarReelBolts: mine('Belt reel bolt', 'reel_bolt', { axis: [-1, 0, 0], specs: [['Size', '7/16 × 1.25 in'], ['Quantity', '1 per side'], ['Torque', '40 ft-lb (54 N·m)']] }),
  rollBarGuideBolts: mine('Belt guide bolt', 'guide_bolt', { axis: [0, 1, 0], specs: [['Size', '3/8 × 1 in, grade 8'], ['Quantity', '1 per side'], ['Torque', '20 ft-lb (27 N·m)']] }),
  rollBarGuideCaps: mine('Belt guide bolt cap', 'guide_cap'),
  // the car's own parts, changed for the bar
  rollBarGuides: mine('Seat belt guide', 'belt_guide', { replaces: ['beltGuide'], specs: [['Changed', 'Web filed at the side, bolted to the roll bar']] }),
  rollBarBelts: mine('Seat belt', 'belt_webbing', { replaces: ['beltWebbing'] }),
  rollBarTongues: mine('Belt tongue', 'belt_tongue', { replaces: ['beltTongue'] }),
  rollBarBezels: mine('Belt slot bezel', 'belt_bezel', { replaces: ['beltBezel'], specs: [['Changed', 'Rear end cut off']] }),
  rollBarTrimFront: mine('Quarter trim, front piece', 'trim_front', { replaces: ['quarterTrim'], specs: [['Changed', 'Cut in two at the roll bar']] }),
  rollBarTrimRear: mine('Quarter trim, rear piece', 'trim_rear', { specs: [['Changed', 'Cut in two at the roll bar']] }),
  rollBarMat: { name: 'Rear end mat', ...now, nodes: ['rollbar_rear_mat'], replaces: ['rearEndMat'], specs: [['Changed', 'Cut out around the front feet']] },
  rollBarTankCover: { name: 'Fuel tank cover', ...now, nodes: ['rollbar_tank_cover'], replaces: ['fuelTankCover'], anchor: [-2.4, -1.4, -21.2], specs: [['Changed', 'Notched on both sides for the rear braces']], was: { rollBarTankCover: [0, -1.5, -21.28] } },
  // both sides at once
  bothSeatBases: both('Both seat cushions', 'interior', seatBase),
  bothSeatBacks: both('Both seat backs', 'interior', seat),
  bothScuffPlates: both('Both scuff plates', 'interior', ['trim_scuff_plate']),
  bothSeamingWelts: both('Both rear seaming welts', 'interior', ['trim_seaming_welt']),
  bothAnchorCovers: both('Both belt guide covers', 'interior', ['belt_anchor_cover']),
  bothUpperBolts: both('Both upper belt anchor bolts', 'interior', ['belt_upper_bolt']),
  bothGuides: both('Both belt guides', 'interior', ['belt_guide', 'belt_webbing', 'belt_tongue']),
  bothBezels: both('Both belt slot bezels', 'interior', ['belt_bezel']),
  bothTrimFasteners: both('Fasteners of both quarter trims', 'interior', ['trim_quarter_bolt', 'trim_quarter_fastener', 'trim_quarter_cover']),
  bothQuarterTrims: both('Both quarter trims', 'interior', ['trim_quarter']),
  bothRetractorBolts: both('Both retractor bolts', 'interior', ['belt_retractor_bolt']),
  bothRetractorScrews: both('Both retractor screws', 'interior', ['belt_retractor_screw']),
  ...Object.fromEntries(Object.entries({
    ReelBolts: ['reel_bolt'], Towers: ['tower_bolt', 'tower_spacer'], Caps: ['tower_cap', 'guide_cap'], Guides: ['belt_guide', 'guide_bolt', 'belt_webbing', 'belt_tongue'],
    RearBolts: ['rear_bolts'], RearPlates: ['rear_backup', 'rear_nuts'], FrontBolts: ['front_bolts'], FrontPlates: ['front_backup', 'front_nuts'],
    TrimFronts: ['trim_front'], TrimRears: ['trim_rear'], Bezels: ['belt_bezel'],
  }).map(([k, nodes]) => ['bothBar' + k, both('Roll bar, both sides', file, nodes.map(n => 'rollbar_' + n), { spare })])),
};

const details = {
  rollBar: { does: 'Holds up the car if it rolls over, and stiffens the body. In the stock seat your head is about as high as the bar, so it can’t keep every hit off your head.' },
  rollBarPadding: { does: 'Softens light bumps against the bar. It doesn’t make the bar safe for a bare head in a hard crash.' },
  rollBarFrontBolts: { does: 'Hold the front foot of the roll bar to the panel behind the seats.' },
  rollBarFrontNuts: { does: 'Hold the front foot bolts from the wheel arch.' },
  rollBarFrontPlates: { does: 'Spreads the load of the front foot over the body panel. Sits in the wheel arch.' },
  rollBarRearBolts: { does: 'Hold the rear foot of the roll bar to the body, next to the fuel tank.' },
  rollBarRearNuts: { does: 'Hold the rear foot bolts from the wheel arch.' },
  rollBarRearPlates: { does: 'Spreads the load of the rear foot over the body panel. Sits in the wheel arch, tight against the frame rail.' },
  rollBarTowerBolts: { does: 'Holds the roll bar to the top of the belt tower. It takes the place of the upper belt anchor bolt.' },
  rollBarTowerSpacers: { does: 'Fills the gap between the belt tower and the plate of the roll bar.' },
  rollBarTowerCaps: { does: 'Covers the head of the upper plate bolt.' },
  rollBarReelBolts: { does: 'Holds the roll bar and the belt retractor to the body. It takes the place of the retractor bolt and its spacer.' },
  rollBarGuideBolts: { does: 'Holds the seat belt guide on the roll bar.' },
  rollBarGuideCaps: { does: 'Covers the head of the belt guide bolt.' },
  rollBarGuides: { does: 'Turns the belt from the retractor toward the shoulder. With the roll bar it sits on the bar, not on the belt tower.' },
  rollBarBelts: { does: 'Holds the occupant in a crash. Runs from the retractor over the guide on the roll bar to the lower anchor.' },
  rollBarTongues: { does: 'Clicks into the buckle.' },
  rollBarBezels: { does: 'Frames the slot the belt leaves the trim through.' },
  rollBarTrimFront: { does: 'Covers the belt tower in front of the roll bar.' },
  rollBarTrimRear: { does: 'Covers the belt tower behind the roll bar.' },
  rollBarMat: { does: 'Covers the panel behind the seats.' },
  rollBarTankCover: { does: 'Closes the shelf over the fuel tank, with a notch for each rear brace.' },
};

const safety = {
  barTank: 'The fuel tank is right under the shelf. Keep it covered and a fire extinguisher within reach while you drill. Before every hole, look where the drill comes out. Don’t grind near the open tank bay. Stop and air out the car if you smell fuel.',
  barGlasses: 'Wear safety glasses when you drill, cut, file or grind.',
  barBelts: 'The seat belt retractors hold a small explosive charge. Disconnect the battery, wait more than 1 minute, and never hit, heat or grind a retractor.',
  barHelper: 'Lift the bar in with a helper. It is heavy and scratches paint and trim.',
  barHead: 'In the stock seat your head is about as high as the bar, and the windshield frame can bend. So the bar may not keep your head off the ground in a rollover. Neither the bar nor its padding makes a bare head safe in a hard crash.',
};

// ---- views
const V = (from, at) => ({ from, at });
const see = {
  cabin: V([8.5, 7.0, -13.2], [0, 0.6, -20.3]), tower: V([2.2, 2.7, -17.2], [6, 0.7, -20.7]), trim: V([1.4, 1.2, -15.0], [6.4, -1.9, -19.2]), door: V([13.5, 1.8, -13.5], [6.6, -2.2, -17.6]),
  shelf: V([0.5, 5.4, -15.2], [0.2, -1.5, -21.2]), reel: V([2.4, 0.2, -16.6], [6.4, -1.8, -20.6]), barReel: V([3.6, -1.3, -17.7], [6.4, -2.05, -20.6]), slot: V([3.4, 3.0, -23.5], [6.0, 0.66, -20.6]), guide: V([2.4, 2.6, -18.0], [4.9, 0.9, -20.4]),
  rearFoot: V([2.6, 1.6, -19.4], [4.9, -1.8, -22.4]), frontFoot: V([2.6, -1.4, -15.8], [6.0, -2.8, -20.0]), rearUnder: V([10.4, -5.2, -20.6], [4.9, -1.95, -22.45]), frontUnder: V([10.2, -4.4, -24.4], [6.1, -2.9, -20.2]),
  seat: V([-3.2, 2.2, -11.5], [3.9, -1.9, -16.0]), head: V([9.5, 3.6, -14.5], [3.8, 2.0, -19.4]), beltline: V([9.6, 3.4, -16.2], [6.4, 0.3, -19.2]), top: { ...V([9, 10.5, -2.5], [0, 3, -17]), wide: true },
};
const each = ['Do it', 'On both sides'], hand = [], sheet = ['Sheet in the box', 'If its torque differs, use that one'];
const soft = ['softTop', 'softTopWindow'], arch = ['rearWheelhouse', 'rearWheelhouseR'], pillars = ['rearPillar', 'rearPillarR'], seatFaint = seatIds([...seat, ...seatBase]), wells = ['softTopWell', 'softTopWellR', 'quarterTrimCover', 'quarterTrim'];
const rear = p => brakes[p].steps.filter(s => s.part.endsWith('Rear')); // the wheel steps of the brake fluid job, rear wheels only
const up = [[0, 0.3, 0], [0, 2.2, 0]], trimOut = [[-0.3, 0, 0], [-0.8, 2.0, -0.8]], weltOut = [[-0.2, 0.1, 0], [-0.4, 1.8, 0]], forward = [[0, 0, 0.3], [0, 0, 1.6]], outboard = [[0.2, -0.3, 0], [2.2, -1.2, 0]];

const procedures = {
  barStart: {
    name: 'Get ready', safety: ['barGlasses', 'barHelper'],
    steps: [
      { do: 'Lay out the kit and count it.', tools: hand, specs: [['Feet', '12 bolts, 12 nuts, 12 washers, 4 plates'], ['Belt towers', '2 bolts, 2 spacers, 2 caps'], ['Retractors', '2 bolts'], ['Belt guides', '2 bolts, 2 nuts, 4 washers, 2 bushings, 2 caps']],
        view: { from: [27, 19, 24], at: [1, -3, -10], wide: true }, stuck: ['Two of the plates are bent, for the front. The flat ones go to the rear.', 'Read the maker’s sheet once before you start. If it differs from these steps, follow the sheet.', 'Don’t drill anything until every part is there.'] },
      { part: 'seatBack', with: ['seatCushion'], side: 'driver', do: 'Slide both seats all the way forward and tilt the backs forward.', tools: hand, specs: [each], view: see.head, pose: seats(1.1, 14),
        stuck: ['With the seats out you have much more room. Each is held by 4 bolts, 28–38 ft-lb (38–51 N·m). First disconnect the battery and wait more than 1 minute, then unplug the buckle switch.'], was: { seatBack: [3.73, -0.27, -18.25] } },
    ],
  },
  barWindbreaker: {
    name: 'Take out the windbreaker', safety: [],
    steps: [
      { part: 'speaker_body_bolts_L', do: 'Remove the 2 mounting bolts at the driver’s end.', tools: ['socket10?', 'ratchet', 'extension'], specs: [['Quantity', '2', check]], view: V([3.2, 2.4, -23.6], [5.4, -0.6, -20.9]), seeThrough: wells, stuck: ['The bracket stays on the windbreaker.'], removes: ['speaker_body_bolts_L'], was: { speaker_body_bolts_L: [5.6, -0.55, -20.88] } },
      { part: 'speaker_body_bolts_R', do: 'Remove the 2 mounting bolts at the passenger’s end.', tools: ['socket10?', 'ratchet', 'extension'], specs: [['Quantity', '2', check]], view: V([-3.2, 2.4, -23.6], [-5.4, -0.6, -20.9]), seeThrough: wells, stuck: ['Hold the windbreaker as the last bolt comes out.'], removes: ['speaker_body_bolts_R'], was: { speaker_body_bolts_R: [-5.6, -0.55, -20.88] } },
      { part: 'speaker_housing', with: inHand.slice(1), do: 'Lift the windbreaker out.', tools: hand, specs: [['Goes back in', 'No, not with its speakers']], view: see.cabin, seeThrough: seatFaint, motion: { kind: 'pull', out: [[0, 0.3, 0], [0, 2.0, -1.0]] }, removes: inHand,
        stuck: ['Keep it with its bolts and covers in one box, in case the roll bar ever comes out.'], was: { speaker_housing: [0, -0.02, -20.71] } },
      { part: 'speaker_car_connector', with: ['speaker_car_harness'], do: 'Wrap the car’s connector in tape and tuck it under the edge of the shelf.', tools: ['tape'], specs: [['Must not', 'Touch metal or lie where the bar goes']], view: V([1.6, 2.4, -17.6], [-0.4, -0.9, -20.6]), stuck: ['The wires still have power when the battery is connected.'], removes: carPlug, was: { speaker_car_connector: [-0.31, -0.58, -20.68] } },
    ],
  },
  barTrimsOff: {
    name: 'Remove the quarter trims', safety: [],
    steps: [
      { part: 'scuffPlate', side: 'driver', do: 'Pull up both scuff plates.', tools: ['trimTool'], specs: [each, ['Held by', 'Clips']], view: see.door, motion: { kind: 'pull', out: [[0, 0.3, 0], [0.8, 1.2, 0]] }, removes: ['bothScuffPlates'], stuck: ['Start at the rear end and work forward.'], was: { scuffPlate: [6.56, -4.58, -12.61] } },
      { part: 'beltlineCover', do: 'Remove the screws and the 10 mm fastener of both beltline covers. Lift the covers off.', tools: ['phillips', 'socket10', 'ratchet'], specs: [each, ['Where', 'On top of the body, behind the door']], view: see.beltline, motion: { kind: 'pull', out: up }, removes: ['beltlineCover', 'beltlineCoverR'],
        stuck: ['The rubber molding is clipped in at the door jamb and under the edge of the body.'], was: { beltlineCover: [6.47, 0.35, -19.2] } },
      { part: 'seamingWelt', side: 'driver', do: 'Pull the seaming welt off the rear edge of both door openings.', tools: hand, specs: [each], view: see.door, motion: { kind: 'pull', out: weltOut }, removes: ['bothSeamingWelts'], stuck: ['Only the part along the quarter trim has to come off.'], was: { seamingWelt: [6.89, -2.31, -17.67] } },
      { part: 'beltAnchorCover', side: 'driver', do: 'Snap the cover off both belt guides.', tools: ['trimTool'], specs: [each], view: see.tower, seeThrough: seatFaint, motion: { kind: 'pull', out: up }, removes: ['bothAnchorCovers'], stuck: ['Pry at the edge. It only clips on.'], was: { beltAnchorCover: [6.05, 1, -20.86] } },
      { part: 'beltUpperBolt', side: 'driver', do: 'Remove the bolt of both belt guides.', tools: ['socket17', 'ratchet', 'breakerBar'], specs: [each, ['Goes back in', 'No, nor its spacers']], view: see.tower, seeThrough: seatFaint, motion: { kind: 'turn', deg: -360, lift: 0.9 }, removes: ['bothUpperBolts'], stuck: ['A washer or spacer can stick to the guide. Take it out too.'], was: { beltUpperBolt: [6.05, 0.7, -20.99] } },
      { part: 'beltGuide', with: ['beltWebbing'], side: 'driver', do: 'Lift both guides off and lay the belts over the seats.', tools: hand, specs: [each, ['Goes back', 'On the roll bar’s plate, not on the belt tower']], view: see.tower, seeThrough: seatFaint, motion: { kind: 'pull', out: [[0, 0.3, 0], [-1.2, 1.4, 0]] }, removes: ['bothGuides'], stuck: ['The lower end of the belt stays bolted.'], was: { beltGuide: [6.05, 0.86, -20.78] } },
      { part: 'beltBezel', side: 'driver', do: 'Unclip the bezel around both belt slots.', tools: ['trimTool'], specs: [each], view: see.tower, seeThrough: seatFaint, motion: { kind: 'pull', out: up }, removes: ['bothBezels'], stuck: ['Slide it up along the belt. It can stay on the belt.'], was: { beltBezel: [6.05, 0.66, -20.49] } },
      { part: 'quarterTrimFastener', with: ['quarterTrimBolt', 'quarterTrimCover'], side: 'driver', do: 'Remove the 2 fasteners of both quarter trims.', tools: ['socket10', 'ratchet', 'trimTool'], specs: [each, ['Where', 'Inner side, just above the shelf'], ['Kinds', 'One 10 mm, one plastic rivet']], view: V([2.4, 1.4, -20.2], [5.6, 0.0, -21.0]), motion: { kind: 'pull', out: [[-0.2, 0, 0], [-1.0, 0.2, 0]] }, removes: ['bothTrimFasteners'],
        stuck: ['Lift the middle of the plastic rivet first, then pull it out.', 'A small clip sits just behind the hole of the belt guide. Pull it rearward.'], was: { quarterTrimFastener: [5.61, 0.07, -20.75] } },
      { part: 'quarterTrim', side: 'driver', do: 'Pull both quarter trims toward the middle of the car and lift them out.', tools: hand, specs: [each, ['Clips', '2, low behind the door', check]], view: see.trim, seeThrough: seatFaint, motion: { kind: 'pull', out: trimOut }, removes: ['bothQuarterTrims'],
        stuck: ['Pop the clips low behind the door first.', 'Feed the belt out through its slot.'], was: { quarterTrim: [6.22, -2.1, -19.11] } },
    ],
  },
  barShelfOpen: {
    name: 'Open the shelf', safety: ['barTank'],
    steps: [
      { part: 'rearEndMat', do: 'Raise the top halfway. Pull the fasteners of the shelf carpet and the rear end mat.', tools: ['trimTool'], specs: [['Fasteners in the mat', '7', check]], view: V([0.6, 0.6, -12.6], [0, -2.0, -20]), removes: ['rearEndMatFasteners'], stuck: ['The claw of a hammer pulls stubborn plastic fasteners.'], was: { rearEndMat: [0, -2.39, -20.01] } },
      { part: 'rearEndMat', do: 'Fold the shelf carpet back, take the mat out and lower the top again.', tools: hand, specs: [], view: V([0.6, 0.6, -12.6], [0, -2.0, -20]), motion: { kind: 'pull', out: forward }, removes: ['rearEndMat'], stuck: ['Lay a blanket over the rear window. Drill chips scratch it.'], was: { rearEndMat: [0, -2.39, -20.01] } },
      { part: 'fuelTankCoverBolts', do: 'Remove the bolts of the fuel tank cover.', tools: ['socket10', 'ratchet'], specs: [['Quantity', '10', check]], view: see.shelf, motion: { kind: 'turn', deg: -360, lift: 0.8 }, removes: ['fuelTankCoverBolts'], stuck: ['The screws of the small cover in it stay in.'], was: { fuelTankCoverBolts: [0, -1.48, -21.27] } },
      { part: 'fuelTankCover', with: ['tankAccessCover'], do: 'Free the wiring clips and lift the fuel tank cover out.', tools: ['trimTool'], specs: [['Clips', '3, on the underside', check]], view: see.shelf, motion: { kind: 'pull', out: up }, removes: ['fuelTankCover', 'tankAccessCover', 'tankAccessCoverScrews'], stuck: ['Lift the front edge first and look for wires before you pull.'], was: { fuelTankCover: [0, -1.5, -21.28] } },
      { part: 'rearBulkhead', label: [4.9, -1.7, -21.4], do: 'Take out the insulation pads on both sides of the fuel tank.', tools: hand, specs: [], view: see.shelf, stuck: ['They are cut to shape. Mark left and right.'], was: { rearBulkhead: [0, -0.94, -22.7] } },
      { part: 'rearBulkhead', label: [4.9, -1.75, -22.4], do: 'Scrape the places where the rear feet go flat and clean.', tools: ['scraper'], specs: [each, ['Remove', 'Sealer and weld beads that stick up']], view: see.rearFoot, stuck: ['The foot must lie flat. A ridge under it bends the plate.'], was: { rearBulkhead: [0, -0.94, -22.7] } },
    ],
  },
  barReels: {
    name: 'Free the belt retractors', safety: ['barBelts'],
    steps: [
      { part: 'beltRetractorBolt', side: 'driver', do: 'Remove the lower bolt and its spacer from both retractors.', tools: ['socket17', 'ratchet', 'breakerBar'], specs: [each, ['Keep', 'The small flat washers'], ['Goes back in', 'Not the bolts or spacers']], view: see.reel, seeThrough: seatFaint, motion: { kind: 'turn', deg: -360, lift: 0.8 }, removes: ['bothRetractorBolts'], stuck: ['The battery must be disconnected.'], was: { beltRetractorBolt: [6.65, -2.06, -20.69] } },
      { part: 'beltRetractorScrew', side: 'driver', do: 'Remove the small screw at the top of both retractors.', tools: ['socket10', 'ratchet'], specs: [each, ['Goes back in', 'No']], view: see.reel, seeThrough: seatFaint, motion: { kind: 'turn', deg: -360, lift: 0.6 }, removes: ['bothRetractorScrews'], stuck: ['It holds the retractor upright. With the bar, the retractor has to lean inward a little.'], was: { beltRetractorScrew: [6.65, -0.66, -20.69] } },
      { part: 'beltRetractor', side: 'driver', do: 'Pull both retractors forward and bend the small tab at the top of the bracket flat.', tools: ['pliers'], specs: [each], view: see.reel, seeThrough: seatFaint, stuck: ['Bend it with pliers. Don’t hammer on the retractor.', 'Leave the yellow plug connected.'], was: { beltRetractor: [6.13, -1.38, -20.6] } },
      { part: 'rollBarGuides', side: 'driver', do: 'File the web at the side of both belt guides until the guide can turn past its bolt plate.', tools: ['file'], specs: [each, ['Remove', 'Only the web at the side']], view: V([2.6, 2.4, -18.4], [4.8, 0.95, -20.3]), stuck: ['Take off little at a time and try it.', 'Round every edge the belt can touch. A sharp edge cuts the belt.'], was: { rollBarGuides: [4.68, 0.97, -20.32] } },
    ],
  },
  barIn: {
    name: 'Set the roll bar in', safety: ['barHelper'],
    steps: [
      { part: 'rollBar', do: 'Lower the bar in with a helper. Rear feet go first, under the front edge of the shelf.', tools: ['helper'], specs: [['Watch', 'Wiring, battery cable, seat backs'], ['Belts', 'On the inner side of the bar']], view: see.cabin, seeThrough: seatFaint, motion: { kind: 'fit', out: [[0, 0.6, 0.6], [0, 4.6, 2.6]] }, fits: ['rollBar'], stuck: ['Tape a blanket over the seats and the door sills.', 'Lay the wiring aside with one hand while the foot goes past.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBar', label: [6.05, 0.95, -20.9], do: 'Set the upper plates on the belt towers, with the larger hole over the threaded hole.', tools: hand, specs: [each, ['Smaller hole', 'Further forward, for the belt guide']], view: see.tower, seeThrough: seatFaint, stuck: ['The lower plates sit against the retractors. The old spacers stay out.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBarReelBolts', side: 'driver', do: 'Start the new bolt through the bar and the retractor by hand.', tools: hand, specs: [each, ['Washer', 'The small flat one from the old bolt']], view: see.barReel, seeThrough: [...seatFaint, 'beltRetractor', 'rearBulkhead', 'rollBar'], motion: { kind: 'fit', out: [[-0.3, 0, 0], [-1.4, 0, 0.4]] }, fits: ['bothBarReelBolts'], stuck: ['If the thread isn’t in line, turn the nut in the body with a large screwdriver through the hole.'], was: { rollBarReelBolts: [6.62, -2.06, -20.69] } },
      { part: 'rollBarTowerBolts', with: ['rollBarTowerSpacers'], side: 'driver', do: 'Put the spacer under the upper plate and start the long bolt by hand.', tools: hand, specs: [each, ['Under the bolt head', 'Mounting washer of the cap']], view: see.tower, seeThrough: seatFaint, motion: { kind: 'fit', out: up }, fits: ['bothBarTowers'],
        stuck: ['The spacer must fill the gap without lifting the rear feet. Too long: cut it. Too short: add a washer.', 'If the hole is out of line, pull the rear of the bar rearward. Don’t file the hole.'], was: { rollBarTowerBolts: [6.05, 0.65, -20.99] } },
      { part: 'rollBar', do: 'Look all around the bar for pinched wires and hoses.', tools: ['flashlight'], specs: [['Look at', 'Rear feet, front feet, both retractors']], view: see.shelf, stuck: ['The battery cable runs on the passenger’s side.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBarGuides', with: ['rollBarGuideBolts', 'rollBarBelts'], side: 'driver', do: 'Bolt both belt guides to the smaller hole of the upper plate.', tools: ['wrenches916'], specs: [each, ['Why here', 'The tower bolt now holds the bar'], ['Order', 'Cap washer, washer, guide with bushing, washer, plate, nut'], ['Tighten', 'By hand for now']], view: see.guide, motion: { kind: 'fit', out: up }, fits: ['bothBarGuides'],
        stuck: ['The new place is further inward and forward than the old one. That is how the maker wants it.', 'Put a rag over the retractor, so that nothing falls into it.', 'The belt must not be twisted between the retractor and the guide.'], was: { rollBarGuides: [4.68, 0.97, -20.32] } },
      { part: 'rollBarGuideBolts', side: 'driver', do: 'Tighten both belt guide bolts.', tools: ['torqueFt', 'socket916', 'wrenches916'], specs: [each, ['Torque', '20 ft-lb (27 N·m)'], sheet], view: see.guide, stuck: ['The guide must still turn on its bushing.'], was: { rollBarGuideBolts: [4.68, 0.84, -20.53] } },
      { part: 'rollBarReelBolts', side: 'driver', do: 'Tighten both retractor bolts.', tools: ['torqueFt', 'socket17?'], specs: [each, ['Torque', '40 ft-lb (54 N·m)'], sheet], view: see.barReel, seeThrough: [...seatFaint, 'beltRetractor', 'rearBulkhead', 'rollBar'], stuck: ['Check once more that no wire is between the plate and the body.'], was: { rollBarReelBolts: [6.62, -2.06, -20.69] } },
      { part: 'rollBarTowerBolts', side: 'driver', do: 'Tighten both upper plate bolts.', tools: ['torqueFt', 'socket17?'], specs: [each, ['Torque', '40 ft-lb (54 N·m)'], sheet], view: see.tower, seeThrough: seatFaint, stuck: ['If the plate bends as you tighten, the spacer is too short. Add a washer.'], was: { rollBarTowerBolts: [6.05, 0.65, -20.99] } },
    ],
  },
  barLugsLoose: { name: 'Loosen the rear lug nuts', steps: rear('loosenLugNuts') },
  barWheelsOff: {
    name: 'Open the rear wheel arches', safety: ['stands'],
    steps: [
      ...rear('removeWheels'),
      { part: 'rearWheelhouse', label: [6.4, -3.4, -20.6], side: 'driver', do: 'Remove the plastic splash panel at the front of both rear wheel arches.', tools: ['phillips'], specs: [each, ['Fasteners', '4 per panel']], view: V([12.5, -4.2, -25.2], [6.2, -3.2, -20.8]), stuck: ['Turn the middle of each fastener out a little, then pull the whole fastener.'], was: { rearWheelhouse: [6.48, -3.17, -24.39] } },
    ],
  },
  barRearFeet: {
    name: 'Bolt the rear feet', safety: ['barGlasses', 'barTank', 'stands'],
    steps: [
      { part: 'fuelTank', do: 'Cover the fuel tank and its hoses with a wet towel. Put a fire extinguisher within reach.', tools: ['towel', 'extinguisher'], specs: [['Why', 'Drill chips are hot and sharp']], view: see.shelf, was: { fuelTank: [0, -2.71, -21.57] }, stuck: ['Tuck the towel down at both sides, and keep it clear of the drill.', 'Smell fuel? Don’t drill. Air out the car and find the leak first.'] },
      { part: 'rollBar', label: [5.05, -1.75, -22.4], do: 'Look and feel under both rear feet for the fuel tank, pipes and wires.', tools: ['flashlight'], specs: [each, ['From', 'The wheel arch']], view: see.rearFoot, stuck: ['Move aside whatever is near the holes, or don’t drill there.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBar', label: [5.05, -1.75, -22.6], do: 'Drill the outer hole of both rear feet from above.', tools: ['centerPunch', 'drill', 'drillStop', 'glasses'], specs: [each, ['Depth', 'Stop when the bit is through']], view: see.rearFoot,
        stuck: ['No room for a drill? Mark the hole hard with a center punch and drill up from the wheel arch at the mark.', 'A drill stop, or tape on the bit, keeps it from going deep.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBarRearPlates', with: ['rollBarRearNuts'], side: 'driver', do: 'Bolt the flat back-up plate on through the first hole.', tools: ['wrenches916'], specs: [each, ['Place', 'Tight against the frame rail'], ['Tighten', 'By hand for now']], view: see.rearUnder, seeThrough: arch, motion: { kind: 'fit', out: outboard }, fits: ['bothBarRearPlates'],
        stuck: ['Don’t cut the plate smaller. Drill at a slight angle if the rail is in the way.'], was: { rollBarRearPlates: [4.89, -1.88, -22.46] } },
      { part: 'rollBarRearPlates', side: 'driver', do: 'Drill the other 2 holes from the wheel arch, through the back-up plate.', tools: ['drill', 'glasses'], specs: [each, ['Hole', '3/8 in']], view: see.rearUnder, seeThrough: arch, stuck: ['Have the helper watch above that the bit comes out in the hole of the foot, clear of the tank.'], was: { rollBarRearPlates: [4.89, -1.88, -22.46] } },
      { part: 'rollBarRearBolts', side: 'driver', do: 'Put in all 3 bolts with a washer under each head, and screw on the nuts.', tools: hand, specs: [each, ['Washers', 'Under the bolt heads only'], ['Nuts', 'Flanged, no washer']], view: see.rearFoot, motion: { kind: 'fit', out: [[0, 0.15, 0], [0, 2.35, 0]] }, fits: ['bothBarRearBolts'], stuck: ['Dab paint on the bare edge of each hole first, so it doesn’t rust.'], was: { rollBarRearBolts: [4.9, -1.88, -22.46] } },
      { part: 'rollBarRearBolts', side: 'driver', do: 'Tighten the bolts of both rear feet.', tools: ['torqueFt', 'socket916', 'wrenches916', 'helper'], specs: [each, ['Torque', '33 ft-lb (45 N·m)'], sheet], view: see.rearFoot, stuck: ['The rear feet come first, the front feet last.'], was: { rollBarRearBolts: [4.9, -1.88, -22.46] } },
    ],
  },
  barFrontFeet: {
    name: 'Bolt the front feet', supplies: ['Undercoating spray', 'Rust paint'], safety: ['barGlasses', 'stands'],
    steps: [
      { part: 'evapAirFilter', side: 'both', do: 'In the passenger’s wheel arch, unclip the small filter and loosen the bolt of the hose in front of it.', tools: ['wrench10', 'trimTool'], specs: [['Where', 'Behind the battery cable grommet', check]], view: V([-11, -5.0, -23.6], [-2.2, -3.5, -19.9]), seeThrough: arch, stuck: ['It belongs to the fuel vapor system and holds no fuel.', 'If it isn’t in the way on this car, leave it.'], was: { evapAirFilter: [-1.56, -3.62, -19.69] } },
      { part: 'rollBar', label: [6.1, -2.8, -20.0], do: 'Look and feel behind the panel at both front feet for hoses, pipes and wires.', tools: ['flashlight'], specs: [each, ['From', 'The wheel arch']], view: see.frontUnder, seeThrough: [...arch, ...pillars], stuck: ['Move aside whatever is near the holes, or don’t drill there.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBar', label: [6.1, -2.8, -20.0], do: 'Drill the 3 holes of both front feet from inside the car.', tools: ['drill', 'drillStop', 'glasses'], specs: [each, ['Hole', '3/8 in'], ['Wheel arch', 'Nobody has a hand in it while you drill']], view: see.frontFoot, seeThrough: seatFaint, stuck: ['Stop when the bit is through.', 'There is a small gap between the foot and the panel. It belongs there, the bolts close it.'], was: { rollBar: [0, 0.11, -21.21] } },
      { part: 'rollBarFrontBolts', side: 'driver', do: 'Push in the 3 bolts with a washer under each head.', tools: hand, specs: [each], view: see.frontFoot, seeThrough: seatFaint, motion: { kind: 'fit', out: forward }, fits: ['bothBarFrontBolts'], stuck: ['Dab paint on the bare edge of each hole first.'], was: { rollBarFrontBolts: [6.08, -2.93, -20.1] } },
      { part: 'rollBarFrontPlates', with: ['rollBarFrontNuts'], side: 'driver', do: 'Set the bent back-up plate on the bolts in the wheel arch and screw on the nuts.', tools: hand, specs: [each, ['Nuts', 'Flanged, no washer']], view: see.frontUnder, seeThrough: [...arch, ...pillars], motion: { kind: 'fit', out: [[0, 0, -0.15], [1.6, -0.8, -1.55]] }, fits: ['bothBarFrontPlates'], stuck: ['The bent edge points away from the cabin.'], was: { rollBarFrontPlates: [6.12, -2.9, -20.21] } },
      { part: 'rollBarFrontBolts', side: 'driver', do: 'Tighten the bolts of both front feet.', tools: ['torqueFt', 'socket916', 'wrenches916', 'helper'], specs: [each, ['Torque', '33 ft-lb (45 N·m)'], sheet], view: see.frontFoot, seeThrough: seatFaint, stuck: ['Tighten a little at a time and in turn, so the panel pulls flat against the foot.'], was: { rollBarFrontBolts: [6.08, -2.93, -20.1] } },
      { part: 'evapAirFilter', side: 'both', do: 'Tighten the hose bolt again and tuck the filter behind the wiring.', tools: ['wrench10'], specs: [['Torque', 'No value given. Snug, by hand'], ['Clear of', 'The wheel and the back-up plate']], view: V([-11, -5.0, -23.6], [-2.2, -3.5, -19.9]), seeThrough: arch, stuck: ['Hold it with a cable tie if it hangs loose. It may lie on its side.'], was: { evapAirFilter: [-1.56, -3.62, -19.69] } },
      { part: 'rollBarRearPlates', with: ['rollBarFrontPlates'], side: 'driver', do: 'Spray all 4 back-up plates and their nuts with undercoating.', specs: [each], view: see.rearUnder, seeThrough: arch, stuck: ['Cover the brake disc and the pads first.'], was: { rollBarRearPlates: [4.89, -1.88, -22.46] } },
    ],
  },
  barWheelsOn: {
    name: 'Close the rear wheel arches', safety: ['stands'],
    steps: [
      { part: 'rearWheelhouse', label: [6.4, -3.4, -20.6], side: 'driver', do: 'Refit the splash panels in both rear wheel arches.', tools: ['phillips'], specs: [each, ['Fasteners', '4 per panel'], ['Clear of', 'The new back-up plates']], view: V([12.5, -4.2, -25.2], [6.2, -3.2, -20.8]), stuck: ['If a panel touches a bolt end, trim the plastic there.'], was: { rearWheelhouse: [6.48, -3.17, -24.39] } },
      ...rear('fitWheels'),
    ],
  },
  barLugsTight: { name: 'Tighten the rear lug nuts', steps: rear('tightenLugNuts') },
  barTopCheck: {
    name: 'Check that the soft top clears the bar', safety: ['topFingers'],
    steps: [
      { part: 'softTop', do: 'Raise the top slowly. Have the helper watch the hinges as they pass the bar.', tools: ['helper'], specs: [['Must not', 'Touch the bar anywhere']], view: see.top, fits: soft, stuck: ['Stop at once if something rubs.'] },
      { part: 'softTop', do: 'If a hinge rubs, loosen the 3 bolts behind that door jamb, pull the frame rearward and tighten them.', tools: ['socket12', 'ratchet', 'torqueFt', 'helper'], manual: [3196], specs: [['Torque', '14–18 ft-lb (19–25 N·m)']], view: see.top, stuck: ['Nothing rubs? Skip this step.', 'Lift the top a little while you pull. Mark the old place of the frame first.', 'Then raise and lower the top once more.'] },
      { part: 'softTop', do: 'Lower the top again.', tools: hand, specs: [['Watch', 'The hinges on the way down too']], view: see.top, removes: soft, stuck: ['Keep the blanket over the rear window.'] },
    ],
  },
  barTrimsOn: {
    name: 'Cut and refit the trim', safety: ['barGlasses'],
    steps: [
      { part: 'rollBarTankCover', do: 'Cut a notch for the rear brace into both sides of the fuel tank cover.', tools: ['jigsaw', 'file', 'paintMarker'], specs: [each, ['Measure from', 'The bolt holes'], ['Where', 'Outside the car, away from the tank']], view: see.shelf, stuck: ['Cut a cardboard pattern first.', 'Start small. You can cut more off later.'], was: { rollBarTankCover: [0, -1.5, -21.28] } },
      { part: 'fuelTank', do: 'Clean out all drill chips, then take the towel off the fuel tank.', tools: ['smallBrush'], specs: [['Must not', 'Leave a chip on the tank or its hoses']], view: see.shelf, was: { fuelTank: [0, -2.71, -21.57] }, stuck: ['Fold the towel inward, so the chips stay in it.', 'Don’t use a vacuum cleaner here. Its motor can light fuel vapor.'] },
      { part: 'rearBulkhead', label: [4.9, -1.7, -21.4], do: 'Put the insulation pads back on both sides of the fuel tank.', tools: hand, specs: [['Order', 'Left and right as marked']], view: see.shelf, stuck: ['Cut a pad out where it touches the rear foot.'], was: { rearBulkhead: [0, -0.94, -22.7] } },
      { part: 'rollBarTankCover', with: ['tankAccessCover'], do: 'Bend the rear corners a little, set the cover in and flatten them again.', tools: ['pliers'], specs: [['Wiring clips', 'Back in their holes']], view: see.shelf, motion: { kind: 'fit', out: up }, fits: ['rollBarTankCover', 'tankAccessCover', 'tankAccessCoverScrews'], stuck: ['No wire may lie under the edge.'], was: { rollBarTankCover: [0, -1.5, -21.28] } },
      { part: 'fuelTankCoverBolts', do: 'Screw in the bolts of the fuel tank cover.', tools: ['socket10', 'ratchet'], specs: [['Quantity', '10', check], ['Torque', 'No value given. Snug, by hand']], view: see.shelf, fits: ['fuelTankCoverBolts'], motion: { kind: 'turn', deg: 360, lift: 0.8, fit: true }, stuck: ['Start all of them by hand.'], was: { fuelTankCoverBolts: [0, -1.48, -21.27] } },
      { part: 'rollBarMat', do: 'Cut the rear end mat out around the front feet and put it back.', tools: ['knife', 'paintMarker'], specs: [], view: V([0.6, 0.6, -12.6], [0, -2.0, -20]), fits: ['rollBarMat', 'rearEndMatFasteners'], motion: { kind: 'fit', out: forward }, stuck: ['Cut the shelf carpet in wedges at the rear braces and tuck the wedges down around the tubes.'], was: { rollBarMat: [0, -2.39, -20.01] } },
      { part: 'rollBarTrimFront', with: ['rollBarTrimRear'], side: 'driver', do: 'Cut both quarter trims in two where the bar passes.', tools: ['jigsaw', 'file', 'paintMarker'], specs: [each, ['Also cut', 'A half circle at the outer top edge, for the bar']], view: see.trim, seeThrough: seatFaint, stuck: ['Hold the trim up to the bar and mark it.', 'Cut a little at a time and try it. You can’t put plastic back.'], was: { rollBarTrimFront: [6.3, -2.16, -18.34] } },
      { part: 'rollBarTrimFront', side: 'driver', do: 'Lengthen the belt slot to the cut edge.', tools: ['jigsaw', 'file'], specs: [each], view: see.trim, seeThrough: seatFaint, stuck: ['File the edges round where the belt runs.'], was: { rollBarTrimFront: [6.3, -2.16, -18.34] } },
      { part: 'rollBarTrimRear', side: 'driver', do: 'Set the rear piece of both quarter trims in and fit its 2 fasteners.', tools: ['socket10', 'ratchet'], specs: [each, ['Torque', 'No value given. Snug, by hand']], view: see.tower, seeThrough: seatFaint, motion: { kind: 'fit', out: trimOut }, fits: ['bothBarTrimRears', 'bothTrimFasteners'], stuck: ['Put the small clip behind the belt tower back too.'], was: { rollBarTrimRear: [6.15, -1.24, -20.81] } },
      { part: 'rollBarTrimFront', side: 'driver', do: 'Feed the belt through the slot and clip the front piece in.', tools: hand, specs: [each, ['Clips', '2, low behind the door', check]], view: see.trim, seeThrough: seatFaint, motion: { kind: 'fit', out: trimOut }, fits: ['bothBarTrimFronts'], stuck: ['Push hard on the trim over each clip.'], was: { rollBarTrimFront: [6.3, -2.16, -18.34] } },
      { part: 'rollBarBezels', side: 'driver', do: 'Cut the rear end off both bezels and clip them into the belt slots.', tools: ['jigsaw', 'file'], specs: [each, ['Rear end', 'Meets the bar']], view: see.slot, motion: { kind: 'fit', out: [[0, 0.1, 0], [0, 0.5, 0]] }, fits: ['bothBarBezels'], stuck: ['The cut end must not be sharp. The belt runs past it.'], was: { rollBarBezels: [6.05, 0.66, -20.58] } },
      { part: 'seamingWelt', side: 'driver', do: 'Push the seaming welt back onto both door openings.', tools: hand, specs: [each], view: see.door, motion: { kind: 'fit', out: weltOut }, fits: ['bothSeamingWelts'], stuck: ['It covers the edge of the trim.'], was: { seamingWelt: [6.89, -2.31, -17.67] } },
      { part: 'scuffPlate', side: 'driver', do: 'Clip both scuff plates in.', tools: hand, specs: [each], view: see.door, motion: { kind: 'fit', out: [[0, 0.3, 0], [0.8, 1.2, 0]] }, fits: ['bothScuffPlates'], stuck: ['Check that no wire lies under them.'], was: { scuffPlate: [6.56, -4.58, -12.61] } },
      { part: 'beltlineCover', do: 'Fit both beltline covers.', tools: ['phillips', 'socket10', 'ratchet'], specs: [each, ['Torque', 'No value given. Snug, by hand']], view: see.beltline, motion: { kind: 'fit', out: up }, fits: ['beltlineCover', 'beltlineCoverR'], stuck: ['Push the rubber molding back in at the door jamb.'], was: { beltlineCover: [6.47, 0.35, -19.2] } },
      { part: 'rollBarTowerCaps', with: ['rollBarGuideCaps'], side: 'driver', do: 'Snap the caps onto the upper bolts and the belt guide bolts.', tools: hand, specs: [each, ['Quantity', '2 per side']], view: see.tower, seeThrough: seatFaint, motion: { kind: 'fit', out: [[0, 0.1, 0], [0, 0.6, 0]] }, fits: ['bothBarCaps'], stuck: ['They clip onto the washers under the bolt heads.'], was: { rollBarTowerCaps: [6.05, 0.95, -20.99] } },
    ],
  },
  barBeltCheck: {
    name: 'Check the seat belts', safety: ['barBelts'],
    steps: [
      { part: 'rollBarBelts', with: ['rollBarGuides'], side: 'driver', do: 'Pull both belts all the way out and let them roll back.', tools: hand, specs: [each, ['Belt', 'Runs freely, no twist, touches no edge']], view: see.trim, seeThrough: seatFaint, stuck: ['If it drags, file the slot or the guide where it touches.', 'Don’t drive with a belt that doesn’t roll up.'], was: { rollBarBelts: [5.52, -0.92, -19.92] } },
      { part: 'rollBarBelts', side: 'driver', do: 'Pull each belt out with a hard jerk. It must lock.', tools: hand, specs: [each, ['Slow pull', 'Runs'], ['Hard jerk', 'Locks']], view: see.trim, seeThrough: seatFaint, stuck: ['If it never locks, or always locks, the retractor leans too far. Look at its tab and the bar’s plate again.'], was: { rollBarBelts: [5.52, -0.92, -19.92] } },
      { part: 'clusterHood', label: [3.1, 0.75, -9.4], do: 'With the battery connected, switch the ignition on and watch the airbag light.', tools: hand, specs: [['Airbag light', 'Goes out after about 6 seconds', check]], view: V([3.1, 1.9, -13.2], [3.1, 0.8, -9.4]), seeThrough: ['clusterSteeringWheel'], stuck: ['If it stays on or blinks, switch off, disconnect the battery and check the plugs at the retractors and under the seats.'], was: { clusterHood: [3.6, 0.42, -9.18] } },
    ],
  },
  barHeadrest: {
    name: 'Set the seats and pad the bar', supplies: ['Roll bar padding for 1.5 in tube'], safety: ['barHead'],
    steps: [
      { part: 'rollBarPadding', do: 'Fit the padding along the top of the bar.', tools: hand, specs: [['Covers', 'Everything a head can reach'], ['For', '1.5 in tube']], view: see.cabin, seeThrough: seatFaint, motion: { kind: 'fit', out: [[0, 0.3, 0.3], [0, 1.6, 1.2]] }, fits: ['rollBarPadding'], stuck: ['Turn the thick side toward the seats.', 'Soft pipe foam is no replacement. Use dense padding made for roll bars.'], was: { rollBarPadding: [0, 2.65, -19.8] } },
      { part: 'seatCushion', with: ['seatBack'], side: 'driver', do: 'Slide both seats back to where you drive.', tools: hand, specs: [each, ['Seat travel', 'As before, the bar doesn’t limit it'], ['Driver', 'Must press every pedal to the floor']], view: see.seat, pose: seats(0, 14), stuck: ['Keep the backs upright for now.'], was: { seatCushion: [3.75, -3.33, -13.99] } },
      { part: 'seatBack', side: 'driver', do: 'Lean the seat back until the headrest is just in front of the padding.', tools: hand, specs: [each, ['Back', 'About 0–8 degrees more upright than before', check]], view: see.head, pose: seats(...clear), stuck: ['The maker says the headrest may touch the bar in cars from 2001 on. A small gap is better, see the next step.', 'Want to lean further back? Slide the seat 2–3 in forward to clear the rear braces.'], was: { seatBack: [3.73, -0.27, -18.25] } },
      { part: 'seatBack', side: 'driver', do: 'Move the seat through its whole travel, and the back through its angles. Note where the headrest touches.', tools: hand, specs: [each, ['Remember', 'The last notch that clears the bar']], view: see.head, stuck: ['Never let the seat back rest on the bar. It then can’t give way in a crash from behind.'], was: { seatBack: [3.73, -0.27, -18.25] } },
      { part: 'rollBarPadding', with: ['seatBack'], do: 'Sit down with the belt on. Have the helper check how far your head is from the bar.', tools: ['helper', 'ruler'], specs: [['Expected', '2–6 in behind the head', check], ['Height', 'Head about level with the top of the bar', check]], view: see.head, stuck: ['Lean back hard as in a hit from behind. If your head reaches the bar, move the seat further forward.', 'A helmet adds about 2 in, so it ends above the bar in the stock seat.'], was: { rollBarPadding: [0, 2.65, -19.8] } },
      { part: 'rollBar', do: 'For a track day, lay a straight board from the bar to the top of the windshield frame. Measure down to your helmet.', tools: ['straightedge', 'ruler', 'helper'], specs: [['Usual track rule', 'Helmet 2 in or more below the board', check]], view: V([15, 4.6, -14.5], [0, 2.4, -16]), seeThrough: [...soft, 'windshieldFrame'], stuck: ['Stock seat, bare head, by estimate: about level when upright. Leaned back and 2–3 in forward: 0.7–2 in below. A helmet uses that up.', 'It’s no guarantee in a rollover: the windshield frame can bend.', 'Ask the track before you go.'], was: { rollBar: [0, 0.11, -21.21] } },
    ],
  },
  barDone: {
    name: 'Last check',
    steps: [
      { part: 'rollBar', do: 'After about 100 miles, check all bolts of the bar again.', tools: ['torqueFt', 'socket916', 'wrenches916', 'socket17?'], specs: [['Belt guides', '20 ft-lb (27 N·m)'], ['Towers, retractors', '40 ft-lb (54 N·m)'], ['Feet', '33 ft-lb (45 N·m)']], view: V([1.2, 1.8, -12.5], [0, 1.2, -20]), seeThrough: seatFaint, stuck: ['A click or squeak from behind is usually a foot or a trim edge.'], was: { rollBar: [0, 0.11, -21.21] } },
    ],
  },
};

const folded = ['roofBow', ...['Base', 'Screws', 'Handle', 'Hook', 'Nut', 'Protector', 'Lock', 'Pins', 'Spring'].flatMap(n => ['roofLatch' + n, `roofLatch${n}R`])];
// the folded top lies in front of many views. Copies, because the wheel steps belong to the brake fluid job
for (const [k, p] of Object.entries(procedures)) if (!['barStart', 'barDone'].includes(k)) p.steps = p.steps.map(s => soft.includes(s.part) ? s : { ...s, seeThrough: [...(s.seeThrough || []), ...folded] });

const order = ['barStart', 'lowerTop', 'disconnectBattery', 'openAmpBay', 'openEndCovers', 'barWindbreaker', 'barTrimsOff', 'barShelfOpen', 'barReels', 'barIn', 'barLugsLoose', 'raiseRear', 'barWheelsOff', 'barRearFeet', 'barFrontFeet', 'barWheelsOn', 'lowerRear', 'barLugsTight', 'barTopCheck', 'barTrimsOn', 'connectBattery', 'barBeltCheck', 'barHeadrest', 'closeTop', 'barDone'];
const jobs = {
  rollBar: {
    name: 'Roll bar', area: 'cabin', files: ['rollbar', 'interior', 'rear_floor', 'rear_trunk', 'speakers', 'exterior', 'roof', 'wheels', 'jacking', 'rear_underside', 'underbody_lines', 'cluster'],
    part: 'rollBar', parts: ['rollBar', 'rollBarPadding'], installs: spare, view: V([12, 8.6, -25.5], [0, 0.6, -20.2]), procedures: order, seeThrough: [...soft, 'roofBow'], was: { rollBar: [0, 0.11, -21.21] },
  },
};

const places = {
  rollBar: {
    name: 'Roll bar', now: 'None', options: { m2sport: 'Hard Dog M2 Sport' },
    takesOff: { m2sport: [...windbreaker, ...carPlug, 'beltAnchorCover', 'beltUpperBolt', 'beltRetractorBolt', 'beltRetractorScrew'] },
    // how the stock seats stand while the bar is on the car: with the backs leaned further, the headrests would be in the bar
    poses: { m2sport: seats(...clear, seatIds(seatBase), seatIds(seat)) },
  },
};

export default { group: 'Interior', places, files: { rollbar: { name: 'roll bar', area: 'cabin', model: 'model/rollbar.glb.txt' } }, parts, details, procedures, jobs, safety };
