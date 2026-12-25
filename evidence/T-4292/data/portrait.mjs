// node portrait.mjs <desktop|phone> <out.png>: compile check + face still with the blend compiled (desktop Ultra) or not (phone)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT = '<repo>/chicago/4d'; const { chromium } = createRequire(ROOT + '/tools/x.mjs')('playwright');
const [device, OUT] = process.argv.slice(2); const phone = device === 'phone';
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm' };
const srv = http.createServer((q, s) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  try { if (fs.statSync(f).isDirectory()) f += '/index.html'; s.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(s); } catch { s.writeHead(404); s.end(); } });
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(phone ? { viewport: { width: 390, height: 780 }, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 800 } });
const p = await ctx.newPage(); p.setDefaultTimeout(600000); const logs = [];
p.on('console', m => { const t = m.text(); if (/shader|program|GLSL|error/i.test(t)) logs.push(t.slice(0, 400)); }); p.on('pageerror', e => logs.push('pageerror ' + String(e).slice(0, 300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/renderers/web/index.html?year=1812`);
await p.waitForFunction(() => window.__chicago4d?.ready === true);
const r = await p.evaluate(async (phone) => { const a = __chicago4d; if (!phone) { await a.setDetail('full'); a.setUltra(true); }
  const cap = a.photoFaces?.(); const c = document.createElement('canvas'); c.width = 480; c.height = 600;
  const ok = await a.personPortrait.draw(c, { year: '1904', frame: 'face', turn: 20 });
  const ok2 = await a.personPortrait.draw(c, { year: '1904', frame: 'face', turn: 20 });
  let blend = 0; a.personPortrait && a.renderer.info.programs.forEach(pr => { if (/CHI_FACE_BLEND/.test(pr.cacheKey)) blend++; });
  return { ok, ok2, capable: cap?.capable, pageLimit: cap?.pageLimit, after: a.photoFaces?.(), blendPrograms: blend, url: c.toDataURL('image/png') }; }, phone);
fs.writeFileSync(OUT, Buffer.from(r.url.split(',')[1], 'base64')); delete r.url;
console.log(device, JSON.stringify({ ...r, after: r.after && { residentPages: r.after.residentPages, uploads: r.after.uploads, pageLimit: r.after.pageLimit, capable: r.after.capable } }), 'logs', JSON.stringify(logs.slice(0, 8)));
await b.close(); srv.close();
