import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {existsSync,writeFileSync,mkdirSync} from 'node:fs';
import path from 'node:path';
const { chromium }=createRequire(import.meta.url)('playwright');
const root=fileURLToPath(new URL('../base/',import.meta.url));
export async function open(){
const browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE||'/tmp/chromium',args:['--enable-unsafe-swiftshader']});

try{
 const page=await browser.newPage();
 page.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,400)));
 page.on('console',e=>console.log(e.text().slice(0,1700)));
 await page.route('**/*',route=>{
   const file=new URL(route.request().url()).pathname;
   if(file==='/') return route.fulfill({contentType:'text/html',body:'<script type="importmap">{"imports":{"three":"/renderers/web/vendor/three-0.185.1/three.module.js","three/addons/":"/renderers/web/vendor/three-0.185.1/addons/"}}</script>'});
   let p=path.join(root,file);
   if(file.startsWith('/local/'))p=path.join(root,'..',file.slice(7));
   if (!existsSync(p))p=path.join(root,'../base',file);
   if (!existsSync(p)){console.error('missing',file);return route.abort();}
   return route.fulfill({path:p});
 });
 await page.goto('http://localhost/');
 await page.evaluate(async()=>{
   const T=await import('three'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
   const S=await import('/renderers/web/js/human-skin.js');
   const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js'); await MeshoptDecoder.ready;
   const {createHumanGait}=await import('/renderers/web/js/human-gait.js');
   const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(864,520);r.outputColorSpace=T.SRGBColorSpace;
   r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;
   const scene=new T.Scene(),cam=new T.PerspectiveCamera(20,864/520,.05,30),hemi=new T.HemisphereLight(0xeef0ff,0xc0a88e,1.85);
   const sun=new T.DirectionalLight(0xfff3e0,2.3);
   sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
   Object.assign(sun.shadow.camera,{left:-1.6,right:1.6,top:1.6,bottom:-1.6,near:.5,far:30});
   sun.shadow.bias=-.0005;sun.shadow.normalBias=.00586;
   scene.background=new T.Color(0xb9caca);scene.add(sun,sun.target,hemi);
   const load = async (id,lod=1)=>{
      const {scene:actor,animations}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/humans/web/'+id+'.lod'+lod+'.glb');
      actor.updateMatrixWorld(true);
      return {actor,animations};
   };
   const dress=actor=>{S.readyFigureSource(actor);S.dressSkin(actor);actor.updateMatrixWorld(true);actor.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});};
   const snap=(target,offset)=>{
      sun.position.set(-3,3,3).add(target);sun.target.position.copy(target);
      cam.position.copy(offset).add(target);cam.lookAt(target);cam.updateMatrixWorld(true);
      r.render(scene,cam);
      return {pic:r.domElement.toDataURL().split(',')[1],calls:r.info.render.calls,tris:r.info.render.triangles};
   };
   Object.assign(window,{T,r,scene,cam,sun,hemi,load,dress,snap});
 });
 return {page,browser};
 }catch(e){await browser.close();throw e}
}
