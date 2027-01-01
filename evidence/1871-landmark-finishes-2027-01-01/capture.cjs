const fs=require('fs'), path=require('path'),http=require('http'),{chromium}=require('playwright');
const [variant='base',house='sherman',size='desktop',hour='12:00']=process.argv.slice(2);
const [building,shots]=JSON.parse(fs.readFileSync(path.join(__dirname,'shots.json'),'utf8'))[house]; const id=building+'_1871';
const root=path.resolve(process.env.SHOTS_ROOT||process.cwd());
if(!['wood-base','wood-final'].includes(variant)||!['mobile','desktop'].includes(size)||!['12:00','17:30'].includes(hour)) throw Error('unknown variant, viewport or time');
const out=path.resolve(__dirname,'replayed',variant,house,size,hour.replace(':',''));
let src=fs.readFileSync(root+'/tools/interior_view.js','utf8');
src=src.replace('async function load({','async function load({').replace('  record = building;',`
  const id=building.id;
  const l=(await json('interiors/landmarks/1871.json')).landmarks.find(l=>l.id===id);
  const sidecar=await json('data/sidecars/1871/'+id+'.json');
  const plan=await json('interiors/landmarks/'+l.plan);
  const {landmarkRecord}=await import('../interiors/lib/landmark.mjs');
  building=landmarkRecord({...l,sidecar,inset_m:l.wall_m,baseY:1.25});
  record=building;
`).replace('THREE, scene, walker, contextCity, world, libs, problems,','THREE, scene, walker, world, libs, problems, interactions:{add(){},remove(){}},drawsInside: () => (innerWidth<480?60:160), landmarks: [{id,record,plan}],')
.replace('return { plan: view.plan, census: summary() };','return {installed: !!view.plan, census: summary() };')
.replace('const view = {',`
function settings(hour, action) {
 if (hour) world.setSunTime(hour);
 const b=entry.entries.get(record.id), thing=entry.lamps;
 if (action==='auto') {b.light.bake.lampsSet.clear();b.light.sig=null;}
 if (['out','lit'].includes(action) && thing?.state!==action) {
   if (!thing)throw Error('no lamp');
   const opt=thing.actions[thing.state].find(m=>m.to===action);
   for (const step of opt.steps) step.run(1);
 }
 for(let i=0;i<1200;i++){tick();if(i>100&&!b.light.job)break}
}
const view={settings,`)
.replace("return renderer.domElement.toDataURL('image/png');",`
  renderer.getContext().finish();
  const b=entry.entries.get(record.id);
  return {lamp:entry.lamps?.state,lampId:entry.lamps?.id, color:entry.census.light.balance, stops:entry.census.light.stops, exposure:renderer.toneMappingExposure, sunK:world.interiorDaylight().sunK, rooms:b.view.rooms.size, calls:renderer.info.render.calls, triangles:renderer.info.render.triangles,draws:entry.census.drawnMax,problems,inside:b.view.eyeRoom,png:renderer.domElement.toDataURL('image/png')};`);
if(process.env.TRIANGLES && size==='desktop'){
 src=src.replace('  renderer.render(scene, camera);', `
// Estimate a conservative per-instance view filter in an isolated colour pass.
// Count only generated geometry. Leave the material, ordering, matrices and
// submitted draws untouched. Projection and world matrices belong to this pass.
function submittedBounds(geo,obj,cam){
 if(!obj.userData.furniture?.generated||!obj.isInstancedMesh)return {};
 if(!geo.boundingBox)geo.computeBoundingBox();
 const frame=new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
 const local=new THREE.Matrix4(),world=new THREE.Matrix4(),bounds=new THREE.Box3();
 let intersecting=0;
 for(let i=0;i<obj.count;i++){
   obj.getMatrixAt(i,local);
   world.multiplyMatrices(obj.matrixWorld,local);
   bounds.copy(geo.boundingBox).applyMatrix4(world).expandByScalar(0.01);
   if(frame.intersectsBox(bounds))intersecting++;
 }
 return {intersecting};
}
  const batches=[],draw=renderer.renderBufferDirect,roomGroup=entry.entries.get(record.id).group;
  renderer.renderBufferDirect=function(cam, scene, geo, material, obj, group){
    const before=this.info.render.triangles,prior=this.info.render.calls;
    const result=draw.apply(this,arguments);
    const calls=this.info.render.calls-prior, triangles=this.info.render.triangles-before;
    let p=obj;while(p&&p!==roomGroup)p=p.parent;
    if(calls)batches.push({...submittedBounds(geo,obj,cam),interior:!!p,mesh:obj.name,geometry:geo.name,model:obj.userData.furniture?.model,generated:!!obj.userData.furniture?.generated,count:obj.isInstancedMesh?obj.count:1,calls,triangles});
    return result;
  };
  try{renderer.render(scene,camera)}finally{renderer.renderBufferDirect=draw}
 `).replace('return {lamp:entry.lamps?.state','return {batches,lamp:entry.lamps?.state');
}
const mimes={'.html':'text/html','.js':'application/javascript','.mjs':'application/javascript','.json':'application/json','.wasm':'application/wasm','.ktx2':'image/ktx2','.glb':'model/gltf-binary','.png':'image/png'};
const server=http.createServer((req,res)=>{
 const p=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
 res.setHeader('Content-Type',mimes[path.extname(p)]||'application/octet-stream');
 if(p==='/tools/interior_view.html')return res.end(fs.readFileSync(root+'/tools/interior_view.html','utf8').replace('<head>', '<head><meta name="viewport" content="width=device-width, initial-scale=1">'));
 if(variant==='wood-base' && p.startsWith('/interiors/lib/')){
  const base=path.resolve(process.env.BASELINE),file=path.resolve(base+p);
  if(!file.startsWith(base+'/'))return res.writeHead(400).end();
  if(fs.existsSync(file))return res.end(fs.readFileSync(file));
 }
 if(p==='/tools/interior_view.js')return res.end(src);
 if(p==='/favicon.ico')return res.writeHead(204).end();
 for(const dir of [root]){
  const full=dir+p;
  if(!path.resolve(full).startsWith(dir+'/')||!fs.existsSync(full)||!fs.statSync(full).isFile())continue;
  return fs.createReadStream(full).pipe(res);
 }
 console.warn('404',p);res.writeHead(404).end();
});
(async()=>{
 fs.mkdirSync(out,{recursive:true});await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage']});
 try{
 const page=await browser.newPage({viewport:size==='mobile'?{width:390,height:780}:{width:1280,height:800},deviceScaleFactor:1,reducedMotion:'reduce',isMobile:size==='mobile',hasTouch:size==='mobile'});
 page.on('pageerror',e=>console.error('error',e.stack)); page.on('console',m=>{if(['error','warning'].includes(m.type()))console.log(m.type(),m.text().slice(0,1100))});
 await page.goto('http://127.0.0.1:'+server.address().port+'/tools/interior_view.html');await page.waitForFunction(()=>window.viewReady,{},{timeout:60000});
 if(size==='mobile'&&await page.evaluate(()=>innerWidth)!==390)throw Error('Wrong mobile viewport');console.log(root,house,size,hour);
 const info=await page.evaluate(({id,hour,generated})=>window.view.load({building:{id},hour,generated,cloth:innerWidth<480?128:256}),{id,hour,generated:size==='desktop'});
 console.log(info);
 if(!info.installed)throw Error('not installed');
 const reads={};
 const views=Object.keys(shots).map(n=>[n,n]);
 for (const [name,k,time,action] of views) {
  if(process.env.ONLY && !process.env.ONLY.split(',').includes(name))continue;
  const pose=shots[k], [x,z,tx,tz,y,pitch]=pose;
  if(time||action)await page.evaluate(([t,a])=>window.view.settings(t,a),[time,action]);
  const {png,...meta}=await page.evaluate(o=>window.view.shoot(o),{x,z,y,eye:1.66,pitch,yaw:Math.atan2(tx-x,z-tz)*180/Math.PI,fov:70});
  console.log(name,meta);reads[name]={pose,...meta};fs.writeFileSync(out+'/'+name+'.png',Buffer.from(png.split(',')[1],'base64'));
 }
 fs.writeFileSync(out+'/log.json',JSON.stringify({info,reads},null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1}).finally(()=>server.close());
