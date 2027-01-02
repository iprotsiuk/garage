// Doors, windows, the tailgate: what a hand opens on the car. A car that has them lists them as `opens` in data/groups.js, each as
// { id, name, sides, nodes, pose: { pivot, axis, deg, move }, on, also, cables, pane, faces, time }. Everything is written for the car's left; `sides` adds the same on the right.
// `on`: the one it sits on and moves along with, as a window does with its door. `also`: [{ nodes, pose }] that move with it in their own way.
// `cables`: [{ nodes, from, to, fold, slide }] two halves with a joint at `fold`, from the car to a point that moves along. `slide`: a gas strut, whose halves stay in line and slide into each other. `pane`: a window, so it may stay open while driving
import { THREE } from './scene.js';
import { sideName } from './car.js';

const V = a => new THREE.Vector3(...a), MIRROR = new THREE.Matrix4().makeScale(-1, 1, 1), DOWN = new THREE.Vector3(0, -1, 0);
const ease = t => t * t * (3 - 2 * t);
function moved(p, k, s) {
  const at = V(p.pivot || [0, 0, 0]), m = new THREE.Matrix4().makeTranslation(at.clone().addScaledVector(V(p.move || [0, 0, 0]), k)).multiply(new THREE.Matrix4().makeRotationAxis(V(p.axis || [0, 1, 0]).normalize(), (p.deg || 0) * k * Math.PI / 180)).multiply(new THREE.Matrix4().makeTranslation(at.negate()));
  return s < 0 ? m.premultiply(MIRROR).multiply(MIRROR) : m;
}
// where the joint of a cable hangs between its two ends. `half`: the length of each half
function joint(a, b, half) {
  const d = b.clone().sub(a), out = DOWN.clone().addScaledVector(d, -DOWN.dot(d) / d.lengthSq()).normalize();
  return a.clone().lerp(b, .5).addScaledVector(out, Math.sqrt(Math.max(0, half * half - d.lengthSq() / 4)));
}
const turned = (from, a, to, b) => new THREE.Matrix4().makeTranslation(to).multiply(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(a.clone().sub(from).normalize(), b.clone().sub(to).normalize()))).multiply(new THREE.Matrix4().makeTranslation(from.clone().negate()));

export function openings(list = []) {
  const each = list.flatMap(o => (o.sides ? [1, -1] : [1]).map(s => ({ ...o, key: s < 0 ? o.id + '_r' : o.id, s, k: 0, to: 0 }))), by = Object.fromEntries(each.map(e => [e.key, e])), has = {}, ropes = [];
  const name = (n, s) => s < 0 ? n + '_r' : n;
  for (const e of each) {
    e.base = e.on ? by[name(e.on, e.s)] : null; e.own = [];
    for (const { nodes, pose } of [e, ...e.also || []]) for (const n of nodes) { has[name(n, e.s)] = { e, pose }; e.own.push(name(n, e.s)); }
    for (const c of e.cables || []) for (const s of [1, -1]) ropes.push({ by: e.own[0], ends: c.nodes.map(n => name(n, s)), from: V(c.from), to: V(c.to), fold: V(c.fold), slide: c.slide, s });
  }
  for (const e of each) e.moves = [...e.own, ...each.filter(o => o.base === e).flatMap(o => o.own), ...ropes.filter(r => r.by === e.own[0]).flatMap(r => r.ends)];
  return {
    each, by, has,
    tied: n => { const r = ropes.find(r => r.ends.includes(n)); return r && has[r.by].e; }, // the one a cable hangs on
    // the way an object stands off its closed place, or null while it is closed
    place(n) { const h = has[n]; if (!h || !h.e.k && !h.e.base?.k) return null; const m = moved(h.pose, ease(h.e.k), h.e.s); return h.e.base?.k ? m.premultiply(moved(h.e.base.pose, ease(h.e.base.k), h.e.s)) : m; },
    // one step of `d` seconds. Returns those that moved
    step(d) { const out = each.filter(e => e.k !== e.to); for (const e of out) { const by = d / (e.time || 1); e.k = Math.abs(e.to - e.k) <= by ? e.to : e.k + Math.sign(e.to - e.k) * by; } return out; },
    // both halves of every cable, where `off(node)` tells how what it holds has moved, or null: [node, matrix or null]
    cables(off) {
      return ropes.flatMap(({ by, ends, from, to, fold, slide, s }) => {
        const m = off(by); if (!m) return ends.map(n => [n, null]); const side = s < 0 ? MIRROR : new THREE.Matrix4(), end = to.clone().applyMatrix4(side).applyMatrix4(m).applyMatrix4(side), knee = slide ? from.clone().lerp(end, .5) : joint(from, end, from.distanceTo(fold));
        return [turned(from, fold, from, knee), turned(to, fold, end, knee)].map((q, i) => [ends[i], s < 0 ? q.premultiply(MIRROR).multiply(MIRROR) : q]);
      });
    },
  };
}

const el = (tag, set, ...kids) => { const e = Object.assign(document.createElement(tag), set); e.append(...kids); return e; };
// the panel with a button for each of them. Returns { stop, paint }
// `onChange`: something was opened or closed, `onClose`: gets true if the keyboard was in the panel
export function doorPanel(view, place, { onChange, onClose }) {
  const list = view.openings(), title = s => { const t = sideName(s); return t[0].toUpperCase() + t.slice(1); }, both = list.filter(o => o.sides), rows = both.filter(o => o.s > 0), single = list.filter(o => !o.sides);
  const button = o => { const state = el('small', {}), b = el('button', { type: 'button', onclick: () => { view.swing(o.key, !view.isOpen(o.key)); view.showSide(o.key); onChange(); } }, el('span', { textContent: o.name }), state); if (o.sides) b.setAttribute('aria-label', `${o.name}, ${sideName(o.s > 0 ? 'driver' : 'passenger')}`); b.paint = () => { const on = view.isOpen(o.key); b.setAttribute('aria-pressed', String(on)); state.textContent = on ? 'Open' : 'Closed'; }; return b; };
  const buttons = list.map(o => [o.key, button(o)]), at = Object.fromEntries(buttons);
  const all = el('button', { type: 'button', textContent: 'Open all', onclick: () => { view.swingAll(true); onChange(); } }), none = el('button', { type: 'button', textContent: 'Close all', onclick: () => { view.swingAll(false); onChange(); } }), close = el('button', { type: 'button', className: 'shut', textContent: 'Close', ariaLabel: 'Close this panel', onclick: () => stop() });
  const panel = el('section', { id: 'opens', ariaLabel: 'Doors and windows' }, el('div', { className: 'dash' }, el('b', { textContent: 'Doors and windows' }), close),
    el('div', { className: 'pairs' }, ...rows.length ? [el('span', { textContent: title('driver') }), el('span', { textContent: title('passenger') })] : [], ...rows.flatMap(o => [at[o.key], at[o.id + '_r']]), ...single.map(o => at[o.key])), el('div', { className: 'pick' }, all, none));
  function paint() { for (const [, b] of buttons) b.paint(); all.disabled = list.every(o => view.isOpen(o.key)); none.disabled = !list.some(o => view.isOpen(o.key)); }
  // on a phone the car stands above the panel, so the 3D view has to know how high it is
  const fit = new ResizeObserver(() => place.style.setProperty('--opens', panel.offsetHeight + 'px'));
  function stop() { const inside = panel.contains(document.activeElement); fit.disconnect(); panel.remove(); onClose(inside); }
  paint(); place.append(panel); fit.observe(panel, { box: 'border-box' }); buttons[0][1].focus({ preventScroll: true }); return { stop, paint };
}
