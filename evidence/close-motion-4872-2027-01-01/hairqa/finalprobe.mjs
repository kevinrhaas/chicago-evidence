import * as O from '../base/renderers/web/js/human-hair-dynamics.js';
import * as N from '../integrate/renderers/web/js/human-hair-dynamics.js';
import assert from 'node:assert/strict';
const create=(lib,tied)=> new lib.HairDynamics({tied,uniform:{value:{}}});
const pose=h=>[h.spring.x,h.spring.z,h.spring.vx,h.spring.vz,h.time,h.kickX,h.kickZ];
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])*1000;
const actor={root:{position:{x:0,z:0},rotation:{y:0}}};
function run(lib,tied,rate,v,heading=0) {
  const h=create(lib,tied); let res=[];
  actor.root.rotation.y=heading;
  for(let i=0;i<=1.2*rate;i++){
    actor.root.position.z=Math.min(i/rate,1)*v*Math.cos(heading);
    actor.root.position.x=Math.min(i/rate,1)*v*Math.sin(heading);
    h.advance(1/rate,actor,lib.HAIR_QUALITY.full,0,0);
    if(i===rate*1.1||i===Math.round(rate*1.1))res.push(h.spring.z*1000);
  }
  return +res[0].toFixed(4)
}
for(const tied of [false,true]) {
 for(const v of [.1,.2,.3,.3999,.4,.4001,.5,.8,1.2,2]) {
    const rates=[10,20,30,60,120,240];
    console.log({tied,v,base:rates.map(r=>run(O,tied,r,v)),new:rates.map(r=>run(N,tied,r,v))});
 }
}
let checks=0;
for (const tied of [false,true]) for(const detail of ['balanced','full','light']) {
  let h=create(N,tied),t=0,maxKick=0,held=0,swaps=0;
  const q=N.HAIR_QUALITY[detail];
  for(let i=0;i<20000;i++){
    const dt=i%127===0? .24:i%23===0?.135:i%19===0?0:[1/240,1/120,1/60,1/30,1/15][i%5];
    t+=dt;
    const jump=i%379===0;
    actor.root.position.z+=(jump? 12:dt*Math.cos(t*2)*(i%251<150?2.4:0));
    actor.root.position.x+=dt*Math.sin(t*2)*(i%251<150?2.4:0);
    actor.root.rotation.y=t*2;
    const prev=pose(h);
    h.advance(dt,actor,q,1.5,0.8);
    if(!dt){assert.deepEqual(pose(h),prev);held++}
    else if(jump||dt>=.2)assert.equal(Math.hypot(h.kickX,h.kickZ,h.velocityX,h.velocityZ),0);
    if(i%29===0){
      let n=create(N,tied);n.takePoseFrom(h);assert.deepEqual(pose(h),pose(n));h=n;swaps++;
    }
    if(i%191===0){h.enable(false);assert.equal(Math.hypot(h.spring.x,h.spring.z),0);h.enable(true)}
    assert(pose(h).every(Number.isFinite));
    assert(Math.hypot(h.spring.x,h.spring.z)<=q.motion_m*(tied?.25:1)+1e-10);
    maxKick=Math.max(maxKick, Math.hypot(h.kickX,h.kickZ));checks++;
  }
  assert(maxKick <= .40000001);
  console.log({tied,detail,maxKick,held,swaps,checks});
}
for(const tied of [false,true]){
 const a=create(O,tied),b=create(N,tied);
 let max=0;
 for(let i=0;i<=2000;i++){
   const dt=1/120,t=i*dt;
   actor.root.rotation.y=2*t;
   actor.root.position.x=(1-Math.cos(2*t))*.5;
   actor.root.position.z=(1-Math.cos(t))*.8;
   for(const h of [a,b])h.advance(dt,actor,N.HAIR_QUALITY.full);
   max=Math.max(max,dist(pose(a),pose(b)));
 }
 console.log({tied,normalMaxDiffMM:max});
 assert(max<.01)
}
