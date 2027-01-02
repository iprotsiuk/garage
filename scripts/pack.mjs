// Makes the copy of the app that goes on the page smaller: each car's data becomes one file, cars/KEY/data.js, in place of its data/ folder.
// A page holds at most 512 files. Only for a copy, never in the repo: node scripts/pack.mjs FOLDER
import { existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';
import { parse } from 'acorn';

const LIMIT = 512, top = resolve(process.argv[2] || ''), stop = why => { console.error(why); process.exit(1); };
if (!process.argv[2] || existsSync(join(top, '.git'))) stop('give the folder of a copy, not the repo');
const NAMES = [...readFileSync(join(top, 'js/car.js'), 'utf8').match(/const NAMES = \[(.*?)\]/)[1].matchAll(/'(\w+)'/g)].map(m => m[1]);

// each module becomes a function that runs once and gives back what it exports, after the ones it imports
function pack(data) {
  const ids = new Map(), busy = new Set(), out = [];
  const add = file => {
    if (ids.has(file)) return ids.get(file);
    if (busy.has(file)) stop(`${file} imports itself through others`);
    busy.add(file);
    let text = readFileSync(file, 'utf8');
    const edits = [], gives = [], from = n => { if (!n.source.value.startsWith('.')) stop(`${file} imports ${n.source.value}`); return add(resolve(dirname(file), n.source.value)); };
    const name = x => JSON.stringify(x.name ?? x.value), cut = (n, by) => edits.push([n.start, n.end, by]);
    for (const n of parse(text, { ecmaVersion: 'latest', sourceType: 'module' }).body) {
      if (n.type === 'ImportDeclaration') {
        const m = from(n);
        cut(n, n.specifiers.map(s => `const ${s.local.name} = ${m}${s.type === 'ImportNamespaceSpecifier' ? '' : `[${s.type === 'ImportDefaultSpecifier' ? '"default"' : name(s.imported)}]`};`).join(' '));
      } else if (n.type === 'ExportDefaultDeclaration') {
        edits.push([n.start, n.declaration.start, 'const default_ = ']);
        if (/Declaration$/.test(n.declaration.type)) edits.push([n.end, n.end, ';']);
        if (n.declaration.id) stop(`${file}: a default export with a name of its own`);
        gives.push('"default": default_');
      } else if (n.type === 'ExportNamedDeclaration' && n.declaration) {
        edits.push([n.start, n.declaration.start, '']);
        for (const d of n.declaration.declarations || [n.declaration]) { const id = d.id; if (id.type !== 'Identifier') stop(`${file}: export each name by itself`); gives.push(`${id.name}`); }
      } else if (n.type === 'ExportNamedDeclaration') {
        const m = n.source && from(n);
        for (const s of n.specifiers) gives.push(`${name(s.exported)}: ${m ? `${m}[${name(s.local)}]` : s.local.name}`);
        cut(n, '');
      } else if (n.type === 'ExportAllDeclaration') {
        const m = from(n);
        gives.unshift(n.exported ? `${name(n.exported)}: ${m}` : `...${m}`, ...(n.exported ? [] : ['"default": undefined']));
        cut(n, '');
      }
    }
    for (const [a, b, by] of edits.sort((x, y) => y[0] - x[0])) text = text.slice(0, a) + by + text.slice(b);
    const id = `file${ids.size}_`;
    ids.set(file, id);
    out.push(`const ${id} = (() => {\n${text.trim()}\nreturn { ${gives.join(', ')} };\n})();`);
    return id;
  };
  const last = NAMES.map(n => `${n}: ${add(join(data, n + '.js'))}`);
  return `${out.join('\n')}\nexport default { ${last.join(', ')} };\n`;
}

// the same values in both, and functions with the same text
const plain = (v, seen = new Map()) => {
  if (typeof v === 'function') return 'function ' + v;
  if (!v || typeof v !== 'object' || v instanceof RegExp) return v;
  if (seen.has(v)) return seen.get(v);
  const to = Array.isArray(v) ? [] : {};
  seen.set(v, to);
  for (const k of Object.keys(v)) if (v[k] !== undefined || k !== 'default') to[k] = plain(v[k], seen);
  return to;
};

for (const car of readdirSync(join(top, 'cars')).sort()) {
  const data = join(top, 'cars', car, 'data'), file = data + '.js';
  if (!existsSync(join(data, 'car.js'))) continue;
  writeFileSync(file, pack(data));
  const now = (await import(pathToFileURL(file))).default;
  for (const n of NAMES) if (!isDeepStrictEqual(plain(now[n]), plain({ ...await import(pathToFileURL(join(data, n + '.js'))) }))) stop(`${car}: ${n} is not the same after packing`);
  rmSync(data, { recursive: true });
}
writeFileSync(join(top, 'js/data.js'), "export default async (at, names) => { const all = (await import(`../${at}data.js`)).default; return names.map(n => all[n]); };\n");
rmSync(join(top, 'cars/shared'), { recursive: true, force: true }); // it is in each car's file now
const count = readdirSync(top, { recursive: true, withFileTypes: true }).filter(f => f.isFile()).length;
if (count > LIMIT) stop(`${count} files, and a page holds ${LIMIT}`);
console.log(`packed: ${count} files of the ${LIMIT} that a page holds`);
