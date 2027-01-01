// What the main fuses feed, after the fuse table of the owner's manual. The wires between the stops aren't modeled.
import parts from './parts.js';
const look = [.02, 1, .3], system = 'Engine room fuse box', box = ['fuse_box'], open = [...box, ...Object.entries(parts).filter(([id]) => !['fuseBoxCover', 'engineLug'].includes(id)).flatMap(([, p]) => p.nodes)]; // `open`: everything but the cover
const fuse = id => ({ node: parts[id].nodes[0], note: parts[id].specs[0][1] }), to = (name, note) => ({ name, note });
const feeds = (from, branches) => [{ path: [fuse(from)] }, ...branches.map(([name, ...path]) => ({ name, branch: true, path: [fuse(from), ...path] }))];

export default {
  jumpStart: { name: 'Fuse box and jump start terminal', system, look, with: open, does: 'The red cover flips open toward the fender. The positive (+) jumper cable goes on the metal plate below it when the 12-volt battery is discharged. The terminal can’t be used to jump start another car.', legs: [{ path: ['jump_terminal_cover', 'jump_terminal', to('12-volt battery', 'In the back of the car')] }] },
  mainFuse: {
    name: 'Engine and hybrid battery fan', system, look, with: box, does: 'The P/I 1 fuse feeds three smaller fuses.',
    legs: feeds('fusePi1', [['Ignition', fuse('fuseIg2'), to('Fuel injection, gauges, ignition, power management')], ['Fuel injection', fuse('fuseEfiMain'), fuse('fuseEfi2'), to('Fuel injection')], ['Hybrid battery', fuse('fuseBattFan'), to('Battery cooling fan')]]),
  },
  hybridFuse: {
    name: 'Hybrid system', system, look, with: box, does: 'The IGCT fuse feeds three smaller fuses.',
    legs: feeds('fuseIgct', [['Inverter', fuse('fusePcu'), to('Inverter and converter')], ['Control', fuse('fuseIgct2'), to('Hybrid system, P position control, power management, fuel injection')], ['Cooling', fuse('fuseIgct3'), to('Cooling system')]]),
  },
  highBeams: {
    name: 'High beams', system, look, with: box, does: 'One main fuse feeds a fuse for each side.',
    legs: feeds('fuseHighMain', [['Left', fuse('fuseHighLeft'), 'headlights'], ['Right', fuse('fuseHighRight'), 'headlights']]),
  },
};
