import { THREE, setup, get, build } from './scene.js';
import { OrbitControls } from '../lib/OrbitControls.js';
import { MeshBVH, acceleratedRaycast } from '../lib/three-mesh-bvh.module.js';
import * as F from './fade.js';
import * as places from './places.js';
import { unseen } from './unseen.js';
import { joiner, JOINED } from './join.js';
import { openings } from './opens.js';
import { layout } from './apart.js';
import { cutter, cutAway } from './slice.js';
import { bodyPanels, hood, opens, together, isWiring } from './car.js';

const V = a => new THREE.Vector3(...a);
const ease = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
const span = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const LOOP = 5.4, panels = new Set(bodyPanels); // sheet metal: a tap or a look goes past it to what it carries

export async function createViewer(canvas, { paths, parts, areas, files, inside, onFrame, onMoved, onPick, onHover, onPeel, absent = () => false, resting = () => ({}) }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const sharp = () => Math.min(devicePixelRatio, 2); renderer.setPixelRatio(sharp());
  const scene = setup(renderer); scene.background = null;
  const camera = new THREE.PerspectiveCamera(32, 1, .05, 320);
  camera.position.set(0, 9, 12);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, dampingFactor: .09, minDistance: .25, maxDistance: 80, zoomToCursor: true }); controls.mouseButtons.MIDDLE = THREE.MOUSE.PAN;
  controls.target.set(0, -1, 0);
  let fly = null, turned = false, turnedAt = -9, pace = 0, slow = false, loading = 0, dirty = 3, moved = false, roamed = false, look = true, stale = true;
  controls.addEventListener('start', () => { fly = null; moved = true; if (sel) sel.back = null; if (pre) { pre.back = null; pre.free = true; } });
  controls.addEventListener('change', () => { dirty = 2; look = turned = true; if (moved) { roamed = true; onMoved?.(); } });
  // turning goes around the selected part, wherever it is on screen: OrbitControls turns around its target, the rest of the arc is added here
  const spin = controls.update.bind(controls), o0 = new THREE.Vector3(), o1 = new THREE.Vector3(), a0 = new THREE.Vector3(), arc = new THREE.Vector3(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), eul = new THREE.Euler();
  const facing = (o, q) => q.setFromEuler(eul.set(Math.acos(Math.min(1, Math.max(-1, o.y / o.length()))) - Math.PI / 2, Math.atan2(o.x, o.z), 0, 'YXZ'));
  controls.update = dt => {
    o0.subVectors(camera.position, controls.target); a0.copy(controls.target); const out = spin(dt); if (!sel || fly) return out;
    o1.subVectors(camera.position, controls.target); facing(o0, q0); facing(o1, q1); if (q0.angleTo(q1) < 1e-5) return out;
    arc.subVectors(a0, sel.pivot); a0.copy(arc).applyQuaternion(q0.invert()).applyQuaternion(q1).sub(arc); camera.position.add(a0); controls.target.add(a0); return out;
  };

  const root = new THREE.Group(); scene.add(root); // holds what `add` brings in
  const nodes = {}, home = {}, owner = {}, inner = unseen(inside, nodes, home);
  const adopt = o => { nodes[o.name] = o; if (!o.meshes) { o.meshes = []; o.fade = { k: 0, to: 0 }; o.traverse(m => { if (m.isMesh) { o.meshes.push(m); m.raycast = acceleratedRaycast; m.userData.base = m.material; const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); m.userData.r = g.boundingSphere.radius * Math.abs(m.getWorldScale(new THREE.Vector3()).x); m.castShadow = m.userData.r > .06; } }); } home[o.name] = { p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() }; };
  for (const id in parts) if (!parts[id].hidden) for (const n of parts[id].nodes) owner[n] = id;
  // ---- the whole car is always on show. A job works with some of the model files (`work`, null = no job is open); what belongs to others,
  // or to the other side of the car, is `others`: it goes faint as soon as it is in front of the part a step is about
  let area = null, work = null; const guests = new Set(), others = new Set(), loaded = {};
  const border = () => { others.clear(); if (work) for (const n in nodes) if (!work.includes(parts[owner[n]]?.file || 'base') && !guests.has(n) || one && nodes[pair(n)] && n.endsWith('_r') !== !!hand || one && parts[owner[n]]?.side && parts[owner[n]].side !== (hand ? 'passenger' : 'driver')) others.add(n); };
  function side(h) { if (h === hand) return; hand = h; for (const id in parts) if (parts[id].nodes.some(n => nodes[n + '_r'])) measure(id); }
  // ---- sides: the passenger's side has the driver's node names with _r. `hand` is the side that is worked on, `one` is set while only that side is on show.
  let hand = '', one = false; const pair = n => n.endsWith('_r') ? n.slice(0, -2) : n + '_r', twin = n => hand && nodes[n + '_r'] ? n + '_r' : n, list = id => (parts[id]?.nodes || []).map(twin);
  const over = id => !!hand && (!id || list(id).some((n, i) => n !== parts[id].nodes[i])), W = (a, id) => over(id) ? new THREE.Vector3(-a[0], a[1], a[2]) : V(a);
  const spare = n => { const p = parts[owner[n]]; return !!p && absent(owner[n]); };
  // ---- the hood: off the car while a job in the engine bay is open, otherwise closed or raised by hand
  const lid = new Set(hood.parts.flatMap(id => parts[id]?.nodes || [])), raise = { k: 0, to: 0 }, lidOff = () => !!work && area === 'bay';
  const lift = () => { if (!raise.k) return; const { pose } = follow(hood); hold(Object.fromEntries(hood.parts.filter(id => parts[id] && !held[id]).map(id => [id, pose])), ease(raise.k)); };
  function swing(d) { if (raise.k === raise.to) return; raise.k = still || Math.abs(raise.to - raise.k) <= d ? raise.to : raise.k + Math.sign(raise.to - raise.k) * d; for (const n of lid) if (nodes[n]) { nodes[n].position.copy(home[n].p); nodes[n].quaternion.copy(home[n].q); nodes[n].scale.copy(home[n].s); } lift(); stale = true; dirty = 2; if (raise.k === raise.to) { look = true; settle(); } }
  // ---- doors, windows and the tailgate, see opens.js. A job starts with all of them closed
  const doors = openings(opens), toHome = o => { const h = home[o.name]; o.position.copy(h.p); o.quaternion.copy(h.q); o.scale.copy(h.s); };
  const ajar = names => { for (const n of names || Object.keys(doors.has)) { const o = nodes[n], m = o && doors.place(n); if (m) pose(o, m); else if (o && names) toHome(o); } cables(); };
  // the cables follow what they hold, also where a job opens it
  const astray = n => { const o = nodes[n], h = home[n]; return o && !(o.position.equals(h.p) && o.quaternion.equals(h.q)) ? new THREE.Matrix4().compose(o.position, o.quaternion, o.scale).multiply(new THREE.Matrix4().compose(h.p, h.q, h.s).invert()) : null; };
  const strung = new Map(); let tapped = ''; // how the cables hang while the user has it open, and the object that was tapped last
  const cables = () => { strung.clear(); for (const [n, m] of doors.cables(astray)) if (nodes[n]) { if (m && !work) strung.set(n, m); if (m) pose(nodes[n], m); else toHome(nodes[n]); } };
  // what they carry is somewhere else now: its middle, and where it covers other parts
  function carried(names) { root.updateMatrixWorld(true); const ids = new Set(); for (const n of names) if (nodes[n]) { nodes[n].clouds = null; if (owner[n]) ids.add(owner[n]); } for (const id of ids) measure(id); if (sel && ids.has(sel.id)) { sel.pivot = middle[sel.id]; sel.spot = seat(sel.id); } }
  function swingDoors(d) { const now = doors.step(still ? 99 : d); if (!now.length) return; const names = now.flatMap(e => e.moves); ajar(names); if (sel && names.includes(list(sel.id)[0])) sel.lost = true; stale = true; dirty = 2; const there = now.filter(e => e.k === e.to); if (there.length) { carried(there.flatMap(e => e.moves)); look = true; prepare(); settle(); } }
  function shutDoors() { const open = doors.each.filter(e => e.k || e.to); if (!open.length) return; for (const e of open) e.k = e.to = 0; const names = open.flatMap(e => e.moves); ajar(names); carried(names); }
  const of = id => list(id).map(n => nodes[n]).filter(Boolean);
  // ---- the car taken apart, see apart.js. `far`: how far, 0 to 1. `off`: how far each object is from where it stands on the car, on its way `from` one place `to` another. `glow`: how much of the light for it is on, `lit`: how much was when it set out
  const split = { far: 0, k: 1, time: 1, way: {}, key: '', off: {}, from: {}, to: {}, lit: 0, glow: 0 }, NONE = new THREE.Vector3();
  function plan() { // again when other objects are on the car: the body has come off, or more files have loaded
    const list = Object.keys(nodes).filter(n => !spare(n) && !(stripped() && shell.has(n))), key = list.length + list.join(); if (key === split.key) return; split.key = key;
    split.way = layout(list.map(n => { const o = nodes[n], all = cloudsOf(o), at = o.clouds.at || NONE, p = new Float32Array(all.reduce((s, c) => s + c.n * 3, 0)), id = sits[owner[n]]; let i = 0; for (const c of all) for (let j = 0; j < c.n * 3; j += 3) { p[i++] = c.p[j] - at.x; p[i++] = c.p[j + 1] - at.y; p[i++] = c.p[j + 2] - at.z; } return { n, p, on: (id ? parts[id].nodes : []).flatMap(k => n.endsWith('_r') ? [k + '_r', k] : [k]) }; }));
  }
  function spread(far, time = 1.1, now = false) { // `now`: there at once, as the slider goes. What takes longer to work out follows when it rests
    if (far && !split.far) { shutDoors(); raise.k = raise.to = 0; } if (far) plan(); else split.key = '';
    Object.assign(split, { far, time, k: 0, from: split.off, to: {}, off: { ...split.off }, lit: split.glow }); if (far) for (const n in split.way) split.to[n] = V(split.way[n]).multiplyScalar(far); if (now) split.from = split.to;
    for (const n in nodes) if (nodes[n].clouds) shift(nodes[n]); reachOut(); if (still || !time) drift(99); dirty = 2;
  }
  // the points on an object go where it is going
  const shift = o => { const c = o.clouds, to = split.to[o.name] || NONE, at = c.at || NONE, x = to.x - at.x, y = to.y - at.y, z = to.z - at.z; c.at = to; if (x || y || z) for (const { p } of c) for (let i = 0; i < p.length; i += 3) { p[i] += x; p[i + 1] += y; p[i + 2] += z; } };
  function drift(d) {
    if (split.k >= 1) return; split.k = Math.min(1, split.k + d / (split.time || 1)); const k = ease(split.k), { from, to } = split; split.off = {}; stale ||= split.k === 1 && !split.far; dirty = 2; daylight();
    for (const n in nodes) if (from[n] || to[n]) { if (split.k < 1) split.off[n] = new THREE.Vector3().lerpVectors(from[n] || NONE, to[n] || NONE, k); else if (to[n]) split.off[n] = to[n]; } restPose();
    if (split.k === 1) { root.updateMatrixWorld(true); for (const id in parts) if (of(id).length) measure(id); if (sel) { sel.pivot = middle[sel.id]; sel.spot = seat(sel.id); } look = true; settle(); reachOut(); }
  }
  const rejoin = () => { if (split.far || split.k < 1) { spread(0, 0); drift(99); } };
  const reachOut = () => { const wide = split.far || split.k < 1; controls.maxDistance = 80 * Math.max(1, 1.3 / camera.aspect) * (wide ? 2.1 : 1); camera.far = wide ? 640 : 320; camera.updateProjectionMatrix(); };
  const box = id => { const b = new THREE.Box3(); for (const o of of(id)) b.expandByObject(o); return b; };
  const middle = {}, size = {};
  // `head`: middle and size of what is seen of a bolt, so arrows and labels stay on its head and not on its shaft
  const measure = id => { const h = parts[id].head; if (h) { middle[id] = V(h.at); const m = doors.place(list(id)[0]), d = split.to[list(id)[0]]; if (m) middle[id].applyMatrix4(m); if (d) middle[id].add(d); size[id] = h.size; return; } const b = box(id); middle[id] = b.getCenter(new THREE.Vector3()); size[id] = b.getSize(new THREE.Vector3()).length(); };
  // where every part stands on the car, before a step moves it: the middle of its box on the driver's side. See places.js
  const stand = {}, follow = o => places.follow(o, stand);
  function locate(id) {
    const p = parts[id], b = new THREE.Box3(); if (stand[id]) return;
    for (const n of p.nodes) if (nodes[n]) b.expandByObject(nodes[n]); if (b.isEmpty()) return;
    stand[id] = b.getCenter(new THREE.Vector3()).toArray(); p.anchor = places.follow({ anchor: p.anchor, was: p.was }, stand, id).anchor; if (p.head) p.head = places.follow({ head: p.head, was: p.head.was }, stand, id).head;
  }
  for (const id in parts) { locate(id); measure(id); }

  // centre lines, measured from their start in model units (1 = 10 cm)
  const lines = {};
  for (const k in paths) {
    const p = paths[k].map(V), d = [0]; for (let i = 1; i < p.length; i++) d.push(d[i - 1] + p[i].distanceTo(p[i - 1]));
    const L = d.at(-1);
    lines[k] = { L, at(s) { s = Math.min(L - 1e-4, Math.max(0, s)); let i = 1; while (d[i] < s) i++; const t = (s - d[i - 1]) / (d[i] - d[i - 1]);
      const a = p[Math.max(0, i - 2)], b = p[Math.min(p.length - 1, i + 1)]; return { p: p[i - 1].clone().lerp(p[i], t), t: b.clone().sub(a).normalize() }; } };
  }
  const dist = (v, L) => typeof v === 'string' ? L - parseFloat(v.slice(4)) : v;

  // hand lamp: rides with the camera and lights deep corners when a step looks into them
  const lamp = new THREE.PointLight(0xfff4e0, 0, 0, 1.2); scene.add(lamp);

  const under = new THREE.DirectionalLight(0xf4f7ff, 0); scene.add(under, under.target);

  // ---- highlight
  let step = null, focus = null, sel = null, pre = null, ghosts = [], away = null, t0 = 0, lit = [], thin = [], tinted = [], running = true;
  // what a mesh wears: glass while it is faint, else its glow or see-through copy, else its own material
  const dress = m => { const k = m.userData.k > 0, ghosted = m.userData.thin; m.material = k ? glass : m.userData.skin || m.userData.shine || m.userData.base; m.onBeforeRender = k ? glass.tell : () => {}; m.renderOrder = k ? lone() ? m.userData.wired ? -6 : -5 : 5 : m.userData.skin?.blending === THREE.CustomBlending ? 1 : 0; m.castShadow = !k && !ghosted && m.userData.r > .06; };
  const airy = c => { c.blending = THREE.CustomBlending; c.blendSrcAlpha = THREE.OneFactor; }; // can be faded, and still hides its own far side
  const wear = (m, c, list) => { if (m.userData.skin) return; m.userData.skin = c; list.push(m); dress(m); };
  let plain = [], body = 1; // the selected part in its own look while another is previewed, and how solid it is
  const clearLight = () => { for (const m of [...lit, ...thin, ...plain]) { if (m.userData.thin) m.userData.skin.dispose(); m.userData.skin = null; m.userData.thin = false; dress(m); } lit = []; thin = []; plain = []; };
  // see-through copies of parts that stay on the car but block the view
  const ghost = id => { for (const o of of(id)) for (const m of o.meshes) { if (m.userData.skin) continue; const c = m.userData.base.clone(); c.transparent = true; c.opacity = sel ? .035 : .09; c.depthWrite = false; m.userData.thin = true; wear(m, c, thin); } };
  const light = id => { for (const o of of(id)) for (const m of o.meshes) { if (m.userData.skin) continue; const base = m.userData.base; let c = m.userData.glow; if (!c) { glow(c = m.userData.glow = base.clone(), base, size[id]); airy(c); } c.emissive.setHex(sel?.apart && id !== step.part ? 0x2f9bff : 0xffc400); c.color.copy(base.color); c.opacity = base.opacity; c.depthWrite = base.depthWrite; if (sel?.linked && size[id] > .9 && !base.userData.wide) c.color.multiplyScalar(2.2); wear(m, c, lit); } };
  const calmly = id => { for (const o of of(id)) for (const m of o.meshes) { const base = m.userData.base; let c = m.userData.plain; if (!c) { c = m.userData.plain = base.clone(); c.onBeforeCompile = base.onBeforeCompile; c.customProgramCacheKey = base.customProgramCacheKey; airy(c); } c.opacity = base.opacity * body; c.depthWrite = base.depthWrite; wear(m, c, plain); } };
  const charge = n => { for (const m of nodes[n]?.meshes || []) { if (m.userData.skin) continue; const base = m.userData.base; let c = m.userData.power; if (!c) { glow(c = m.userData.power = base.clone(), base, .3); airy(c); } wear(m, c, lit); } };
  // paint-mark glow: strongest on the outline so the part keeps its own look; small parts glow all over
  function glow(c, base, s) {
    const flat = s < .5 ? .85 : .1;
    c.emissive = new THREE.Color(0xffc400); c.customProgramCacheKey = () => 'glow' + flat + (base.userData.wide ? 'wire' : '');
    c.onBeforeCompile = sh => { base.onBeforeCompile(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_begin>', `totalEmissiveRadiance *= ${flat.toFixed(2)} + 2.6 * pow(1. - saturate(dot(normalize(vViewPosition), normal)), 2.2);
#include <lights_fragment_begin>`); };
  }

  // ---- hidden, isolated and faint parts. All kept by part id.
  const glass = F.glass(), night = matchMedia('(prefers-color-scheme: dark)'); let hidden = [], iso = null, bare = false, past = [], trace = null, web = false; // `trace`: the objects of the circuit on show, or with `web` all the wiring of the car
  const lone = () => iso || trace, wiry = n => isWiring(parts[owner[n]]), weave = () => { trace = Object.keys(nodes).filter(n => wiry(n) && !n.includes('_loom_')); }; // the tape around modeled wires (`_loom_`) goes faint, so their colors show
  // with a part isolated the faint car is drawn first and its depth wiped, so nothing crosses the part
  const wipe = new THREE.Mesh(new THREE.PlaneGeometry(.001, .001), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); Object.assign(wipe, { renderOrder: -1, frustumCulled: false, visible: false, onBeforeRender: r => r.clearDepth() }); scene.add(wipe);
  const auto = new Set(), veil = new Set(), need = new Set(), gone = new Set(), stay = new Set(), shell = new Set(), moving = new Set();
  // a part and what goes with it: the clamps and bolts that hold it first, its cap and its plug
  const kit = id => [id, ...Object.keys(parts).filter(k => parts[k].holds?.[0] === id || parts[k].axis && !parts[k].holds && parts[k].on?.[0] === id)];
  const fill = (set, ids, both) => { set.clear(); for (const id of ids) for (const n of list(id)) { set.add(n); if (both && nodes[pair(n)]) set.add(pair(n)); } };
  let fresh = true; // `fresh`: the first look at a new step, which starts from a solid car
  // what hides and shows as one: a part, on one side of the car
  const lot = n => { const id = owner[n] || n; return n.endsWith('_r') && nodes[pair(n)] ? id + '_r' : id; }, lotOf = id => lot(list(id)[0]), big = k => size[k] || size[k.replace(/_r$/, '')] || 1;
  // screws, clamps and covers go faint with the part they sit on
  const sits = {}; for (const id in parts) for (const k of kit(id)) if (k !== id) sits[k] ??= id;
  const withIt = (set, n) => { const k = lot(n), r = k.endsWith('_r') ? '_r' : ''; if (set.has(k)) return true; for (let id = sits[owner[n]], i = 0; id && i < 4; id = sits[id], i++) if (set.has(id + r) || set.has(id)) return true; return false; };
  const faint = n => !mine(n) && (withIt(veil, n) || !need.has(n) && (lone() ? !stay.has(n) : withIt(auto, n)));
  // the body around the car: what the files marked `shell` hold, and whatever is held only by that. A part of such a file with `area: 'cabin'` sits inside, like the mirror switch.
  const outside = id => !!files[parts[id]?.file]?.shell && parts[id].area !== 'cabin';
  const onShell = (id, seen = []) => { const by = [sits[id], ...parts[id]?.on || []].filter(k => k && !seen.includes(k)); return outside(id) || by.length > 0 && by.every(k => onShell(k, [...seen, id])); };
  const shells = () => { const known = {}; shell.clear(); for (const n in nodes) if (owner[n] && (known[owner[n]] ??= onShell(owner[n]))) shell.add(n); }; shells();
  // a job on the body itself keeps it on
  const onBody = () => { const id = step?.part || focus?.id; return !!id && list(id).some(n => shell.has(n)); }, stripped = () => bare && !onBody();
  const mine = n => !!sel && list(sel.id).includes(n) || !!pre && list(pre.id).includes(n);
  const shown = n => mine(n) || need.has(n) && !away?.has(n) || !away?.has(n) && !gone.has(n) && !(lid.has(n) && lidOff()) && !(stripped() && shell.has(n) && !stay.has(n)) && (away || trace && stay.has(n) || !spare(n)); // a spare part is not on the car until a step fits it
  // ---- the car cut open, see slice.js. The shadow of what is cut away would lie on all that is inside, so there is none
  const slicer = cutter(renderer, scene, function* () { for (const n in nodes) if (nodes[n].visible && !nodes[n].fade.k) for (const m of nodes[n].meshes) if (m.visible && !m.userData.thin && m.layers.mask !== 2) yield m; }, acceleratedRaycast, m => joined.rewrite(m));
  // what a ray meets, without what is cut away
  const meets = (ray, list) => { const hits = ray.intersectObjects(list, false); return slicer.now ? hits.filter(h => !cutAway(h.point)) : hits; };
  // bring every object in line with what is hidden and faint; `now` skips the fade
  let dark = false; const sun = scene.children.find(o => o.isLight && o.castShadow), daylight = () => { const k = split.glow = split.lit + ((split.far ? 1 : 0) - split.lit) * ease(split.k); sun.shadow.intensity = slicer.now ? 0 : 1 - k; scene.environmentIntensity = dark ? .17 : lone() ? 2.2 : 1.15 + .55 * k; };
  function settle(now) {
    fill(need, step ? [step.part, ...(step.with || []), ...(step.fits || []), ...(step.removes || [])] : focus ? [focus.id] : []); fill(gone, hidden.flatMap(kit), true); fill(stay, iso ? kit(iso) : []); if (trace && !iso) for (const n of trace) stay.add(n);
    // lines are dark on the light stage and light over dark metal
    const theme = document.documentElement.dataset.theme, paper = lone() && !(theme ? theme === 'dark' : night.matches); glass.uniforms.ink.value.setScalar(paper ? .1 : .86); glass.uniforms.face.value = iso ? .02 : web ? .02 : trace ? .012 : .035; glass.uniforms.edge.value = iso ? .34 : web ? .26 : trace ? .2 : .42;
    for (const n in nodes) { const o = nodes[n], to = !faint(n) ? 0 : trace && !iso && wiry(n) ? .85 : 1; o.visible = shown(n); if (o.fade.to !== to || now && o.fade.k !== to) { o.fade.to = to; if (now || still || !o.visible || mine(n)) wane(o, to); else moving.add(o); } }
    if (wipe.visible !== !!lone()) { wipe.visible = !!lone(); for (const n in nodes) if (nodes[n].fade.k) nodes[n].meshes.forEach(dress); }
    for (const n in nodes) for (const m of nodes[n].meshes) { if (m.userData.base.name === 'wire_jacket') m.visible = !trace; if (m.userData.wired) m.receiveShadow = !trace; } // the wires inside a cable show their colors
    daylight(); dirty = 3; stale = true;
  }
  function wane(o, k) { const was = o.fade.k > 0; o.fade.k = k; for (const m of o.meshes) { m.userData.k = k; if (was !== k > 0) dress(m); } }
  let clock = 0;
  function fading(now, force) { const d = Math.min(.05, now - clock) / .22; clock = now; swing(force ? 1 : d * .3); swingDoors(force ? 99 : d * .22); drift(force ? 99 : d * .22);
    if (pre) { const to = veil.has(lotOf(sel.id)) ? .35 : 1; if (body !== to) { body = force || still || Math.abs(to - body) <= d ? to : body + Math.sign(to - body) * d; for (const m of plain) m.userData.skin.opacity = m.userData.base.opacity * body; dirty = 2; } }
    if (!moving.size) return; for (const o of moving) { const { k, to } = o.fade; if (force || Math.abs(to - k) <= d) { wane(o, to); moving.delete(o); } else wane(o, k + Math.sign(to - k) * Math.max(d, .02)); } stale = true; dirty = 2; }
  night.addEventListener('change', () => settle());

  // ---- what is in the way of the selected part, or right in front of the camera
  const probe = camera.clone(), haze = {}; let swept = 0;
  // taken where the part sits on the car, even if a step is moving it right now
  const still0 = o => { const h = home[o.name], p = o.position.clone(), q = o.quaternion.clone(), s = o.scale.clone(); o.position.copy(h.p); o.quaternion.copy(h.q); o.scale.copy(h.s); const m = doors.place(o.name) || strung.get(o.name), d = split.to[o.name]; if (m) pose(o, m); if (d) o.position.add(d); o.updateMatrixWorld(true); const c = o.meshes.map(F.cloud); c.at = d; o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); o.updateMatrixWorld(true); return c; };
  const cloudsOf = o => o.clouds ||= still0(o);
  const prepare = () => { const end = performance.now() + 6; const wait = () => performance.now() > end; clearTimeout(soon);
    for (const n in nodes) if (!nodes[n].clouds) { cloudsOf(nodes[n]); if (wait()) return soon = setTimeout(prepare, 30); }
    // a search tree per mesh, so finding the part under the pointer takes no time
    for (const n in nodes) for (const { geometry: g } of nodes[n].meshes) if (!g.boundsTree) { g.boundsTree = new MeshBVH(g, { indirect: true }); if (wait()) return soon = setTimeout(prepare, 20); } }; let soon = 0;
  const byPart = () => { for (const k in haze) haze[k].length = 0; for (const n in nodes) if (shown(n) && !(raise.to && lid.has(n)) && !(lone() && !stay.has(n) && !need.has(n) && !mine(n))) (haze[lot(n)] ||= []).push(...cloudsOf(nodes[n])); };
  function sweep(cam, now) {
    look = false; swept = now; let change = false; const put = (id, on, set = auto) => { if (on === set.has(id)) return; change = true; if (on) set.add(id); else set.delete(id); };
    if (pre) clear(cam, put); if (pre && !pre.free) { if (change) settle(); return; } // what is faint for the selected part waits as it is
    if (!sel && !roamed && !work) { for (const id of auto) put(id, false); if (change) settle(); return; }
    const own = sel && lotOf(sel.id), alone = iso && lotOf(iso), about = step?.part || focus?.id, strangers = new Set([...others].map(lot));
    // how far away the work is: what belongs to others goes faint when it covers the part, or stands well in front of it
    const deep = work && !sel ? about ? o1.copy(middle[about]).sub(cam.position).dot(cam.getWorldDirection(o0)) : last?.from ? V(last.at).distanceTo(V(last.from)) : 0 : 0;
    F.aim(cam); byPart(); const main = sel ? own : work && about && lotOf(about); if (main && haze[main]) F.keep(haze[main]);
    const found = []; for (const id in haze) { if (id === own || id === alone || !haze[id].length) continue; if (!sel && !roamed && !strangers.has(id)) { put(id, false); continue; } F.check(haze[id]); found.push([id, F.facts.near, F.facts.cover]); }
    const reach = sel ? cam.position.distanceTo(sel.pivot) * .6 : Infinity, busy = F.covered() > .5 ? .05 : .16;
    for (const [id, near, cover] of found) { const was = auto.has(id) && !fresh, lim = Math.min(1.3, Math.max(.4, big(id) * .3)) * (was ? 1.3 : 1); put(id, strangers.has(id) && near < deep * (was ? .5 : .45) || roamed && near < Math.min(lim, reach * (was ? 1.3 : 1)) || (sel || strangers.has(id)) && cover > (sel ? busy : .06) * (was ? .5 : 1)); }
    for (const g of together) if (!sel && g.some(id => strangers.has(id) && auto.has(id))) for (const id of g) if (strangers.has(id)) put(id, true);
    fresh = false; if (change) settle();
  }
  // clear the way to the previewed part, and to the selected one if the camera had to move
  function clear(cam, put) {
    F.aim(cam); byPart(); const found = new Set();
    const pass = (id, lim) => { if (!haze[id] || panels.has(id)) return; F.keep(haze[id]); for (const k in haze) if (k !== id && k !== lotOf(pre.id) && haze[k].length && !found.has(k)) { F.check(haze[k]); if (F.facts.cover > lim * (veil.has(k) ? .5 : 1)) found.add(k); } };
    const key = lotOf(pre.id); pass(key, .05); pass(key, F.covered() > .15 ? .01 : .05); if (pre.back) pass(lotOf(sel.id), .16);
    for (const k in haze) put(k, found.has(k), veil);
  }
  // zooming closes in on whatever is under the pointer, so it never slows down in front of something faint
  function aimAt(x, y, out) {
    F.aim(camera); const r = canvas.getBoundingClientRect(), X = (x - r.left) / r.width * 2 - 1, Y = 1 - (y - r.top) / r.height * 2, far = camera.position.distanceTo(controls.target); let d = Infinity;
    for (const n in nodes) if (shown(n) && !faint(n) && !(raise.to && lid.has(n))) d = F.depth(cloudsOf(nodes[n]), X, Y, d);
    if (d === Infinity) { const id = sel?.id || iso; d = id ? arc.copy(middle[id]).sub(camera.position).dot(camera.getWorldDirection(o1)) : far; }
    if (out) d = Math.max(d, far); d = Math.min(controls.maxDistance, Math.max(controls.minDistance, d));
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(o1), d);
  }
  canvas.addEventListener('wheel', e => { controls.zoomSpeed = 2.4; aimAt(e.clientX, e.clientY, e.deltaY > 0); }, { capture: true, passive: true });

  // the details lie over the right of the view: `cover` is that share of it, and a flight to a part ends beside them
  let cover = 0; const free = () => 1 - 2 * cover;
  const beside = (p, a) => { const cam = probe; cam.copy(camera); cam.position.copy(p); cam.lookAt(a); const v = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(cover * p.distanceTo(a) * Math.tan(camera.fov * Math.PI / 360) * camera.aspect); return [p.clone().add(v), a.clone().add(v)]; };
  const flight = (p, a, d = 1.1) => { fly = { d, t: performance.now() / 1000, p0: camera.position.clone(), a0: controls.target.clone(), p1: p, a1: a }; };
  // look ahead: clear the way for where the camera is going
  // the way to the other side of the car: round its ends, clear of the open doors, not through the cab
  const goRound = k => { const { p0, p1, round: c } = fly, turn = p => Math.atan2(p.x - c.x, p.z - c.z), r = p => Math.hypot(p.x - c.x, p.z - c.z), a = turn(p0), d = ((turn(p1) - a) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI, way = r(p0) + (r(p1) - r(p0)) * k, wide = way + Math.max(0, 46 - way) * Math.sin(Math.PI * k); camera.position.set(c.x + Math.sin(a + d * k) * wide, p0.y + (p1.y - p0.y) * k, c.z + Math.cos(a + d * k) * wide); };
  const there = () => { probe.copy(camera); if (fly) { probe.position.copy(fly.p1); probe.lookAt(fly.a1); } probe.updateMatrixWorld(); return probe; };
  const ahead = () => sweep(fly ? there() : camera, 0);

  // ---- preview: another part takes the highlight for a moment
  let later = 0;
  const letGo = () => { const back = pre?.back; clearTimeout(later); pre = null; body = 1; veil.clear(); return back; };
  // the least the camera has to move to show a part, if it has to: never turned, only shifted and moved back, or closer to a speck
  function nudge(id) {
    const cam = there(), ky = Math.tan(cam.fov * Math.PI / 360), kx = ky * cam.aspect, low = ky * Math.max(.4, 1 - 150 / canvas.clientHeight), v = new THREE.Vector3(), local = k => of(k).flatMap(cloudsOf).flatMap(c => Array.from({ length: c.n }, (_, i) => v.fromArray(c.p, i * 3).applyMatrix4(cam.matrixWorldInverse).clone()));
    const kr = kx * free(), inside = q => q.z < -.03 && q.x > q.z * kx && q.x < -q.z * kr && Math.abs(q.y) < -q.z * ky, pts = local(id), seen = pts.filter(q => inside(q) && q.y > q.z * low), b = new THREE.Box2(); for (const q of seen) b.expandByPoint(at.set(q.x / kx, q.y / ky).divideScalar(-q.z));
    const d = seen.length ? b.getSize(new THREE.Vector2()) : at.set(0, 0), px = Math.max(d.x * canvas.clientWidth, d.y * canvas.clientHeight) / 2, on = seen.length >= pts.length * (px > canvas.clientWidth * .4 ? .08 : px > 70 ? .2 : .5); if (on && px > 14) return null;
    const mid = middle[id].clone().applyMatrix4(cam.matrixWorldInverse), own = local(sel.id), hub = sel.pivot.clone().applyMatrix4(cam.matrixWorldInverse), keep = pts.map(q => q.lerp(mid, .2)).concat(own.every(inside) ? own : inside(hub) ? [hub] : []);
    const lim = [[kr - kx * .16, kx * .84], [ky * .8, low]].map(([k, j], i) => { let lo = -Infinity, hi = Infinity; for (const q of keep) { const c = q.getComponent(i); lo = Math.max(lo, c + k * q.z); hi = Math.min(hi, c - j * q.z); } return { k, j, lo, hi }; }); // the buttons lie along the bottom
    const back = Math.max(on ? mid.z * (1 - px / 40) : 0, ...lim.map(l => (l.lo - l.hi) / (l.k + l.j)), ...keep.map(q => .5 + q.z)), [x, y] = lim.map(l => Math.min(l.hi + l.j * back, Math.max(l.lo - l.k * back, 0)));
    v.set(x, y, back).applyQuaternion(cam.quaternion); return v.length() < .02 ? null : { p: v.clone().add(cam.position), a: v.add(fly ? fly.a1 : controls.target) };
  }
  function preview(id) {
    if (!sel || id === sel.id || id && !of(id).length) id = null; if (!sel || id === (pre?.id || null)) return;
    if (!id) { const b = letGo(); if (b) flight(b.p, b.a, .7); mark(); look = true; return; }
    clearTimeout(later); pre = { id, back: pre?.back || null, free: false, at: spot(id) }; mark(); ahead();
    later = setTimeout(() => { if (!pre || pre.free) return; const to = nudge(id); if (!to) return; pre.back ||= fly ? { p: fly.p1, a: fly.a1 } : { p: camera.position.clone(), a: controls.target.clone() }; flight(to.p, to.a, .7); pre.at = spot(id); ahead(); }, 240);
  }
  // a point on the part itself for its label, near its middle and on screen
  function spot(id, m = parts[id].anchor && !split.far && !doors.place(list(id)[0]) ? W(parts[id].anchor, id) : middle[id]) { const cam = there(), v = new THREE.Vector3(), out = m.clone(); let best = Infinity; for (const c of of(id).flatMap(cloudsOf)) for (let i = 0; i < c.n; i++) { v.fromArray(c.p, i * 3); if (cutAway(v)) continue; o1.copy(v).project(cam); const d = v.distanceToSquared(m) + (o1.z > 1 || o1.x < -.9 || o1.x > free() - .1 || Math.abs(o1.y) > .8 ? 1e4 : 0); if (d < best) { best = d; out.copy(v); } } return out; }
  // the same for the selected part, picked once: the nearest point that nothing solid covers. The view may turn after that, the point stays
  function seat(id, m) {
    sel.lost = false; const near = spot(id, m), cam = there(), p = new THREE.Vector3(), own = new Set(of(id).flatMap(o => o.meshes)), list = solid(), all = of(id).flatMap(cloudsOf).flatMap(c => Array.from({ length: c.n }, (_, i) => new THREE.Vector3().fromArray(c.p, i * 3))).filter(v => { if (cutAway(v)) return false; p.copy(v).project(cam); return p.z < 1 && p.x > -.9 && p.x < free() - .1 && Math.abs(p.y) < .8; }).sort((a, b) => a.distanceToSquared(near) - b.distanceToSquared(near));
    for (let i = 0; i < all.length; i = Math.max(i + 1, Math.floor(i * 1.5))) { const hit = (sight.set(cam.position, p.copy(all[i]).sub(cam.position).normalize()), meets(sight, list)[0]); if (hit && own.has(hit.object)) return hit.point; }
    // big flat panels have their corners out of sight: look over the screen instead, from the middle out
    for (const [x, y] of Array.from({ length: 80 }, (_, i) => [(i % 10 - 4.5) / 5.5, (Math.floor(i / 10) - 3.5) / 5]).sort((a, b) => Math.hypot(...a) - Math.hypot(...b))) { sight.setFromCamera(at.set(x, y), cam); const hit = meets(sight, list)[0]; if (hit && own.has(hit.object)) return hit.point; }
    sel.lost = true; return near; // out of sight: no leader line
  }
  const peel = f => { past.push([hidden, iso]); f(); if (sel) sel.back = null; settle(); ahead(); onPeel?.(); };
  const undone = () => { if (sel) sel.back = null; settle(); ahead(); onPeel?.(); };
  function frameUp(id) { // same side, close enough to fill the view
    const r = Math.min(14, Math.max(.8, size[id] * 2 * Math.max(1, .9 / camera.aspect))), a = middle[id].clone(), p = camera.position.clone().sub(controls.target).normalize().multiplyScalar(r).add(a); moved = roamed = true; onMoved?.(); if (pre) pre.back = null; flight(...beside(p, a));
  }

  // ---- wires of a circuit are drawn at least a few pixels wide, however far away they are
  // The shade inside a harness would hide the colors, so it is left out meanwhile
  const wide = { value: 0 }, wired = m => { const b = m.userData.base; m.userData.wired = true; if (b.userData.wide) return;
    b.userData.wide = true; const was = b.onBeforeCompile; b.customProgramCacheKey = () => 'wire';
    b.onBeforeCompile = sh => { was(sh); sh.uniforms.wide = wide; sh.vertexShader = 'uniform float wide;\n' + sh.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_COLOR\nif (wide > 0.) vColor.rgb = vec3(1.);\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\n{ vec4 far = modelViewMatrix * vec4(position, 1.); transformed += normalize(normal) * max(0., wide * -far.z - .012) / length(modelMatrix[0].xyz); }'); }; b.needsUpdate = true; };
  const wireUp = () => { for (const n in nodes) if (wiry(n)) nodes[n].meshes.forEach(wired); if (web) weave(); }; wireUp();

  // ---- turn arrow
  const arrow = new THREE.Group(), ink = new THREE.MeshBasicMaterial({ color: 0xffc800, depthTest: false, transparent: true, toneMapped: false });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, .075, 10, 60, Math.PI * 1.35), ink), tip = new THREE.Mesh(new THREE.ConeGeometry(.24, .48, 20), ink);
  tip.position.set(Math.cos(Math.PI * 1.35), Math.sin(Math.PI * 1.35), 0); tip.rotation.z = Math.PI * 1.35 + .12; ring.renderOrder = tip.renderOrder = 9;
  const flip = new THREE.Group(); flip.add(ring, tip); arrow.add(flip); arrow.visible = false; scene.add(arrow);

  // ---- dimension line: lies along y, with an arrow and a tick at each end, and keeps its thickness on screen
  const dim = new THREE.Group(), rod = new THREE.CylinderGeometry(1, 1, 1, 12), bar = new THREE.Mesh(rod, ink), ends = [0, Math.PI].map(z => { const e = new THREE.Group(), cone = new THREE.Mesh(new THREE.ConeGeometry(.38, 1, 20), ink), cut = new THREE.Mesh(rod, ink); cut.rotation.z = Math.PI / 2; e.rotation.z = z; e.add(cone, cut); return e; });
  dim.add(bar, ...ends); dim.traverse(m => { m.renderOrder = 9; }); dim.visible = false; scene.add(dim);
  const taken = new THREE.Matrix4(); // where the step's motion has taken its part
  function gauge({ from, to, follow }) {
    const a = W(from, step.part), b = W(to, step.part); if (follow) b.applyMatrix4(taken);
    const y = b.clone().sub(a), L = y.length(), px = 2 * Math.tan(camera.fov * Math.PI / 360) * camera.position.distanceTo(dim.position.lerpVectors(a, b, .5)) / canvas.clientHeight, tip = Math.min(13 * px, L * .36);
    if (L < 1e-4) y.set(0, 1, 0); y.normalize(); const x = y.clone().cross(o1.subVectors(dim.position, camera.position).normalize()); if (x.lengthSq() < 1e-4) x.set(1, 0, 0).applyQuaternion(camera.quaternion).addScaledVector(y, -x.dot(y)); x.normalize();
    dim.quaternion.setFromRotationMatrix(M.makeBasis(x, y, a.crossVectors(x, y))); bar.scale.set(1.5 * px, Math.max(1e-5, L - 2 * tip), 1.5 * px);
    ends.forEach((e, i) => { e.position.y = i ? -L / 2 : L / 2; e.children[0].scale.setScalar(Math.max(1e-5, tip)); e.children[0].position.y = -tip / 2; e.children[1].scale.set(1.2 * px, 18 * px, 1.2 * px); });
  }

  // ---- motion: move a part by a world transform applied on top of its home pose
  const M = new THREE.Matrix4(), T = v => new THREE.Matrix4().makeTranslation(v.x, v.y, v.z), R = q => new THREE.Matrix4().makeRotationFromQuaternion(q);
  const pose = (o, mat) => { const h = home[o.name]; M.compose(h.p, h.q, h.s).premultiply(mat); M.decompose(o.position, o.quaternion, o.scale); };
  const angle = (p, id) => (p?.deg || 0) * (over(id) ? -1 : 1) * Math.PI / 180, moved0 = (p, id) => W(p?.move || [0, 0, 0], id);
  function stance(p, id, k = 1, from) { const a = W(p.pivot || [0, 0, 0], id), q = new THREE.Quaternion().setFromAxisAngle(W(p.axis || [0, 1, 0], id).normalize(), angle(from, id) * (1 - k) + angle(p, id) * k); return T(moved0(from, id).lerp(moved0(p, id), k).add(a)).multiply(R(q)).multiply(T(a.clone().negate())); }
  // a held part moves from where it is held
  const poseHeld = (id, mat) => { const h = held[id] && stance(held[id], id); for (const o of of(id)) pose(o, h ? mat.clone().multiply(h) : mat); };
  const poseAll = mat => { for (const id of [step.part, ...(step.with || [])]) poseHeld(id, mat); };
  const swung = (p, ax, rad, by) => T(by ? p.clone().add(by) : p).multiply(R(new THREE.Quaternion().setFromAxisAngle(ax, rad))).multiply(T(p.clone().negate())), sense = id => over(id) ? -1 : 1;
  // other parts that move in step with the motion, each its own way; k is how far it has got
  const along = (m, k) => { for (const a of m.also || []) for (const id of a.parts) poseHeld(id, a.out ? T(W(a.out, id).multiplyScalar(k)) : swung(W(a.pivot, id), W(a.axis, id).normalize(), sense(id) * a.deg * k * Math.PI / 180)); };
  // `whole`: how solid the step's part is, 1 to 0. A part that comes off fades out on its second move, before it crosses anything, and fades in on the way back
  let whole = 1;
  function animate(t) {
    whole = 1;
    const m = step?.motion, shift = new THREE.Vector3(), p0 = step?.pose; taken.identity(); if (p0) hold(Object.fromEntries([p0].flat().flatMap(p => p.parts.map(id => [id, p]))), ease(span(t, .6, 2.6)), held); if (p0) cables(); if (!m) return shift;
    if (m.kind === 'slide') {
      const l = lines[m.along], a = dist(m.from, l.L), b = dist(m.to, l.L), H = l.at(dist(m.home ?? m.from, l.L)), k = ease(span(t, .8, 2.2)) * (m.home == null ? 1 - ease(span(t, 4.4, 5)) : 1);
      const B = l.at(a + (b - a) * k), q = new THREE.Quaternion().setFromUnitVectors(H.t, B.t), open = 1 + .2 * ease(span(t, .3, .8)) * (1 - ease(span(t, 2.3, 2.7))); // squeezed tabs open the clamp
      poseAll(T(B.p).multiply(R(q)).multiply(new THREE.Matrix4().makeScale(open, open, open)).multiply(T(H.p.clone().negate()))); shift.copy(B.p).sub(H.p);
    } else if (m.kind === 'pull' || m.kind === 'fit') {
      const p = m.pivot ? W(m.pivot, step.part) : middle[step.part], ax = W(m.axis || [0, 0, 1], step.part).normalize();
      let k1 = 1, k2 = 0, w = 0;
      if (m.kind === 'pull') { w = m.twist && t < 1.6 ? Math.sin(span(t, .4, 1.6) * Math.PI * 4) * m.twist * Math.PI / 180 : 0; if (!still) { const back = t > 4.4; k1 = back ? 0 : ease(span(t, 1.4, 2.3)); k2 = back ? 0 : ease(span(t, 2.2, 3.7)); whole = back ? span(t, 4.4, 5) : 1 - span(k2, 0, .35); } }
      else { k2 = 1 - ease(span(t, 0, 1.5)); k1 = 1 - ease(span(t, 1.4, 2.4)); whole = still ? 1 : Math.min(1 - span(k2, 0, .35), 1 - span(t, 5, 5.3)); }
      shift.copy(W(m.out[0], step.part).multiplyScalar(k1)).add(W(m.out[1], step.part).multiplyScalar(k2));
      poseAll(T(p.clone().add(shift)).multiply(R(new THREE.Quaternion().setFromAxisAngle(ax, w))).multiply(T(p.clone().negate())));
    } else if (m.kind === 'turn') {
      const p = m.center ? W(m.center, step.part) : middle[step.part], ax = W(parts[step.part].axis, step.part).normalize(), rad = m.deg * Math.PI / 180;
      let k = ease(span(t, .4, 2.8)), up = 0;
      if (m.lift) { up = m.fit ? 1 - ease(span(t, .3, 1.4)) : ease(span(t, 2.4, 3.6)); k = m.fit ? ease(span(t, 1.4, 3)) : ease(span(t, .4, 2.3)); }
      const done = m.fit ? k - 1 : k; // `run` is the way along the thread
      shift.copy(ax).multiplyScalar((m.lift || 0) * up + (m.run || 0) * done);
      poseAll(swung(p, ax, rad * done, shift)); along(m, done);
      arrow.position.copy(p).addScaledVector(ax, m.center ? 0 : size[step.part] * .2).add(shift); arrow.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), ax);
      arrow.rotateZ(rad * k * .6); arrow.scale.setScalar((m.center ? Math.min(.5, size[step.part]) : size[step.part]) * .72); flip.scale.y = rad < 0 ? -1 : 1;
    } else if (m.kind === 'swing') {
      const k = ease(span(t, .5, 1.9)) * (m.stay ? 1 : 1 - ease(span(t, 3.4, 4.6))), id = step.part, l = step.label || parts[id].anchor, at = l ? W(l, id) : middle[id];
      poseAll(taken.copy(swung(W(m.pivot, id), W(m.axis, id).normalize(), sense(id) * m.deg * k * Math.PI / 180))); along(m, k); return shift.copy(at).applyMatrix4(taken).sub(at); // the label goes round with the part
    }
    taken.makeTranslation(shift.x, shift.y, shift.z); return shift;
  }

  const carry = (id, t) => { const p = !sel && [step?.pose || []].flat().find(p => p.parts.includes(id)); return p ? stance(p, id, ease(span(t, .6, 2.6)), held[id]) : held[id] ? stance(held[id], id) : new THREE.Matrix4(); };

  // the balls around the meshes of an object, where it stands on the car: x, y, z and radius
  const around0 = o => { o.balls = o.meshes.map(m => { const { center: c, radius: r } = m.geometry.boundingSphere.clone().applyMatrix4(m.matrixWorld); return { x: c.x, y: c.y, z: c.z, r }; }); };
  // what would be smaller than about 2 pixels is not drawn, nor what the car hides behind its own parts. For new shadows everything counts (`whole`), because light comes from elsewhere
  const ball = new THREE.Vector3(); let brisk = true;
  function tiny(whole) {
    const hiding = brisk && !whole && !slicer.now && inner.look(camera.position);
    const k = canvas.clientHeight / Math.tan(camera.fov * Math.PI / 360) / 2;
    for (const n in nodes) if (nodes[n].visible) nodes[n].meshes.forEach((m, i) => m.layers.set(hiding && !driven[n] && inner.hides(n, i) || !m.userData.skin && m.userData.r * k < ball.copy(m.geometry.boundingSphere.center).applyMatrix4(m.matrixWorld).distanceTo(camera.position) ? 1 : 0));
  }

  // most of the car is drawn in a few large pieces, see join.js. They are made when no more files are on their way
  const joined = joiner(renderer, scene, root, camera), alone = m => m.userData.wired && wide.value > 0; let taking = 0; joined.onBuilt = () => { dirty = 2; }; canvas.addEventListener('webglcontextrestored', () => { dirty = 3; });
  const takeIn = () => { clearTimeout(taking); taking = setTimeout(() => { taking = 0; if (!loading) joined.take(nodes); }, 400); }; takeIn();

  // ---- drawing: only when something moves
  let tick = 0, sway = null; const lampOff = new THREE.Vector3();
  // how often the browser lets a page draw, in seconds: the usual gap between turns in which nothing was drawn. iPhones hold some pages at half the rate
  let turn0 = 0, gaps = [], drew = true; const beat = () => gaps.length < 5 ? 0 : [...gaps].sort((a, b) => a - b)[gaps.length >> 1] / 1000;
  function frame(now) { if (!running) return; requestAnimationFrame(frame); if (!drew) gaps = [...gaps.slice(-8), now - turn0]; turn0 = now; const n = renderer.info.render.frame; draw(now / 1000); drew = renderer.info.render.frame !== n; }
  function draw(now, force) {
    if (fly) { const k = ease(span(now, fly.t, fly.t + (still ? .001 : fly.d))); if (fly.round) goRound(k); else camera.position.lerpVectors(fly.p0, fly.p1, k); controls.target.lerpVectors(fly.a0, fly.a1, k); dirty = 2; if (k >= 1) { fly = null; look = true; } }
    controls.update(); if (force) { camera.updateMatrixWorld(); fading(now, true); }
    if (look && !fly && (force || now - swept > .1 || now < swept)) { camera.updateMatrixWorld(); sweep(camera, now); } fading(now, force);
    // on a device that can't keep up, the car is a little less sharp while it turns, and sharp again once it rests. `pace`: seconds from picture to picture while someone turns it and nothing is loading
    if (turned) { if (moved && !fly && !loading && now > turnedAt) pace += (Math.min(.05, now - turnedAt) - pace) * (now - turnedAt < .5 ? .1 : 0); if (pace > .028 && beat() && pace > beat() * 1.3) slow = true; turnedAt = now; } turned = false;
    const ratio = brisk && slow && !force && now >= turnedAt && now - turnedAt < .15 ? Math.min(1.5, sharp()) : sharp();
    if (renderer.getPixelRatio() !== ratio) { renderer.setPixelRatio(ratio); dirty ||= 1; }
    const lively = lit.length > 0 && !still; tick++;
    if (!dirty && !lively && !force) return; if (dirty) dirty--;
    const t = still ? 3 : Math.max(0, now - t0) % LOOP, shift = sel ? new THREE.Vector3() : animate(t), pulse = .32 + .2 * Math.sin(now * 4.2);
    // a big part marks itself, then lets its own surface show again
    const calm = sel && !pre && !sel.apart && size[sel.id] > .9 && !lit[0]?.userData.base.userData.wide ? 1 - .82 * ease(span(now, sel.t + 1.8, sel.t + 3)) : 1;
    if (!sel && step?.motion?.out) for (const id of [step.part, ...(step.with || [])]) for (const o of of(id)) for (const m of o.meshes) if (m.userData.skin) { m.userData.skin.opacity = m.userData.base.opacity * whole; m.userData.skin.depthWrite = m.userData.base.depthWrite && whole > .02; m.castShadow = whole > .5 && m.userData.r > .06; }
    for (const m of lit) m.userData.skin.emissiveIntensity = pre ? still ? .7 : pulse + .3 : (still ? .4 : pulse) * calm * (dim.visible ? .35 : 1); // a dimension line has to stand out from the glow
    if (dim.visible) gauge(step.measure);
    renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = !split.far && (force || stale) || (!sel && (!!step?.pose || !!step?.motion && (step.motion.kind !== 'turn' || step.motion.also)) && tick % 2 === 0 && whole > 0); stale = false;
    lamp.position.copy(camera.position).add(lampOff.set(.5, .9, 0).applyQuaternion(camera.quaternion)); lamp.intensity += ((step ? 9 : sel && (sel.linked || roamed) ? iso ? 13 : 9 : trace ? 7 : focus || sel || roamed ? 5 : 0) - lamp.intensity) * (force ? 1 : .12);
    // work light under the car: comes on as the view drops below the engine
    const low = span(controls.target.y - camera.position.y, -.6, 2.5), drop = camera.position.y - controls.target.y;
    // the same light, softer, when a step looks straight at the lower front of the engine
    const flat = step ? (1 - span(drop / camera.position.distanceTo(controls.target), .3, .6)) * span(-controls.target.y, 1.4, 2.6) : 0;
    under.intensity = Math.max(2.6 * low, 2.4 * flat); if (low || flat) { under.position.copy(camera.position); under.position.y -= 3 * low; under.target.position.copy(controls.target); }
    glass.uniforms.mid.value = sel && !lone() ? Math.max(camera.position.distanceTo(sel.pivot), pre ? camera.position.distanceTo(pre.at) : 0) : 0;
    wide.value = trace && !iso ? 1.5 * 2 * Math.tan(camera.fov * Math.PI / 360) / canvas.clientHeight : 0;
    tiny(renderer.shadowMap.needsUpdate); joined.update(renderer.shadowMap.needsUpdate, alone); if (slicer.update(force)) dirty = 2;
    if (sway) { const p = camera.position.clone(), q = camera.quaternion.clone(); camera.applyMatrix4(sway); renderer.render(scene, camera); camera.position.copy(p); camera.quaternion.copy(q); camera.updateMatrixWorld(); } else renderer.render(scene, camera); // while driving the body moves on its springs, so the eye moves against it
    const id = sel?.id || step?.part || focus?.id; let out = null;
    if (pre) { const a = o1.copy(pre.at).project(camera); out = { x: (a.x + 1) / 2, y: (1 - a.y) / 2, seen: a.z < 1 }; }
    else if (id && of(id).some(o => o.visible)) { const a = (sel ? sel.spot.clone() : dim.visible && !step.label ? dim.position.clone().sub(shift) : step?.label ? W(step.label, step.part) : (parts[id].anchor ? W(parts[id].anchor, id) : middle[id].clone())).applyMatrix4(sel?.at || dim.visible && !step.label ? new THREE.Matrix4() : carry(id, t)).add(shift).project(camera); out = { x: (a.x + 1) / 2, y: (1 - a.y) / 2, seen: a.z < 1 && !sel?.lost && (sel || whole > .3) }; }
    onFrame?.(out);
  }
  // a long car fits a narrow screen only from farther away
  new ResizeObserver(() => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); reachOut(); dirty = 3; if ((last?.wide || last?.fit) && !moved && !sel?.linked) { const [p, a] = place(last); if (fly) fly.p1 = p; else { camera.position.copy(p); controls.target.copy(a); } } draw(performance.now() / 1000, true); }).observe(canvas);
  document.addEventListener('visibilitychange', () => { const was = running; running = !document.hidden; if (running && !was) { dirty = 3; requestAnimationFrame(frame); } });
  requestAnimationFrame(frame);

  prepare(); renderer.compile(new THREE.Mesh(new THREE.PlaneGeometry(), glass), camera, scene);

  // `wide` views are pulled back on narrow screens so the whole bay stays in frame
  let last = null;
  // the nearest place, looking along `look`, from which all of `fit` (3D objects, or a point) is in the picture, above the lowest `clear` pixels, and with `room`, a share of the way, to spare
  function around(v) {
    const z = V(v.look).normalize(), x = new THREE.Vector3(0, 1, 0).cross(z).normalize(), y = z.clone().cross(x), ky = Math.tan(camera.fov * Math.PI / 360) * .86, kx = ky * camera.aspect, kb = v.clear ? Math.min(ky, ky / .86 * Math.max(.3, 1 - 2 * v.clear / canvas.clientHeight)) : ky, q = new THREE.Vector3(), L = [-1, -1, -1, -1].map(() => -Infinity);
    for (const n of v.fit) for (const c of nodes[n] ? cloudsOf(nodes[n]) : Array.isArray(n) ? [{ p: n, n: 1 }] : []) for (let i = 0; i < c.n; i++) { q.fromArray(c.p, i * 3); const a = q.dot(x), b = q.dot(y), d = q.dot(z); [d + a / kx, d - a / kx, d + b / ky, d - b / kb].forEach((w, j) => { L[j] = Math.max(L[j], w); }); }
    const d = Math.max((L[0] + L[1]) / 2, (L[2] * ky + L[3] * kb) / (ky + kb)), a = (L[0] - L[1]) * kx / 2, b = ((L[2] - d) * ky + (d - L[3]) * kb) / 2, p = new THREE.Vector3().addScaledVector(x, a).addScaledVector(y, b).addScaledVector(z, d); let mid = 0, k = 0;
    for (const n of v.fit) if (nodes[n]) { mid += new THREE.Box3().setFromObject(nodes[n]).getCenter(q).dot(z); k++; }
    const a0 = p.clone().addScaledVector(z, mid / Math.max(1, k) - d); return [p.addScaledVector(z, (d - mid / Math.max(1, k)) * (v.room || 0)), a0];
  }
  const place = v => { if (v.fit) { if (v.fit.length) return around(v); v = areas.car.view; } const a = v.flip ? new THREE.Vector3(-v.at[0], v.at[1], v.at[2]) : V(v.at), p = v.flip ? new THREE.Vector3(-v.from[0], v.from[1], v.from[2]) : V(v.from); if (v.wide) p.sub(a).multiplyScalar(Math.max(1, 1.3 / camera.aspect)).add(a); return [p, a]; };
  function go(v, now) { last = v; moved = roamed = false; look = true; const [p, a] = place(v); if (now) { camera.position.copy(p); controls.target.copy(a); dirty = 3; return; } flight(p, a); }

  function reset(off, keep, rest = resting()) { look = fresh = true; letGo(); idle = rest; held = { ...idle, ...keep }; away = off; step = focus = sel = null; ghosts = []; trace = null; web = false; if (iso) { iso = null; past = past.map(([h]) => [h, null]).filter(([h], i, all) => h !== (all[i + 1]?.[0] ?? hidden)); onPeel?.(); } }
  function restPose() { for (const n in home) { nodes[n].matrixAutoUpdate = true; nodes[n].position.copy(home[n].p); nodes[n].quaternion.copy(home[n].q); nodes[n].scale.copy(home[n].s); } holdAll(); lift(); ajar(); for (const n in driven) if (nodes[n]) pose(nodes[n], driven[n]); for (const n in split.off) nodes[n].position.add(split.off[n]); }
  // every object but these, also of files that come in later
  const but = list => { const left = new Set(list); return new Set([...Object.keys(nodes), ...Object.values(parts).flatMap(p => p.nodes.flatMap(n => [n, n + '_r']))].filter(n => !left.has(n) && !left.has(pair(n)))); };
  // while someone drives, see drive.js: where objects stand, by name, and which of them shine: [name, materials, color, how strongly]
  let driven = {}; const shining = new Map();
  function shine(list) {
    for (const [n, on, color, power] of list) for (const m of nodes[n]?.meshes || []) { const b = m.userData.base; if (!on.includes(b.name) || (shining.get(m) || 0) === power) continue; let c = m.userData.lampOn; if (!c) { c = m.userData.lampOn = b.clone(); c.onBeforeCompile = b.onBeforeCompile; c.customProgramCacheKey = b.customProgramCacheKey; } c.emissive.setHex(color); c.emissiveIntensity = power; shining.set(m, power); m.userData.shine = power ? c : null; dress(m); }
    if (!list.length) { for (const m of shining.keys()) { m.userData.shine = null; dress(m); } shining.clear(); }
  }
  function holdAll() { const was = hand; hand = hand ? '' : '_r'; hold(idle); hand = was; hold(held); }
  // folded, lowered or opened parts: { id: { pivot, axis, deg, move } }, measured from home. On the passenger's side a fold turns the other way.
  // `idle`: those that a part on the car keeps there for good, the same on both sides
  let held = {}, idle = {};
  function hold(set, k = 1, from) { for (const id in set) { const mat = stance(set[id], id, k, from?.[id]); for (const o of of(id)) pose(o, mat); } }

  // light whatever the screen is about: the selected part if there is one, otherwise the step's or job's part
  function mark() {
    clearLight(); restPose(); arrow.visible = dim.visible = false; settle(); const lead = pre?.id || sel?.id || step?.part || focus?.id;
    for (const id of ghosts) if (id !== lead && id !== sel?.id) ghost(id);
    tinted.forEach(charge);
    if (sel) { if (sel.apart) light(step.part); if (!panels.has(lead) || pre || sel.apart) light(lead); if (pre) calmly(sel.id); return; }
    const id = step?.part || focus?.id; if (id) light(id); if (step?.motion?.out) (step.with || []).forEach(calmly); arrow.visible = step?.motion?.kind === 'turn'; dim.visible = !!step?.measure; t0 = performance.now() / 1000 + .5;
  }

  // ---- model files. `fetch` only downloads one, `add` puts it on the car
  const bytes = {}, fetch = (key, onProgress) => loaded[key] || (bytes[key] ||= get(files[key].model, onProgress).catch(e => { delete bytes[key]; throw e; }));
  function add(key, onProgress) {
    if (!loaded[key]) loading++;
    return loaded[key] ||= fetch(key, onProgress).then(build).then(g => {
      delete bytes[key]; const fresh0 = [];
      for (const o of [...g.children]) if (o.name) { root.add(o); adopt(o); fresh0.push(o); if (o.name.endsWith('_r') && owner[pair(o.name)]) owner[o.name] ||= owner[pair(o.name)]; } root.updateMatrixWorld(true); fresh0.forEach(around0);
      for (const id in parts) if ((parts[id].file || 'base') === key) { locate(id); measure(id); } holdAll(); const late = Object.keys(doors.has).filter(n => fresh0.some(o => o.name === n)); if (late.some(n => doors.place(n))) { ajar(late); carried(late); } border(); shells(); wireUp(); settle(true); prepare(); if (split.far) spread(split.far);
    }).finally(() => { loading--; takeIn(); }).catch(e => { delete loaded[key]; delete bytes[key]; throw e; });
  }
  let entered = null;
  // `only`: 'driver' or 'passenger' for a job that is done on one side at a time
  // `using`: the model files the job works with, 'base' for the engine bay. Without it the whole car is on show
  function enter(name, using = null, shows = [], only) {
    const key = [name, only, using, ...shows].join(); if (key === entered) return; entered = key; work = using; if (using) { shutDoors(); rejoin(); }
    reset(); one = !!only; side(only === 'passenger' ? '_r' : ''); fill(guests, shows.flatMap(kit)); if (name !== area) { auto.clear(); area = name; scene.userData.aim(areas[name].light); }
    border(); mark(); settle(true);
  }

  // ---- clicking parts: a click is a press that doesn't travel. A finger is less steady and less exact than a mouse
  const ray = new THREE.Raycaster(), sight = new THREE.Raycaster(), at = new THREE.Vector2(); ray.layers.enable(JOINED); sight.layers.enable(JOINED); sight.layers.enable(1); // it looks from other places, so it meets what is not drawn from here too
  let down = null; const isTouch = e => e.pointerType === 'touch', slack = e => isTouch(e) ? 10 : 4;
  // fingers on the car. One turns it, but only once it has travelled too far for a tap. Two zoom at the place between them and move, and what is left of them doesn't turn
  const fingers = new Map(); let tap = null;
  function touch(e) { if (e.isPrimary) fingers.clear(); fingers.set(e.pointerId, e); controls.zoomSpeed = 1; controls.rotateSpeed = 0; if (fingers.size === 2) { const [a, b] = fingers.values(); aimAt((a.clientX + b.clientX) / 2, (a.clientY + b.clientY) / 2); } }
  canvas.addEventListener('pointerdown', e => { if (isTouch(e)) touch(e); else controls.rotateSpeed = 1; down = e.button === 0 && (!isTouch(e) || fingers.size === 1) ? { x: e.clientX, y: e.clientY } : null; }, true);
  canvas.addEventListener('pointermove', e => { if (fingers.has(e.pointerId)) fingers.set(e.pointerId, e); if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) <= slack(e)) return; down = null; if (isTouch(e)) controls.rotateSpeed = Math.min(1, canvas.clientHeight / 600); });
  // a second tap at the same place zooms to the part of the first one, also when its details have opened there in the meantime
  const twice = (e, click) => { const again = tap && (click || e.target !== canvas) && e.timeStamp - tap.timeStamp < 350 && Math.hypot(e.clientX - tap.clientX, e.clientY - tap.clientY) < 30; tap = !again && click ? e : null; if (again && sel) frameUp(sel.id); return again; };
  addEventListener('pointerup', e => { const click = down && e.target === canvas && Math.hypot(e.clientX - down.x, e.clientY - down.y) <= slack(e); down = null; fingers.delete(e.pointerId); if (isTouch(e) && twice(e, click) || !click) return; const r = canvas.getBoundingClientRect(); pick(e.clientX - r.left, e.clientY - r.top, slack(e)); });
  addEventListener('pointercancel', e => { down = null; fingers.delete(e.pointerId); });
  const named = o => { o = o.userData.of || o; while (o && !nodes[o.name]) o = o.parent; return o; }; // meshes with several materials sit one level down
  // nearest thing on the ray that is really there: not taken off, not see-through
  const solid = () => { const out = []; for (const n in nodes) if (nodes[n].visible && !faint(n)) for (const m of nodes[n].meshes) if (!m.userData.thin) out.push(m); return out; };
  function strike(list) { const h = meets(ray, list)[0]; if (!h) return null; const n = named(h.object).name; return { id: owner[n] || null, point: h.point.clone(), node: n }; }
  const hitNode = (x, y) => { at.set(x / canvas.clientWidth * 2 - 1, 1 - y / canvas.clientHeight * 2); ray.setFromCamera(at, camera); const h = meets(ray, [...solid(), ...slicer.list])[0]; return h ? named(h.object).name : null; };
  function under0(x, y, near = 4) {
    const list = [...solid(), ...slicer.list], cast = (dx, dy) => { at.set((x + dx) / canvas.clientWidth * 2 - 1, 1 - (y + dy) / canvas.clientHeight * 2); ray.setFromCamera(at, camera); return strike(list); };
    let hit = cast(0, 0);
    // thin hoses are hard to hit: look a little around the pointer before settling for a panel or nothing
    if (!hit?.id || panels.has(hit.id)) for (const [dx, dy] of [[near, 0], [-near, 0], [0, near], [0, -near]]) { const h = cast(dx, dy); if (h?.id && !panels.has(h.id)) { hit = h; break; } }
    // a finger beside the small part that a step is about means that part
    const id = near > 4 && !sel && step?.part; if (id && hit?.id !== id && size[id] / camera.position.distanceTo(middle[id]) / Math.tan(camera.fov * Math.PI / 360) * canvas.clientHeight / 2 < 44) for (let i = 0; i < 16; i++) { const h = cast(Math.cos(i * Math.PI / 4) * (i < 8 ? 9 : 18), Math.sin(i * Math.PI / 4) * (i < 8 ? 9 : 18)); if (h?.id === id) { hit = h; break; } }
    if (!hit?.id && trace && !iso) { let best = 15; const v = new THREE.Vector3(); for (const n of trace) if (nodes[n].visible) for (const c of cloudsOf(nodes[n])) for (let i = 0; i < c.n; i++) { v.fromArray(c.p, i * 3); const q = v.clone().project(camera), d = q.z < 1 ? Math.hypot((q.x + 1) / 2 * canvas.clientWidth - x, (1 - q.y) / 2 * canvas.clientHeight - y) : 99; if (d < best) { best = d; hit = { id: owner[n], node: n, point: v.clone() }; } } }
    return hit;
  }
  function pick(x, y, near) {
    const hit = under0(x, y, near); tapped = hit?.node || ''; if (hit?.id && !one && nodes[pair(hit.node)]) { clearLight(); side(hit.node.endsWith('_r') && !parts[hit.id].nodes.includes(hit.node) ? '_r' : ''); }
    onPick?.(hit?.id || null, hit?.point);
  }

  // the part under a resting or slowly moving mouse. Looking takes a few milliseconds, so never more than a fifth of the time
  let wait = 0, cost = 10, spot0 = null; const leave = () => { clearTimeout(wait); wait = 0; spot0 = null; onHover?.(null); };
  canvas.addEventListener('pointermove', e => { if (e.buttons) return leave(); const r = canvas.getBoundingClientRect(); spot0 = [e.clientX - r.left, e.clientY - r.top]; wait ||= setTimeout(() => { wait = 0; if (!spot0 || fly) return; const t = performance.now(), hit = under0(...spot0); cost = performance.now() - t; onHover?.(hit?.id || null, ...spot0); }, Math.max(30, cost * 4)); });
  canvas.addEventListener('pointerleave', leave); canvas.addEventListener('pointerdown', leave);
  canvas.addEventListener('dblclick', () => { if (sel) frameUp(sel.id); });

  const pivot = (id, point) => point && size[id] > 1.5 ? point.clone() : middle[id];
  // points spread over a part, for checking what blocks it
  function samples(id) { const out = [], v = new THREE.Vector3(); for (const o of of(id)) o.traverse(m => { if (!m.isMesh) return; const p = m.geometry.attributes.position; for (let i = 0; i < 5; i++) out.push(m.localToWorld(v.fromBufferAttribute(p, Math.floor((i + .5) / 5 * p.count))).clone()); }); const gap = Math.max(1, out.length / 10); return out.filter((_, i) => i % gap < 1); }
  // the clearest side to see a part from, and what still has to go see-through
  function vantage(id) {
    const a = middle[id], r = Math.min(20, Math.max(2.6, size[id] * 1.8)), now = camera.position.clone().sub(controls.target).normalize(), pts = samples(id), list = solid(); let best = null;
    for (const d of [now, V([0, 1, .7]), V([.8, .8, .6]), V([-.8, .8, .6]), V([.4, .1, 1]), V([.3, -.8, .7]), V([-.6, -.7, .4]), V([1, .15, 0]), V([-1, .15, 0]), V([.3, .4, -1])]) {
      const dir = d.clone().normalize(), p = a.clone().addScaledVector(dir, r), block = new Map(); let seen = 0;
      for (const q of pts) {
        const to = q.clone().sub(p), L = to.length(); sight.set(p, to.normalize()); sight.far = L - .06; let clear = true;
        for (const h of meets(sight, list)) { const o = named(h.object), k = o && owner[o.name]; if (!o?.visible || k === id) continue; clear = false; if (k) block.set(k, (block.get(k) || 0) + 1); }
        seen += clear;
      }
      sight.far = Infinity; const score = seen / pts.length - block.size * .02 + (d === now ? .15 : 0);
      if (!best || score > best.score) best = { score, p, a, side: seen / pts.length <= .6 };
    }
    return best;
  }
  // the largest of these parts, and whether enough of it can be seen from here
  function largest(ids) { ids = ids.filter(id => of(id).length); return ids.length ? ids.reduce((a, b) => size[b] > size[a] ? b : a) : null; }
  function inSight(id) {
    const cam = there(), list = solid(), p = new THREE.Vector3(), pts = samples(id), px = size[id] / (2 * middle[id].distanceTo(cam.position) * Math.tan(cam.fov * Math.PI / 360)) * canvas.clientHeight;
    const seen = pts.filter(q => {
      p.copy(q).project(cam); if (p.z > 1 || p.x < -.95 || p.x > free() || Math.abs(p.y) > .95) return false;
      const to = q.clone().sub(cam.position), L = to.length(); sight.set(cam.position, to.normalize()); sight.far = L - .06; const hits = meets(sight, list); sight.far = Infinity;
      return !hits.some(h => { const o = named(h.object); return o?.visible && owner[o.name] !== id; });
    });
    return px > 20 && seen.length >= pts.length * .3;
  }

  return {
    fetch, add, enter, follow, stand, hasNode: n => !!nodes[n], meshesOf: n => nodes[n]?.meshes || [], fits: n => parts[owner[n]]?.spare === true || !spare(n), onShow: n => !!nodes[n]?.visible && !faint(n), has: id => of(id).length > 0,
    show(s, off, fallback, keep, rest) { reset(off, keep, rest); step = s.part ? s : null; ghosts = s.part && s.seeThrough || []; mark(); go(s.view ? { ...s.view, flip: over(s.part) } : { ...fallback, flip: over() }); },
    // the whole car from the side `v` looks from, as large as fits, and again once more of it has loaded
    overview(v) { reset(); mark(); go({ look: V(v.from).sub(V(v.at)).toArray(), get fit() { return Object.keys(nodes).filter(n => nodes[n].visible); } }); },
    refit(now) { if (!moved && !sel && last?.fit) go(last, now); },
    // all the wiring of the car, seen through the rest of it. The view stays where it is
    wiring(on) { if (web === on) return; if (on) rejoin(); web = on; trace = null; if (on) weave(); mark(); look = true; },
    // a circuit: these objects stay solid, the rest of the car goes faint, other wires a little less
    circuit(list, look) { shutDoors(); rejoin(); reset(); trace = list.filter(n => nodes[n]); mark(); go({ fit: trace, look }); },
    sideOf(n) { tapped = n; side(n.endsWith('_r') && nodes[pair(n)] ? '_r' : ''); },
    feature(id, v, seeThrough, off, keep, rest) { reset(off, keep, rest); focus = { id }; ghosts = seeThrough || []; mark(); go({ ...v, flip: over(id) }); },
    // details of one part. Tapped: the view stays put. Reached from a link: fly to where it can be seen.
    preview,
    // `apart`: during a step on a touch screen the step's part stays yellow, and the tapped one lights up in blue
    select(id, point, apart) {
      if (!point && split.k < 1) drift(99); // it is on its way: the view goes to where it ends up
      letGo();
      const back = sel ? sel.back : fly ? { p: fly.p1, a: fly.a1 } : { p: camera.position.clone(), a: controls.target.clone() };
      sel = { id, apart: apart && step && id !== step.part, at: point, pivot: pivot(id, point), back, t: performance.now() / 1000 };
      if (!point) { sel.linked = true; auto.clear(); settle(); const v = vantage(id); sel.side = v.side; flight(...beside(v.p, v.a)); }
      else { const x = o1.copy(point).project(camera).x, over = x - (free() - .12); if (cover && over > 0) { const d = o1.copy(point).sub(camera.position).dot(camera.getWorldDirection(o0)), v = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion).multiplyScalar(over * d * Math.tan(camera.fov * Math.PI / 360) * camera.aspect); flight(camera.position.clone().add(v), controls.target.clone().add(v), .5); } } // clicked where the details are now
      sel.spot = point || middle[id]; mark(); ahead(); if (!point) sel.spot = seat(id, sel.side ? middle[id] : undefined);
    },
    // `still`: without going back to where the camera was before
    deselect(still) { if (!sel) return; const b = sel.back, was = letGo(); sel = null; if (still) { fly = null; if (b) onMoved?.(); } else if (b && (fly || b.p.distanceTo(camera.position) > .05)) flight(b.p, b.a); else if (was) flight(was.p, was.a); mark(); look = true; },
    // hiding, isolating and taking the body off
    hide(id) { peel(() => { hidden = [...hidden, id]; if (iso === id) iso = null; }); },
    unhide(id) { peel(() => { hidden = hidden.filter(k => !kit(k).includes(id)); }); },
    isolate(id) { peel(() => { iso = iso === id ? null : id; }); if (iso) { frameUp(id); ahead(); } },
    refresh() { if (!step && !focus) { idle = resting(); held = { ...idle }; restPose(); stale = true; dirty = 3; } settle(); look = true; if (split.far) spread(split.far, .2); }, // other parts are on the car now
    undo() { if (past.length) [hidden, iso] = past.pop(); undone(); },
    showAll() { if (!hidden.length && !iso) return; hidden = []; iso = null; past = []; undone(); },
    stripBody(on) { bare = on; settle(); look = true; if (split.far) { spread(split.far); if (!moved && !sel) go(last); } }, hasBody: () => shell.size > 0 && !onBody(), stripped, inBody: id => list(id).some(n => shell.has(n)),
    drive(stands, lamps, away = null) { rejoin(); const old = driven; driven = stands; sway = away; if (Object.keys(old).some(n => !stands[n])) restPose(); for (const n in stands) if (nodes[n]) { pose(nodes[n], stands[n]); if (stands[n].bent) { nodes[n].matrixAutoUpdate = false; nodes[n].matrix.copy(M); nodes[n].matrixWorldNeedsUpdate = true; } } shine(lamps); stale ||= tick % 2 === 0; dirty = 2; }, scene, camera,
    dim(on) { if (dark !== on) { dark = on; daylight(); dirty = 3; } }, // night while driving
    // a place to look from, with `only` some parts of the car on show, also of files that come in later
    look(v) { reset(v?.only ? but(v.only.flatMap(id => parts[id].nodes)) : null); mark(); settle(); look = true; if (v) go(v); else go(areas.car.view); },
    // a moment of what is shown step by step: these objects stay solid, `around` them only those, or the whole car, see-through. One part can be marked
    // the whole car without `around`, but no bolts and other small parts: see-through, each one costs as much time as a door
    // these objects glow, whatever part they belong to
    tint(list) { tinted = list; mark(); dirty = 3; },
    stage(list, around, { part, look, fit }) { rejoin(); reset(around ? but([...list, ...around]) : { has: n => !list.includes(n) && !!nodes[n] && (spare(n) || nodes[n].meshes.every(m => m.userData.r <= .8)) }); trace = list.filter(n => nodes[n]); if (part) focus = { id: part }; mark(); go({ fit: (fit || trace).filter(n => nodes[n] || Array.isArray(n)), look, clear: 72 }); }, cloudsOf: n => cloudsOf(nodes[n]),
    isHidden: id => parts[id].nodes.every(n => gone.has(n)), isolated: () => iso, needed: id => !sel || sel.id !== id ? false : list(id).some(n => need.has(n)), peeled: () => hidden.length > 0 || !!iso,
    zoomTo: frameUp, inset(px) { cover = canvas.clientWidth ? px / canvas.clientWidth : 0; },
    hasHood: () => [...lid].some(n => nodes[n]) && !lidOff() && !stripped(), raised: () => !!raise.to, raiseHood(on) { raise.to = on ? 1 : 0; look = true; dirty = 3; settle(); },
    // doors, windows and the tailgate, by key: the id on the car's left, with _r on its right
    openings: () => doors.each.filter(e => e.own.some(n => nodes[n])), hasOpenings: () => !work && !stripped() && doors.each.some(e => e.own.some(n => nodes[n])), isOpen: key => !!doors.by[key]?.to,
    swing(key, on) { doors.by[key].to = on ? 1 : 0; look = true; dirty = 3; }, swingAll(on, which = () => true) { for (const e of doors.each) if (which(e)) e.to = on ? 1 : 0; look = true; dirty = 3; },
    // those that carry a part, on the side that was tapped. Some parts have a piece in each door: a tapped piece counts alone
    openersOf(id) { if (work || split.far || !parts[id]) return []; const own = list(id), all = own.includes(tapped) ? [tapped] : own; return [...new Set(all.map(n => doors.has[n]?.e || doors.tied(n)).filter(Boolean))].map(({ key, name, pane }) => ({ key, name, pane })); },
    // from the far side of the car it can't be seen: go round to the same place on its own side
    showSide(key) {
      const { faces, s } = doors.by[key]; if (!faces || sel) return; const out = V(faces), b = new THREE.Box3(), at = new THREE.Vector3(), p = fly ? fly.p1 : camera.position, a = fly ? fly.a1 : controls.target; out.x *= s; for (const n in nodes) if (!doors.has[n]) b.expandByObject(nodes[n]); b.getCenter(at).x = 0; // the middle of the car, whatever is open
      const far = q => o1.copy(q).sub(at).dot(out), across = q => q.clone().addScaledVector(out, -2 * far(q)); if (far(p) > -4) return; moved = roamed = true; onMoved?.(); flight(across(p), across(a)); fly.round = at;
    },
    // the whole car, each part a way off from the next. 0 puts it together. The view stays on the same side and keeps all of it in the picture
    apart(far) { if (far && work) return; const was = split.far; if (was && far) spread(far, .2, true); else spread(far); if (!was !== !far) go({ look: (fly ? fly.p1.clone().sub(fly.a1) : camera.position.clone().sub(controls.target)).toArray(), clear: 90, room: .07, get fit() { return Object.keys(nodes).filter(n => nodes[n].visible); } }); }, isApart: () => split.far,
    // cut along `axis` at `at`, with what lies on `side` of it on show: see slice.js. null: whole again. The view stays where it is. No coarser shapes meanwhile, the cut has to fit them
    slice(s) { const was = !slicer.now; slicer.set(s); joined.coarse = !s; if (was !== !s) daylight(); dirty = 3; look = true; },
    // is nothing left of this part?
    isCutAway: id => !!slicer.now && of(id).flatMap(cloudsOf).every(c => { for (let i = 0; i < c.n; i++) if (!cutAway(o1.fromArray(c.p, i * 3))) return false; return true; }),
    // how far the cut can go that way, where it starts (through the middle, the front axle or the seats) and where the eye is
    sliceRange(axis) { const b = new THREE.Box3(); root.updateMatrixWorld(true); for (const n in nodes) if (nodes[n].visible) b.expandByObject(nodes[n]); const from = b.min[axis], to = b.max[axis]; return { from, to, at: axis === 'y' ? from + (to - from) * .45 : .02, eye: camera.position[axis] }; },
    hold() { moved = true; }, // no more fitting the car into the picture while the rest of it loads
    largest, inSight,
    recentre() { if (last) go(last); }, redraw() { dirty = Math.max(dirty, 1); },
    debug: { of, draw, animate, pick, sweep, at: hitNode, cloudsOf, solid, faint, auto, veil, state: () => ({ whole, pre, sel, fly, body, lit, plain, moving: moving.size }), ray, middle, size, camera, controls, renderer, nodes, home, brisk(on) { brisk = on; dirty = 3; }, joined, whole: () => !loading && !taking && !joined.busy(), join(on, coarse = true) { joined.on = on; joined.coarse = coarse; dirty = 3; }, beat, holds: () => inner.look(camera.position), slow: () => slow, stop() { running = false; }, start() { running = true; requestAnimationFrame(frame); }, set(t) { if (fly) { camera.position.copy(fly.p1); controls.target.copy(fly.a1); fly = null; } t0 = 1000 - t; draw(1000, true); } },
  };
}
