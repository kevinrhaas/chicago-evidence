// SPDX-License-Identifier: GPL-3.0-or-later
// T-4874. Run from hairfix/ with node replay.mjs > results.json. Expects
// ../base/ as chicago/4d at 51c15618628bf939bf5a39357e68d0ff32bc486d
// and ./renderers/web/js/human-hair-dynamics.js from this PR.
// Loader from tools/test_human_skirt.mjs. Keep the geometry and bone data,
// remove textures. Only the programmed motion of free tips is measured.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
const here = new URL('../base/', import.meta.url);
const vendor = new URL('renderers/web/vendor/three-0.185.1/', here);
const three = new URL('three.core.js', vendor).href;
// The parse passes import 'three' bare: the same module as the rest of this test.
registerHooks({ resolve: (specifier, context, next) => (specifier === 'three' ? { url: three, shortCircuit: true } : next(specifier, context)) });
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
const SkeletonUtils = await import(utils.SkeletonUtils);
await MeshoptDecoder.ready;
globalThis.self ??= globalThis;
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

const gltfs = new Map();
async function gltfOf(asset, lod) {
  const key = `${asset}.${lod}`;
  if (!gltfs.has(key)) {
    const bytes = await fs.readFile(new URL(`assets/humans/web/${asset}.lod${lod}.glb`, here));
    const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(geometryOnly(bytes), '');
    gltf.scene.updateMatrixWorld(true);
    
    gltfs.set(key, gltf);
  }
  return gltfs.get(key);
}
const { dressHair } = await import(new URL('renderers/web/js/human-hair.js', here));
const candidate = await import('./renderers/web/js/human-hair-dynamics.js');
const asset = 'bardwell_otis_1835', person = 'rc_bardwell_otis', year = 1835, lod = 1;
const { scene } = await gltfOf(asset, lod);
const h = dressHair(scene, { person, year, lod });
const D = h.mesh.geometry.attributes;
let free = 0, tips = 0, tracking = -1;
for (let i = 0; i < D.chiCard.count; i++) {
  if (D.chiCard.getY(i) !== 1) continue;
  tips++;
  if (D.chiHairFree.getX(i) > 0) free++;
  if (tracking < 0 && D.chiHairFree.getX(i) === 1 && D.normal.getZ(i) < 0) tracking = i;
}
assert(!h.runtime.tied && tracking >= 0);
// Hold the head in bind pose, translate at 1.2 m/s for one second then stop.
// Reproduce the longitudinal component of chiSway immediately before skinning.
function trace(hz, before) {
  const root = new THREE.Group();
  root.add(scene);
  const { uniform, tied, phase } = h.runtime;
  const dyn = new (before ? h.runtime.constructor : candidate.HairDynamics)({ uniform, tied, phase });
  const data = [];
  for (let i = 0; i <= Math.floor(1.6 * hz); i++) {
    root.position.z = Math.min(i / hz, 1) * 1.2;
    dyn.advance(1 / hz, { root }, candidate.HAIR_QUALITY.full, 0, 0);
    if (i / hz < .8) continue;
    const v = uniform.value, j = tracking;
    const n = new THREE.Vector3().fromBufferAttribute(D.normal, j).normalize();
    const sway = new THREE.Vector3(v.x, 0, v.y).multiplyScalar(D.chiCard.getY(j) ** 2 * D.chiHairFree.getX(j));
    sway.addScaledVector(n, -Math.min(0, n.dot(sway)));
    data.push({ms: +((i - hz) * 1000 / hz).toFixed(4), tip_mm: +(sway.z * 1000).toFixed(6)});
  }
  root.remove(scene);
  return data;
}
const rows = [10, 15, 20, 30, 60, 120].map(hz => ({hz, before: trace(hz, true), after: trace(hz, false)}));
const tip = (r, key, ms) => r[key].find(p => p.ms === ms).tip_mm;
assert(Math.abs(tip(rows[3], 'before', 100) - tip(rows[5], 'before', 100)) > .39);
for (const time of [0, 200, 400, 600]) for (const row of rows) {
  assert(Math.abs(tip(rows[3], 'before', time) - tip(row, 'after', time)) < .00001);
}
console.log(JSON.stringify({asset, lod, person, cut:h.style.cut, tips, free, tracking, units:'Time from stop in ms, longitudinal motion in millimetres relative to the rest tip before skinning',rows},null,2));
