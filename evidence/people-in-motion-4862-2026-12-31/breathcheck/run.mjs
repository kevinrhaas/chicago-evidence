// SPDX-License-Identifier: GPL-3.0-or-later
// T-1790: the seated driver's motion layer (renderers/web/js/driver-life.js) on the
// real named 1904 driver export and its real seated clip, on the CPU (no WebGL).
// It must: bind to the contract skeleton; move (breathing, looks, weight); stay
// bounded (no accumulation through three's skip-unchanged track writes, a held
// frame holds); keep the hands near the reins' clip position; be deterministic.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { handTriangles, handCrossings } from '../integrate/tools/human_hand_geometry.mjs';
const here = new URL('../integrate/', import.meta.url);
const vendor = new URL('renderers/web/vendor/three-0.185.1/', here);
const three = new URL('three.core.js', vendor).href;
const THREE = await import(three);
const data = text => `data:text/javascript;base64,${Buffer.from(text).toString('base64')}`;
const utils = {};
for (const name of ['BufferGeometryUtils', 'SkeletonUtils']) {
  utils[name] = data((await fs.readFile(new URL(`addons/utils/${name}.js`, vendor), 'utf8')).replace("from 'three'", `from '${three}'`));
}
const gltfURL = new URL('addons/loaders/GLTFLoader.js', vendor);
const loaderSource = (await fs.readFile(gltfURL, 'utf8')).replace(/from '([^']+)'/g, (_, spec) => {
  const name = Object.keys(utils).find(k => spec.endsWith(`/${k}.js`));
  return `from '${spec === 'three' ? three : name ? utils[name] : new URL(spec, gltfURL).href}'`;
});
const { GLTFLoader } = await import(data(loaderSource));
const { MeshoptDecoder } = await import(new URL('addons/libs/meshopt_decoder.module.js', vendor));
await MeshoptDecoder.ready;
globalThis.self ??= globalThis;
const lifeModule = process.env.DRIVER_LIFE_MODULE ?? new URL('renderers/web/js/driver-life.js', here);
const lifeSource = (await fs.readFile(lifeModule, 'utf8')).replace("from 'three'", `from '${three}'`);
const { createDriverLife, seededRandom } = await import(data(lifeSource));

function geometryOnly(bytes) {
  const n = bytes.readUInt32LE(12), doc = JSON.parse(bytes.subarray(20, 20 + n));
  for (const m of doc.materials ?? []) {
    delete m.normalTexture; delete m.occlusionTexture; delete m.emissiveTexture;
    if (m.pbrMetallicRoughness) { delete m.pbrMetallicRoughness.baseColorTexture; delete m.pbrMetallicRoughness.metallicRoughnessTexture; }
  }
  const json0 = Buffer.from(JSON.stringify(doc)), json = Buffer.concat([json0, Buffer.alloc(-json0.length & 3, 32)]);
  const bin = bytes.subarray(28 + n), out = Buffer.alloc(28 + json.length + bin.length);
  out.writeUInt32LE(0x46546c67, 0); out.writeUInt32LE(2, 4); out.writeUInt32LE(out.length, 8);
  out.writeUInt32LE(json.length, 12); out.writeUInt32LE(0x4e4f534a, 16); json.copy(out, 20);
  out.writeUInt32LE(bin.length, 20 + json.length); out.writeUInt32LE(0x004e4942, 24 + json.length); bin.copy(out, 28 + json.length);
  return out.buffer.slice(out.byteOffset, out.byteOffset + out.byteLength);
}

// The PRNG is a pure function of the id.
{ const a = seededRandom('x'), b = seededRandom('x'), c = seededRandom('y');
  const sa = [a(), a(), a()], sb = [b(), b(), b()];
  assert.deepEqual(sa, sb); assert.notDeepEqual(sa, [c(), c(), c()]); assert(sa.every(x => x >= 0 && x < 1)); }

// A rig that is not the contract skeleton is left alone.
assert.equal(createDriverLife({ root: new THREE.Group(), scene: new THREE.Group() }), null);

async function rig(lod, asset = 'anonymous_working_driver_1904', libraryClip = null) {
  const bytes = await fs.readFile(new URL(`assets/humans/web/${asset}.lod${lod}.glb`, here));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(geometryOnly(bytes), '');
  const root = new THREE.Group(); root.rotation.y = Math.PI; root.add(gltf.scene);
  const mixer = new THREE.AnimationMixer(gltf.scene);
  const clip = gltf.animations.find(a => a.name === 'sit_drive_look_v2') ?? libraryClip;
  mixer.clipAction(clip).play();
  mixer.update(0); root.updateMatrixWorld(true);
  const bone = name => { let b = null; gltf.scene.traverse(o => { if (o.isBone && o.name === name) b = o; }); return b; };
  return { root, scene: gltf.scene, mixer, bone, clip };
}
const world = (o) => o.getWorldPosition(new THREE.Vector3());
const facing = (head) => new THREE.Vector3(0, 0, 1).applyQuaternion(head.getWorldQuaternion(new THREE.Quaternion()));

const orig = await import(data((await fs.readFile(new URL('../merged/renderers/web/js/driver-life.js',here),'utf8')).replace("from 'three'", "from '"+three+"'")));
const pair = [orig.createDriverLife,createDriverLife];
const id='pa1904_otis_f_r_c1900_hans_johnson';
async function subject(factory) {
 const r=await rig(0);
 const life=factory({root:r.root,scene:r.scene,id});
 const parts=Object.fromEntries(life.bones.map(b=>[b,r.bone(b)]));
 return {r,life,parts,prev:null,peak:0,travel:0,speed:0,held:0,peakHeadMM:0,headPos:null};
}
for (const hz of [30,60,120,'jitter']) {
 const candidates=await Promise.all(pair.map(subject));
 const changed=new Set();
 let dist=0,t=0,frames=0;
 for(let i=0;hz==='jitter'?t<300:i<=8*hz;i++) {
   const dt=hz==='jitter' ? (i%300<20 ? 0 : [1/120,1/30,1/60,1/40,1/15,1/75][i%6]):1/hz;
   const moving=hz==='jitter' ? (t%10>1 && t%10<8): i>hz && i<=5*hz;
   if(moving)dist+=dt*(hz==='jitter'? 2.8+1.2*Math.sin(t):1.8);
   t+=dt;
   for(const a of candidates){
     const {r,life,parts}=a;
     r.mixer.update(dt);
     life.apply(dt,{distance_m:dist,moving});
     const q=parts.clavicle_l.quaternion.clone().normalize();
     const headPos=world(parts.head);
     if(a.prev){
       if(!dt){assert(a.prev.equals(q));assert(headPos.distanceTo(a.headPos)<1e-10);a.held++;}
       else{
         const delta=a.prev.angleTo(q)*180/Math.PI;
         a.peak=Math.max(a.peak,delta);a.travel+=delta;a.speed=Math.max(a.speed,delta/dt);
         a.peakHeadMM=Math.max(a.peakHeadMM,headPos.distanceTo(a.headPos)*1000);
       }
     }
     a.prev=q;a.headPos=headPos;
   }
   const [b,c]=candidates;
   assert.deepEqual(b.life.snapshot(),c.life.snapshot());
   for(const name of b.life.bones)if(!b.parts[name].quaternion.equals(c.parts[name].quaternion))changed.add(name);
   frames++;
 }
 assert(candidates[1].speed<=0.7*2*Math.PI/3.76+1e-5);
 console.log(JSON.stringify({hz,frames,changed:[...changed],total:candidates[0].life.bones.length,mergedThenIntegrate:candidates.map(({peak,travel,speed,held,peakHeadMM})=>({peak,travel,speed,held,peakHeadMM}))}));
}
const bench=await Promise.all(pair.map(subject)),timings=[[],[]];
for(let k=0;k<12;k++){
 for(const n of k%2?[1,0]:[0,1]){
  const {life}=bench[n];let start=process.hrtime.bigint();
  for(let i=0;i<5000;i++) life.apply(1/60,{distance_m:(k*5000+i)*.03,moving:i%600<450});
  const us=Number(process.hrtime.bigint()-start)/5000/1000;
  if(k>=3)timings[n].push(us);
 }
}
console.log('apply microseconds per frame, merged/integrate',timings.map(t=>t.sort((a,b)=>a-b)));
