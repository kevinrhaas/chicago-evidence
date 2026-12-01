// T-3932 actual published-app review. Observational hooks only; no replacement actor/renderer.
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
const args = Object.fromEntries(process.argv.slice(2).map(s => {const i=s.indexOf('=');return [s.slice(0,i),s.slice(i+1)];}));
if (!args.source || !args.site || !args.tree) throw Error('Pass source=<4d> site=<frozen-site-root> tree=<candidate-tree>');
const SOURCE=path.resolve(args.source), SITE=path.resolve(args.site), OUT=path.resolve(args.out??'work/t3932-photo-ui/qa/output');
const TOWN_HELPER='/workspace/work/photo-template-town/chicago/4d/work/t3933-town/qa/town-photo-proof.mjs';
const {captureTownPhoto}=await import(pathToFileURL(TOWN_HELPER));
const packages=[['sarah',args.sarah??'/workspace/work/photo-template-producer/chicago/4d/work/photo-template/sarah.chicagoface.json'],
  ['dorothy',args.dorothy??'/workspace/work/photo-template-producer/chicago/4d/work/photo-template/dorothy-native-fit.chicagoface.json']];
const digest=b=>createHash('sha256').update(b).digest('hex');
const git=(...a)=>execFileSync('git',a,{cwd:SOURCE,encoding:'utf8'}).trim();
await mkdir(OUT,{recursive:true});
const names=new Set(['main.js','photo-template.js','visitor-person.js','person-creator.js','person-portrait.js','person-settings.js',
  ...(await readdir(path.join(SOURCE,'renderers/web/js'))).filter(n=>/^human.*\.js$/.test(n)),
  ...(await readdir(path.join(SOURCE,'renderers/web/js'))).filter(n=>/photo.*preview/.test(n))]);
const modules={};
for(const n of names){const source=digest(await readFile(path.join(SOURCE,'renderers/web/js',n))),published=digest(await readFile(path.join(SITE,'4d/walk/js',n)));
  if(source!==published)throw Error('Source/publication mismatch '+n);modules[n]={source,published};}
const inputs=[];
for(const [label,file]of packages){const raw=await readFile(file),p=JSON.parse(raw);inputs.push({label,file,raw,id:p.sha256,bytes:raw.length,sha256:digest(raw),manifest:JSON.parse(p.manifest)});}
const report={candidateTree:args.tree,sourceHead:git('rev-parse','HEAD'),sourceHeadTree:git('rev-parse','HEAD^{tree}'),
  uncommittedCandidate:true,build:JSON.parse(await readFile(path.join(SITE,'4d/build.json'),'utf8')),startedAt:new Date().toISOString(),
  modules,packageMetadata:inputs.map(({label,id,bytes,sha256,manifest:m})=>({label,id,bytes,sha256,sex:m.sex,base_body:m.base_body,reference_age:m.reference_age,
    provenance:m.provenance,quality:m.quality,skinSizes:Object.fromEntries(Object.entries(m.skins).map(([k,v])=>[k,v.size_px]))})),
  observations:[],captures:[],townProofs:[],errors:{page:[],console:[],webgl:[],http:[],requests:[]},servedModules:{},checks:{},failures:[],
  limits:['Actual app renderer, native visitorActor/person-portrait and published assets; no studio substitution or private-original upload.',
    'The null-target screen-render hook installs when main exposes API.renderer during startup, before api.ready can be true; render-target calls remain native. After ready, the native animation loop is explicitly stopped for bounded review.',
    'Scene/routine clocks are diagnostically held; this is appearance and lifetime proof, not a hardware frame-rate measurement.',
    'Package bytes and original reference pictures are excluded from public output; only source metadata and actual app screenshots are recorded.',
    'Private-geometry byte counters sum referenced buffers per owned geometry and can include shared source buffers; they are lifecycle estimates, not incremental CPU/GPU allocations.',
    'Global object-URL observations can include native worker/transcoder blobs; vault.active_urls and importedLikenessStats isolate the fitted-face lifetime.']};
const save=async()=>writeFile(path.join(OUT,'proof.json'),JSON.stringify(report,null,2)+'\n');
const types={'.html':'text/html','.js':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.wasm':'application/wasm','.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.webp':'image/webp','.ktx2':'image/ktx2','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2'};
const server=createServer(async(req,res)=>{const p=decodeURIComponent(new URL(req.url,'http://local').pathname);const file=path.resolve(SITE,'.'+p+(p.endsWith('/')?'index.html':''));
 if(!file.startsWith(SITE+path.sep)){res.writeHead(403).end();return;}try{const b=await readFile(file);res.writeHead(200,{'content-type':types[path.extname(file)]??'application/octet-stream','cache-control':'no-cache'}).end(b);}catch{res.writeHead(404).end();}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const origin='http://127.0.0.1:'+server.address().port+'/4d/';report.origin=origin;
const browser=await chromium.launch({headless:true,executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info']});
let context,page,profile;
async function observePage(p){
 p.setDefaultTimeout(180000);
 p.on('pageerror',e=>{report.errors.page.push({profile,error:e.stack??e.message});console.error('PAGE_ERROR',e.stack??e.message);});
 p.on('console',m=>{if(m.type()==='error')report.errors.console.push({profile,text:m.text()});if(/THREE.WebGLProgram|Shader Error|INVALID_OPERATION|CONTEXT_LOST/.test(m.text()))report.errors.webgl.push({profile,text:m.text()});});
 p.on('requestfailed',r=>report.errors.requests.push({profile,url:r.url(),error:r.failure()?.errorText}));
 p.on('response',async r=>{if(r.status()>=400)report.errors.http.push({profile,url:r.url(),status:r.status()});const n=new URL(r.url()).pathname.split('/').at(-1);
  if(r.status()===200&&modules[n])try{report.servedModules[n]=digest(await r.body());}catch{}});
 await p.addInitScript(()=>{
  if(navigator.maxTouchPoints>0)localStorage.removeItem('chicago4d.settings');else localStorage.setItem('chicago4d.settings',JSON.stringify({detail:'balanced'}));
  const state=window.__photoReview={actors:new Map(),events:[],createdUrls:[],revokedUrls:[],privateGeometryCreated:0,privateGeometryDisposed:0,privateGeometryBytesCreated:0,privateGeometryBytesDisposed:0,paints:[],rendererHookInstallations:[]};
  const made=new WeakSet(),bytesOf=g=>{const a=new Set();for(const x of Object.values(g.attributes??{}))if(x?.array?.buffer)a.add(x.array.buffer);if(g.index?.array?.buffer)a.add(g.index.array.buffer);for(const xs of Object.values(g.morphAttributes??{}))for(const x of xs)if(x?.array?.buffer)a.add(x.array.buffer);return [...a].reduce((n,b)=>n+b.byteLength,0);};
  const create=URL.createObjectURL.bind(URL),revoke=URL.revokeObjectURL.bind(URL);
  URL.createObjectURL=b=>{const u=create(b);state.createdUrls.push(u);return u;};URL.revokeObjectURL=u=>{state.revokedUrls.push(u);return revoke(u);};
  let api; const originalRenders=new WeakMap();
  Object.defineProperty(window,'__chicago4d',{configurable:true,get:()=>api,set(value){api=value;let renderer=value.renderer;
   Object.defineProperty(value,'renderer',{configurable:true,enumerable:true,get:()=>renderer,set(next){renderer=next;if(!next)return;const prior=originalRenders.get(next);if(prior){window.__photoNativeRender=prior;return;}
    state.rendererHookInstallations.push({at_ms:performance.now(),apiReady:!!api?.ready});
    const nativeRender=next.render.bind(next);originalRenders.set(next,nativeRender);window.__photoNativeRender=nativeRender;
    next.render=(scene,camera)=>{
     if(!next.getRenderTarget())return camera?.updateMatrixWorld?.();
     const result=nativeRender(scene,camera),figures=[];
     for(const [id,ref]of state.actors){const actor=ref.deref();if(!actor||actor.disposed||!scene.getObjectById(actor.root.id))continue;
      const row=actor.appearanceRecord,images=[];actor.root.traverse(m=>{if(!m.isMesh)return;const u=next.properties.get(m.material)?.uniforms;
       for(const n of ['chiLike','chiLikeFront']){const t=u?.[n]?.value;if(t)images.push({uniform:n,width:t.image?.width??0,height:t.image?.height??0,loaded:!!t.image});}});
      figures.push({id,photo:row?.photo_template??null,tier:row?.photo_template_tier??null,variationHeight:actor.variation?.height??null,bodyScale:actor.body?.scene.scale.toArray(),images});
     }
     if(figures.length){state.paints.push({at_ms:performance.now(),figures});if(state.paints.length>100)state.paints.shift();}
     return result;
    };}});if(renderer)value.renderer=renderer;
   void import(new URL('./js/humans.js',location.href).href).then(({HumanActor})=>{const show=HumanActor.prototype.show;
    HumanActor.prototype.show=function(next){const result=show.call(this,next);if(String(this.id).startsWith('visitor:')){
      state.actors.set(this.id,new WeakRef(this));const r=this.appearanceRecord;
      state.events.push({kind:'actor-shown',at_ms:performance.now(),id:this.id,lod:next?.lod,photo:r?.photo_template??null,tier:r?.photo_template_tier??null,disposed:!!this.disposed});
      for(const g of next?.scene?.userData?.chiPrivatePhotoGeometries??[]){if(made.has(g))continue;made.add(g);const bytes=bytesOf(g);state.privateGeometryCreated++;state.privateGeometryBytesCreated+=bytes;
       let freed=false;g.addEventListener('dispose',()=>{if(freed)return;freed=true;state.privateGeometryDisposed++;state.privateGeometryBytesDisposed+=bytes;});}
     }return result;};});}});
 });
}
async function boot(phone,reload=false){
 profile=phone?'fresh-touch-phone':'desktop';
 if(!reload){if(context)await context.close();context=await browser.newContext({viewport:phone?{width:390,height:780}:{width:1280,height:800},deviceScaleFactor:1,isMobile:phone,hasTouch:phone});page=await context.newPage();await observePage(page);}
 console.log('BOOT',profile,reload?'reload':'fresh');
 await page.goto(origin+'walk/?year=1904&warm=0&firstupload=0',{waitUntil:'domcontentloaded',timeout:180000});
 const bootPage=page,progress=[],bootStarted=Date.now();let probing=false;
 const timer=setInterval(async()=>{if(probing)return;probing=true;try{const state=await bootPage.evaluate(()=>{const a=window.__chicago4d;return {ready:!!a?.ready,error:a?.error??null,phase:a?.boot?.phases?.filter(p=>p.startedAt!==null&&p.endedAt===null).map(p=>({id:p.id,label:p.label,unitsDone:p.unitsDone,units:p.units}))??[],hook:window.__photoReview?.rendererHookInstallations??[]};});progress.push({at:new Date().toISOString(),elapsed_ms:Date.now()-bootStarted,...state});console.log('BOOT_PROGRESS',profile,JSON.stringify(progress.at(-1)));await writeFile(path.join(OUT,'boot-'+profile+'-'+(reload?'reload':'fresh')+'.json'),JSON.stringify(progress,null,2)+'\n');}catch(error){console.log('BOOT_PROBE',String(error));}finally{probing=false;}},30000);
 try{await page.waitForFunction(()=>window.__chicago4d?.ready,null,{timeout:600000});}finally{clearInterval(timer);}

 await page.waitForFunction(()=>window.__chicago4d?.personSettings&&window.__chicago4d?.welcome?.state==='welcome',null,{timeout:120000});
 await page.evaluate(()=>document.getElementById('home-roam').click());await page.waitForFunction(()=>window.__chicago4d.welcome.state==='world',null,{timeout:120000});
 await page.evaluate(()=>{const a=window.__chicago4d;a.renderer.setAnimationLoop(null);a.navigator.dock();document.exitPointerLock?.();a.setTravelMode('instantly');a.setAnimationHold(true);window.__photoNativeRender(a.scene3d,a.camera);});
 report.observations.push({kind:'boot',reload,profile,...await page.evaluate(()=>{const a=window.__chicago4d;return{detail:a.detail,bootDetail:a.bootDetail,touch:navigator.maxTouchPoints,viewport:[innerWidth,innerHeight],
  rendererHookInstallations:window.__photoReview.rendererHookInstallations,photo:a.person.photoTemplate,pool:a.humans.expressionStats,scene:a.scene?.id,actorCount:a.humans.actors.length,cloth:a.humans.assets.cloth};})});
 await save();console.log('READY',profile,reload);
}
async function openFace(){await page.evaluate(()=>window.__chicago4d.personSettings.openCreator('face'));await page.waitForSelector('dialog.person-creator[open]');await page.click('.pc-seg [data-frame="face"]');await settle();}
async function settle(){await page.evaluate(async()=>{const a=window.__chicago4d;await a.personSettings.creator.settle();await a.person.preparePhotoTemplate(a.humans.tier);await a.personSettings.creator.settle();});}
async function finishNativeTurn(turn=0){await page.evaluate(async turn=>{const a=window.__chicago4d;await a.personPortrait.turnTo(document.querySelector('.pc-view'),{year:'1904',turn,frame:'face'});},turn);}
async function snapshot(label){await settle();return page.evaluate(async label=>{
 const a=window.__chicago4d,s=window.__photoReview,skin=await import('./js/human-skin.js');await skin.likenessSheetsReady();
 const actual=[];
 for(const[id,ref]of s.actors){const x=ref.deref();if(!x||x.disposed||!x.body)continue;const row=x.appearanceRecord,geometries=[],images=[];
  x.root.traverse(m=>{if(!m.isMesh)return;const name=m.material?.name??'';if(/^skin($|__)/.test(name)){
   const p=m.geometry.attributes.position?.array;let h=2166136261;if(p){const bytes=new Uint8Array(p.buffer,p.byteOffset,p.byteLength);for(const b of bytes){h^=b;h=Math.imul(h,16777619);}}
   geometries.push({mesh:m.name,uuid:m.geometry.uuid,vertices:m.geometry.attributes.position?.count,positionHash:(h>>>0).toString(16),private:!!x.body.scene.userData.chiPrivatePhoto});
   const u=a.renderer.properties.get(m.material)?.uniforms;for(const n of ['chiLike','chiLikeFront']){const t=u?.[n]?.value;if(t)images.push({uniform:n,width:t.image?.width??0,height:t.image?.height??0,loaded:!!t.image});}
  }});
  actual.push({id,lod:x.lod,photo:row?.photo_template??null,tier:row?.photo_template_tier??null,asset:x.instance.appearance.asset_id,recordAge:row?.age?.years,geometries,images,
   faceValues:row?.face?.values??null,referenceBuild:row?.face?.build??null,variationHeight:x.variation?.height??null,bodyScale:x.body.scene.scale.toArray()});
 }
 const person=a.person,c=person.choice,recordYears=Object.fromEntries(person.catalog.years.map(y=>{const r=person.record(y);return[y,{asset:person.asset(y),scene:r.scene,sex:r.sex,
  photo:r.photo_template??null,tier:r.photo_template_tier??null,age:r.age.years,skinSize:r.skin?.size_px??null,skinOf:r.skin_of??null,face:r.face?.values??null,build:r.looks.build??null,
  pickedFace:r.looks.face_pick,chosenComplexion:r.looks.complexion??null,chosenEyes:r.looks.eyes??null,dress:r.dress??null}];}));
 return{label,profile:innerWidth<700?'phone':'desktop',detail:a.detail,humansTier:a.humans.tier,photo:person.photoTemplate,status:person.photoStatus,
  choice:c,choiceBytes:JSON.stringify(c).length,choiceHasImageData:/blob:|data:|nose_width|base64/.test(JSON.stringify(c)),recordYears,actual,
  pool:a.humans.expressionStats,portrait:a.personPortrait.stats(),vault:person.photoVault?.stats(),likeness:skin.importedLikenessStats(),
  urls:{created:s.createdUrls.length,revoked:s.revokedUrls.length,live:s.createdUrls.filter(u=>!s.revokedUrls.includes(u)).length},
  privateGeometry:{created:s.privateGeometryCreated,disposed:s.privateGeometryDisposed,live:s.privateGeometryCreated-s.privateGeometryDisposed,
   bytesCreated:s.privateGeometryBytesCreated,bytesDisposed:s.privateGeometryBytesDisposed,liveBytes:s.privateGeometryBytesCreated-s.privateGeometryBytesDisposed},
  events:s.events,portraitPaints:s.paints,renderer:{calls:a.renderer.info.render.calls,geometries:a.renderer.info.memory.geometries,textures:a.renderer.info.memory.textures,programs:a.renderer.info.programs.length,
   programErrors:a.renderer.info.programs.filter(p=>p.diagnostics&&!p.diagnostics.runnable).length,contextLost:a.renderer.getContext().isContextLost()},diagnostics:{nativeWorldScreenDrawHeld:true,nativeOffscreenPortraitDrawUnchanged:true,nativeClocksHeld:true}};
 },label);}
async function capture(label){const data=await snapshot(label);const file=label+'.png';await page.screenshot({path:path.join(OUT,file)});const receipt={file,...data};report.captures.push(receipt);await save();console.log('CAPTURE',label,JSON.stringify({detail:data.detail,photo:data.photo?.id,vault:data.vault,likeness:data.likeness,geometry:data.privateGeometry}));return receipt;}
async function capturePortraitYear(year){
 await settle();
 await page.evaluate(async year=>{const a=window.__chicago4d,canvas=document.querySelector('.pc-view');
  if(!await a.personPortrait.draw(canvas,{year,frame:'face',turn:0}))throw Error('Native period portrait did not draw '+year);
  const caption=document.createElement('span');caption.id='photo-review-year';caption.textContent='Native portrait: '+year+' outfit · 1904 review context';
  Object.assign(caption.style,{fontSize:'12px',marginLeft:'12px',color:'var(--ink)'});document.querySelector('.pc-head').append(caption);
 },year);
 const result=await capture('desktop-sarah-balanced-portrait-'+year);
 result.nativePortraitYear=year;result.hostTownYear='1904';result.diagnostics.portraitYearReviewInside1904=true;
 await save();await page.evaluate(()=>document.getElementById('photo-review-year')?.remove());return result;
}
async function townProof(profile){
 try{report.townProofs.push(await captureTownPhoto({page,out:OUT,profile,renderName:'__photoNativeRender'}));}
 catch(error){
  const file=path.join(OUT,'town-'+profile+'.json');let receipt;
  try{receipt=JSON.parse(await readFile(file,'utf8'));report.townProofs.push(receipt);}catch{}
  report.failures.push('town-'+profile+': '+String(error));
  if(!receipt?.cleanup?.creatorReturned||!receipt?.cleanup?.noTownOverlay)throw error;
 }
 await save();
}
async function importFile(input){await page.click('.pc-tab[data-tab="face"]');await page.locator('input[type=file]').setInputFiles(input.file);await page.waitForSelector('[data-photo-id="'+input.id+'"]');await page.waitForFunction(()=>!document.querySelector('[data-photo-action="import"]').disabled);}
async function useFile(input){await page.click('[data-photo-id="'+input.id+'"]');await page.click('[data-photo-action="use"]');await page.waitForFunction(id=>window.__chicago4d.person.photoTemplate?.id===id&&window.__chicago4d.person.photoTemplate?.state==='ready',input.id);await settle();}
async function removeAll(){for(const input of inputs){const b=page.locator('[data-photo-id="'+input.id+'"]');if(!await b.count())continue;await b.click();await page.click('[data-photo-action="remove"]');await page.waitForFunction(id=>!document.querySelector('[data-photo-id="'+id+'"]'),input.id);}await page.evaluate(async()=>{const a=window.__chicago4d;await a.personPortrait.forget();});}
try{
 await boot(false);await openFace();const before=await capture('desktop-library-before');
 await importFile(inputs[0]);report.checks.defaultBodyRefuses=await page.locator('[data-photo-action=use]').isDisabled();await capture('desktop-import-body-refusal');
 await page.click('.pc-tab[data-tab=body]');await page.click('.pc-tile[title="Style 2"]');await page.click('.pc-tab[data-tab=face]');
 await page.click('[data-photo-action=preview]');await page.waitForFunction(()=>document.querySelector('[data-photo-status]')?.textContent.includes('Preview only'));await capture('desktop-sarah-preview-front');
 await page.click('[data-view=side]');await page.waitForTimeout(450);await capture('desktop-sarah-preview-side');
 await useFile(inputs[0]);await page.click('[data-view=front]');await page.waitForTimeout(450);await finishNativeTurn(0);const sarah=await capture('desktop-sarah-balanced-use');
 await townProof('desktop');
 for(const year of ['1812','1835','1871'])await capturePortraitYear(year);
 await page.evaluate(()=>window.__chicago4d.personPortrait.draw(document.querySelector('.pc-view'),{year:'1904',frame:'face',turn:0}));
 await page.evaluate(()=>window.__chicago4d.setDetail('full'));await settle();await capture('desktop-sarah-full-use');
 await page.evaluate(()=>window.__chicago4d.setDetail('balanced'));await settle();
 await importFile(inputs[1]);await page.click('[data-photo-action=preview]');await page.waitForFunction(()=>document.querySelector('[data-photo-status]')?.textContent.includes('Preview only'));await capture('desktop-dorothy-preview-front');
 await useFile(inputs[1]);const dorothy=await capture('desktop-dorothy-balanced-use');
 report.checks.distinctFittedGeometry=JSON.stringify(sarah.actual.flatMap(x=>x.geometries.map(g=>g.positionHash)))!==JSON.stringify(dorothy.actual.flatMap(x=>x.geometries.map(g=>g.positionHash)));
 await page.evaluate(()=>window.__chicago4d.personSettings.creator.close());
 await boot(false,true);await openFace();const reloaded=await capture('desktop-dorothy-reloaded');report.checks.reloadHydrates=reloaded.photo?.id===inputs[1].id&&reloaded.photo?.state==='ready';
 await removeAll();const cleared=await capture('desktop-removed');report.checks.desktopRetired=cleared.vault.active_urls===0&&cleared.likeness.sheets===0&&cleared.privateGeometry.live===0;
 await boot(true);report.checks.phoneDefaultLight=report.observations.at(-1).bootDetail==='light'&&report.observations.at(-1).pool.bytes===0;await openFace();await capture('phone-default-light-library');
 await importFile(inputs[0]);await page.click('.pc-tab[data-tab=body]');await page.click('.pc-tile[title="Style 2"]');await page.click('.pc-tab[data-tab=face]');await useFile(inputs[0]);
 const phone=await capture('phone-sarah-light-use');await townProof('phone');report.checks.phoneOnlyLight=phone.photo.tier==='light'&&Object.values(phone.recordYears).every(r=>r.tier==='light'&&Math.max(...r.skinSize)<=256);
 await removeAll();const phoneClear=await capture('phone-removed');report.checks.phoneRetired=phoneClear.vault.active_urls===0&&phoneClear.likeness.sheets===0&&phoneClear.privateGeometry.live===0;
 report.checks.fittedMapsLoaded=report.captures.filter(c=>c.photo?.state==='ready').every(c=>c.portraitPaints.some(p=>p.figures.some(x=>x.photo===c.photo.id&&x.tier===c.photo.tier&&x.images.length>0&&x.images.every(i=>i.loaded&&i.width>0&&i.height>0))));
 report.checks.previewMapsLoaded=report.captures.filter(c=>c.label.includes('-preview-')).every(c=>c.portraitPaints.some(p=>p.figures.some(x=>x.photo===inputs.find(i=>c.label.includes(i.label))?.id&&x.images.length>0&&x.images.every(i=>i.loaded))));
 report.checks.periodPortraitsLoaded=['1812','1835','1871'].every(year=>report.captures.some(c=>c.nativePortraitYear===year&&c.actual.some(a=>a.id==='visitor:portrait:'+year&&a.photo===inputs[0].id&&a.images.some(i=>i.loaded&&i.width>0))));
 report.checks.allFourYearRecords=report.captures.filter(c=>c.photo?.state==='ready').every(c=>Object.keys(c.recordYears).length===4&&Object.values(c.recordYears).every(r=>r.photo===c.photo.id&&r.tier===c.photo.tier&&r.sex==='female'&&r.age===c.photo.reference_age));
 report.checks.townActualProofs=report.townProofs.length===2&&report.townProofs.every(p=>!p.failure&&Object.values(p.checks).every(Boolean));
 report.checks.noImageBytesInChoice=report.captures.every(c=>!c.choiceHasImageData);
 report.checks.noPageOrWebGLErrors=report.errors.page.length===0&&report.errors.webgl.length===0;
 report.checks.noLocalHTTPFailures=report.errors.http.filter(e=>e.url.startsWith(origin)).length===0&&report.errors.requests.filter(e=>e.url.startsWith(origin)).length===0;
 report.checks.observedModulesMatch=Object.entries(report.servedModules).every(([n,h])=>h===modules[n].source);
 report.checks.requiredModulesObserved=['main.js','humans.js','human-skin.js','human-variation.js','photo-template.js','visitor-person.js','person-creator.js','person-portrait.js'].every(n=>report.servedModules[n]===modules[n].source);
 report.checks.sourceStayedFrozen=true;
 for(const [n,h]of Object.entries(modules))if(digest(await readFile(path.join(SOURCE,'renderers/web/js',n)))!==h.source)report.checks.sourceStayedFrozen=false;
 for(const[k,v]of Object.entries(report.checks))if(!v)report.failures.push(k);
 if(report.failures.length)process.exitCode=1;
}catch(error){report.failures.push(error.stack??String(error));console.error(error);process.exitCode=1;}
finally{report.finishedAt=new Date().toISOString();await save();await browser.close();await new Promise(r=>server.close(r));console.log('CLOSED',report.captures.length+report.townProofs.reduce((n,p)=>n+p.captures.length,0),'frames',report.failures.length,'failures');}
