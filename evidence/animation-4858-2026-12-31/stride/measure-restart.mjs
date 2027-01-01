// SPDX-License-Identifier: GPL-3.0-or-later
// T-3472: people on foot walk like people (renderers/web/js/human-gait.js), on the real
// exports, on the CPU. Over the baked walk clip it must: walk each person at their own
// pace and stride (men faster and longer than women, the old slower and shorter, a skirt
// shorter); keep the stance foot planted (the heel, then the sole, then the ball do not
// slide) and every sole vertex out of the ground and on it in mid-stance; bend the knee
// on loading and fold it in swing as the measured curves do; bob, sway and turn the
// pelvis by centimetres and degrees; take a closing step and hand back to the clip; hold
// its walk across a LOD swap; plant through a turn; and be deterministic.
import fs from 'node:fs/promises';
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
const { createHumanGait, gaitProfile, curveAt, GAIT_CURVES } = await import(data(await js('human-gait.js')));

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

// The tables are whole cycles.
for (const k of Object.keys(GAIT_CURVES)) assert.equal(GAIT_CURVES[k][0], GAIT_CURVES[k][20], `${k} closes its cycle`);
assert.ok(Math.abs(curveAt(GAIT_CURVES.knee, 0.725) - 62) < 2, 'knee peak in swing');
assert.equal(createHumanGait({ id: 'x', scene: new THREE.Group() }), null, 'a non-contract rig is left alone');

// Profiles: bounded by the adult means.
{
  const man = gaitProfile({ sex: 'male', age: 35, height: 1.75 }), woman = gaitProfile({ sex: 'female', age: 35, height: 1.62 });
  const old = gaitProfile({ sex: 'male', age: 70, height: 1.75 }), lady = gaitProfile({ sex: 'female', age: 35, height: 1.62, skirt: true });
  for (const p of [man, woman, old, lady]) {
    assert.ok(p.speed > 0.95 && p.speed < 1.5, `speed ${p.speed}`);
    assert.ok(p.cadence * 60 > 95 && p.cadence * 60 < 125, `cadence ${p.cadence * 60}`);
  }
  assert.ok(man.speed > woman.speed && man.stride > woman.stride && old.speed < man.speed && old.stride < man.stride && lady.stride < woman.stride);
  console.log(`profiles: man ${man.speed.toFixed(2)} m/s ${man.stride.toFixed(2)} m ${(man.cadence * 60).toFixed(0)}/min, woman ${woman.speed.toFixed(2)} ${woman.stride.toFixed(2)} ${(woman.cadence * 60).toFixed(0)}, in a skirt ${lady.speed.toFixed(2)} ${lady.stride.toFixed(2)} ${(lady.cadence * 60).toFixed(0)}, at 70 ${old.speed.toFixed(2)} ${old.stride.toFixed(2)}: PASS`);
}

async function load(asset, lod = 0) {
  const bytes = await fs.readFile(new URL(`assets/humans/web/${asset}.lod${lod}.glb`, here));
  return new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(geometryOnly(bytes), '');
}
const lifeSource = data(await js("driver-life.js"));
const {createHumanActions}=await import(data((await js("human-actions.js")).replace("./driver-life.js",lifeSource)));
async function interruption(asset, hz, seconds, pause){
  const gltf=await load(asset,1), scene=gltf.scene, root=new THREE.Group();
  root.add(scene); const mixer=new THREE.AnimationMixer(scene);
  mixer.clipAction(gltf.animations.find(a=>a.name==='walk')).play();mixer.update(0);root.updateMatrixWorld(true);
  const id=asset,gait=createHumanGait({id,scene}), actions=createHumanActions({id,scene,greeting:null});
  const dt=1/hz;let prev=null;const log=[];
  const stop=Math.round(seconds*hz),start=stop+Math.round(pause*hz);
  for (let i=0;i<=start+hz*.5;i++) {
    const state=i>=stop&&i<start?'standing':'walking', moved=state==='walking'?dt*gait.speed*gait.pace:0;
    root.position.z+=moved;root.updateMatrixWorld(true);mixer.update(dt);
    gait.apply(dt,{state,moved});actions.apply(dt,{state,root,gait});root.updateMatrixWorld(true);
    const W=n=>scene.getObjectByName(n).getWorldPosition(new THREE.Vector3());
    const pos=['l','r'].map(s=>W('hand_'+s).sub(W('upperarm_'+s)));
    const d=prev?Math.max(...pos.map((p,j)=>p.distanceTo(prev[j]))):0;prev=pos;
    log.push({t:(i-start)/hz,phase:gait.phase,v:gait.speedNow,w:gait.weight,d,mode:gait.mode});
  }
  return log;
}
const rows=[];
for(const asset of ['bardwell_otis_1835','anonymous_working_driver_1904','reynolds_mary_1904_maid'])for(const frames of [1,5,10])for(let k=0;k<24;k++){
 const hz=60, l=await interruption(asset,hz,1.1+k*.05,frames/hz);
 const idx=l.findIndex(d=>d.t===0), s=l.slice(idx);
 rows.push({asset,frames,k,mode:l[idx-1].mode,first_mm:s[0].d*1000,peak_m_s:Math.max(...s.map(d=>d.d*hz))});
}
await fs.writeFile(process.argv[2],JSON.stringify(rows,null,1));
