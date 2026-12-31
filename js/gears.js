// Shifts a manual transmission, one move at a time: clutch pedal, sleeve, synchronizer, clutch pedal. What the car has is in `gearbox` of its data/start.js.
// gears: `sleeve` that locks the gear and which way it goes, `ratio` = turns of the input shaft for one of the output shaft, negative in reverse, `lit`: 3D objects that carry the power, `text`
const near = (a, b, d) => Math.abs(b - a) <= d ? b : a + Math.sign(b - a) * d, PULL = 2.2;

export function shifter({ gears }) {
  const s = { pedal: 0, gear: null, in: 0, out: 0, fast: 0, slow: 0, sleeves: Object.fromEntries(Object.values(gears).map(g => [g.sleeve, 0])), lit: [], text: '' }; let want = null, plan = [], now = null, spent = 0;
  const name = g => gears[g].name, rest = () => { s.lit = s.gear ? gears[s.gear].lit : []; s.text = s.gear ? gears[s.gear].text : 'Neutral: no gear is locked to its shaft. The engine turns the gears, but nothing turns the propeller shaft.'; };
  const sleeveOf = g => gears[g].lit.filter(n => n.includes('sleeve'));
  function select(g) {
    if (g === want) return; want = g; const old = s.gear, moved = Object.keys(s.sleeves).filter(k => s.sleeves[k]); plan = [{ text: 'The clutch pedal goes down. The clutch lets go of its disc, and the engine no longer turns the transmission.', pedal: 1, time: 1.6, lit: ['clutch_disc'] }];
    if (moved.length) plan.push({ text: old ? `The fork pulls the sleeve off ${name(old)}.` : 'The sleeve goes back to the middle.', off: 1, time: 1.4, lit: old ? sleeveOf(old) : [] });
    if (g && s.slow * gears[g].ratio < -.01) plan.push({ text: 'The car has to stand still first, because the propeller shaft is about to turn the other way.', stop: 1, time: .5, lit: [] });
    if (g) plan.push({ text: `The fork moves the sleeve toward ${name(g)}. The synchronizer ring rubs against the gear until both turn at the same speed.`, go: .42, time: 2.2, lit: [...sleeveOf(g), gears[g].ring] }, { text: `The sleeve slides over the teeth of ${name(g)} and locks it to the shaft.`, go: 1, time: 1.6, lit: [...sleeveOf(g), gears[g].ring] });
    plan.push({ text: 'The clutch pedal comes up. The clutch grips its disc again.', pedal: 0, time: 1.5, lit: ['clutch_disc'] }); now = null;
  }
  // `engine`: how fast the crankshaft turns, in radians a second
  function tick(dt, engine) {
    if (!now && plan.length) { now = plan.shift(); spent = 0; s.lit = now.lit; s.text = now.text; if (now.off) s.gear = null; }
    if (now) {
      const g = want && gears[want], k = g?.sleeve; let done = true; spent += dt; if (now.pedal !== undefined) { s.pedal = near(s.pedal, now.pedal, dt * 1.3); done = s.pedal === now.pedal; }
      if (now.off) for (const n in s.sleeves) { s.sleeves[n] = near(s.sleeves[n], 0, dt * 1.2); done &&= !s.sleeves[n]; }
      if (now.stop) { s.slow = near(s.slow, 0, dt * PULL); done = !s.slow; }
      if (now.go) { s.sleeves[k] = near(s.sleeves[k], g.to * now.go, dt * 1.2); const match = s.slow * g.ratio; s.fast = near(s.fast, match, dt * PULL * 1.5); done = s.sleeves[k] === g.to * now.go && (now.go < 1 || s.fast === match); if (done && now.go === 1) s.gear = want; }
      if (done && spent >= now.time) { now = null; if (!plan.length) rest(); }
    }
    const grip = Math.max(0, 1 - 1.6 * s.pedal), r = s.gear && gears[s.gear].ratio;
    if (r) { s.slow = near(s.slow, engine / r, dt * PULL * grip); s.fast = s.slow * r; } else { s.fast = near(s.fast, engine * Math.min(1, grip * 9), dt * PULL * (grip || .15)); s.slow = near(s.slow, 0, dt * .25); }
    s.in += s.fast * dt; s.out += s.slow * dt;
  }
  rest(); return { state: s, select, tick, chosen: () => want, busy: () => !!now || plan.length > 0 };
}
