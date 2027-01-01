// T-4846 WebGL cornea study.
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
 const result=await page.evaluate(async({asset,W,H})=>{
   const T=await import('three'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
   const S=await import('/renderers/web/js/human-skin.js');
   const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js'); await MeshoptDecoder.ready;const {scene:actor}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/humans/web/'+asset+'.glb');
   actor.updateMatrixWorld(true);
   S.readyFigureSource(actor);S.dressSkin(actor);actor.updateMatrixWorld(true);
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
   scene.background=new T.Color(0xc3c8cc);scene.add(actor,sun,sun.target,hemi);
   const shoot=({d=3,az=-.6,el=.3,b=.0,fov=2.1,yaw=.17,intensity=2.4})=>{
     cam.fov=fov;cam.updateProjectionMatrix();cam.position.set(Math.sin(yaw)*d,.003,Math.cos(yaw)*d).add(target);
     cam.lookAt(target);
     sun.intensity=intensity;sun.position.set(Math.sin(yaw+az)*Math.cos(el),Math.sin(el),Math.cos(yaw+az)*Math.cos(el)).multiplyScalar(8).add(target);
     for(const o of face)for(const k of ['eyeBlinkLeft','eyeBlinkRight'])o.morphTargetInfluences[o.morphTargetDictionary[k]]=b;
     r.render(scene,cam);
     const {calls,triangles}=r.info.render;
     return {pic:r.domElement.toDataURL().split(',')[1],calls,triangles,tex:r.info.memory.textures};
   };
   window.shoot=shoot;
   return [pos.map(p=>p.toArray()),face.length,actor.userData.chiEyeLidLines];
 },{asset:process.env.ASSET||'reynolds_mary_1904_maid.lod1',W:960,H:400});console.log(result);
 for(const [id,opts] of Object.entries(JSON.parse(process.env.CAPTURES||'{"three":{},"one":{"fov":6.3,"d":1},"rear":{"az":0.32},"closed":{"b":1},"shadow":{"intensity":0}}'))){
   const {pic,...metrics}=await page.evaluate(a=>window.shoot(a),opts);
   console.log(id,metrics);writeFileSync(out+'/'+id+'.png',Buffer.from(pic,'base64'));
 }
}finally{await browser.close()}
