/**
 * carwatch.mjs — horse car crew flicker QA on a real GPU (Kevin's Mac), 2026-12-11.
 *
 *   node carwatch.mjs --app <chicago/4d dir> --out <dir> --tag before --detail balanced --modes asis,fresh,norecv
 *
 * Boots ?year=1871 from the source tree on headed Chrome (Metal), 1280x720 at deviceScaleFactor 2,
 * 15 July 1871 at 9:15 AM (Kevin's report). Finds a State Street horse car under way, then walks the
 * eye behind it at its own pace (api.walker.teleport every rAF, so the app sees a walking visitor,
 * never a carried one) and grabs every drawn frame of the conductor (a fixed crop round him).
 *
 * Modes, switched in the page between phases (no reload):
 *   asis    the app as it is
 *   fresh   the sun's shadow map forced fresh every frame (the governor overruled after it decided)
 *   norecv  the crew's meshes take no shadow (receiveShadow off)
 */
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';

const argv = process.argv.slice(2);
const value = (name, fallback) => { const i = argv.indexOf(name); return i > -1 && argv[i + 1] ? argv[i + 1] : fallback; };
const APP = path.resolve(value('--app', '/Users/khaas/Chicago4D/wt-crew-before/chicago/4d'));
const OUT = path.resolve(value('--out', '/Users/khaas/Chicago4D/qa-crew-flicker'));
const TAG = value('--tag', 'before');
const DETAIL = value('--detail', 'balanced');
const MODES = value('--modes', 'asis,fresh,norecv').split(',');
const DISTS = value('--dists', '9,5').split(',').map(Number);
const PHASE_MS = Number(value('--phasems', 3500)), GRAB_MS = Number(value('--grabms', 2200));

const dir = path.join(OUT, `run-${TAG}-${DETAIL}`);
fs.mkdirSync(dir, { recursive: true });
const t00 = Date.now();
const log = (...a) => { const line = `[${((Date.now() - t00) / 1000).toFixed(1)}s] ${a.join(' ')}`; console.log(line); fs.appendFileSync(path.join(dir, 'log.txt'), line + '\n'); };

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.ktx2': 'image/ktx2', '.webp': 'image/webp', '.wasm': 'application/wasm',
  '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.mp4': 'video/mp4', '.webm': 'video/webm' };
const server = createServer(async (req, res) => {
  if (req.method === 'POST' && req.url.startsWith('/__grab/')) {
    const rel = decodeURIComponent(req.url.slice(8)).replace(/\.\./g, '');
    const chunks = []; for await (const c of req) chunks.push(c);
    const f = path.join(dir, rel); fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, Buffer.concat(chunks)); res.writeHead(200).end('ok'); return;
  }
  let file = path.join(APP, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  try {
    if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html');
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream' });
    res.end(body);
  } catch { res.writeHead(404).end('nope'); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}`;

const root = execSync('npm root -g', { encoding: 'utf8' }).trim();
const pw = await import(path.join(root, 'playwright', 'index.js'));
const { chromium } = pw.default ?? pw;
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome', headless: false,
  args: ['--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-zero-copy', '--use-angle=metal',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 });
const page = await context.newPage();
page.setDefaultTimeout(900_000);
page.on('pageerror', e => log('pageerror', String(e).slice(0, 200)));
await page.addInitScript(({ d }) => {
  localStorage.setItem('chicago4d.detail', d);
  localStorage.setItem('chicago4d.entered', '1');
  localStorage.setItem('chicago4d.help.seen', '1');
  const s = JSON.parse(localStorage.getItem('chicago4d.settings') || '{}');
  s.detail = d; s.quality = 'high'; delete s.pacing; s.timeOfDay = '09:15';
  localStorage.setItem('chicago4d.settings', JSON.stringify(s));
}, { d: DETAIL });

await page.goto(`${base}/renderers/web/index.html?year=1871`, { waitUntil: 'domcontentloaded' });
await page.waitForFunction(() => window.__chicago4d?.ready === true || window.__chicago4d?.error, null, { timeout: 900_000, polling: 1000 });
const bootErr = await page.evaluate(() => window.__chicago4d?.error);
if (bootErr) { log(`boot failed: ${bootErr}`); process.exit(1); }
await page.evaluate(async () => {
  const api = window.__chicago4d;
  for (let i = 0; i < 40 && api.welcome?.state !== 'world'; i++) { try { api.welcome?.enter?.('spawn'); } catch {} await new Promise(r => setTimeout(r, 500)); }
  document.exitPointerLock?.();
  for (const b of document.querySelectorAll('button')) if (/got it|dismiss/i.test(b.textContent ?? '')) b.click();
  const style = document.createElement('style');
  style.textContent = 'body > *:not(#view):not(canvas) { visibility: hidden !important; }';
  document.head.append(style);
  try { await api.timeOfDay?.set?.('09:15', { date: '1871-07-15' }); } catch {}
});
const info = await page.evaluate(() => { const a = window.__chicago4d; return { detail: a.detail, governor: a.governor, dpr: devicePixelRatio,
  canvas: [a.renderer.domElement.width, a.renderer.domElement.height], time: a.timeOfDay?.current ?? null,
  gl: (() => { const gl = a.renderer.getContext(); const x = gl.getExtension('WEBGL_debug_renderer_info'); return x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : '?'; })() }; });
log('booted', JSON.stringify(info));

// ---- find a State Street horse car under way ----
await page.evaluate(() => window.__chicago4d.walker.teleport({ local_e: 846, local_n: -1000, yaw_deg: 0, pitch_deg: 2 }));
let pick = null;
for (let i = 0; i < 150 && !pick; i++) {
  await page.waitForTimeout(2000);
  pick = await page.evaluate((late) => {
    const api = window.__chicago4d, rail = api.horseRailway; if (!rail) return null;
    const s = api.walker.state;
    const cars = rail.places().filter(c => !c.omnibus && c.kind === 'car' && c.speed > 1.2);
    const near = cars.filter(c => c.built && Math.hypot(c.e - s.e, c.n - s.n) < 200);
    const state = near.filter(c => /state/i.test(c.id));
    const c = (state[0] ?? (late ? near[0] : null)) ?? null;
    if (c) return { id: c.id, e: c.e, n: c.n, speed: c.speed };
    // nothing near after a while: go beside the nearest State Street car under way
    if (late) {
      const far = cars.filter(c => /state/i.test(c.id)).sort((a, b) => Math.hypot(a.e - s.e, a.n - s.n) - Math.hypot(b.e - s.e, b.n - s.n))[0] ?? cars[0];
      if (far) api.walker.teleport({ local_e: far.e + 10, local_n: far.n, yaw_deg: 270, pitch_deg: 2 });
    }
    return null;
  }, i > 15);
}
if (!pick) { log('no horse car found'); await browser.close(); server.close(); process.exit(2); }
log('car', JSON.stringify(pick));

const results = [];
for (const mode of MODES) for (const D of DISTS) {
  const name = `${mode}-d${D}`;
  const res = await page.evaluate(({ id, mode, D, PHASE_MS, GRAB_MS, name }) => new Promise((resolve) => {
    const api = window.__chicago4d, rail = api.horseRailway, gl = api.renderer.domElement, V = api.camera.position.constructor;
    const condName = `human:horse-car:${id}:conductor`;
    const crewNames = [condName, `human:horse-car:${id}:driver`];
    // the mode's hooks
    if (!rail.__wrapped) {
      const orig = rail.update;
      rail.update = function (...a) { const r = orig.apply(this, a); if (window.__crewMode === 'fresh') api.renderer.shadowMap.autoUpdate = true; return r; };
      rail.__wrapped = true;
    }
    window.__crewMode = mode;
    const recv = (on) => { for (const n of crewNames) rail.group.getObjectByName(n)?.traverse(o => { if (o.isMesh) o.receiveShadow = on; }); };
    const frames = [], grabs = [];
    const t0 = performance.now();
    let lastFrame = api.renderer.info.render.frame, crop = null, dir = null, lost = 0;
    const carOf = () => rail.places().find(c => c.id === id);
    const step = () => {
      const t = performance.now() - t0;
      const rf = api.renderer.info.render.frame, drew = rf !== lastFrame; lastFrame = rf;
      const car = carOf(), cond = rail.group.getObjectByName(condName);
      if (!car || !cond) { if (++lost > 120) { recv(true); resolve({ name, error: 'car or conductor gone', frames }); return; } requestAnimationFrame(step); return; }
      if (mode === 'norecv') recv(false);
      const cp = cond.getWorldPosition(new V()), ce = cp.x, cn = -cp.z;
      // travel direction: from the conductor (back platform) to the car's middle
      const de = car.e - ce, dn = car.n - cn, L = Math.hypot(de, dn) || 1;
      const now = { e: de / L, n: dn / L };
      dir = dir ? { e: dir.e * .9 + now.e * .1, n: dir.n * .9 + now.n * .1 } : now;
      const dl = Math.hypot(dir.e, dir.n) || 1, fe = dir.e / dl, fn = dir.n / dl;
      // the eye D m behind him, 0.7 m to his left as one walks up the track
      const ee = ce - fe * D - fn * .7, en = cn - fn * D + fe * .7;
      const s = api.walker.state;
      const chestY = cp.y + 1.3, eyeY = (s.groundY ?? cp.y - .72) + 1.6;
      const yaw = (Math.atan2(ce - ee, cn - en) * 180 / Math.PI + 360) % 360;
      const pitch = Math.atan2(chestY - eyeY, Math.hypot(ce - ee, cn - en)) * 180 / Math.PI;
      const actor = cond.userData?.actor ?? null;
      const camD = api.camera.position.distanceTo(cp);
      const g = api.governor;
      frames.push({ t: +t.toFixed(2), drew, fresh: api.renderer.shadowMap.autoUpdate, every: g?.shadowEvery, moving: g?.moving, ratio: api.renderer.getPixelRatio(),
        speed: +car.speed.toFixed(2), camD: +camD.toFixed(2), vis: cond.visible, kids: cond.children.length });
      if (drew && t >= PHASE_MS - GRAB_MS) {
        if (!crop) {
          const head = cp.clone().add(new V(0, 1.85, 0)).project(api.camera), feet = cp.clone().project(api.camera);
          const W = gl.width, H = gl.height;
          const y0 = (1 - head.y) / 2 * H, y1 = (1 - feet.y) / 2 * H, x = (feet.x + 1) / 2 * W;
          const h = Math.max(60, (y1 - y0) * 1.25), w = Math.round(h * .7);
          crop = { x: Math.round(Math.max(0, Math.min(W - w, x - w / 2))), y: Math.round(Math.max(0, Math.min(H - h, y0 - h * .1))), w, h: Math.round(Math.min(h, H)) };
          const full = new OffscreenCanvas(1280, 720); full.getContext('2d').drawImage(gl, 0, 0, 1280, 720);
          grabs.push({ c: full, i: -1 });
        }
        const c = new OffscreenCanvas(crop.w, crop.h);
        c.getContext('2d').drawImage(gl, crop.x, crop.y, crop.w, crop.h, 0, 0, crop.w, crop.h);
        grabs.push({ c, i: frames.length - 1 });
      }
      if (t >= PHASE_MS) {
        recv(true);
        (async () => {
          let j = 0;
          for (const { c, i } of grabs) {
            const b = await c.convertToBlob({ type: 'image/png' });
            const f = i < 0 ? `${name}/full.png` : `${name}/${String(j++).padStart(3, '0')}-f${i}.png`;
            await fetch(`/__grab/${f}`, { method: 'POST', body: b });
          }
          resolve({ name, frames, crop, grabs: grabs.length - 1 });
        })();
        return;
      }
      api.walker.teleport({ local_e: ee, local_n: en, yaw_deg: yaw, pitch_deg: pitch });
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }), { id: pick.id, mode, D, PHASE_MS, GRAB_MS, name });
  fs.writeFileSync(path.join(dir, `frames-${name}.json`), JSON.stringify(res));
  const fr = res.frames ?? [], drawn = fr.filter(f => f.drew);
  const sum = { name, error: res.error ?? null, crop: res.crop, grabs: res.grabs, drawn: drawn.length,
    staleFrac: drawn.length ? +(drawn.filter(f => !f.fresh).length / drawn.length).toFixed(3) : null,
    every: [...new Set(fr.map(f => f.every))], speed: [Math.min(...fr.map(f => f.speed)), Math.max(...fr.map(f => f.speed))],
    camD: [Math.min(...fr.map(f => f.camD)), Math.max(...fr.map(f => f.camD))], ratios: [...new Set(fr.map(f => f.ratio))] };
  results.push(sum);
  log('phase', JSON.stringify(sum));
  if (res.error) break;
}
fs.writeFileSync(path.join(dir, 'summary.json'), JSON.stringify({ info, pick, results }, null, 1));
await browser.close();
server.close();
log('done', dir);
