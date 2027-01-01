// Runs inside the page, for the scripts that open the app: the steps and checks of the jobs, and what can be told about one without drawing it.
import * as THREE from 'three';
import { prefix } from '/js/car.js';
const D = garage.debug, { ray, camera } = D, get = async f => (await import(`/${garage.at}data/${f}.js`)).default, pause = () => new Promise(r => setTimeout(r, 5));

// all 3D files in, nothing drawn until `drawing(true)`
const render = D.renderer.render; export const drawing = on => { D.renderer.render = on ? render : scene => scene.updateMatrixWorld(); }; // what drawing would have done for the parts that are held or moved
export async function all() {
  const { files } = await import(`/${garage.at}data/areas.js`); D.stop(); drawing(false); for (const f in files) await garage.add(f);
  while (!Object.values(D.nodes).every(o => o.meshes.every(m => m.geometry.boundsTree))) await pause();
}

// a page is ready when its files are in and the picture has the size of its place on it, which changes a moment later
const fits = () => { const c = D.renderer.domElement; return Math.abs(D.camera.aspect - c.clientWidth / c.clientHeight) < .001; };
export const ready = async () => { while (!garage.ready() || !fits()) await pause(); };

// the shortest way through the checks to each one, so that what came off on the way is off
const ways = c => { const way = { [c.start]: [] }, queue = [c.start]; for (const k of queue) { const s = c.steps[k], e = c.ends[k], to = s?.run ? [[null, s.to]] : s ? s.answers.map((a, i) => [i, a[1]]) : [[null, e?.then || e?.after?.no]]; for (const [a, n] of to) if (n && !way[n]) { way[n] = [...way[k], [k, a]]; queue.push(n); } } return way; };
// every step and check of one job, of a list of them, or of all, each once a job and on every side it is done on. `open` goes there like a user would, so parts that are off, see-through or held in another position count as they are at that step
export async function steps(only) {
  const C = await get('checks'), J = await get('jobs'), T = [], seen = new Set();
  for (const j in J) { if (only?.length && ![only].flat().includes(j)) continue; for (const side of J[j].sides ? ['driver', 'passenger'] : ['driver']) {
    const set = () => { localStorage['garage-' + prefix + 'side-' + j] = JSON.stringify(side); }, tail = side === 'passenger' ? ' (passenger)' : '', way = C[j]?.start ? ways(C[j]) : {}; set();
    const add = (name, key, s, go) => T.push({ name: name + tail, key, side, s, open: async () => { set(); go(); await ready(); } });
    for (const q in C[j]?.steps || {}) if (C[j].steps[q].ask) add(`${j} check ${q}`, `${j}?${q}`, C[j].steps[q], () => { localStorage['garage-' + prefix + 'check-' + j + (tail && '@passenger')] = JSON.stringify({ path: way[q] || [], at: q }); garage.check(j); });
    for (const id of C[j] ? Object.keys(C[j].ends).map(e => j + '/' + e) : [j]) garage.plan(id).steps.forEach((s, i) => { const u = [j, s.proc, s.i, s.side].join(); if (!seen.has(u)) { seen.add(u); add(`${id} step ${i + 1}`, `${s.proc} ${s.i}`, s, () => { for (const t of ['', '@passenger']) localStorage.removeItem('garage-' + prefix + 'check-' + j + t); garage.guide(id, i); }); } });
  } }
  return T;
}

// ---- does something fly through the camera? The end of a motion can look fine when its middle doesn't, so the whole way is followed
const COLS = 16, ROWS = 12, FULL = .8, GROWS = 2, TOUCH = .5; // it fills the picture from this share on, if it takes this many times less at another moment; closer than 5 cm it is in the camera
export function flight(s) {
  if (!s.motion && !s.pose) return null;
  D.set(0); const own = [...new Set([s.part, ...s.with || [], ...[s.pose || []].flat().flatMap(p => p.parts), ...(s.motion?.also || []).flatMap(a => a.parts)])].filter(Boolean).flatMap(D.of).filter(o => o.visible), list = own.flatMap(o => o.meshes), at = { x: 0, y: 0 }, p = camera.position.clone();
  let most = 0, least = 1, near = Infinity, far = 0, full = 0, close = 0; ray.firstHitOnly = true;
  for (let t = .3; t < 3.9; t += .1) {
    D.animate(t); if (D.state().whole < .3) continue; // faded out
    for (const o of own) o.updateWorldMatrix(true, true); let hit = 0;
    for (let i = 0; i < COLS; i++) for (let j = 0; j < ROWS; j++) { at.x = (i + .5) / COLS * 2 - 1; at.y = (j + .5) / ROWS * 2 - 1; ray.setFromCamera(at, camera); if (ray.intersectObjects(list, false).length) hit++; }
    let d = Infinity; for (const m of list) { m.worldToLocal(p.copy(camera.position)); d = Math.min(d, m.geometry.boundsTree.closestPointToPoint(p).distance * Math.abs(m.getWorldScale(p).x)); }
    const share = hit / COLS / ROWS; if (share > most) { most = share; full = t; } least = Math.min(least, share); if (d < near) { near = d; close = t; } far = Math.max(far, d);
  }
  ray.firstHitOnly = false;
  if (near < TOUCH && far > near * 2) return { when: close, why: 'a part flies through the camera as it moves' };
  return most >= FULL && most >= least * GROWS ? { when: full, why: 'a part fills the picture as it moves' } : null;
}

// ---- is the highlighted part really visible from the step's camera? Worked out with rays
const LIMITS = { area: 150, share: .35, plenty: 1000, sliver: .13 }; // what counts as good: enough of the part in the picture, big enough, and enough of it not behind something solid. Partly covered is fine when plenty of pixels are clear and it's more than a sliver of the part
const narrow = camera.clone(), frustum = new THREE.Frustum(), v = camera.position.clone(), at = { x: 0, y: 0 };
const clear = m => m.material.transparent && m.material.opacity < .5; // window glass hides nothing
const nameOf = o => { while (o && !D.nodes[o.name]) o = o.parent; return o?.name; };
// one look at the part as it is right now: how many pixels of it are in the picture, how much of that is not covered, and by what
function look(id) {
  const W = D.renderer.domElement.clientWidth, H = D.renderer.domElement.clientHeight;
  const own = D.of(id).filter(o => o.visible).flatMap(o => o.meshes), solid = D.solid().filter(m => !clear(m)), mine = new Set(own), lo = [1, 1], hi = [-1, -1];
  for (const m of own) { const p = m.geometry.attributes.position, step = Math.max(1, Math.floor(p.count / 400)); m.updateWorldMatrix(true, false); for (let i = 0; i < p.count; i += step) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).project(camera); if (v.z > 1) continue; for (const [j, q] of [v.x, v.y].entries()) { lo[j] = Math.min(lo[j], q); hi[j] = Math.max(hi[j], q); } } }
  for (const j of [0, 1]) { lo[j] = Math.max(-1, lo[j]); hi[j] = Math.min(1, hi[j]); } if (hi[0] <= lo[0] || hi[1] <= lo[1]) return { area: 0, share: 0, by: [] };
  // only what lies in the part's corner of the picture can cover it
  narrow.copy(camera); narrow.setViewOffset(W, H, (lo[0] + 1) / 2 * W, (1 - hi[1]) / 2 * H, (hi[0] - lo[0]) / 2 * W, (hi[1] - lo[1]) / 2 * H); narrow.updateMatrixWorld();
  frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(narrow.projectionMatrix, narrow.matrixWorldInverse)); const all = [...new Set([...solid.filter(m => frustum.intersectsObject(m)), ...own])];
  const w = (hi[0] - lo[0]) * W / 2, h = (hi[1] - lo[1]) * H / 2, nx = Math.min(22, Math.max(5, Math.ceil(w / 4))), ny = Math.min(22, Math.max(5, Math.ceil(h / 4))), by = {}; let there = 0, seen = 0;
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    at.x = lo[0] + (i + .5) / nx * (hi[0] - lo[0]); at.y = lo[1] + (j + .5) / ny * (hi[1] - lo[1]); ray.setFromCamera(at, camera); ray.firstHitOnly = true;
    if (!ray.intersectObjects(own, false).length) continue; there++; const first = ray.intersectObjects(all, false)[0]; if (mine.has(first.object)) seen++; else { const n = nameOf(first.object); by[n] = (by[n] || 0) + 1; }
  }
  ray.firstHitOnly = false; const cell = w * h / nx / ny; return { area: Math.round(seen * cell), whole: Math.round(there * cell), share: there ? +(seen / there).toFixed(2) : 0, by: Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 2).map(b => b[0]) };
}
export function sight(s) {
  if (!s.part) return null;
  let r = null; for (const t of [0, 2.6]) { D.set(t); D.set(t); const l = look(s.part); if (!r || l.area * l.share > r.area * r.share) r = l; } // before and while the part moves
  return { ...r, why: !r.whole ? 'not in the picture' : r.share < (r.area >= LIMITS.plenty ? LIMITS.sliver : LIMITS.share) ? `${Math.round(100 - r.share * 100)} % hidden behind ${r.by.join(' and ')}` : r.area < LIMITS.area ? `too small, ${r.area} pixels` : null };
}

// ---- a fingerprint of what a step shows. The same in two versions of the app: the same picture
const sums = new WeakMap(), hash = (text, h = 2166136261) => { for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619); return h >>> 0; };
const shape = g => { let h = sums.get(g); if (h === undefined) { h = 2166136261; for (const a of [...Object.values(g.attributes), g.index]) if (a) { const b = new Uint8Array(a.array.buffer, a.array.byteOffset, a.array.byteLength); for (let i = 0; i < b.length; i++) h = Math.imul(h ^ b[i], 16777619); } sums.set(g, h); } return h; };
const paint = m => [m.name, m.color?.getHex(), m.roughness, m.metalness, m.opacity, m.transparent, !!m.map].join();
export function print(s) {
  const round = a => Array.from(a, x => Math.round(x * 100)).join(), out = [];
  for (const t of [0, 2.6]) {
    D.set(t); camera.updateMatrixWorld(); frustum.setFromProjectionMatrix(narrow.projectionMatrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); out.push(round(camera.matrixWorld.elements));
    for (const n in D.nodes) { const o = D.nodes[n]; if (o.visible) for (const m of o.meshes) if (m.visible && m.layers.mask !== 2 && frustum.intersectsObject(m)) out.push([n, o.fade.to, !!m.userData.thin, !!m.userData.skin, shape(m.geometry), paint(m.userData.base), round(m.matrixWorld.elements)].join()); }
  }
  return hash(JSON.stringify([s.motion, s.measure, out.sort()]));
}
