// T-3932 actual published-app review. Observational hooks only; no replacement actor/renderer.
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { chromium } from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
const args = Object.fromEntries(process.argv.slice(2).map(s => {const i=s.indexOf('=');return [s.slice(0,i),s.slice(i+1)];}));
if (!args.source || !args.site || !args.tree) throw Error('Pass source=<4d> site=<frozen-site-root> tree=<candidate-tree>');
const SOURCE=path.resolve(args.source), SITE=path.resolve(args.site), OUT=path.resolve(args.out??'work/t3932-photo-ui/qa/output-r5-phone-face');
const packages=[['sarah',args.sarah??'/workspace/work/photo-template-producer/chicago/4d/work/photo-template/sarah.chicagoface.json']];
const digest=b=>createHash('sha256').update(b).digest('hex');
const git=(...a)=>execFileSync('git',a,{cwd:SOURCE,encoding:'utf8'}).trim();
try { if ((await readdir(OUT)).length) throw Error('Refusing to overwrite existing review output: '+OUT); }
catch (error) { if (error.code!=='ENOENT') throw error; }
await mkdir(OUT,{recursive:true});
const names=new Set(['main.js','photo-template.js','visitor-person.js','person-creator.js','person-portrait.js','person-settings.js',
  ...(await readdir(path.join(SOURCE,'renderers/web/js'))).filter(n=>/^human.*\.js$/.test(n)),
  ...(await readdir(path.join(SOURCE,'renderers/web/js'))).filter(n=>/photo.*preview/.test(n))]);
const modules={};
for(const n of names){const source=digest(await readFile(path.join(SOURCE,'renderers/web/js',n))),published=digest(await readFile(path.join(SITE,'4d/walk/js',n)));
  if(source!==published)throw Error('Source/publication mismatch '+n);modules[n]={source,published};}
const styles={};
for(const name of ['person-creator.css']){const source=digest(await readFile(path.join(SOURCE,'renderers/web/css',name))),published=digest(await readFile(path.join(SITE,'4d/walk/css',name)));if(source!==published)throw Error('Source/publication CSS mismatch '+name);styles[name]={source,published};}
const inputs=[];
for(const [label,file]of packages){const raw=await readFile(file),p=JSON.parse(raw);inputs.push({label,file,raw,id:p.sha256,bytes:raw.length,sha256:digest(raw),manifest:JSON.parse(p.manifest)});}
const report={reviewPass:'R5-real-file-input-use-remove-face-frame',candidateTree:args.tree,sourceHead:git('rev-parse','HEAD'),sourceHeadTree:git('rev-parse','HEAD^{tree}'),
  uncommittedCandidate:args.tree!==git('rev-parse','HEAD^{tree}'),orchestrator:{pid:process.pid,node:process.version,platform:process.platform,arch:process.arch},build:JSON.parse(await readFile(path.join(SITE,'4d/build.json'),'utf8')),startedAt:new Date().toISOString(),
  modules,styles,servedStyles:{},packageMetadata:inputs.map(({label,id,bytes,sha256,manifest:m})=>({label,id,bytes,sha256,sex:m.sex,base_body:m.base_body,reference_age:m.reference_age,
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
report.browserVersion=browser.version();
let context,page,profile;
async function observePage(p){
 p.setDefaultTimeout(180000);
 p.on('pageerror',e=>{report.errors.page.push({profile,error:e.stack??e.message});console.error('PAGE_ERROR',e.stack??e.message);});
 p.on('console',m=>{if(m.type()==='error')report.errors.console.push({profile,text:m.text()});if(/THREE.WebGLProgram|Shader Error|INVALID_OPERATION|CONTEXT_LOST/.test(m.text()))report.errors.webgl.push({profile,text:m.text()});});
 p.on('requestfailed',r=>report.errors.requests.push({profile,url:r.url(),error:r.failure()?.errorText}));
 p.on('response',async r=>{if(r.status()>=400)report.errors.http.push({profile,url:r.url(),status:r.status()});const n=new URL(r.url()).pathname.split('/').at(-1);
  if(r.status()===200&&modules[n])try{report.servedModules[n]=digest(await r.body());}catch{}
  if(r.status()===200&&styles[n])try{report.servedStyles[n]=digest(await r.body());}catch{}});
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
 report.nativeBootCount=(report.nativeBootCount??0)+1;if(report.nativeBootCount!==1)throw Error('This review allows exactly one native boot.');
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
async function assertFaceFrame(label){
 const frame=await page.evaluate(()=>({stage:document.querySelector('.pc-stage')?.dataset.frame,aria:document.querySelector('.pc-seg [data-frame="face"]')?.getAttribute('aria-checked')}));
 if(frame.stage!=='face'||frame.aria!=='true')throw Error('Face FRAME not selected at '+label+': '+JSON.stringify(frame));
 return frame;
}
async function capture(label){
 await settle();await finishNativeTurn(0);await assertFaceFrame(label);
 const data=await snapshot(label),frameSelection=await assertFaceFrame(label+':before-screenshot');
 const file=label+'.png';await page.screenshot({path:path.join(OUT,file)});
 const receipt={file,...data,frameSelection};report.captures.push(receipt);await save();
 console.log('CAPTURE',label,JSON.stringify({frameSelection,detail:data.detail,photo:data.photo?.id,vault:data.vault,likeness:data.likeness,geometry:data.privateGeometry}));return receipt;
}
async function importFile(input){
 await page.click('dialog.person-creator .pc-tab[data-tab="face"]');
 await page.locator('dialog.person-creator input[type=file]').setInputFiles(input.file);
 await page.waitForSelector('dialog.person-creator [data-photo-id="'+input.id+'"]');
 await page.waitForFunction(()=>!document.querySelector('dialog.person-creator [data-photo-action="import"]').disabled);
}
async function useFile(input){
 await page.click('dialog.person-creator [data-photo-id="'+input.id+'"]');
 await page.click('dialog.person-creator [data-photo-action="use"]');
 await page.waitForFunction(id=>window.__chicago4d.person.choice.photo_template===id&&window.__chicago4d.person.photoTemplate?.id===id&&window.__chicago4d.person.photoTemplate?.state==='ready',input.id);
 await settle();
}
async function removeFile(input){
 const row=page.locator('dialog.person-creator [data-photo-id="'+input.id+'"]');
 const rowCount=await row.count();
 if(rowCount!==1)throw Error('Cannot attempt actual UI Remove: expected one saved file row, found '+rowCount);
 await row.click();
 await page.waitForFunction(id=>document.querySelector('dialog.person-creator [data-photo-id="'+id+'"]')?.getAttribute('aria-checked')==='true',input.id);
 await page.waitForFunction(()=>document.querySelector('dialog.person-creator [data-photo-action="remove"]')?.disabled===false);
 report.removal={method:'Actual selected-row and Remove-button clicks',inputId:input.id,rowCount,selectedRowAria:await row.getAttribute('aria-checked'),removeEnabled:await page.locator('dialog.person-creator [data-photo-action="remove"]').isEnabled(),requestedAt:new Date().toISOString()};
 await save();
 await page.click('dialog.person-creator [data-photo-action="remove"]');
 report.removal.clickDispatchedAt=new Date().toISOString();await save();
 await page.waitForFunction(id=>!document.querySelector('dialog.person-creator [data-photo-id="'+id+'"]')&&!window.__chicago4d.person.choice.photo_template&&window.__chicago4d.person.photoTemplate==null,input.id);
 await settle();
 report.removal.finalStoredIds=await page.evaluate(async()=>{const a=window.__chicago4d,vault=await a.person.getPhotoVault();await a.personPortrait.forget();return(await vault.list()).map(row=>row.id);});
 if(report.removal.finalStoredIds.includes(input.id))throw Error('Removed file still exists in actual local vault');
 report.removal.completedAt=new Date().toISOString();
 await save();
}
try{
 await boot(true);report.reviewScope='R5 actual native phone Face-frame file-input import, UI Use and UI Remove on latest frozen shipping candidate; all prior raw records unchanged.';
 await page.evaluate(()=>window.__chicago4d.person.set({sex:'female'}));
 report.setup={method:'Female chosen before creator opens; real file input, Use face and selected-row Remove UI. No direct import/use/remove API fixture calls.',inputId:inputs[0].id};
 report.checks.phoneDefaultLight=report.observations.at(-1).bootDetail==='light'&&report.observations.at(-1).pool.bytes===0;
 await openFace();await finishNativeTurn(0);
 const frame=await page.evaluate(()=>({stage:document.querySelector('.pc-stage').dataset.frame,aria:document.querySelector('.pc-seg [data-frame="face"]').getAttribute('aria-checked')}));
 if(frame.stage!=='face'||frame.aria!=='true')throw Error('Face FRAME was not selected: '+JSON.stringify(frame));
 report.frameSelection=frame;
 await capture('phone-stock-face-frame-before-import');
 await importFile(inputs[0]);await useFile(inputs[0]);
 await settle();await finishNativeTurn(0);
 report.importedFrameSelection=await page.evaluate(()=>({stage:document.querySelector('.pc-stage').dataset.frame,aria:document.querySelector('.pc-seg [data-frame="face"]').getAttribute('aria-checked')}));
 report.checks.actualFaceFrame=report.importedFrameSelection.stage==='face'&&report.importedFrameSelection.aria==='true';
 if(!report.checks.actualFaceFrame)throw Error('Imported portrait lost Face FRAME');
 const applied=await capture('phone-sarah-light-face-frame');
 report.phonePortraitLayout=await page.evaluate(()=>{const rect=n=>{const r=n.getBoundingClientRect();return{top:r.top,bottom:r.bottom,left:r.left,right:r.right,width:r.width,height:r.height};};return{stage:rect(document.querySelector('.pc-stage')),canvas:rect(document.querySelector('.pc-view')),tools:rect(document.querySelector('.pc-stage-tools')),portraitFrame:document.querySelector('.pc-stage').dataset.frame,nativeActorRendered:true,viewport:[innerWidth,innerHeight]};});
 const l=report.phonePortraitLayout;report.checks.unclippedPhoneCanvas=l.canvas.top>=l.stage.top&&l.canvas.bottom<=l.tools.top&&l.canvas.left>=l.stage.left&&l.canvas.right<=l.stage.right;
 report.checks.phoneOnlyLight=applied.photo.tier==='light'&&Object.values(applied.recordYears).every(r=>r.tier==='light'&&Math.max(...r.skinSize)<=256);
 await removeFile(inputs[0]);await finishNativeTurn(0);const retired=await capture('phone-stock-face-frame-after-remove');
 report.checks.selectedTemplateCleared=retired.photo==null&&!retired.choice.photo_template&&Object.values(retired.recordYears).every(r=>r.photo==null);
 report.checks.fileRemovedFromLocalVault=!report.removal.finalStoredIds.includes(inputs[0].id);
 report.checks.phoneRetired=retired.vault.active===0&&retired.vault.active_urls===0&&retired.likeness.sheets===0&&retired.likeness.parts===0&&retired.likeness.loading===0&&retired.privateGeometry.live===0;
 report.checks.threeActualFaceFrames=report.captures.length===3&&report.captures.every(c=>c.frameSelection.stage==='face'&&c.frameSelection.aria==='true');
 report.checks.exactlyOneBoot=report.nativeBootCount===1;
 report.checks.noPageOrWebGLErrors=report.errors.page.length===0&&report.errors.webgl.length===0;
 report.checks.noLocalHTTPFailures=report.errors.http.filter(e=>e.url.startsWith(origin)).length===0&&report.errors.requests.filter(e=>e.url.startsWith(origin)).length===0;
 report.checks.observedModulesMatch=Object.entries(report.servedModules).every(([n,h])=>h===modules[n].source);
 report.checks.stylesObserved=Object.entries(styles).every(([n,h])=>report.servedStyles[n]===h.source);
 report.checks.sourceStayedFrozen=true;
 for(const[n,h]of Object.entries(modules))if(digest(await readFile(path.join(SOURCE,'renderers/web/js',n)))!==h.source)report.checks.sourceStayedFrozen=false;
 for(const[n,h]of Object.entries(styles))if(digest(await readFile(path.join(SOURCE,'renderers/web/css',n)))!==h.source)report.checks.sourceStayedFrozen=false;
 for(const[k,v]of Object.entries(report.checks))if(!v)report.failures.push(k);
 if(report.failures.length)process.exitCode=1;
}catch(error){report.failures.push(error.stack??String(error));console.error(error);process.exitCode=1;}
finally{report.finishedAt=new Date().toISOString();await save();await browser.close();await new Promise(r=>server.close(r));console.log('CLOSED',report.captures.length+report.townProofs.reduce((n,p)=>n+p.captures.length,0),'frames',report.failures.length,'failures');}
