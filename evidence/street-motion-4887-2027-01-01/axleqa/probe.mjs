// T-4889. Compare front tyre travel to the renderer’s ground samples,
// projecting the hub chord on the midpoint tangent. No steering formula reused.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as original from '../base/renderers/web/js/transport-loop.js';
import * as revised from '../integrate/renderers/web/js/transport-loop.js';
const {rows}=JSON.parse(readFileSync(new URL('../integrate/data/transport/driven/loops.json',import.meta.url)));
const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
const stats={rows:rows.length,frames:0,refused:0,reversing:0,peakError_mm:[0,0]};
for(const row of rows)for(const hz of [30,60,120]) {
  let refuse=false;
  const pair=[original,revised].map(mod=>{
    let points=[],last;
    const actor=mod.createTransportLoop({...row,route:mod.routeFor(row.route),
      heightAt:(e,n)=>{points.push([e,n]);return 0},
      assembly:{pose(p){
        if(refuse){
          if(p.steering!==last.steering||p.totalDistance!==last.totalDistance) throw Error('refused');
          assert.deepEqual(p.wheelRotation,last.wheelRotation);return;
        }
        last={...p,hubs:points.slice(-2)};
      }}});
    actor.stop('boarding');assert(actor.takeReins());
    return {actor,pose:()=>last};
  });
  for(let i=0;i<hz*10;i++){
    const t=i/hz, steer=Math.sin(3*t+1),throttle=t<2?0:t<5?1:-1;
    refuse=t>=4&&t<4.4;
    const poses=pair.map(({actor,pose},j)=>{
      const a=pose();actor.drive({steer,throttle});actor.update(1/hz);const b=pose();
      if(refuse) assert.equal(a,b);
      const h=a.yaw+a.steering+wrap(b.yaw+b.steering-a.yaw-a.steering)/2;
      for(let k=0;k<2;k++){
        const [e,n]=a.hubs[k], [x,y]=b.hubs[k];
        const travel=(x-e)*Math.sin(h)-(y-n)*Math.cos(h);
        const roll=wrap(b.wheelRotation[k+2]-a.wheelRotation[k+2])*row.wheel_radii_m[k+2];
        stats.peakError_mm[j]=Math.max(stats.peakError_mm[j],1000*Math.abs(roll-travel));
      }
      return [b.e,b.n,b.yaw,b.steering,b.totalDistance,b.reversing,...b.wheelRotation.slice(0,2)];
    });
    assert.deepEqual(...poses);stats.frames++;if(refuse)stats.refused++;if(poses[1][5])stats.reversing++;
  }
  pair.forEach(x=>x.actor.dispose());
}
console.log(stats);
assert(stats.reversing>0&&stats.peakError_mm[1]<0.1&&stats.peakError_mm[0]>1);
