// Starts a new car: its folder in cars/, with every data file the app needs and a gray box in place of the 3D model, and its line in cars/index.js.
// node scripts/new-car.mjs KEY "2006 Make Model" --length 400 --width 170 --height 125 --wheelbase 233      (cm)
// Right-hand drive: add --driver right. Your GitHub name, for "Built by" in the app: --by NAME
// The guide for what comes next: car-src/README.md
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), stop = why => { console.error('STOPPED: ' + why); process.exit(1); };
const args = process.argv.slice(2), size = {}, plain = [];
while (args.length) { const a = args.shift(); if (a.startsWith('--')) size[a.slice(2)] = ['--driver', '--by'].includes(a) ? args.shift() : Number(args.shift()); else plain.push(a); }
const [key, name] = plain, { length: L, width: W, height: H, wheelbase: B, driver = 'left', by } = size;
if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(key || '') || !name || plain.length > 2) stop('give a key and a name: new-car.mjs honda-s2000-2006 "2006 Honda S2000" --length ...');
if (![L, W, H, B].every(v => v > 50 && v < 1000) || B >= L) stop('give --length, --width, --height and --wheelbase of the car in cm');
if (!['left', 'right'].includes(driver)) stop('--driver is left or right, the side the steering wheel is on');
if (by != null && !/^[a-zA-Z0-9-]{1,39}$/.test(by)) stop('--by is your GitHub name, without the @');
const dir = `${ROOT}/cars/${key}`, index = `${ROOT}/cars/index.js`; if (fs.existsSync(dir)) stop(`cars/${key} is already there`);

// ---- the gray box: the car's outer size, with blocks where the wheels are. App units: 1 = 10 cm, x to the car's left, y up, z forward. The middle of the front axle, on the ground, is 0, 0, 0
const u = v => +(v / 10).toFixed(3), front = u((L - B) * .45), back = front - u(L), pos = [], nor = [], idx = [];
function box([x0, y0, z0], [x1, y1, z1]) {
  for (const [n, q] of [[[1, 0, 0], [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]]], [[-1, 0, 0], [[x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [x0, y0, z0]]], [[0, 1, 0], [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]]], [[0, -1, 0], [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]]], [[0, 0, 1], [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]], [[0, 0, -1], [[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]]]]) {
    const i = pos.length / 3; pos.push(...q.flat()); for (let k = 0; k < 4; k++) nor.push(...n); idx.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
}
box([-u(W) / 2, 1.8, back], [u(W) / 2, u(H) * .65, front]); box([-u(W) * .4, u(H) * .65, back + u(L) * .2], [u(W) * .4, u(H), front - u(L) * .35]);
for (const z of [0, -u(B)]) for (const s of [-1, 1]) { const a = s * u(W) / 2, b = s * (u(W) / 2 - 2); box([Math.min(a, b), 0, z - 3], [Math.max(a, b), 6, z + 3]); }
const P = Buffer.from(new Float32Array(pos).buffer), N = Buffer.from(new Float32Array(nor).buffer), I = Buffer.from(new Uint16Array(idx).buffer), bin = Buffer.concat([P, N, I]), of = k => pos.filter((_, i) => i % 3 === k);
const doc = { asset: { version: '2.0', generator: 'garage new-car' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ name: 'placeholder', mesh: 0 }], materials: [{ name: 'gray', pbrMetallicRoughness: { baseColorFactor: [.4, .42, .44, 1], metallicFactor: 0, roughnessFactor: .7 } }],
  meshes: [{ primitives: [{ attributes: { POSITION: 0, NORMAL: 1 }, indices: 2, material: 0 }] }], buffers: [{ byteLength: bin.length }],
  bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: P.length }, { buffer: 0, byteOffset: P.length, byteLength: N.length }, { buffer: 0, byteOffset: P.length + N.length, byteLength: I.length }],
  accessors: [{ bufferView: 0, componentType: 5126, count: pos.length / 3, type: 'VEC3', min: [0, 1, 2].map(k => Math.min(...of(k))), max: [0, 1, 2].map(k => Math.max(...of(k))) }, { bufferView: 1, componentType: 5126, count: nor.length / 3, type: 'VEC3' }, { bufferView: 2, componentType: 5123, count: idx.length, type: 'SCALAR' }] };
const pad = (b, c) => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4, c)]), chunk = (b, t) => { const h = Buffer.alloc(8); h.writeUInt32LE(b.length, 0); h.write(t, 4, 'latin1'); return Buffer.concat([h, b]); };
const body = Buffer.concat([chunk(pad(Buffer.from(JSON.stringify(doc)), ' '), 'JSON'), chunk(pad(bin, 0), 'BIN\0')]), head = Buffer.alloc(12); head.write('glTF', 0, 'latin1'); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + body.length, 8);

// ---- the data files
const js = v => JSON.stringify(v).replace(/"([a-zA-Z]\w*)":/g, '$1: ').replaceAll(',', ', ').replaceAll('"', "'"), r = v => +v.toFixed(1);
const midZ = r((front + back) / 2), midY = r(u(H) * .4), view = (from, at, turn, reach) => `view: { from: ${js(from.map(r))}, at: ${js(at.map(r))}, wide: true }, light: { at: ${js(at.map(r))}, turn: ${turn}, reach: ${reach} }`;
const q = s => `'${s.replace(/[\\']/g, '\\$&')}'`, example = 'cars/mx5-mazdaspeed-2005/data', shared = '../../shared', files = {
  car: `// The car itself. \`size\` in cm.\nexport default {\n  id: ${q(key)},\n  name: ${q(name)},\n  size: { length: ${L}, width: ${W}, height: ${H}, wheelbase: ${B} },\n${driver === 'right' ? "  driver: 'right',\n" : ''}  saveCar: true,\n};\n`,
  areas: `// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.\nexport const areas = {\n  car: { name: 'Car', ${view([u(L) * .8, u(L) * .6, midZ + u(L) * 1.05], [0, midY, midZ], 0, r(u(L) / 2))} },\n  bay: { name: 'Engine bay', ${view([0, u(H) + 8, front + 4], [0, u(H) * .45, 0], 0, 9)} },\n  cabin: { name: 'Interior', ${view([driver === 'right' ? -1.2 : 1.2, u(H) * .95, back + u(L) * .3], [0, u(H) * .5, midZ + 4], 180, 9)} },\n  trunk: { name: 'Trunk', ${view([0, u(H) + 6, back - 6], [0, u(H) * .45, back + 6], 180, 9)} },\n};\n// key: { name, area, model }. \`base\` has to be there: parts without a \`file\` are in it. \`shell: true\` marks the body around the car, which Hide body takes off.\nexport const files = {\n  base: { name: 'car', area: 'bay', model: 'model/base.glb.txt' },\n};\n// what loads first\nexport const first = ['base'];\n`,
  parts: `// Every part the app can name: { name, number, nodes: [object names in the 3D file], file, specs: [[label, value]], axis }. All fields: docs/jobs.md\nimport details from './details.js';\nimport joins from './joins.js';\n\nconst parts = {\n  placeholder: { name: 'Placeholder', nodes: ['placeholder'] }, // the gray box. Goes away with the first real model\n};\nfor (const id in parts) Object.assign(parts[id], details[id], joins[id]);\nexport default parts;\n`,
  details: `// What each part does, in a sentence or two: partId: { does: '...' }. Every part needs one.\nexport default {\n  placeholder: { does: 'Shows the size of the car until its 3D model is there.' },\n};\n`,
  joins: `// What is joined to what: partId: { ends: [...], on: [...], through: [...], holds: [...], around: [...] }. Write each join once, the app shows it on both parts.\nexport default {};\n`,
  procedures: `// Reusable blocks of steps: id: { name, safety: ['id'], supplies: ['...'], steps: [{ part, do, tools, specs, stuck, view, motion, removes, fits }] }. Example: ${example}/battery/procedures.js\nexport default {};\n`,
  jobs: `// Jobs: id: { name, area, files, part, parts, procedures: ['id', ...], view }. Example: ${example}/battery/jobs.js\nexport default {};\n`,
  menu: `// How the jobs are grouped in the list: [name, ['job', ...]]. Every job is in one group.\nexport default [];\n`,
  checks: `// Jobs that start with finding the cause. Rules: docs/checks.md\nexport default {};\n`,
  safety: `// Safety notes that procedures name in \`safety\`. Those that are true for any car come from cars/shared/safety.js.\nimport known from '${shared}/safety.js';\n\nexport default {\n  ...known,\n};\n`,
  tools: `// The tools that the steps use. Common ones come from the list all cars share (cars/shared/tools.js): put their ids in \`use\`. Others go below.\nimport known from '${shared}/tools.js';\n\nconst use = [];\nexport default {\n  ...Object.fromEntries(use.map(id => [id, known[id]])),\n};\n`,
  fitted: `// Places on the car where one of several parts can sit. Example and fields: ${example}/fitted.js\nexport default {};\n`,
  circuits: `// Wiring, stop by stop. Example and fields: ${example}/circuits.js. The Wiring section shows once there is a circuit.\nexport { colors } from '${shared}/wiring.js'; // check the color codes against your car's diagrams\nexport default {};\n`,
  groups: `// Parts that belong together in the view.\n// the hood and what swings up with it. Example with \`pose\`: ${example}/groups.js\nexport const hood = { parts: [] };\n// if one of these is in the way of a job on something else, all of them go see-through\nexport const together = [];\nexport { isWiring } from '${shared}/wiring.js';\n`,
  sets: `// the sheet metal round the engine bay: a click goes past it to what it carries\nexport const bodyPanels = [];\n`,
};
fs.mkdirSync(dir + '/data', { recursive: true }); fs.mkdirSync(dir + '/model');
for (const f in files) fs.writeFileSync(`${dir}/data/${f}.js`, files[f]);
fs.writeFileSync(dir + '/model/base.glb.txt', Buffer.concat([head, body]).toString('base64')); fs.writeFileSync(dir + '/model/paths.json', '{}\n');
fs.writeFileSync(index, fs.readFileSync(index, 'utf8').replace(/\];\s*$/, `  { id: ${q(key)}, name: ${q(name)}, at: 'cars/${key}/'${by ? `, by: ['${by}']` : ''}, early: true },\n];\n`));
console.log(`cars/${key} is ready. Look at it: python3 -m http.server 8000, then http://localhost:8000/?car=${key}\nNext: car-src/README.md, from step 3`);
