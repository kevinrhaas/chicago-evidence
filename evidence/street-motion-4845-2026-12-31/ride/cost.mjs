import {registerHooks} from 'node:module';
import fs from 'node:fs';
const vendor = new URL('./renderers/web/vendor/three-0.185.1/', import.meta.url);
registerHooks({resolve(spec,context,next) {
  if(spec === 'three')return{url:new URL('three.module.js',vendor).href,shortCircuit:true};
  if(spec.startsWith('three/addons/'))return{url:new URL(spec.slice(6),vendor).href,shortCircuit:true};
  return next(spec,context);
}});
const {Heightfield}=await import('./renderers/web/js/terrain.js');
const {createStreetGrid}=await import('./renderers/web/js/street-grid.js');
const {figureGroundHeight}=await import('./renderers/web/js/deck-surface.js');
const {routeFor}=await import('./renderers/web/js/transport-loop.js');
const {horseLocal}=await import('./renderers/web/js/riding.js');
let hf=new Heightfield(), dir='data/terrain/epochs/e1871_postfire/';
const asJson=path=>JSON.parse(fs.readFileSync(path,'utf8'));
const bin=fs.readFileSync(dir+'heightfield.bin');hf.adopt(asJson(dir+'heightfield.json'),bin.buffer.slice(bin.byteOffset,bin.byteOffset+bin.length));
const terrain={surfaceHeight:(e,n)=>hf.sample(e,n), isWater:()=>false,pedestrianGroundCutAt:()=>true};
globalThis.fetch=async path=>new Response(fs.readFileSync(path));
let problems=[];
const streetGrid=await createStreetGrid({dataBase:new URL('data/',import.meta.url),sceneId:'1904',terrain,problems});
const ground=(e,n)=>figureGroundHeight(terrain,[],e,n,0,streetGrid.pedestrianHeight(e,n));
const config=asJson('data/transport/riding/saddle_horses.json');
const {saddleGround,placeSaddleHorse,blockedAt}=await import('./renderers/web/js/riding.js');
const {Group}=await import('three');
const root=new Group(),road=saddleGround(1904,streetGrid,ground);
const pts=[];
for(const row of config.riders.filter(r=>r.scene==='1904')){
 const route=routeFor(row.route),stats={id:row.id,blockedOld:0,blockedNew:0,added:0,coverage:0,off:0},dy=[];
 for(let s=0;s<route.length;s+=.5) {
  const p=route.at(s);p.bearing=Math.atan2(p.forwardE,p.forwardN)*180/Math.PI;
  const ask={standable:()=>true,ground,footprint:config.ride.footprint_m};
  let before=blockedAt(p.e,p.n,p.bearing,ask);ask.ground=road;
  let after=blockedAt(p.e,p.n,p.bearing,ask);
  if(before)stats.blockedOld++;if(after)stats.blockedNew++;if(!before&&after)stats.added++;
  if(streetGrid.carriagewayHeight(p.e,p.n)!=null){stats.coverage++;dy.push(ground(p.e,p.n)-road(p.e,p.n));}else stats.off++;
  pts.push(p);
 }
 console.log(stats, Math.min(...dy), Math.max(...dy));
}
function run(fn){
 let a=performance.now();
 for(let j=0;j<3;j++)for(const p of pts)placeSaddleHorse(root,p,config.ride.footprint_m,fn);
 return (performance.now()-a)*1000/(3*pts.length);
}
for(let i=0;i<3;i++){run(ground);run(road);}
const values=[[],[]];for(let i=0;i<11;i++){for(let j of i%2?[0,1]:[1,0]) values[j].push(run([ground,road][j]));}
console.log(pts.length,values.map(arr=>arr.sort((a,b)=>a-b)[5]));
