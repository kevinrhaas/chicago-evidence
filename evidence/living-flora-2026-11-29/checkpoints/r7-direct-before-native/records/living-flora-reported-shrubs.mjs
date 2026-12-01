// External real-place review. Candidate diagnostics and final qualification
// stay separate; no publication, source, geometry or material edits occur here.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';

const opts = {};
for (let i=2; i<process.argv.length; i+=2) {
  const key=process.argv[i]; assert(['--binding','--out'].includes(key) && process.argv[i+1]);
  assert(!(key in opts)); opts[key]=process.argv[i+1];
}
const W='/workspace/work', bindingPath=fs.realpathSync(opts['--binding']);
const out=fs.realpathSync(opts['--out']);
assert(/^\/tmp\/living-flora-reported-shrub-(candidate|final)-[A-Za-z0-9_-]+\//.test(out));
const hash=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const ref=file=>({path:fs.realpathSync(file),sha256:hash(file)});
const binding=JSON.parse(fs.readFileSync(bindingPath,'utf8')), bindingSha=hash(bindingPath);
assert(binding.schema==='living-flora-reported-shrub-source-binding/v1');
assert(['CANDIDATE_DIAGNOSTIC','FINAL'].includes(binding.mode));
const input=row=>{assert.equal(hash(row.path),row.sha256);return JSON.parse(fs.readFileSync(row.path,'utf8'));};
const protocol=input(binding.interface), cameraPlan=input(binding.camera_plan), site=binding.site;
const sourceGuard=()=>{
  assert.equal(hash(bindingPath),bindingSha);
  return JSON.parse(execFileSync('python3',[W+'/run_living_flora_reported_shrubs.py','--check-binding',bindingPath],
    {encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'},maxBuffer:1024*1024}));
};
const report={schema:'living-flora-reported-shrub-capture/v1',complete:false,mode:binding.mode,
  diagnostic_only:binding.mode!=='FINAL',release_qualification:false,head:binding.head,source_tree:binding.source_tree,
  committed_head_tree:binding.committed_head_tree,head_is_dirty_candidate:binding.head_is_dirty_candidate,
  binding:ref(bindingPath),helper:ref(process.argv[1]),part:binding.part,started_utc:new Date().toISOString(),
  page_errors:[],shader_errors:[],picture_errors:[],failed_responses:[],failed_requests:[],canceled_requests:[],console:[],rows:[],images:[]};
const reportPath=path.join(out,'report.json');assert(!fs.existsSync(reportPath));
const save=()=>fs.writeFileSync(reportPath,JSON.stringify(report,null,2)+'\n');save();
report.guard_before=sourceGuard();save();
const frontDoc=JSON.parse(fs.readFileSync(path.join(site,'data/front_yards/1904.json'),'utf8'));
const lot=frontDoc.lots.find(l=>l.parcel==='prairie_1824');assert(lot && lot.shrubs.length===2);
for(const p of protocol.reported_targets)assert.deepEqual(lot.shrubs[p.index],p.source_row);
const clearance=protocol.reported_close_camera_source_clearance;
assert.deepEqual(clearance.lot_frame,lot.frame);assert.equal(clearance.front_m,lot.front_m);assert.deepEqual(clearance.doors,lot.doors);
for(const p of protocol.reported_targets){
  const c=p.camera,yaw=c.yaw_deg*Math.PI/180,[e,n]=p.source_row;
  const eye=[e-Math.sin(yaw)*c.range_m,n-Math.cos(yaw)*c.range_m],delta=eye.map((v,i)=>v-lot.frame.origin[i]);
  const u=delta.reduce((s,v,i)=>s+v*lot.frame.along[i],0),v=delta.reduce((s,w,i)=>s+w*lot.frame.into[i],0);
  assert(Math.min(u,lot.frame.width_m-u,v,lot.front_m-v)>.3);
  assert(!lot.doors.some(([a,b])=>u>=a&&u<=b));assert(c.range_m>p.source_row[4]/2+.3);
  const recorded=clearance.proofs.find(r=>r.target_id===p.id);assert(recorded&&eye.every((v,i)=>Math.abs(v-recorded.eye_EN[i])<1e-9));
}
const actualTarget=(parcel,index)=>{
  const l=frontDoc.lots.find(x=>x.parcel===parcel),r=l?.shrubs[index];assert(r);
  const recipe={globe:'thuja_globe',column:'thuja_column',standard:'standard_ball'}[r[2]];assert(recipe);
  return{id:`front-yard.${parcel}.shrub.${index}`,parcel,index,e:r[0],n:r[1],plant:r[2],h:r[3],width:r[4],stand:r[6]||0,tub:r[7]||0,expected_species:recipe,expected_arch:recipe,source_row:r};
};
const targets=[actualTarget('prairie_1824',0),actualTarget('prairie_1824',1)];
const quartet=[4,5,6,7].map(i=>actualTarget('prairie_1729',i));
const standard=actualTarget('prairie_1729',1);assert(quartet.every(p=>p.plant==='column')&&standard.plant==='standard');
const dates=protocol.render_policy.actual_season_dates;
assert.deepEqual(dates,{spring:'1904-04-15',summer:'1904-07-01',fall:'1904-10-15',winter:'1904-02-15'});
const plan=[];
function addC(i,tier,season){plan.push({id:`cunningham-${i}-${tier}-${season}`,tier,season,kind:'cunningham',targets:[targets[i]],camera:protocol.reported_targets[i].camera});}
function addControls(){
  plan.push({id:'quartet-full-summer',tier:'full',season:'summer',kind:'quartet',targets:quartet,camera:cameraPlan.cameras.quartet});
  plan.push({id:'standard-full-summer',tier:'full',season:'summer',kind:'standard',targets:[standard],camera:cameraPlan.cameras.standard});
  plan.push({id:'quartet-light-summer',tier:'light',season:'summer',kind:'quartet',targets:quartet,camera:cameraPlan.cameras.quartet});
}
if(binding.part==='candidate-six'){addC(0,'full','summer');addC(1,'full','summer');addControls();addC(0,'light','winter');}
else if(binding.part==='shape-controls')addControls();
else{
  const tier=binding.part.replace('cunningham-','');assert(['full','balanced','light'].includes(tier));
  for(const season of ['summer','spring','fall','winter'])for(const i of [0,1])addC(i,tier,season);
}
report.expected_image_ids=plan.map(x=>x.id);report.targets={cunningham:targets,quartet,standard};save();
const smokePath=path.join(W,'living-flora/chicago/4d/tools/smoke_renderer.mjs'), stock=fs.readFileSync(smokePath,'utf8');
const p0=stock.indexOf('const pictureRefusalProbe = '),p1=stock.indexOf('\nconst PICTURE_WARNING',p0),d0=stock.indexOf('async function settlePictureWork('),d1=stock.indexOf('\nconst settledLine',d0);
assert(p0>=0&&p1>p0&&d0>=0&&d1>d0);
const probe=stock.slice(p0+'const pictureRefusalProbe = '.length,p1).trim().replace(/;$/,'');
const drain=Function(`const SETTLE_CAP_MS=60000,SETTLE_QUIET_MS=3000;return (${stock.slice(d0,d1).trim()});`)();
report.original_picture_helpers={path:smokePath,sha256:hash(smokePath),verbatim:true,cap_ms:60000,quiet_ms:3000};save();
const MIME={'.js':'text/javascript','.json':'application/json','.html':'text/html','.css':'text/css','.glb':'model/gltf-binary','.ktx2':'image/ktx2','.wasm':'application/wasm','.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml','.woff2':'font/woff2'};
const server=http.createServer((req,res)=>{
  try{
    let rel=decodeURIComponent(new URL(req.url,'http://local').pathname).replace(/^\/+/,''),file=path.resolve(site,rel||'index.html');
    assert(file===site||file.startsWith(site+path.sep));if(fs.statSync(file).isDirectory())file=path.join(file,'index.html');
    const s=fs.statSync(file);assert(s.isFile());res.writeHead(200,{'Content-Type':MIME[path.extname(file)]||'application/octet-stream','Content-Length':s.size});fs.createReadStream(file).pipe(res);
  }catch{res.writeHead(404);res.end('missing');}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin=`http://127.0.0.1:${server.address().port}`;
const require=createRequire(W+'/node22/lib/node_modules/reported-shrubs.cjs'),{chromium}=require('playwright');
let browser,context,page,signalClosing=false;const pictures=new Set();
process.on('SIGTERM',()=>{signalClosing=true;void(async()=>{try{await context?.close();await browser?.close();}finally{process.exit(143);}})();});
try{
  browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE,args:['--no-sandbox','--enable-unsafe-swiftshader']});
  context=await browser.newContext({viewport:{width:1280,height:800},deviceScaleFactor:1});page=await context.newPage();page.setDefaultTimeout(300000);
  await page.addInitScript({content:`(${probe})();`});
  const required=url=>new URL(url).origin===origin&&new URL(url).pathname!=='/favicon.ico';
  page.on('request',r=>{if(/\.(glb|ktx2|bin|png|jpe?g|webp)$/i.test(new URL(r.url()).pathname))pictures.add(r);});
  page.on('requestfinished',r=>pictures.delete(r));
  page.on('requestfailed',r=>{pictures.delete(r);const row={url:r.url(),error:r.failure()?.errorText,required:required(r.url())};(row.error==='net::ERR_ABORTED'?report.canceled_requests:report.failed_requests).push(row);save();});
  page.on('response',r=>{if(r.status()>=400){report.failed_responses.push({url:r.url(),status:r.status(),required:required(r.url())});save();}});
  page.on('pageerror',e=>{report.page_errors.push(String(e));save();});
  page.on('console',m=>{report.console.push({type:m.type(),text:m.text()});if(m.type()==='error'&&/THREE.WebGLProgram|GL_INVALID|shader error/i.test(m.text()))report.shader_errors.push(m.text());if(/^4D Chicago: picture (lost|refused)/.test(m.text())||/THREE.GLTFLoader.*Couldn't load texture/i.test(m.text()))report.picture_errors.push(m.text());save();});
  console.log('BOOT real1904 '+binding.mode);
  await page.goto(origin+'/1904/?device=standard&detail='+plan[0].tier,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.__chicago4d?.ready||window.__chicago4d?.error,null,{polling:500});
  assert(await page.evaluate(()=>!!__chicago4d.ready&&!__chicago4d.error));
  // Same early hold as original qa_vegetation_t3747: readiness, hold, welcome.
  await page.evaluate(()=>{const r=__chicago4d.renderer;window.__reportedShrubDraw=r.render;r.render=(s,c)=>c?.updateMatrixWorld?.();});
  report.boot_ready_early_hold=true;save();
  await page.waitForFunction(()=>['welcome','world'].includes(__chicago4d.welcome?.state),null,{polling:500});
  await page.evaluate(()=>{const a=__chicago4d;if(a.welcome.state==='welcome'&&!a.welcome.enter('spawn'))throw Error('Entry refused');document.exitPointerLock?.();document.getElementById('control-help-gotit')?.click();});
  await page.waitForFunction(()=>document.getElementById('gate')?.hidden===true);
  await page.evaluate(async()=>{
    const a=__chicago4d;a.renderer.setAnimationLoop(null);a.setAnimationHold(true);a.setGovernor(false);a.step();await a.timeOfDay.set('daytime');
    const releases=[],pending=new Set();window.__reportedShrubUnwrap=()=>{for(const f of releases)f();};
    const warm=a.programWarm;assertAPI(typeof warm?.rekey==='function','Actual warmer API');
    function assertAPI(ok,m){if(!ok)throw Error(m);}
    const originalRekey=warm.rekey;warm.rekey=function(...args){const p=originalRekey.apply(this,args);pending.add(p);const done=()=>pending.delete(p);p.then(done,done);return p;};releases.push(()=>{warm.rekey=originalRekey;});
    window.__reportedShrubStems=[];const mod=await import('/walk/js/tree-instances.js'),original=mod.TreeInstances.prototype.build;
    mod.TreeInstances.prototype.build=function(...args){const p=original.apply(this,args);if(this.name==='front-yards'){pending.add(p);p.then(()=>{window.__reportedShrubStems=this.stems.map(s=>({x:s.x,y:s.y,z:s.z,h:s.h,yaw:s.yaw,crownW:s.crownW,species:s.kind.spec.speciesId,arch:s.kind.spec.arch,evergreen:!!s.kind.spec.evergreen}));pending.delete(p);},()=>pending.delete(p));}return p;};releases.push(()=>{mod.TreeInstances.prototype.build=original;});
    window.__reportedShrubWait=async()=>{while(pending.size)await Promise.allSettled([...pending]);};
    window.__reportedShrubWarmState=()=>({observed_pending:pending.size,active:!!warm.active,counters:{...warm.counters}});
    await a.season.set('spring');await window.__reportedShrubWait();
  });
  await page.addStyleTag({content:'body > *:not(#view){visibility:hidden!important;}'});
  for(const item of plan){
    console.log('PREPARE '+item.id);
    await page.evaluate(async p=>{const a=__chicago4d;a.renderer.render=(s,c)=>c?.updateMatrixWorld?.();await a.setDetail(p.tier);await window.__reportedShrubWait();await a.season.set(p.season);await window.__reportedShrubWait();a.step();},item);
    const row=await page.evaluate(async item=>{
      const a=__chicago4d,c=item.camera,t=item.targets[0];
      if(typeof a.walker.surfaceAt!=='function')throw Error('Actual walking support API required');
      const sourceStems=item.targets.map(t=>{const found=window.__reportedShrubStems.filter(s=>Math.hypot(s.x-t.e,s.z+t.n)<.01);if(found.length!==1)throw Error('Exact actual target stem required '+t.id);return found[0];});
      let eye,target;
      if(item.kind==='cunningham'){
        const yaw=c.yaw_deg*Math.PI/180;eye=[t.e-Math.sin(yaw)*c.range_m,t.n-Math.cos(yaw)*c.range_m,c.eye_above_actual_walking_surface_m];target=[t.e,t.n,c.aim_above_actual_plant_root_m];
      }else{if(c.target_height_basis!=='actual-runtime-stem-midheight'||c.target_height_fraction!==.5)throw Error('Actual stem-height camera basis required');eye=[...c.eye_EN,c.eye_above_surface_m];target=[...c.target_EN,null];}
      const eyeY=a.walker.surfaceAt(eye[0],eye[1])+eye[2],targetY=item.kind==='cunningham'?sourceStems[0].y+c.aim_above_actual_plant_root_m:sourceStems.reduce((sum,s,i)=>sum+s.y+item.targets[i].h*c.target_height_fraction,0)/sourceStems.length;
      const yaw=Math.atan2(target[0]-eye[0],target[1]-eye[1])*180/Math.PI,pitch=Math.atan2(targetY-eyeY,Math.hypot(target[0]-eye[0],target[1]-eye[1]))*180/Math.PI;
      a.setFly(false);a.walker.teleport({local_e:eye[0],local_n:eye[1],yaw_deg:yaw,pitch_deg:pitch});a.step();
      a.camera.fov=c.fov_deg;a.camera.aspect=1280/800;a.camera.updateProjectionMatrix();a.camera.position.set(eye[0],eyeY,-eye[1]);a.camera.lookAt(target[0],targetY,-target[1]);a.camera.updateMatrixWorld();a.world.follow(a.camera.position);a.world.aim(a.camera);
      for(const name of ['streetTrees','frontYards','gardens','backYards']){const layer=a[name];if(typeof layer?.update!=='function'||typeof layer?.settle!=='function')throw Error(name+' actual update/settle required');layer.update(0,a.camera);layer.settle(a.camera);}
      const visible=()=>{
        a.frontYards.group.updateWorldMatrix(true,true);
        const slots=[],matrix=a.camera.matrixWorld.clone(),local=a.camera.matrixWorld.clone();a.frontYards.group.traverse(o=>{if(!o.isBatchedMesh)return;let ancestorsVisible=true;for(let parent=o;parent;parent=parent.parent)if(!parent.visible)ancestorsVisible=false;const layerCompatible=o.layers.test(a.camera.layers);if(!ancestorsVisible||!layerCompatible||o.material.visible===false)return;for(const [i,s]of o._instanceInfo.entries()){
          if(!s.active||!o.getVisibleAt(i))continue;o.getMatrixAt(i,local);matrix.multiplyMatrices(o.matrixWorld,local);const p=item.targets.find(t=>Math.hypot(matrix.elements[12]-t.e,matrix.elements[14]+t.n)<.02);if(!p)continue;
          const range=o.getGeometryRangeAt(o.getGeometryIdAt(i)),color=o.geometry.attributes.color;let green=null;
          if(color?.array?.length){green=0;for(let v=range.vertexStart;v<range.vertexStart+range.vertexCount;v++)if(color.getY(v)>color.getX(v)+.01&&color.getY(v)>color.getZ(v)+.01)green++;}
          const mat=o.material,depth=o.customDepthMaterial,distance=o.customDistanceMaterial;
          slots.push({target_id:p.id,batch:o.name,instance:i,matrix:matrix.toArray(),instance_matrix:local.toArray(),object_matrix_world:o.matrixWorld.toArray(),object_ancestors_visible:ancestorsVisible,camera_layers_compatible:layerCompatible,material_visible:mat.visible,geometry_id:o.getGeometryIdAt(i),geometry_range:range,cast_shadow:o.castShadow,material_name:mat.name,material_uuid:mat.uuid,alpha_test:mat.alphaTest,map_uuid:mat.map?.uuid||null,map_name:mat.map?.name||null,depth_alpha_test:depth?.alphaTest??null,depth_map_uuid:depth?.map?.uuid||null,distance_alpha_test:distance?.alphaTest??null,distance_map_uuid:distance?.map?.uuid||null,leaf_flutter:mat.userData.treeLeafFlutter?.value??null,green_vertex_count:green,retained_color_vertices:color?.array?.length?range.vertexCount:0});
        }});return slots;
      };
      const preQuietSlots=visible();a.renderer.render=window.__reportedShrubDraw;let quiet;
      for(let draw=1;draw<=40;draw++){const before={...a.programWarm.counters};a.renderer.shadowMap.needsUpdate=true;a.renderer.render(a.scene3d,a.camera);a.renderer.getContext().finish();const after={...a.programWarm.counters};quiet={draw,deferred_in_last_draw:(after.deferredDraws||0)-(before.deferredDraws||0),shadow_held_in_last_draw:(after.shadowHeld||0)-(before.shadowHeld||0),failed:after.failed||0};if(!quiet.deferred_in_last_draw&&!quiet.shadow_held_in_last_draw)break;await new Promise(requestAnimationFrame);}
      if(quiet.deferred_in_last_draw||quiet.shadow_held_in_last_draw||quiet.failed)throw Error('Real programs/shadows not quiet');
      // Match stock QA: the stability baseline follows a real quiet draw.
      const baselineSlots=visible(),statsBefore=JSON.parse(JSON.stringify(a.frontYards.stats));if(statsBefore.detail!==item.tier||statsBefore.mode!==item.season)throw Error('Actual grown front-yard layer did not apply requested tier/season');a.frontYards.settle(a.camera);a.frontYards.update(0,a.camera);const stableBefore={...a.programWarm.counters};a.renderer.shadowMap.needsUpdate=true;a.renderer.render(a.scene3d,a.camera);a.renderer.getContext().finish();const stableAfter={...a.programWarm.counters};
      if((stableAfter.deferredDraws||0)!==(stableBefore.deferredDraws||0)||(stableAfter.shadowHeld||0)!==(stableBefore.shadowHeld||0))throw Error('Real programs unquiet on verification');
      const slots=visible(),statsAfter=JSON.parse(JSON.stringify(a.frontYards.stats));
      const planOnly=s=>s.map(x=>{const result={...x};delete result.green_vertex_count;delete result.retained_color_vertices;return result;});
      const placementStats=s=>{const result=JSON.parse(JSON.stringify(s));if(result.grown)delete result.grown.saved;return result;};
      const placementBefore=placementStats(statsBefore),placementAfter=placementStats(statsAfter);
      const savedBefore=statsBefore.grown?.saved??null,savedAfter=statsAfter.grown?.saved??null;
      const savedCounter={before:savedBefore,after:savedAfter,delta:(savedAfter??0)-(savedBefore??0),source:'batch-instance.js instanceDraws: grown.saved is cumulative renderer-entry savings, not placement state'};
      const changes=(before,after,at='')=>{if(before&&after&&typeof before==='object'&&typeof after==='object')return [...new Set([...Object.keys(before),...Object.keys(after)])].flatMap(k=>changes(before[k],after[k],at?at+'.'+k:k));return JSON.stringify(before)===JSON.stringify(after)?[]:[{path:at,before_present:before!==undefined,after_present:after!==undefined,before,after}];};
      const distancePlanStable=JSON.stringify(planOnly(baselineSlots))===JSON.stringify(planOnly(slots))&&JSON.stringify(placementBefore)===JSON.stringify(placementAfter);
      const distanceProof={pre_quiet_slots:preQuietSlots,baseline_slots:baselineSlots,verification_slots:slots,stats_before:statsBefore,stats_after:statsAfter,placement_stats_before:placementBefore,placement_stats_after:placementAfter,cumulative_saved_entries:savedCounter,raw_stats_changes:changes(statsBefore,statsAfter),target_plan_changes:changes(planOnly(baselineSlots),planOnly(slots)),baseline_method:'Actual slots/stats after quiet real draw, then required settle/update(0) and a second quiet real draw; all placement/LOD/geometry/material/matrix/mode/detail fields compared. Only documented grown.saved and released CPU color-probe counts are separated from placement.'};
      if(!distancePlanStable)return{id:item.id,distance_plan_failure:distanceProof};
      const probes=item.targets.map(t=>{
        const stems=window.__reportedShrubStems.filter(s=>Math.hypot(s.x-t.e,s.z+t.n)<.01);
        if(stems.length!==1||!stems[0].evergreen||stems[0].species!==t.expected_species||stems[0].arch!==t.expected_arch||Math.abs(stems[0].h-t.h)>.001||Math.abs(stems[0].crownW-t.width)>.001)throw Error('Actual source target stem/species/arch mismatch '+t.id);
        const wood=slots.filter(s=>s.target_id===t.id&&s.batch.endsWith('-wood')),leaves=slots.filter(s=>s.target_id===t.id&&s.batch.endsWith('-leaves'));
        if(!wood.length||!leaves.length||wood.some(s=>!s.geometry_range.vertexCount)||leaves.some(s=>!s.geometry_range.vertexCount))throw Error('Actual target wood/leaf geometry missing '+t.id);
        if([...preQuietSlots,...baselineSlots,...slots].some(s=>s.target_id===t.id&&s.batch.endsWith('-wood')&&s.green_vertex_count!==null&&s.green_vertex_count!==0))throw Error('Opaque green wood remains '+t.id);
        if(leaves.some(s=>s.alpha_test!==.38||!s.map_uuid||s.material_name!=='timber-leaves'||(s.cast_shadow&&(s.map_uuid!==s.depth_map_uuid||s.map_uuid!==s.distance_map_uuid||s.alpha_test!==s.depth_alpha_test||s.alpha_test!==s.distance_alpha_test))))throw Error('Actual leaf cutout/shadow route mismatch '+t.id);
        if(wood.some(s=>s.material_name!=='timber-wood'))throw Error('Actual bark material route mismatch '+t.id);
        const shadowM={full:70,balanced:55,light:28}[item.tier],distance=Math.hypot(stems[0].x-a.camera.position.x,stems[0].z-a.camera.position.z);
        for(const s of [...wood,...leaves]){const shade=s.batch.includes('-shade-');if(s.cast_shadow!==shade||(distance<=shadowM&&!shade)||(distance>shadowM+3&&shade))throw Error('Actual stock shadow ring mismatch '+t.id);}
        if(leaves.some(s=>s.leaf_flutter!==(item.tier==='light'?0:1)))throw Error('Actual leaf flutter tier mismatch '+t.id);
        const base=a.camera.position.clone().set(t.e,stems[0].y,-t.n).project(a.camera),top=a.camera.position.clone().set(t.e,stems[0].y+t.h,-t.n).project(a.camera);
        if(![base,top].every(v=>Number.isFinite(v.x)&&Number.isFinite(v.y)&&v.z>-1&&v.z<1&&Math.abs(v.x)<1&&Math.abs(v.y)<1))throw Error('Actual target whole-height endpoints not framed '+t.id);
        return{target:t,stem:stems[0],projected_base:base.toArray(),projected_top:top.toArray(),wood_slots:wood.length,leaf_slots:leaves.length,shadow_ring:{distance_m:distance,shadow_m:shadowM,hysteresis_m:3,method:'Stock front-yard shadow ranges and TreeInstances shade/far flags; no renderer-quality setting enabled'}};
      });
      const lod=Object.fromEntries(['trees','streetTrees','frontYards'].map(n=>[n,{stems:a[n]?.stats?.grown?.stems||0,fading:a[n]?.stats?.grown?.fading??null}]));
      for(const [n,l]of Object.entries(lod))if(l.stems&&l.fading!==0)throw Error(n+' LOD not quiet');
      const warm=window.__reportedShrubWarmState();if(warm.observed_pending||warm.counters.failed)throw Error('Observed build/rekey pending/failure');
      return{id:item.id,tier:a.detail,season:a.season.current,date:a.season.sunDate,kind:item.kind,renderer_shadow_map_enabled:a.renderer.shadowMap.enabled,camera:{eye_EN_height:eye,target_EN_height:target,actual_eye_world:a.camera.position.toArray(),actual_target_world:[target[0],targetY,-target[1]],target_Y_basis:item.kind==='cunningham'?'actual target stem root+.55m':'mean of actual target stem root+half source height; stand/tub applied exactly once',yaw_deg:yaw,pitch_deg:pitch,fov:a.camera.fov,aspect:a.camera.aspect,basis:c},actual_targets:probes,visible_target_slots:slots,quiet:{programs:{...warm,...quiet},lod,front_distance_plan_stable:distancePlanStable,...distanceProof},problems:a.problems};
    },item);
    if(row.distance_plan_failure){report.failed_distance_plan=row;save();throw Error('Actual target distance plan changed at zero delta; full actual payload retained');}
    assert.equal(row.tier,item.tier);assert.equal(row.season,item.season);assert.equal(row.date,dates[item.season]);
    report.rows.push(row);save();const file=path.join(out,item.id+'.jpg');await page.screenshot({path:file,type:'jpeg',quality:90,timeout:120000});report.images.push({id:item.id,...ref(file),observed_date:row.date});save();console.log('CAPTURE '+file);
  }
  report.picture_teardown=await drain(page,()=>pictures.size);assert(report.picture_teardown.settled);
  assert(!report.page_errors.length&&!report.shader_errors.length&&!report.picture_errors.length);
  assert(!report.failed_responses.some(x=>x.required)&&!report.failed_requests.some(x=>x.required));
  await page.evaluate(()=>window.__reportedShrubUnwrap?.());await context.close();context=null;await browser.close();browser=null;
  assert(!report.page_errors.length&&!report.shader_errors.length&&!report.picture_errors.length);
  assert(!report.failed_responses.some(x=>x.required)&&!report.failed_requests.some(x=>x.required));
  report.guard_after=sourceGuard();assert.equal(report.images.length,plan.length);report.complete=true;report.completed_utc=new Date().toISOString();save();console.log('PASS '+binding.part);
}catch(error){
  report.failure=String(error.stack||error);save();throw error;
}finally{
  if(!signalClosing){await context?.close();await browser?.close();}
  await new Promise(resolve=>server.close(resolve));
}
