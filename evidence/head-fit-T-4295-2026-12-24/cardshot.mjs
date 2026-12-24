import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path';
import { createRequire } from 'node:module'; import { execFileSync } from 'node:child_process';
const { chromium } = createRequire('/home/user/chicago/chicago/4d/tools/x.js')('playwright');
const ROOT='/home/user/chicago/chicago/4d'; const label=process.argv[2]; const out='/tmp/h09/shots';
const asOf=new Map();
if (label==='before-route') {
  const changed=execFileSync('git',['diff','--name-only','--relative','HEAD'],{cwd:ROOT,encoding:'utf8'}).split('\n').filter(Boolean);
  for (const f of changed) { try { asOf.set('/'+f, execFileSync('git',['show',`HEAD:chicago/4d/${f}`],{cwd:ROOT})); } catch { asOf.set('/'+f,null); } }
  // the published mirror paths (data/humans/web -> assets/humans/web)
  for (const [k,v] of [...asOf]) if (k.startsWith('/assets/')) asOf.set(k.replace('/assets/','/data/'), v);
}
const TYPES={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.ktx2':'image/ktx2','.svg':'image/svg+xml','.wasm':'application/wasm','.woff2':'font/woff2','.bin':'application/octet-stream'};
const seen=new Set();
const server=http.createServer((req,res)=>{
  const url=decodeURIComponent(req.url.split('?')[0]);
  if (/pike|shipman|persons|historical|streets/.test(url)) seen.add(url);
  if (asOf.has(url)) { const b=asOf.get(url); res.writeHead(b?200:404,{'content-type':TYPES[path.extname(url)]||'application/octet-stream'}); res.end(b??''); return; }
  let file=path.join(ROOT,url);
  if (fs.existsSync(file)&&fs.statSync(file).isDirectory()) file=path.join(file,'index.html');
  if (!file.startsWith(ROOT)||!fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200,{'content-type':TYPES[path.extname(file)]||'application/octet-stream'}); fs.createReadStream(file).pipe(res);
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const origin=`http://127.0.0.1:${server.address().port}`;
const browser=await chromium.launch({args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for (const [vp,opts] of [['desktop',{viewport:{width:1280,height:800},deviceScaleFactor:1}],['phone',{viewport:{width:390,height:780},isMobile:true,hasTouch:true,deviceScaleFactor:2}]]) {
  const ctx=await browser.newContext(opts); const page=await ctx.newPage(); const errors=[];
  page.on('pageerror',e=>errors.push(e.message)); page.setDefaultTimeout(600_000);
  await page.goto(`${origin}/renderers/web/index.html?year=1904`);
  await page.waitForFunction(()=>window.__chicago4d?.ready===true,null,{timeout:900_000,polling:1000});
  await page.waitForFunction(async()=>{const w=window.__chicago4d.welcome; if(w?.state!=='world') await w?.enter?.('spawn'); return window.__chicago4d.welcome?.state==='world';},null,{timeout:120_000,polling:1000});
  await page.waitForFunction(() => {
    const w = document.getElementById('welcome');
    const up = w && !w.hidden && (w.checkVisibility?.() ?? true);
    if (up) document.getElementById('home-roam')?.click();
    return !up && !document.getElementById('gate')?.checkVisibility?.();
  }, null, { timeout: 120_000, polling: 1500 }).catch(() => {});
  await page.waitForTimeout(3000);
  await page.evaluate(() => document.exitPointerLock?.());
  for (const id of ['pa1904_pike_eugene_s','pa1904_shipman_daniel_b']) {
    await page.evaluate(async(id)=>{ await window.__chicago4d.people.open(id); },id);
    await page.waitForTimeout(4000);
    await page.waitForFunction(()=>[...document.querySelectorAll('.insp-person-likeness')].some(e=>e.checkVisibility?.()),null,{timeout:20000}).catch(()=>{});
    const info=await page.evaluate(()=>{ const s=[...document.querySelectorAll('.insp-person-likeness')].filter(e=>e.checkVisibility?.()).pop(); if(!s) return 'no likeness'; s.scrollIntoView({block:'start'}); for (const i of s.querySelectorAll('img')) i.loading='eager'; return [...s.querySelectorAll('img')].map(i=>i.src).join(' '); });
    console.log(info);
    await page.waitForFunction(()=>{ const s=[...document.querySelectorAll('.insp-person-likeness')].filter(e=>e.checkVisibility?.()).pop(); return !s || [...s.querySelectorAll('img')].every(i=>i.complete&&i.naturalWidth); },null,{timeout:30000}).catch(()=>{});
    await page.waitForTimeout(1000);
    await page.screenshot({path:`${out}/${id}-${vp}-${label}.png`});
    console.log(vp,id,'shot', errors.length?errors:'');
  }
  await ctx.close();
}
console.log([...seen].join('\n'));
await browser.close(); server.close();
