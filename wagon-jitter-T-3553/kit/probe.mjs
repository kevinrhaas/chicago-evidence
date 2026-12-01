// T-3553 wagon jitter probe: aboard Nolan's wagon (1871), samples every rendered frame for a few
// seconds and records a short video. Usage:
//   node probe.mjs <baseURL> <before|after> <outDir> [chromeExecutable]
// baseURL serves chicago/4d (e.g. http://127.0.0.1:8765). The three files in old/ (dev) or new/
// (the fix) are served in place of the clone's own, so one clone answers both.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(path.join(process.cwd(), 'node_modules/playwright')); }
const [,, base, mode, outDir, exe, detail = ''] = process.argv;
const here = path.dirname(new URL(import.meta.url).pathname);
fs.mkdirSync(outDir, { recursive: true });
const browser = await pw.chromium.launch({ headless: false, executablePath: exe || undefined,
  args: ['--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, recordVideo: { dir: outDir, size: { width: 1280, height: 720 } } });
const page = await context.newPage();
const errs = [];
page.on('pageerror', e => errs.push(String(e)));
await page.route('**/renderers/web/js/{transport-loop,driven-assembly-loader,horse-rig,world,main,frame-governor}.js*', route => {
  const name = new URL(route.request().url()).pathname.split('/').pop();
  let body = fs.readFileSync(path.join(here, mode.startsWith('before') ? 'old' : 'new', name), 'utf8');
  if (name === 'horse-rig.js') body = body.replace('  return {\n    mixer, walkAction', '  return root.userData.__gait = {\n    mixer, walkAction');
  route.fulfill({ body, contentType: 'text/javascript' });
});
await page.goto(`${base}/renderers/web/index.html?year=1871${detail ? `&device=${detail}` : ''}`);
const t0 = Date.now();
await page.waitForFunction(() => window.__chicago4d?.ready === true, null, { timeout: 15 * 60e3, polling: 1000 });
console.log('ready', (Date.now() - t0) / 1000);
for (let i = 0; i < 120; i++) {
  const st = await page.evaluate(() => { const w = window.__chicago4d.welcome; if (w?.state === 'welcome') w.enter('spawn'); return w?.state; });
  if (st === 'world' && !(await page.evaluate(() => window.__chicago4d.framePasses?.().gateOpen))) break;
  await page.waitForTimeout(1000);
}
await page.evaluate(() => document.exitPointerLock?.());
const ID = 'brewery_wagon_canal_1871';
for (let i = 0; i < 300; i++) {
  const g = await page.evaluate(id => { const tt = window.__chicago4d.townTransport; if (!tt) return null;
    if (tt.actors.some(a => a.id === id)) return 'built';
    const g = tt.distant().find(d => d.id === id); if (g) window.__chicago4d.walker.teleport({ local_e: g.e + 6, local_n: g.n, yaw_deg: 270 }); return g; }, ID);
  if (g === 'built') break; await page.waitForTimeout(2000);
}
console.log('built', (Date.now() - t0) / 1000);
await page.evaluate(id => {
  const api = window.__chicago4d, a = api.townTransport.actors.find(x => x.id === id);
  if (a.state !== 'moving') a.resume?.();
  const s = a.seat(); api.walker.teleport({ local_e: s.e + 2, local_n: s.n, yaw_deg: a.heading_deg });
  const ride = api.townTransport.ride;
  for (let i = 0; i < 3 && ride.phase !== 'seated'; i++) ride.climb(a, 1);
  api.walker.state.pitch = -0.12; window.__ride = { a, ride };
  window.__detailNow = api.detail;
}, ID);
await page.waitForTimeout(4000);
const res = await page.evaluate(async (ms) => {
  const api = window.__chicago4d, V = api.camera.position.constructor;
  const { a, ride } = window.__ride, asm = a.assembly;
  const team = []; asm.root.traverse(o => { if (o.name?.startsWith?.('team:')) team.push(o); });
  const bone = (root, re) => { let b = null; root.traverse(n => { if (!b && n.isBone && re.test(n.name)) b = n; }); return b; };
  const horses = team[0].children.map(h => ({ h, tail: bone(h, /tail_tip/), tailBase: bone(h, /tail/), head: bone(h, /^head/i), hoof: bone(h, /fore_l_hoof/) }));
  const w = asm.walker, wb = { root: w.root, head: bone(w.root, /head/i), hand: bone(w.root, /hand_r/), foot: bone(w.root, /foot_l/i) };
  const samples = [], r = api.renderer, orig = r.render.bind(r);
  const cs = (o, inv) => { if (!o) return null; const p = o.getWorldPosition(new V()).applyMatrix4(inv); return [p.x, p.y, p.z]; };
  const start = performance.now();
  await new Promise(done => {
    r.render = (scene, cam) => {
      orig(scene, cam);
      if (cam !== api.camera) return;
      const inv = cam.matrixWorldInverse;
      samples.push({ t: performance.now(), seated: ride.phase, speed: a.speed_m_s,
        horses: horses.map(x => ({ level: x.h.userData.__gait?.level ?? null, tail: cs(x.tail, inv), tailBase: cs(x.tailBase, inv), head: cs(x.head, inv), hoof: cs(x.hoof, inv), root: cs(x.h, inv) })),
        walker: Object.fromEntries(Object.entries(wb).map(([k, o]) => [k, cs(o, inv)])) });
      if (performance.now() - start > ms) { r.render = orig; done(); }
    };
  });
  return { names: { horse: horses.map(x => [x.tail?.name, x.tailBase?.name, x.head?.name, x.hoof?.name]), walker: Object.fromEntries(Object.entries(wb).map(([k, o]) => [k, o?.name])) }, samples };
}, 8000);
fs.writeFileSync(path.join(outDir, `${mode}.json`), JSON.stringify({ errs, ...res }));
const shot = path.join(outDir, `${mode}.png`); await page.screenshot({ path: shot });
console.log(mode, 'detail', await page.evaluate(() => window.__chicago4d.detail), 'governor', JSON.stringify(await page.evaluate(() => window.__chicago4d.governor?.get?.() ?? null)));
const video = page.video(); await context.close(); await browser.close();
const vp = await video.path(); fs.renameSync(vp, path.join(outDir, `${mode}.webm`));
const S = res.samples, dts = S.slice(1).map((s, i) => s.t - S[i].t).sort((x, y) => x - y);
console.log(mode, 'frames', S.length, 'median frame ms', dts[dts.length >> 1]?.toFixed(1), 'errors', errs.length);
