// The car on a test track, driven by what its tires can do: gas, brake, steering, gears and lights move the 3D parts. The body stays where it is: the ground, the wheels and the camera move against it.
// What moves how is in the car's data/drive.js. The road, the wheels, the shafts and the engine turn as fast as the speed and the gear make them
import { THREE } from './scene.js';

const V = a => new THREE.Vector3(...a), RAD = Math.PI / 180, X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const move = v => new THREE.Matrix4().makeTranslation(v.x, v.y, v.z), spin = (axis, a) => new THREE.Matrix4().makeRotationAxis(axis, a), about = (p, axis, a) => move(p).multiply(spin(axis, a)).multiply(move(p.clone().negate()));
const mirror = v => new THREE.Vector3(-v.x, v.y, v.z), near = (a, b, d) => Math.abs(b - a) <= d ? b : a + Math.sign(b - a) * d;
// the segment a-b laid onto c-d: moved, turned and stretched along itself
function lay(a, b, c, d) {
  const u = b.clone().sub(a), w = d.clone().sub(c), L = u.length(), q = new THREE.Quaternion().setFromUnitVectors(u.clone().normalize(), w.clone().normalize()), r = new THREE.Quaternion().setFromUnitVectors(X, u.normalize()), R = new THREE.Matrix4().makeRotationFromQuaternion(r);
  const m = move(c).multiply(new THREE.Matrix4().makeRotationFromQuaternion(q)).multiply(R).multiply(new THREE.Matrix4().makeScale(w.length() / L, 1, 1)).multiply(R.clone().invert()).multiply(move(a.clone().negate())); m.bent = true; return m; // `bent`: a stretch at an angle, which the viewer can’t split into a turn and a size
}

// ---- the road, in model units: the lot is a little uneven, and there can be speed bumps across it
const EVERY = 480, HALF = 5, HIGH = .8, WRAP = 2880; // from bump to bump, half a bump's length, its height, and where the pattern of the ground starts again
const bump = z => { const d = Math.abs(((z % EVERY) + EVERY) % EVERY - EVERY / 2); return d < HALF ? HIGH * (.5 + .5 * Math.cos(Math.PI * d / HALF)) : 0; };
const ROUND = 2 * Math.PI / WRAP, uneven = (x, z) => .035 * (Math.sin((63 * z + 96 * x) * ROUND) + .6 * Math.sin((148 * z + 60 * x) * ROUND + 1.7));

// ---- how the car drives, in meters, seconds, newtons and radians: a body on four springs, four wheels that hop on their tires, and tires that push only as far as they slip.
// Left is plus: for steering, for the turn of the car and for its sliding. `u` is the speed ahead, `w` the speed to the left, `yaw` how fast it turns
const STEP = 1 / 600, G = 9.81, mix = (a, b, k) => a + (b - a) * k, hold = (v, a, b) => Math.min(b, Math.max(a, v)), curve = (points, x) => { let i = 1; while (i < points.length - 1 && points[i][0] < x) i++; const [a, b] = points[i - 1], [c, d] = points[i]; return mix(b, d, hold((x - a) / (c - a), 0, 1)); };
export function engine(D) {
  const C = D.chassis, T = D.tires, P = D.power, a = D.base * (1 - C.front), b = D.base * C.front, half = D.track / 2, R = D.radius, springs = C.mass - 2 * C.wheels.front - 2 * C.wheels.rear;
  // the wheels: where they are from the middle of the weight, what they carry at rest, and their spring and damper
  const wheels = [['front', 1], ['front', -1], ['rear', 1], ['rear', -1]].map(([end, side]) => {
    const front = end === 'front', load = C.mass * G * (front ? C.front : 1 - C.front) / 2, own = C.wheels[end], held = load / G - own, f = 2 * Math.PI * C.swing[end];
    return { end, side, front, x: side * half, z: front ? a : -b, load, own, k: held * f * f, c: 2 * C.damping * held * f, bar: C.bar[end], center: C.center[end], y: 0, vy: 0, on: load, turned: 0, went: 0, was: 0, rolls: 0 };
  });
  const s = { gas: 0, brake: 0, steer: 0, gear: 'D', waits: '', step: 1, mean: 0, foot: 0, slows: 0, v: 0, u: 0, w: 0, yaw: 0, rpm: D.idle, x: 0, z: 0, heading: 0, since: 9, bumps: 0, saves: 0, side: 0, crank: 0, shaft: 0, fore: 0, body: { y: 0, pitch: 0, roll: 0 }, travel: { front: { 1: 0, [-1]: 0 }, rear: { 1: 0, [-1]: 0 } }, shown: { front: { 1: 0, [-1]: 0 }, rear: { 1: 0, [-1]: 0 }, shaft: 0, fore: 0, crank: 0 }, wheels }, body = { y: 0, pitch: 0, roll: 0, vy: 0, vp: 0, vr: 0 }; let part = 0;
  s.angle = () => s.steer * D.lock * RAD;
  const ratio = () => s.gear === 'R' ? D.reverse : D.gears[s.step - 1], turbine = (k = ratio()) => Math.abs(s.u) / R * 30 / Math.PI * D.axle * k;
  s.fits = () => { let k = 1; while (k < D.gears.length && turbine(D.gears[k - 1]) > 1900) k++; return k; }; // the gear for this speed
  // the lever. Park goes in only when the car all but stands, Reverse and Drive only when it doesn't roll the other way. Until then it is in Neutral, and `waits` is the one that comes next
  const SLOW = .54, ready = g => g === 'N' || (g === 'P' ? Math.abs(s.u) : g === 'R' ? s.u : -s.u) < SLOW, into = g => { s.gear = g; s.waits = ''; s.step = s.fits(); s.since = 0; }; // 1.2 mph, in m/s
  s.ask = g => { if (g === s.gear) s.waits = ''; else if (ready(g)) into(g); else if (g !== s.waits) { into('N'); s.waits = g; } };
  // the gearbox in Drive. It goes up by how much gas there was in the last seconds, so that a foot that comes off for a moment doesn't send it up several gears and back, and down only when the foot stays on it or the car gets slow, past several gears if it has to
  function shift(dt) {
    s.mean += (s.gas - s.mean) * Math.min(1, dt / (s.gas > s.mean ? .6 : 4)); s.foot += (s.gas - s.foot) * Math.min(1, dt / .25); const r = turbine(), brakes = s.brake > .05, gas = Math.max(s.gas, s.mean), at = k => turbine(D.gears[k - 1]); let k = s.step;
    if (k < D.gears.length && !brakes && (s.gas > .05 || at(k + 1) > 1750) && r > 1700 + gas * 3900 && s.since > (r > D.most * .9 ? .5 : 1.2)) k++;
    else if (s.since > (brakes ? P.shift : .5)) {
      const soon = brakes ? Math.max(0, 1 - s.slows * .35 / Math.max(.5, Math.abs(s.u))) : 1; // braking, it looks ahead by the time that a shift takes
      if (r * soon < 1050 + s.foot * 1300) while (k > 1 && at(k) * soon < 1250 + s.foot * 1600 && at(k - 1) < (brakes ? 2200 : 1500) + s.foot * 3300) k--;
    }
    if (k !== s.step) { s.step = k; s.since = 0; }
  }
  // the push of a tire, from 0 to 1, for how far it slips: 1 is where it grips best, beyond that it slides and gives a little less (Pacejka's formula)
  const grips = slip => Math.sin(T.shape * Math.atan(Math.tan(Math.PI / 2 / T.shape) * slip));

  function tick(dt, want) {
    const drives = s.gear === 'D' || s.gear === 'R', dir = s.gear === 'R' ? -1 : 1, k = ratio(), all = k * D.axle, c = Math.cos(s.heading), n = Math.sin(s.heading), steer = s.angle(), r0 = D.base / Math.tan(Math.abs(steer) < 1e-4 ? 1e-4 : steer);
    // the engine. Its converter slips below its stall speed, and multiplies the torque while it does. At idle it still passes on a little, by the square of the engine's speed: the car creeps
    const turns = turbine(), stall = mix(D.idle, P.stall, s.gas), free = !drives, to = free ? D.idle + s.gas * (D.most - D.idle) * .85 : Math.max(turns, stall), slips = free ? 0 : hold(turns / to, 0, 1), more = 1 + (P.boost - 1) * Math.max(0, 1 - slips / .88);
    s.rpm = near(s.rpm, Math.min(D.most, to), (s.since < P.shift ? 9000 : free ? 5000 : 14000) * dt);
    const cut = s.gear === 'D' ? s.u > D.top : s.gear === 'R' ? s.u < -D.back : s.rpm > D.most - 30, creep = free ? 0 : curve(P.torque, P.stall) * (D.idle / P.stall) ** 2 * Math.min(1, (1 - slips) / .15), pull = cut ? 0 : Math.max(creep, s.gas * curve(P.torque, s.rpm)) * more * (s.since < P.shift ? .45 : 1), drag = (1 - s.gas) * (turns > D.idle * 1.3 ? P.drag * (s.rpm / 3000) : 0);
    const push = free ? 0 : dir * pull * all * P.keeps / R / 2, slow = free ? 0 : drag * all / R / 2, heavy = C.mass + 60 + (free ? 0 : P.inertia * all * all / R / R);
    // stability control: when the car turns faster than its front wheels ask for, or its tail slides, it brakes the outer front wheel and takes gas away
    const fast = Math.abs(s.u), asks = hold(s.u * Math.tan(steer) / (D.base + C.heavyNose * s.u * s.u), -T.grip * .85 * G / Math.max(1, fast), T.grip * .85 * G / Math.max(1, fast)), tail = Math.atan2(s.w - s.yaw * b, Math.max(3, fast)), wild = fast < 4 || s.gear === 'R' ? 0 : hold((s.yaw - asks) * 5 - tail * 7 - Math.sign(s.yaw || 1) * .5, -1, 1), keeps = Math.sign(wild) === Math.sign(s.yaw) ? Math.abs(wild) : 0; s.saves = near(s.saves, keeps, dt * 8);
    // four-wheel drive on demand: what the rear tires can't take goes to the front ones
    const most = q => Math.max(0, q.on * T.grip * (1 - T.fades * Math.min(3, q.on / q.load - 1))), rears = hold(push * (1 - s.saves), -most(wheels[2]) * .9, most(wheels[2]) * .9), rears2 = hold(push * (1 - s.saves), -most(wheels[3]) * .9, most(wheels[3]) * .9), rest = (push * 2 * (1 - s.saves) - rears - rears2) / 2;
    // each wheel: how fast the road passes under it, along it and across it, and what the tire makes of that
    let X = 0, Z = 0, spin = 0, stops = C.mass * G * T.roll + T.air * s.u * s.u, side = { front: 0, rear: 0 };
    for (const q of wheels) {
      q.angle = q.front ? Math.atan(D.base / (r0 - q.x)) : 0; const ahead = s.u - s.yaw * q.x, across = s.w + s.yaw * q.z, cs = Math.cos(q.angle), sn = Math.sin(q.angle), along = ahead * cs + across * sn, over = across * cs - ahead * sn;
      const top = most(q), slip = Math.atan2(over, Math.max(.6, Math.abs(along))) / (T.peak * RAD * (q.front ? 1 : T.rear)), brake = Math.min(s.gear === 'P' ? 1e5 : s.brake * C.brakes * q.on + (q.front && q.x * s.yaw < 0 ? s.saves * top * .8 : 0), top * .97) + (q.front ? 0 : slow); // antilock brakes and traction control keep the wheels just short of sliding
      const go = q.front ? hold(rest, -top * .7, top * .7) : q.x > 0 ? rears : rears2, uses = Math.min(.97, (Math.abs(go) + brake) / (top || 1)), f = -grips(slip) * top * T.side * Math.sqrt(1 - uses * uses);
      X += go * cs - f * sn; Z += go * sn + f * cs; side[q.end] += go * sn + f * cs; spin += q.z * (go * sn + f * cs) - q.x * (go * cs - f * sn - brake * hold(along, -1, 1)); stops += brake * Math.abs(cs); q.slip = slip; q.across = f;
      q.rolls = along * (1 + hold((go * Math.sign(along || dir) - brake) / (q.on * 12 + 1), -.1, .1)) / R; q.turned += q.rolls * dt;
    }
    // the car as a whole
    const still = Math.abs(s.u) < .02 && Math.abs(X) < stops, was = s.u; s.side = Z / C.mass; s.u = near(s.u + (X / heavy + (Math.abs(s.u) < 4.5 ? 0 : s.yaw * s.w)) * dt, 0, stops / heavy * dt); s.w += (Z / C.mass - s.yaw * s.u) * dt; s.yaw += spin / C.spin * dt;
    const crawl = 1 - hold((Math.abs(s.u) - 1.5) / 3, 0, 1), rolls = s.u * Math.tan(steer) / D.base; s.yaw = mix(s.yaw, rolls, crawl); s.w = mix(s.w, rolls * b, crawl); if (still) s.u = 0; // at a walking pace, below 4.5 m/s, tires don't slip: the car follows its wheels, and a turn neither pushes nor slows it
    s.heading += s.yaw * dt; const drift = s.w - s.yaw * b; s.x = (s.x + (n * s.u + c * drift) * dt) % (WRAP / 10); s.z = (s.z + (c * s.u - n * drift) * dt) % (WRAP / 10); // the place of the rear axle
    // the springs. The push of the tires at the road tips the body back, forward and to the side. A part of it goes through the arms instead, and never through the springs
    const pushX = (s.u - was) / dt * C.mass, lift = [0, 0, 0]; let tips = pushX * C.high, leans = side.front * (C.high - C.center.front) + side.rear * (C.high - C.center.rear);
    for (const q of wheels) { q.squeeze = q.y - body.y - body.pitch * q.z - body.roll * q.x; q.moves = q.vy - body.vy - body.vp * q.z - body.vr * q.x; }
    for (const q of wheels) {
      const twin = wheels.find(o => o.end === q.end && o !== q), px = s.x * 10 + (q.x * c + (q.z + b) * n) * 10, pz = s.z * 10 + ((q.z + b) * c - q.x * n) * 10, ground = (uneven(px, pz) + s.bumps * bump(pz)) / 10, past = Math.abs(q.squeeze) - C.travel;
      const f = q.k * q.squeeze + q.c * (q.moves > 0 ? .75 : 1.25) * q.moves + q.bar * (q.squeeze - twin.squeeze) + (past > 0 ? Math.sign(q.squeeze) * past * q.k * 8 : 0), arms = side[q.end] * q.center / D.track * q.side; // the second: the damper, softer when the wheel comes up
      const under = Math.abs(ground - q.was) > .05 ? 0 : (ground - q.was) / dt; q.was = ground; q.on = Math.max(0, q.load + T.spring * (ground - q.y) + T.damper * (under - q.vy)); q.vy += (q.on - q.load - f + arms) / q.own * dt; q.y += q.vy * dt; lift[0] += f; lift[1] += f * q.z; lift[2] += f * q.x;
    }
    body.vy += lift[0] / springs * dt; body.vp += (lift[1] + tips) / C.pitch * dt; body.vr += (lift[2] + leans) / C.roll * dt; body.y += body.vy * dt; body.pitch += body.vp * dt; body.roll += body.vr * dt;
  }
  s.next = (dt, want) => {
    s.gas = near(s.gas, want.gas, dt * 6); s.brake = near(s.brake, want.brake, dt * 6); s.bumps = near(s.bumps, want.bumps ? 1 : 0, dt * 2); s.since += dt;
    s.steer = near(s.steer, want.steer, dt / (Math.abs(want.steer) < Math.abs(s.steer) ? .5 : .55 + .025 * Math.abs(s.u))); // hands turn the wheel more slowly at speed, but as far as they like
    if (s.waits && ready(s.waits)) into(s.waits); if (s.gear === 'D') shift(dt); const u0 = s.u;
    const from = wheels.map(q => q.turned), n = Math.max(1, Math.ceil(dt / STEP - 1e-6)), before = s.rpm; for (let i = 0; i < n; i++) tick(dt / n, want);
    s.v = Math.hypot(s.u, s.w) * (s.u < 0 ? -1 : 1); s.slows = (Math.abs(u0) - Math.abs(s.u)) / dt;
    // what turns a long way from picture to picture would seem to stand still or run backwards, like on film. It is shown at any moment of that time instead
    part = (part + .618034) % 1; const seen = (total, by) => total - by * part * Math.min(1, Math.max(0, Math.abs(by) / RAD / 15 - 1)), spins = (s.rpm + before) / 2 * Math.PI / 30 * dt, shaft = i => (wheels[i].turned + wheels[i + 1].turned - from[i] - from[i + 1]) / 2 * D.axle, rear = shaft(2), fore = shaft(0); s.crank += spins; s.shaft += rear; s.fore += fore;
    wheels.forEach((q, i) => { s.shown[q.end][q.side] = seen(q.turned, q.turned - from[i]); s.travel[q.end][q.side] = hold((q.y - body.y - body.pitch * q.z - body.roll * q.x) * 10, -1.3, 1.3); }); s.shown.shaft = seen(s.shaft, rear); s.shown.fore = seen(s.fore, fore); s.shown.crank = seen(s.crank, spins);
    s.body = { y: (body.y + body.pitch * (a - b) / 2) * 10, pitch: body.pitch, roll: body.roll }; // seen from the middle between the axles, in model units
  };
  return s;
}

// ---- where every part stands, seen from the body: { object's name: matrix }
export function rig(D, has) {
  const both = o => [[o.nodes, 1], [o.nodes.map(n => n + '_r'), -1]].map(([list, side]) => [list.filter(has), side]).filter(([list]) => list.length);
  const low = V(D.pivot.low), high = V(D.pivot.high), E = D.engine, seat = E && move(V(E.at)).multiply(spin(X, -E.tilt * RAD)), level = seat?.clone().invert();
  // the inner wheel turns more than the outer one
  const knuckle = (side, a) => { if (Math.abs(a) < 1e-5) return new THREE.Matrix4(); const r = D.base / Math.tan(a), b = Math.atan(D.base / (r - side * D.track / 2)), l = side < 0 ? mirror(low) : low, h = side < 0 ? mirror(high) : high; return about(l, h.clone().sub(l).normalize(), b); };
  const rod = (c, turn) => { const q = c.throw * RAD - turn, up = new THREE.Vector3(Math.cos(c.bank * RAD), Math.sin(c.bank * RAD), 0), pin = new THREE.Vector3(Math.cos(q), Math.sin(q), 0).multiplyScalar(E.stroke / 2), along = pin.dot(up), top = up.clone().multiplyScalar(along + Math.sqrt(E.rod ** 2 - pin.lengthSq() + along ** 2)); pin.z = top.z = c.z; return { pin, top }; };
  return s => {
    const out = {}, put = (list, m) => { for (const n of list) out[n] = m; }, by = { shaft: -s.shown.shaft, fore: -s.shown.fore, crank: -s.shown.crank, cam: -s.shown.crank / 2, fan: -s.shown.crank * 1.3, steering: -s.steer * D.turns * Math.PI, bar: (s.travel.front[1] + s.travel.front[-1]) / 2, gas: s.gas * RAD, brake: s.brake * RAD, rpm: s.rpm * RAD, mph: Math.abs(s.v) * 2.23694 * RAD }, a = s.angle(), { front, rear } = s.travel, up = y => new THREE.Matrix4().makeTranslation(0, y, 0), turned = { 1: up(front[1]).multiply(knuckle(1, a)), [-1]: up(front[-1]).multiply(knuckle(-1, a)) };
    // what a part or one end of it goes along with: a front wheel, the rear axle, the stabilizer bar, or a place on the front arm, from 0 at the frame to 1 at the wheel
    const middle = V(D.axis), axle = up((rear[1] + rear[-1]) / 2).multiply(about(middle, Z, Math.atan((rear[1] - rear[-1]) / D.track / 10))), along = (what, side) => what === 'hub' ? turned[side] : what === 'axle' ? axle : what === 'bar' ? up(by.bar * D.bar) : up(front[side] * (what || 0));
    const turn = (o, side) => (s.shown[o.by]?.[side] ?? by[o.by]) * (o.times || 1);
    for (const o of D.moves) for (const [list, side] of both(o)) {
      const p = o.at && V(o.at), k = o.axis && V(o.axis).normalize(), m = o.by ? about(side < 0 ? mirror(p) : p, side < 0 ? new THREE.Vector3(k.x, -k.y, -k.z) : k, turn(o, side)) : new THREE.Matrix4(), g = s.shown.set?.[o.goes?.with] || 0;
      if (o.and) m.multiply(about(p, V(o.and.axis), turn(o.and, side)));
      // `goes` with a part that `set` of a step moves: so far, and flatter or longer from a plane across the crankshaft
      if (o.goes?.far) m.premultiply(move(V(o.goes.far).multiplyScalar(g)));
      if (o.goes?.to) { m.multiply(move(new THREE.Vector3(0, 0, o.goes.z))).scale(new THREE.Vector3(1, 1, 1 + (o.goes.to - 1) * g)).multiply(move(new THREE.Vector3(0, 0, -o.goes.z))); m.bent = true; }
      const all = along(o.on, side).clone().multiply(m); all.bent = m.bent; put(list, all);
    }
    for (const o of D.links || []) for (const [list, side] of both(o)) {
      const f = side < 0 ? mirror : v => v, p = f(V(o.from)), q = f(V(o.to)), end = q.clone().applyMatrix4(along(o.end ?? 'hub', side)), start = p.clone().applyMatrix4(along(o.start, side));
      if (o.slides) { const d = end.clone().sub(p), L = p.distanceTo(q); start.x = end.x - side * Math.sqrt(L * L - d.y * d.y - d.z * d.z); } // the rack pushes this end in or out
      let m = lay(p, q, start, end); if (o.by) { const k = q.clone().sub(p).normalize(); m = m.multiply(about(p, side < 0 ? k.negate() : k, turn(o, side))); } put(list, m);
      for (const c of o.sleeves || []) { const t = f(V(c.from)), e = f(V(c.to)); put(side < 0 ? c.nodes.map(n => n + '_r').filter(has) : c.nodes.filter(has), lay(t, e, t, e.clone().applyMatrix4(m))); }
    }
    if (E) for (const c of E.cylinders) { const o = rod(c, 0), n = rod(c, s.shown.crank), into = m => seat.clone().multiply(m).multiply(level); put(E.pistons.map(k => k + c.name).filter(has), into(move(n.top.clone().sub(o.top)))); put(E.rods.map(k => k + c.name).filter(has), into(lay(o.pin, o.top, n.pin, n.top))); }
    // the cam lifts each valve by the same curve, once in two turns of the crank
    for (const v of E?.valves || []) {
      const lift = turn => { const q = ((v.peak - turn / RAD) % 720 + 720) % 720, off = Math.min(q, 720 - q); return off < 134 ? v.high * Math.cos(off * .67 * RAD) ** 1.5 : 0; }, was = lift(0), is = lift(s.shown.crank);
      for (const p of v.parts) {
        let m; if (p.slide) m = move(V(p.slide).multiplyScalar(is - was)); else if (p.turn) m = about(V(p.at), Z, p.turn * (is - was));
        else { const [x, y, z] = p.along, k = (p.long - p.squeeze * is) / (p.long - p.squeeze * was) - 1, o = V(p.at); m = new THREE.Matrix4().set(1 + k * x * x, k * x * y, k * x * z, 0, k * x * y, 1 + k * y * y, k * y * z, 0, k * x * z, k * y * z, 1 + k * z * z, 0, 0, 0, 0, 1); m = move(o).multiply(m).multiply(move(o.negate())); }
        m = seat.clone().multiply(m).multiply(level); m.bent = !!p.along; put(p.nodes.filter(has), m);
      }
    }
    return out;
  };
}

// ---- the ground: an empty lot with painted lanes. The headlights shine on it at night
const GROUND = `precision highp float; varying vec2 at; uniform vec2 pos, box; uniform float heading, night, low, high, fog, brake, back, base, fast, bumps;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float grain(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(mod(i, 240.)), hash(mod(i + vec2(1, 0), 240.)), f.x), mix(hash(mod(i + vec2(0, 1), 240.)), hash(mod(i + 1., 240.)), f.x), f.y); }
float line(float d, float w) { float e = fwidth(d); return 1. - smoothstep(w - e, w + e, abs(d)); }
float beam(vec2 p, float reach, float wide) { float z = p.y - box.y; return z < 0. ? 0. : exp(-pow(p.x / (4. + z * wide), 2.)) * smoothstep(0., 14., z) * exp(-z / reach); }
void main() {
  float r = length(at - vec2(0., -base / 2.)), a = 1. - smoothstep(62., 118., r); if (a <= 0.) discard;
  vec2 q = at - vec2(0., -base), w = pos + vec2(q.x * cos(heading) + q.y * sin(heading), q.y * cos(heading) - q.x * sin(heading));
  float g = mix(grain(w * 1.5), .5, fast) * .5 + grain(w / 12.) * .5; vec3 c = vec3(.29, .30, .31) * (.86 + .28 * g) * (.95 + .1 * hash(floor(mod(w, 2880.) / 60.)));
  c *= 1. - .45 * max(line(mod(w.x, 60.) - 30., .14), line(mod(w.y, 60.) - 30., .14)); // slabs of concrete, 6 m wide, show how fast it goes and how it turns
  float lane = line(mod(w.x + 20., 40.) - 20., .55) * step(mod(w.y, 120.), 30.), hump = mod(w.y, 480.) - 240.; c = mix(c, vec3(.86, .87, .84), lane * .85 * (.8 + .2 * g));
  c = mix(c, mix(vec3(.12), vec3(.93, .7, .08), step(.5, fract(w.x / 12.))) * (.8 + .3 * hump / 5.), bumps * (1. - smoothstep(4.6, 5., abs(hump))));
  vec2 d = abs(at - vec2(0., -base / 2. - 2.)) - vec2(box.x - 2., box.y + base / 2. + 1.); float shade = 1. - smoothstep(-5., 4., length(max(d, 0.)) + min(max(d.x, d.y), 0.)); c *= 1. - .55 * shade;
  float l = low * (beam(at - vec2(7., 0.), 34., .34) + beam(at + vec2(7., 0.), 34., .34)) + high * 1.5 * (beam(at - vec2(6., 0.), 70., .22) + beam(at + vec2(6., 0.), 70., .22)) + fog * .7 * (beam(at - vec2(8., 0.), 14., .8) + beam(at + vec2(8., 0.), 14., .8));
  float behind = -(at.y + base + 12.), glow = behind < 0. ? 0. : exp(-behind / 12.) * exp(-pow(at.x / (9. + behind * .5), 2.)) * smoothstep(0., 4., behind);
  vec3 dark = c * (.07 + 2.1 * l * vec3(1., .95, .84) + 1.5 * glow * (brake * vec3(1., .08, .05) + back * vec3(.9, .93, 1.)));
  gl_FragColor = vec4(mix(c, dark, night), a);
}`;
function ground(D) {
  const u = { pos: { value: new THREE.Vector2() }, box: { value: new THREE.Vector2(D.half, D.nose) }, base: { value: D.base * 10 } }; for (const k of ['heading', 'night', 'low', 'high', 'fog', 'brake', 'back', 'fast', 'bumps']) u[k] = { value: 0 };
  const m = new THREE.Mesh(new THREE.PlaneGeometry(240, 240, 160, 160).rotateX(-Math.PI / 2).translate(0, -.02, -D.base * 5), new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, vertexShader: `varying vec2 at; uniform vec2 pos; uniform float heading, bumps, base;
void main() { at = position.xz; float d = abs(mod(pos.y + (at.y + base) * cos(heading) - at.x * sin(heading), ${EVERY}.) - ${EVERY / 2}.); vec3 p = position; if (d < ${HALF}.) p.y += bumps * ${HIGH} * (.5 + .5 * cos(3.14159 * d / ${HALF}.)); gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }`, fragmentShader: GROUND }));
  m.matrixAutoUpdate = false; m.renderOrder = -4; m.frustumCulled = false; return m;
}
// a white mark every so often on a belt, so that it can be seen running. `pulleys`: x, y, radius and 1 for counterclockwise or -1, in order around the belt
export function marks(D, b, view) {
  const line = around(b.pulleys, .06, .12), at = line.at, seat = move(V(D.engine.at)).multiply(spin(X, -D.engine.tilt * RAD)), long = at.at(-1), n = Math.round(long / 1.6), m = new THREE.InstancedMesh(new THREE.BoxGeometry(b.long || .3, .012, b.wide), new THREE.MeshStandardMaterial({ color: 0xd8d8d2, roughness: .8 }), n); m.frustumCulled = false; let cogs = null;
  m.run = crank => {
    if (b.teeth) { const mesh = view.meshesOf(b.node)[0]; if (mesh && cogs?.mesh !== mesh) cogs = toothed(b, mesh, seat); cogs?.run(crank); }
    const went = cogs?.all ? long / cogs.all * b.teeth / 2 / Math.PI : b.turn; for (let k = 0; k < n; k++) { const { p, a } = line.point(k / n * long - crank * went); m.setMatrixAt(k, seat.clone().multiply(move(new THREE.Vector3(...p, b.z))).multiply(spin(Z, a))); } m.instanceMatrix.needsUpdate = true;
  };
  m.rest = () => cogs?.run(0); return m;
}
// the way around the pulleys, `out` outside of them. point: the place and the direction at a length along it
function around(P, out, step) {
  const line = [], turn = 2 * Math.PI, legs = P.map(([x, y, r, s], i) => { const [u, v, q, t] = P[(i + 1) % P.length]; return Math.atan2(v - y, u - x) + Math.asin((s * r - t * q) / Math.hypot(u - x, v - y)); });
  P.forEach(([x, y, r, s], i) => { const from = legs.at(i - 1), sweep = ((legs[i] - from) * s % turn + turn) % turn, n = Math.max(2, Math.ceil(sweep / step)); for (let k = 0; k <= n; k++) { const a = from + s * sweep * k / n; line.push([x + (r * s + out) * Math.sin(a), y - (r * s + out) * Math.cos(a)]); } });
  const at = [0]; line.push(line[0]); for (let i = 1; i < line.length; i++) at.push(at[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1])); const long = at.at(-1);
  return { line, at, point(d) { d = (d % long + long) % long; let i = 1, j = at.length - 1; while (i < j) { const k = i + j >> 1; if (at[k] < d) i = k + 1; else j = k; } const [x, y] = line[i - 1], [u, v] = line[i], t = (d - at[i - 1]) / (at[i] - at[i - 1] || 1); return { p: [x + (u - x) * t, y + (v - y) * t], a: Math.atan2(v - y, u - x) }; } };
}
// a toothed belt. Every tooth looks like the next one, so all points go on by less than one tooth and then start again. `teeth` of the belt: on the sprocket of the crankshaft
function toothed(b, mesh, seat) {
  const way = around(b.pulleys, 0, .02), { line, at } = way, long = at.at(-1), pitch = 2 * Math.PI * b.pulleys[0][2] / b.teeth, { position, normal } = mesh.geometry.attributes, n = position.count, v = new THREE.Vector3(), here = seat.clone().invert().multiply(mesh.matrixWorld), back = here.clone().invert(), turned = new THREE.Matrix3().getNormalMatrix(here), undo = turned.clone().invert();
  const all = Array.from({ length: n }, (_, i) => { // how far along the belt, how far inside of the line, and which way it faces there
    v.fromBufferAttribute(position, i).applyMatrix4(here); let best = Infinity, d = 0, o = 0, a = 0;
    for (let k = 1; k < line.length; k++) { const [x, y] = line[k - 1], ex = line[k][0] - x, ey = line[k][1] - y, l = at[k] - at[k - 1]; if (!l) continue; const t = Math.min(1, Math.max(0, ((v.x - x) * ex + (v.y - y) * ey) / l / l)), q = (v.x - x - ex * t) ** 2 + (v.y - y - ey * t) ** 2; if (q < best) { best = q; d = at[k - 1] + t * l; o = (ex * (v.y - y) - ey * (v.x - x)) / l; a = Math.atan2(ey, ex); } }
    const p = { d, o, a, z: v.z }; p.n = v.fromBufferAttribute(normal, i).applyMatrix3(turned).toArray(); return p;
  });
  // the teeth: the innermost points of one edge, a group for each
  const edge = Math.max(...all.map(p => p.z)) - .1 * b.wide, side = all.filter(p => p.z > edge).sort((p, q) => p.d - q.d), far = (p, q) => { const d = Math.abs(p.d - q.d); return Math.min(d, long - d); }, tips = side.filter(p => { let top = -9; for (const q of side) if (q.o > top && far(p, q) < .9 * pitch) top = q.o; return p.o > top - .12 * pitch; }), cogs = [];
  for (const p of tips) { const c = cogs.at(-1); if (c && p.d - c.to < .5 * pitch) { c.to = p.d; c.o = Math.max(c.o, p.o); } else cogs.push({ d: p.d, to: p.d, o: p.o }); }
  for (const c of cogs) c.d = (c.d + c.to) / 2; const N = cogs.length, place = f => { const k = Math.floor(f), a = cogs[(k % N + N) % N], e = cogs[((k + 1) % N + N) % N], t = f - k, gap = ((e.d - a.d) % long + long) % long; return [a.d + gap * t, a.o + (e.o - a.o) * t]; };
  for (const p of all) { let k = cogs.findIndex(c => c.d > p.d); k = (k < 0 ? N : k) - 1; const a = cogs[(k + N) % N], e = cogs[(k + 1) % N], gap = ((e.d - a.d) % long + long) % long; p.f = k + ((p.d - a.d) % long + long) % long / gap; p.o -= place(p.f)[1]; }
  const put = new THREE.Float32BufferAttribute(n * 3, 3), face = new THREE.Float32BufferAttribute(n * 3, 3); let was = 0;
  return { mesh, all: N, run(crank) {
    const f = crank * b.teeth / 2 / Math.PI, go = Math.ceil(f) - f; if (go === was) return; was = go; if (mesh.geometry.attributes.position !== put) { mesh.geometry.setAttribute('position', put); mesh.geometry.setAttribute('normal', face); }
    all.forEach((p, i) => { const [d, o] = place(p.f + go), w = way.point(d), c = Math.cos(w.a), s = Math.sin(w.a), h = p.o + o, e = Math.cos(w.a - p.a), g = Math.sin(w.a - p.a); v.set(w.p[0] - s * h, w.p[1] + c * h, p.z).applyMatrix4(back); put.setXYZ(i, v.x, v.y, v.z); v.set(p.n[0] * e - p.n[1] * g, p.n[0] * g + p.n[1] * e, p.n[2]).applyMatrix3(undo).normalize(); face.setXYZ(i, v.x, v.y, v.z); });
    put.needsUpdate = face.needsUpdate = true;
  } };
}
// the glare in front of a lamp
let glare = null;
function halo(l, side) {
  if (!glare) { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [t, a] of [[0, 1], [.12, .85], [.3, .32], [.6, .09], [1, 0]]) g.addColorStop(t, `rgba(255,255,255,${a})`); x.fillStyle = g; x.fillRect(0, 0, 128, 128); glare = new THREE.CanvasTexture(c); }
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glare, color: l.color, transparent: true, depthWrite: false, toneMapped: false })); s.position.set(l.at[0] * side, l.at[1], l.at[2]); s.scale.setScalar(l.size); s.visible = false; s.renderOrder = 6; return s;
}

const el = (tag, set, ...kids) => { const e = Object.assign(document.createElement(tag), set); e.append(...kids); return e; };
export function drive(D, view, place, onClose) {
  const { scene } = view, s = engine(D), pose = rig(D, view.hasNode), floor = ground(D), belts = (D.belts || []).map(b => ({ b, m: marks(D, b, view) })), want = { gas: 0, brake: 0, steer: 0, bumps: false }, held = new Set(), light = { beam: 0, fog: false, turn: '', night: false }, middle = new THREE.Vector3(0, D.axis[1], -D.base * 5), sun = scene.children.find(o => o.isDirectionalLight && o.castShadow), day = sun.intensity;
  const halos = D.lamps.flatMap(l => (l.at ? l.one ? [0] : [1, -1] : []).map(side => ({ l, side, s: halo(l, side) }))); scene.add(floor, ...belts.map(b => b.m), ...halos.map(h => h.s));
  // ---- the panel
  const press = (name, text, key) => {
    const b = el('button', { type: 'button', className: 'pedal ' + name, title: key }, el('span', { textContent: text }), el('i', {})), on = e => { e.preventDefault(); held.add(name); if (e.pointerId != null) b.setPointerCapture?.(e.pointerId); wake(); }, off = () => { held.delete(name); wake(); };
    b.onpointerdown = on; b.onpointerup = b.onpointercancel = b.onlostpointercapture = b.onblur = off; b.oncontextmenu = e => e.preventDefault(); b.onkeydown = e => { if (e.key === ' ' || e.key === 'Enter') on(e); }; b.onkeyup = off; return b;
  };
  const pick = (label, options, get, set) => { const g = el('div', { className: 'pick', role: 'group', ariaLabel: label }, ...options.map(([value, text, name]) => { const b = el('button', { type: 'button', textContent: text, ariaLabel: name || text, onclick: () => { set(value); wake(); } }); b.value = value; return b; })); g.paint = () => { for (const b of g.children) b.setAttribute('aria-pressed', String(get(b.value))); }; return g; };
  const speed = el('b', {}), rpm = el('span', {}), note = el('span', { role: 'status' }), wheel = el('input', { type: 'range', min: -1, max: 1, step: .01, value: 0, ariaLabel: 'Steering' }), gas = press('gas', 'Gas', '↑'), brake = press('brake', 'Brake', '↓');
  wheel.oninput = () => { want.steer = Math.abs(wheel.value) < .05 ? 0 : -wheel.value; wake(); }; wheel.onpointerup = () => wheel.blur(); wheel.ondblclick = () => { wheel.value = want.steer = 0; wake(); };
  const gears = pick('Gear', ['P', 'R', 'N', 'D'].map(g => [g, g]), g => s.gear === g, g => s.ask(g)), NAMES = { P: 'Park', R: 'Reverse', N: 'Neutral', D: 'Drive' };
  const beams = pick('Headlights', [[0, 'Off'], [1, 'Low'], [2, 'High']], b => light.beam === +b, b => { light.beam = b; });
  const more = pick('More lights', [['left', '◀', 'Left turn signal'], ['both', 'Hazard'], ['right', '▶', 'Right turn signal'], ['fog', 'Fog'], ['night', 'Night']], b => light.turn === b || !!light[b], b => { if (b === 'fog' || b === 'night') light[b] = !light[b]; else { light.turn = light.turn === b ? '' : b; lit = 0; } });
  const how = pick('Road and time', [['bumps', 'Speed bumps'], ['slow', 'Slow motion']], b => b === 'slow' ? slow : want.bumps, b => { if (b === 'slow') slow = !slow; else want.bumps = !want.bumps; });
  const looks = pick('Look at', D.views.map((v, i) => [i, v.name]), i => looking === +i, i => { looking = i; show(D.views[i]); }), close = el('button', { type: 'button', className: 'shut', textContent: 'Close', onclick: () => stop() });
  const panel = el('section', { id: 'drive', ariaLabel: 'Drive' }, el('div', { className: 'dash' }, el('p', {}, speed, rpm, note), close), gears, el('label', { className: 'steer' }, el('span', { textContent: 'Steering' }), wheel), el('div', { className: 'pedals' }, brake, gas), el('div', { className: 'lights' }, beams, more, how), looks, el('small', { textContent: 'The road and all parts move at their real speed. Slow motion lets you see how they work.' }));
  place.append(panel);
  // the panel covers a side of the picture, or the bottom on a phone. The car goes to the middle of what is left
  function show(v) {
    const w = place.clientWidth, h = place.clientHeight, low = panel.offsetWidth > w * .8, d = V(v.at).sub(V(v.from)).multiplyScalar(low && !v.inside ? Math.max(1, 1.4 * h / w) : 1), tall = 2 * d.length() * Math.tan(view.camera.fov * RAD / 2), side = d.clone().cross(Y).normalize(), up = side.clone().cross(d).normalize();
    const at = V(v.at).add(low ? up.multiplyScalar(-tall * panel.offsetHeight / h / 2) : side.multiplyScalar(-tall * w / h * (panel.offsetLeft + panel.offsetWidth) / w / 2)); view.look({ ...v, from: v.inside ? v.from : at.clone().sub(d).toArray(), at: at.toArray() }); // inside, only the head turns
  }
  // ---- every picture
  let slow = false, last = 0, asked = 0, lit = 0, ended = false, looking = -1, most = 0;
  function paint(now) {
    const flash = light.turn && Math.floor(lit * 3) % 2 === 0, turn = side => !!flash && (light.turn === 'both' || light.turn === (side > 0 ? 'left' : 'right')), signals = side => light.turn === 'both' || light.turn === (side > 0 ? 'left' : 'right');
    const level = (l, side) => ({ low: light.beam ? 1 : 0, high: light.beam === 2 ? 1 : 0, fog: light.fog ? 1 : 0, park: Math.max(turn(side) ? 1 : 0, light.beam ? .3 : 0), turn: turn(side) ? 1 : 0, back: s.gear === 'R' ? 1 : 0, stop: s.brake > .05 ? 1 : 0, tail: Math.max(turn(side) ? 1 : 0, s.brake > .05 && !signals(side) ? 1 : 0, light.beam ? .22 : 0), dash: light.beam || light.night ? 1 : 0 })[l.by];
    const b = s.body, sway = move(new THREE.Vector3(0, b.y, 0)).multiply(about(middle, X, -b.pitch)).multiply(about(middle, Z, b.roll)).invert(); floor.matrix.copy(sway); floor.matrixWorldNeedsUpdate = true; // where the road is, seen from the body
    for (const { b, m } of belts) { m.visible = view.onShow(b.node); if (m.visible) m.run(s.shown.crank); }
    view.drive(pose(s), D.lamps.flatMap(l => (l.nodes || []).flatMap(n => l.one ? [[n, l.on, l.color, level(l, 1) * l.power]] : [[n, l.on, l.color, level(l, 1) * l.power], [n + '_r', l.on, l.color, level(l, -1) * l.power]])), D.views[looking]?.inside ? null : sway);
    const eye = view.camera.position; for (const { l, side, s: h } of halos) { const k = level(l, side || 1), to = eye.clone().sub(h.position).normalize(), face = Math.max(0, to.dot(V(l.faces).multiply(new THREE.Vector3(side || 1, 1, 1)).normalize())); h.visible = k * face > .02 && (!l.nodes || view.onShow(l.nodes[0] + (side < 0 ? '_r' : ''))); h.material.opacity = Math.min(1, k * Math.pow(face, .7) * (light.night ? 1 : .8)); }
    const u = floor.material.uniforms; u.pos.value.set(s.x * 10, s.z * 10); u.bumps.value = s.bumps; u.fast.value = Math.min(1, Math.abs(s.v) / 20); u.heading.value = s.heading; u.night.value = near(u.night.value, light.night ? 1 : 0, 1); u.low.value = light.beam ? 1 : 0; u.high.value = light.beam === 2 ? 1 : 0; u.fog.value = light.fog ? 1 : 0; u.brake.value = s.brake > .05 ? 1 : light.beam ? .2 : 0; u.back.value = s.gear === 'R' ? 1 : 0;
    view.dim(light.night); sun.intensity = light.night ? .1 : day; place.classList.toggle('night', light.night);
    speed.textContent = `${Math.round(Math.abs(s.v) * 2.23694)} mph`; rpm.textContent = `${Math.round(s.rpm / 50) * 50} rpm, ${s.gear === 'D' ? 'gear ' + s.step : NAMES[s.gear]}`; rpm.hidden = !!s.waits; const wait = s.waits && `Too fast for ${NAMES[s.waits]}. Brake first.`; if (note.textContent !== wait) note.textContent = wait; for (const b of gears.children) b.classList.toggle('waits', b.value === s.waits); gas.style.setProperty('--on', s.gas); brake.style.setProperty('--on', s.brake); if (document.activeElement !== wheel || held.has('left') || held.has('right')) wheel.value = -want.steer; for (const g of [gears, beams, more, how, looks]) g.paint();
  }
  function frame(now) {
    asked = 0; if (ended) return; const dt = Math.min(.05, last ? (now - last) / 1000 : .016); last = now; want.gas = held.has('gas') ? 1 : 0; want.brake = held.has('brake') ? 1 : 0;
    const keys = (held.has('left') ? 1 : 0) - (held.has('right') ? 1 : 0); if (keys) { want.steer = keys; steered = true; } else if (steered) { want.steer = 0; steered = false; } // with the arrow keys the wheel comes back by itself
    if (light.turn) lit += dt; const side = { left: 1, right: -1 }[light.turn]; if (side) { most = Math.max(most, s.steer * side); if (most > .35 && s.steer * side < .08) { light.turn = ''; most = 0; } } else most = 0; // the signal switches itself off after the turn
    s.next(slow ? dt / 10 : dt, want); paint(now); asked = requestAnimationFrame(frame); // the engine idles, so something always moves
  }
  let steered = false; const wake = () => { if (!asked && !ended) { last = 0; asked = requestAnimationFrame(frame); } };
  const KEYS = { ArrowUp: 'gas', ArrowDown: 'brake', ArrowLeft: 'left', ArrowRight: 'right' };
  const key = e => { const k = KEYS[e.key]; if (e.type === 'keyup' && (k || e.key === 'Meta')) { if (k) held.delete(k); else let_go(); wake(); } if (e.type === 'keydown' && !e.repeat && e.key.toLowerCase() === 'g' && !e.ctrlKey && !e.metaKey && !e.altKey && !e.target.matches?.('input[type=search],textarea')) { e.stopPropagation(); return stop(); } if (!k || e.target === wheel && (k === 'left' || k === 'right') || e.ctrlKey || e.metaKey || e.altKey || e.target.matches?.('input:not([type=range]),textarea')) return; e.preventDefault(); e.stopPropagation(); if (e.type === 'keydown') held.add(k); wake(); }, let_go = () => held.clear(); // a key always comes up, wherever the focus went
  addEventListener('keydown', key, true); addEventListener('keyup', key, true); addEventListener('blur', let_go);
  function stop() {
    if (ended) return; ended = true; cancelAnimationFrame(asked); removeEventListener('keydown', key, true); removeEventListener('keyup', key, true); removeEventListener('blur', let_go); panel.remove(); place.classList.remove('night'); scene.remove(floor, ...belts.map(b => b.m), ...halos.map(h => h.s));
    for (const m of [floor, ...belts.map(b => b.m)]) { m.geometry.dispose(); m.material.dispose(); } for (const h of halos) h.s.material.dispose(); sun.intensity = day; view.dim(false); view.drive({}, []); if (looking >= 0) view.look(null); onClose?.();
  }
  looking = 0; show(D.views[0]); wake(); return { stop, state: s, want, held, light, paint: () => paint(performance.now()), step(dt, n = 1) { for (let i = 0; i < n; i++) { want.gas = held.has('gas') ? 1 : 0; want.brake = held.has('brake') ? 1 : 0; if (light.turn) lit += dt; s.next(dt, want); } paint(0); }, freeze() { cancelAnimationFrame(asked); asked = 1; }, look: i => looks.children[i].click() };
}
