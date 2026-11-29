// Negative regression control: substitute the unmodified pre-fix source through
// Node's loader only. No application or generated file is overwritten.
import { register } from 'node:module';
register(`data:text/javascript,${encodeURIComponent(`
import { readFile } from 'node:fs/promises';
const originals = new Map([
  ['file:///workspace/work/living-flora-wind/chicago/4d/renderers/web/js/buildings.js', '/workspace/work/living-flora-k13-before-buildings.js.txt'],
  ['file:///workspace/work/living-flora-wind/chicago/4d/renderers/web/js/season.js', '/workspace/work/living-flora-k13-before-season.js.txt'],
]);
export async function load(url, context, next) {
  if (originals.has(url)) return { format: 'module', source: await readFile(originals.get(url), 'utf8'), shortCircuit: true };
  return next(url, context);
}
`)}`, import.meta.url);
