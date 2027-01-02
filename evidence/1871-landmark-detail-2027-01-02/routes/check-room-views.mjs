// From any folder, run node /path/to/check-room-views.mjs drawn-routes.json room-views.json > room-views.csv
// Check the reported standing, counts and limits for every direction in every room.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const routesData = readFileSync(process.argv[2]);
const routes = JSON.parse(routesData);
const views = JSON.parse(readFileSync(process.argv[3]));
assert.equal(views.route_sha256, createHash('sha256').update(routesData).digest('hex'));
assert.equal(routes.model_placement, 'drawn');
assert.equal(routes.totals.failures, 0);
assert.deepEqual(views.failures, []);
assert.equal(views.year, 1871);
assert.equal(views.tier, 'Full');
assert.deepEqual(views.ceilings, { draws: 160, triangles: 500000 });
assert.deepEqual(views.camera.plan_yaw_deg, [0,45,90,135,180,225,270,315]);
assert.deepEqual(views.buildings.map(b => b.building), routes.buildings.map(b => b.building));
const totals = {
  buildings: views.buildings.length, rooms: 0, views: 0, standing: 0, dropped_draws: 0, max_triangles: 0, max_draws: 0,
  generated_instances: 0, reduced_instances: 0, intersecting_instances: 0, missing_instances: 0, failures: 0,
};
const rows = [];
for (const [index, b] of views.buildings.entries()) {
  const planned = routes.buildings[index];
  assert.ok(b.lit && b.census_draws_max <= views.ceilings.draws);
  assert.deepEqual(b.rooms.map(r => r.room), planned.routes.map(r => r.room));
  for (const [j, r] of b.rooms.entries()) {
    const label = b.building + '/' + r.room;
    assert.equal(r.here, r.room, label);
    assert.equal(r.walked, r.room, label);
    assert.ok(r.standing && r.start.includes(r.room) && r.portal_rooms > 0 && r.dropped === 0, label);
    assert.deepEqual(r.target_xz_m, planned.routes[j].target_xz_m);
    assert.equal(r.floor_m, planned.routes[j].floor_m);
    assert.deepEqual(r.views.map(v => v.yaw), views.camera.plan_yaw_deg);
    totals.rooms++;
    totals.standing++;
    const local = { building: b.building, room: r.room, x: r.target_xz_m[0], z: r.target_xz_m[1], floor_m: r.floor_m,
      standing: r.standing, angles: r.views.length, max_draws: 0, max_triangles: 0, peak_yaw: null,
      generated_instances: 0, reduced_instances: 0, intersecting_instances: 0, missing_instances: 0, dropped_draws: r.dropped };
    for (const v of r.views) {
      for (const k of ['draws','triangles','generatedInstances','reducedInstances','intersecting','missing']) {
        assert.ok(Number.isInteger(v[k]) && v[k] >= 0, label + ' ' + k);
      }
      assert.ok(v.draws && v.draws <= views.ceilings.draws, label);
      assert.ok(v.triangles && v.triangles <= views.ceilings.triangles, label);
      assert.ok(v.generatedInstances >= v.reducedInstances && v.generatedInstances >= v.intersecting && !v.missing, label);
      totals.views++;
      local.max_draws = Math.max(local.max_draws, v.draws);
      if (v.triangles > local.max_triangles) {
        local.max_triangles = v.triangles;
        local.peak_yaw = v.yaw;
      }
      local.generated_instances += v.generatedInstances;
      local.reduced_instances += v.reducedInstances;
      local.intersecting_instances += v.intersecting;
      local.missing_instances += v.missing;
    }
    for (const k of ['max_draws','max_triangles']) totals[k] = Math.max(totals[k], local[k]);
    for (const k of ['generated_instances','reduced_instances','intersecting_instances','missing_instances','dropped_draws']) totals[k] += local[k];
    rows.push(local);
  }
}
assert.equal(totals.rooms, routes.totals.rooms);
assert.equal(totals.views, 8 * totals.rooms);
assert.deepEqual(totals, views.totals);
console.log(Object.keys(rows[0]).join(','));
for (const row of rows) console.log(Object.values(row).map(v=>typeof v === 'string' ? '"' + v.replaceAll('"', '""') + '"' : v).join(','));
console.error(totals);
