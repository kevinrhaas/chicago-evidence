// From chicago/4d, pass a baseline interiors/lib directory as argv[2].
// Diff packed inspection objects and lamps, including positions, across the 44 opera-house rooms.
import fs from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const lib=(dir,name)=>import(pathToFileURL(resolve(dir,name+'.mjs')));
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const row=read('interiors/landmarks/1871.json').landmarks.find(r=>r.id==='crosbys_opera_house_1871');
const run=async dir=>{
 const {landmarkRecord}=await lib(dir,'landmark');
 const {prepareEntry}=await lib(dir,'door');
 const {thingOf}=await lib(dir,'inspect');
 const building=landmarkRecord({...row,sidecar:read('data/sidecars/1871/'+row.id+'.json'),inset_m:row.wall_m,baseY:1.25});
 const plan=read('interiors/landmarks/'+row.plan);
 const library=read('interiors/library/rooms-1871.json');
 const kits={period:read('interiors/furniture/period-kit.json'),dressing:read('interiors/furniture/dressing-kit.json'),models:read('interiors/furniture/models.json')};
 const e=prepareEntry({building,authored:plan,library,kits});
 assert.ok(e.ok);
 const pack=e.inspect;
 const entries=Array.from({length:pack.n},(_,i)=>{
   const {id,...thing}=thingOf(pack,i,{kits,plan:e.plan});
   const box=Array.from(pack.box.slice(i*9,i*9+8));
   return {...thing,box};
 });
 return {entries,lamps:e.plan.lamps,e};
};
const before=await run(process.argv[2]), after=await run('interiors/lib');
function diff(a,b) {
 const pool=new Map();
 for(const v of b)pool.set(JSON.stringify(v),1+(pool.get(JSON.stringify(v))||0));
 return a.filter(v=>{
   const k=JSON.stringify(v);
   if(!pool.get(k))return true;
   pool.set(k,pool.get(k)-1);return false;
 });
}
const minus=diff(before.entries,after.entries),plus=diff(after.entries,before.entries);
const removedLamps=diff(before.lamps,after.lamps),addedLamps=diff(after.lamps,before.lamps);
const gallery=after.entries.filter(e=>e.room==='art_gallery');
const {cellGraph,visibleRooms}=await lib('interiors/lib','cells');
const {pickPacked,blocksInspection}=await lib('interiors/lib','inspect');
const {cellOf,layerAt}=await lib('interiors/lib','walk');
const {e}=after, graph=cellGraph(e.plan);
function probe(item) {
  const ix=after.entries.indexOf(item),room=e.inspect.room[ix];
  const b=item.box,y0=graph.rooms[room].y0;
  const focus=b.slice(0,3);
  const {bake}=e;
  for(const distance of [1.8,2.5,1.15,3,4,6,.65])for(let turn=0;turn<24;turn++){
    const a=Math.PI*turn/12;
    const c=cellOf(bake,b[0]+distance*Math.sin(a),b[2]+distance*Math.cos(a));
    if(c<0)continue;
    const l=layerAt(bake,c,y0);
    if(!l||l.kind[c]!==1||l.room[c]!==room||Math.abs(l.h[c]-y0)>.001)continue;
    const x=bake.x0+(c%bake.columns+.5)*bake.cell,z=bake.z0+(Math.floor(c/bake.columns)+.5)*bake.cell;
    const y=y0+1.68,o=[x,y,z],v=focus.map((q,i)=>q-o[i]),len=Math.hypot(...v),d=v.map(q=>q/len);
    const {rooms}=visibleRooms(graph,{x,y,z});
    if(!rooms.has(room))continue;
    const h=pickPacked(e.inspect,o,d,{rooms,far:12});
    if(h?.i!==ix||blocksInspection(e.plan,graph,rooms,o,d,h.t,()=>true))continue;
    return {index:ix,room:item.room,piece:item.piece,target:focus,eye:o,distance_m:h.t};
  }
  return {index:ix,room:item.room,piece:item.piece,target:focus,eye:null};
}
const probes=plus.map(probe);
const unpickable=probes.filter(p=>!p.eye);
const metadata=items=>items.map(({box,...rest})=>JSON.stringify(rest)).sort();
const recordsMatch=JSON.stringify(metadata(before.entries))===JSON.stringify(metadata(after.entries));
console.log(JSON.stringify({building:row.id,packed_before:before.entries.length,packed_after:after.entries.length,lamps_before:before.lamps.length,lamps_after:after.lamps.length,
  unchanged_inspection_metadata:recordsMatch,changed_positions:plus.length,positions_by_room:Object.fromEntries([...new Set(plus.map(v=>v.room))].map(k=>[k,plus.filter(v=>v.room===k).length])),
  changed_objects_pickable:probes.length-unpickable.length,
  method:'For each changed box, aim from a walkable same-room grid cell at 1.68 m eye height. Use visibleRooms, pickPacked with the 12 m interaction range and blocksInspection. Excludes rendered decor and door animation.',
  unpickable,probes,removed:minus,added:plus,removed_lamps:removedLamps,added_lamps:addedLamps,remaining_gallery_pieces:gallery.map(v=>({piece:v.piece,box:v.box}))},null,2));
assert.ok(recordsMatch);
assert.equal(removedLamps.length+addedLamps.length,0);
assert.equal(unpickable.length,0);
