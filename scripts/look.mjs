// Pictures of a whole car from set angles, 12 on a sheet, to compare with photos of the real one: docs/car-models.md
//   APP=$PWD node scripts/look.mjs FOLDER [KEY ...]       without a key: every car
import fs from 'fs'; import { start } from './serve.mjs';
const [out, ...keys] = process.argv.slice(2), COLS = 3, W = 640, H = 400, TEXT = 26;
const cars = (await import(process.env.APP + '/cars/index.js')).default, todo = cars.filter(c => !keys.length || keys.includes(c.id)); fs.mkdirSync(out, { recursive: true });
if (!todo.length) { console.error('No such car. There are: ' + cars.map(c => c.id).join(', ')); process.exit(1); }

async function look({ id, name }) {
  const { g, end } = await start(320, 200, false, { car: id });
  await g.evaluate(async () => { window.inPage = await import('/scripts/in-page.js'); await inPage.all(); });
  await g.setViewport({ width: 1280, height: 800, deviceScaleFactor: .5 }); await g.evaluate('inPage.ready()'); // loaded small, because the app draws all the time while it loads
  const url = await g.evaluate(async (COLS, W, H, TEXT, name) => {
    const D = garage.debug, cam = D.camera, at = D.controls.target, V = cam.position.constructor, seen = o => !o || o.visible && seen(o.parent); D.set(3);
    // the box around all that shows, and around the front left wheel: what stands on the ground there
    const boxes = Object.values(D.nodes).flatMap(n => n.meshes).filter(seen).map(m => { m.geometry.computeBoundingBox(); return m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld); }), around = L => L.reduce((a, b) => a.union(b), L[0].clone());
    const car = around(boxes), mid = car.getCenter(new V()), size = car.getSize(new V()), long = size.z, up = k => car.min.y + size.y * k, front = car.max.z;
    const feet = boxes.filter(b => b.min.y < car.min.y + .6 && b.min.x > mid.x && b.min.z > mid.z), wheel = feet.length ? around(feet).getCenter(new V()) : new V(mid.x + size.x * .4, up(.2), front - long * .2);
    const views = { 'Front': [[0, .06, 1], mid, long * 1.15], 'Left side': [[1, .04, 0], mid, long * 1.35], 'Rear': [[0, .06, -1], mid, long * 1.15],
      'Front and left': [[.75, .3, 1], mid, long * 1.25], 'Rear and right': [[-.75, .3, -1], mid, long * 1.25], 'Top': [[.001, 1, 0], mid, long * 1.35],
      'Front light': [[.5, .25, 1], new V(size.x * .33, up(.45), front - long * .03), 16], 'Front wheel': [[1, .15, .25], wheel, 16], 'Window and mirror': [[1, .35, .45], new V(size.x * .42, up(.7), front - long * .42), 21],
      'Hide body: front and left': [[.75, .45, 1], mid, long * 1.15, true], 'Hide body: engine bay': [[.3, .9, .7], new V(mid.x, up(.5), wheel.z), 24, true], 'Hide body: rear and right': [[-.75, .45, -1], mid, long * 1.15, true] };
    const c = document.createElement('canvas'), x = c.getContext('2d'), list = Object.entries(views); c.width = COLS * W; c.height = Math.ceil(list.length / COLS) * (H + TEXT); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.font = '16px sans-serif';
    for (const [n, [what, [from, aim, far, bare]]] of list.entries()) {
      inPage.drawing(false); garage.stripBody(!!bare); D.set(3); cam.position.set(...from).normalize().multiplyScalar(far).add(aim); at.copy(aim); cam.lookAt(aim); cam.updateMatrixWorld(); inPage.drawing(true); D.draw(5000, true);
      const X = n % COLS * W, Y = Math.floor(n / COLS) * (H + TEXT); x.fillStyle = '#000'; x.fillText(n ? what : `${name}: ${what}`, X + 6, Y + 18); x.fillStyle = '#e8eaee'; x.fillRect(X + 2, Y + TEXT, W - 4, H - 4); x.drawImage(D.renderer.domElement, X + 2, Y + TEXT, W - 4, H - 4);
    }
    return c.toDataURL('image/jpeg', .88);
  }, COLS, W, H, TEXT, name);
  const f = `${out}/${id}.jpg`; fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); console.log(f); await end();
}
await Promise.all([0, 1].map(async () => { while (todo.length) await look(todo.shift()); }));
