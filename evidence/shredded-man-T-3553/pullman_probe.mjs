// Who is drawn how at the Pullman house front (1729 Prairie), 10:30 AM July 1904.
// node pullman_probe.mjs <chicago/4d dir> <out dir> [seconds]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module';
const ROOT = path.resolve(process.argv[2] ?? '.'), OUT = path.resolve(process.argv[3] ?? '/tmp/pullman-probe'), SECS = +(process.argv[4] ?? 90);
const require = createRequire(path.join(ROOT, 'package.json'));
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = createRequire(process.env.PW_FROM ?? import.meta.url)('playwright')); }
fs.mkdirSync(OUT, { recursive: true });
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.ktx2': 'image/ktx2', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg' };
const server = http.createServer((req, res) => {
  let f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': T[path.extname(f).toLowerCase()] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const swift = process.env.SWIFT === '1';
const browser = await chromium.launch({ headless: swift, args: swift ? ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] : ['--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: swift ? 1 : 2 })).newPage();
page.setDefaultTimeout(1_800_000);
const errors = []; page.on('pageerror', (e) => errors.push(String(e))); page.on('console', (m) => { if (/cloth|crowd|humans/i.test(m.text())) errors.push('console: ' + m.text().slice(0, 300)); });
await page.goto(`http://127.0.0.1:${server.address().port}/renderers/web/index.html?year=1904&anchor=glessner_house`);
await page.waitForFunction(() => window.__chicago4d?.ready === true, null, { timeout: 1_800_000 });
await page.waitForFunction(() => window.__chicago4d.welcome?.state === 'welcome', null, { timeout: 120_000 }).catch(() => {});
const EYE = { local_e: 1411, local_n: -3186, yaw_deg: 16, pitch_deg: -4 };
await page.evaluate(async (EYE) => {
  const a = window.__chicago4d;
  if (a.welcome?.state !== 'welcome') a.welcome?.show?.();
  a.welcome?.enter?.('spawn'); document.getElementById('control-help-gotit')?.click(); document.exitPointerLock?.();
  await a.setDetail('full'); a.setFly(false);
  a.timeNav?.set?.(630);
  a.walker.teleport(EYE);
}, EYE);
const rows = [];
const t0 = Date.now();
for (let s = 0; s <= SECS; s++) {
  const r = await page.evaluate((EYE) => {
    const a = window.__chicago4d; a.walker.teleport(EYE);
    const actors = [];
    for (const x of a.humans.actors) {
      if (!(x.distance < 30) || x.indoors) continue;
      actors.push({ id: x.id, d: +x.distance.toFixed(1), e: +x.e.toFixed(1), n: +x.n.toFixed(1), lod: x.body ? x.body.lod : -1, wanted: x.wanted ?? null, vis: x.root?.visible ?? null, inRange: !!x.inRange, state: x.state, disposed: !!x.disposed });
    }
    const crowd = (a.crowd?.sample?.(80) ?? []).filter((p) => p.d < 30 && (p.wm > 0 || p.wf > 0));
    return { minute: a.timeNav?.town?.minute, actors, crowd, cloth: a.humans.assets?.cloth ?? null, census: a.crowd?.census?.() ?? null };
  }, EYE);
  r.t = +((Date.now() - t0) / 1000).toFixed(1); rows.push(r);
  if ([5, 20, 45, 90].includes(s)) await page.screenshot({ path: path.join(OUT, `at-${String(s).padStart(2, '0')}s.jpg`), type: 'jpeg', quality: 85 });
  await page.waitForTimeout(Math.max(0, (s + 1) * 1000 - (Date.now() - t0)));
}
fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify({ errors, rows }, null, 1));
const last = rows.at(-1);
console.log(JSON.stringify({ errors: errors.slice(0, 10), minute: last.minute, cloth: last.cloth, actors: last.actors, crowdNear: last.crowd }));
await browser.close(); server.close();
