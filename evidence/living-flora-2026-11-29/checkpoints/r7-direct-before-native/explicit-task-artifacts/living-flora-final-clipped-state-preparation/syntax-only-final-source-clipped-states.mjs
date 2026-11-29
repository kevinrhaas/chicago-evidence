#!/usr/bin/env node
// External CPU review: no browser, publisher, app writes or Native-pass claim.
import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { register } from 'node:module';
import { pathToFileURL } from 'node:url';
const root = '/workspace/work/living-flora/chicago/4d/';
const candidate = '/workspace/work/living-flora/chicago/4d/renderers/web/js/tree-model.js';
const baseline = '/workspace/work/living-flora-globe-foliage-20261129T201135Z/tree-model.js';
const out = "/workspace/work/living-flora-final-clipped-state-preparation/SYNTAX-ONLY-NOT-EXECUTED.json";
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const paths = [candidate, baseline, ...['tree-instances.js', 'front-yards.js', 'tree-phenology.js', 'season.js']
  .map(p => root + 'renderers/web/js/' + p)];
const bound = await Promise.all(paths.map(async path => ({ path, sha256: sha(await readFile(path)) })));
assert.equal(bound[0].sha256, 'dcc4f79b1770d5ac91be7d63a58777c0fa27b90bfac7e316973d6d7f249ee483');
assert.equal(bound[1].sha256, 'acc973417e0bdf39c57b2ac17e871b63364d0c229d357220fbc83971a5576ca2');
const primaryModel = pathToFileURL(root + 'renderers/web/js/tree-model.js').href;
const candidateURL = pathToFileURL(candidate).href;
const vendor = pathToFileURL(root + 'renderers/web/vendor/three-0.185.1/').href;
register(`data:text/javascript,${encodeURIComponent(`export async function resolve(s,c,next) {
  if(s==='three')return {url:${JSON.stringify(vendor + 'three.module.js')},shortCircuit:true};
  if(s.startsWith('three/addons/'))return {url:${JSON.stringify(vendor + 'addons/')}+s.slice(13),shortCircuit:true};
  const r=await next(s,c);
  if(r.url===${JSON.stringify(primaryModel)})return {url:${JSON.stringify(candidateURL)},shortCircuit:true};
  return r;
}`)}`, import.meta.url);
const THREE = await import('three');
const { buildTreeTemplate: make } = await import(candidateURL);
const { buildTreeTemplate: old } = await import(pathToFileURL(baseline).href);
const { TreeInstances } = await import(pathToFileURL(root + 'renderers/web/js/tree-instances.js').href);
const { YARD_PLANTS, seasonSpec } = await import(pathToFileURL(root + 'renderers/web/js/front-yards.js').href);
const { datedTreeCrown } = await import(pathToFileURL(root + 'renderers/web/js/tree-phenology.js').href);
const { seasonCrown } = await import(pathToFileURL(root + 'renderers/web/js/season.js').href);
const habits = ['arborvitae', 'column', 'globe', 'standard'];
const seasons = [['spring','1904-04-15'], ['summer','1904-07-15'], ['fall','1904-10-15'], ['winter','1904-02-15']];
const modes = [['near',{}], ['near',{ fullSprays:true }], ['mid',{}], ['mid',{coarse:true}],
  ['far',{}], ['far',{coarse:true}], ['distant',{}], ['distant',{coarse:true}]];
const rows = [], rigsRows = [];
const release = (...ts) => ts.forEach(t => { t.wood.dispose(); t.leaves.dispose(); });
const geomHash = (g, attrs = Object.keys(g.attributes)) => {
  const h = createHash('sha256');
  for (const name of attrs) h.update(name).update(Buffer.from(g.attributes[name].array.buffer,
    g.attributes[name].array.byteOffset, g.attributes[name].array.byteLength));
  h.update(Buffer.from(g.index.array.buffer,g.index.array.byteOffset,g.index.array.byteLength));
  return h.digest('hex');
};
const area = g => {
  const p=g.attributes.position, ix=g.index, a=new THREE.Vector3(), b=a.clone(), c=a.clone();
  let sum=0;
  for(let i=0;i<ix.count;i+=3) {
    a.fromBufferAttribute(p,ix.getX(i)); b.fromBufferAttribute(p,ix.getX(i+1)); c.fromBufferAttribute(p,ix.getX(i+2));
    sum+=b.sub(a).cross(c.sub(a)).length()/2;
  }
  return sum;
};
const finite = g => { for(const attr of Object.values(g.attributes)) for(const x of attr.array) assert(Number.isFinite(x)); };
const vset = (g,start=0) => {
  const p=g.attributes.position, result=new Set();
  for(let i=start;i<p.count;i++) result.add(`${p.getX(i)},${p.getY(i)},${p.getZ(i)}`);
  return result;
};
for(const key of habits) for(const seed of [1,3866,98765]) for(const [lod,options] of modes) {
  const spec={...YARD_PLANTS[key],form:'yard_shrub'};
  const full=make(spec,seed,lod,options), zero=make(spec,seed,lod,{...options,leafCover:0});
  const scaled=make(spec,seed,lod,{...options,leafScale:0.4}), scaleZero=make(spec,seed,lod,{...options,leafScale:0});
  assert(area(full.leaves)>0,`${key}/${seed}/${lod}: full live crown`);
  assert.equal(area(zero.leaves),0,`${key}/${lod}: bare has no leaf area`);
  assert.equal(area(scaleZero.leaves),0,`${key}/${lod}: no residual opaque leaf body with zero-sized leaves`);
  assert(area(scaled.leaves)>0 && area(scaled.leaves)<=area(full.leaves),`${key}/${lod}: small leaf cannot grow`);
  if(lod!=='distant')assert(area(scaled.leaves)<area(full.leaves),`${key}/${lod}: replacement fill shrinks with the leaf`);
  for(const t of [full,zero,scaled,scaleZero]) {finite(t.wood);finite(t.leaves);}
  const repaint=make({...spec,dark:0xfc00fd,light:0xfefe00},seed,lod,options);
  assert.equal(geomHash(full.wood),geomHash(repaint.wood),`${key}/${lod}: all opaque supporting wood is independent of leaf tint`);
  const dead=[];
  for(const deadKind of ['snag','log']) {
    const d=make({...spec,dead:deadKind},seed,lod,options); dead.push(d);
    assert.equal(area(d.leaves),0,`${key}/${lod}/${deadKind}: no live foliage`); finite(d.wood);
  }
  const low=make(spec,seed,lod,{...options,leafCover:.3}), high=make(spec,seed,lod,{...options,leafCover:.8});
  const lowOld=old(spec,seed,lod,{...options,leafCover:.3}), highOld=old(spec,seed,lod,{...options,leafCover:.8});
  const lowFill=vset(low.leaves,lowOld.leaves.attributes.position.count);
  const highFill=vset(high.leaves,highOld.leaves.attributes.position.count);
  for(const p of lowFill) assert(highFill.has(p),`${key}/${lod}: surviving interior spray stays put`);
  for(const [name,date] of seasons) {
    const dated=seasonSpec(key,spec,name,date), crown=datedTreeCrown(dated,seed,seasonCrown(name,date));
    assert.deepEqual(crown,{},`${key}/${name}: evergreen bypasses deciduous shedding`);
    const t=make(dated,seed,lod,{...options,...crown});
    assert.equal(geomHash(full.leaves,['position','normal','uv','aFlex']),geomHash(t.leaves,['position','normal','uv','aFlex']),
      `${key}/${lod}/${name}: evergreen crown unchanged`);
    assert.equal(geomHash(full.wood),geomHash(t.wood),`${key}/${name}: winter bronze changes no supporting wood`);
    release(t);
  }
  const deciduous={...spec,evergreen:false};
  const win=make(deciduous,seed,lod,{...options,...datedTreeCrown(deciduous,seed,seasonCrown('winter','1904-02-15'))});
  assert.equal(area(win.leaves),0,`${key}/${lod}: explicit deciduous clipped form is entirely bare`);
  const recoloured=make({...deciduous,dark:0xff00ff,light:0xffff00},seed,lod,{...options,leafCover:0});
  assert.equal(geomHash(win.wood),geomHash(recoloured.wood),`${key}/${lod}: no opaque green leaf body in bare wood`);
  rows.push({key,seed,lod,...options,full_leaf_area:area(full.leaves),small_leaf_area:area(scaled.leaves),
    surviving_inner_vertices:lowFill.size,evergreen_seasons:4,dead_states:2,deciduous_winter_leaf_area:0});
  release(full,zero,scaled,scaleZero,repaint,low,high,lowOld,highOld,win,recoloured,...dead);
}
// Live snapshots use the real current primary builder. Only its model import is redirected.
const yardLevels={full:{near:16,mid:70},balanced:{near:13,mid:55},light:{near:0,mid:28}};
const geometryRows = rig => Object.values(rig.batches).flatMap(set=>Object.values(set).map(b=>({
  name:b.name,sha256:geomHash(b.geometry),position:geomHash(b.geometry,['position']),area:area(b.geometry)})));
const visible = (rig,role) => {
  const result=[], m=new THREE.Matrix4();
  for(const set of Object.values(rig.batches)) { const b=set[role];
    for(const [i,slot] of b._instanceInfo.entries()) if(slot.active && b.getVisibleAt(i)) {
      b.getMatrixAt(i,m); result.push(m.elements[12]);
    }
  }
  return result.sort((a,b)=>a-b);
};
for(const level of ['full','balanced','light']) {
  const mats={woodMat:new THREE.MeshStandardMaterial(),leafMat:new THREE.MeshStandardMaterial({alphaTest:.5}),
    leafDepth:new THREE.MeshDepthMaterial({alphaTest:.5}),leafDistance:new THREE.MeshDistanceMaterial({alphaTest:.5})};
  const builds=[],near=new THREE.Vector3(12,1.7,4);
  try {
    for(const [name,date] of seasons) {
      const builder=new TreeInstances({level,levels:yardLevels,cull:true,variants:()=>1,fadeS:.6});
      for(const [i,key] of habits.entries()) builder.add(seasonSpec(key,{...YARD_PLANTS[key],form:'yard_shrub'},name,date),i*8,0,0);
      const rig=await builder.build({...mats,season:seasonCrown(name,date)}); builds.push(rig);
      rig.update(near);rig.settle(); assert.equal(rig.stats.stems,4);assert.deepEqual(visible(rig,'leaves'),[0,8,16,24]);
    }
    const summer=builds[1], before=geometryRows(summer), tris=summer.stats.triangles;
    for(const rig of builds) {
      const a=geometryRows(rig),b=before;
      assert.deepEqual(a.map(r=>r.position),b.map(r=>r.position),`${level}: independent all-season evergreen positions`);
    }
    builds[3].dispose();builds.splice(3,1);
    assert.deepEqual(geometryRows(summer),before,`${level}: disposing winter cannot consume summer buffers`);
    assert.deepEqual(visible(summer,'leaves'),[0,8,16,24]);
    let released=false;
    if(level==='full') {
      for(const set of Object.values(summer.batches)) for(const b of Object.values(set)) {
        const g=b.geometry;assert(g.userData.uploadReleased);
        for(const a of [...Object.values(g.attributes),g.index])a.onUploadCallback();
        assert.equal(g.attributes.position.array,null);assert.equal(g.index.array.length,0);
        for(let i=0;i<b._geometryCount;i++){b.getBoundingBoxAt(i,new THREE.Box3());b.getBoundingSphereAt(i,new THREE.Sphere());}
      }
      released=true;
    }
    // Mark two stems, move through all distance rings and culling, then restore.
    assert.equal(summer.setBare(e=>e<12),2);assert.equal(summer.stats.bare,2);
    for(const distance of [24,70,100,190,400,4]) {
      summer.update(new THREE.Vector3(12,1.7,distance),.1);summer.settle();
      assert(!visible(summer,'leaves').some(e=>e<12),`${level}: burned interior remains absent through LOD/cull`);
    }
    summer.update(near);summer.settle();
    assert.deepEqual(visible(summer,'wood'),[0,8,16,24]);assert.deepEqual(visible(summer,'leaves'),[16,24]);
    assert.equal(builds[0].stats.bare??0,0,`${level}: fire affects only its own live snapshot`);
    assert.equal(summer.setBare(null),2);assert.equal(summer.setBare(null),0);
    assert.deepEqual(visible(summer,'leaves'),[0,8,16,24]);assert.equal(summer.stats.triangles,tris);
    if(!released)assert.deepEqual(geometryRows(summer),before,`${level}: fire/reset preserves exact foliage geometry`);
    rigsRows.push({level,seasons:4,stems:4,summer_winter_independent:true,fire_states:['burned','LOD/cull','reset'],
      upload_release_checked:released,triangles_restored:tris});
  } finally {for(const rig of builds)rig.dispose();for(const m of Object.values(mats))m.dispose();}
}
for(const row of bound)assert.equal(sha(await readFile(row.path)),row.sha256,`source changed during review: ${row.path}`);
const receipt={schema:'living-flora-clipped-independent-cpu-review/v1',complete:true,time_utc:new Date().toISOString(),
  source_bindings:bound,template_cases:rows.length,template_rows:rows,actual_primary_builder:rigsRows,
  app_modified:false,browser_launched:false,native_gate_claimed:false,
  limitations:['CPU geometry and real builder state only; no screenshot, shader execution or frame-time verdict.',
    'Four evergreen yard recipes retain foliage; actual tub placements outside summer follow existing front-yard filtering.',
    'Full existing outer sprays may add fine wooden supporting twigs; this replacement adds no such wood.',
    'Unchanged distant binned cards cap to crown radius, so a partial positive leaf scale may retain their capped size; zero leaf scale is still empty.']};
await writeFile(out,JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});
console.log(`PASS ${rows.length} clipped template states, all four seasons/three real tiers, bare/dead/partial covers, independent snapshots and fire/LOD/reset after Full upload release`);
console.log(out);
