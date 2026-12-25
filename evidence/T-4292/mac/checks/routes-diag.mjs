// One 60 s vsync trace per route and mode (Full, Ultra), plus toggle-back memory. node routes.mjs <year> <out>
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT='<repo>/chicago/4d'; const { chromium }=createRequire(ROOT+'/tools/x.mjs')('playwright');
const [year,OUT]=process.argv.slice(2), SEC=Number(process.env.SEC||60);
const R={ '1904':{anchor:'glessner_house',from:[1397,-3210],to:[1397,-3300]}, '1835':{anchor:'lake_at_canal',from:[-159.7,-108.4],to:[-60,-108.4]},
 '1812':{anchor:'first_fort_inside_gate',from:[1146,213.6],to:[1146,227]}, '1871':{anchor:'fire_court_house',from:[580,-408],pan:316.9,fire:'1871-10-09T01:30'} }[year];
const T={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.json':'application/json','.wasm':'application/wasm','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp'};
const srv=http.createServer((q,s)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));try{if(fs.statSync(f).isDirectory())f+='/index.html';s.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s);}catch{s.writeHead(404);s.end();}});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));
const b=await chromium.launch({headless:false,args:['--ignore-gpu-blocklist','--use-angle=metal','--window-size=1400,900']});
const ctx=await b.newContext({viewport:{width:1280,height:720},deviceScaleFactor:2});
await ctx.addInitScript(()=>{try{localStorage.setItem('chicago4d.settings',JSON.stringify({pacing:'fixed'}));}catch{}});
const p=await ctx.newPage();p.setDefaultTimeout(300000);const errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto(`http://127.0.0.1:${srv.address().port}/renderers/web/index.html?year=${year}&anchor=${R.anchor}`);
await p.waitForFunction(()=>window.__chicago4d?.ready===true);
await p.waitForFunction(()=>window.__chicago4d.welcome?.state==='welcome',null,{timeout:60000}).catch(()=>{});
const boot=await p.evaluate(async R=>{const a=__chicago4d;if(a.welcome.state!=='welcome')a.welcome.show();a.welcome.enter('spawn');document.exitPointerLock?.();await a.setDetail('full');a.setFly(false);if(R.fire)a.fire.set(R.fire);
 const gl=a.renderer.getContext(),d=gl.getExtension('WEBGL_debug_renderer_info');return{gpu:gl.getParameter(d.UNMASKED_RENDERER_WEBGL),welcome:a.welcome.state,eligible:a.ultraState.eligible,buffer:[gl.drawingBufferWidth,gl.drawingBufferHeight]};},R);
if(/swiftshader|software/i.test(boot.gpu))throw Error(boot.gpu);
await p.evaluate(async()=>{const M=await import('/renderers/web/js/photo-face-pages.js');const P=M.PhotoFacePages.prototype,f=P.flush;const D=window.__t4292={hist:{},histAll:{},series:[],flushes:0,t0:performance.now(),cur:null,need:0,prev:new Set()};
 P.flush=function(){try{const rs=[...this.requests.values()];const sharp=rs.filter(r=>r.distance<1000);const n=sharp.length;D.hist[n]=(D.hist[n]||0)+1;D.histAll[rs.length]=(D.histAll[rs.length]||0)+1;D.flushes++;
  const now=new Set(sharp.map(r=>r.key));let fresh=0;const T=performance.now();D.lastSharp??=new Map();D.gaps??=[];for(const k of now)if(!D.prev.has(k)&&!this.resident.has(k)){fresh++;const l=D.lastSharp.get(k);D.gaps.push(l==null?-1:+((T-l)/1000).toFixed(2));}for(const k of now)D.lastSharp.set(k,T);D.need+=fresh;D.prev=now;
  const sec=Math.floor((performance.now()-D.t0)/1000);if(!D.cur||D.cur.s!==sec){D.cur={s:sec,maxSharp:0,sumSharp:0,n:0,fresh:0,uploads:0,repeats:0,yaw:null,ultra:null};D.series.push(D.cur);}
  const c=D.cur;c.maxSharp=Math.max(c.maxSharp,n);c.sumSharp+=n;c.n++;c.fresh+=fresh;c.uploads=this.counts.uploads;c.repeats=this.counts.repeatUploads;c.yaw=+(__chicago4d.walker?.pose?.().yaw_deg??NaN).toFixed?.(1);c.ultra=__chicago4d.ultraState.on;}catch(e){D.err=String(e);}
  return f.apply(this,arguments);};});
 console.log(year,JSON.stringify(boot));
const mem=()=>p.evaluate(()=>{const a=__chicago4d,m=a.renderer.info.memory;return{ultra:a.ultraState.on,drawn:a.ultraState.drawn,targetBytes:a.ultraState.bytes,textures:m.textures,geometries:m.geometries,photo:a.photoFaces?.()??null};});
const run=(ultra,sec,record)=>p.evaluate(async([R,ultra,sec,record])=>{const a=__chicago4d;a.setUltra(ultra);const t0=performance.now();let last=null,iv=[],hidden=0;if(record)a.humans.measure();
 await new Promise(done=>{const f=t=>{const g=(t-t0)/1000;if(last!=null)iv.push(t-last);last=t;if(document.hidden)hidden++;
  if(R.pan!=null)a.walker.teleport({local_e:R.from[0],local_n:R.from[1],yaw_deg:R.pan+30*Math.sin(g/4),pitch_deg:0});
  else{const L=Math.hypot(R.to[0]-R.from[0],R.to[1]-R.from[1]);let k=(g*1.3/L)%2;const back=k>1;if(back)k=2-k;const y=Math.atan2(R.to[0]-R.from[0],R.to[1]-R.from[1])*180/Math.PI;a.walker.teleport({local_e:R.from[0]+(R.to[0]-R.from[0])*k,local_n:R.from[1]+(R.to[1]-R.from[1])*k,yaw_deg:y+(back?180:0),pitch_deg:-2});}
  g<sec?requestAnimationFrame(f):done();};requestAnimationFrame(f);});
 const s=[...iv].sort((x,y)=>x-y),q=z=>+s[Math.min(s.length-1,Math.floor(z*s.length))].toFixed(2);const rep=record?a.humans.timingReport():null;if(record)a.humans.measure(false);
 const g=a.motionGuard;return{ultra,frames:iv.length,fps:+(1000*iv.length/iv.reduce((x,y)=>x+y,0)).toFixed(1),p50:q(.5),p95:q(.95),p99:q(.99),max:s.at(-1).toFixed(1),over50:iv.filter(x=>x>50).length,hidden,people:rep,guard:{buffer:g.buffer,upscaled:g.upscaled,label:g.label,population:g.population,crowdStep:g.crowdStep},budget:a.peopleBudget?.id??null};},[R,ultra,sec,record]);
const out={year,boot,sec:SEC,date:new Date().toISOString(),runs:[],mem:[]};
await run(false,20,false);out.mem.push(['full',await mem()]);out.runs.push(await run(false,SEC,true));
await p.screenshot({path:`${OUT}/route-${year}-full.jpg`,type:'jpeg',quality:85});
await run(true,15,false);out.runs.push(await run(true,SEC,true));out.mem.push(['ultra',await mem()]);
await p.screenshot({path:`${OUT}/route-${year}-ultra.jpg`,type:'jpeg',quality:85});
await run(false,15,false);out.mem.push(['back',await mem()]);out.errors=errors;out.diag=await p.evaluate(()=>{const D=window.__t4292;return{hist:D.hist,histAll:D.histAll,flushes:D.flushes,need:D.need,err:D.err??null,series:D.series,gaps:D.gaps,distinct:D.lastSharp.size};});
fs.writeFileSync(`${OUT}/route-${year}.json`,JSON.stringify(out,null,1));
for(const r of out.runs)console.log(year,r.ultra?'ultra':'full',JSON.stringify({...r,people:r.people&&{...r.people,turns:undefined},guard:r.guard.population}).slice(0,1500));
console.log(year,'mem',JSON.stringify(out.mem),'errors',errors.length);await b.close();srv.close();
