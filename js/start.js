// What happens from the key to the running engine, step by step. The steps, the parts at work and what turns are in the car's data/start.js.
// The rest of the car goes see-through, lights run along the modeled wires, pipes and hoses (flow.js), and what turns goes far slower than on a real car
import { rig, marks } from './drive.js';
import { strokes } from './strokes.js';
import { shifter } from './gears.js';
import { fits, points, lights as along, step as pass } from './flow.js';

const RAD = Math.PI / 180, still = matchMedia('(prefers-reduced-motion: reduce)').matches, near = (a, b, d) => Math.abs(b - a) <= d ? b : a + Math.sign(b - a) * d;
const nodesOf = s => [...new Set([...s.parts || [], ...(s.flows || []).flatMap(f => f.path)].filter(n => typeof n === 'string'))];

export function starter(D, view) {
  const pose = rig({ pivot: { low: [0, 0, 0], high: [0, 1, 0] }, axis: [0, 0, 0], base: 1, track: 1, turns: 1, bar: 0, ...D }, view.hasNode), belts = D.belts.map(b => ({ b, m: marks(D, b, view) }));
  const none = () => Object.fromEntries(Object.keys(D.reach).map(k => [k, 0])), s = { crank: 0, speed: 0, set: none(), on: none(), run: 0, in: 0, out: 0, time: 0, lit: {} }, box = D.gearbox && shifter(D.gearbox); let lit = '', step = null, fire = null, tell = null, held = false, lights = [], asked = 0, last = 0;
  const here = n => fits(view, n), wait = () => step.from && !still && s.time < .9;
  function light(f) { const m = along(f.path, n => points(view, n), D.kinds[f.kind][1], D.kinds[f.kind][2]); m.userData.beat = f.beat; return m; }
  const clear = () => { for (const m of lights) { view.scene.remove(m); m.geometry.dispose(); m.material.dispose(); } lights = []; if (fire) { view.scene.remove(fire.all); fire.drop(); fire = null; } tell = null; held = false; lit = ''; view.tint([]); };
  function paint() {
    const canvas = document.getElementById('gl'), size = canvas.height / Math.tan(view.camera.fov * RAD / 2) / 2; for (const m of lights) pass(m, m.userData.beat ? s.crank / 2 / Math.PI * m.userData.beat * 5 : s.run, size, step.from && !still ? (s.time - 1.6) * 6 : 1e6);
    for (const { b, m } of belts) { m.visible = view.onShow(b.node); if (m.visible) m.run(s.crank); }
    if (fire) { const now = fire.run(s.crank, size); tell?.(now, ((s.crank / RAD) % 720 + 720) % 720); }
    const both = v => ({ 1: v, [-1]: v }), shown = { crank: s.crank, shaft: 0, fore: 0, front: both(0), rear: both(0) }; for (const k in s.set) { shown[k] = both(s.set[k] * D.reach[k] * RAD); shown[k + '.on'] = both(-s.on[k]); } shown.in = both(-s.in); shown.out = both(-s.out); shown.set = { ...s.set, ...box?.state.sleeves };
    if (step.gears) { const b = box.state, is = b.lit.join() + b.text; if (is !== lit) { lit = is; view.tint(b.lit); } tell?.(b, box.chosen(), box.held()); }
    view.drive(pose({ shown, steer: 0, travel: { front: both(0), rear: both(0) }, rpm: 0, gas: 0, brake: 0, v: 0, angle: () => 0 }), Object.entries(D.lamps || {}).flatMap(([k, l]) => l.nodes.map(n => [n, l.materials, l.color, shines(k) ? 1.6 : 0])));
  }
  // warning lights: { name: seconds it stays on, 0 for as long as the step lasts }
  const signs = () => (wait() ? step.from.lamps : step.lamps) || {}, shines = k => k in signs() && (!signs()[k] || (s.lit[k] || 0) < signs()[k]);
  function frame(now) {
    const dt = last ? Math.min(.05, (now - last) / 1000) : 0; last = now; tick(dt); paint(); asked = requestAnimationFrame(frame);
  }
  function tick(dt) {
    if (step.every && !still && s.time > step.every) { s.time = 0; s.lit = {}; } // back to `from`, and once more
    s.speed = still ? 0 : held ? 0 : near(s.speed, step.crank || 0, dt * .4); const turn = s.speed * (fire ? fire.pace(s.crank) : 1) * 2 * Math.PI * dt; s.crank += turn; s.run += still ? 0 : dt * 6; s.time += dt; for (const k in D.lamps) s.lit[k] = k in signs() ? (s.lit[k] || 0) + (wait() ? 0 : dt) : 0;
    if (step.gears) { box.tick(dt, s.speed * 2 * Math.PI); s.in = box.state.in; s.out = box.state.out; for (const k in s.set) s.set[k] = box.state[k] ?? box.state.sleeves[k] ?? step.set?.[k] ?? 0; return; }
    // the clutch disc turns the input shaft, and slips while the pedal is down
    s.in += turn * (1 - (s.set.pedal || 0)); const sways = Math.min(1, Math.max(0, .5 - .9 * Math.cos(s.time * 1.1)));
    for (const k in s.set) { s.set[k] = near(s.set[k], step.sway === k ? sways : (wait() ? step.from.set[k] : null) ?? step.set?.[k] ?? 0, still ? 1 : dt * (D.pace?.[k] || 1.4)); if (step.set?.[k]) s.on[k] = s.crank; } // on: gears stay in mesh
  }
  return {
    show(i) {
      step = D.steps[i]; clear(); view.stage(nodesOf(step).filter(here), step.around?.filter(here), step); if (step.from) { Object.assign(s.set, step.from.set); s.lit = {}; } view.scene.add(...belts.map(b => b.m)); lights = (step.flows || []).map(light); if (lights.length) view.scene.add(...lights);
      if (step.strokes) { fire = strokes(D, step.strokes, { air: D.kinds.air[1], fuel: D.kinds.fuel[1] }, step.cold); view.scene.add(fire.all); s.crank = fire.begin(); }
      if (step.gears) { box.state.in = s.in; box.state.out = s.out; } s.time = 0;
      last = 0; cancelAnimationFrame(asked); tick(0); paint(); asked = requestAnimationFrame(frame);
    },
    needs: i => [...nodesOf(D.steps[i]), ...D.steps[i].around || []],
    // the four strokes: `f` gets what each cylinder does and the degrees of the crankshaft, from 0 to 720. turn(degrees) stops there, turn() lets it run
    watch(f) { tell = f; }, turn(to) { held = to !== undefined; if (held) s.crank = to * RAD; },
    // the transmission: shift(gear), or shift(null) for neutral. hold(0 to 1) stops the gear change there, hold() lets it go on. `f` of watch gets what it does, the gear that was picked and whether it is held
    shift(g) { box.select(g); }, hold(at) { box.hold(at); },
    stop() { if (!step) return; step = null; cancelAnimationFrame(asked); clear(); view.scene.remove(...belts.map(b => b.m)); for (const { m } of belts) m.rest(); view.drive({}, []); },
    state: s, tick(dt) { tick(dt); paint(); }, ways: () => lights.map(m => m.geometry.attributes.position.count),
  };
}
