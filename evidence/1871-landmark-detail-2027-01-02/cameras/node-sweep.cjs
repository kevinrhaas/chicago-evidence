// Run from chicago/4d with the T-4912 GLB test fixture present.
// node <this-file> [profile or grid] [names...]  (writes in this file's folder)
const fs = require('node:fs'), path = require('node:path');
const { pathToFileURL } = require('node:url');
const fixture = path.resolve('tools/test_interiors_landmark.mjs');
const src = fs.readFileSync(fixture, 'utf8');
const arg = process.argv[2] ?? 'profile';
if (!['grid', 'profile'].includes(arg)) throw Error('Choose grid or profile');
const block = (a, b) => {
  const i = src.indexOf(a), j = src.indexOf(b, i);
  if (i < 0 || j < 0) throw Error('Test fixture changed near ' + a);
  return src.slice(i, j);
};
const host = JSON.stringify(pathToFileURL(fixture).href);
const root = pathToFileURL(process.cwd() + path.sep).href;
const testSource = [
  block("import assert", "test('each front"),
  block('const { createWalker,', 'const record = landmarkRecord('),
  block('const dt = 1', 'function checkPatterns'),
  block('function checkLighting(', 'function checkHotelContacts'),
  block('function drawCost(', 'function checkDraw('),
  block('const { GLTFLoader } = await', 't.mock.method(globalThis'),
].join('\n').replaceAll('import.meta.url', host)
  .replaceAll("from '../interiors", "from '" + root + "interiors")
  .replaceAll("import('../renderers", "import('" + root + "renderers");
const code = fs.readFileSync(path.join(__dirname, arg + '.js'), 'utf8')
  .replace('POSES_FILE', JSON.stringify(pathToFileURL(path.join(__dirname, 'poses.cjs')).href))
  .replace('OUTPUT_FILE', JSON.stringify(path.join(__dirname, arg + '-run.json')));
import('data:text/javascript;base64,' + Buffer.from(testSource + '\n' + code).toString('base64'))
  .catch(err => { console.error(err.message); process.exitCode = 1; });
