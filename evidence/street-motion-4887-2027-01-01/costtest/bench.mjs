// Run with Node 24. ../base and ../integrate are the two Chicago 4D checkouts.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
const at = path => new URL('../'+path, import.meta.url);
registerHooks({resolve(s,ctx,next) {return s==='three' ? {url:at('integrate/renderers/web/vendor/three-0.185.1/three.module.js').href,shortCircuit:true} : next(s,ctx);}});
const T=await import('three');
const versions=await Promise.all(['base','integrate'].map(v=>import(at(v+'/renderers/web/js/stack-smoke-1871.js'))));
const stacks=JSON.parse(readFileSync(at('integrate/data/landmarks/1871.json'))).smoke_stacks;
const f=stacks.find(s=>s.what==='a blast furnace');
const median=a=>[...a].sort((x,y)=>x-y)[Math.floor(a.length/2)];
function measure(label,steps,N=900){
 const readings=[[],[]];
 for(let k=-6;k<16;k++)for(const v of k%2?[0,1]:[1,0]){
   const start=process.cpuUsage();
   for(let i=0;i<N;i++)steps[v](i);
   const {user,system}=process.cpuUsage(start);
   if(k>=0)readings[v].push((user+system)/N);
 }
 // Midpoint of the two centre observations.
 const mid=a=>(median(a)-median(a.map(x=>-x)))/2;
 const delta=readings[1].map((x,i)=>x-readings[0][i]);
 console.log(label,...readings.map(a=>mid(a).toFixed(3)),'paired delta',mid(delta).toFixed(3),'MAD',mid(delta.map(x=>Math.abs(x-mid(delta)))).toFixed(3));
}
console.log('Node',process.version,'process CPU microseconds per step. Median of 16 alternating batches after six warmups. Before, after, paired delta and its MAD.');
const eye=new T.PerspectiveCamera();
eye.position.set(f.e,2,-f.n);
for(const [kind,list] of [['actual',stacks],['stress',[{...stacks[0],e:f.e,n:f.n},...stacks.slice(1)]]]){
 for(const tier of ['light','balanced','full']){
   const layers=versions.map(m=>m.createStackSmoke1871({stacks:()=>list,detail:()=>tier}));
   for(const l of layers) l.update(0,eye);
   assert.deepEqual(...layers.map(l=>l.census()));
   const {near,puffs}=layers[0].census();
   measure(kind+' '+tier+' '+near+' stacks '+puffs+' puffs',layers.map(l=>()=>l.update(1/60,eye)));
   layers.forEach(l=>l.dispose());
 }
}
const mods=await Promise.all(['base','integrate'].map(v=>import(at(v+'/renderers/web/js/transport-loop.js'))));
const row=JSON.parse(readFileSync(at('integrate/data/transport/driven/loops.json'))).rows.find(r=>r.scene==='1904');
const input=Array.from({length:3600},(_,i)=>({steer:Math.sin(i/20),throttle:Math.sin(i/60)}));
const actors=mods.map(m=>{
 const actor=m.createTransportLoop({...row,route:m.routeFor(row.route),heightAt:()=>0,assembly:{pose(){}}});
 actor.stop('boarding');assert(actor.takeReins());
 return actor;
});
measure('1904 steer & drive, flat test rig',actors.map(a=>i=>{a.drive(input[i]);a.update(1/60)}),input.length);
actors.forEach(a=>a.dispose());
