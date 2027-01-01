// SPDX-License-Identifier: GPL-3.0-or-later
// T-4289. The loaded shoe must move back by the ground covered, including
// across the texture seam. Measure the actual clustered LOD3 points on the
// CPU and check phase against the matrices sent to the instanced draw.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import { registerHooks } from 'node:module';
import { geometryOnly, gltfLoader } from './horse_walk_v2.mjs';

const web = new URL('../renderers/web/', import.meta.url);
const three = new URL('vendor/three-0.185.1/', web);
const hooks = registerHooks({ resolve(spec, ctx, next) {
  if (spec === 'three') return { url: new URL('three.module.js', three).href, shortCircuit: true };
  if (spec.startsWith('three/addons/')) return { url: new URL(spec.slice(6), three).href, shortCircuit: true };
  return next(spec, ctx);
} });
const THREE = await import(new URL('three.module.js', three));
const { buildCrowdBody, createCrowd, hash01, WALK_FRAMES, RUN_FRAMES, PACE_M_S } = await import(new URL(process.argv[2]==='before'?'js/crowd-base.js':'js/crowd.js', web));
hooks.deregister();
const loader = await gltfLoader();
const folder = new URL('../assets/humans/web/', import.meta.url);
const scales = [0.92, 1, 1.08], speeds = [0.8, PACE_M_S, 1.6];
const median = a => {
  a.sort((x, y) => x - y);
  return (a[Math.floor((a.length - 1) / 2)] + a[Math.floor(a.length / 2)]) / 2;
};

function soleTravel(b, file) {
  const { normal, aLift, aRegion } = b.geometry.attributes;
  const shoes = [], skin = [];
  for (let i = 0; i < b.reps; i++) {
    if (b.slots[b.slotOf[i]]?.material.startsWith('footwear')) shoes.push(i);
    if (aRegion.getX(i) === 1) skin.push(i);
  }
  assert(shoes.length, file + ' has no surviving shoe points');
  const point = (k, i, d) => THREE.DataUtils.fromHalfFloat(b.vat.image.data[4 * (k * b.reps + i) + d]);
  const floor = Array.from({ length: WALK_FRAMES }, (_, k) => Math.min(...shoes.map(i => point(k, i, 1))));
  // T-4393. Include the actual outward layer lift. The downward-facing
  // outsole can be below ground even with a perfectly planted ankle.
  // In flight neither foot has to support the body. Skin must still
  // stay above the soles, including a toddler's hands during a run.
  for (let k = 0; k < WALK_FRAMES + 1 + b.runFrames; k++) {
    const height = i => point(k, i, 1) + normal.getY(i) * aLift.getX(i);
    const ground = Math.min(...shoes.map(height));
    if (k <= WALK_FRAMES) assert(ground > -0.002 && ground < 0.01, `${file} frame ${k} supporting sole ${(ground * 1000).toFixed(1)} mm`);
    assert(skin.every(i => height(i) > ground), `${file} frame ${k} exposed skin below sole`);
  }
  const drifts = [];
  for (let k = 0; k < WALK_FRAMES; k++) {
    const next = (k + 1) % WALK_FRAMES;
    // As in the original audit, retain points in the bottom 12 mm at both
    // ends. Restrict this to footwear so a skirt hem cannot count as a sole.
    const contact = shoes.filter(i => point(k, i, 1) < floor[k] + 0.012 && point(next, i, 1) < floor[next] + 0.012);
    assert(contact.length, file + ' missing contact at ' + k);
    const drift = contact.map(i => Math.hypot(point(next, i, 0) - point(k, i, 0),
      point(next, i, 2) - point(k, i, 2) + b.walkStride / WALK_FRAMES));
    drifts.push(median(drift));
  }
  return drifts;
}

// Feed nine solo walkers and a pair to a real crowd layer. Keep each on a straight stretch
// outside the near handover. Read phase from the instance attribute used for
// interpolation. Check displacement against phase, not the requested speed alone.
async function playback(gltf, stride) {
  const persons = {}, list = [], problems = [];
  const asset = gltf.scene.userData.chicago4d_human.asset_id;
  for (const scale of scales) for (const pace of speeds) {
    const lane = 32 + list.length * 2;
    let person = 'walker-' + lane;
    // Seed away from the two fades at the route ends.
    for (let i = 0; i < 30 && Math.abs(hash01('p:' + person) - 0.5) > 0.3; i++) person += 'x';
    assert(Math.abs(hash01('p:' + person) - 0.5) <= 0.3, 'no start away from the route ends');
    persons[person] = { looks: { height_scale: scale } };
    const start = -50 * hash01('p:' + person);
    list.push({ person, asset_id: asset, path: [[start, -lane], [start + 50, -lane]], pace, minute: 1, d: lane, scale });
  }
  // T-4863. Two abreast, one yielding for a second. The other must
  // shorten their advance too, without slowing the one yielding twice.
  for (const order of [0, 1]) {
    const d = 30 + order, person = 'pair-' + order, path = [[-25, -d], [25, -d]];
    persons[person] = { looks: { height_scale: 1 } };
    list.push({ person, asset_id: asset, path, returnPath: path, phase: 0.5, minute: 1, d,
      pace: PACE_M_S, scale: 1, party: { id: 'pair', order, behind: 0 } });
  }
  const assets = { async acquire() { return gltf; }, release() {}, async variation() { return { persons }; } };
  const layer = createCrowd({ tier: 'full', humans: { assets, actors: [], shown: true }, problems });
  layer.addSource({ outdoors: () => list });
  const camera = new THREE.PerspectiveCamera();
  camera.position.y = 1.6;
  camera.rotation.y = Math.PI;
  camera.updateMatrixWorld();
  const step = () => layer.update(1 / 60, camera, { e: 0, n: 0 });
  step();
  await new Promise(resolve => setImmediate(resolve));
  for (let i = 0; i < 20; i++) step();
  assert.deepEqual(problems, []);
  const mesh = layer.group.getObjectByName('crowd_mid');
  const sample = () => {
    assert.equal(mesh?.count, list.length);
    const a = mesh.geometry.attributes.iA;
    return Array.from({ length: mesh.count }, (_, i) => {
      const m = new THREE.Matrix4();
      mesh.getMatrixAt(i, m);
      const lane = Math.round(m.elements[14]);
      return { m: m.elements, e: m.elements[12], lane, scale: new THREE.Vector3().setFromMatrixScale(m).y,
        phase: (a.getX(i) + a.getZ(i)) / WALK_FRAMES };
    });
  };
  let prev = sample(); const seq=[prev.find(p=>p.lane===31)];
  for (let frame = 0; frame < 120; frame++) {
    const yielding = layer.spacingActors().find(a => a.id === 'walker:pair-0');
    const k = frame < 60 ? 0.4 : 1;
    yielding.paceK = yielding.strideK = k;
    step();
    const now = sample();
    seq.push(now.find(p=>p.lane===31)); for (const p of now) {
      const old = prev.find(a => a.lane === p.lane);
      const { pace, scale, party } = list.find(t => t.d === p.lane);
      const moved = p.e - old.e;
      assert(Math.abs(p.scale - scale) < 1e-6 && Math.abs(moved - pace * (party ? k : 1) / 60) < 1e-5);

    }
    prev = now;
  }
  layer.dispose();
  return seq;
}
const asset='mahoney_patrick_1835';
const gltf = await loader.parseAsync(geometryOnly(await fs.readFile(new URL(asset+'.lod3.glb',folder))), '');
const b=buildCrowdBody(gltf,{run:true});
const seq=await playback(gltf,b.walkStride);
const xyz=Array.from({length:WALK_FRAMES},(_,k)=>Array.from({length:3*b.reps},(_,j)=>THREE.DataUtils.fromHalfFloat(b.vat.image.data[4*(k*b.reps+Math.floor(j/3))+j%3])+b.geometry.attributes.normal.array[j]*b.geometry.attributes.aLift.array[Math.floor(j/3)]));
const indices=[...b.geometry.index.array],colors=[...b.geometry.attributes.color.array];
let predicted=0, max=0;
for(let i=1;i<seq.length;i++) {
 const prev=seq[i-1], p=seq[i], step=((p.phase-prev.phase+1)%1)*b.walkStride;
 predicted+=step; max=Math.max(max,Math.abs(p.e-prev.e-step));
 p.poseTravel=predicted;p.rootTravel=p.e-seq[0].e;
 if(i%30===0) console.log(process.argv[2], i/60, p.poseTravel, p.rootTravel, max);
}
seq[0].poseTravel=seq[0].rootTravel=0;
await fs.writeFile(process.argv[2]+'.json',JSON.stringify({asset,seq,xyz,indices,colors,fps:60,stride:b.walkStride}));
