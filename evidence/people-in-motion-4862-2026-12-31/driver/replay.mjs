// SPDX-License-Identifier: GPL-3.0-or-later
// T-1790: the seated driver's motion layer (renderers/web/js/driver-life.js) on the
// real named 1904 driver export and its real seated clip, on the CPU (no WebGL).
// It must: bind to the contract skeleton; move (breathing, looks, weight); stay
// bounded (no accumulation through three's skip-unchanged track writes, a held
// frame holds); keep the hands near the reins' clip position; be deterministic.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { handTriangles, handCrossings } from './human_hand_geometry.mjs';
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

// T-4864: changing speed must not replay elapsed breaths at the new rate.
// The clavicle's local roll isolates breathing from the sway of the box.
{
  const r = await rig(0);
  const life = createDriverLife({ root: r.root, scene: r.scene, id: 'pa1904_otis_f_r_c1900_hans_johnson' });
  const shoulder = r.bone('clavicle_l'), previous = new THREE.Quaternion();
  const dt = 1 / 30;
  let dist = 0, peak = 0, travel = 0;
  for (let i = 0; i <= 240; i++) {
    const moving = i > 30 && i <= 150;
    if (moving) dist += 1.8 * dt;
    r.mixer.update(dt);
    life.apply(dt, { distance_m: dist, moving });
    r.root.updateMatrixWorld(true);
    console.log(JSON.stringify({i,dist,moving,head:world(r.bone("head")).toArray(),wrist:world(r.bone("hand_l")).toArray(),shoulder:world(r.bone("upperarm_l")).toArray(),chest:world(r.bone("spine_03")).toArray()}));
    const pose = shoulder.quaternion.clone().normalize();
    if (i) {
      const delta = previous.angleTo(pose) * 180 / Math.PI;
      peak = Math.max(peak, delta);
      travel += delta;
    }
    previous.copy(pose);
  }
  // 0.7 degrees amplitude, shortest period 3.76 s: at most 0.039 degrees per frame.
  console.log({peak,travel});
  assert(peak < 0.04, `start and stop without a shoulder jerk (${peak.toFixed(4)} deg/frame)`);
  assert(travel > 4, 'the shoulder still rises and falls through the drive');
  console.log(`Driver breathing through a start and stop: peak ${peak.toFixed(4)} deg/frame, ${travel.toFixed(2)} deg travel: PASS`);
}

