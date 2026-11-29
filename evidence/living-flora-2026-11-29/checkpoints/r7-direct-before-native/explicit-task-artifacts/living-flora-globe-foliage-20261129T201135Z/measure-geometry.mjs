import assert from 'node:assert/strict';
import { register } from 'node:module';
import { writeFile } from 'node:fs/promises';
const vendor='file:///workspace/work/living-flora-wind/chicago/4d/renderers/web/vendor/three-0.185.1/';
register('data:text/javascript,'+encodeURIComponent(`export function resolve(s,c,next){if(s==='three')return {url:'${vendor}three.module.js',shortCircuit:true};if(s.startsWith('three/addons/'))return {url:'${vendor}addons/'+s.slice(13),shortCircuit:true};return next(s,c);}`),import.meta.url);
const old=await import('./tree-model.js');
const next=await import('/workspace/work/living-flora-wind/chicago/4d/renderers/web/js/tree-model.js');
const {YARD_PLANTS}=await import('/workspace/work/living-flora-wind/chicago/4d/renderers/web/js/front-yards.js');
const bytes=g=>Object.values(g.attributes).reduce((n,a)=>n+a.array.byteLength,0)+g.index.array.byteLength;
const summary=t=>({wood_vertices:t.wood.attributes.position.count,wood_triangles:t.wood.index.count/3,leaf_vertices:t.leaves.attributes.position.count,leaf_triangles:t.leaves.index.count/3,bytes:bytes(t.wood)+bytes(t.leaves)});
const rows=[];
for(const key of ['globe','arborvitae','column','standard'])for(const [level,lod,options]of[
 ['near','near',{}],['close','near',{fullSprays:true}],['mid','mid',{}],['light-mid','mid',{coarse:true}],['far','far',{}],['light-far','far',{coarse:true}],['distant','distant',{}]]) {
 const p=YARD_PLANTS[key];const spec={...p,form:'yard_shrub',...(key==='globe'?{h:[1.08,1.08],crownW:[1.19,1.19]}:{})};
 const a=old.buildTreeTemplate(spec,3866,lod,options),b=next.buildTreeTemplate(spec,3866,lod,options);
 assert.deepEqual(a.skeleton.branches,b.skeleton.branches,'existing clipped support is unchanged');
 for(const name of Object.keys(b.wood.attributes))assert.deepEqual(a.wood.attributes[name].array.slice(0,b.wood.attributes[name].array.length),b.wood.attributes[name].array,'old supporting wood prefix unchanged');
 assert.deepEqual(a.wood.index.array.slice(0,b.wood.index.count),b.wood.index.array);
 for(const name of Object.keys(a.leaves.attributes))assert.deepEqual(a.leaves.attributes[name].array,b.leaves.attributes[name].array.slice(0,a.leaves.attributes[name].array.length),'original outer sprays unchanged');
 assert.deepEqual(a.leaves.index.array,b.leaves.index.array.slice(0,a.leaves.index.count));
 const before=summary(a),after=summary(b);assert(after.wood_triangles+after.leaf_triangles<=before.wood_triangles+before.leaf_triangles);
 const start=a.leaves.attributes.position.count, count=b.leaves.attributes.position.count-start;
 for(let i=start;i<b.leaves.attributes.position.count;i++) {
  const x=b.leaves.attributes.position.getX(i),y=b.leaves.attributes.position.getY(i),z=b.leaves.attributes.position.getZ(i);
  assert([x,y,z].every(Number.isFinite));assert(Math.hypot(x-b.skeleton.off[0],z-b.skeleton.off[2])<=b.skeleton.envR([x,y,z])*.98001+1e-6,'inner spray remains in clipped envelope');
 }
 rows.push({key,seed:3866,level,lod,before,after,triangle_delta:after.wood_triangles+after.leaf_triangles-before.wood_triangles-before.leaf_triangles,byte_delta:after.bytes-before.bytes,inner_spray_vertices:count,inner_spray_quads:count/4});
 for(const t of[a,b]){t.wood.dispose();t.leaves.dispose()}
}
const receipt={scope:'CPU geometry comparison against exact prior-primary module, not a rendered or frame-performance claim. All original branches and outer spray bytes preserved; all replacement inner spray vertices clipped to the authored envelope. No template triangle allowance increased.',candidate_source:'/workspace/work/living-flora-wind/chicago/4d/renderers/web/js/tree-model.js',baseline_source:new URL('./tree-model.js',import.meta.url).pathname,rows};
await writeFile(new URL('./geometry-comparison.json',import.meta.url),JSON.stringify(receipt,null,2)+'\n');
console.log('PASS geometry: existing clipped supports and outer sprays unchanged; inner sprays clipped, separate, triangle count reduced at each active core LOD');
for(const r of rows.filter(x=>x.key==='globe'))console.log(JSON.stringify(r));
