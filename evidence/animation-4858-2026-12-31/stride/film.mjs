// T-4858 WebGL interrupted walk study.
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
 await page.evaluate(async()=>{
   const T=await import('three'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
   const S=await import('/renderers/web/js/human-skin.js');
   const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js'); await MeshoptDecoder.ready;
   const {createHumanGait}=await import('/renderers/web/js/human-gait.js');
   const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(768,535);r.outputColorSpace=T.SRGBColorSpace;
   r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;
   const scene=new T.Scene(),cam=new T.PerspectiveCamera(20,768/535,.05,30),hemi=new T.HemisphereLight(0xeef0ff,0xc0a88e,1.5);
   const sun=new T.DirectionalLight(0xfff3e0,2.6);
   sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
   Object.assign(sun.shadow.camera,{left:-1.6,right:1.6,top:1.6,bottom:-1.6,near:.5,far:30});
   sun.shadow.bias=-.0005;sun.shadow.normalBias=.00586;
   scene.background=new T.Color(0xc5d1cf);scene.add(sun,sun.target,hemi);
   let old=null;
   window.setup=async before=>{
    const {createHumanActions}=await import('/renderers/web/js/'+(before?'actions-old':'human-actions')+'.js');
    const id='bardwell_otis_1835';
    const {scene:actor,animations}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/humans/web/'+id+'.lod1.glb');
    actor.updateMatrixWorld(true);S.readyFigureSource(actor);S.dressSkin(actor);actor.updateMatrixWorld(true);
    actor.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}});
    if(old)scene.remove(old);
    const root=old=new T.Group();root.add(actor);scene.add(root);
    const mixer=new T.AnimationMixer(actor);mixer.clipAction(animations.find(a=>a.name==='walk')).play();mixer.update(0);root.updateMatrixWorld(true);
    const gait=createHumanGait({id,scene:actor}),actions=createHumanActions({id,scene:actor,greeting:null});
    const dt=1/60;let prev=null;
    window.draw=i=>{
      const state=i===117?'standing':'walking',moved=state==='walking'?dt*gait.speed*gait.pace:0;
      root.position.z+=moved;root.updateMatrixWorld(true);mixer.update(dt);gait.apply(dt,{state,moved});actions.apply(dt,{state,root,gait});root.updateMatrixWorld(true);
      const W=n=>actor.getObjectByName(n).getWorldPosition(new T.Vector3());
      const pos=['l','r'].map(s=>W('hand_'+s).sub(W('upperarm_'+s)));
      const d=prev?pos.map((p,j)=>p.distanceTo(prev[j])*1000):[0,0];prev=pos;
      if(i<96)return;
      const target=new T.Vector3(0,1.04,root.position.z);
      sun.position.set(-3,3,3).add(target);sun.target.position.copy(target);cam.position.set(-2.77,.2,1.13).add(target);cam.lookAt(target);
      r.render(scene,cam);
      return {pic:r.domElement.toDataURL().split(',')[1],d,calls:r.info.render.calls,tris:r.info.render.triangles};
    }
   };
 });
 for(const b of [true,false]){
   const tag=b?'before':'after';mkdirSync(tag,{recursive:true});
   await page.evaluate(async b=>{await window.setup(b);for(let i=0;i<96;i++)window.draw(i)},b);
   for(let i=96;i<150;i++){
     const {pic,...stats}=await page.evaluate(i=>window.draw(i),i);
     console.log(tag,i,JSON.stringify(stats));writeFileSync(tag+'/'+i+'.png',Buffer.from(pic,'base64'));
   }
 }
}finally{await browser.close();}
