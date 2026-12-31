// The four strokes: each cylinder as a glass tube with air and fuel in it, the spark, the burning mixture and the burnt gas. The sizes are in `engine` and `burn` of the car's data/start.js.
// Degrees count from the moment a cylinder fires, with its piston at the top. It fires again after two turns, at 720
import { THREE } from './scene.js';

const RAD = Math.PI / 180, clamp = v => Math.min(1, Math.max(0, v)), mix = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t), wrap = q => (q % 720 + 720) % 720;
export const STROKES = [
  { name: 'Intake', color: '#3f93dc', text: 'The intake valves are open. The piston goes down and pulls in air and fuel.' },
  { name: 'Compression', color: '#8a5bd0', text: 'All valves are closed. The piston goes up and squeezes the mixture.' },
  { name: 'Power', color: '#e2572b', text: 'The spark lights the mixture. The burning gas pushes the piston down and turns the crankshaft.' },
  { name: 'Exhaust', color: '#7d8387', text: 'The exhaust valves are open. The piston goes up and pushes the burnt gas out.' },
];
const along = (way, t) => { const n = way.length - 1, i = Math.min(n - 1, Math.floor(t * n)); return mix(way[i], way[i + 1], t * n - i); };
const strokeAt = q => STROKES[(Math.floor(q / 180) + 2) % 4], rgb = c => new THREE.Color(c).convertLinearToSRGB().toArray(), BURNT = rgb('#6d6a68'), HEAT = ['#6d5a52', '#c8321a', '#ff7a14', '#ffd04a', '#fff6cf'].map(rgb), DROPS = 260;
const glow = h => { const t = clamp(h) * (HEAT.length - 1), i = Math.min(HEAT.length - 2, Math.floor(t)); return mix(HEAT[i], HEAT[i + 1], t - i); };
const DOTS = { vertexShader: `attribute vec4 tint; attribute vec2 kind; uniform float size; varying vec4 color; varying float soft;
void main() { color = tint; soft = kind.y; vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; gl_PointSize = tint.a > 0. ? max(kind.x * size / -p.z, 2.) : 0.; }`,
fragmentShader: `varying vec4 color; varying float soft; void main() { float r = length(gl_PointCoord - .5) * 2.; if (r > 1.) discard; gl_FragColor = vec4(color.rgb, color.a * mix(1. - smoothstep(.7, 1., r), (1. - r) * (1. - r), soft)); }` };
const GLASS = { vertexShader: 'varying vec3 n, v; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); n = normalMatrix * normal; v = p.xyz; gl_Position = projectionMatrix * p; }',
  fragmentShader: 'varying vec3 n, v; void main() { float rim = 1. - abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(vec3(.2, .3, .4), .14 + .7 * rim * rim); }' };

// the number of a cylinder, once as it is and once for while it burns
function badge(n, back, ink) {
  const c = Object.assign(document.createElement('canvas'), { width: 96, height: 96 }), g = c.getContext('2d'); g.fillStyle = back; g.beginPath(); g.arc(48, 48, 46, 0, 7); g.fill(); g.fillStyle = ink; g.font = '700 64px Barlow, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(n, 48, 52);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; return map;
}

// `names`: which cylinders. `colors`: of air and fuel. `cold`: only the air and the fuel, no flame and no burnt gas
export function strokes({ engine: E, burn: B }, names, colors, cold) {
  const all = new THREE.Group(), AIR = rgb(colors.air), FUEL = rgb(colors.fuel), low = E.rod - E.stroke / 2 + B.crown - .3, size = { value: 1 }, junk = []; all.position.set(...E.at); all.rotation.x = -E.tilt * RAD;
  const keep = o => { junk.push(o); return o; }, tube = keep(new THREE.CylinderGeometry(B.radius, B.radius, B.roof - low, 64, 1, true).translate(B.x, (B.roof + low) / 2, 0)), ring = keep(new THREE.TorusGeometry(B.radius, .008, 6, 64).rotateX(Math.PI / 2));
  const glass = keep(new THREE.ShaderMaterial({ ...GLASS, transparent: true, depthWrite: false, side: THREE.DoubleSide })), edge = keep(new THREE.MeshBasicMaterial({ color: '#5c6a74' })), paint = keep(new THREE.ShaderMaterial({ ...DOTS, uniforms: { size }, transparent: true, depthWrite: false }));
  // each port is a way of points (x, y, radius, how far apart its two halves are), one half for each of the two valves
  const smooth = way => { const c = new THREE.CatmullRomCurve3(way.map(p => new THREE.Vector3(p[0], p[1], p[3]))), n = 16; return Array.from({ length: n + 1 }, (_, i) => { const t = i / n * (way.length - 1), k = Math.min(way.length - 2, Math.floor(t)), p = c.getPoint(i / n); return [p.x, p.y, mix([way[k][2]], [way[k + 1][2]], t - k)[0], p.z]; }); };
  const half = ({ way, pair }, side) => { const g = keep(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(way.map(p => new THREE.Vector3(p[0], p[1], side * pair * p[3]))), way.length - 1, 1, 24, false)), at = g.attributes.position, c = g.parameters.path, v = new THREE.Vector3(); // as wide as the port is there
    way.forEach((p, i) => { const o = c.getPointAt(i / (way.length - 1)); for (let k = i * 25; k < i * 25 + 25; k++) { v.fromBufferAttribute(at, k).sub(o).multiplyScalar(p[2]).add(o); at.setXYZ(k, v.x, v.y, v.z); } }); return g; };
  const inn = { pair: B.in.pair, way: smooth(B.in.way) }, out = { pair: B.out.pair, way: smooth(B.out.way) }, ports = [inn, out].flatMap(p => [half(p, 1), half(p, -1)]), { tip, meet } = B.in;
  // a place in a port beside its middle: `d.off` within a circle of 1, so nothing leaves the port
  const beside = (port, i, d, k = .72) => { const w = port.way, p = w[i], a = w[Math.max(0, i - 1)], b = w[Math.min(w.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, r = p[2] * k; return [p[0] - (b[1] - a[1]) / l * d.off[0] * r, p[1] + (b[0] - a[0]) / l * d.off[0] * r, d.side * port.pair * p[3] + d.off[1] * r]; };
  const list = E.cylinders.filter(c => names.includes(c.name)).map(c => {
    const bank = new THREE.Group(), g = keep(new THREE.BufferGeometry()), n = DROPS + 3, put = (name, k) => { const a = new THREE.BufferAttribute(new Float32Array(n * k), k); g.setAttribute(name, a); return a; }, dots = new THREE.Points(g, paint), at = put('position', 3), tint = put('tint', 4), kind = put('kind', 2);
    bank.rotation.z = (c.bank - 90) * RAD; bank.position.z = c.z; dots.frustumCulled = false; dots.renderOrder = 6; for (const p of ports) { const m = new THREE.Mesh(p, glass); m.renderOrder = 5; bank.add(m); } const wall = new THREE.Mesh(tube, glass); wall.renderOrder = 5; bank.add(wall, dots); for (const y of [low, B.roof]) { const m = new THREE.Mesh(ring, edge); m.position.set(B.x, y, 0); bank.add(m); } all.add(bank);
    const looks = names.length > 1 && [['#ffffff', '#16181a'], [STROKES[2].color, '#ffffff']].map(l => keep(badge(c.name, ...l))), mark = looks && new THREE.Sprite(keep(new THREE.SpriteMaterial({ map: looks[0], depthTest: false, toneMapped: false }))); if (mark) { mark.position.set(B.x, low - .2, 0); mark.scale.setScalar(.36); mark.renderOrder = 8; bank.add(mark); }
    let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    const drops = Array.from({ length: DROPS }, (_, i) => { const r = Math.sqrt(rnd()) * B.radius * .9, a = rnd() * 2 * Math.PI, side = i % 2 ? 1 : -1; const d = { x: B.x + r * Math.cos(a), z: r * Math.sin(a), h: .03 + .94 * rnd(), when: rnd(), fuel: i % 4 === 0, side, wait: rnd() * 6 }, q = rnd() * 2 * Math.PI, far = Math.sqrt(rnd()); d.off = [far * Math.cos(q), far * Math.sin(q)];
      d.in = inn.way.map((_, i) => beside(inn, i, d)); d.out = out.way.map((_, i) => beside(out, i, d)); if (d.fuel) { const k = inn.way.findIndex(p => p[0] > meet[0]), z = d.in[k][2]; d.stay = [meet[0] + d.off[0] * .05, meet[1] + d.off[0] * .08, z]; d.in = [d.stay, ...d.in.slice(k + 1)]; } return d; });
    const set = (i, p, color, a, s, soft) => { at.setXYZ(i, ...p); tint.setXYZW(i, ...color, a); kind.setXY(i, s, soft); };
    return { c, run(q, lone) {
      const a = q * RAD, top = E.stroke / 2 * Math.cos(a) + Math.sqrt(E.rod ** 2 - (E.stroke / 2 * Math.sin(a)) ** 2) + B.crown, H = Math.max(.02, B.roof - top - .03), plug = [B.x, B.plug, 0], stroke = strokeAt(q).name; if (mark) mark.material.map = looks[+(stroke === 'Power' && !cold)];
      drops.forEach((d, i) => {
        const home = [d.x + .012 * Math.sin(a * 3 + d.wait), top + .02 + d.h * H, d.z];
        const wait = d.stay, feed = [...d.in, home], leave = [...d.out, home];
        // the fuel waits in the port until the valves open
        if (d.fuel && q >= 270 && q < 360) { const t = clamp((q - 275 - 50 * d.when) / 22); return set(i, mix([...tip, 0], wait, t), FUEL, t ? .95 : 0, .045, 0); }
        if (cold && (stroke === 'Power' || stroke === 'Exhaust')) return set(i, home, AIR, 0, 0, 0);
        if (stroke === 'Intake') { const t = clamp((q - 360 - 135 * d.when) / 45); return set(i, along(feed, t), d.fuel ? FUEL : AIR, t || d.fuel ? .95 : 0, d.fuel ? .05 : .042, 0); }
        if (stroke === 'Compression') return set(i, home, d.fuel ? FUEL : AIR, .95, d.fuel ? .05 : .042, 0);
        if (stroke === 'Exhaust') { const t = clamp((q - 180 - (d.fuel ? 45 : 130) * d.when) / 45); return set(i, along(leave, 1 - t), BURNT, t < 1 ? .6 * Math.min(1, 3 * (1 - t)) : 0, .1, .5); }
        // the flame grows from the plug, then the hot gas cools down as it pushes
        const lit = clamp((q / 32 * B.radius * 2.2 - Math.hypot(home[0] - plug[0], home[1] - plug[1], home[2])) / .12), heat = 1.05 - q / 175 - .25 * d.when; set(i, home, lit ? glow(heat) : d.fuel ? FUEL : AIR, lit ? .8 - .3 * q / 180 : .95, lit ? .1 + .1 * clamp(1 - q / 200) : .045, lit * .6);
      });
      if (cold) { for (const k of [at, tint, kind]) k.needsUpdate = true; return; }
      const off = Math.min(q % 360, 360 - q % 360), lost = q > 180 && q < 540, on = off < 12 && !(lost && lone) ? 1 - off / 14 : 0, blast = stroke === 'Power' ? clamp(q / 14) * clamp(1.25 - q / 95) : 0;
      set(DROPS, [B.x, top + H * .5, 0], HEAT[2], blast * .85, B.radius * 3.6, 1); set(DROPS + 1, plug, HEAT[3], on * .95, lost ? .3 : .75, 1); set(DROPS + 2, plug, [1, 1, 1], on, lost ? .07 : .16, .4);
      for (const k of [at, tint, kind]) k.needsUpdate = true;
    } };
  });
  const from = (c, crank) => wrap(crank / RAD - (c.throw - c.bank));
  return {
    all, run(crank, scale) { size.value = scale; return list.map(({ c, run }) => { const q = from(c, crank); run(q, list.length === 1); const s = strokeAt(q); return { name: c.name, stroke: s.name, color: s.color }; }); },
    // where the first cylinder begins to take in air, and how much slower it goes around a spark
    begin: () => (list[0].c.throw - list[0].c.bank + 360) * RAD, pace: crank => Math.min(...list.map(({ c }) => { const q = from(c, crank), d = q > 360 ? 720 - q : Math.max(0, q - 45); return .3 + .7 * clamp((d - 15) / 30); })),
    drop() { for (const o of junk) o.dispose(); },
  };
}
