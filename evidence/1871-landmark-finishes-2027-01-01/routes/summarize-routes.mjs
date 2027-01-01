// node summarize-routes.mjs DIRECTORY [PREVIOUS_DIRECTORY] > summary.json
// Count each room, stair and threshold once. Alternate starts or furnishing variants add replays.
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {isDeepStrictEqual} from 'node:util';
import assert from 'node:assert/strict';
const [dir,previous]=process.argv.slice(2);
const load=(d,key)=>JSON.parse(readFileSync(resolve(d,key+'.json'),'utf8'));
const main=load(dir,'routes'), extras=load(dir,'extra-routes'), drawn=load(dir,'drawn-routes');
const all=[main,extras,drawn];
const reports=['visibility','extra-visibility','drawn-visibility'].map(k=>load(dir,k));
const before=previous?load(previous,'routes'):null;
const previousExtras=previous?load(previous,'extra-routes'):null;
for (const [i,s] of all.entries()) {
  assert.equal(s.totals.failures,0);
  assert.equal(s.totals.rooms,s.totals.routes);
  assert.equal(s.totals.rooms,reports[i].route_endpoints_visible);
  assert.deepEqual(reports[i].eyes_m,reports[0].eyes_m);
  assert.ok(s.buildings.every(b=>b.entries.every(e=>e.open&&e.blocked_when_shut)));
  assert.ok(s.buildings.every(b=>b.stairs.every(t=>t.walked_both_ways)));
}
const edits=[];
const buildings=main.buildings.map(b=>{
  const repetitions=extras.buildings.filter(r=>r.building===b.building);
  const runs=[b,...repetitions];
  const routes=runs.flatMap(run=>run.routes);
  const starts=b.entries.map(e=>{
    const from=routes.filter(r=>r.entry===e.portal);
    assert.ok(from.length>0,b.building+' '+e.portal);
    assert.ok(from.every(r=>r.via[0]===e.room&&r.reachable));
    return {entry:e.portal,into:e.room,round_trips:from.length};
  });
  for(const run of repetitions) {
    assert.equal(run.plan_sha256,b.plan_sha256);
    assert.equal(run.routes.length,b.rooms);
    assert.ok(run.routes.every(r=>r.entry===run.forced_entry));
    assert.ok(!b.routes.some(r=>r.entry===run.forced_entry));
  }
  if(previous)for(const run of runs) {
    const prior=(run===b?before:previousExtras).buildings.find(x=>x.building===b.building&&x.forced_entry===run.forced_entry);
    assert.ok(prior);
    for(const r of run.routes) {
      const old=prior.routes.find(t=>t.room===r.room);
      if(!isDeepStrictEqual(r,old))edits.push({building:b.building,room:r.room,entry:r.entry,old_m:old?.length_m,new_m:r.length_m,changed_fields:Object.keys(r).filter(k=>!isDeepStrictEqual(r[k],old?.[k]))});
    }
  }
  const longest=b.routes.reduce((a,r)=>a.length_m>r.length_m?a:r);
  return {building:b.building,rooms:b.rooms,entrances:starts,flights:b.stairs.length,stairs_risers:b.stairs.reduce((s,f)=>s+f.risers,0),
    largest_route_step_m:b.largest_step_m,longest_grid_path:{room:longest.room,entry:longest.entry,length_m:longest.length_m}};
});
const count=k=>all.reduce((s,d)=>s+d.totals[k],0);
const summary={year:1871,scope:main.scope,
  checks:'One furnished round trip per authored room, then repeat each affected plan starting at every street door missed by the shortest routes. Replay both church plans with alternate fitting placement. Each door was crossed in both directions and checked closed. The supplemental runs count as replays.',
  unique:{landmarks:buildings.length,components:main.totals.components,rooms:main.totals.rooms,doors:main.totals.street_doors,flights:main.totals.flights,risers:main.totals.risers},
  primary_round_trips:main.totals.routes,extra_door_round_trips:extras.totals.routes,church_variant_round_trips:drawn.totals.routes,
  all_round_trips:count('routes'),walker_updates_including_stair_probes:count('walker_updates'),failures:count('failures'),
  culler_endpoint_heights_above_finished_floor_m:reports[0].eyes_m,
  compared_main_and_extra_routes:before?before.totals.routes+previousExtras.totals.routes:undefined,
  routes_changed:before?edits:undefined,buildings};
assert.equal(new Set(buildings.map(b=>b.building)).size,buildings.length);
assert.equal(summary.unique.doors,buildings.reduce((s,b)=>s+b.entrances.length,0));
assert.equal(summary.unique.doors,reports[0].street_doors_crossed+reports[1].street_doors_crossed);
console.log(JSON.stringify(summary,null,2));
