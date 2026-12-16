// CPU probe. Layer density is a control value, not a rendered pixel count.
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const {HairBudget,HairDynamics,HAIR_QUALITY}=await import(pathToFileURL(process.cwd()+'/renderers/web/js/human-hair-dynamics.js'));
const label=process.argv[2],candidate=label==='candidate';
assert(candidate || label==='baseline');
function actor(id,distance,tied=false,triangles=9000) {
 const a={id,distance,root:{visible:true,position:{x:0,z:0}},heading:0,inRange:true,layer:true,density:1,uniform:{value:{}}};
 a.hair={runtime:new HairDynamics({uniform:a.uniform,triangles,tied,phase:0,setVisible:on=>a.layer=on,setDensity:d=>a.density=d})};
 a.hair.runtime.enable(false);
 return a;
}
function tip(a){const {x,y}=a.uniform.value;return Math.hypot(x,y)*1000}
function density(a){return a.layer?a.density:0}
const round=x=>Math.round(x*10000)/10000;
for (const hz of [30,60,120]) {
 const dt=1/hz;
 for(const [tier,count,triangles] of [['full',16,9000],['balanced',8,9000],['full',9,24000]]){
  const budget=new HairBudget(),q=HAIR_QUALITY[tier];
  const actors=Array.from({length:count+1},(_,i)=>actor(i,1+i/5,false,triangles));
  const a=actors[count-1],c=actors[count];
  const step=(dt,mode=tier)=>{
    a.root.position.x+=1.4*dt;
    const stats=budget.update(actors,dt,mode);
    const visible=actors.filter(a=>a.layer);
    assert.equal(stats.heads,visible.length);
    assert.equal(stats.triangles,visible.length*triangles);
    assert(stats.heads<=HAIR_QUALITY[mode].heads && stats.triangles<=HAIR_QUALITY[mode].triangles);
    assert(actors.every(a=>a.root.visible));
    return stats;
  };
  for(let i=0;i<=hz;i++) step(dt);
  assert.equal(density(a),1);assert.equal(density(c),0);
  const before=tip(a);
  c.distance=a.distance-.4;
  let maxDensityStep=0,firstStep=0,firstOffset=null,settle=null,minHeads=Infinity;
  for(let i=1;i<=hz;i++){
   const prev=[density(a),density(c)];
   const stats=step(dt);
   minHeads=Math.min(stats.heads,minHeads);
   const now=[density(a),density(c)];
   assert(now[0]<=prev[0] && now[1]>=prev[1]);
   const jump=Math.max(...now.map((v,k)=>Math.abs(v-prev[k])));
   if(i===1){firstStep=jump;firstOffset=tip(a)}
   maxDensityStep=Math.max(maxDensityStep,jump);
   if(now[0]===0&&now[1]===1&&settle===null)settle=i;
   if(i===2) {
     const pre=actors.map(a=>[density(a),tip(a)]);
     step(0);assert.deepEqual(actors.map(a=>[density(a),tip(a)]),pre);
   }
  }
  assert(settle&&settle/hz<=.28);assert.equal(minHeads,count);
  if(candidate) {
    assert(maxDensityStep<=7.5/hz+1e-10);
    assert(Math.abs(firstOffset-before)<.1);
  } else { assert.equal(maxDensityStep,1);assert.equal(firstOffset,0) }
  const row={label,hz,tier,heads:count,triangles:triangles*count,tipBefore_mm:round(before),tipNext_mm:round(firstOffset),maxDensityStep:round(maxDensityStep),settle_ms:round(settle*1000/hz)};
  console.log(JSON.stringify(row));
  // Turn around during an unfinished transfer, then restore Light immediately.
  c.distance=a.distance+1;
  for(let i=0;i<Math.ceil(.06*hz);i++)step(dt);
  const d=density(c);c.distance=a.distance-1;step(dt);
  if(candidate)assert(Math.abs(density(c)-d)<=7.5/hz+1e-10);
  step(dt,'light');assert(actors.every(a=>!a.layer&&tip(a)===0));
 }
 for (const tied of [true,false]) {
   const a=actor('motion',1,tied),h=a.hair.runtime;h.enable(true);let peak=0;
   for(let i=0;i<=4*hz;i++){
     const t=i/hz;a.heading=105*Math.sin(2*t);a.root.position.x=t*1.4;
     h.advance(dt,a,HAIR_QUALITY.full,4*Math.sin(t*3),2*Math.sin(t*5));
     const before=tip(a);peak=Math.max(peak,before);
     if(i===hz*2){h.advance(0,a,HAIR_QUALITY.full);assert.equal(tip(a),before);}
   }
   assert(peak<=(tied?2:8)+1e-8);
   console.log(JSON.stringify({label,hz,scenario:'turns, gusts and held frame',tied,peak_mm:round(peak)}));
 }
}
