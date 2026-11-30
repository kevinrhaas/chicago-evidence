// Fresh actual-app review capture, rebuilt from the prior conversation workflow.
// Does not recover or claim equivalence to the lost evidence bundle.
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { chromium } from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';

const SOURCE = process.cwd(), REPO = path.resolve(SOURCE, '../..'), SITE = path.join(REPO, 'site');
const OUTPUT = path.resolve('work/pr2546-fresh-review/captures');
const EXPECTED = '76a1da9b48e199c65a2e3d8604a42e5b6b35a53d';
const PEOPLE = [['sarah', 'pa1904_grey_mrs_w_l'], ['dorothy', 'pa1904_stirling_william_r_c1900_dorothy_sterling']];
const POSES = ['neutral', 'smile', 'laugh', 'surprise', 'mad', 'scared', 'sad', 'indifferent'];
const TYPES = { '.html':'text/html', '.js':'text/javascript', '.mjs':'text/javascript', '.json':'application/json',
  '.glb':'model/gltf-binary', '.wasm':'application/wasm', '.bin':'application/octet-stream', '.jpg':'image/jpeg',
  '.jpeg':'image/jpeg', '.png':'image/png', '.webp':'image/webp', '.ktx2':'image/ktx2', '.css':'text/css', '.svg':'image/svg+xml', '.woff2':'font/woff2' };
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const git = (...args) => execFileSync('git', args, { cwd:SOURCE, encoding:'utf8' }).trim();
const sourceHead = git('rev-parse','HEAD'), sourceTree = git('rev-parse','HEAD^{tree}');
if (sourceHead !== EXPECTED || git('status','--short','--untracked-files=no')) throw Error('Capture requires the exact clean immutable PR head');
await mkdir(OUTPUT, { recursive:true });
const moduleNames = ['main.js', 'humans.js', ...(await readdir(path.join(SOURCE,'renderers/web/js'))).filter(n => /^human.*\.js$/.test(n))];
const modules = {};
for (const name of new Set(moduleNames)) {
  const source = hash(await readFile(path.join(SOURCE,'renderers/web/js',name)));
  const published = hash(await readFile(path.join(SITE,'4d/walk/js',name)));
  if (source !== published) throw Error('Source/mirror mismatch: ' + name);
  modules[name] = { source, published };
}
const build = JSON.parse(await readFile(path.join(SITE,'4d/build.json'),'utf8'));
const errors = { page:[], webgl:[], console:[], requests:[], http:[] }, servedModules = {}, servedHumanAssets = {}, failures = [];
const server = createServer(async (req,res) => {
  const pathname = decodeURIComponent(new URL(req.url,'http://local').pathname);
  const file = path.resolve(SITE,'.'+pathname+(pathname.endsWith('/')?'index.html':''));
  if (!file.startsWith(SITE+path.sep)) { res.writeHead(403).end(); return; }
  try { const bytes=await readFile(file); res.writeHead(200, {'content-type':TYPES[path.extname(file)]??'application/octet-stream','cache-control':'no-cache'}).end(bytes); }
  catch { res.writeHead(404).end(); }
});
await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
const origin = 'http://127.0.0.1:'+server.address().port+'/4d/';
const browser = await chromium.launch({ headless:true, executablePath:'/usr/bin/chromium',
  args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info'] });
let context, page, profile;
const report = { freshCapture:true, recoveredOldBundle:false, sourceHead, sourceTree, build, origin, modules,
  capturedAt:new Date().toISOString(), configs:[], profiles:[], workerObservations:[], errors, failures,
  limitations:[
    'Fresh screenshots of the immutable PR head; lost images/receipts have not been recreated or claimed byte-equivalent.',
    'Software Chromium/SwiftShader provides visual and allocation evidence, not hardware frame-rate acceptance.',
    'Mouth interiors/teeth and eye materials retain existing approximations. Expressions are restrained reconstructed motion, not recorded historical moods.',
    'Light deliberately adds no coordinated facial fields; its available jaw/lid fallback is identified explicitly.',
    'Native scene, routine, hand-action, gaze and clip clocks are diagnostically held for comparison; native actors, lights, geometry and textures remain.',
    'Other native assets can finish asynchronously; per-frame whole-town draws are recorded, not asserted as an isolated facial draw benchmark.'
  ] };
const save = async () => writeFile(path.join(OUTPUT,'proof.json'),JSON.stringify({...report,servedModules,servedHumanAssets},null,2)+'\n');
async function openProfile(phone) {
  if (context) { await collectWorkers(); await context.close(); }
  profile = phone ? 'fresh-touch-phone' : 'desktop';
  context = await browser.newContext({ viewport:phone?{width:390,height:780}:{width:1280,height:800}, deviceScaleFactor:1, isMobile:phone, hasTouch:phone });
  page = await context.newPage(); page.setDefaultTimeout(120000);
  page.on('pageerror',e => { errors.page.push({profile,error:e.stack??e.message}); console.log('PAGE_ERROR',e.stack??e.message); });
  page.on('console',m => {
    if (m.type()==='error') errors.console.push({profile,text:m.text()});
    if (/THREE.WebGLProgram|Shader Error|INVALID_OPERATION|CONTEXT_LOST/.test(m.text())) { errors.webgl.push({profile,text:m.text()}); console.log('WEBGL_ERROR',m.text()); }
  });
  page.on('requestfailed',r => errors.requests.push({profile,url:r.url(),error:r.failure()?.errorText}));
  page.on('response',async r => {
    const u = new URL(r.url()), name = u.pathname.split('/').at(-1);
    if (r.status()>=400) errors.http.push({profile,url:r.url(),status:r.status()});
    try {
      if (r.status()===200 && u.pathname.includes('/walk/js/') && modules[name]) servedModules[name] = hash(await r.body());
      if (r.status()===200 && /\/humans\/.*\.glb$/.test(u.pathname)) servedHumanAssets[u.pathname] = hash(await r.body());
    } catch { /* Context shutdown can interrupt an irrelevant late body read. */ }
  });
  await page.addInitScript(() => {
    // At document start a phone can still report innerWidth980, before viewport meta.
    if (navigator.maxTouchPoints>0) localStorage.removeItem('chicago4d.settings');
    else localStorage.setItem('chicago4d.settings',JSON.stringify({detail:'balanced'}));
    window.__reviewInputPreference = JSON.parse(localStorage.getItem('chicago4d.settings')||'{}').detail??null;
    window.__reviewWorkers = [];
    const push = x => { if (window.__reviewWorkers.length<1000) window.__reviewWorkers.push({at_ms:performance.now(),...x}); };
    const W = window.Worker;
    window.Worker = class extends W {
      constructor(url, options) {
        super(url,options);
        if (!String(url).includes('human-cloth-worker.js')) return;
        const worker = String(url); push({kind:'cloth-worker-created',worker});
        const post = this.postMessage.bind(this);
        this.postMessage = (data,transfer) => { push({kind:'cloth-sent',worker,id:data?.id,sceneId:data?.sceneId,bytes:data?.bytes?.byteLength}); return post(data,transfer); };
        this.addEventListener('message',({data}) => {
          const hands = (data?.delta?.nodes??[]).flatMap(n => n.userData?.chicagoHands ? [n.userData.chicagoHands] : []);
          push({kind:'cloth-reply',worker,id:data?.id,ok:data?.ok,ms:data?.ms,error:data?.error??null,plainHandsReports:hands});
        });
        this.addEventListener('error',e => push({kind:'cloth-worker-error',worker,error:e.message}));
      }
    };
    let api;
    Object.defineProperty(window,'__chicago4d',{configurable:true,get:()=>api,set(value){
      api=value; let renderer=value.renderer;
      Object.defineProperty(value,'renderer',{configurable:true,enumerable:true,get:()=>renderer,set(next){
        renderer=next; if(!next)return; window.__reviewNativeRender=next.render.bind(next);
        // Suppress repeated screen draws during native boot; native offscreen work stays.
        next.render=(scene,camera)=>next.getRenderTarget()?window.__reviewNativeRender(scene,camera):camera?.updateMatrixWorld?.();
      }});
      if(renderer)value.renderer=renderer;
      // Observe the real body immediately before its native show/ready assignment.
      void import(new URL('./js/humans.js',location.href).href).then(({HumanActor})=>{
        const show=HumanActor.prototype.show;
        HumanActor.prototype.show=function(next){
          push({kind:'actor-before-show',person:this.personId,id:this.id,asset:this.instance?.appearance?.asset_id,lod:next?.lod,
            sourceHandsReport:next?.scene?.userData?.chicagoHands??null});
          return show.call(this,next);
        };
      }).catch(e=>push({kind:'show-observation-unavailable',error:String(e)}));
    }});
  });
  await page.goto(origin+'walk/?year=1904&warm=0&firstupload=0',{waitUntil:'domcontentloaded',timeout:180000});
  await page.waitForFunction(()=>window.__chicago4d?.ready,null,{timeout:300000});
  await page.waitForFunction(()=>window.__chicago4d.welcome.state==='welcome',null,{timeout:120000});
  await page.evaluate(()=>document.getElementById('home-roam').click());
  await page.waitForFunction(()=>window.__chicago4d.welcome.state==='world',null,{timeout:120000});
  await page.evaluate(()=>{
    const a=window.__chicago4d; a.renderer.setAnimationLoop(null); a.navigator.dock(); document.exitPointerLock?.();
    a.setTravelMode('instantly'); a.setAnimationHold(true); window.__reviewExpression={actor:null,held:null};
  });
  const boot=await page.evaluate(()=>{const a=window.__chicago4d;return{
    bootDetail:a.bootDetail,detail:a.detail,device:a.device,touchPoints:navigator.maxTouchPoints,coarsePointer:matchMedia('(pointer:coarse)').matches,
    viewport:[innerWidth,innerHeight],inputDetailPreference:window.__reviewInputPreference,pool:a.humans.expressionStats,
    nativeScene:a.scene?.id,days:a.days?.when,humansShown:a.humans.shown,cloth:a.humans.assets?.cloth
  };});
  report.profiles.push({profile,boot}); if(phone)report.phoneBoot=boot;
  console.log('PROFILE_READY',JSON.stringify({profile,...boot})); await save();
}
async function collectWorkers() {
  if (!page || page.isClosed()) return;
  report.workerObservations.push({profile,...await page.evaluate(()=>({events:window.__reviewWorkers,cloth:window.__chicago4d?.humans?.assets?.cloth}))});
}
async function findActor(id, detail, lod) {
  return page.evaluate(async({id,detail,lod})=>{
    const T=await import('three'),a=window.__chicago4d,s=window.__reviewExpression;
    s.restore?.(); if(detail)await a.setDetail(detail);
    if(!await a.findPerson(id))throw Error('Native Find unavailable '+JSON.stringify({id,shown:a.humans.shown,when:a.days?.when,home:a.atHome(id),travel:a.framePasses?.().travel?.state}));
    const x=a.humans.get(id); if(!x)throw Error('Native person has no actor '+id);
    a.camera.position.set(x.root.position.x+1,x.root.position.y+1.5,x.root.position.z); a.camera.lookAt(x.root.position); a.camera.updateMatrixWorld(true);
    a.world.follow(a.camera.position); a.world.aim(a.camera); a.terrain.updateGroundReach(a.camera.position); a.humans.update(0,a.camera,a.walker.state,0);
    await x.setLod(lod);
    for(let i=0;i<1600;i++){a.humans.update(.05,a.camera,a.walker.state,.05);a.days?.update(.05);if(!x.indoors&&!a.days?.doorway(id))break;}
    if(x.indoors)throw Error('Native person remains indoors '+id);
    s.actor=x; const held={x,path:x.path,route:x.route}; x.path=null;x.route=null;x.setState('standing');
    const frame=()=>{
      x.root.updateMatrixWorld(true);
      const eyes=['eye_l','eye_r'].map(n=>x.root.getObjectByName(n)).filter(Boolean); if(!eyes.length)throw Error('Native eyes unavailable');
      const centre=eyes.reduce((v,e)=>v.add(e.getWorldPosition(new T.Vector3())),new T.Vector3()).multiplyScalar(1/eyes.length).add(new T.Vector3(0,-.025,0));
      const forward=new T.Vector3(0,0,1).applyQuaternion(x.root.getWorldQuaternion(new T.Quaternion())).normalize();
      a.camera.fov=innerWidth<700?28:24;a.camera.near=.06;a.camera.position.copy(centre).addScaledVector(forward,.92);a.camera.lookAt(centre);
      a.camera.updateProjectionMatrix();a.camera.updateMatrixWorld(true);a.world.follow(a.camera.position);a.world.aim(a.camera);a.terrain.updateGroundReach(a.camera.position);
    };
    frame();for(let p=0;p<2;p++){x.life?.attend?.(a.camera.position.clone(),10);for(let i=0;i<50;i++)x.update(.05,a.camera.position,.05);frame();}
    for(let i=0;i<32&&x.life?.blink>.001;i++)x.update(.025,a.camera.position,.025);
    Object.assign(held,{lifeApply:x.life.apply,lifeUnwind:x.life.unwind,actionsApply:x.actions?.apply,action:x.body.action,actionPaused:x.body.action?.paused});
    x.life.apply=()=>{};x.life.unwind=()=>{};if(x.actions)x.actions.apply=()=>{};if(x.body.action)x.body.action.paused=true;s.held=held;
    s.restore=()=>{const h=s.held;if(!h)return;h.x.life.apply=h.lifeApply;h.x.life.unwind=h.lifeUnwind;if(h.x.actions)h.x.actions.apply=h.actionsApply;if(h.action)h.action.paused=h.actionPaused;
      h.x.path=h.path;h.x.route=h.route;h.x.setEmotion('neutral',{transition_s:0});h.x.update(0,a.camera.position,0);s.held=null;};
    x.setEmotion('indifferent',{transition_s:0});x.update(0,a.camera.position,0);a.humans.update(0,a.camera,a.walker.state,0);
    const skin=await import('./js/human-skin.js');await skin.photoFacePagesReady();await skin.likenessSheetsReady();
    const lights=[],sourceSkins=[];let meshCount=0;
    a.scene3d.traverse(o=>{if(o.isLight)lights.push({name:o.name,type:o.type,colour:o.color.toArray(),intensity:o.intensity,position:o.position.toArray()});});
    x.root.traverse(o=>{if(o.isMesh)meshCount++;if(o.isSkinnedMesh&&/^skin($|__)/.test(o.material?.name??'')&&!o.userData.chiTeeth)
      sourceSkins.push({name:o.name,geometry:o.geometry.uuid,vertices:o.geometry.attributes.position.count,targets:{...o.morphTargetDictionary}});});
    return{person:x.personId,instance:x.id,asset:x.instance.appearance.asset_id,lod:x.lod,detail:a.detail,position:x.position,
      camera:a.camera.position.toArray(),quaternion:a.camera.quaternion.toArray(),fov:a.camera.fov,viewport:[innerWidth,innerHeight],lights,
      environment:{intensity:a.scene3d.environmentIntensity,exposure:a.renderer.toneMappingExposure,toneMapping:a.renderer.toneMapping},
      actorCount:a.humans.actors.length,sourceSkins,meshCount,nativeBlinkHeld:x.life?.blink,days:a.days?.when,
      sourceHandsReport:x.body.scene.userData.chicagoHands??null,cloth:x.assets?.cloth,observedAt_ms:performance.now(),
      diagnostics:{globalLoopStopped:true,nativeSceneTimeHeld:true,routinePathAndRouteHeld:true,nativeGazeSettledAtCamera:true,
        lifeApplyAndUnwindHeld:true,nativeHandActionApplyHeld:true,nativeClipPaused:true,otherActorsHidden:false,lightsChanged:false,geometrySubstituted:false}};
  },{id,detail,lod});
}
async function pose(name) {
  const start=Date.now();
  await page.evaluate(name=>{const a=window.__chicago4d,x=window.__reviewExpression.actor;x.setEmotion(name==='neutral'?'indifferent':name,{intensity:.75,transition_s:.28});x.update(0,a.camera.position,0);},name);
  await page.waitForFunction(()=>{const a=window.__chicago4d,x=window.__reviewExpression.actor;x.update(0,a.camera.position,0);return !x.emotion.snapshot().preparing;},null,{timeout:120000});
  const result=await page.evaluate(async name=>{
    const a=window.__chicago4d,x=window.__reviewExpression.actor,skin=await import('./js/human-skin.js');
    for(let i=0;i<16;i++)x.update(.05,a.camera.position,.05);
    await skin.photoFacePagesReady();await skin.likenessSheetsReady();
    window.__reviewNativeRender(a.scene3d,a.camera);await new Promise(r=>setTimeout(r,40));window.__reviewNativeRender(a.scene3d,a.camera);
    const state=x.emotion.snapshot(),skins=[];let meshCount=0;
    x.root.traverse(o=>{if(o.isMesh)meshCount++;if(o.isSkinnedMesh&&/^skin($|__)/.test(o.material?.name??'')&&!o.userData.chiTeeth)skins.push({
      name:o.name,geometry:o.geometry.uuid,vertices:o.geometry.attributes.position.count,expressionOwned:!!o.geometry.userData.chiExpressionOwned,
      targets:{...o.morphTargetDictionary},weights:[...o.morphTargetInfluences??[]]});});
    return{png:a.renderer.domElement.toDataURL('image/png').split(',')[1],metadata:{requested:name,state,pool:a.humans.expressionStats,skins,meshCount,
      support:state.admitted?'six coordinated fields plus native jaw/lids':'native jaw/available-lid fallback; zero added facial fields',
      actor:{id:x.id,person:x.personId,lod:x.lod,distance:x.distance,visible:x.root.visible},mouth:x.body.scene.userData.chiMouth?.snapshot?.(),
      appStats:a.stats(),programErrors:a.renderer.info.programs?.filter(p=>p.diagnostics&&!p.diagnostics.runnable).length??0,
      contextLost:a.renderer.getContext().isContextLost(),actualMaxTextureSize:a.renderer.capabilities.maxTextureSize,
      canvasSize:[a.renderer.domElement.width,a.renderer.domElement.height],pixelRatio:a.renderer.getPixelRatio(),
      diagnosticExpressionTimeAdvanced_s:.8,capturedAt:new Date().toISOString()}};
  },name);result.metadata.elapsedWall_ms=Date.now()-start;return result;
}
async function captureConfig(config,poses=POSES) {
  for(const[tag,id]of PEOPLE){
    const captures=[];let base;
    try{
      base=await findActor(id,config.detail,config.lod);
      for(const name of poses){
        const r=await pose(name),file=tag+'-'+config.key+'-'+name+'.png';
        await writeFile(path.join(OUTPUT,file),Buffer.from(r.png,'base64'));
        await writeFile(path.join(OUTPUT,file+'.json'),JSON.stringify({...base,...r.metadata},null,2)+'\n');
        captures.push({file,...r.metadata});
        console.log('CAPTURE',JSON.stringify({tag,config:config.key,name,admitted:r.metadata.state.admitted,bytes:r.metadata.pool.bytes,
          draws:r.metadata.appStats.drawCalls,rendererCalls:r.metadata.appStats.rendererCalls,pageErrors:errors.page.length,webglErrors:errors.webgl.length}));
      }
    }catch(e){failures.push({config:config.key,tag,id,error:e.stack??String(e)});console.log('CASE_FAILED',config.key,tag,e.stack??String(e));}
    if(captures.length)report.configs.push({...config,profile,tag,id,base,captures});
    await save();
  }
}
try{
  console.log('FRESH_CAPTURE_START',JSON.stringify({sourceHead,sourceTree,build,origin,modules:Object.keys(modules).length}));
  await openProfile(false);
  for(const config of[{key:'full',detail:'full',lod:0},{key:'balanced',detail:'balanced',lod:1},{key:'light',detail:'light',lod:2}])await captureConfig(config);
  await page.evaluate(()=>window.__reviewExpression.restore?.());
  await openProfile(true);
  if(report.phoneBoot.bootDetail!=='light'||report.phoneBoot.inputDetailPreference!==null||report.phoneBoot.pool.bytes!==0)
    failures.push({error:'Fresh phone did not default to Light/pool0',phoneBoot:report.phoneBoot});
  await captureConfig({key:'phone-default-light',detail:null,lod:2,phone:true,observedDefault:true},['neutral']);
  await captureConfig({key:'phone-balanced',detail:'balanced',lod:1,phone:true});
  await page.evaluate(()=>window.__reviewExpression.restore?.());await collectWorkers();
  for(const[name,actual]of Object.entries(servedModules))if(modules[name]?.published!==actual)failures.push({module:name,error:'Served module differs from immutable source'});
  report.completedAt=new Date().toISOString();await save();
  console.log('FRESH_CAPTURE_COMPLETE',JSON.stringify({configs:report.configs.length,frames:report.configs.reduce((n,c)=>n+c.captures.length,0),failures,errors}));
}catch(e){failures.push({fatal:e.stack??String(e)});await save();console.error('FRESH_CAPTURE_FATAL',e.stack??String(e));process.exitCode=1;}
finally{await browser.close();await new Promise(r=>server.close(r));console.log('BROWSER_SERVER_CLOSED');}
