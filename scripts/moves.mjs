// Does a part run into another one as it comes off its mount? For every car, from the app's own data and 3D files:
//   node scripts/moves.mjs cars/KEY [--job JOB]      every job, or one
//   node scripts/moves.mjs --test                    what it has to notice, and what it has to leave alone
// Looks at the first move of a "pull" and a "fit" and at the way a "turn" lifts off. On its second move the app fades the part out.
// Prints a line for each step where a part goes 2.5 mm or more into others, deepest first, and how deep in cm. 5 means that much or more.
// Parts that sit in their place always touch or overlap a little, so only what the move adds counts:
//   new contact   points of both parts are followed along the way. One that meets the other part from outside, away from where the two already cut
//                 each other at the start, is caught. Depth: how far aside the part would have to be to miss it, so thin sheet counts like a block
//   deeper        where the two already overlap at the start, only what the overlap grows by
// Hoses, wires and other soft parts bend out of the way. They are the ones named "soft" or "clamp" in a kinds.json of car-src/KEY/, if it has any.
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
import { availableParallelism } from 'os'; import { Worker, isMainThread, parentPort, workerData } from 'worker_threads';
import { ROOT, Part, pick, shapes, softParts, v } from './shapes.mjs';
const { Vector3: V, Matrix4, Line3, Box3 } = await import(pathToFileURL(`${ROOT}/lib/three.module.min.js`).href);

// ---- one part past another
const SLACK = .25, WIDE = 5, RINGS = [SLACK, .5, 1, 2, 3, WIDE], NEAR = .3;
// how far along d the point p first goes into Z from outside, or null. `back`: it may already stand that deep in the surface it is pushed into
function enters(Z, p, d, far, back) {
  let half = null;
  for (const [t, way] of Z.walls(p.clone().addScaledVector(d, -back), d, far + back)) {
    const s = t - back; if (way > 0) { if (s >= 0) return s; half = s; } // a surface just behind the start counts if the point stands in it and has most of the wall still ahead
    else if (half != null) { if (s > -2 * half) return 0; half = null; }
  }
  return null;
}
// places where the faces of two parts cut each other
function cuts(P, Z) {
  const out = [], l = new Line3(), I = new Matrix4();
  P.bvh.bvhcast(Z.bvh, I, { intersectsTriangles(a, b) { if (a.intersectsTriangle(b, l, true)) out.push(l.start.clone().add(l.end).multiplyScalar(.5)); return false; } }); return out;
}
function caught(P, Z, w, start, least) {
  let best = least; const far = w.length(), d = w.clone().normalize(), u = new V(...(Math.abs(d.x) < .7 ? [1, 0, 0] : [0, 1, 0])).cross(d).normalize(), s = d.clone().cross(u), { min, max } = Z.box, q = new V();
  const near = P.points.filter(p => { q.copy(p).add(w); return ['x', 'y', 'z'].every(k => Math.min(p[k], q[k]) < max[k] && Math.max(p[k], q[k]) > min[k]); });
  for (const p of pick(near, 1000)) {
    const t = enters(Z, p, d, far, SLACK); if (t == null) continue; const at = p.clone().addScaledVector(d, t);
    if (start.length && (start.some(c => c.distanceToSquared(at) < NEAR * NEAR) || P.inside(at)) || Z.inside(p.clone().addScaledVector(d, -SLACK))) continue; // P was there from the start, as a stud is that goes through a cover
    for (const r of RINGS) if (r > best) { // every line beside it has to run into the same thing
      if (!Array.from({ length: 8 }, (_, i) => i * Math.PI / 4).every(a => { const x = enters(Z, p.clone().addScaledVector(u, r * Math.cos(a)).addScaledVector(s, r * Math.sin(a)), d, far + r, SLACK); return x != null && Math.abs(x - t) <= 3 * r + .2; })) break;
      best = r;
    }
    if (best >= WIDE) break;
  }
  return best;
}
// how deep A, moved by w, stands in B. P: the part that moves, A or B. Where it was at the start doesn't count, such as the hole of a bolt
function into(A, B, w, P) {
  A.points; const L = pick(A.own.map(p => p.clone().add(w)).filter(p => B.box.containsPoint(p)), 250).map(p => [B.far(p), p]).sort((a, b) => b[0] - a[0]).slice(0, 60);
  for (const [d, p] of L) { if (d < .05) break; if (B.inside(p)) { const x = P === A ? p : p.clone().sub(w); if (!P || P.far(x) > SLACK && !P.inside(x)) return d; } }
  return 0;
}
// how deep P, moved by w, goes into Z, in cm. 0 = it comes past
function catches(P, Z, w) {
  const back = w.clone().negate(), start = P.box.intersectsBox(Z.box) ? pick(cuts(P, Z), 4000) : []; let best = caught(Z, P, back, start, caught(P, Z, w, start, 0)); // seen from Z, P comes the other way
  if (start.length) {
    const o = new V(), was = Math.max(into(P, Z, o), into(Z, P, o)), n = Math.max(2, Math.min(8, Math.floor(w.length())));
    for (let i = 1; i <= n; i++) { const x = w.clone().multiplyScalar(i / n), g = Math.max(into(P, Z, x, P), into(Z, P, x.clone().negate(), P)) - was; if (g > Math.max(SLACK, best)) best = g; }
  }
  return best;
}

// ---- the steps of a car
// every first move, and what is on the car then: [step, part, nodes that move, how far in cm, the others, job]
async function plan(dir, only, soft) {
  const data = async f => fs.existsSync(`${dir}/data/${f}.js`) ? import(pathToFileURL(`${dir}/data/${f}.js`).href) : {}, [parts, procs, jobs, checks] = await Promise.all(['parts', 'procedures', 'jobs', 'checks'].map(async f => (await data(f)).default || {})), { files = {} } = await data('areas'), { hood } = await data('groups');
  const nodes = l => (l || []).flatMap(p => parts[p]?.nodes || []), out = [], every = Object.values(parts).flatMap(p => p.nodes).flatMap(n => [n, n + '_r']), spare = new Set(nodes(Object.keys(parts).filter(p => parts[p].spare)).flatMap(n => [n, n + '_r']));
  const bay = (j, s) => (s.area || s.part && !(j.shows || []).includes(s.part) && (parts[s.part].area || files[parts[s.part].file]?.area || 'bay') || j.area || 'bay') === 'bay'; // as in js/app.js: there the app takes the hood off
  const run = (id, j, list, fits) => {
    const on = new Set(every.filter(n => !spare.has(n))), held = {};
    for (const p of list.flatMap(p => typeof p === 'string' ? p : fits.includes(p.ifFitted?.split('/')[0]) ? p.proc : [])) (procs[p]?.steps || []).forEach((s, i) => {
      const off = nodes(s.removes), more = nodes(s.fits), before = { ...held }, was = Object.entries(s.was || {}).filter(([k]) => !s.was[s.part] || k === s.part).slice(0, 1).map(([k, a]) => [nodes([k]), a]);
      for (const h of [s.pose || []].flat()) for (const n of nodes(h.parts)) held[n] = h.deg || (h.move || []).some(Boolean) ? { ...h, was } : null;
      const go = [...new Set([...nodes([s.part]), ...nodes(s.with)])].filter(n => (on.has(n) || more.includes(n)) && !soft.has(n)), m = s.motion, a = parts[s.part]?.axis;
      const w = m?.out ? v(m.out[0]) : m?.kind === 'turn' && m.lift && a ? v(a).normalize().multiplyScalar(m.lift) : null, away = new Set([...go, ...(hood && bay(j, s) ? nodes(hood.parts) : [])]);
      if (w && go.length && (off.some(n => on.has(n)) || more.length)) out.push([`${p} ${i + 1}`, s.part, go.map(n => [n, before[n]]), w.multiplyScalar(10).toArray(), [...new Set([...on, ...more])].filter(n => !away.has(n) && !soft.has(n)).map(n => [n, held[n]]), id]);
      for (const n of more) on.add(n); for (const n of off) on.delete(n);
    });
  };
  for (const id in jobs) if (!only || id === only) {
    const j = jobs[id], ends = Object.entries(checks[id]?.ends || {}), fits = [j, ...ends.map(e => e[1])].map(x => x.installs?.split('/')[0]).filter(Boolean);
    if (j.procedures) run(id, j, j.procedures, fits); for (const [e, x] of ends) if (x.procedures) run(`${id}/${e}`, j, x.procedures, fits);
  }
  return out;
}
// how a pose of the app holds a part. Its turning point follows the part it was made for, as in js/places.js
function stance(h, at) {
  const a = v(h.pivot || [0, 0, 0]).multiplyScalar(10); for (const [ns, p] of h.was) { const L = ns.map(n => at(n)).filter(Boolean); if (L.length) { const b = L[0].box.clone(); L.forEach(q => b.union(q.box)); a.add(b.getCenter(new V())).sub(v(p).multiplyScalar(10)); } }
  return new Matrix4().makeTranslation(...v(h.move || [0, 0, 0]).multiplyScalar(10).add(a).toArray()).multiply(new Matrix4().makeRotationAxis(v(h.axis || [0, 1, 0]).normalize(), (h.deg || 0) * Math.PI / 180)).multiply(new Matrix4().makeTranslation(...a.negate().toArray()));
}

// ---- the work, spread over the processor's cores
const garage = mesh => { const made = {}, part = (n, h) => mesh[n] && (made[n + (h ? JSON.stringify(h) : '')] ||= h ? part(n).moved(stance(h, part)) : new Part(n, mesh[n])); return part; };
if (!isMainThread) { const part = garage(workerData.mesh); parentPort.postMessage(workerData.mine.map(([go, w, o]) => Math.max(...go.map(g => part(...g)).filter(Boolean).map(p => catches(p, part(...o), v(w)))))); }
else if (process.argv[2] === '--test') test();
else {
  const [car, flag, job] = process.argv.slice(2), dir = path.resolve(car), steps = await plan(dir, flag === '--job' && job, softParts(path.basename(dir))), wanted = new Set(steps.flatMap(s => [...s[2], ...s[4]].flatMap(([n, h]) => [n, ...(h?.was || []).flatMap(w => w[0])])));
  const mesh = await shapes(`${dir}/model`, wanted), part = garage(mesh), todo = new Map(), found = new Map();
  for (const [id, name, go, w, rest, from] of steps) {
    const way = new Box3(); for (const g of go) if (part(...g)) { const b = part(...g).box; way.union(b).union(b.clone().translate(v(w))); }
    for (const o of rest) if (part(...o)?.box.intersectsBox(way)) { const k = JSON.stringify([go, w.map(x => x.toFixed(2)), o]); if (!todo.has(k)) todo.set(k, { pair: [go, w, o], steps: new Map() }); todo.get(k).steps.set(`${id}: ${name}`, from); } // a fit along the path of the removal is the same test
  }
  const all = [...todo.values()], n = Math.min(8, availableParallelism(), Math.ceil(all.length / 20));
  await Promise.all(Array.from({ length: n }, (_, k) => { const mine = all.filter((_, i) => i % n === k); return new Promise((ok, no) => new Worker(fileURLToPath(import.meta.url), { workerData: { mesh, mine: mine.map(t => t.pair) } }).on('error', no).on('message', deep => { deep.forEach((d, i) => { if (d) for (const [s, from] of mine[i].steps) found.set(s, [...found.get(s) || [], [d, mine[i].pair[2][0], from]]); }); ok(); })); }));
  for (const [s, L] of found) found.set(s, L.sort((a, b) => b[0] - a[0]).filter((x, i) => L.findIndex(y => y[1] === x[1]) === i)); // one part can be in the way in several jobs
  for (const [s, L] of [...found].sort((a, b) => b[1][0][0] - a[1][0][0])) console.log(`MOVES INTO | ${s} | ${L.map(([d, o]) => `${o} ${d.toFixed(2)}`).join(', ')} | ${L[0][2]}`);
  console.log(`-- ${steps.length} moves past ${all.length} parts, ${found.size} go into something`);
}
function test() {
  const box = (...L) => L.flatMap(([[x, y, z], [a, b, c]]) => { const p = i => [x + (i & 1 ? a : -a) / 2, y + (i & 2 ? b : -b) / 2, z + (i & 4 ? c : -c) / 2]; return [0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5].flatMap(p); });
  const rod = (...L) => L.flatMap(([[x, y, z], r, h]) => Array.from({ length: 24 }, (_, i) => { const at = (j, s) => [x + r * Math.cos(j * Math.PI / 12), y + r * Math.sin(j * Math.PI / 12), z + s * h / 2], a = at(i, -1), b = at(i + 1, -1), c = at(i, 1), d = at(i + 1, 1); return [...a, ...b, ...c, ...b, ...d, ...c, ...a, x, y, z - h / 2, ...b, ...c, ...d, x, y, z + h / 2]; }).flat());
  const P = l => new Part('', new Float32Array(l)), cover = P(box([[0, 0, .1], [20, 20, .2]])), floor = P(box([[0, 0, -1], [30, 30, 2.1]])), sheet = P(box([[0, 0, -.05], [30, 30, .12]])), wall = P(box([[0, 0, 10], [40, 40, .1]])), side = P(box([[10.3, 0, 5], [.1, 30, 8]])), edge = P(box([[10.05, 0, 6], [.3, 30, .1]]));
  const bolt = P(rod([[0, 0, -1], .4, 3], [[0, 0, .6], .7, .4])), stud = P(rod([[5, 5, 2], .4, 6])), holed = P(box([[-2.75, 0, .1], [14.5, 20, .2]], [[7.75, 0, .1], [4.5, 20, .2]], [[5, -2.75, .1], [1, 14.5, .2]], [[5, 7.75, .1], [1, 4.5, .2]]));
  for (const [what, p, q, w, want] of [['cover lifts off the floor it sits in', cover, floor, [0, 0, 15], 0], ['cover is pushed into the floor', cover, floor, [0, 0, -3], 1], ['cover lifts off a thin sheet', cover, sheet, [0, 0, 5], 0], ['cover slides along the sheet', cover, sheet, [8, 0, 0], 0], ['cover is pushed through the sheet', cover, sheet, [0, 0, -5], 1],
    ['cover goes through a thin wall', cover, wall, [0, 0, 15], 1], ['cover stops before the wall', cover, wall, [0, 0, 8], 0], ['cover comes past a side wall', cover, side, [0, 0, 15], 0], ['cover brushes an edge by a millimeter', cover, edge, [0, 0, 15], 0], ['bolt comes out of a block without a hole', bolt, floor, [0, 0, 5], 0], ['bolt goes on into the wall', bolt, wall, [0, 0, 14], 1],
    ['cover without a hole lifts off a stud', cover, stud, [0, 0, 10], 0], ['cover with a hole lifts off the stud', holed, stud, [0, 0, 10], 0], ['cover with a hole slides into the stud', holed, stud, [4, 0, 0], 1]]) {
    const d = catches(p, q, v(w)), ok = d > 0 === !!want; if (!ok) process.exitCode = 1; console.log(ok ? 'ok   ' : 'WRONG', what, '|', d ? d.toFixed(2) : 'free');
  }
}
