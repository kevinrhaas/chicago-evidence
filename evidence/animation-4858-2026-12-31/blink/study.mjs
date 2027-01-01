// T-4859. Replay idle motion under uneven sampling.
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {existsSync,writeFileSync,mkdirSync} from 'node:fs';
import path from 'node:path';
const { chromium }=createRequire(import.meta.url)('playwright');
const root=fileURLToPath(new URL('../',import.meta.url));
const browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE||'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
const out=process.env.OUT||'orig';mkdirSync(out,{recursive:true});
try{
 const page=await browser.newPage();
 page.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,400)));
 page.on('console',e=>console.log(e.text().slice(0,1700)));
 await page.route('**/*',route=>{
   const file=new URL(route.request().url()).pathname;
   if(file==='/') return route.fulfill({contentType:'text/html',body:'<script type="importmap">{"imports":{"three":"/renderers/web/vendor/three-0.185.1/three.module.js","three/addons/":"/renderers/web/vendor/three-0.185.1/addons/"}}</script>'});
   let p=path.join(root,file);
   if (!existsSync(p))p=path.join(root,'../base',file);
   if (!existsSync(p)){console.error('missing',file);return route.abort();}
   return route.fulfill({path:p});
 });
 await page.goto('http://localhost/');
 const result=await page.evaluate(async({asset,W,H,out})=>{
   const T=await import('three'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
   const S=await import('/renderers/web/js/human-skin.js');
   const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js'); await MeshoptDecoder.ready;const {scene:actor,animations}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/humans/web/'+asset+'.glb');
   actor.updateMatrixWorld(true);
   S.readyFigureSource(actor);S.dressSkin(actor);actor.updateMatrixWorld(true);
   const {createHumanLife}=await import('/renderers/web/js/'+(out==='before'?'baseline':'human-life')+'.js');
   const {createHumanExpression}=await import('/renderers/web/js/human-expression.js');
   const root=new T.Group();root.add(actor);root.updateMatrixWorld(true);
   const mixer=new T.AnimationMixer(actor);mixer.clipAction(animations.find(a=>a.name==='idle')).play();mixer.update(0);
   const life=createHumanLife({id:'mary',scene:actor}),emotion=createHumanExpression({id:'mary',scene:actor});
   const eyes=['eye_l','eye_r'].map(n=>actor.getObjectByName(n));
   const pos=eyes.map(e=>e.getWorldPosition(new T.Vector3()));
   const target=pos[0].clone().lerp(pos[1],.5);
   const face=[];
   actor.traverse(o=>{if(o.isMesh){
     if(o.morphTargetDictionary?.eyeBlinkLeft!=null)face.push(o);
     o.castShadow=o.receiveShadow=true;
   }});
   const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.outputColorSpace=T.SRGBColorSpace;
   r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;
   const scene=new T.Scene(),cam=new T.PerspectiveCamera(5,W/H,.05,30),hemi=new T.HemisphereLight(0xeef0f2,0x6a6255,1.6);
   const sun=new T.DirectionalLight(0xfff3e0,2.4);
   sun.target.position.copy(target);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
   Object.assign(sun.shadow.camera,{left:-1.5,right:1.5,top:1.5,bottom:-1.5,near:.5,far:30});
   sun.shadow.bias=-.0005;sun.shadow.normalBias=.00586;
   scene.background=new T.Color(0xc3c8cc);scene.add(root,sun,sun.target,hemi);
   let i=0;
   const pattern=[1/60,1/30,1/60,1/15,1/30];
   window.shoot=k=>{
     while(i<=k){
       const dt=pattern[i%pattern.length];
       life.unwind();mixer.update(dt);life.apply(dt,{root});i++;
     }
     root.updateMatrixWorld(true);
     const b=emotion.composeBlink(life.blink,life.lidFollow);
     target.copy(eyes[0].getWorldPosition(new T.Vector3())).lerp(eyes[1].getWorldPosition(new T.Vector3()),.5);
     const {d,az,el,fov,yaw,intensity}={d:3,az:-.55,el:.28,fov:1.32,yaw:0,intensity:2.3};
     cam.fov=fov;cam.updateProjectionMatrix();cam.position.set(Math.sin(yaw)*d,.003,Math.cos(yaw)*d).add(target);
     cam.lookAt(target);
     sun.intensity=intensity;sun.position.set(Math.sin(yaw+az)*Math.cos(el),Math.sin(el),Math.cos(yaw+az)*Math.cos(el)).multiplyScalar(8).add(target);
     for(const o of face)for(const k of ['eyeBlinkLeft','eyeBlinkRight'])o.morphTargetInfluences[o.morphTargetDictionary[k]]=b;
     r.render(scene,cam);
     const {calls,triangles}=r.info.render;
     return {b,natural:life.blink,gaze:life.snapshot().yaw_deg,pic:r.domElement.toDataURL().split(',')[1],calls,triangles,tex:r.info.memory.textures};
   };
   window.shoot=shoot;
   return [pos.map(p=>p.toArray()),face.length,actor.userData.chiEyeLidLines];
 },{asset:'reynolds_mary_1904_maid.lod1',W:960,H:540,out});console.log(result);
 for(let i=1270;i<=1286;i++){
   const {pic,...metrics}=await page.evaluate(a=>window.shoot(a),i);
   console.log(i,JSON.stringify(metrics));writeFileSync(out+'/'+i+'.png',Buffer.from(pic,'base64'));
 }
}finally{await browser.close()}
