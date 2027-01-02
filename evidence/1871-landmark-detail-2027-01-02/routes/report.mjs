import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import assert from 'node:assert/strict';
const read = file => JSON.parse(readFileSync(new URL(file+'.json',import.meta.url),'utf8'));
const summary = { layouts: [], walks: 0, walker_updates: 0 };
const layouts = ['drawn','plain'];
for(const key of layouts) {
  const main=read(key+'-routes'), extra=read(key+'-extra-routes');
  const buildings=main.buildings.map(b=>{
    const runs=[b,...extra.buildings.filter(test=>test.building===b.building)];
    const routes=runs.flatMap(test=>test.routes);
    assert.ok(runs.every(t=>t.plan_sha256===b.plan_sha256&&t.failures.length===0&&t.routes.length===b.rooms));
    assert.ok(runs.every(t=>t.stairs.every(s=>s.walked_both_ways)));
    assert.ok(runs.every(t=>t.entries.every(e=>e.open&&e.blocked_when_shut)));
    assert.ok(b.entries.every(e=>routes.some(r=>r.entry===e.portal)));
    assert.ok(routes.every(r=>r.reachable));
    return {id:b.building, rooms:b.rooms, round_trips:routes.length, doors:b.entries.length, stairs:b.stairs.length};
  });
  for(const suffix of ['','-extra']){
    const v=read(key+suffix+'-visibility'), r=read(key+suffix+'-routes');
    assert.equal(r.totals.routes,v.route_endpoints_visible);
    assert.equal(r.totals.failures,0);
    summary.walks+=r.totals.routes;
    summary.walker_updates+=r.totals.walker_updates;
  }
  summary.layouts.push({name:main.model_placement,buildings,main:main.totals,additional:extra.totals});
}
for(const suffix of ['','-extra']) {
 const a=read('drawn'+suffix+'-routes'), b=read('plain'+suffix+'-routes');
 assert.ok(isDeepStrictEqual(a.buildings.map(b=>b.routes),b.buildings.map(b=>b.routes)));
}
summary.matching_waypoints=true;
summary.views=read('room-views').totals;
console.log(JSON.stringify(summary,null,2));
