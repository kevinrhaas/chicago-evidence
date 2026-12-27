// ctl.mjs YEAR DIR [query]: boots the live town (its own loop running) headed on Metal; runs job files DIR/*.job.mjs-style bodies.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const HOME = process.env.HOME, ROOT = `${HOME}/Chicago4D/people-qa-1227/chicago/4d`;
const { chromium } = createRequire(import.meta.url)('playwright');
const [year, DIR, extra = ''] = process.argv.slice(2); fs.mkdirSync(DIR, { recursive: true });
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp' };
const srv = http.createServer((q, s) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); try { if (fs.statSync(f).isDirectory()) f += '/index.html'; s.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(s); } catch { s.writeHead(404); s.end(); } });
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ headless: false, args: ['--ignore-gpu-blocklist', '--use-angle=metal', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--mute-audio'] });
const page = await (await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 })).newPage(); page.setDefaultTimeout(120000);
const errors = []; page.on('pageerror', (e) => errors.push(String(e).slice(0, 300)));
await page.addInitScript(() => { localStorage.setItem('chicago4d.help.seen', '1'); });
const BASE = process.env.HOSTED ? 'https://dev.chicago.polecat.live/4d/dev/walk/index.html' : `http://127.0.0.1:${srv.address().port}/renderers/web/index.html`;
await page.goto(`${BASE}?year=${year}${extra}`);
await page.waitForFunction(() => window.__chicago4d?.ready === true || window.__chicago4d?.error);
await page.waitForFunction(() => ['welcome', 'world'].includes(window.__chicago4d.welcome?.state)).catch(() => {});
console.log(JSON.stringify(await page.evaluate(async () => { const a = __chicago4d; if (a.welcome.state !== 'world') a.welcome.enter('spawn'); document.exitPointerLock?.(); document.getElementById('control-help-gotit')?.click(); await a.setDetail('full'); a.setFly(false);
  const draw = a.renderer.render; window.__cam = null;
  a.renderer.render = function (scene, cam) { const c = window.__cam; if (c && cam === a.camera && scene === a.scene3d) { const o = typeof c === 'function' ? c() : c; if (o) { cam.position.set(o.e, o.y, -o.n); cam.up.set(0, 1, 0); cam.fov = o.fov ?? 50; cam.updateProjectionMatrix(); cam.lookAt(o.le, o.ly, -o.ln); cam.updateMatrixWorld(true); } } return draw.call(this, scene, cam); };
  window.__head = (root) => { let h = null; root?.traverse?.((o) => { if (!h && o.isBone && o.name === 'head') h = o.getWorldPosition(new o.position.constructor()); }); return h ? { e: h.x, n: -h.z, y: h.y } : null; };
  const g = a.renderer.getContext(); return { gpu: g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL), version: a.version, detail: a.detail }; })));
await page.addStyleTag({ content: 'body > *:not(#view) { visibility: hidden !important; }' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const shot = (n) => page.screenshot({ path: `${DIR}/${n}.jpg`, type: 'jpeg', quality: 90 });
console.log('READY'); const AF = Object.getPrototypeOf(async () => {}).constructor;
for (;;) {
  const j = fs.readdirSync(DIR).filter((f) => f.endsWith('.job')).sort()[0];
  if (!j) { await sleep(200); continue; }
  const src = fs.readFileSync(`${DIR}/${j}`, 'utf8'); fs.unlinkSync(`${DIR}/${j}`); const id = j.replace('.job', '');
  if (src.trim() === 'quit') break;
  let out; try { out = await new AF('page', 'sleep', 'shot', 'fs', 'DIR', src)(page, sleep, shot, fs, DIR); } catch (e) { out = { error: String(e).slice(0, 800) }; }
  fs.writeFileSync(`${DIR}/${id}.tmp`, JSON.stringify({ out, errors: errors.splice(0) }, null, 1)); fs.renameSync(`${DIR}/${id}.tmp`, `${DIR}/${id}.out`);
}
await b.close(); srv.close();
