// Load the real CPU budget code on synthetic actors as in tools/test_human_hair_dynamics.mjs.
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const {HairBudget,HairDynamics,HAIR_QUALITY}=await import(pathToFileURL(process.cwd()+'/renderers/web/js/human-hair-dynamics.js'));
function actor(id,distance,tied=false) {
 const a={id,distance,root:{visible:true,position:{x:0,z:0}},heading:0,inRange:true,layer:true,uniform:{value:{}}};
 a.hair={runtime:new HairDynamics({uniform:a.uniform,triangles:9000,tied,setVisible:on=>a.layer=on})};return a;
}
function state(a){const {x,y}=a.uniform.value;return {enabled:a.layer,mm:Math.hypot(x,y)*1000};}
for(const hz of [30,60,120]){
 const dt=1/hz,b=new HairBudget();
 const actors=Array.from({length:17},(_,i)=>actor(i,1+i/5)),a=actors[15],c=actors[16];
 let prev,peak=0;for(let i=0;i<=hz;i++){a.root.position.x=1.4*i/hz;prev=b.update(actors,dt,'full');peak=Math.max(peak,state(a).mm)}
 const before=state(a);c.distance=a.distance-.4;
 const afterStats=b.update(actors,dt,'full'),after=state(a);
 assert(before.enabled&&!after.enabled&&state(c).enabled&&after.mm===0&&actors.every(x=>x.root.visible));
 assert.equal(afterStats.heads,16);assert.equal(afterStats.triangles,144000);
 console.log(JSON.stringify({hz,scenario:'17 synthetic heads, candidate crosses 0.35 m incumbent preference',before,after,heads:afterStats.heads,triangles:afterStats.triangles}));
 for (const tied of [true,false]) {
   const a=actor('motion',1,tied),h=a.hair.runtime;let peak=0;
   for(let i=0;i<=4*hz;i++){
     const t=i/hz;a.heading=105*Math.sin(2*t);a.root.position.x=t*1.4;
     h.advance(dt,a,HAIR_QUALITY.full,4*Math.sin(t*3),2*Math.sin(t*5));
     const before=state(a);peak=Math.max(peak,before.mm);
     if(i===hz*2){h.advance(0,a,HAIR_QUALITY.full);assert.deepEqual(state(a),before);}
   }
   assert(peak<=(tied?2:8)+1e-8);console.log(JSON.stringify({hz,scenario:'sinusoidal turns and gusts, held frame',tied,peak_mm:peak}));
 }
}
