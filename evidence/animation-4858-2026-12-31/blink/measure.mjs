// SPDX-License-Identifier: GPL-3.0-or-later
// T-3402: the people on foot are alive (renderers/web/js/human-life.js), on the real
// Otis Bardwell export and its real clips, and on the CI fixture, on the CPU (no WebGL).
// It must: bind to the contract skeleton and refuse anything else; breathe, sway, look
// around and shift its weight; keep both feet planted while it does (the loaded leg
// supporting, the free knee softened, nothing sinking or sliding); look at a visitor close
// in front and never crane round at one behind; attend to a point when told; blink at an
// irregular natural interval; hold a held frame (no accumulation through three's
// skip-unchanged track writes); keep its state across a LOD swap; and be deterministic.
// On the gait layer's walk (a stand-in `gait` that turns, rolls and bobs the pelvis): leave the
// pelvis and legs to it, turn the thorax back against the pelvis, hold the head steady in the
// world, lean into the speed; and standing with no gait, exactly as before.
import fs from 'node:fs/promises';
import { registerHooks } from 'node:module';
import assert from 'node:assert/strict';
const here = new URL('../', import.meta.url);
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
const js = async (name) => (await fs.readFile(new URL(`renderers/web/js/${name}`, here), 'utf8')).replace("from 'three'", `from '${three}'`);
const driverLife = data(await js('driver-life.js'));
const { createHumanLife, LIFE_MODES } = await import(data((await js(process.env.OUT==='before'?'baseline.js':'human-life.js')).replace("from './driver-life.js'", `from '${driverLife}'`)));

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

// A rig that is not the contract skeleton is left alone.
assert.equal(createHumanLife({ id: 'x', scene: new THREE.Group() }), null);
for (const s of ['standing', 'walking', 'talking', 'working', 'seated']) assert(LIFE_MODES[s], `a mode for ${s}`);

/** The figure as humans.js stands it: a root turned to its heading, the body inside. */
async function rig(asset, lod, clip, heading = 0.7) {
  const bytes = await fs.readFile(new URL(`assets/humans/web/${asset}.lod${lod}.glb`, here));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(geometryOnly(bytes), '');
  const root = new THREE.Group(); root.position.set(4, 0.3, -7); root.rotation.y = heading; root.add(gltf.scene);
  const mixer = new THREE.AnimationMixer(gltf.scene);
  mixer.clipAction(gltf.animations.find(a => a.name === clip)).play();
  mixer.update(0); root.updateMatrixWorld(true);
  const bone = name => { let b = null; gltf.scene.traverse(o => { if (o.isBone && o.name === name) b = o; }); return b; };
  return { root, scene: gltf.scene, mixer, bone, clip: gltf.animations.find(a => a.name === clip) };
}
const world = (o) => o.getWorldPosition(new THREE.Vector3());
const facing = (head) => new THREE.Vector3(0, 0, 1).applyQuaternion(head.getWorldQuaternion(new THREE.Quaternion()));
const ang = (a, b) => Math.acos(Math.min(1, a.dot(b) / a.length() / b.length())) * 180 / Math.PI;

for(const [id,pattern] of Object.entries({hz60:[1/60],hz30:[1/30],hz24:[1/24],hz20:[1/20],hz15:[1/15],uneven:[1/60,1/30,1/60,1/15,1/30],freeze:[.12,1/30,.18,1/60],hz12:[1/12]})){
 const r=await rig('reynolds_mary_1904_maid',1,'idle'), life=createHumanLife({id:'mary',scene:r.scene}),samples=[],events=[];
 let prev=0,curr=null;
 const start=performance.now();
 for(let i=0,time=0;time<75;i++){
   let dt=pattern[i%pattern.length];
   time+=dt;life.unwind();r.mixer.update(dt);life.apply(dt,{root:r.root});
   const b=life.blink;const sample={i,time,dt,b,lid:life.lidFollow};
   samples.push(sample);
   if(b&&!prev){curr={start:i,peak:0,samples:[]};events.push(curr);}
   if(b){curr.peak=Math.max(curr.peak,b);curr.samples.push(+b.toFixed(4));curr.end=i;}
   prev=b;
 }
 if(prev)events.pop();
 const worst=events.reduce((a,b)=>a.peak<b.peak?a:b);
 console.log(id,samples.length,events.filter(e=>e.peak===1).length,events.length,JSON.stringify(worst),Math.round(1000*(performance.now()-start)/samples.length));
 await fs.writeFile(process.env.OUT+'/'+id+'.json',JSON.stringify({samples,events}));
}
