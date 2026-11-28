const {chromium}=require('playwright'),fs=require('node:fs'),cp=require('node:child_process');
global.eyeErrors=[];
global.eyeModuleHashes={};
global.eyeAssetHashes={};
global.eyeCapture=require('./capture-hair-frame.cjs');
global.eyeReady=(async()=>{
 const origin='http://127.0.0.1:3013/4d/';
 const build=await(await fetch(origin+'build.json')).json();
 const expected=cp.execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
 if(!expected.startsWith(build.sha??build.version))throw Error('Published base does not match isolated source');
 global.eyeBrowser=await chromium.launch({headless:true,executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 global.eyePage=await eyeBrowser.newPage({viewport:{width:1024,height:768}});eyePage.setDefaultTimeout(120000);
 eyePage.on('response',async r=>{if(/\/js\/(human-(skin|life|hair|fair|variation|spectacles)|humans|crowd)\.js$/.test(r.url())){const bytes=await r.body();eyeModuleHashes[r.url().split('/').at(-1)]=require('node:crypto').createHash('sha256').update(bytes).digest('hex');}if(/\/likeness\/.*stirling.*\.jpg$/.test(r.url())){const bytes=await r.body();eyeAssetHashes[r.url().split('/').at(-1)]=require('node:crypto').createHash('sha256').update(bytes).digest('hex');}});
 eyePage.on('pageerror',e=>{eyeErrors.push(e.message);console.log('EYE_PAGE_ERROR',e.message);});
 eyePage.on('console',m=>{if(/THREE.WebGLProgram|Shader Error|INVALID_OPERATION|CONTEXT_LOST/.test(m.text())){eyeErrors.push(m.text());console.log('EYE_RENDER_ERROR',m.text());}});
 await eyePage.addInitScript(()=>{
  localStorage.setItem('chicago4d.settings',JSON.stringify({detail:'balanced'}));
  let api;Object.defineProperty(window,'__chicago4d',{configurable:true,get:()=>api,set(value){
   api=value;let renderer=value.renderer;
   Object.defineProperty(value,'renderer',{configurable:true,enumerable:true,get:()=>renderer,set(next){
    renderer=next;if(!next)return;window.__appRender=next.render.bind(next);
    next.render=(scene,camera)=>next.getRenderTarget()?window.__appRender(scene,camera):camera?.updateMatrixWorld?.();
   }});if(renderer)value.renderer=renderer;
  }});
 });
 await eyePage.goto(origin+'walk/?year=1904&warm=0&firstupload=0',{waitUntil:'domcontentloaded',timeout:180000});
 await eyePage.waitForFunction(()=>window.__chicago4d?.ready,null,{timeout:240000});
 await eyePage.waitForFunction(()=>window.__chicago4d.welcome.state==='welcome',null,{timeout:120000});
 await eyePage.evaluate(()=>document.getElementById('home-roam').click());
 await eyePage.waitForFunction(()=>window.__chicago4d.welcome.state==='world',null,{timeout:120000});
 await eyePage.evaluate(()=>{const a=window.__chicago4d;a.renderer.setAnimationLoop(null);a.navigator.dock();document.exitPointerLock?.();a.setTravelMode('instantly');});
 global.eyeFind=async(id='pa1904_grey_w_l',lod=1)=>eyePage.evaluate(async({id,lod})=>{
  const a=window.__chicago4d;await a.setDetail(lod===0?'full':lod===2?'light':'balanced');
  if(!await a.findPerson(id))throw Error('Missing actual person '+id);
  const x=a.humans.get(id);a.camera.position.set(x.root.position.x+1,x.root.position.y+1.5,x.root.position.z);a.camera.lookAt(x.root.position);a.camera.updateMatrixWorld();
  a.world.follow(a.camera.position);a.terrain.updateGroundReach(a.camera.position);a.humans.update(0,a.camera,a.walker.state,0);await x.setLod(lod);
  for(let i=0;i<1600;i++){a.humans.update(.05,a.camera,a.walker.state,.05);a.days.update(.05);if(!x.indoors&&!a.days.doorway(id))break;}
  if(x.indoors)throw Error('Person remains indoors');x.path=null;x.setState('standing');
  window.eyeActor=x;return{person:x.personId,lod:x.lod,asset:x.assetId??x.instance.appearance?.asset_id};
 },{id,lod});
 console.log('EYE_BROWSER_READY',JSON.stringify({source:expected,build,errors:eyeErrors}));return true;
})();
eyeReady.catch(e=>console.log('EYE_BOOT_FAILED',e.stack));
