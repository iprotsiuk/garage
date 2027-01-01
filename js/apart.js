// The car taken apart on the screen: where each object goes, worked out from its shape and place alone, so that every car has it.
// Big objects make layers: what wraps around others is lifted off them, flat ones at the sides and the ends go outward.
// A small one belongs to the bigger one it touches, goes wherever that goes, and comes off it by a little. Lengths in model units, 1 = 10 cm
const AXES = [0, 1, 2], CELL = .5, LEAST = 1.2; // the least size of something that others sit on
const pair = n => n.endsWith('_r') ? n.slice(0, -2) : n + '_r';

// `list`: [{ n: name, p: points on its surface, x, y, z, x, y, z..., on: names of what it is known to sit on }]. Returns { name: [x, y, z] }, how far each one goes
export function layout(list) {
  const all = new Map(), out = {};
  for (const { n, p, on } of list) {
    if (!p.length) continue; const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < p.length; i++) { const a = i % 3; if (p[i] < lo[a]) lo[a] = p[i]; if (p[i] > hi[a]) hi[a] = p[i]; }
    const ext = AXES.map(a => hi[a] - lo[a]); all.set(n, { n, p, on: on || [], lo, hi, ext, mid: AXES.map(a => (lo[a] + hi[a]) / 2), size: Math.hypot(...ext), kids: [], up: null, go: [0, 0, 0] });
  }
  if (!all.size) return out;
  const items = [...all.values()], lo = AXES.map(a => Math.min(...items.map(o => o.lo[a]))), hi = AXES.map(a => Math.max(...items.map(o => o.hi[a]))), ext = AXES.map(a => hi[a] - lo[a]), long = Math.max(...ext);
  const car = { n: '', ext, mid: AXES.map(a => (lo[a] + hi[a]) / 2), size: long, kids: [], go: [0, 0, 0] };
  // the right side does the same as the left
  const copied = o => o.n.endsWith('_r') && all.has(pair(o.n)), big = o => o.size > long * .15;
  belong(items.filter(o => !copied(o) && !big(o)), items, all);
  for (const o of items) if (!copied(o)) (o.up || car).kids.push(o);
  for (const o of [car, ...items.sort((a, b) => b.size - a.size)]) for (const way of ways(o, o === car)) { if (o === car) for (const k of way.list) k.way = way; stack(way, o, o === car); }
  // each one goes along with what it sits on
  const far = new Map();
  function goes(o) {
    if (!o) return [0, 0, 0]; if (far.has(o)) return far.get(o); const t = copied(o) ? all.get(pair(o.n)) : o, up = t === o ? o.up : t.up && (all.get(pair(t.up.n)) || t.up);
    far.set(o, [0, 0, 0]); // in case two of them sit on each other
    const g = goes(up), go = [g[0] + (t === o ? t.go[0] : -t.go[0]), g[1] + t.go[1], g[2] + t.go[2]]; far.set(o, go); return go;
  }
  for (const o of items) out[o.n] = goes(o); return out;
}

// what each small object sits on: what is written down, or the bigger one that it touches at the most places
function belong(small, items, all) {
  const gap = (a, b) => Math.hypot(...AXES.map(x => Math.max(0, a.lo[x] - b.hi[x], b.lo[x] - a.hi[x]))), SIZE = 1 << 17, mix = (x, y, z) => (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & SIZE - 1;
  // points of everything others can sit on, by the cell they are in: a list for each, `first` one and the one `after` it. Points closer together than .2 count once
  const hosts = items.filter(o => o.size > LEAST), most = hosts.reduce((n, o) => n + o.p.length / 3, 0), first = new Int32Array(SIZE).fill(-1), last = new Int32Array(SIZE).fill(-1), after = new Int32Array(most), from = new Int32Array(most), at = new Float32Array(most * 3); let n = 0;
  hosts.forEach((o, i) => {
    for (let j = 0; j < o.p.length; j += 3) {
      const x = o.p[j], y = o.p[j + 1], z = o.p[j + 2], spot = mix(Math.floor(x * 5), Math.floor(y * 5), Math.floor(z * 5)); if (last[spot] === i) continue; last[spot] = i;
      const c = mix(Math.floor(x / CELL), Math.floor(y / CELL), Math.floor(z / CELL)); after[n] = first[c]; first[c] = n; from[n] = i; at[n * 3] = x; at[n * 3 + 1] = y; at[n++ * 3 + 2] = z;
    }
  });
  const best = new Float32Array(hosts.length), sum = new Float32Array(hosts.length), sizes = Float32Array.from(hosts, o => o.size), FAR = CELL * CELL;
  for (const o of small) {
    const known = o.on.map(n => all.get(n)).filter(b => b && b.size > o.size && gap(o, b) < 1).sort((a, b) => a.size - b.size)[0]; if (known) { o.up = known; continue; }
    const step = 3 * Math.max(1, Math.floor(o.p.length / 72)), least = o.size * 1.5; sum.fill(0);
    for (let i = 0; i < o.p.length; i += step) {
      const x = o.p[i], y = o.p[i + 1], z = o.p[i + 2], X = Math.floor(x / CELL), Y = Math.floor(y / CELL), Z = Math.floor(z / CELL); best.fill(FAR);
      for (let a = X - 1; a < X + 2; a++) for (let b = Y - 1; b < Y + 2; b++) for (let c = Z - 1; c < Z + 2; c++) for (let j = first[mix(a, b, c)]; j >= 0; j = after[j]) { const t = from[j]; if (sizes[t] < least) continue; const d = (at[j * 3] - x) ** 2 + (at[j * 3 + 1] - y) ** 2 + (at[j * 3 + 2] - z) ** 2; if (d < best[t]) best[t] = d; }
      for (let t = 0; t < best.length; t++) if (best[t] < FAR) sum[t] += Math.exp(-4 * best[t]);
    }
    let top = 0; for (let t = 0; t < sum.length; t++) if (sum[t] > top && hosts[t] !== o) { top = sum[t]; o.up = hosts[t]; }
    // it touches nothing: the nearest bigger one
    if (!o.up) { let near = Infinity; for (const t of hosts) if (t.size > least) { const d = gap(o, t) + t.size * .02; if (d < near) { near = d; o.up = t; } } }
  }
}

// which way each one comes off `o`: along the axis in which it is flat and far from the middle. Returns lists of those that go the same way
function ways(o, whole) {
  const found = new Map();
  for (const k of o.kids) {
    const most = Math.max(...k.ext, .01), score = AXES.map(a => { const off = (k.mid[a] - o.mid[a]) / Math.max(.3, o.ext[a] / 2); return Math.min(1.2, Math.abs(off)) * (1.15 - k.ext[a] / most) * Math.sign(off || 1); });
    let a = AXES.reduce((x, y) => Math.abs(score[y]) > Math.abs(score[x]) ? y : x), s = Math.sign(score[a]) || 1; const out = Math.abs(k.mid[a] - o.mid[a]) / Math.max(.3, o.ext[a] / 2);
    if (whole && (a === 1 || Math.abs(score[a]) < .35 || out < .6)) { a = 1; s = 1; } // from the whole car only what is at its edge goes outward
    else if (o.way?.a === a && a !== 1) s = (o.way.s > 0 ? k.hi[a] - o.hi[a] : o.lo[a] - k.lo[a]) > .05 ? o.way.s : -o.way.s; // what is inside a door comes out on its inner side
    const key = a * 2 + (s > 0); if (!found.has(key)) found.set(key, { a, s, list: [] }); found.get(key).list.push(k);
  }
  return found.values();
}

// those that go the same way, in order: one that covers another goes farther
function stack({ a, s, list }, o, whole) {
  const up = whole && a === 1, [b, c] = AXES.filter(x => x !== a), edge = k => s > 0 ? k.hi[a] : -k.lo[a], back = k => s > 0 ? k.lo[a] : -k.hi[a], level = k => edge(k) + k.mid[a] * s * (up ? 1 : .2), lap = (k, j, x) => Math.min(k.hi[x], j.hi[x]) - Math.max(k.lo[x], j.lo[x]) > .1 * Math.min(k.ext[x], j.ext[x]), done = [], to = new Map(); list.sort((x, y) => level(x) - level(y));
  for (const k of list) {
    let d = up ? 0 : whole ? o.size * .12 : Math.min(3, .25 + .45 * k.ext[a] + .12 * k.size);
    for (const j of done) if (lap(k, j, b) && lap(k, j, c)) d = Math.max(d, to.get(j) + (up ? Math.max(.04 * o.size, .7 * (edge(j) - back(k))) : whole ? .05 * o.size : .15 + .3 * Math.min(k.ext[a], 2)));
    to.set(k, d); done.push(k);
  }
  // a tall pile is pressed together, so that all of it can be seen from close enough
  const room = whole ? o.size * (up ? .6 : .3) : Math.max(1.5, Math.min(6, o.size * .6)), f = Math.min(1, room / (Math.max(...to.values()) || 1)); for (const k of list) k.go[a] = to.get(k) * f * s;
}
