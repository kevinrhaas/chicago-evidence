import assert from 'node:assert/strict';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { registerHooks } from 'node:module';

const here = new URL('../', import.meta.url);
const read = rel => fs.readFileSync(new URL(rel, here));
const vendor = new URL('renderers/web/vendor/three-0.185.1/', here).href;
const hooks = registerHooks({ resolve: (s, c, next) => s === 'three' ? { url: vendor + 'three.module.js', shortCircuit: true }
  : s.startsWith('three/addons/') ? { url: vendor + 'addons/' + s.slice(13), shortCircuit: true } : next(s, c) });
const THREE = await import(vendor + 'three.module.js');
const { clone } = await import(vendor + 'addons/utils/SkeletonUtils.js');
const { fitTack } = await import('../renderers/web/js/saddlery.js');
const { createRiderPose, saddleTargets } = await import('../renderers/web/js/rider-pose.js');
const { drapes, drapePoint, pressPoint, pressZone, pressLift, HABIT, habitCloth, habitRest, habitSheet, habitVertex, legBalls } = await import('../renderers/web/js/rider-drape.js');
const { garmentKind } = await import('../renderers/web/js/human-skirt.js');
const { createHorseGait, clipFromJson } = await import('../renderers/web/js/horse-rig.js');
const riding = await import('../renderers/web/js/riding.js');
const { gltfLoader, geometryOnly } = await import('./horse_walk_v2.mjs');
const { routeFor } = await import('../renderers/web/js/transport-loop.js');
const { footprintOfPose } = await import('../renderers/web/js/team-drive.js');
const { Heightfield } = await import('../renderers/web/js/terrain.js');
const { createStreetGrid } = await import('../renderers/web/js/street-grid.js');
const { figureGroundHeight } = await import('../renderers/web/js/deck-surface.js');
hooks.deregister();

let checks = 0;
const ok = (cond, msg) => { assert(cond, msg); checks++; };
const config = JSON.parse(read('data/transport/riding/saddle_horses.json'));
if (process.env.RIDING_SANITY) config.fit.iron_out_m = -.25; // a self-test: legs pulled into the barrel must fail
const loops = JSON.parse(read('data/transport/driven/loops.json'));
const spec = loops.horse_models[config.horse_model];
const YEARS = ['1812', '1835', '1904'];

const loader = await gltfLoader();
const parse = async bytes => loader.parseAsync(geometryOnly(bytes), '');
const near = await parse(read('renderers/web/' + spec.file));
const walk = clipFromJson(JSON.parse(read('renderers/web/' + spec.walk_clip_file)));
const root = clone(near.scene),v = new THREE.Vector3(),tailVerts=[],legVerts=[],bodyVerts=[];
root.updateMatrixWorld(true);
root.traverse(m=>{
 if (!m.isSkinnedMesh)return;
 const {skinIndex,skinWeight}=m.geometry.attributes;
 for(let i=0;i<skinIndex.count;i++){let w=0,h=0;
 for(let c=0;c<4;c++){let n=m.skeleton.bones[skinIndex.getComponent(i,c)].name, k=skinWeight.getComponent(i,c);if (n.includes('tail')) w+=k;else if(n.includes('hind')) h+=k}
 m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);
 if(w>0&&v.y<1)tailVerts.push([m,i]);else if(h>0&&v.y<1.1)legVerts.push([m,i]);else if(w>0&&!m.name.endsWith('_0'))bodyVerts.push([m,i]);
 }
});
console.log([tailVerts.length,legVerts.length,bodyVerts.length]);
const gait=createHorseGait(root,{walk,walkCycle_m:spec.stride_m}),tail=riding.saddleTail(root,'rider_groom_1904');
const xyz=lst=>lst.map(([m,i])=>m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld).toArray());
fs.writeFileSync('coordinates.bin',new Uint8Array());
let peaks=[],tip0=0,tip1=0;
for(let k=0;k<78;k++){
 gait.advance(k===0?0:1.4/24,1.4);tail.reset();root.updateMatrixWorld(true);
 const b=xyz(tailVerts), other=xyz(bodyVerts);
 tail.advance(gait,1/24);root.updateMatrixWorld(true);
 const a=xyz(tailVerts),leg=xyz(legVerts),body=xyz(bodyVerts);
 const diff=(a,b)=>Math.max(...a.map(([x,y,z],i)=>Math.hypot(x-b[i][0],y-b[i][1],z-b[i][2])));
 const offset=Math.max(...a.map(([x],i)=>Math.abs(x-b[i][0])));
 peaks.push({k,offset,body:diff(body,other),ground:Math.min(...a.map(v=>v[1]))});
 for(let pts of [a,b,leg])fs.appendFileSync('coordinates.bin',new Float32Array(pts.flat()));
}
fs.writeFileSync('peaks.json',JSON.stringify(peaks,null,2));
console.log('peaks',Math.max(...peaks.map(x=>x.offset)),Math.max(...peaks.slice(0,34).map(x=>x.offset)),Math.max(...peaks.map(x=>x.body)),Math.min(...peaks.map(x=>x.ground)));
let us=[];
for(let k=0;k<14;k++){
 let start=performance.now();for(let i=0;i<50000;i++){gait.walkAction.time=(i/24)%1;tail.advance(gait,1/24)}
 us.push((performance.now()-start)*1e3/50000)
}
console.log('microseconds',us.slice(3).sort((a,b)=>a-b)[5]);
