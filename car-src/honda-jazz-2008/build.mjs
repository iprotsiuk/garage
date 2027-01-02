// Turns the meshes that export.mjs read out of the model into the 3D files of this car: node car-src/honda-jazz-2008/build.mjs IN OUT
// Once before: npm install --no-save --prefix car-src/honda-jazz-2008 @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer
import fs from 'node:fs'
import { Document, NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { meshopt } from '@gltf-transform/functions'
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer'
import { place } from './names.mjs'
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]); MeshoptSimplifier.useExperimentalFeatures = true
const [IN, OUT] = process.argv.slice(2).map(f => f.replace(/\/?$/, '/')); fs.mkdirSync(OUT, { recursive: true })
const index = JSON.parse(fs.readFileSync(IN + 'index.json'))
// metres, x forward from the middle of the wheelbase, z right -> 10 cm, x left, z forward from the front axle
const AXLE = 1.225, GROUND = -0.01, app = (p, i) => [-p[i + 2] * 10, (p[i + 1] - GROUND) * 10, (p[i] - AXLE) * 10]
const srgb = c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
const files = {}
const num = (b, r, T) => new T(b.buffer.slice(b.byteOffset + r[0], b.byteOffset + r[0] + r[1]))
index.forEach((e, k) => {
  const b = fs.readFileSync(`${IN}${k}.bin`), pos = num(b, e.pos, Float32Array), nor = e.nor && num(b, e.nor, Float32Array), col = e.col && num(b, e.col, Float32Array)
  const box = [9, 9, 9, -9, -9, -9]; for (let i = 0; i < pos.length; i++) { const a = i % 3; box[a] = Math.min(box[a], pos[i]); box[a + 3] = Math.max(box[a + 3], pos[i]) }
  for (const s of e.sets) {
    const m = s.mat; if (m.type !== 'MeshStandardMaterial' && m.type !== 'MeshPhysicalMaterial') continue // shadows and marks
    const ix = num(b, s.ix, Uint32Array), by = place(e, m, box); if (!by || !ix.length) continue
    const c = (m.color ?? [1, 1, 1]).map((v, i) => (m.map ? v * srgb(m.map[i] / 255) : v)), op = m.tr ? Math.min(m.op ?? 1, m.map ? Math.max(0.05, m.map[3] ?? 1) : 1) : 1
    if (m.map && m.tr && (m.map[3] ?? 1) < 0.5) continue // printed marks without a surface of their own
    const plate = m.map && m.type === 'MeshPhysicalMaterial' && !e.panel?.match(/^[FR]/) && ix.length === 198 // number plates are left blank
    const step = v => Math.round(Math.sqrt(Math.max(0, v)) * 20) / 20, paint = k => JSON.stringify({ c: (plate ? (m.map[2] < 60 ? [0.9, 0.62, 0.01] : [0.85, 0.85, 0.83]) : c).map((v, i) => +(k ? v * k[i] ** 2 : v).toFixed(3)), m: +(m.metal ?? 0).toFixed(2), r: +(m.rough ?? 0.6).toFixed(2), o: +(m.trans ? 0.3 : op).toFixed(2), two: m.side === 2 }), plain = paint(null), tint = {}
    for (let t = 0; t < ix.length; t += 3) {
      const at = [ix[t], ix[t + 1], ix[t + 2]], mid = [0, 1, 2].map(a => at.reduce((q, i) => q + pos[i * 3 + a], 0) / 3), node = by.node(mid)
      let mat = plain; if (m.vc && col) { const k = [0, 1, 2].map(a => step(at.reduce((q, i) => q + col[i * 3 + a], 0) / 3)); mat = tint[k] ??= paint(k) }
      const set = ((files[by.file] ??= {})[node] ??= {})[mat] ??= { p: [], n: [] }
      for (const i of at) { set.p.push(...app(pos, i * 3)); set.n.push(...(nor ? [-nor[i * 3 + 2], nor[i * 3 + 1], nor[i * 3]] : [0, 1, 0])) }
    }
  }
})
const list = {}; let total = 0
for (const [file, nodes] of Object.entries(files)) {
  const doc = new Document(), buf = doc.createBuffer(), scene = doc.createScene(), mats = new Map(); doc.getRoot().getAsset().generator = 'honda-jazz-2008 build.mjs'; let tris = 0; list[file] = {}
  for (const [node, sets] of Object.entries(nodes).sort()) {
    const mesh = doc.createMesh(node), before = tris, lo = [99, 99, 99], hi = [-99, -99, -99]
    for (const [key, { p, n }] of Object.entries(sets)) {
      const P = new Float32Array(p), N = new Float32Array(n), cnt = P.length / 3, seen = new Map(), map = new Uint32Array(cnt), vp = [], vn = []
      for (let i = 0; i < cnt; i++) { const k = `${Math.round(P[i * 3] * 2000)},${Math.round(P[i * 3 + 1] * 2000)},${Math.round(P[i * 3 + 2] * 2000)},${Math.round(N[i * 3] * 12)},${Math.round(N[i * 3 + 1] * 12)},${Math.round(N[i * 3 + 2] * 12)}`; let j = seen.get(k); if (j === undefined) { seen.set(k, j = vp.length / 3); vp.push(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); vn.push(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) } map[i] = j }
      const V = new Float32Array(vp), W = new Float32Array(vn), span = Math.hypot(...[0, 1, 2].map(a => { let l = 99, h = -99; for (let i = a; i < V.length; i += 3) { l = Math.min(l, V[i]); h = Math.max(h, V[i]) } return h - l })), err = Math.min(0.006, span * 0.0015) * (file === 'body' ? 0.5 : file === 'base' ? 0.6 : 1)
      const [ix0] = MeshoptSimplifier.simplifyWithAttributes(map, V, 3, W, 3, Array(3).fill(file === 'body' ? 0.25 : 0.03), null, 0, err, ['ErrorAbsolute'])
      const ix = ix0.length >= 3 ? ix0 : map, use = new Map(), a = [], q = [], out = new Uint32Array(ix.length)
      ix.forEach((i, t) => { let j = use.get(i); if (j === undefined) { use.set(i, j = a.length / 3); a.push(V[i * 3], V[i * 3 + 1], V[i * 3 + 2]); q.push(W[i * 3], W[i * 3 + 1], W[i * 3 + 2]) } out[t] = j })
      for (let i = 0; i < a.length; i++) { lo[i % 3] = Math.min(lo[i % 3], a[i]); hi[i % 3] = Math.max(hi[i % 3], a[i]) }
      tris += out.length / 3
      if (!mats.has(key)) { const m = JSON.parse(key); mats.set(key, doc.createMaterial('m' + mats.size).setBaseColorFactor([...m.c, m.o]).setMetallicFactor(m.m).setRoughnessFactor(m.r).setDoubleSided(m.two).setAlphaMode(m.o < 1 ? 'BLEND' : 'OPAQUE')) }
      mesh.addPrimitive(doc.createPrimitive().setMaterial(mats.get(key)).setIndices(doc.createAccessor().setType('SCALAR').setArray(out).setBuffer(buf)).setAttribute('POSITION', doc.createAccessor().setType('VEC3').setArray(new Float32Array(a)).setBuffer(buf)).setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(new Float32Array(q)).setBuffer(buf)))
    }
    scene.addChild(doc.createNode(node).setMesh(mesh)); list[file][node] = [tris - before, ...[...lo, ...hi].map(v => +v.toFixed(2))]
  }
  await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 15, quantizeNormal: 8 }))
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }); const glb = await io.writeBinary(doc); fs.writeFileSync(`${OUT}${file}.glb`, glb)
  total += glb.length; console.log(file, Object.keys(nodes).length, 'objects', Math.round(tris / 1000) + 'k', (glb.length / 1e6).toFixed(2) + ' MB')
}
console.log('as text', (total * 4 / 3 / 1e6).toFixed(1), 'MB'); fs.writeFileSync(OUT + 'nodes.json', JSON.stringify(list, null, 1))
