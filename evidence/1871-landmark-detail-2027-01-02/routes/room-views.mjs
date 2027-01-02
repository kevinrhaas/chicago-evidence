// T-4912. From chicago/4d run
// node /path/to/room-views.mjs /path/to/drawn-routes.json > room-views.json
// Supply additional building ids to restrict a run. Requires local furniture GLBs.
// Node geometry check. The GLB decoder, daylight and draw counts follow
// tools/test_interiors_landmark.mjs. Textures, people, city and GPU are absent.
import fs from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { register } from 'node:module';
import assert from 'node:assert/strict';

const local = rel => pathToFileURL(resolve(rel)).href;
const vendor = local('renderers/web/vendor/three-0.185.1') + '/';
register(`data:text/javascript,${encodeURIComponent(`export function resolve(s, c, next) {
  if (s === 'three') return { url: '${vendor}three.module.js', shortCircuit: true };
  if (s.startsWith('three/addons/')) return { url: '${vendor}addons/' + s.slice(13), shortCircuit: true };
  return next(s, c);
}`)}`, import.meta.url);
const THREE = await import('three');
const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js');
const { createInteriorEntry } = await import(local('renderers/web/js/interior-entry.js'));
const { createWalker, footprintsFrom } = await import(local('renderers/web/js/walker.js'));
const { createInteractions } = await import(local('renderers/web/js/interact.js'));
const lib = name => import(local('interiors/lib/' + name + '.mjs'));
const { landmarkRecord } = await lib('landmark');
const { cellOf, standAt } = await lib('walk');
const [door, job, batched, cells, light, lit, daylight, lampDraw, furniture] =
  await Promise.all(['door','entry-job','batched','cells','light','lit','daylight','lamp-draw','furniture-draw'].map(lib));
const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const sha = path => createHash('sha256').update(fs.readFileSync(path)).digest('hex');
const { landmarks } = read('interiors/landmarks/1871.json');
const library = read('interiors/library/rooms-1871.json');
const kits = { period: read('interiors/furniture/period-kit.json'), dressing: read('interiors/furniture/dressing-kit.json'),
  models: read('interiors/furniture/models.json') };
const lamps = read('interiors/light/lamps.json');
const full = read('tools/memory_ceilings.json').interiors.tiers.desktop;
const loader = new GLTFLoader();
const generated = {
  base: local('interiors/furniture/generated') + '/',
  load(url) {
    // Keep all GLB binary data and transforms, replace materials for Node.
    const bytes = fs.readFileSync(new URL(url));
    const end = 20 + bytes.readUInt32LE(12), doc = JSON.parse(bytes.subarray(20, end));
    delete doc.images;
    delete doc.textures;
    doc.materials = doc.materials.map(() => ({}));
    bytes.fill(32, 20, end);
    bytes.write(JSON.stringify(doc), 20);
    return loader.parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), '');
  },
};
globalThis.fetch = async url => new Response(fs.readFileSync(url));
const dt = 1 / 60;
const cameraSetup = {
  width: 1280, height: 800, fov_deg: 70, pitch_deg: -10, eye_m: 1.66,
  plan_yaw_deg: [0,45,90,135,180,225,270,315],
  direction: 'Plan +z at zero, +x at 90 degrees.',
};
function setup(record, sidecar, plan) {
  const { id } = record;
  const frame = door.contextFrame(record);
  const camera = new THREE.PerspectiveCamera(cameraSetup.fov_deg, cameraSetup.width / cameraSetup.height, 0.1, 3000);
  const terrain = { walkHeight: () => frame.y, surfaceHeight: () => frame.y, isWater: () => false };
  const footprints = footprintsFrom(new Map([[id, { id, sidecar }]]));
  const [local_e, local_n] = door.toWorld(frame, 0, -record.depth_m / 2 - 4);
  const spawn = { local_e, local_n };
  const walker = createWalker({ camera, terrain, footprints, spawn });
  walker.teleport(spawn);
  const problems = [];
  const world = { interiorDaylight: () => ({ key: [3, 3, 3], keyDir: [0.4, 0.6, -0.7],
    fillUp: [0.8, 0.9, 1.1], ground: [0.3, 0.28, 0.25], exposure: 1, sunK: 1, nightK: 0 }) };
  const entry = createInteriorEntry({ THREE, world, scene: new THREE.Scene(), walker, interactions: createInteractions(),
    problems, generated, drawsInside: full.draws_inside, landmarks: [{ id, record, plan }],
    shellCut() {}, groundCut() {},
    libs: { door, job, batched, kit: { templates: [] }, library, cells, kits, furniture, light, lit, daylight, lampDraw, lamps } });
  entry.scan();
  return { entry, camera, walker, problems };
}

function drawCost(x, camera) {
  let triangles = 0, draws = 0, generatedInstances = 0, reducedInstances = 0;
  const visible = new Map();
  x.group.traverseVisible(m => {
    if (m.isBatchedMesh) {
      m.onBeforeRender(null, null, camera, m.geometry, m.material);
      draws += m._multiDrawCount;
      for (let i = 0; i < m._multiDrawCount; i++) triangles += m._multiDrawCounts[i] / 3;
    } else if (m.isMesh) {
      draws++;
      triangles += (m.geometry.index?.count ?? m.geometry.attributes.position.count) / 3 * (m.isInstancedMesh ? m.count : 1);
      if (m.userData.furniture?.generated) {
        generatedInstances += m.count;
        const draw = m.userData.furniture.draw;
        const original = x.furniture.meshes[draw];
        if (m.geometry !== original.geometry) reducedInstances += m.count;
        assert.equal(m.material.uuid, original.material.uuid);
        // Check material, fitted transform and tint, regardless of draw order.
        for (let i = 0; i < m.count; i++) {
          const key = instanceKey(m, i);
          visible.set(key, (visible.get(key) ?? 0) + 1);
        }
      }
    }
  });
  // Use the whole fitted source box directly, before the selector's safety
  // margin. Every touching instance should remain at its exact placement.
  const vp = new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).multiply(x.group.matrixWorld);
  const frustum = new THREE.Frustum().setFromProjectionMatrix(vp);
  const matrix = new THREE.Matrix4(), box = new THREE.Box3();
  let intersecting = 0, missing = 0;
  for (const { source, enabled } of x.furniture?.detail?.packs ?? []) {
    if (!enabled) continue;
    for (let i = 0; i < source.count; i++) {
      source.getMatrixAt(i, matrix);
      box.copy(source.geometry.boundingBox).applyMatrix4(matrix);
      if (!frustum.intersectsBox(box)) continue;
      intersecting++;
      const key = instanceKey(source, i), count = visible.get(key);
      if (!count) missing++;
      else visible.set(key, count - 1);
    }
  }
  return { draws, triangles, generatedInstances, reducedInstances, intersecting, missing };
}
function instanceKey(mesh, i) {
  return mesh.userData.furniture.draw + '/' + mesh.instanceMatrix.array.subarray(16 * i, 16 * i + 16).join(',') +
    '/' + mesh.instanceColor.array.subarray(3 * i, 3 * i + 3).join(',');
}
const failures = [];
function fail(where, reason) {
  failures.push({ where, reason });
  console.error(where, reason);
}
async function audit(b) {
  const id = b.building;
  const row = landmarks.find(r => r.id === id), filename = 'interiors/landmarks/' + row.plan;
  assert.equal(sha(filename), b.plan_sha256);
  const plan = read(filename), sidecar = read('data/sidecars/1871/' + id + '.json');
  assert.deepEqual(b.routes.map(r => r.room), plan.rooms.map(r => r.id));
  const record = landmarkRecord({ ...row, sidecar, inset_m: row.wall_m, baseY: 1.25 });
  const { entry, camera, walker, problems } = setup(record, sidecar, plan);
  try {
    await entry.pending;
    assert.deepEqual(problems, []);
    const x = entry.entries.get(id);
    assert.ok(x, 'building did not install');
    for (let i = 0; i < 2000 && (!x.light.draw.lit || x.light.job); i++) entry.update(dt);
    assert.ok(x.light.draw.lit && !x.light.job, 'daylight pass did not finish');
    x.group.updateMatrixWorld();
    const rooms = [];
    for (const [i, r] of b.routes.entries()) {
      const [px, pz] = r.target_xz_m, tag = id + '/' + r.room;
      const c = cellOf(x.res.bake, px, pz), s = standAt(x.res.bake, c, r.floor_m);
      const [e, n] = door.toWorld(x.frame, px, pz);
      const groundY = x.frame.y + r.floor_m, eyeY = groundY + cameraSetup.eye_m;
      Object.assign(walker.state, { e, n, groundY, eyeY });
      camera.position.set(e, eyeY, -n);
      entry.update(dt);
      const start = (Array.isArray(x.view.start) ? x.view.start : []).map(j => plan.rooms[j].id);
      const here = entry.room?.id, walked = plan.rooms[s?.layer?.room[c]]?.id;
      const standing = !!(s?.walk && Math.abs(s.y - r.floor_m) < 0.001 && walked === r.room &&
        x.view.rooms.has(i) && start.includes(r.room) && here === r.room);
      if (!standing) fail(tag, { walk: s?.walk, floor: s?.y, room: walked, start, here });
      const dropped = x.furniture?.dropped?.length ?? 0;
      if (dropped) fail(tag, { dropped });
      const views = [];
      for (const yaw of cameraSetup.plan_yaw_deg) {
        const angle = yaw * Math.PI / 180;
        const [le, ln] = door.toWorld(x.frame, px + Math.sin(angle), pz + Math.cos(angle));
        camera.lookAt(le, eyeY + Math.tan(cameraSetup.pitch_deg * Math.PI / 180), -ln);
        camera.updateMatrixWorld();
        entry.beforeRender(camera);
        const view = drawCost(x, camera);
        entry.afterRender();
        if (!view.draws || !view.triangles || view.draws > full.draws_inside || view.triangles > full.triangles_inside || view.missing)
          fail(tag + '/' + yaw, view);
        views.push({ yaw, ...view });
      }
      rooms.push({ room: r.room, target_xz_m: r.target_xz_m, floor_m: r.floor_m, standing, walked, here, start,
        portal_rooms: x.view.rooms.size, dropped, views });
    }
    assert.deepEqual(problems, []);
    if (entry.census.drawnMax > full.draws_inside) fail(id, { census: entry.census.drawnMax });
    return { building: id, lit: !!x.light.draw.lit, census_draws_max: entry.census.drawnMax, rooms };
  } finally {
    entry.dispose();
  }
}
const source = process.argv[2], selection = new Set(process.argv.slice(3));
const routes = read(source);
assert.equal(routes.year, 1871);
assert.equal(routes.model_placement, 'drawn');
assert.equal(routes.totals.failures, 0);
if (!selection.size) assert.deepEqual(routes.buildings.map(b => b.building), landmarks.map(b => b.id));
const buildings = [];
for (const b of routes.buildings) {
  if (selection.size && !selection.has(b.building)) continue;
  try {
    const result = await audit(b);
    buildings.push(result);
    const views = result.rooms.flatMap(r => r.views);
    console.error(b.building, result.rooms.length, 'rooms', views.length, 'views', Math.max(...views.map(v => v.triangles)),
      'triangles', Math.max(...views.map(v => v.draws)), 'draws', failures.length, 'cumulative failures');
  } catch (err) {
    fail(b.building, err.stack ?? String(err));
  }
}
const rooms = buildings.flatMap(b => b.rooms), views = rooms.flatMap(r => r.views);
const totals = {
  buildings: buildings.length, rooms: rooms.length, views: views.length,
  standing: rooms.filter(r => r.standing).length, dropped_draws: rooms.reduce((a, r) => a + r.dropped, 0),
  max_triangles: Math.max(0, ...views.map(v => v.triangles)), max_draws: Math.max(0, ...views.map(v => v.draws)),
  generated_instances: views.reduce((a, v) => a + v.generatedInstances, 0),
  reduced_instances: views.reduce((a, v) => a + v.reducedInstances, 0),
  intersecting_instances: views.reduce((a, v) => a + v.intersecting, 0),
  missing_instances: views.reduce((a, v) => a + v.missing, 0), failures: failures.length,
};
console.error(totals);
console.log(JSON.stringify({
  year: 1871, tier: 'Full', route_sha256: sha(source), camera: cameraSetup,
  scope: 'Node geometry and room selection at generated route endpoints. Daylight probes on, doors shut, no people, textures, street or GPU. Batched draws priced separately. Instance totals count each appearance.',
  ceilings: { draws: full.draws_inside, triangles: full.triangles_inside },
  totals, failures, buildings,
}, null, 2));
if (failures.length || !buildings.length) process.exitCode = 1;
