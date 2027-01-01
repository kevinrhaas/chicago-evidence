// From chicago/4d: node /path/to/atlas.mjs /path/to/routes.json output.html
import fs from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const {bakeWalk,layerAt}=await import(pathToFileURL(resolve('interiors/lib/walk.mjs')));
const {PORTALS}=await import(pathToFileURL(resolve('interiors/lib/plan.mjs')));
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const {buildings,totals}=read(process.argv[2]);
assert.equal(totals.failures,0);
const index=read('interiors/landmarks/1871.json').landmarks;
const round=n=>Math.round(n*1000)/1000;
function oneBuilding(b){
  const filename='interiors/landmarks/'+index.find(r=>r.id===b.building).plan;
  assert.equal(createHash('sha256').update(fs.readFileSync(filename)).digest('hex'),b.plan_sha256);
  const p=read(filename);
  const {x0_m,z0_m,columns,cell_m}=b.grid;
  const pos=c=>[round(x0_m+(c%columns+0.5)*cell_m),round(z0_m+(Math.floor(c/columns)+0.5)*cell_m)];
  // The saved paths account for furniture. Reconstruct only their floor heights for the map.
  const bake=bakeWalk(p,{cell:cell_m});
  assert.equal(bake.columns,columns);
  assert.ok(Math.abs(bake.x0-x0_m)<0.0001&&Math.abs(bake.z0-z0_m)<0.0001);
  const stairs=bake.flights.map((f,i)=>({
    cells:new Set(f.cells), ids:[f.from,f.to], poly:p.stairs[i].polygon, rise:f.profile.risers,
    on:[p.stairs[i].from.level,p.stairs[i].to.level]
  }));
  const byId=Object.fromEntries(p.rooms.map((r,i)=>[r.id,i]));
  function route(r){
    const cells=[r.turn_cells[0]];
    for(const end of r.turn_cells.slice(1)){
      const a=cells.at(-1), d=Math.sign(end-a)*(a%columns===end%columns?columns:1);
      assert.ok((end-a)%d===0);
      while(cells.at(-1)!==end)cells.push(cells.at(-1)+d);
    }
    let y=bake.doors.find(d=>d.portal===r.entry).floor_m;
    const legs=[], visited=[];
    for(const c of cells) {
      const l=layerAt(bake,c,y);
      assert.ok(l&&l.kind[c]===1&&Math.abs(y-l.h[c])<.28,r.room);
      y=l.h[c];
      const s=stairs.find(q=>q.ids.includes(l.key)&&q.cells.has(c));
      const levels=s?s.on:[l.level];
      if(!s&&l.room[c]>=0&&visited.at(-1)!==l.room[c])visited.push(l.room[c]);
      const active=legs.at(-1);
      if(active?.levels.join()!==levels.join()){
        if(active)active.path.push(pos(c));
        legs.push({levels,path:[pos(c)]});
      }else{
        const path=active.path, prev=path.at(-2), a=path.at(-1), n=pos(c);
        if(prev&&((prev[0]===a[0]&&n[0]===a[0])||(prev[1]===a[1]&&n[1]===a[1])))path.pop();
        path.push(n);
      }
    }
    assert.deepEqual(visited,r.via.map(id=>byId[id]));
    assert.ok(Math.abs(y-r.floor_m)<0.001);
    const room=p.rooms[byId[r.room]];
    const plain=(r.room[0].toUpperCase()+r.room.slice(1)).replaceAll('_',' ');
    const label=room.label || plain.replace(/^(Stair|Passage) ([ew])\d$/,(_,part,side)=>(side==='e'?'East':'West')+' '+part.toLowerCase());
    return {id:r.room,label,level:r.level,floor:r.floor_m,path:legs,length:r.length_m,via:visited,entry:r.entry,poly:room.polygon,target:r.target_xz_m};
  }
  const rooms=b.routes.map(route);
  const openings=p.portals.filter(o=>PORTALS[o.kind].walk).map(o=>({edge:o.edge,lev:p.rooms[byId[o.rooms.find(id=>id!=='outside')]].level,out:o.kind==='street_door'}));
  const body={id:b.building,label:p.label,entries:b.entries.length,rooms,stairs:stairs.map(({poly,rise,on})=>({poly,rise,on})),openings,levels:p.levels.map(l=>l.floor_m)};
  console.error(body.label,rooms.length);
  return body;
}
const data={totals,plans:buildings.map(oneBuilding)};
const tpl=fs.readFileSync(new URL('./atlas.html',import.meta.url),'utf8');
fs.writeFileSync(process.argv[3],tpl.replace('/*DATA*/',()=>JSON.stringify(data).replaceAll('<','\\u003c')));
