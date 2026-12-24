// T-4292 evidence: the 1871 fire route (Court House, 1:30 am, panning) in SwiftShader.
// node route.mjs <before|after> <desktop|phone> <outdir> [seconds]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT = '<repo>/chicago/4d'; const { chromium } = createRequire(ROOT + '/tools/x.mjs')('playwright');
const [which, device, OUT, secArg] = process.argv.slice(2); const SEC = Number(secArg || 90);
fs.mkdirSync(OUT, { recursive: true });
const R = { anchor: 'fire_court_house', from: [580, -408], pan: 316.9, fire: '1871-10-09T01:30' };
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.ktx2': 'image/ktx2' };
const srv = http.createServer((q, s) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (which === 'before') { const b = path.basename(f); if (f.includes('/renderers/web/js/') && fs.existsSync('/tmp/shots/dev/' + b)) f = '/tmp/shots/dev/' + b; }
  try { if (fs.statSync(f).isDirectory()) f += '/index.html'; s.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(s); } catch { s.writeHead(404); s.end(); } });
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const phone = device === 'phone';
const ctx = await b.newContext(phone ? { viewport: { width: 390, height: 780 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
  : { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
await ctx.addInitScript(() => { try { localStorage.setItem('chicago4d.settings', JSON.stringify({ pacing: 'fixed' })); } catch {} });
const p = await ctx.newPage(); p.setDefaultTimeout(600000); const errors = []; p.on('pageerror', e => errors.push(String(e)));
const t0 = Date.now();
await p.goto(`http://127.0.0.1:${srv.address().port}/renderers/web/index.html?year=1871&anchor=${R.anchor}`);
await p.waitForFunction(() => window.__chicago4d?.ready === true);
await p.waitForFunction(() => window.__chicago4d.welcome?.state === 'welcome', null, { timeout: 60000 }).catch(() => {});
const boot = await p.evaluate(async ([R, phone]) => { const a = __chicago4d; if (a.welcome.state !== 'welcome') a.welcome.show(); a.welcome.enter('spawn'); document.exitPointerLock?.();
  if (!phone) { await a.setDetail('full'); a.setUltra(true); } a.setFly(false); if (R.fire) a.fire.set(R.fire);
  return { photo: a.photoFaces?.() ?? null, ultra: a.ultraState }; }, [R, phone]);
console.log(which, device, 'ready in', ((Date.now() - t0) / 1000).toFixed(0), 's', JSON.stringify(boot.photo));
// Warm up 20 s, then the measured pan.
const pan = (sec) => p.evaluate(async ([R, sec]) => { const a = __chicago4d; const t0 = performance.now(); let frames = 0;
  await new Promise(done => { const f = t => { const g = (t - t0) / 1000; frames++;
    a.walker.teleport({ local_e: R.from[0], local_n: R.from[1], yaw_deg: R.pan + 30 * Math.sin(g / 4), pitch_deg: 0 });
    g < sec ? requestAnimationFrame(f) : done(); }; requestAnimationFrame(f); });
  return { frames, photo: a.photoFaces?.() ?? null }; }, [R, sec]);
const warm = await pan(20);
const run = await pan(SEC);
await p.evaluate(R => __chicago4d.walker.teleport({ local_e: R.from[0], local_n: R.from[1], yaw_deg: R.pan, pitch_deg: 0 }), R);
await p.waitForTimeout(3000);
await p.screenshot({ path: `${OUT}/${device}-${which}.jpg`, type: 'jpeg', quality: 88 });
const out = { which, device, sec: SEC, warm, run, errors: errors.slice(0, 5) };
fs.writeFileSync(`${OUT}/${device}-${which}.json`, JSON.stringify(out, null, 1));
const d = (k) => (run.photo?.[k] ?? 0) - (warm.photo?.[k] ?? 0);
console.log(which, device, `frames ${run.frames} in ${SEC}s; uploads +${d('uploads')}, repeats +${d('repeatUploads')}, evictions +${d('evictions')}; pages ${run.photo?.residentPages}/${run.photo?.pageLimit} capable ${run.photo?.capable} bytes ${run.photo?.residentBytes}; errors ${errors.length}`);
await b.close(); srv.close();
