// T-4914. Probe both the isolated change and its composition with the steering patch.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const {rows}=JSON.parse(readFileSync(new URL('../turn/data/transport/driven/loops.json',import.meta.url)));
const arc=(x,y)=>Math.atan2(Math.sin(x-y),Math.cos(x-y));
async function examine(orig,trial){
 const [a,b]=await Promise.all([orig,trial].map(d=>import('../'+d+'/renderers/web/js/transport-loop.js')));
 const loop=b.roundedBlockRoute({bounds_enu_m:[0,0,12.001,20],corner_radius_m:6});
 const reversed=b.roundedBlockRoute({bounds_enu_m:[0,0,12.001,20],corner_radius_m:6,clockwise:true});
 const lshape=b.pathRoute({points_enu_m:[[0,0],[50,0],[50,25],[25,25],[25,50],[0,50]],corner_radius_m:6,corner_radii_m:[9,6,7,8,9,10]});
 let testCount=0;
 for(const route of [loop,reversed,lshape]){
   for(const ds of [.15,.033,1,route.length+.05]){
     for(let j=0;j<=128;j++){
       const start=j*route.length/128;
       let covered=0,turn=0;
       route.wheelSections(start,ds,(d,k)=>{
         assert.ok(d>0);
         if(d>1e-9)assert.ok(Math.abs(route.at(start+covered+d/2).curvature-k)<1e-12);
         covered+=d;turn+=d*k;
       });
       assert.ok(Math.abs(covered-ds)<1e-10);
       assert.ok(Math.abs(arc(route.at(start+ds).yaw-route.at(start).yaw,turn))<1e-10);
       testCount++;
     }
   }
 }
 console.log(orig,'to',trial,rows.length,'routes topped up with',testCount,'split-distance and heading tests');
 for(const hz of [30,60]){
   let ticks=0,changed=0,peak=0,peakRear=0,peakNet=0;
   for(const row of rows){
     const poses=[];
     const sim=[a,b].map((m,i)=>m.createTransportLoop({...row,route:m.routeFor(row.route),assembly:{pose(p){poses[i]=p;}},heightAt:()=>0}));
     const last=[0,0,0,0];
     for(let t=0;t<60*hz;t++){
       for(const obj of sim)obj.update(1/hz);
       ticks++;
       for(const k of ['yaw','height','e','n','steering','totalDistance','distance','roll','pitch'])assert.equal(poses[0][k],poses[1][k]);
       let any=false;
       for(let i=0;i<4;i++){
         const net=arc(poses[0].wheelRotation[i],poses[1].wheelRotation[i]),step=Math.abs(arc(net,last[i])),r=1000*row.wheel_radii_m[i];
         last[i]=net;
         if(step>1e-9)any=true;
         peakNet=Math.max(peakNet,r*Math.abs(net));peak=Math.max(peak,r*step);
         if(i<2)peakRear=Math.max(peakRear,r*step);
       }
       if(any)changed++;
     }
     for(const obj of sim)obj.dispose();
   }
   console.log({hz,ticks,changed,peakStepMm:peak,peakRearMm:peakRear,peakNetMm:peakNet});
 }
}
await examine('base','turn');
if(process.argv.includes('--joined'))await examine('integrate','joined');
