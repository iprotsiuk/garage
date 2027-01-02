// Makes a compressed model file smaller without a change that shows: node shrink.mjs IN.glb OUT.glb PACKAGES   (the folder with node_modules)
// IN.glb comes from `gltf-transform optimize`, as README.md says. Every object, name, material, and place stays. What goes:
// - faces that are buried inside their own part, which no view and no step of a job can show
// - triangles on surfaces that stay within the tolerance without them: at most 0.15 mm, and less for small and thin pieces
// - the shape of a part on the right that mirrors the one on the left: both use one. Where only some of its materials do, such as all but the letters on a switch, those are shared
// - unused bits of the numbers: places to 0.05 mm, and the shade to 1 in 32. And the bookkeeping that is repeated for every part
// - the grain of the surfaces deep inside the car. Elsewhere its pictures get smaller
// A file that has been through here is only copied, so the tolerance never adds up.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { createRequire, registerHooks } from 'module';
import { fileURLToPath, pathToFileURL } from 'url';
import { Worker, isMainThread, parentPort, workerData } from 'worker_threads';
const MARK = 'shrink.mjs';
// how far a surface may move: as a share of a piece's thickness (THIN), at most in mm, as a share of its length, and at least in mm. `turn`: how far off a normal or the shade may be where that counts as much as the whole distance
const THIN = 0.015;
const USUAL = { most: 0.15, size: 0.001, least: 0.01, turn: 0.8 },
  CLOSE = { most: 0.02, size: 1, least: 0.02, turn: 0.05 };
// small parts that are looked at closely, and labels that lie on a surface
const CAREFUL =
  /^(taillight_cover|vanity_mirror|power_split_|reduction_|differential_ring_gear|curtain_airbag_clips|valve_seats|condenser|washer_filler|inverter_coolant_tank)/;
// right parts that mirror the left ones: how far apart their points may be (1 = 10 cm), and how different their shade on average, of 255
const NEAR = 0.002,
  SHADE = 10;
const GLOSSY = /^(body|base)\b/; // paint and wheels, whose reflections need the full 8 bits for the directions of their surfaces. The others get 7
// files of parts deep inside the car, which go without the grain of their surfaces
const SMOOTH = /^(geartrain|internals|heater|fuel|safety|belts)\b/;
const LIB = new URL('../../lib/', import.meta.url).href,
  packed = name => import(pathToFileURL(createRequire(path.resolve(process.argv[4], 'x')).resolve(name)).href);

// ---- faces that no ray leaves from, with only their own part around them
const N = 96,
  dirs = Array.from({ length: N }, (_, i) => {
    const y = 1 - (2 * (i + 0.5)) / N,
      r = Math.sqrt(1 - y * y),
      a = i * 2.399963;
    return [r * Math.cos(a), y, r * Math.sin(a)];
  });
async function buried() {
  registerHooks({ resolve: (n, at, next) => (n === 'three' ? { url: LIB + 'three.module.min.js', format: 'module', shortCircuit: true } : next(n, at)) });
  const { BufferGeometry, BufferAttribute, Ray, Vector3: V, DoubleSide } = await import(LIB + 'three.module.min.js'),
    { MeshBVH } = await import(LIB + 'three-mesh-bvh.module.js');
  let at = -1,
    t;
  parentPort.on('message', ({ id, P, a: lo, b: hi }) => {
    const nt = P.length / 9;
    const ray = new Ray();
    if (at !== id) {
      at = id;
      const g = new BufferGeometry();
      g.setAttribute('position', new BufferAttribute(P, 3));
      t = new MeshBVH(g, { indirect: true, maxLeafTris: 6 });
    }
    const vis = new Uint8Array(nt);
    const a = new V(),
      b = new V(),
      c = new V(),
      n = new V(),
      p = new V();
    let last = 0;
    for (let i = lo; i < hi; i++) {
      a.fromArray(P, i * 9);
      b.fromArray(P, i * 9 + 3);
      c.fromArray(P, i * 9 + 6);
      n.copy(b).sub(a).cross(p.copy(c).sub(a));
      const ar = n.length();
      if (ar < 1e-12) {
        vis[i] = 2;
        continue;
      }
      n.multiplyScalar(1 / ar);
      const W = [
        [1 / 3, 1 / 3],
        [0.02, 0.02],
        [0.96, 0.02],
        [0.02, 0.96],
        [0.49, 0.49],
        [0.02, 0.49],
        [0.49, 0.02],
      ];
      if (ar > 0.05) for (let u = 0.1; u < 0.95; u += 0.2) for (let v = 0.1; u + v < 0.95; v += 0.2) W.push([u, v]);
      seek: for (const [u, v] of W) {
        for (const sd of [1, -1]) {
          for (let j = 0; j < N; j++) {
            const d = dirs[(last + j) % N],
              e = d[0] * n.x + d[1] * n.y + d[2] * n.z;
            if (e * sd < 0.03) continue;
            ray.origin
              .copy(a)
              .multiplyScalar(1 - u - v)
              .addScaledVector(b, u)
              .addScaledVector(c, v)
              .addScaledVector(n, sd * 5e-4);
            ray.direction.set(...d);
            if (!t.raycastFirst(ray, DoubleSide)) {
              vis[i] = 1;
              last = (last + j) % N;
              break seek;
            }
          }
        }
      }
    }

    parentPort.postMessage({ id, lo, vis: vis.slice(lo, hi) });
  });
}

// The shade has the same number three times for red, green, and blue. Each of the three is packed on its own, and git packs what repeats only where it
// starts at the same place in the text of the file, which has 4 letters for 3 bytes. So every run is made a multiple of 3 bytes long, with numbers written the long way round
function packShade(src, count) {
  const out = [0xa0];
  let last = src.subarray(0, 4);
  for (let at = 0; at < count; at += 256) {
    const n = Math.min(256, count - at),
      groups = Math.ceil(n / 16);
    for (let c = 0; c < 4; c++) {
      const d = new Uint8Array(groups * 16);
      for (let i = 0, p = last[c]; i < n; i++) {
        const v = src[(at + i) * 4 + c],
          e = (v - p) & 255;
        d[i] = e & 128 ? ~(e << 1) & 255 : e << 1;
        p = v;
      }
      const list = Array.from({ length: groups }, (_, g) => {
        const v = d.subarray(g * 16, g * 16 + 16),
          size = b => 2 * b + (b < 8 ? v.filter(x => x >= (1 << b) - 1).length : 0);
        return { v, bits: v.some(x => x) ? [2, 4, 8].reduce((a, b) => (size(b) < size(a) ? b : a)) : 0, long: 0 };
      });
      const few = g => g.v.filter(x => x < (1 << g.bits) - 1).length,
        size = g => 2 * g.bits + (g.bits && g.bits < 8 ? 16 - few(g) + g.long : 0);
      let more = (3 - ((Math.ceil(groups / 4) + list.reduce((a, g) => a + size(g), 0)) % 3)) % 3;
      if (c === 3) more = 0;
      for (const g of list) {
        if (more && g.bits && g.bits < 8 && few(g) >= more) [g.long, more] = [more, 0];
      }
      for (const g of list) if (more && !g.bits) [g.bits, g.long, more] = [2, more - 1, 0]; // 4 bytes in place of none
      for (const g of list) if (more && g.bits === 8) [g.bits, more] = [4, (more + 3 - ((size({ ...g, bits: 4 }) - 16) % 3) + 3) % 3];
      const head = new Uint8Array(Math.ceil(groups / 4));
      list.forEach((g, i) => (head[i >> 2] |= [0, 0, 1, 0, 2, 0, 0, 0, 3][g.bits] << ((i & 3) * 2)));
      out.push(...head);
      for (const { v, bits, long } of list) {
        if (!bits) continue;
        if (bits === 8) {
          out.push(...v);
          continue;
        }
        const top = (1 << bits) - 1,
          extra = [];
        let left = long,
          byte = 0;
        v.forEach((x, i) => {
          const far = x >= top || (left && left--);
          if (far) extra.push(x);
          byte = (byte << bits) | (far ? top : x);
          if ((i + 1) % (8 / bits) === 0) {
            out.push(byte & 255);
            byte = 0;
          }
        });
        out.push(...extra);
      }
    }
    last = src.subarray((at + n - 1) * 4, (at + n) * 4);
  }
  out.push(...new Array(28).fill(0), ...src.subarray(0, 4));
  return Uint8Array.from(out);
}

async function main() {
  const { MeshoptDecoder: D, MeshoptEncoder: E, MeshoptSimplifier: S } = await packed('meshoptimizer');
  await D.ready;
  await E.ready;
  await S.ready;
  S.useExperimentalFeatures = true;
  const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array },
    NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
  function read(f) {
    const b = fs.readFileSync(f),
      n = b.readUInt32LE(12),
      d = JSON.parse(b.subarray(20, 20 + n)),
      bin = b.subarray(28 + n),
      V = [];
    const view = i =>
      (V[i] ??= (() => {
        const w = d.bufferViews[i],
          z = w.extensions?.EXT_meshopt_compression;
        if (!z) return new Uint8Array(bin.subarray(w.byteOffset || 0, (w.byteOffset || 0) + w.byteLength));
        const to = new Uint8Array(z.count * z.byteStride);
        D.decodeGltfBuffer(to, z.count, z.byteStride, new Uint8Array(bin.subarray(z.byteOffset || 0, (z.byteOffset || 0) + z.byteLength)), z.mode, z.filter);
        return to;
      })());
    const acc = i => {
      const a = d.accessors[i],
        T = CT[a.componentType],
        k = NC[a.type],
        w = view(a.bufferView),
        st = d.bufferViews[a.bufferView].byteStride || k * T.BYTES_PER_ELEMENT,
        out = new T(a.count * k);
      const q = new DataView(w.buffer, w.byteOffset);
      const g = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32' }[a.componentType];
      for (let j = 0; j < a.count; j++) for (let c = 0; c < k; c++) out[j * k + c] = q[g]((a.byteOffset || 0) + j * st + c * T.BYTES_PER_ELEMENT, true);
      return out;
    };
    const sc = {};
    for (const o of d.nodes) if (o.mesh != null) sc[o.mesh] = o.scale?.[0] ?? 1;
    const prims = [];
    d.meshes.forEach((m, mi) =>
      m.primitives.forEach(p => {
        const a = p.attributes;
        prims.push({
          p,
          mi,
          scale: sc[mi] / 32767,
          mat: d.materials[p.material],
          pos: acc(a.POSITION),
          nor: a.NORMAL != null ? acc(a.NORMAL) : null,
          col: a.COLOR_0 != null ? acc(a.COLOR_0) : null,
          uv: a.TEXCOORD_0 != null ? (u => (u instanceof Uint16Array ? Int16Array.from(u, v => Math.round((v * 32767) / 65535)) : u))(acc(a.TEXCOORD_0)) : null,
          ix: Uint32Array.from(acc(p.indices)),
        });
      }),
    );
    const images = (d.images || []).map(im => view(im.bufferView));
    return { d, prims, images, bytes: b.length };
  }
  function write({ d, prims, images }, twins) {
    const views = [],
      chunks = [];
    let at = 0;
    const push = buf => {
      while (at % 4) {
        chunks.push(new Uint8Array(1));
        at++;
      }
      const r = at;
      chunks.push(buf);
      at += buf.length;
      return r;
    };
    d.accessors = [];
    let fall = 0;
    const pack = (src, count, stride, mode, filter, target, shade) => {
      const enc = shade ? packShade(src, count) : E.encodeGltfBuffer(src, count, stride, mode, 0);
      const v = {
        buffer: 1,
        byteOffset: fall,
        byteLength: count * stride,
        ...(mode === 'ATTRIBUTES' ? { byteStride: stride } : {}),
        ...(target ? { target } : {}),
        extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: push(enc), byteLength: enc.length, byteStride: stride, count, mode, ...(filter ? { filter } : {}) } },
      };
      fall += count * stride;
      fall += (4 - (fall % 4)) % 4;
      views.push(v);
    };
    d.bufferViews = views;
    images.forEach((im, i) => {
      const r = push(im);
      views.push({ buffer: 0, byteOffset: r, byteLength: im.length });
      d.images[i].bufferView = views.length - 1;
    });
    // vertices in the order of use
    for (const q of prims) {
      const [remap, n] = E.reorderMesh(q.ix, true, true);
      const g = (a, k) => {
        if (!a) return a;
        const r = new a.constructor(n * k);
        for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) for (let c = 0; c < k; c++) r[remap[i] * k + c] = a[i * k + c];
        return r;
      };
      q.pos = g(q.pos, 3);
      q.nor = g(q.nor, 3);
      q.col = g(q.col, 4);
      q.uv = g(q.uv, 2);
      q.n = n;
    }
    const put = (list, get, size, stride, T, fill, ct, type, norm, key, mode = 'ATTRIBUTES', filter, target = 34962) => {
      if (!list.length) return;
      const total = list.reduce((a, q) => a + get(q).length / size, 0),
        el = stride / T.BYTES_PER_ELEMENT,
        buf = new T(total * el);
      let j = 0;
      const vi = views.length;
      for (const q of list) {
        const a = get(q),
          n = a.length / size,
          acc = { bufferView: vi, byteOffset: j * stride, componentType: ct, count: n, type, ...(norm ? { normalized: true } : {}) };
        if (!acc.byteOffset) delete acc.byteOffset;
        if (key === 'POSITION') {
          const lo = [1e9, 1e9, 1e9],
            hi = [-1e9, -1e9, -1e9];
          for (let i = 0; i < n; i++)
            for (let c = 0; c < 3; c++) {
              lo[c] = Math.min(lo[c], a[i * 3 + c]);
              hi[c] = Math.max(hi[c], a[i * 3 + c]);
            }
          acc.min = lo;
          acc.max = hi;
        }
        for (let i = 0; i < n; i++) {
          for (let c = 0; c < size; c++) buf[j * el + c] = a[i * size + c];
          if (fill != null) buf[j * el + size] = fill;
          j++;
        }
        d.accessors.push(acc);
        if (key === 'INDEX') q.p.indices = d.accessors.length - 1;
        else q.p.attributes[key] = d.accessors.length - 1;
      }
      let src = new Uint8Array(buf.buffer);
      if (filter === 'OCTAHEDRAL') {
        const f = new Float32Array(total * 4);
        for (let i = 0; i < total; i++) {
          const x = buf[i * 4],
            y = buf[i * 4 + 1],
            z = buf[i * 4 + 2],
            l = Math.hypot(x, y, z) || 1;
          f[i * 4] = x / l;
          f[i * 4 + 1] = y / l;
          f[i * 4 + 2] = z / l;
        }
        src = E.encodeFilterOct(f, total, 4, GLOSSY.test(path.basename(from)) ? 8 : 7);
      }
      pack(src, total, stride, mode, filter, target, key === 'COLOR_0');
    };
    for (const q of prims) {
      q.p.attributes = {};
    }
    const big = prims.filter(q => q.n > 65535),
      small = prims.filter(q => q.n <= 65535);
    put(small, q => q.ix, 1, 2, Uint16Array, null, 5123, 'SCALAR', false, 'INDEX', 'TRIANGLES', null, 34963);
    put(big, q => q.ix, 1, 4, Uint32Array, null, 5125, 'SCALAR', false, 'INDEX', 'TRIANGLES', null, 34963);
    put(prims, q => q.pos, 3, 8, Int16Array, 0, 5122, 'VEC3', true, 'POSITION');
    put(
      prims.filter(q => q.nor),
      q => q.nor,
      3,
      4,
      Int8Array,
      0,
      5120,
      'VEC3',
      true,
      'NORMAL',
      'ATTRIBUTES',
      'OCTAHEDRAL',
    );
    put(
      prims.filter(q => q.col),
      q => q.col,
      4,
      4,
      Uint8Array,
      null,
      5121,
      'VEC4',
      true,
      'COLOR_0',
    );
    put(
      prims.filter(q => q.uv),
      q => q.uv,
      2,
      4,
      Int16Array,
      null,
      5122,
      'VEC2',
      true,
      'TEXCOORD_0',
    );
    for (const [p, left] of twins) [p.attributes, p.indices] = [left.attributes, left.indices];
    while (at % 4) {
      chunks.push(new Uint8Array(1));
      at++;
    }
    d.buffers = [{ byteLength: at }, { byteLength: fall, extensions: { EXT_meshopt_compression: { fallback: true } } }];
    let j = Buffer.from(JSON.stringify(d));
    j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]);
    const h = Buffer.alloc(20);
    h.write('glTF');
    h.writeUInt32LE(2, 4);
    h.writeUInt32LE(28 + j.length + at, 8);
    h.writeUInt32LE(j.length, 12);
    h.write('JSON', 16);
    const k = Buffer.alloc(8);
    k.writeUInt32LE(at, 0);
    k.write('BIN\0', 4);
    return Buffer.concat([h, j, k, ...chunks]);
  }
  function simplify(q, mm, turn) {
    const n = q.pos.length / 3,
      P = Float32Array.from(q.pos, v => v * q.scale * 100),
      k = q.col ? 4 : 3,
      A = new Float32Array(n * k);
    for (let i = 0; i < n; i++) {
      for (let c = 0; c < 3; c++) A[i * k + c] = q.nor ? q.nor[i * 3 + c] / 127 : 0;
      if (q.col) A[i * k + 3] = q.col[i * 4] / 255;
    }
    [q.ix] = S.simplifyWithAttributes(q.ix, P, 3, A, k, Array(k).fill((0.5 * mm) / turn), null, 0, mm, ['LockBorder', 'ErrorAbsolute']);
  }
  // one vertex for all that are the same
  const weld = q => {
    const n = q.pos.length / 3,
      m = new Map(),
      r = new Uint32Array(n);
    for (let i = 0; i < n; i++) {
      const k = [q.pos, q.nor, q.uv].map((a, j) => (a ? a.subarray(i * [3, 3, 2][j], (i + 1) * [3, 3, 2][j]).join() : '')).join(';') + ';' + (q.col ? q.col[i * 4] : '');
      let j = m.get(k);
      if (j == null) m.set(k, (j = i));
      r[i] = j;
    }
    for (let i = 0; i < q.ix.length; i++) q.ix[i] = r[q.ix[i]];
  };
  // no triangle without a surface, and none twice
  const clean = q => {
    const o = [],
      seen = new Set();
    for (let i = 0; i < q.ix.length; i += 3) {
      const [a, b, c] = [q.ix[i], q.ix[i + 1], q.ix[i + 2]],
        e = (a, b) => q.pos[a * 3] === q.pos[b * 3] && q.pos[a * 3 + 1] === q.pos[b * 3 + 1] && q.pos[a * 3 + 2] === q.pos[b * 3 + 2];
      if (e(a, b) || e(b, c) || e(a, c)) continue;
      const w = i => q.pos[i * 3] + ',' + q.pos[i * 3 + 1] + ',' + q.pos[i * 3 + 2],
        t = [w(a), w(b), w(c)],
        m = t.indexOf([...t].sort()[0]),
        k = t[m] + ';' + t[(m + 1) % 3] + ';' + t[(m + 2) % 3];
      if (seen.has(k)) continue;
      seen.add(k);
      o.push(a, b, c);
    }
    q.ix = Uint32Array.from(o);
  };

  // each loose piece on its own, with a tolerance that follows its thickness and its length
  function simplifyParts(q, { most, size, least, turn }) {
    const n = q.pos.length / 3,
      up = new Int32Array(n).map((_, i) => i),
      top = a => {
        while (up[a] !== a) a = up[a] = up[up[a]];
        return a;
      },
      at = new Map();
    for (let i = 0; i < n; i++) {
      const k = q.pos[i * 3] + ',' + q.pos[i * 3 + 1] + ',' + q.pos[i * 3 + 2],
        j = at.get(k);
      if (j == null) at.set(k, i);
      else up[top(i)] = top(j);
    }
    for (let i = 0; i < q.ix.length; i += 3) {
      const a = top(q.ix[i]);
      up[top(q.ix[i + 1])] = a;
      up[top(q.ix[i + 2])] = a;
    }
    const C = new Map();
    for (let i = 0; i < q.ix.length; i += 3) {
      const a = top(q.ix[i]);
      let c = C.get(a);
      if (!c) C.set(a, (c = []));
      c.push(q.ix[i], q.ix[i + 1], q.ix[i + 2]);
    }
    const all = [];
    const by = new Map();
    for (const c of C.values()) {
      if (c.length <= 36) {
        for (const i of c) all.push(i);
        continue;
      }
      const lo = [1e9, 1e9, 1e9],
        hi = [-1e9, -1e9, -1e9];
      for (const i of c)
        for (let k = 0; k < 3; k++) {
          const v = q.pos[i * 3 + k];
          if (v < lo[k]) lo[k] = v;
          if (v > hi[k]) hi[k] = v;
        }
      const e = hi.map((h, k) => (h - lo[k]) * q.scale * 100).sort((a, b) => a - b);
      const thick = e[0] > 0.01 ? e[0] : e[1];
      const mm = Math.max(least, Math.min(most, thick * THIN, e[2] * size)),
        b = Math.round(Math.log2(mm / least) * 2);
      let l = by.get(b);
      if (!l) by.set(b, (l = []));
      for (const i of c) l.push(i);
    }
    for (const [b, l] of by) {
      q.ix = Uint32Array.from(l);
      simplify(q, least * 2 ** (b / 2), turn);
      for (const i of q.ix) all.push(i);
    }
    q.ix = Uint32Array.from(all);
  }

  const [, , from, to] = process.argv,
    m = read(from);
  if ((m.d.asset.generator || '').includes(MARK)) {
    fs.copyFileSync(from, to);
    console.log(path.basename(to) + ': done before, copied');
    return;
  }
  if (!m.d.extensionsUsed?.includes('EXT_meshopt_compression') || m.d.nodes.some(o => o.mesh != null && (o.matrix || o.children)))
    throw new Error(from + ': compress it with gltf-transform first, as README.md says');
  if (SMOOTH.test(path.basename(from))) {
    for (const q of m.prims) q.uv = null;
    for (const t of m.d.materials || []) delete t.normalTexture;
    for (const k of ['images', 'textures', 'samplers']) delete m.d[k];
    m.images = [];
  }
  const count = () => m.prims.reduce((a, q) => a + q.ix.length / 3, 0),
    was = count(),
    by = {};
  m.prims.forEach(q => (by[q.mi] ??= []).push(q));
  // a part on the car's right that mirrors the one on the left uses its shape, turned around by a scale below 0
  const places = (mesh, flip, list = by[mesh]) => {
    const o = m.d.nodes.find(o => o.mesh === mesh),
      t = o.translation || [0, 0, 0],
      out = new Map();
    for (const q of list) {
      const s = (o.scale?.[0] ?? 1) / 32767;
      for (let i = 0; i < q.pos.length / 3; i++) {
        const k = [0, 1, 2].map(c => Math.floor(((t[c] + q.pos[i * 3 + c] * s) * (c || !flip ? 1 : -1)) / NEAR)).join();
        if (!out.has(k)) out.set(k, q.col ? q.col[i * 4] : 255);
      }
    }
    return out;
  };
  const same = (A, B) => {
    let off = 0;
    for (const [k, shade] of A) {
      const at = k.split(',').map(Number);
      let best = 999;
      for (let i = 0; i < 27 && best > 2; i++) {
        const s = B.get([at[0] + (i % 3) - 1, at[1] + (Math.floor(i / 3) % 3) - 1, at[2] + Math.floor(i / 9) - 1].join());
        if (s != null) best = Math.min(best, Math.abs(s - shade));
      }
      if (best === 999) return 999;
      off += best;
    }
    return off / A.size;
  };
  const twins = []; // materials of a right part that use the shape of the left one's
  // the same material with its grain turned around, so that it catches the light as on the left
  const turns = {},
    turned = i =>
      (turns[i] ??= (() => {
        const t = structuredClone(m.d.materials[i]),
          k = ((t.normalTexture.extensions ??= {}).KHR_texture_transform ??= {}),
          [u, v] = k.scale || [1, 1];
        k.scale = [-u, v];
        return m.d.materials.push(t) - 1;
      })());
  for (const o of m.d.nodes) {
    const l = o.name.endsWith('_r') && m.d.nodes.find(q => q.name === o.name.slice(0, -2));
    if (o.mesh == null || l?.mesh == null) continue;
    const [A, B] = [by[l.mesh], by[o.mesh]];
    if (A.length !== B.length || A.some((q, i) => q.mat !== B[i].mat)) continue;
    const alike = (A, B) => {
      const size = L => L.reduce((a, q) => a + q.ix.length, 0);
      if (Math.abs(size(A) - size(B)) > 0.02 * size(A)) return false;
      const [a, b] = [places(l.mesh, false, A), places(o.mesh, true, B)];
      return Math.max(same(a, b), same(b, a)) <= SHADE;
    };
    if (alike(A, B)) {
      m.prims = m.prims.filter(q => !B.includes(q));
      delete by[o.mesh];
      o.mesh = l.mesh;
    } else {
      const twin = A.map((q, i) => alike([q], [B[i]]));
      if (twin.every(x => x) || A.reduce((a, q, i) => a + (twin[i] ? q.ix.length : 0), 0) < 3000) continue;
      // what differs is turned around too, into the numbers of the left part
      const [s, t, z, u] = [l.scale?.[0] ?? 1, l.translation || [0, 0, 0], o.scale?.[0] ?? 1, o.translation || [0, 0, 0]],
        moved = (v, c) => Math.round((((u[c] + (v * z) / 32767) * (c ? 1 : -1) - t[c]) * 32767) / s);
      if (B.some((q, i) => !twin[i] && q.pos.some((v, j) => Math.abs(moved(v, j % 3)) > 32767))) continue;
      B.forEach((q, i) => {
        if (twin[i]) {
          twins.push([q.p, A[i].p]);
          if (q.mat.normalTexture) q.p.material = turned(q.p.material);
          B[i] = { ...A[i], mi: q.mi };
          return;
        }
        q.pos = q.pos.map((v, j) => moved(v, j % 3));
        q.scale = A[i].scale;
        q.nor = q.nor?.map((v, j) => (j % 3 ? v : -v));
        for (let j = 0; j < q.ix.length; j += 3) [q.ix[j], q.ix[j + 1]] = [q.ix[j + 1], q.ix[j]];
      });
      m.prims = m.prims.filter(q => !twins.some(([p]) => p === q.p));
    }
    o.translation = (l.translation || [0, 0, 0]).map((v, c) => (c ? v : -v));
    o.scale = (l.scale || [1, 1, 1]).map((v, c) => (c ? v : -v));
  }
  // buried faces, the largest objects first
  const jobs = [];
  for (const mi in by) {
    const solid = by[mi].filter(q => q.mat.alphaMode !== 'BLEND');
    if (!solid.length) continue;
    const P = new Float32Array(solid.reduce((a, q) => a + q.ix.length * 3, 0));
    let k = 0;
    for (const q of solid) for (const i of q.ix) for (let c = 0; c < 3; c++) P[k++] = q.pos[i * 3 + c] * q.scale;
    jobs.push({ solid, P });
  }
  jobs.sort((a, b) => b.P.length - a.P.length);
  const PIECE = 4000,
    todo = [];
  jobs.forEach((j, id) => {
    const nt = j.P.length / 9;
    j.vis = new Uint8Array(nt);
    for (let a = 0; a < nt; a += PIECE) todo.push({ id, a, b: Math.min(nt, a + PIECE) });
    j.P = (x => {
      new Float32Array(x).set(j.P);
      return new Float32Array(x);
    })(new SharedArrayBuffer(j.P.byteLength));
  });
  let next = 0,
    left = todo.length;
  if (left)
    await new Promise((ok, no) => {
      for (let w = Math.min(left, +process.env.JOBS || os.cpus().length); w--;) {
        const k = new Worker(fileURLToPath(import.meta.url), { argv: process.argv.slice(2), workerData: 1 }).on('error', no),
          give = () => {
            if (next < todo.length) {
              const t = todo[next++];
              k.postMessage({ ...t, P: jobs[t.id].P });
            } else k.terminate();
          };
        k.on('message', ({ id, lo, vis }) => {
          jobs[id].vis.set(vis, lo);
          if (!--left) ok();
          give();
        });
        give();
      }
    });
  for (const { solid, P, vis } of jobs) {
    const nt = vis.length,
      key = i => P[i * 3].toFixed(4) + P[i * 3 + 1].toFixed(4) + P[i * 3 + 2].toFixed(4),
      near = new Set();
    for (let i = 0; i < nt; i++) if (vis[i] === 1) for (let c = 0; c < 3; c++) near.add(key(i * 3 + c)); // the neighbors of what shows stay too
    let z = 0;
    for (const q of solid) {
      const keep = [];
      for (let j = 0; j < q.ix.length; j += 3, z++) if (!(vis[z] === 2 || (vis[z] !== 1 && ![0, 1, 2].some(c => near.has(key(z * 3 + c)))))) keep.push(q.ix[j], q.ix[j + 1], q.ix[j + 2]);
      if (keep.length) q.ix = Uint32Array.from(keep);
    }
  }

  const open = count();
  for (const q of m.prims) {
    clean(q);
    weld(q);
    simplifyParts(q, CAREFUL.test(m.d.meshes[q.mi].name) ? CLOSE : USUAL);
  }
  // at most 14 bits for places, as gltf-transform rounds them, and no finer than STEP (1 = 10 cm). 13 bits for pictures
  const P14 = 32767 / 8191,
    STEP = 0.0005,
    UV = 8,
    fine = m.d.meshes.map(() => P14);
  for (const o of m.d.nodes) if (o.mesh != null) fine[o.mesh] = Math.max(P14, (STEP * 32767) / Math.abs(o.scale?.[0] ?? 1));
  for (const q of m.prims) {
    q.pos = q.pos.map(v => Math.round(v / fine[q.mi]));
    if (q.col) q.col = q.col.map((v, i) => (i % 4 === 3 ? v : Math.min(255, Math.round(v / 8) * 8)));
    if (q.uv) q.uv = q.uv.map(v => Math.round(v / UV));
    clean(q);
    weld(q);
  }
  for (const o of m.d.nodes) if (o.mesh != null) o.scale = (o.scale || [1, 1, 1]).map(v => v * fine[o.mesh]);
  for (const t of m.d.materials || [])
    for (const x of [t.normalTexture, t.occlusionTexture, t.emissiveTexture, t.pbrMetallicRoughness?.baseColorTexture, t.pbrMetallicRoughness?.metallicRoughnessTexture])
      if (x) {
        const k = ((x.extensions ??= {}).KHR_texture_transform ??= {});
        k.scale = (k.scale || [1, 1]).map(v => v * UV);
        if (!m.d.extensionsUsed.includes('KHR_texture_transform')) m.d.extensionsUsed.push('KHR_texture_transform');
      }
  m.d.asset.generator = (m.d.asset.generator || '') + ', ' + MARK;
  const sharp = (await packed('sharp')).default;
  for (const [i, im] of m.images.entries()) m.images[i] = new Uint8Array(await sharp(im).webp({ quality: 60, effort: 6 }).toBuffer());
  const kept = [...new Set(m.prims.map(q => q.mi))].sort((a, b) => a - b);
  m.d.meshes = kept.map(i => m.d.meshes[i]);
  for (const o of m.d.nodes) if (o.mesh != null) o.mesh = kept.indexOf(o.mesh);
  const b = write(m, twins);
  fs.writeFileSync(to, b);
  const mb = n => ((Math.ceil(n / 3) * 4) / 1048576).toFixed(2);
  console.log(`${path.basename(to)}: ${mb(m.bytes)} to ${mb(b.length)} MB, ${was} to ${count()} triangles, ${was - open} of them buried`);
}
await (isMainThread ? main() : buried());
