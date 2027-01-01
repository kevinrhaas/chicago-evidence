// SPDX-License-Identifier: GPL-3.0-or-later
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {existsSync,writeFileSync,mkdirSync,readFileSync} from 'node:fs';
import path from 'node:path';
const {chromium}=createRequire(import.meta.url)('playwright');
process.chdir(fileURLToPath(new URL('./',import.meta.url)));
const root=path.resolve('../cablab');
const browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE||'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
try{
 const page=await browser.newPage();
 page.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,400)));
 page.on('console',e=>console.log(e.text().slice(0,400)));
 await page.route('**/*',route=>{
   const file=new URL(route.request().url()).pathname;
   if(file==='/') return route.fulfill({contentType:'text/html',body:'<script type="importmap">{"imports":{"three":"/renderers/web/vendor/three-0.185.1/three.module.js","three/addons/":"/renderers/web/vendor/three-0.185.1/addons/"}}</script>'});
   let p=file==='/old.js'?path.resolve('../merged/renderers/web/js/driver-life.js'):path.join(root,file);
   if (!existsSync(p)){console.error('missing',file);return route.abort();}
   return route.fulfill({path:p});
 });
 await page.goto('http://localhost/');
 await page.evaluate(async()=>{
   const T=await import('three'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
   const S=await import('/renderers/web/js/human-skin.js');
   const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js'); await MeshoptDecoder.ready;
   const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(864,448);
   const scene=new T.Scene(),cam=new T.PerspectiveCamera(17,864/448,.05,30),hemi=new T.HemisphereLight(0xeef0ff,0xc0a88e,1.9);
   const sun=new T.DirectionalLight(0xfff3e0,2.6),rim=new T.DirectionalLight(0xe4f6ff,2.2);
   const target=new T.Vector3(-.01,2.455,-.94);
   rim.position.set(2,3,2).add(target);rim.target.position.copy(target);
   sun.position.set(.65,2,-3).add(target);sun.target.position.copy(target);
   cam.position.set(-1.27,.07,-1.53).add(target);cam.lookAt(target);cam.updateMatrixWorld();
   scene.background=new T.Color(0xc5d1cf);scene.add(sun,sun.target,rim,rim.target,hemi);
   let old=null;
   window.setup=async before=>{
    const {createDriverLife}=await import(before?'/old.js':'/renderers/web/js/driver-life.js');
    const id='pa1904_otis_f_r_c1900_hans_johnson';
    const {scene:actor,animations}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/humans/web/anonymous_working_driver_1904.lod0.glb');
    actor.updateMatrixWorld(true);S.readyFigureSource(actor);S.dressSkin(actor);
    if(old)scene.remove(old);
    const root=old=new T.Group();root.rotation.y=Math.PI;root.add(actor);scene.add(root);
    const mixer=new T.AnimationMixer(actor);mixer.clipAction(animations.find(a=>a.name==='sit_drive_look_v2')).play();mixer.update(0);root.updateMatrixWorld(true);
    const life=createDriverLife({id,root,scene:actor});
    const W=n=>actor.getObjectByName(n).getWorldPosition(new T.Vector3());
    const clav=actor.getObjectByName('clavicle_l'),q0=clav.quaternion.clone().normalize();
    const axis=W('hand_l').add(W('hand_r')).multiplyScalar(.5).sub(W('pelvis')).setY(0).normalize().applyQuaternion(clav.getWorldQuaternion(new T.Quaternion()).invert());
    const dt=1/30;let prev=null;
    window.draw=(log,render)=>{
      mixer.update(dt);life.apply(dt,{moving:log.moving,distance_m:log.dist});root.updateMatrixWorld(true);
      const p=W('upperarm_l'),err=p.distanceTo(new T.Vector3(...log.shoulder)),q=clav.quaternion.clone().normalize();
      const dq=q0.clone().invert().multiply(q),roll=2*Math.atan2(new T.Vector3(dq.x,dq.y,dq.z).dot(axis),dq.w)*180/Math.PI;
      const step=prev?prev.angleTo(q)*180/Math.PI:0;prev=q;
      if(render)r.render(scene,cam);
      return {pic:render?r.domElement.toDataURL('image/jpeg',.97).split(',')[1]:null,step,roll,err,shoulder:p.project(cam).toArray()};
    }
   };
 });
 for(const b of [true,false]){
   const tag=b?'before':'after';mkdirSync(tag,{recursive:true});
   const logs=readFileSync(path.join(root,b?'old.log':'new.log'),'utf8').split('\n').filter(x=>x.startsWith('{"i":')).map(x=>JSON.parse(x));
   await page.evaluate(async b=>window.setup(b),b);
   let trace=[];
   for(const log of logs){
     const i=log.i,render=i%(Number(process.env.STRIDE)||1)===0;
     const {pic,...stats}=await page.evaluate(([log,render])=>window.draw(log,render),[log,render]);
     if(i%30===0)console.log(tag,i,JSON.stringify(stats),new Date());
     trace.push(stats);
     if(pic)writeFileSync(tag+'/'+i+'.jpg',Buffer.from(pic,'base64'));
   }
   console.log(tag,'peak',Math.max(...trace.map(t=>t.step)));
   writeFileSync(tag+'.json',JSON.stringify(trace));
 }
}finally{await browser.close();}
