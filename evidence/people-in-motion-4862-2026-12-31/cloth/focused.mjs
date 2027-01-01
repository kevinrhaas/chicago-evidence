// SPDX-License-Identifier: GPL-3.0-or-later
// Cloth that hangs below the hips hangs from the waist and gives way to the legs
// (renderers/web/js/human-skirt.js), on the real exports, on the CPU. A woman's skirt
// (T-3472), and since T-3553 every hanging garment of every body in the town: a frock or
// livery coat's skirts, a tailcoat's or a soldier's tails, a petticoat, a child's frock, a
// blanket, a breechcloth, a shirt's tail (Kevin, 2026-11-13, following the Glessners'
// coachman on E 18th St: "no one should have their legs break through their clothing").
// It must: leave a body in trousers alone; keep every tube (trousers, breeches, stockings,
// leggings, boot shafts) on its leg; draw a standing figure exactly as the asset does; at a
// stride (left thigh +30 deg, knee 10; right thigh -15, knee 40), at mid-swing (knee 60),
// with the heel kicked up behind (thigh -10, knee 62), on the baked walk and on the gait
// layer's stride, hold every leg vertex below the hips inside every hanging garment, on
// every ray from the body's axis where that garment is; keep the hem one ring (no panel past
// its neighbour, no hem edge torn open); carry the front hem forward with the leading leg;
// leave the asset's shared geometry, and every other figure wearing it, untouched; be
// deterministic; and keep its state across a LOD swap. Since T-3553 round 4 it measures the
// shapes the town walks (every parse pass of humans.js applied first; SKIRT_RAW=1 the exports as
// drawn), and section 1b holds the gown's close skirt to less sway and the frock coat's vent to
// parting mid-stride (SKIRT_JS=<old human-skirt.js> fails there).
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
const here = new URL('../integrate/', import.meta.url);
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
const js = async (name) => (await fs.readFile(new URL(`renderers/web/js/${name}`, here), 'utf8')).replace("from 'three'", `from '${three}'`)
  .replace(/from '\.\/([\w-]+\.js)'/g, (_, f) => `from '${new URL(`renderers/web/js/${f}`, here).href}'`);
// SKIRT_JS=<file> measures another copy of the driver (the code before a change: it must fail).
const skirtSource = process.env.SKIRT_JS ? (await fs.readFile(process.env.SKIRT_JS, 'utf8')).replace("from 'three'", `from '${three}'`)
  .replace(/from '\.\/([\w-]+\.js)'/g, (_, f) => `from '${new URL(`renderers/web/js/${f}`, here).href}'`) : await js('human-skirt.js');
const { createHumanSkirt, skirtMeshes, garmentKind, N_PANELS } = await import(data(skirtSource));
// The shapes the town walks: every parse pass of humans.js, in its order, once per loaded body
// (round 4: the gown's cut and the frock coat's vent are what the driver binds to). SKIRT_RAW=1
// measures the exports as drawn.
const pass = async (f) => import(new URL(`renderers/web/js/${f}`, here).href);
const PASSES = process.env.SKIRT_RAW === '1' ? [] : [
  (await pass('human-collar.js')).dressCollars, (await pass('human-seat.js')).easeSeats, (await pass('human-coat.js')).fitCoats,
  (await pass('human-sleeve.js')).fitSleeves, (await pass('human-tailor-1835.js')).tailor1835, (await pass('human-regulars.js')).fitRegulars,
  (await pass('human-frockcoat.js')).fitFrockCoat, (await pass('human-gown.js')).fitGown, (await pass('human-waist.js')).fitWaist,
  (await pass('human-silver.js')).engraveSilver];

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
    for (const f of PASSES) f(gltf.scene);
    gltfs.set(key, gltf);
  }
  return gltfs.get(key);
}
/** A figure as humans.js builds one: a SkeletonUtils clone of the shared GLTF, under a root. */
async function rig(asset, lod, clip = 'idle', heading = 0.7) {
  const gltf = await gltfOf(asset, lod);
  const scene = SkeletonUtils.clone(gltf.scene);
  const root = new THREE.Group(); root.position.set(4, 0.3, -7); root.rotation.y = heading; root.add(scene);
  const mixer = new THREE.AnimationMixer(scene);
  mixer.clipAction(gltf.animations.find(a => a.name === clip)).play();
  mixer.update(0); root.updateMatrixWorld(true);
  const bones = {};
  scene.traverse(o => { if (o.isBone) bones[o.name] = o; });
  // The mixer writes a bone only when the clip's value changes, so a pose set by hand is
  // undone by hand: the legs as the clip left them.
  const legRest = ['thigh_l', 'thigh_r', 'calf_l', 'calf_r'].map(n => [bones[n], bones[n].quaternion.clone()]);
  return { root, scene, mixer, gltf, bone: n => bones[n], legRest };
}
const world = (o) => o.getWorldPosition(new THREE.Vector3());
/** A world point in the figure's frame (+X its left, +Z its front, +Y up), from its root. */
const figure = (r, p) => p.clone().sub(r.root.position).applyAxisAngle(new THREE.Vector3(0, 1, 0), -r.root.rotation.y);
const leftAxis = (r) => new THREE.Vector3(1, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), r.root.rotation.y);
function skinned(mesh) {
  const pos = mesh.geometry.attributes.position, out = new Float64Array(pos.count * 3), v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) { mesh.getVertexPosition(i, v); v.applyMatrix4(mesh.matrixWorld); out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z; }
  return out;
}
const meshNamed = (r, re) => { let m = null; r.scene.traverse(o => { if (!m && o.isSkinnedMesh && re.test(o.name)) m = o; }); return m; };
const bodyOf = (r) => { let m = null; r.scene.traverse(o => { if (!m && o.isSkinnedMesh && /^skin/.test(o.material?.name ?? '')) m = o; }); return m; };

/** Rotate a bone in the world about `axis` by `angle`. */
function turnWorld(bone, axis, angle) {
  bone.parent.updateWorldMatrix(true, false);
  const pq = bone.parent.getWorldQuaternion(new THREE.Quaternion());
  const wq = pq.clone().multiply(bone.quaternion);
  bone.quaternion.copy(pq.invert().multiply(new THREE.Quaternion().setFromAxisAngle(axis, angle).multiply(wq)));
}
/** A stride set by hand over the standing pose: + thigh = flexed (knee forward), + knee = bent. */
function setLegs(r, legs) {
  for (const [b, q] of r.legRest) b.quaternion.copy(q);
  const L = leftAxis(r);
  for (const [s, thigh, knee] of legs) {
    turnWorld(r.bone(`thigh_${s}`), L, -thigh * Math.PI / 180);
    turnWorld(r.bone(`calf_${s}`), L, knee * Math.PI / 180);
  }
}

/**
 * Every leg vertex (body, weighted to a thigh or calf) below the hips, against the skirt on
 * the ray from the body's axis through it. Returns the least clearance (m; > 0 is inside).
 */
function containment(r, skirt, open = false) {
  // The legs: the skin, and every tube worn over it (trousers, breeches, stockings, leggings,
  // boot shafts), which stand off the skin by their ease.
  const legMeshes = [bodyOf(r), ...(skirtMeshes(r.scene)?.tubes ?? [])];
  const hips = figure(r, world(r.bone('thigh_l')).add(world(r.bone('thigh_r'))).multiplyScalar(0.5));
  const S = skinned(skirt), BINS = 180;
  // The skirt's surface, not only its vertices: every triangle sampled every 1.2 cm.
  const bins = Array.from({ length: BINS }, () => []);
  const idx = skirt.geometry.index.array, P = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], q = new THREE.Vector3();
  for (let t = 0; t < idx.length; t += 3) {
    for (let e = 0; e < 3; e++) P[e].set(S[idx[t + e] * 3], S[idx[t + e] * 3 + 1], S[idx[t + e] * 3 + 2]);
    const k = Math.max(1, Math.ceil(Math.max(P[0].distanceTo(P[1]), P[1].distanceTo(P[2]), P[2].distanceTo(P[0])) / 0.012));
    for (let i = 0; i <= k; i++) for (let j = 0; j <= k - i; j++) {
      q.copy(P[0]).addScaledVector(P[1].clone().sub(P[0]), i / k).addScaledVector(P[2].clone().sub(P[0]), j / k);
      const p = figure(r, q), X = p.x - hips.x, Z = p.z - hips.z, th = Math.atan2(X, Z);
      bins[((Math.floor((th / (2 * Math.PI)) * BINS) % BINS) + BINS) % BINS].push(p.y, Math.hypot(X, Z), th);
    }
  }
  let worst = Infinity, at = null, n = 0;
  const win = 3 * Math.PI / 180;
  for (const leg of legMeshes) {
    const B = skinned(leg), skel = leg.skeleton;
    const si = leg.geometry.attributes.skinIndex, sw = leg.geometry.attributes.skinWeight;
    const legIdx = new Set(skel.bones.map((b, i) => (/^(thigh|calf)_[lr]$/.test(b.name) ? i : -1)).filter(i => i >= 0));
    for (let i = 0; i < si.count; i++) {
      let w = 0; for (let c = 0; c < 4; c++) if (legIdx.has(si.getComponent(i, c))) w += sw.getComponent(i, c);
      if (w < 0.5) continue;
      const p = figure(r, new THREE.Vector3(B[i * 3], B[i * 3 + 1], B[i * 3 + 2]));
      if (p.y > hips.y - 0.1) continue;
      const X = p.x - hips.x, Z = p.z - hips.z, th = Math.atan2(X, Z), rl = Math.hypot(X, Z);
      const b0 = Math.floor((th / (2 * Math.PI)) * BINS);
      let rs = Infinity, hem = Infinity;
      for (let d = -2; d <= 2; d++) {
        const list = bins[(((b0 + d) % BINS) + BINS) % BINS];
        for (let m = 0; m < list.length; m += 3) {
          let dth = Math.abs(list[m + 2] - th); if (dth > Math.PI) dth = 2 * Math.PI - dth;
          if (dth > win) continue;
          hem = Math.min(hem, list[m]);
          if (Math.abs(list[m] - p.y) < 0.012) rs = Math.min(rs, list[m + 1]);
        }
      }
      if (p.y < hem + 0.03) continue; // below the hem: a shoe or an ankle shows, as it does
      // An open garment (a coat's skirts open in front, a tailcoat's tails, an apron, a blanket
      // wrapped and tucked): only where its cloth is, at that height and angle.
      if (open && rs === Infinity) continue;
      n++;
      const c = (rs === Infinity ? 0 : rs) - rl;
      if (c < worst) { worst = c; at = { y: +p.y.toFixed(3), th: +(th * 180 / Math.PI).toFixed(0), leg: +rl.toFixed(3), skirt: +rs.toFixed(3), on: leg === legMeshes[0] ? 'skin' : leg.name.replace(/_lod\d*$/, '') }; }
    }
  }
  return { worst, at, n };
}

/** The hem as one ring: bins round the body stay in order, and no hem edge tears open. */
function hemRing(r, skirt, rest) {
  const hips = figure(r, world(r.bone('thigh_l')).add(world(r.bone('thigh_r'))).multiplyScalar(0.5));
  const S = skinned(skirt), n = S.length / 3;
  const P = (A, i) => figure(r, new THREE.Vector3(A[i * 3], A[i * 3 + 1], A[i * 3 + 2]));
  let yMin = Infinity; for (let i = 0; i < n; i++) yMin = Math.min(yMin, rest.F[i * 3 + 1]);
  const ring = []; for (let i = 0; i < n; i++) if (rest.F[i * 3 + 1] < yMin + 0.03) ring.push(i);
  const BINS = 48, sum = new Float64Array(BINS), cnt = new Uint16Array(BINS);
  for (const i of ring) {
    const th0 = Math.atan2(rest.F[i * 3] - rest.hx, rest.F[i * 3 + 2] - rest.hz);
    const p = P(S, i); let d = Math.atan2(p.x - hips.x, p.z - hips.z) - th0;
    d = Math.atan2(Math.sin(d), Math.cos(d));
    const k = ((Math.floor(((th0 + Math.PI) / (2 * Math.PI)) * BINS) % BINS) + BINS) % BINS;
    const centre = -Math.PI + (k + 0.5) * 2 * Math.PI / BINS, rel = th0 + d - centre;
    sum[k] += Math.atan2(Math.sin(rel), Math.cos(rel)); cnt[k]++;
  }
  const order = [];
  for (let k = 0; k < BINS; k++) if (cnt[k]) order.push(-Math.PI + (k + 0.5) * 2 * Math.PI / BINS + sum[k] / cnt[k]);
  let crossed = 0;
  for (let k = 1; k < order.length; k++) if (!(order[k] > order[k - 1])) crossed++;
  // The hem's own edges: none stretched past twice its length and 2 cm.
  const inRing = new Set(ring), idx = skirt.geometry.index.array;
  let worstEdge = 0;
  for (let t = 0; t < idx.length; t += 3) for (let e = 0; e < 3; e++) {
    const a = idx[t + e], b = idx[t + (e + 1) % 3];
    if (!inRing.has(a) || !inRing.has(b)) continue;
    const l0 = Math.hypot(rest.F[a * 3] - rest.F[b * 3], rest.F[a * 3 + 1] - rest.F[b * 3 + 1], rest.F[a * 3 + 2] - rest.F[b * 3 + 2]);
    const l1 = Math.hypot(S[a * 3] - S[b * 3], S[a * 3 + 1] - S[b * 3 + 1], S[a * 3 + 2] - S[b * 3 + 2]);
    worstEdge = Math.max(worstEdge, l1 - (2 * l0 + 0.02));
  }
  return { crossed, bins: order.length, worstEdge, ring: ring.length };
}
/** The skirt as it stands (figure frame), for the ring and the front hem. */
function restOf(r, skirt) {
  const S = skinned(skirt), n = S.length / 3, F = new Float64Array(n * 3);
  for (let i = 0; i < n; i++) { const p = figure(r, new THREE.Vector3(S[i * 3], S[i * 3 + 1], S[i * 3 + 2])); F[i * 3] = p.x; F[i * 3 + 1] = p.y; F[i * 3 + 2] = p.z; }
  const hips = figure(r, world(r.bone('thigh_l')).add(world(r.bone('thigh_r'))).multiplyScalar(0.5));
  return { F, hx: hips.x, hz: hips.z };
}
/** The mean forward reach of the front of the hem (within 20 deg of straight ahead). */
function frontHem(r, skirt, rest) {
  const S = skinned(skirt), n = S.length / 3;
  let yMin = Infinity; for (let i = 0; i < n; i++) yMin = Math.min(yMin, rest.F[i * 3 + 1]);
  let z = 0, c = 0;
  for (let i = 0; i < n; i++) {
    if (rest.F[i * 3 + 1] > yMin + 0.04) continue;
    if (Math.abs(Math.atan2(rest.F[i * 3] - rest.hx, rest.F[i * 3 + 2] - rest.hz)) > 20 * Math.PI / 180) continue;
    z += figure(r, new THREE.Vector3(S[i * 3], S[i * 3 + 1], S[i * 3 + 2])).z; c++;
  }
  return z / c;
}
const step = (r, sk, dt, opts, legs = null) => {
  if (legs) setLegs(r, legs); else r.mixer.update(dt);
  sk.apply(dt, { root: r.root, ...opts });
  r.root.updateMatrixWorld(true);
};

// T-4543. In an in-place turn there is no translation to drive the pendulum.
// Measure the hem's mean tangential slip, separately from leg clearance.
{
  async function slip(rate, direction) {
    const r = await rig('glessner_frances_m_1904', 1, 'idle', 0);
    const sk = createHumanSkirt({ scene: r.scene });
    const advance = (angle) => {
      r.root.rotation.y = angle;
      r.root.updateMatrixWorld(true);
      sk.apply(1 / rate);
    };
    const tangent = () => {
      const x = sk.snapshot().state;
      return sk.binding.dir.reduce((sum, [dx, dz], k) => sum + x[4*k + 2]*dz - x[4*k + 3]*dx, 0) / N_PANELS;
    };
    for (let i = 0; i <= rate; i++) advance(1.6 * direction * i / rate);
    const atStop = tangent();
    advance(1.6 * direction);
    assert(Math.abs(tangent()) > Math.abs(atStop) * 0.65, 'the hem has weight as the wearer stops');
    for (let i = 0; i < 2 * rate; i++) advance(1.6 * direction);
    assert(Math.abs(tangent()) < 0.0002, 'a stationary hem settles');
    sk.dispose();
    return atStop;
  }
  const left = await slip(30, 1), right = await slip(120, -1);
  assert(left < -0.005 && right > 0.005 && Math.abs(left + right) < 0.001, 'turns trail in opposite directions at 30 and 120 Hz');
  console.log('T-4543: turning hem lag, metres', left, right);
}

// T-4862. Isolate a sudden halt from leg motion. Read the actual skinned
// front edge 300 ms later, then let the garment settle under its own weight.
{
  async function brake(intervals) {
    const r = await rig('reynolds_mary_1904_maid', 1, 'idle', 0);
    const skirt = skirtMeshes(r.scene).skirt, rest = restOf(r, skirt);
    const sk = createHumanSkirt({ scene: r.scene });
    const start = frontHem(r, skirt, rest);
    r.root.position.z = 0;
    sk.apply(intervals[0] / 120, { state: 'walking' });
    r.root.updateMatrixWorld(true);
    let ticks = 0, frame = 0;
    const advance = end => {
      while (ticks < end) {
        const step = Math.min(intervals[frame++ % intervals.length], end - ticks);
        ticks += step;
        r.root.position.z = 1.2 * Math.min(ticks / 120, 1);
        sk.apply(step / 120, { state: ticks <= 120 ? 'walking' : 'standing' });
        r.root.updateMatrixWorld(true);
      }
    };
    advance(120); // stop at exactly one second, on a frame boundary
    advance(156);
    const swing = frontHem(r, skirt, rest) - start;
    advance(516);
    assert(Math.abs(frontHem(r, skirt, rest) - start) < 0.001, 'the hem settles after braking');
    sk.dispose();
    return swing;
  }
  const slow = await brake([4]), fast = await brake([1]), uneven = await brake([1, 4]);
  console.log('T-4862: front hem travel after a halt at 30 Hz, 120 Hz and alternating rates (m)', slow, fast, uneven);
  assert(slow > 0.02 && slow < 0.05 && Math.abs(slow - fast) < 0.001, 'the same stop gives the same bounded forward swing');
  assert(Math.abs(uneven - fast) < 0.001, 'a longer frame finishes only the remaining braking impulse');
}

