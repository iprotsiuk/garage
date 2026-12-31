// The shapes of a car's parts, in cm, out of its 3D files: for moves.mjs and joins.mjs
import fs from 'fs'; import path from 'path'; import { registerHooks } from 'module'; import { fileURLToPath, pathToFileURL } from 'url';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), lib = f => pathToFileURL(`${ROOT}/lib/${f}`).href;
registerHooks({ resolve: (name, at, next) => name === 'three' ? { url: lib('three.module.min.js'), format: 'module', shortCircuit: true } : next(name, at) });
const { Vector3: V, Matrix4, Quaternion, BufferGeometry, BufferAttribute, Ray, DoubleSide } = await import(lib('three.module.min.js')), { MeshBVH } = await import(lib('three-mesh-bvh.module.js')), { MeshoptDecoder } = await import(lib('meshopt_decoder.module.js'));
export const v = a => new V(...a), pick = (a, n) => a.length <= n ? a : Array.from({ length: n }, (_, i) => a[Math.floor(i * (a.length - 1) / (n - 1))]);

// ---- shapes, in cm
const RAYS = [[.93, .31, .21], [-.25, .95, .17], [.13, -.29, .95], [-.61, -.55, -.57], [.4, -.8, -.44]].map(d => v(d).normalize()), ray = new Ray(), hit = {};
export class Part {
  constructor(name, corners) { // corners: x, y, z of three corners per face
    this.name = name; const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(corners, 3)); g.computeBoundingBox(); this.box = g.boundingBox; this.at = corners; this.g = g;
  }
  get bvh() { return this.tree ||= new MeshBVH(this.g, { indirect: true }); }
  moved(M) { const c = this.at.slice(), p = new V(); for (let i = 0; i < c.length; i += 3) p.fromArray(c, i).applyMatrix4(M).toArray(c, i); return new Part(this.name, c); }
  corner(i) { return new V().fromArray(this.at, i * 3); }
  // corners, and points spread evenly over the faces, so that a big flat face isn't only its corners
  get points() {
    if (this.pts) return this.pts;
    const n = this.at.length / 9, seen = new Map(), sum = new Float64Array(n), e = new V(), out = [];
    for (let i = 0; i < n * 3; i++) { const p = this.corner(i), k = `${p.x.toFixed(3)},${p.y.toFixed(3)},${p.z.toFixed(3)}`; if (!seen.has(k)) seen.set(k, p); }
    for (let i = 0; i < n; i++) { const a = this.corner(i * 3); sum[i] = (sum[i - 1] || 0) + this.corner(i * 3 + 1).sub(a).cross(e.copy(this.corner(i * 3 + 2)).sub(a)).length(); }
    const many = Math.min(6000, Math.max(400, seen.size)); let r = 1; const random = () => (r = r * 16807 % 2147483647) / 2147483647;
    for (let k = 0, i = 0; k < many; k++) { while (i < n - 1 && sum[i] < (k + .5) / many * sum[n - 1]) i++; let s = random(), t = random(); if (s + t > 1) { s = 1 - s; t = 1 - t; } const a = this.corner(i * 3); out.push(a.clone().addScaledVector(this.corner(i * 3 + 1).sub(a), s).addScaledVector(this.corner(i * 3 + 2).sub(a), t)); }
    this.own = [...seen.values()]; return this.pts = [...this.own, ...out];
  }
  // where a line from p along d goes in (+) and out (-), in order
  walls(p, d, far) { ray.origin.copy(p); ray.direction.copy(d); return this.bvh.raycast(ray, DoubleSide, 0, far).map(h => [h.distance, h.face.normal.dot(d) < 0 ? 1 : -1]).sort((a, b) => a[0] - b[0]); }
  inside(p) { if (!this.box.containsPoint(p)) return false; let no = 0; for (const d of RAYS) if (!this.walls(p, d, Infinity).reduce((s, w) => s + w[1], 0) && ++no > 1) return false; return true; }
  far(p) { return this.bvh.closestPointToPoint(p, hit).distance; }
}

// ---- the car: its 3D files
const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, KIND = { 5120: [Int8Array, 127], 5121: [Uint8Array, 255], 5122: [Int16Array, 32767], 5123: [Uint16Array, 65535], 5125: [Uint32Array, 1], 5126: [Float32Array, 1] };
export async function shapes(dir, wanted) {
  await MeshoptDecoder.ready; const out = {};
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.glb.txt'))) {
    const raw = fs.readFileSync(`${dir}/${f}`, 'latin1'); if (raw.startsWith('version https://git-lfs')) { console.error(`${dir}/${f} is only a pointer. Get the 3D files first: ./update.py models`); process.exit(2); }
    const b = Buffer.from(raw, 'base64'), n = b.readUInt32LE(12), doc = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), kept = [];
    const view = i => kept[i] ||= (() => {
      const w = doc.bufferViews[i], z = w.extensions?.EXT_meshopt_compression; if (!z) return new Uint8Array(bin.subarray(w.byteOffset || 0, (w.byteOffset || 0) + w.byteLength));
      const to = new Uint8Array(z.count * z.byteStride); MeshoptDecoder.decodeGltfBuffer(to, z.count, z.byteStride, new Uint8Array(bin.subarray(z.byteOffset || 0, (z.byteOffset || 0) + z.byteLength)), z.mode, z.filter); return to;
    })();
    const read = i => {
      const a = doc.accessors[i], [T, top] = KIND[a.componentType], k = SIZE[a.type], w = view(a.bufferView), wide = doc.bufferViews[a.bufferView].byteStride || k * T.BYTES_PER_ELEMENT, to = new Float64Array(a.count * k), one = new T(k), bytes = new Uint8Array(one.buffer);
      for (let j = 0; j < a.count; j++) { const s = (a.byteOffset || 0) + j * wide; bytes.set(w.subarray(s, s + bytes.length)); for (let c = 0; c < k; c++) to[j * k + c] = a.normalized ? Math.max(-1, one[c] / top) : one[c]; }
      return to;
    };
    const walk = (i, up, name) => {
      const o = doc.nodes[i], m = o.matrix ? new Matrix4().fromArray(o.matrix) : new Matrix4().compose(v(o.translation || [0, 0, 0]), new Quaternion(...(o.rotation || [0, 0, 0, 1])), v(o.scale || [1, 1, 1])); m.premultiply(up); name ||= o.name;
      if (o.mesh != null && wanted.has(name)) for (const p of doc.meshes[o.mesh].primitives) {
        const at = read(p.attributes.POSITION), index = p.indices == null ? null : read(p.indices), list = out[name] ||= [], q = new V(), turned = m.determinant() < 0;
        for (let j = 0, all = index ? index.length : at.length / 3; j < all; j++) { const c = turned ? j - j % 3 + [0, 2, 1][j % 3] : j; q.fromArray(at, (index ? index[c] : c) * 3).applyMatrix4(m); list.push(q.x * 10, q.y * 10, q.z * 10); }
      }
      for (const c of o.children || []) walk(c, m, name);
    };
    for (const i of doc.scenes[doc.scene || 0].nodes) walk(i, new Matrix4());
  }
  return Object.fromEntries(Object.entries(out).map(([k, l]) => { const a = new Float32Array(new SharedArrayBuffer(l.length * 4)); a.set(l); return [k, a]; }));
}
// parts that bend: "soft" or "clamp" in a kinds.json of car-src/KEY/, if it has any
export function softParts(key) {
  const top = `${ROOT}/car-src/${key}`, out = new Set(), look = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) if (e.isDirectory() && !['work', 'out', 'built', 'node_modules'].includes(e.name)) look(`${d}/${e.name}`); else if (e.name === 'kinds.json') { const k = JSON.parse(fs.readFileSync(`${d}/${e.name}`)); for (const t of ['soft', 'soft set', 'clamp']) for (const n of k[t] || []) out.add(n); } };
  if (fs.existsSync(top)) look(top); return out;
}
