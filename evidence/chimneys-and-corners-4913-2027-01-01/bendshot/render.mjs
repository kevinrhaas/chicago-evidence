// T-4914. The front-right wheel of Hans's 1904 brougham entering an 18 m bend.
import {open} from '../capture/kit.mjs';
import {mkdirSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('.',import.meta.url));
const hz=20, rows=[], fast=process.env.TEST_ONLY;
const {page,browser}=await open();
try{
 await page.evaluate(async(hz)=>{
    const pre='/local/turn/', path=pre+'renderers/web/';
    const {createDrivenAssembly}=await import(path+'js/town-transport.js');
    const {applyCoachwork}=await import(path+'js/coachwork.js');
    const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
    const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
    await MeshoptDecoder.ready;
    const row=(await (await fetch(pre+'data/transport/driven/loops.json')).json()).rows.find(r=>r.id==='prairie_driven_brougham_loop_1904');
    const [west,,east]=row.route.bounds_enu_m, radius=row.route.corner_radius_m;
    const frontRight=Math.hypot(1,row.wheelbase_m/radius)+row.track_m/(2*radius);
    const approach=.03+20*.065, initial_distance_m=east-west-2*radius-approach;
    const fits={};
    for(const side of ['before','after']){
       const {routeFor,createTransportLoop}=await import('/local/'+(side==='before'?'base':'turn')+'/renderers/web/js/transport-loop.js');
       const glb=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(path+row.vehicle_file);
       const vehicle=glb.scene;
       applyCoachwork(vehicle,row.vehicle_finish,{wheelRadii_m:row.wheel_radii_m});
       const assembly=createDrivenAssembly({vehicle,driver:{root:new T.Group()},horse:{root:new T.Group(),advance(){},stop(){}},driverSeat_m:row.driver_seat_node_m,horseOffset_m:row.horse_offset_m,disposeVehicle(){}});
       const actor=createTransportLoop({...row,initial_distance_m,assembly,route:routeFor(row.route),heightAt:()=>0});
       const w=vehicle.getObjectByName('vehicle_wheel_front_right');

       const pivot=new T.Group();pivot.matrixAutoUpdate=false;
       vehicle.updateMatrixWorld(true);pivot.matrix.copy(vehicle.matrixWorld).invert();
       pivot.add(vehicle);scene.add(pivot);
       fits[side]={vehicle,pivot,w,last:w.rotation.x,actor,travel:0,origin:vehicle.matrix.clone(),start:actor.snapshot().total_distance_m};
    }
    // Same warm, lightly textured paver surface on each side provides fixed ground references.
    const plate=document.createElement('canvas');plate.width=plate.height=1024;
    const g=plate.getContext('2d');let seed=41;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647;}
    g.fillStyle='#635f55';g.fillRect(0,0,1024,1024);
    for(let j=0;j<16;j++){
      for(let i=-1;i<8;i++){
         const x=i*128+((j%2)*64),y=j*64;
         g.fillStyle='hsl(34,13%,'+(52+8*rnd())+'%)';
         g.beginPath();g.roundRect(x+1,y+1,126,62,4);g.fill();
         g.fillStyle='rgba(255,255,255,.2)';g.fillRect(x+6,y+1,116,2);
         g.fillStyle='rgba(0,0,0,.12)';g.fillRect(x+6,y+61,116,2);
      }
    }
    const px=g.getImageData(0,0,1024,1024);
    for(let j=0;j<px.data.length;j+=4){const m=38*(rnd()+rnd()-1);for(let k=0;k<3;k++)px.data[j+k]+=m;}
    g.putImageData(px,0,0);
    const tex=new T.CanvasTexture(plate);
    tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(22,22);tex.anisotropy=1;
    const ground=new T.Mesh(new T.PlaneGeometry(48,48),new T.MeshStandardMaterial({map:tex,color:0xe3e0dc,roughness:.93}));ground.rotation.x=-Math.PI/2;ground.rotation.z=1.6;ground.receiveShadow=true;const road=new T.Group();road.add(ground);road.matrixAutoUpdate=false;scene.add(road);
    const target=new T.Vector3(-.67,.355,1.18);
    cam.position.copy(target).add(new T.Vector3(-2.02,.87,.34));cam.lookAt(target);
    sun.position.copy(target).add(new T.Vector3(-3,3.1,4));sun.target.position.copy(target);
    sun.intensity=3.3;hemi.intensity=1.64;hemi.groundColor.set(0xbab1a2);
    scene.background=new T.Color(0xa0b0b6);scene.fog=new T.FogExp2(0xa0b0b6,.025);
    window.capture=(frame,output)=>{
      const pics={},data={frame};
      for(const [side,f] of Object.entries(fits)){
         for(const [key,k] of Object.entries(fits))k.pivot.visible=key===side;
         if(frame)f.actor.update(1/hz);
         // Keep the carriage at the origin, transforming fixed paving into its local frame.
         f.vehicle.updateMatrix();
         f.pivot.matrix.copy(f.vehicle.matrix).invert();
         f.pivot.matrixWorldNeedsUpdate=true;
         road.matrix.multiplyMatrices(f.pivot.matrix,f.origin);
         road.matrixWorldNeedsUpdate=true;
         const d=f.w.rotation.x-f.last;
         f.travel+=Math.atan2(Math.sin(d),Math.cos(d))*row.wheel_radii_m[3];
         f.last=f.w.rotation.x;
         const ds=f.actor.snapshot().total_distance_m-f.start;
         if(Math.abs(ds-frame*.065)>1e-7)throw Error('Unexpected distance '+ds);
         const ideal=Math.min(ds,approach)+Math.max(0,ds-approach)*frontRight;
         data[side]=Math.abs(f.travel-ideal)*1000;
         if(output){r.render(scene,cam);pics[side]=r.domElement.toDataURL().split(',')[1];}
      }
      return {pics,data};
    };
 },hz);
 for(const side of ['before','after'])mkdirSync(root+side,{recursive:true});
 for(let frame=0;frame<=60;frame++){
   const {pics,data}=await page.evaluate(([i,output])=>capture(i,output),[frame,!fast||[0,20,21,35,60].includes(frame)]);
   if([0,20,21,35,60].includes(frame))console.log(data);
   rows.push(data);
   for(const [side,pic] of Object.entries(pics))writeFileSync(root+side+'/'+frame+'.png',Buffer.from(pic,'base64'));
 }
 if(Math.abs(rows[21].before-1.36058)>.001||rows.some(row=>row.after>1e-7))throw Error('Unexpected arc measurements');
 if(!fast)writeFileSync(root+'frames.json',JSON.stringify({hz,rows},null,2));
}finally{await browser.close()}
