// Small lights that run along modeled wires, pipes and hoses. The way is worked out from the 3D shape of the objects, in the order they are given.
// Used by Start the engine and by every circuit in Wiring
import { THREE } from './scene.js';

// ---- the way through a chain of objects: from one to the next where they are closest, and inside each one along its surface points
const GAP = .18; // from light to light
const dist = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2, middle = p => [0, 1, 2].map(k => p.reduce((s, q) => s + q[k], 0) / p.length);
const nearest = (list, to) => { let best = 0; list.forEach((p, i) => { if (dist(p, to) < dist(list[best], to)) best = i; }); return best; };
// the points of two objects that are closest to each other
function meet(a, b) { let best = Infinity, out = [a[0], b[0]]; for (const p of a) for (const q of b) { const d = dist(p, q); if (d < best) { best = d; out = [p, q]; } } return out; }
// short steps cost much less than one long one, so the way follows the object and never cuts across
function through(list, from, to) {
  const n = list.length, cost = new Float32Array(n).fill(Infinity), by = new Int32Array(n).fill(-1), done = new Uint8Array(n), a = nearest(list, from), b = nearest(list, to); cost[a] = 0;
  for (;;) { let i = -1; for (let k = 0; k < n; k++) if (!done[k] && (i < 0 || cost[k] < cost[i])) i = k; if (i === b || i < 0) break; done[i] = 1; for (let k = 0; k < n; k++) if (!done[k]) { const c = cost[i] + dist(list[i], list[k]) ** 1.5; if (c < cost[k]) { cost[k] = c; by[k] = i; } } }
  const out = []; for (let i = b; i >= 0; i = by[i]) out.unshift(list[i]); return out;
}
// from a point on the surface to the middle of the pipe or wire there
const core = (list, q, wide) => { for (let i = 0; i < 2; i++) { const by = list.filter(p => dist(p, q) < (wide ? .2 : .1)); if (by.length > 2) q = middle(by); } return q; };
// `wide`: more points are averaged, so that the line runs down the middle of a wide pipe. In a thin one it would cut the bends.
// evenly spaced points: { at, gone: how far along, open: 1 where the car has no model of the wire }
function way(stops, points, wide) {
  const sets = stops.map(s => typeof s === 'string' ? points(s) : [s]).filter(p => p.length); if (sets.length < 2) return [];
  const ends = sets.slice(1).map((p, i) => meet(sets[i], p)), raw = [];
  sets.forEach((p, i) => { const from = ends[i - 1]?.[1] || middle(p), to = ends[i]?.[0] || middle(p); through(p, from, to).forEach((q, k) => raw.push({ q: core(p, q, wide), open: k === 0 && i > 0 && dist(...ends[i - 1]) > .5 })); });
  const line = [{ q: raw[0].q, open: 0 }]; let rest = GAP;
  for (let i = 1; i < raw.length; i++) { const a = raw[i - 1].q, b = raw[i].q, L = Math.sqrt(dist(a, b)); let at = rest; for (; at <= L; at += GAP) line.push({ q: a.map((v, k) => v + (b[k] - v) * at / L), open: +raw[i].open }); rest = at - L; }
  return line.map((o, i) => { const w = Math.min(wide ? 3 : 1, i, line.length - 1 - i); return { at: middle(line.slice(i - w, i + w + 1).map(p => p.q)), gone: i * GAP, open: o.open }; });
}
const LIGHTS = { vertexShader: `attribute float gone, open; uniform float run, far, size, least; varying float on;
void main() { float d = fract((run - gone) / 5.); on = mix(.26, 1., pow(1. - d, 5.)) * mix(1., step(.5, fract(gone / .72)) * .7, open) * step(gone, far); vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; gl_PointSize = clamp(size * mix(.08, .16, on) / -p.z, least * mix(1., 2.2, on), 22.); }`,
fragmentShader: `uniform vec3 color; varying float on; void main() { float r = length(gl_PointCoord - .5) * 2.; if (r > 1.) discard; gl_FragColor = vec4(mix(color, vec3(1.), .55 * smoothstep(.7, 1., on) * (1. - r)), on * (1. - smoothstep(.75, 1., r))); }` };

// of two parts for one place, only the one on the car
export const fits = (view, n) => view.hasNode(n) && view.fits(n);
// the surface points of an object
export const points = (view, n) => fits(view, n) ? view.cloudsOf(n).flatMap(c => Array.from({ length: c.n }, (_, i) => [c.p[i * 3], c.p[i * 3 + 1], c.p[i * 3 + 2]])) : [];
export function lights(path, points, color, wide) {
  const w = way(path, points, wide), g = new THREE.BufferGeometry(), put = (name, k, list) => g.setAttribute(name, new THREE.Float32BufferAttribute(list, k)); put('position', 3, w.flatMap(p => p.at)); put('gone', 1, w.map(p => p.gone)); put('open', 1, w.map(p => p.open));
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...LIGHTS, uniforms: { run: { value: 0 }, far: { value: 1e6 }, size: { value: 1 }, least: { value: 4 * Math.min(devicePixelRatio, 2) }, color: { value: new THREE.Color(color).convertLinearToSRGB() } }, transparent: true, depthTest: false, depthWrite: false })); m.frustumCulled = false; m.renderOrder = 9; return m;
}
// `far`: how much of the way is lit already
export function step(m, run, size, far = 1e6) { m.material.uniforms.run.value = run; m.material.uniforms.far.value = far; m.material.uniforms.size.value = size; }

// a circuit: lights along each of `paths` until stop(). They stand still for people who asked for less motion
export function current(view) {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches; let on = [], asked = 0, last = 0, run = 0;
  const stop = () => { cancelAnimationFrame(asked); for (const m of on) { view.scene.remove(m); m.geometry.dispose(); m.material.dispose(); } if (on.length) view.redraw(); on = []; };
  function frame(now) {
    asked = requestAnimationFrame(frame); if (now - last < 30) return; // 30 pictures a second are enough
    run += still ? 0 : Math.min(.1, (now - last) / 1000) * 6; const canvas = document.getElementById('gl'), size = canvas.height / Math.tan(view.camera.fov * Math.PI / 360) / 2;
    const moved = last && !still || on[0].material.uniforms.size.value !== size; last = now; if (!moved) return; for (const m of on) step(m, run, size); view.redraw();
  }
  return { stop, show(paths, color) { stop(); on = paths.map(p => { const m = lights(p, n => points(view, n), color); m.material.uniforms.least.value *= 1.2; return m; }).filter(m => m.geometry.attributes.position.count); if (!on.length) return; view.scene.add(...on); last = 0; asked = requestAnimationFrame(frame); }, ways: () => on.map(m => m.geometry.attributes.position.count) };
}
