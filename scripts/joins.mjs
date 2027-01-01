// Does every part hang on another one, and do the two meet? For the cars without joints of their own (docs/joints.md), from the app's data and 3D files:
//   node scripts/joins.mjs cars/KEY [WORD]     every part, or only lines with WORD
//   node scripts/joins.mjs --test              what it has to notice, and what it has to leave alone
// Reads `on`, `holds`, `ends`, `through` and `around` of data/joins.js and of the parts themselves. One line for each fault:
//   NO JOIN   nothing says what this part hangs on
//   APART     two parts are joined, but don't come within 5 mm of each other. The gap is in cm
//   FLOATS    an object with joins that meet nothing: no chain of parts that touch leads from it to the rest of the car
// It can't see a part that touches the wrong place, a hole beside its bolt, or loose pieces inside one object. Look at pictures for those.
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
import { ROOT, Part, pick, shapes } from './shapes.mjs';
const { Matrix4 } = await import(pathToFileURL(`${ROOT}/lib/three.module.min.js`).href);
const NEAR = .5, MEET = ['on', 'holds', 'ends'], ALL = [...MEET, 'through', 'around'], here = new Matrix4(); // a hose may run through a part, and a belt around a pulley, without touching it. Where they do touch, it counts as held

// how far apart two shapes are, 0 if one cuts into the other or is inside it
function gap(a, b) {
  const near = a.box.clone().expandByScalar(NEAR).intersectsBox(b.box);
  if (near && (a.bvh.bvhcast(b.bvh, here, { intersectsTriangles: (s, t) => s.intersectsTriangle(t) }) || b.inside(a.corner(0)) || a.inside(b.corner(0)))) return 0;
  let least = Infinity; for (const [p, q] of [[a, b], [b, a]]) for (const x of pick(p.points, near ? 6000 : 300)) { least = Math.min(least, q.far(x)); if (least < .05) return least; }
  return least;
}

// parts: { id: { nodes, on, ... } }, mesh: { object: corners } -> lines
function faults(parts, mesh) {
  const shape = {}, part = n => shape[n] ||= new Part(n, mesh[n]), made = {}, out = [], up = {}, top = n => up[n] === n ? n : up[n] = top(up[n]);
  for (const [id, p] of Object.entries(parts)) if (!p.spare) { const L = [...new Set((p.nodes || []).flatMap(n => [n, n + '_r']))].filter(n => mesh[n]); if (L.length) { made[id] = L; for (const n of L) up[n] = n; } }
  if (Object.keys(made).length < 2) return out; // a car that has just been started
  const said = new Set(), apart = new Set(), pairs = [];
  for (const id in made) for (const k of ALL) for (const to of [parts[id][k] || []].flat()) if (made[to] && to !== id) { said.add(id).add(to); pairs.push([id, k, to]); }
  for (const [id, k, to] of pairs) {
    let least = Infinity;
    for (const a of made[id]) for (const b of made[to]) if (a !== b) { const g = gap(part(a), part(b)); least = Math.min(least, g); if (g <= NEAR) up[top(a)] = top(b); } else least = 0;
    if (least > NEAR && MEET.includes(k)) { out.push([least, `APART | ${id} ${k} ${to} | ${least.toFixed(1)}`]); apart.add(id).add(to); }
  }
  for (const id in made) if (!said.has(id)) out.push([0, `NO JOIN | ${id} | ${made[id][0]}`]);
  const size = {}; for (const n in up) size[top(n)] = (size[top(n)] || 0) + 1; // the car is the largest group that hangs together
  const car = Object.keys(size).sort((a, b) => size[b] - size[a])[0], done = new Set();
  for (const id in made) if (said.has(id) && !apart.has(id)) for (const n of made[id]) if (top(n) !== car && !done.has(n)) { done.add(n); out.push([0, `FLOATS | ${n} | ${id}`]); }
  return out.sort((a, b) => b[0] - a[0]).map(x => x[1]);
}

if (process.argv[2] === '--test') {
  const box = (x, y, z, a, b, c) => new Float32Array([0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5].flatMap(i => [x + (i & 1 ? a : -a) / 2, y + (i & 2 ? b : -b) / 2, z + (i & 4 ? c : -c) / 2]));
  const mesh = { body: box(0, 0, 0, 100, 100, 10), cover: box(0, 0, 6, 40, 40, 2), bolt: box(10, 10, 6, 1, 1, 4), bolt_r: box(-10, 10, 26, 1, 1, 4), lamp: box(0, 0, 40, 5, 5, 5), horn: box(20, 0, 5.2, 4, 4, .1), tank: box(0, 0, 0, 10, 10, 2), hose: box(0, 0, 12, 2, 2, 9.4), belt: box(0, 0, 7.2, 60, 4, .1), chain: box(0, 0, 80, 60, 4, .1) };
  const p = (node, more) => ({ nodes: [node], ...more }), parts = { body: p('body'), cover: p('cover', { on: ['body'] }), bolts: p('bolt', { holds: ['cover'] }), lamp: p('lamp', { on: ['body'] }), horn: p('horn'), tank: p('tank', { on: ['body'] }), hose: p('hose', { ends: ['cover'] }), belt: p('belt', { around: ['cover', 'lamp'] }), chain: p('chain', { around: ['cover'] }) };
  const got = faults(parts, mesh).sort().join('\n'), want = ['APART | lamp on body | 32.5', 'FLOATS | bolt_r | bolts', 'FLOATS | chain | chain', 'NO JOIN | horn | horn'].join('\n');
  console.log(got === want ? 'ok' : `WRONG, got\n${got}\ninstead of\n${want}`); process.exit(got === want ? 0 : 1);
}
const dir = path.resolve(process.argv[2]), data = async f => fs.existsSync(`${dir}/data/${f}.js`) ? (await import(pathToFileURL(`${dir}/data/${f}.js`).href)).default : {}, joins = await data('joins');
const parts = Object.fromEntries(Object.entries(await data('parts')).map(([k, p]) => [k, { ...p, ...joins[k] }]));
const found = faults(parts, await shapes(`${dir}/model`, new Set(Object.values(parts).flatMap(p => p.nodes || []).flatMap(n => [n, n + '_r']))));
for (const l of found) if (!process.argv[3] || l.includes(process.argv[3])) console.log(l);
console.log(`-- ${Object.keys(parts).length} parts, ${found.length} faults`);
