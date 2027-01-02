// The car cut open along a plane: what lies on one side of it is left out of the picture, and can't be tapped. Nothing in the 3D files changes.
// The plane is a clipping plane of the renderer, so it cuts everything that is drawn. The cut itself is drawn here, see `cutter`
import { THREE } from './scene.js';

const plane = new THREE.Plane(), AXES = { x: [[0, 0, 1], [0, 1, 0]], y: [[1, 0, 0], [0, 0, 1]], z: [[1, 0, 0], [0, 1, 0]] }; // for each way of cutting, two directions on the plane
let on = false;
// is this point of the car cut away?
export const cutAway = p => on && plane.distanceToPoint(p) < -1e-4;
// the same for a list of numbers, a few million times a second
export const gone = (x, y, z) => on && plane.normal.x * x + plane.normal.y * y + plane.normal.z * z + plane.constant < 0;

// Is a shape closed all round? Then its cut can be filled in, while a bent sheet, such as a door skin, shows its back.
// The areas of the faces of a closed one, as vectors, add up to nothing, and those areas times their places to its volume, the same along x, y and z.
// That holds for hardly any open shape, and needs no search for edges
export function closed(g) {
  const a = g.attributes.position, p = a.data?.array || a.array, step = a.data?.stride || a.itemSize, from = a.offset || 0, ix = g.index, n = ix ? ix.count : a.count; if (!n) return false;
  const at = i => (ix ? ix.array[i] : i) * step + from, o = at(0), X = p[o], Y = p[o + 1], Z = p[o + 2], s = [0, 0, 0], t = [0, 0, 0, 0, 0, 0, 0, 0, 0]; let area = 0, size = 0;
  for (let i = 0; i < n; i += 3) {
    const u = at(i), v = at(i + 1), w = at(i + 2), ax = p[u] - X, ay = p[u + 1] - Y, az = p[u + 2] - Z, bx = p[v] - X - ax, by = p[v + 1] - Y - ay, bz = p[v + 2] - Z - az, cx = p[w] - X - ax, cy = p[w + 1] - Y - ay, cz = p[w + 2] - Z - az;
    const q = [by * cz - bz * cy, bz * cx - bx * cz, bx * cy - by * cx], m = [ax + (bx + cx) / 3, ay + (by + cy) / 3, az + (bz + cz) / 3]; area += Math.hypot(...q); size = Math.max(size, Math.hypot(...m));
    for (let j = 0; j < 3; j++) { s[j] += q[j]; for (let k = 0; k < 3; k++) t[j * 3 + k] += q[j] * m[k]; }
  }
  const volume = (t[0] + t[4] + t[8]) / 3, slack = Math.max(volume * .03, area * size * 2e-5);
  return volume > 0 && Math.hypot(...s) < area * 2e-3 && t.every((q, i) => Math.abs(q - (i % 4 ? 0 : volume)) < slack);
}

// the inside of a shape behind its cut. Of a closed one it is drawn flat and hatched, as if the cut were solid. Of a sheet it is the back, in its own color but darker.
// Where the car is drawn in large pieces (join.js) a filled mesh leaves its inside to this. One that draws itself draws it too, at the same depth, so this comes after it (`renderOrder`). No offset: the cut would show through thin panels
function back() {
  const m = new THREE.ShaderMaterial({ uniforms: { ink: { value: new THREE.Color() }, full: { value: 0 }, cut: { value: new THREE.Vector4() }, across: { value: new THREE.Vector3() } }, side: THREE.BackSide, clipping: true,
    vertexShader: '#include <clipping_planes_pars_vertex>\nvarying vec3 n,v,at;void main(){vec4 mvPosition=modelViewMatrix*vec4(position,1.);at=(modelMatrix*vec4(position,1.)).xyz;n=normalMatrix*normal;v=-mvPosition.xyz;gl_Position=projectionMatrix*mvPosition;\n#include <clipping_planes_vertex>\n}',
    fragmentShader: `#include <clipping_planes_pars_fragment>
uniform vec3 ink,across;uniform vec4 cut;uniform float full;varying vec3 n,v,at;
void main(){
#include <clipping_planes_fragment>
vec3 ray=at-cameraPosition,on=cameraPosition-ray*(dot(cut.xyz,cameraPosition)+cut.w)/dot(cut.xyz,ray);float line=dot(on,across)/.09,w=fwidth(line);
float hatch=1.-.32*(1.-smoothstep(.4,.9,w))*smoothstep(.26+w,.26-w,abs(fract(line)-.5)),shade=.25+.45*abs(dot(normalize(n),normalize(v)));
gl_FragColor=vec4(ink*mix(shade,hatch,full),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  m.tell = function () { const { of, full } = this.userData, lit = of.userData.skin?.emissive, u = m.uniforms; u.full.value = +full; u.ink.value.copy(of.userData.base.color); if (full) u.ink.value.lerp(lit ? LIT : CUT, lit ? .75 : .5); m.uniformsNeedUpdate = true; };
  return m;
}
const CUT = new THREE.Color(0xc2553c), LIT = new THREE.Color(0xffc400);

// `meshes()`: what is on show and solid. `raycast`: how a mesh is hit, `onFilled(mesh)`: its cut is drawn here from now on
export function cutter(renderer, scene, meshes, raycast, onFilled) {
  const group = new THREE.Group(), backs = new Map(), ball = new THREE.Sphere(), look = back(); scene.add(group); group.matrixAutoUpdate = false;
  let moved = 0;
  const api = {
    now: null, list: [], // what is cut, and the shapes that fill it
    // `axis`: x, y or z, `at`: where on it, `side`: 1 keeps what lies beyond, -1 what lies before. null: whole again
    set(s) {
      moved = on && s ? performance.now() : 0; api.now = s; on = !!s; renderer.clippingPlanes = on ? [plane] : []; if (!s) { for (const b of backs.values()) group.remove(b); backs.clear(); api.list = []; return; }
      plane.normal.set(0, 0, 0)[s.axis] = s.side; plane.constant = -s.side * s.at; const [a, b] = AXES[s.axis]; look.uniforms.cut.value.set(...plane.normal, plane.constant); look.uniforms.across.value.set(...a).add(ball.center.set(...b));
    },
    // for each picture. Finding out which shapes are closed takes a moment the first time, so some wait for the next one, more of them while the cut is moving: true while there are any
    update(all) {
      if (!on) return false; const t = performance.now(), most = t - moved < 200 ? 6 : 30, used = new Set(); let more = false;
      for (const m of meshes()) {
        if (m.userData.base.transparent || m.userData.base.side !== THREE.FrontSide && m.userData.base.side !== THREE.DoubleSide) continue;
        ball.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld); if (Math.abs(plane.distanceToPoint(ball.center)) > ball.radius) continue;
        if (m.userData.filled === undefined) { if (!all && performance.now() - t > most) { more = true; continue; } m.userData.filled = closed(m.geometry); if (m.userData.filled) onFilled(m); }
        const full = m.userData.filled; if (!full && m.userData.base.side === THREE.DoubleSide) continue; // shows its back already
        let b = backs.get(m); if (!b) { backs.set(m, b = new THREE.Mesh(m.geometry, look)); b.userData = { of: m, full }; b.matrixAutoUpdate = false; b.raycast = raycast; b.onBeforeRender = look.tell; b.renderOrder = 2; group.add(b); }
        used.add(m); b.matrix.copy(m.matrixWorld); b.matrixWorld.copy(m.matrixWorld);
      }
      for (const [m, b] of backs) if (!used.has(m)) { group.remove(b); backs.delete(m); }
      api.list = [...backs.values()]; return more;
    },
  };
  return api;
}

const el = (tag, set, ...kids) => { const e = Object.assign(document.createElement(tag), set); e.append(...kids); return e; };
const WAYS = [['x', 'Lengthways'], ['z', 'Across'], ['y', 'Level']];
// the panel: which way the cut goes, where, and which half stays. It stands where the one for the doors does. Returns { stop }
// `onClose`: gets true if the keyboard was in the panel
export function slicePanel(view, place, onClose) {
  let now = null; const ways = WAYS.map(([axis, name]) => el('button', { type: 'button', textContent: name, onclick: () => start(axis) }));
  const slide = el('input', { type: 'range', step: 'any', ariaLabel: 'Where the cut is', oninput: () => cut({ at: +slide.value }) });
  const other = el('button', { type: 'button', textContent: 'Show the other half', onclick: () => cut({ side: -now.side }) }), close = el('button', { type: 'button', className: 'shut', textContent: 'Close', ariaLabel: 'Close this panel', onclick: () => stop() });
  const panel = el('section', { id: 'opens', ariaLabel: 'Slice' }, el('div', { className: 'dash' }, el('b', { textContent: 'Slice' }), close), el('div', { className: 'pick' }, ...ways), el('label', { className: 'steer' }, 'Move the cut', slide), other);
  function cut(change) { now = { ...now, ...change }; view.slice(now); ways.forEach((b, i) => b.setAttribute('aria-pressed', String(WAYS[i][0] === now.axis))); }
  // the half that is nearer to the eye goes, so the cut can be seen from where the user is
  function start(axis) { const { from, to, at, eye } = view.sliceRange(axis); Object.assign(slide, { min: from, max: to }); slide.value = at; cut({ axis, at, side: eye > at ? -1 : 1 }); }
  // on a phone the car stands above the panel, so the 3D view has to know how high it is
  const fit = new ResizeObserver(() => place.style.setProperty('--opens', panel.offsetHeight + 'px'));
  function stop() { const inside = panel.contains(document.activeElement); fit.disconnect(); panel.remove(); view.slice(null); onClose(inside); }
  place.append(panel); fit.observe(panel, { box: 'border-box' }); start('x'); ways[0].focus({ preventScroll: true }); return { stop };
}
