// Shifts a manual transmission, from the clutch pedal to the locked gear, as a row of stages that a slider can stop, turn back and play again. What the car has is in `gearbox` of its data/start.js.
// gears: `sleeve` that locks the gear and which way it goes, `ratio` = turns of the input shaft for one of the output shaft, negative in reverse, `lit`: 3D objects that carry the power, `text`.
// `gate`: how far the lever goes sideways first, 0 is where its spring holds it, `along`: what else moves with the sleeve, and how far, `hand`: 3D objects from the lever to the sleeve, `fork`: what the lever picks. `clutch`: 3D objects of the clutch
const clamp = v => Math.min(1, Math.max(0, v)), mix = (a, b, u) => a + (b - a) * u, ease = u => u * u * (3 - 2 * u);
// how far the sleeve is: one push. It slows down while the synchronizer works, from about RING, and then goes over the teeth of the gear
const RING = .45, push = [u => .25 * (1 - (1 - u) ** 2) + .2 * u, u => RING + .13 * u + (1 - RING - .13) * ease(u)];

export function shifter({ gears, clutch }) {
  const names = [...new Set(Object.values(gears).flatMap(g => [g.sleeve, ...Object.keys(g.along || {})]))], none = Object.fromEntries(names.map(k => [k, 0]));
  // slow, fast: the output and the input shaft, in turns for one turn of the engine
  const s = { pedal: 0, gate: 0, slow: 0, fast: 0, sleeves: { ...none }, gear: null, in: 0, out: 0, lit: [], text: 'Neutral: no gear is locked to its shaft. The engine turns the gears, but nothing turns the propeller shaft.', stages: [], stage: -1, at: 0 };
  let want = null, plan = [], total = 0, time = 0, held = false; const neutral = s.text;
  const sleeve = g => gears[g].lit.filter(n => n.includes('sleeve')), hand = g => gears[g].hand || [];
  function select(g) {
    if (g === want) { if (plan.length) { time = 0; held = false; } return; }
    const old = s.gear, G = g && gears[g]; let pose = { pedal: s.pedal, gate: s.gate, slow: s.slow, fast: s.fast, sleeves: { ...s.sleeves } }, gear = old; want = g; plan = []; held = false; time = 0;
    const add = (name, time, text, lit, to, how) => { const from = pose; pose = { ...pose, ...to }; plan.push({ name, time, text, lit, from, to: pose, how, gear }); };
    if (s.pedal < 1) add('Clutch down', 1.5, 'The clutch lets go of its disc. The engine no longer turns the transmission.', clutch, { pedal: 1 });
    // the lever doesn't stop in the middle when it goes straight on
    if (names.some(k => pose.sleeves[k])) { const { sleeves } = pose, on = g && (G.gate ?? 0) === pose.gate; gear = null; add(old ? `Out of ${gears[old].name}` : 'Sleeve back to the middle', 1.2, `The lever goes to the middle, and the fork pulls the sleeve off ${old ? gears[old].name : 'the gear'}.`, old ? [...sleeve(old), ...hand(old)] : [], { sleeves: none }, on ? { sleeves: u => Object.fromEntries(names.map(k => [k, sleeves[k] * (1 - u * u * (2 - u))])) } : {}); }
    if (g && pose.slow * G.ratio < -.01) add('Car stops', 1, 'The propeller shaft is about to turn the other way, so the car has to stand still first.', [], { slow: 0 });
    const gate = g ? G.gate ?? 0 : 0; if (gate !== pose.gate) add(g ? 'Lever sideways' : 'Lever to the middle', 1.2, g ? `The lever turns the upper rod. Its finger swings to ${G.fork}. The other forks stay locked.` : 'A spring brings the lever back to the middle.', g ? hand(g) : [], { gate });
    if (g) {
      const to = p => Object.fromEntries(names.map(k => [k, (k === G.sleeve ? G.to : G.along?.[k] || 0) * p])), lit = [...sleeve(g), ...hand(g), G.ring], way = G.along?.fore > 0 ? 'back' : 'forward';
      add('Synchronizer', 1.8, `The lever goes ${way}. The synchronizer ring rubs on ${G.name} until both turn at the same speed: that is the light resistance in the lever.`, lit, { sleeves: to(RING), fast: pose.slow * G.ratio }, { sleeves: u => to(push[0](u)), fast: u => ease(clamp((u - .3) / .7)) });
      gear = g; add('Gear locked', 1.2, `The same push goes on. The sleeve slides over the teeth of ${G.name} and locks it to the shaft.`, lit, { sleeves: to(1) }, { sleeves: u => to(push[1](u)) });
    }
    if (g) add('Clutch up', 1.8, 'The clutch grips its disc again, and the engine drives the wheels.', clutch, { pedal: 0, fast: 1, slow: 1 / G.ratio }, { fast: u => ease(clamp((u - .35) / .65)) });
    else add('Clutch up', 1.5, 'The clutch grips its disc again. No gear is locked, so the propeller shaft gets no power.', clutch, { pedal: 0, fast: 1 }, { fast: u => ease(clamp((u - .35) / .65)) });
    total = plan.reduce((sum, p) => sum + p.time, 0); s.stages = plan.map(p => p.name); place();
  }
  function place() {
    let i = 0, t = time; while (i < plan.length - 1 && t >= plan[i].time) t -= plan[i++].time; const { from, to, how = {}, ...p } = plan[i], u = clamp(t / p.time), done = time >= total, k = ease(u);
    s.pedal = mix(from.pedal, to.pedal, k); s.gate = mix(from.gate, to.gate, k); s.fast = mix(from.fast, to.fast, how.fast ? how.fast(u) : k); s.slow = from.slow === to.slow ? to.slow : s.pedal < 1 && p.gear ? s.fast / gears[p.gear].ratio : mix(from.slow, to.slow, k);
    s.sleeves = how.sleeves ? how.sleeves(u) : Object.fromEntries(names.map(n => [n, mix(from.sleeves[n], to.sleeves[n], k)]));
    s.gear = p.gear; s.stage = done ? -1 : i; s.at = time / total; s.lit = done ? want ? gears[want].lit : [] : p.lit; s.text = done ? want ? gears[want].text : neutral : p.text;
  }
  // `engine`: how fast the crankshaft turns, in radians a second. The shafts go on turning while the slider holds a stage
  function tick(dt, engine) {
    if (!plan.length) s.fast = mix(s.fast, 1, clamp(dt * 3)); else if (time < total || held) { if (!held) time = Math.min(total, time + dt); place(); } else if (!want) s.slow = Math.max(0, Math.abs(s.slow) - dt * .15) * Math.sign(s.slow);
    s.in += s.fast * engine * dt; s.out += s.slow * engine * dt;
  }
  // from 0 to 1, or nothing to let it go on. At its end it plays again
  function hold(at) { if (!plan.length) return; held = at !== undefined; if (held) time = clamp(at) * total; else if (time >= total) time = 0; place(); }
  return { state: s, select, tick, hold, chosen: () => want, held: () => held };
}
