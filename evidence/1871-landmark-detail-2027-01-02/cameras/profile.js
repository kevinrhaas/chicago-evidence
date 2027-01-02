globalThis.fetch=async url=>new Response(fs.readFileSync(url));
const {shots,sample}=await import(POSES_FILE);
const targeted=process.argv.slice(3);
const overs=[],drops=[],stats=[],closeChanges=[],mins=[];
for(const who of (targeted.length?targeted:['gallery','sherman','palmer','tremont'])){
 const id=shots[who][0]+'_1871',reg=landmarks.find(l=>l.id===id);
 const plan=read('interiors/landmarks/'+reg.plan),sidecar=read('data/sidecars/1871/'+id+'.json');
 const record=landmarkRecord({...reg,sidecar,inset_m:reg.wall_m,baseY:1.25});
 let cap;
 const {entry,camera,walker,problems}=setup({record,sidecar,plan,generated,drawsInside:()=>cap??160});
 await entry.pending;
 assert.deepEqual(problems,[]);
 const x=entry.entries.get(id),{bake}=x.res;
 checkLighting(x,entry,plan);
 x.group.updateMatrixWorld();
 const packs=x.furniture.detail.packs;
 const P=new THREE.Vector3(), q=new THREE.Matrix4(), fr=new THREE.Frustum();
 const localCell=new THREE.Matrix4();
 console.log('start',new Date(),who,packs.length);
 for(const tier of ['desktop','chromebook']){
  const lim=read('tools/memory_ceilings.json').interiors.tiers[tier];cap=lim.draws_inside;
  const metrics={who,tier,n:0,total:0,fail:0,min:0,high:0,maxDraw:0,maxNearest:0,nearestFull:0,nearestOver:0,nearRows:0,nearReduced:0,nNearHist:0,maxChange:0,drops:0,maxSelectionMs:0};
  let previousLabel=null;const times=[];
  let oldPose='';
  function render(px,pz,floor,yaw,pitch,aspect=1.6,fov=70,label='sample',track=false){
   const meta={who,tier,label,px,pz,floor,yaw,pitch,aspect,fov};
   const [e,n]=door.toWorld(x.frame,px,pz),a=yaw*Math.PI/180;
   const [le,ln]=door.toWorld(x.frame,px+Math.sin(a),pz+Math.cos(a));
   const groundY=x.frame.y+floor,eyeY=groundY+1.66;
   Object.assign(walker.state,{e,n,groundY,eyeY});
   camera.aspect=aspect;camera.fov=fov;camera.updateProjectionMatrix();
   camera.position.set(e,eyeY,-n);camera.lookAt(le,eyeY+Math.tan(pitch*Math.PI/180),-ln);camera.updateMatrixWorld();
   const here=[px,pz,floor].join(',');const moved=here!==oldPose;
   if(moved){entry.cull();oldPose=here;}
   if(!x.view.rooms.size)return;
   if(x.furniture.dropped.length){metrics.drops++;if(drops.length<20)drops.push({...meta,dropped:x.furniture.dropped});}
   const t=performance.now();
   entry.beforeRender(camera);
   times.push(performance.now()-t);
   const {tris,draws}=drawCost(x,camera);
   entry.afterRender();
   metrics.n++;
   if(metrics.high<tris){metrics.high=tris;metrics.maxAt=meta;}
   if(metrics.maxDraw<draws){metrics.maxDraw=draws;metrics.drawAt=meta;}
   if(draws>cap||tris>lim.triangles_inside){metrics.fail++;if(metrics.fail===1)console.log('OVER',meta,tris,draws);overs.push({...meta,tris,draws});}
   fr.setFromProjectionMatrix(q.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(x.group.matrixWorld));
   let min=tris,dsize=Infinity,dlevel=null,changed=0,vis=0;
   for(const pack of packs){
    if(!pack.enabled)continue;
    const {source,levels,items}=pack;
    const available=levels.at(-1).triangles;
    let n=0;
    for(let i=0;i<source.count;i++){
      const item=items[i];
      const visible=fr.intersectsBox(item.box);
      if(visible!==(item.level>=0))throw new Error('frustum mismatch '+JSON.stringify(meta));
      if(!visible){item.qaLast=-1;continue;}
      n++;vis++;
      min-=levels[item.level].triangles-available;
      const d=P.copy(item.center).applyMatrix4(x.group.matrixWorld).distanceTo(camera.position);
      if(dsize>d){dsize=d;dlevel=item.level;}
      if(track&&label===previousLabel&&!moved&&item.qaLast>=0&&item.level!==item.qaLast){
       changed++;
       if(d<2.5){metrics.nNearHist++;if(closeChanges.length<40)closeChanges.push({...meta,model:source.userData.furniture.model,d,before:item.qaLast,to:item.level});}
      }
      if(d<2.5){metrics.nearRows++;if(item.level>0)metrics.nearReduced++;}
      item.qaLast=item.level;
    }
    const actual=[source,...pack.copies].filter(s=>s&&s.visible).reduce((a,b)=>a+b.count,0);
    if(actual!==n)throw new Error('count mismatch '+JSON.stringify({meta,actual,n}));
   }
   previousLabel=label; metrics.total+=vis;
   if(min>metrics.min){metrics.min=min;metrics.minAt=meta;}
   if(changed>metrics.maxChange){metrics.maxChange=changed;metrics.changeAt=meta;}
   if(dlevel===0)metrics.nearestFull++;
   if(dlevel>0){metrics.nearestOver++;if(dsize>metrics.maxNearest)metrics.maxNearest=dsize;}
  }
  for(const v of sample(who,'still',2))render(v.x,v.z,v.y,180-v.yaw,v.pitch,1.6,v.fov,v.key);
  const stands=sample(who,'extra',2);
  if(who==='gallery')stands.push({x:0,z:15.6,y:1.1,key:'stage'},{x:0,z:-6,y:10.2,key:'family'},{x:0,z:5,y:0,key:'aisle'});
  for(const {x:xp,z,y,key,pitch} of stands){
   for(let yaw=0;yaw<=360;yaw+=2)render(xp,z,y,yaw,pitch||-22,1.6,70,key+'Pan',true);
  }
  for(const {x:xp,z,y,key,pitch} of stands){
   for(let yaw=0;yaw<360;yaw+=30)for(const pp of [-30,0,15])render(xp,z,y,yaw,pp,2.4,80,key+'Wide');
  }
  times.sort((a,b)=>a-b);metrics.cpuMedian=times[times.length>>1];metrics.cpu95=times[Math.floor(times.length*.95)];metrics.cpuPeak=times.at(-1);delete metrics.maxSelectionMs;
  console.log(JSON.stringify(metrics));stats.push(metrics);
  fs.writeFileSync(OUTPUT_FILE,JSON.stringify({stats,overs:overs.slice(0,50),drops,closeChanges},null,2));
  console.log('end',new Date(),who,tier);
 }
 entry.dispose();
}
