// SPDX-License-Identifier: GPL-3.0-or-later
// Read the two bare exports as in tools/test_human_expression.mjs. No renderer.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
const here=pathToFileURL(process.cwd()+'/'),vendor=new URL('renderers/web/vendor/three-0.185.1/',here);
const threeURL=new URL('three.module.js',vendor).href;
registerHooks({resolve:(s,c,next)=>s==='three'?{url:threeURL,shortCircuit:true}:next(s,c)});
const THREE=await import(threeURL);
const {GLTFLoader}=await import(new URL('addons/loaders/GLTFLoader.js',vendor));
const {MeshoptDecoder}=await import(new URL('addons/libs/meshopt_decoder.module.js',vendor));
const {dressHair}=await import(new URL('renderers/web/js/human-hair.js',here));
const {HairBudget,HairDynamics}=await import(new URL('renderers/web/js/human-hair-dynamics.js',here));
await MeshoptDecoder.ready;
globalThis.self??=globalThis;
function bare(bytes) {
  const n = bytes.readUInt32LE(12), doc = JSON.parse(bytes.subarray(20, 20 + n));
  for (const material of doc.materials ?? []) {
    delete material.normalTexture; delete material.occlusionTexture; delete material.emissiveTexture;
    if (material.pbrMetallicRoughness) { delete material.pbrMetallicRoughness.baseColorTexture; delete material.pbrMetallicRoughness.metallicRoughnessTexture; }
  }
  const a = Buffer.from(JSON.stringify(doc)), json = Buffer.concat([a, Buffer.alloc(-a.length & 3, 32)]), bin = bytes.subarray(28 + n), out = Buffer.alloc(28 + json.length + bin.length);
  out.writeUInt32LE(0x46546c67, 0); out.writeUInt32LE(2, 4); out.writeUInt32LE(out.length, 8);
  out.writeUInt32LE(json.length, 12); out.writeUInt32LE(0x4e4f534a, 16); json.copy(out, 20);
  out.writeUInt32LE(bin.length, 20 + json.length); out.writeUInt32LE(0x004e4942, 24 + json.length); bin.copy(out, 28 + json.length);
  return out.buffer.slice(out.byteOffset, out.byteOffset + out.byteLength);
}
const candidate=process.argv[2]==='candidate';
for(const person of ['glessner_john_j','glessner_frances_m'])for(const lod of [0,1]){
 const url=new URL('assets/humans/web/'+person+'_1904.lod'+lod+'.glb',here);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bare(await fs.readFile(url)),'');
 scene.updateMatrixWorld(true);
 const hair=dressHair(scene,{person,year:1904,lod,budgeted:true});
 const layers=[...new Set([hair.mesh,hair.face].filter(Boolean))];
 assert(layers.length);
 const seedSets=[];
 for(const m of layers){
  const shader={uniforms:{},vertexShader:THREE.ShaderLib.standard.vertexShader,fragmentShader:THREE.ShaderLib.standard.fragmentShader};
  m.material.onBeforeCompile(shader,null);
  assert.equal(shader.uniforms.chiCards,m.material.userData.chiCards);
  if(candidate)assert(shader.fragmentShader.includes('chiCards.y - 0.9 * vChiCard.z'));
  const attr=m.geometry.attributes.chiCard, seeds=new Set();
  for(let i=0;i<attr.count;i++)if(attr.getY(i)===0)seeds.add(attr.getZ(i));
  assert(seeds.size>20);assert([...seeds].every(s=>s>=0&&s<=1));seedSets.push([...seeds]);
 }
 const make=(id,distance,subject=false)=>({id,distance,root:{visible:true,position:{x:0,z:0}},heading:0,inRange:true,
   hair:subject?hair:{runtime:new HairDynamics({triangles:9000})}});
 const actors=Array.from({length:17},(_,i)=>make(i,1+i/5,i===15));
 for (const actor of actors) actor.hair.runtime.enable(false);
 const b=new HairBudget(),dt=1/120;
 for(let i=0;i<120;i++)b.update(actors,dt,'full');
 assert(layers.every(m=>m.visible&&m.material.userData.chiCards.value.y===1));
 let previous=layers.map(()=>1),worst=0;
 actors[16].distance=3.6;
 for(let frame=0;frame<40;frame++){
  const stats=b.update(actors,dt,'full');
  assert(stats.heads<=16&&stats.triangles<=220000);
  const density=layers.map(m=>m.visible?m.material.userData.chiCards.value.y:0);
  assert(density.every(d=>d===density[0]));
  // Unit input coverage, alpha cutoff 0.5. The smoothstep midpoint is 0.05.
  const fraction=seedSets.map((seeds,j)=>seeds.filter(seed=>density[j]>=.05+.9*seed).length/seeds.length);
  for(let j=0;j<layers.length;j++){
    assert(fraction[j]<=previous[j]);
    worst=Math.max(worst,previous[j]-fraction[j]);
  }
  previous=fraction;
 }
 assert(previous.every(x=>x===0));
 assert(candidate?worst<.2:worst===1);
 console.log(JSON.stringify({label:process.argv[2],person,lod,uniqueRootSeeds:seedSets.map(r=>r.length),maxFractionStepAtUnitCoverage:+worst.toFixed(4)}));
 hair.dispose();
}
