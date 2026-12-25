// Evidence only: the portrait's figure drawn through a fade slowed to 4 s (route-swapped files), to show the shader mid-fade.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT = '<repo>/chicago/4d'; const { chromium } = createRequire(ROOT + '/tools/x.mjs')('playwright');
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm' };
const srv = http.createServer((q, s) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  const bn = path.basename(f); if (f.includes('/renderers/web/js/') && fs.existsSync('/tmp/shots/fade/' + bn)) f = '/tmp/shots/fade/' + bn;
  try { if (fs.statSync(f).isDirectory()) f += '/index.html'; s.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(s); } catch { s.writeHead(404); s.end(); } });
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); p.setDefaultTimeout(600000);
await p.goto(`http://127.0.0.1:${srv.address().port}/renderers/web/index.html?year=1812`);
await p.waitForFunction(() => window.__chicago4d?.ready === true);
const shots = await p.evaluate(async () => { const a = __chicago4d; await a.setDetail('full'); a.setUltra(true);
  const c = document.createElement('canvas'); c.width = 360; c.height = 450; const out = [];
  await a.personPortrait.draw(c, { year: '1904', frame: 'face', turn: 20 });
  let replayed = 0; for (const s of globalThis.__faceStates ?? []) if (s.prev && s.prev.image) { s.from = s.prev; s.fromAt = s.prevAt; s.start = performance.now(); replayed++; }
  out.push({ t: -1, url: c.toDataURL('image/png'), pages: replayed });
  const t0 = performance.now();
  for (let k = 0; k < 8 && performance.now() - t0 < 14000; k++) { await a.personPortrait.draw(c, { year: '1904', frame: 'face', turn: 20 }); out.push({ t: Math.round(performance.now() - t0), url: c.toDataURL('image/png'), pages: a.photoFaces().residentPages }); }
  return out; });
shots.forEach((s, i) => fs.writeFileSync(`${OUT}/f${String(i).padStart(2, '0')}.png`, Buffer.from(s.url.split(',')[1], 'base64')));
console.log(JSON.stringify(shots.map(s => [s.t, s.pages]))); await b.close(); srv.close();
