// node circuits.mjs: writes ../circuits.json from the app's circuits, for model/graph.py: each part of a circuit has to be joined to the next one
import { writeFileSync } from 'node:fs';
const data = new URL('../../../../../cars/mx5-mazdaspeed-2005/data/engine-wiring/', import.meta.url), load = async f => (await import(new URL(f, data))).default;
const circuits = await load('circuits.js'), parts = Object.values(await load('parts.js')), colors = n => parts.find(p => p.colors && p.nodes[0] === n)?.colors, out = {};
const pages = { mainRelay: 'manual 2337', fuelPump: 'manual 3584, 2337', engineSensors: 'manual 2338', ignitionCoils: 'manual 2337', fuelInjectors: 'manual 2337' };
for (const id in circuits) for (const leg of circuits[id].legs) {
  const path = leg.path.map(s => typeof s === 'string' ? s : s.node).filter(Boolean);
  out[id + '/' + leg.name] = { path, wires: path.map(colors).filter(Boolean), src: pages[id] };
}
writeFileSync(new URL('../circuits.json', import.meta.url), JSON.stringify(out, null, 1) + '\n');
