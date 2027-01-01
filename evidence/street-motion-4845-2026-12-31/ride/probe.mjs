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
console.log('problems',problems);
for(const row of config.riders.filter(r=>r.scene==='1904')){
 const route=routeFor(row.route);let ds=[],missing=0;
 for(let i=0;i<route.length;i+=.5){let {e,n}=route.at(row.initial_distance_m+i),y=ground(e,n),road=streetGrid.carriagewayHeight(e,n);
 if(i<1.5)console.log({i,e,n,y,road,gap:y-road});
 if(road!==null)ds.push(y-road);else missing++}
 console.log(row.id,ds.length,missing,Math.min(...ds),Math.max(...ds));
}
const p=routeFor(config.riders.find(r=>r.scene==='1904').route).at(414.5);
console.log(p,streetGrid.group.children.length);
for(const m of streetGrid.group.children.filter(m=>m.userData.cls==='carriageway')){
 const g=m.geometry; if(!g.boundingBox)g.computeBoundingBox();const {min,max}=g.boundingBox;
 if(min.x<p.e && max.x>p.e && min.z<-p.n && max.z>-p.n)console.log([m.name,m.material.name,m.material.color.getHexString(),g.attributes.position.count,m.userData.spans?.length,JSON.stringify(m.userData.spans?.[0])?.slice(0,150)]);
}
const g=routeFor(config.riders.find(r=>r.scene==='1904').route);for(const i of [336,360,395,401,408,410,414,420,426]){const p=g.at(i);console.log(i,p.e,p.n,p.forwardE,p.forwardN,streetGrid.carriagewayHeight(p.e,p.n),ground(p.e,p.n))}
