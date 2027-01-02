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
   if(moved){entry.update(dt);oldPose=here;}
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
    if(track){
     let ii=0;
     for(const m of [source,...pack.copies]){
      if(!m?.visible)continue;
      let j=0;
      for(let i=0;i<source.count;i++){
        const {level}=items[i];
        if(level<0||levels[level].geometry!==m.geometry)continue;
        for(let k=0;k<16;k++)if(m.instanceMatrix.array[16*j+k]!==source.instanceMatrix.array[16*i+k])throw new Error('matrix mismatch');
        for(let k=0;k<3;k++)if(m.instanceColor.array[3*j+k]!==source.instanceColor.array[3*i+k])throw new Error('colour mismatch');
        j++;ii++;
      }
      if(j!==m.count)throw new Error('row mismatch');
     }
     if(ii!==n)throw new Error('bad submitted count');
    }
    if(actual!==n)throw new Error('count mismatch '+JSON.stringify({meta,actual,n}));
   }
   previousLabel=label; metrics.total+=vis;
   if(aspect<2){
     metrics.maxDesktop=Math.max(metrics.maxDesktop,tris);
     metrics.maxMinimumDesktop=Math.max(metrics.maxMinimumDesktop,min);
     if(tris>lim.triangles_inside||draws>cap)metrics.failRegular++;
   }else{
     metrics.maxWide=Math.max(metrics.maxWide,tris);
     metrics.maxMinimumWide=Math.max(metrics.maxMinimumWide,min);
     if(tris>lim.triangles_inside||draws>cap)metrics.failWide++;
   }
   if(min>metrics.min){metrics.min=min;metrics.minAt=meta;}
   if(changed>metrics.maxChange){metrics.maxChange=changed;metrics.changeAt=meta;}
   if(dlevel===0)metrics.nearestFull++;
   if(dlevel>0){metrics.nearestOver++;if(dsize>metrics.maxNearest)metrics.maxNearest=dsize;}
  }
  const areas=[];
  metrics.maxDesktop=0;metrics.maxWide=0;metrics.maxMinimumDesktop=0;metrics.maxMinimumWide=0;
  metrics.failRegular=0;metrics.failWide=0;
  if(who==='gallery'){
    for(const [x,z,floor,pitch,label] of [[0.55,-2.15,5.6,-27,'circle'],[0,5,0,-20,'aisle'],[0,15.6,1.1,15,'stage']]){
      for(let yaw=0;yaw<=360;yaw++)render(x,z,floor,yaw,pitch,1.6,70,label,true);
    }
  }
  for(const room of plan.rooms){
   if(!/circle|parquet|stage/.test(room.id)&&!/dining|hotel_public|hotel_exchange/.test(room.kind))continue;
   const poly=room.polygon??room.outline;
   const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]);
   const floor=plan.levels[room.level].floor_m;
   const x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs);
   let count=0;
   for(let j=0;j<=4;j++)for(let i=0;i<=4;i++){
    let tx=x0+.55+i*(x1-x0-1.1)/4,tz=z0+.55+j*(z1-z0-1.1)/4;
    const c=cellOf(bake,tx,tz),s=standAt(bake,c,floor);
    if(!s?.walk||plan.rooms[s.layer.room[c]]?.id!==room.id)continue;
    count++;
    for(let yaw=0;yaw<360;yaw+=30)for(const pitch of [-30,0,18])for(const [ar,fov] of [[1.6,70],[2.4,90]])render(tx,tz,s.y,yaw,pitch,ar,fov,room.id);
   }
   areas.push([room.id,count]);
  }
  metrics.area=areas;
  for(const v of sample(who,'motion',31))render(v.x,v.z,v.y,180-v.yaw,v.pitch,1.6,v.fov,v.key);
  times.sort((a,b)=>a-b);metrics.cpuMedian=times[times.length>>1];metrics.cpu95=times[Math.floor(times.length*.95)];metrics.cpuPeak=times.at(-1);delete metrics.maxSelectionMs;
  console.log(JSON.stringify(metrics));stats.push(metrics);
  fs.writeFileSync(OUTPUT_FILE,JSON.stringify({stats,overs:overs.slice(0,50),drops,closeChanges},null,2));
  console.log('end',new Date(),who,tier);
 }
 entry.dispose();
}
