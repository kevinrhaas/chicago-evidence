const { chromium }=require("playwright"), fs=require('node:fs'),path=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:'/tmp/chromium',headless:true,args:['--enable-unsafe-swiftshader','--no-sandbox','--disable-dev-shm-usage']});
 try {
 const p=await b.newPage();
 await p.route('**/*',route=>{
   const name=decodeURIComponent(new URL(route.request().url()).pathname);
   if(name==='/') return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/renderers/web/vendor/three-0.185.1/three.module.js","three/addons/":"/renderers/web/vendor/three-0.185.1/addons/"}}</script>'});
   const loc=path.resolve('.'+name);
   if(!loc.startsWith(process.cwd()+'/')||!fs.existsSync(loc))return route.fulfill({status:404,body:'absent'});
   return route.fulfill({path:loc});
 });
 p.on('console',msg=>console.log(msg.text().slice(0,350)));p.on('pageerror',e=>console.log(e.message.slice(0,350)));
 await p.goto('http://localhost/');
 await p.evaluate(async()=>{
 const THREE=await import('three'),{ GLTFLoader }=await import('three/addons/loaders/GLTFLoader.js'),{MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const m=name=>import('/renderers/web/js/'+name+'.js'),json=url=>fetch(url).then(r=>r.json()), dataBase=new URL('/data/',location.href),assetBase=new URL('/assets/',location.href);
 const {Heightfield}=await m('terrain'),{createStreetGrid}=await m('street-grid'),{figureGroundHeight}=await m('deck-surface'), {definitelyCutByRedMask}=await m('pedestrian-ground'),{routeFor}=await m('transport-loop'), riding=await m('riding');
 const {fitTack}=await m('saddlery'),{applyHorseAppearance}=await m('horse-appearance'),{createRiderPose,saddleTargets}=await m('rider-pose'),{createHorseGait,clipFromJson}=await m('horse-rig');
 const hf=new Heightfield(),dir='/data/terrain/epochs/e1871_postfire/';
 hf.adopt(await json(dir+'heightfield.json'),await (await fetch(dir+'heightfield.bin')).arrayBuffer());
 let box;
 const terrain={surfaceHeight:(e,n)=>hf.sample(e,n),isWater:()=>false,setGroundCut:({x0,z0,width,depth})=>box=new THREE.Vector4(x0,z0,1/width,1/depth),pedestrianGroundCutAt:(e,n,mask)=>definitelyCutByRedMask(mask,box,e,n)};
 const problems=[],streets=await createStreetGrid({terrain,sceneId:'1904',dataBase,assetBase,problems});
 console.log('STREETS',JSON.stringify(problems),streets.census.textured);
 const floor=(e,n)=>figureGroundHeight(terrain,[],e,n,0,streets.pedestrianHeight(e,n)),road=riding.saddleGround(1904,streets,floor);
 const config=await json('data/transport/riding/saddle_horses.json'),row=config.riders.find(r=>r.id==='rider_groom_1904'),route=routeFor(row.route),loops=await json('data/transport/driven/loops.json'),spec=loops.horse_models[config.horse_model];
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),get=uri=>loader.loadAsync(uri);
 const root=(await get('renderers/web/'+spec.file)).scene,human=await get('assets/humans/web/'+row.asset+'.lod1.glb');
 const recipe=await json('data/transport/horse-coats.json');applyHorseAppearance(root,{recipe,sourceSha:spec.sha256,scene:'1904',row:row.coat_row??row.id,individual:'left'});
 root.updateMatrixWorld(true);const tack=fitTack(root,riding.tackFor(config,'1904',row));
 const actorRoot=new THREE.Group(),body=human.scene;actorRoot.add(body);root.add(actorRoot);
 const idle=human.animations.find(a=>a.name==='idle'),hm=new THREE.AnimationMixer(body);if(idle){hm.clipAction(idle).play();hm.update(0)}
 actorRoot.updateMatrixWorld(true);
 const pose=createRiderPose(body,actorRoot),walk=clipFromJson(await json('renderers/web/'+spec.walk_clip_file)),gait=createHorseGait(root,{walk,walkCycle_m:spec.stride_m}),f=riding.fitFor(config.fit,row.asset,'astride');
 const scene=new THREE.Scene();scene.background=new THREE.Color(0x908d79);scene.add(root,streets.group);
 const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.setSize(864,680);
 R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.13;
 const camera=new THREE.PerspectiveCamera(26.5,864/680,.1,45);
 const light=new THREE.DirectionalLight(0xffebc8,3.6),hemi=new THREE.HemisphereLight(0xeaf2ff,0xd8bda1,1.77);
 scene.add(hemi,light,light.target);light.castShadow=true;light.shadow.mapSize.set(1536,1536);
 Object.assign(light.shadow.camera,{near:.3,far:20,left:-4,right:4,top:4,bottom:-4});light.shadow.camera.updateProjectionMatrix();
 light.shadow.normalBias=.004;light.shadow.bias=-.00005;light.shadow.radius=2.5;
 root.traverse(o=>{if(o.isMesh){o.frustumCulled=false;o.castShadow=true;o.receiveShadow=true;}});
 streets.group.traverse(o=>{if(o.isMesh){o.receiveShadow=true;}});
 const hoof=[],v=new THREE.Vector3();
 root.traverse(m=>{
   if(!m.isSkinnedMesh)return;
   const {skinIndex,skinWeight}=m.geometry.attributes;
   for(let i=0;i<skinIndex.count;i++)for(let c=0;c<4;c++){
    if(skinWeight.getComponent(i,c)>0&&m.skeleton.bones[skinIndex.getComponent(i,c)].name.endsWith('_hoof')){hoof.push([m,i]);break;}
   }
 });
 const life={next:Infinity,look:0,want:0,nod:0,wantNod:0};
 const tail=riding.saddleTail(root,row.id);let last=0;
 window.draw=(k,after)=>{
   const dist=k/24*row.speed_m_s,p=route.at(390.25+dist);p.bearing=Math.atan2(p.forwardE,p.forwardN)*180/Math.PI;
   gait.advance(dist-last,row.speed_m_s,0);last=dist;
   if(after)tail.advance(gait,1/24);else tail.reset();
   riding.placeSaddleHorse(root,p,config.ride.footprint_m,road);
   const L=riding.riderLife(life,{level:gait.level,moving:gait.moving,phase:gait.phase,dt:0,now:k/24});
   const lean=riding.leanAt(f,gait.level)+L.lean;
   const t=saddleTargets(tack,f,{lean,rise:L.rise,give:L.give}),w=t.world(root);pose.apply({...w,look:L.look,sway:L.sway,nod:L.nod,...riding.bodyPose(f),reins:1});tack.update(t.rootFrame(root,pose));
   const y=streets.carriagewayHeight(p.e,p.n);
   const aim=new THREE.Vector3(p.e,1.17+y,-p.n+.32);
   camera.position.copy(aim).add(new THREE.Vector3(3.15,1.08,4.49));camera.lookAt(aim);
   light.target.position.copy(aim);light.position.copy(aim).add(new THREE.Vector3(6.8,5.5,-1.5));
   R.render(scene,camera);
   let gap=Infinity;
   for(const [m,i] of hoof){m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);gap=Math.min(gap,v.y-streets.carriagewayHeight(v.x,-v.z));}
   return {png:R.domElement.toDataURL('image/png').split(',')[1],gap,calls:R.info.render.calls,tris:R.info.render.triangles};
 };
 });
 fs.mkdirSync('evidence/animation',{recursive:true});
 let gaps=[];
 const n=+process.argv[2]||1;
 for(let k=0;k<n;k++){
   let g={k};
   for(const side of ['before','after']){
     const {png,gap,calls,tris}=await p.evaluate(([k,s])=>window.draw(k,s==='after'),[k,side]);g[side]={gap,calls,tris};
     fs.writeFileSync('evidence/animation/'+side+'-'+String(k).padStart(3,'0')+'.png',Buffer.from(png,'base64'));
   }
   gaps.push(g);if(k%8===0)console.log(g);
 }
 fs.writeFileSync('evidence/gaps.json',JSON.stringify(gaps,null,2));
 }finally{await b.close()}
})().catch(e=>{console.error(String(e).slice(0,700));process.exit(1)});
