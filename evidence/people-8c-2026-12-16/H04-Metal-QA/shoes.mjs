import {open} from './platform.mjs';
import {readFileSync,writeFileSync,mkdirSync,statSync,createReadStream,readdirSync,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {createServer} from 'node:http';
import {once} from 'node:events';
import assert from 'node:assert/strict';
const dir=fileURLToPath(new URL('.',import.meta.url));
const root=process.cwd(),start=Date.now();
const mime={html:'text/html',js:'text/javascript',mjs:'text/javascript',json:'application/json',webp:'image/webp',png:'image/png',jpg:'image/jpeg',glb:'model/gltf-binary',wasm:'application/wasm'};
const server=createServer((req,res)=>{
  try{
    const name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
    const file=path.resolve(root,'.'+name);
    if(!file.startsWith(root+path.sep)||!/^\/(tools|data|assets|renderers)\//.test(name))throw Error();
    const stat=statSync(file);if(!stat.isFile())throw Error();
    res.writeHead(200,{'Content-Length':stat.size,'Content-Type':mime[path.extname(file).slice(1)]||'application/octet-stream'});
    createReadStream(file).on('error',e=>res.destroy(e)).pipe(res);
  }catch{res.writeHead(404);res.end()}
});
server.listen(0,'127.0.0.1');await once(server,'listening');
const {browser,page,meta}=await open('metal',800,460);
console.log(JSON.stringify(meta).slice(0,300));
let errors=[];
page.on('pageerror',e=>errors.push(String(e)));
page.on('response',r=>{ if(r.status()>=400)errors.push([r.status(),r.url()]) });
await page.addInitScript(()=>{
  window.shots=[];window.pictures=[];
  const read=()=>{
    const s=window.__strip;
    if(s?.clock>=.74&&s?.renderer&&s.clock!==window.shots.at(-1)?.t){
      const t=performance.now(),hud=document.querySelector('#hud').textContent;
      const c=s.renderer.domElement;
      window.shots.push({t:s.clock,ms:t,hud});
      window.pictures.push(c.toDataURL('image/jpeg',.95).split(',')[1]);
    }
    requestAnimationFrame(read)
  };requestAnimationFrame(read);
});
const names={john:'glessner_john_j_1904',mary:'reynolds_mary_1904_maid',toddler:'child_toddler_1904',patrick:'mahoney_patrick_1835',girl:'teen_girl_1904',boy:'child_boy_1812'};
for(const file of readdirSync(path.join(dir,'../final'))) if(file.endsWith('-30.json')){
 const asset=file.slice(0,-8);
 if(!Object.values(names).includes(asset))names[asset]=asset;
}
const selected=process.argv.slice(2);
const tasks=['mary'];
try{
 for(const key of tasks)for(const hz of [30,60,120]){
  if(new Date().toLocaleTimeString('en-GB',{timeZone:'America/Chicago',hour12:false}) >'12:32:15')break;
  if(existsSync(path.join(dir,'shoe-only/'+key+'-'+hz,'complete.txt')))continue;
  if((Date.now()-start)>2100000)break;
  try{
  errors=[];
  const asset=names[key],file='shoe-only/'+key+'-'+hz,out=path.join(dir,file);
  const ref=JSON.parse(readFileSync(path.join(dir,'../final',asset+'-'+hz+'.json')));
  const url=new URL(ref.review[0]?.replay??("http://127.0.0.1:3444/tools/human_walk_strip.html?asset="+asset+"&side=l&lod=0&prints=0&manual=1&contacts=1&reviewHz="+hz+"&zoom=2.6&aimy=0.25"));
  url.port=server.address().port;url.searchParams.set('hide','^(?!.*closed_shoes)');url.searchParams.set('from','.8');url.searchParams.set('to','4.2');
  console.log(new Date().toISOString(),file,url.href);
  mkdirSync(out,{recursive:true});
  await page.goto(url.href,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.__strip?.error||window.__strip?.clock>=4.199999,null,{timeout:42000});
  await page.waitForTimeout(120);
  const data=await page.evaluate(()=>{
   const s=window.__strip;if(s.error)throw Error(s.error);const gl=s.renderer.getContext(),e=gl.getExtension('WEBGL_debug_renderer_info');
   return {gpu:gl.getParameter(e.UNMASKED_RENDERER_WEBGL),glError:gl.getError(),shots:window.shots,trace:s.contacts(3.4,true),visible:document.visibilityState};
  });
  assert(data.gpu.includes('Metal Renderer: Apple M5 Max'),data.gpu);
  writeFileSync(path.join(out,'measurement.json'),JSON.stringify({...data,errors,meta,url:url.href}));
  const actual=new Map(data.trace.frames.map(x=>[Math.round(x.t*hz),x]));
  let maxPhase=0,maxContactMM=0,maxPositionMM=0,classificationMismatch=0;
  for(const row of ref.frames){
   const got=actual.get(Math.round(row.t*hz));assert(got,'missing '+row.t);
   for(const side of ['l','r']){
    const x=row[side],y=got[side];
    maxPhase=Math.max(maxPhase,Math.abs(x.cycle-y.cycle));
    maxContactMM=Math.max(maxContactMM,Math.abs(x.travel_m-y.travel_m)*1000);
    for(const part of ['heel','toe','sole'])maxPositionMM=Math.max(maxPositionMM,Math.abs(x.lowest[part].x-y.lowest[part].x)*1000,Math.abs(x.lowest[part].y-y.lowest[part].y)*1000);
    if(x.interval!==y.interval)classificationMismatch++;
   }
  }
  const seen=data.shots.filter(f=>f.t>=.999999&&f.t<=4.000001);
  const intervals=seen.slice(1).map((x,i)=>x.ms-seen[i].ms).sort((a,b)=>a-b);
  const duration=(seen.at(-1).ms-seen[0].ms)/1000;
  const summary={asset,hz,gpu:data.gpu,glError:data.glError,visibility:data.visible,frames:seen.length,elapsedSeconds:duration,speed:3/duration,medianMs:intervals[Math.floor(intervals.length*.5)],maxMs:intervals.at(-1),maxPhase,maxContactMM,maxPositionMM,classificationMismatch,errors,sourceEvents:ref.review.length};
  console.log('summary',JSON.stringify(summary));
  writeFileSync(path.join(out,'summary.json'),JSON.stringify(summary,null,2));
  await page.screenshot({path:path.join(out,'hud.png')});
  const first=data.shots.indexOf(seen[0]),last=first+seen.length;
  for(let i=first;i<last;i+=24){
    const images=await page.evaluate(([i,j])=>window.pictures.slice(i,j),[i,Math.min(i+24,last)]);
    images.forEach((im,k)=>writeFileSync(path.join(out,String(i-first+k).padStart(4,'0')+'.jpg'),Buffer.from(im,'base64')));
  }
  for(const [key,view] of [['t','three-quarter'],['f','front'],['s','side']]) {
   await page.keyboard.press(key);
   const hud=await page.locator('#hud').innerText();
   assert(hud.includes(view),hud);
   if(file==='john-60')await page.screenshot({path:path.join(out,view+'.png')});
  }
  writeFileSync(path.join(out,'complete.txt'),JSON.stringify({status:'captured',controls:['side','three-quarter','front','side']}));
  console.log('controls passed',file);
  }catch(err){console.log('CAUGHT',key,hz,String(err).slice(0,200));if(page.isClosed())throw err;}

 }
}finally{await browser.close();server.close();}
