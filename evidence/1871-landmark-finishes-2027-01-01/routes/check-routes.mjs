// From chicago/4d: node /path/to/check-routes.mjs /path/to/rooms.json
// Independent structural check of saved paths and room visibility at the endpoint.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
const {cellGraph, visibleRooms, roomsAt} = await import(pathToFileURL(resolve('interiors/lib/cells.mjs')));
const {properlyCross}=await import(pathToFileURL(resolve('interiors/lib/geometry.mjs')));
const {PORTALS}=await import(pathToFileURL(resolve('interiors/lib/plan.mjs')));
const {WALK}=await import(pathToFileURL(resolve('renderers/web/js/travel-settings.js')));
const eyes=[...new Set([1.66,WALK.eyeHeight])];
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const index = read('interiors/landmarks/1871.json').landmarks;
const {buildings,totals} = read(process.argv[2]);
assert.equal(totals.failures,0);
assert.equal(totals.rooms,totals.routes);
assert.equal(buildings.length,totals.buildings);
const sameXY = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1]) < 1e-4;
const result = buildings.map(b => {
  const filename='interiors/landmarks/'+index.find(p=>p.id===b.building).plan;
  assert.equal(createHash('sha256').update(fs.readFileSync(filename)).digest('hex'),b.plan_sha256);
  const plan=read(filename);
  const g=cellGraph(plan);
  assert.deepEqual(b.routes.map(r=>r.room),plan.rooms.map(r=>r.id));
  const edges=plan.portals.filter(o=>PORTALS[o.kind].walk).map(o=>o.rooms)
    .concat(plan.stairs.map(t=>[t.from.room,t.to.room]));
  const {x0_m,z0_m,cell_m,columns,rows}=b.grid;
  const x=c=>c%columns, z=c=>Math.floor(c/columns);
  const xy=c=>[x0_m+cell_m*(x(c)+0.5),z0_m+cell_m*(z(c)+0.5)];
  let peak=0,total=0;
  for (const [i,r] of b.routes.entries()) {
    const label=b.building+'/'+r.room;
    const start=b.entries.find(e=>e.portal===r.entry);
    const cells=r.turn_cells;
    assert.ok(start.open&&start.blocked_when_shut,label);
    assert.ok(sameXY(xy(cells[0]),start.threshold_xz_m),label);
    const sill=plan.portals.find(p=>p.id===r.entry && p.kind==='street_door');
    assert.ok(sill.rooms.includes(start.room),label);
    assert.ok(cells.slice(1).some((c,j)=>properlyCross(xy(cells[j]),xy(c),...sill.edge)),label+' missing street crossing');
    assert.equal(r.via[0],start.room,label);
    assert.equal(r.via.at(-1),r.room,label);
    for(let j=1;j<r.via.length;j++){
      assert.ok(edges.some(e=>e.includes(r.via[j-1])&&e.includes(r.via[j])),label+' passage '+r.via[j-1]+' -> '+r.via[j]);
    }
    let steps=0;
    for (const [k,c] of cells.entries()) {
      assert.ok(c>=0&&c<columns*rows,label);
      if (k===0)continue;
      let a=cells[k-1];
      assert.ok(x(a)===x(c)||z(a)===z(c),label);
      const dir=(x(c)===x(a)?columns:1)*Math.sign(c-a);
      while(a!==c){steps++;a+=dir;}
    }
    assert.equal(steps,r.grid_moves,label);
    assert.ok(Math.abs(steps*cell_m-r.length_m)<1e-4,label);
    assert.ok(sameXY(xy(cells.at(-1)),r.target_xz_m),label);
    const [px,pz]=r.target_xz_m;
    for(const eye of eyes) {
      const y=r.floor_m+eye;
      assert.ok(roomsAt(g,px,y,pz).includes(i),label);
      const view=visibleRooms(g,{x:px,y,z:pz});
      assert.ok(view.rooms.has(i),label);
      peak=Math.max(peak,view.rooms.size);
    }
    total+=steps;
  }
  return {building:b.building,door_starts:[...new Set(b.routes.map(r=>r.entry))],route_endpoints_visible:b.routes.length,peak_rooms_in_view:peak,total_moves_one_way:total};
});
const sum=f=>result.reduce((s,r)=>s+f(r),0);
console.log(JSON.stringify({eyes_m:eyes,street_doors_crossed:sum(r=>r.door_starts.length),route_endpoints_visible:sum(r=>r.route_endpoints_visible),total_moves_one_way:sum(r=>r.total_moves_one_way),buildings:result},null,2));
