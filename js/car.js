// Which car is on show, and all of its data. Everything else gets the data from here, never from a car's folder.
import cars from '../cars/index.js';

const KEY = 'shown-car';
const chosen = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
const choose = id => { try { id ? localStorage.setItem(KEY, id) : localStorage.removeItem(KEY); return true; } catch { return false; } };
const find = id => cars.find(c => c.id === id);

// ?car=ID in the address wins, for links and tests
export const shown = find(new URLSearchParams(location.search).get('car')) || find(chosen()) || cars[0];
export { cars };
// the page starts again with the other car: nothing of the old one is left in memory
export function show(id) { const kept = choose(id), to = new URL(location.href); to.searchParams.delete('car'); if (!kept) to.searchParams.set('car', id); if (to.href === location.href) location.reload(); else location.replace(to.href); }
// what this car saves has its id in front, so that two cars never share progress
export const prefix = shown.saved ?? shown.id + '~';

const NAMES = ['car', 'parts', 'procedures', 'jobs', 'menu', 'checks', 'safety', 'tools', 'fitted', 'circuits', 'areas', 'groups', 'sets'];
const all = await Promise.all(NAMES.map(n => import(`../${shown.at}data/${n}.js`))).catch(e => { choose(null); document.getElementById('load').textContent = 'This car didn’t load. Reload the page to go back to the first one.'; throw e; });
const data = Object.fromEntries(NAMES.map((n, i) => [n, all[i]]));

export const [car, parts, procedures, jobs, menu, checks, safety, toolbox, places, circuits] = all.map(m => m.default);
// 'driver' and 'passenger' in the data are the car's left and right, whichever side the wheel is on. This is what people read
export const sideName = s => ((s === 'passenger') === (car.driver === 'right') ? 'driver’s side' : 'passenger’s side');
export const { colors } = data.circuits, { areas, first } = data.areas, { hood, opens, together, isWiring } = data.groups, { bodyPanels } = data.sets;
// paths of model files are written from the car's folder
export const files = Object.fromEntries(Object.entries(data.areas.files).map(([k, f]) => [k, { ...f, model: shown.at + f.model }]));
export const pathsFile = shown.at + 'model/paths.json', insideFile = shown.at + 'model/inside.json';
