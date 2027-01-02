// T-4950. From chicago/4d run node /path/to/garret-walk.mjs > rooms.json
// Optional --drawn selects the generated model placement. Optional building IDs after the flag.
// Optional --every-door=rooms.json repeats each building once per street door.
// Uses only Node built-ins and the checkout. Simulation on a furnished walking grid, no browser.
import fs from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';

import {register} from 'node:module';

// The same three.js shim as the repository's landmark walk tests.
const vendor = pathToFileURL(resolve('renderers/web/vendor/three-0.185.1')).href+'/';
register(`data:text/javascript,${encodeURIComponent(`export function resolve(s,c,next) {
  if (s === 'three') return {url:'${vendor}three.module.js', shortCircuit:true};
  if (s.startsWith('three/addons/')) return {url:'${vendor}addons/'+s.slice(13), shortCircuit:true};
  return next(s,c);
}`)}`,import.meta.url);
const THREE = await import('three');
const {createWalker,WALK}=await import(pathToFileURL(resolve('renderers/web/js/walker.js')));
const load = name => import(pathToFileURL(resolve('interiors/lib',name+'.mjs')));
const { PORTALS } = await load('plan');

const { STEP_M, cellOf, layerAt } = await load('walk');
const { prepareEntry, contextFrame, entryWalk, toWorld } = await load('door');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const {templates} = read('data/context/1871/kit.json');
const ids = ['context1871_core_0033_001_s_r04','context1871_core_0164_004_n_r04','context1871_core_0654_005_s_09','context1871_core_0157_014_s_14','context1871_core_0598_021_n_12','context1871_sanborn_s6_t0914','context1871_curve_0265_r_070','context1871_core_0096_024_s_04','context1871_core_0224_012_n_02'];
const sites = read('data/context/1871.json').buildings.filter(b=>ids.includes(b.id));
if(sites.length!==ids.length)throw Error('Missing a test building');
const library = read('interiors/library/rooms-1871.json');
const kits = { period: read('interiors/furniture/period-kit.json'), dressing: read('interiors/furniture/dressing-kit.json'),
  models: read('interiors/furniture/models.json') };
const drawn = process.argv.includes('--drawn');
const extra = process.argv.find(arg=>arg.startsWith('--every-door='))?.slice('--every-door='.length);
const selected = new Set(process.argv.slice(2).filter(arg=>arg!=='--drawn'&&!arg.startsWith('--every-door=')));
const round = v=>Math.round(v*1e4)/1e4;

function topology(plan) {
  // No route across a window, a gallery void, a hoist door or an unconnected floor.
  const edges = new Map(plan.rooms.map(r=>[r.id,[]]));
  const add = (a,b,id)=> { edges.get(a).push([b,id]); edges.get(b).push([a,id]); };
  for (const p of plan.portals) if (PORTALS[p.kind].walk && !p.rooms.includes('outside')) add(...p.rooms,p.id);
  for (const s of plan.stairs) add(s.from.room,s.to.room,s.id);
  const seen = new Map(), groups=[];
  for (const {id} of plan.rooms) {
    if (seen.has(id)) continue;
    const ids = new Set([id]);
    for (const u of ids) for (const [v] of edges.get(u)) ids.add(v);
    for (const u of ids) seen.set(u,groups.length);
    groups.push({rooms: ids.size, entrances: plan.portals.filter(p=>p.kind==='street_door' && p.rooms.some(x=>ids.has(x))).map(p=>p.id)});
  }
  return { seen, groups };
}

// Room targets are the available centres nearest the plan's bounding centre, on their own finished floor.
// A stage is checked on its raised deck and a sunken room at the lower floor. Never finish on a stair.
function audit(row, startPortal) {
  const id=row.id, building={...row,baseY:1.25};
  const entry=prepareEntry({building,template:templates.find(t=>t.id===building.kit),library,kits,drawn});
  const plan=entry.plan, graph=topology(plan);
  if(!entry.ok) throw Error(id+' '+entry.errors);
  const {bake}=entry;
  const {columns:width, rows:height, layers, cell, doors, flights}=bake;
  const frame=contextFrame(building);
  const api=entryWalk(entry,frame,{isOpen:()=>true});
  const closed=entryWalk(entry,frame);
  const n=width*height, size=layers.length*n;
  const pos=c=>[bake.x0+cell*(c%width+0.5),bake.z0+cell*(Math.floor(c/width)+0.5)];
  const world=c=>toWorld(frame,...pos(c));
  const y=node=>frame.y+layers[Math.floor(node/n)].h[node%n];
  const ix=new Map(layers.map((l,i)=>[l,i]));
  const stairCells = new Uint8Array(size);
  for (const f of flights) {
    const ends=layers.map((l,i)=>l.key===f.from || l.key===f.to ? i : -1).filter(i=>i>=0);
    for(const li of ends) for(const c of f.cells) stairCells[li*n+c]=1;
  }
  const failures=[];
  const targets=plan.rooms.map(r=>{
    const xs=r.polygon.map(p=>p[0]),zs=r.polygon.map(p=>p[1]);
    return {level:r.level,floor:plan.levels[r.level].floor_m-(r.sunk_m||0)+(r.platform?.height_m||0),
      x:(Math.min(...xs)+Math.max(...xs))/2,z:(Math.min(...zs)+Math.max(...zs))/2, score:Infinity};
  });
  // Independently search cardinal moves on the collision grid. Work from all valid threshold centres.
  const prev=new Int32Array(size).fill(-1), queue=new Int32Array(size);
  const origin=new Map();
  let tail=0;
  const entries=doors.map(d=>{
    const c=cellOf(bake,...d.out),li=layers.findIndex(l=>l.key===d.key),uid=n*li+c;
    const inCell=cellOf(bake,...d.in);
    const a=world(c), b=world(inCell);
    const open=layers[li].kind[c]===1 && api.passable(...a,...b,y(uid)) && api.passable(...b,...a,y(uid));
    const blocked=!closed.passable(...a,...b,y(uid));
    if (!open || !blocked) failures.push({entry:d.portal,open,blocked});
    if(open && (!startPortal||startPortal===d.portal)) { origin.set(uid,d.portal); prev[uid]=uid; queue[tail++]=uid; }
    return {portal:d.portal,room:d.room,open,blocked_when_shut:blocked,threshold_xz_m:pos(c).map(round)};
  });
  for(let head=0;head<tail;head++) {
    const uid=queue[head], l=layers[Math.floor(uid/n)], c=uid%n, h=l.h[c], r=l.room[c];
    if(r>=0 && !stairCells[uid]) {
      const t=targets[r];
      if(Math.abs(t.floor-h)<0.001 && l.level===t.level) {
        const [x,z]=pos(c), score=(t.x-x)**2+(t.z-z)**2;
        if(score<t.score) { t.uid=uid; t.score=score; }
      }
    }
    const i=c%width;
    for(let step=0;step<4;step++) {
      const q=step===0?c-width:step===1?c+width:step===2?c-1:c+1;
      if(q<0 || q>=n || (step===2 && i===0) || (step===3 && i===width-1))continue;
      const k=layerAt(bake,q,h);
      if(!k || k.kind[q]!==1 || Math.abs(k.h[q]-h)>STEP_M) continue;
      const v=ix.get(k)*n+q;
      if(prev[v]!==-1)continue;
      queue[tail++]=v; prev[v]=uid;
    }
  }

  let maxStep=0;
  const checked=new Set();
  const replay=(u,v)=>{
    const a=world(u%n), b=world(v%n), from=y(u), to=y(v);
    if (api.clamp(...b,from,0,...a)!==null || Math.abs((api.floorAt(...b,from)??Infinity)-to)>1e-5) return false;
    return true;
  };
  const camera=new THREE.PerspectiveCamera(70,390/780,0.1,3000);
  const terrain={walkHeight:()=>frame.y,surfaceHeight:()=>frame.y,isWater:()=>false};
  // The shell has already been replaced by this entry's own walls, as in the page.
  const walker=createWalker({camera,terrain});
  walker.setSubsurface(api);
  const dt=1/60;
  const sampleSteps=Math.ceil(cell/(WALK.speed*dt));
  let updates=0;
  function roundTrip(path,room) {
    const [local_e,local_n]=world(path[0]%n);
    walker.teleport({local_e,local_n,platformY:y(path[0])});
    // No teleports after spawning at the door. Return over exactly the same cells.
    for (let k=1;k<2*path.length-1;k++) {
      const node=path[k<path.length?k:2*path.length-2-k];
      const [e,north]=world(node%n),s=walker.state;
      for(let remaining=sampleSteps;remaining>0;remaining--) {
        const dx=e-s.e,dn=north-s.n;
        const forward=Math.min(1,Math.hypot(dx,dn)/(remaining*dt*WALK.speed));
        const yaw=-Math.atan2(dx,dn);
        walker.update(dt,{forward,strafe:0,sprint:false,rise:0,flying:false,pitchDelta:0,
          yawDelta:yaw-s.yaw,clearLook(){}});
        updates++;
      }
      if(Math.hypot(e-s.e,north-s.n,s.groundY-y(node))>1e-4 || !Number.isFinite(camera.position.y)) {
        failures.push({room,error:'walker missed waypoint',leg:k<path.length?'in':'out',at:k,grid_cell:node%n,
          target:[e,north,y(node)].map(round),actual:[s.e,s.n,s.groundY].map(round)});
        return false;
      }
    }
    return true;
  }
  const routes=plan.rooms.map(({id,kind},i)=>{
    const t=targets[i];
    if(t.uid===undefined) { failures.push({room:id,error:'no reachable finished floor'}); return {room:id,kind,reachable:false}; }
    const walk=[];
    let j=t.uid;
    while(prev[j]!==j) {walk.push(j);j=prev[j];}
    walk.push(j);
    walk.reverse();
    const start=origin.get(walk[0]), component=graph.seen.get(id);
    if(!graph.groups[component].entrances.includes(start)) failures.push({room:id,start,error:'outside passage graph'});
    let max=0, valid=true;
    const turns=[],sequence=[];
    for(let k=0;k<walk.length;k++) {
      const v=walk[k],c=v%n,li=Math.floor(v/n);
      const at=layers[li].room[c];
      if(at>=0 && !stairCells[v] && sequence.at(-1)!==bake.rooms[at])sequence.push(bake.rooms[at]);
      if(k===0 || k+1===walk.length || v-walk[k-1]!==walk[k+1]-v) turns.push(c);
      if(k===0)continue;
      const u=walk[k-1];
      max=Math.max(max,Math.abs(y(v)-y(u)));
      // Paths are branches of one forest. Replay common prefixes once in each direction.
      if(checked.has(v))continue;
      if(!replay(u,v)||!replay(v,u)) {
        failures.push({room:id,start,error:'blocked grid edge',from:[...pos(u%n),y(u)].map(round),to:[...pos(c),y(v)].map(round)});
        valid=false;
      } else checked.add(v);
    }
    valid=roundTrip(walk,id)&&valid;
    maxStep=Math.max(max,maxStep);
    return {room:id,kind,level:t.level,floor_m:round(t.floor),entry:start,reachable:valid,
      target_xz_m:pos(t.uid%n).map(round), grid_moves:walk.length-1, length_m:round((walk.length-1)*cell),
      highest_step_m:round(max),via:sequence,turn_cells:turns};
  });
  const stairs=flights.map(f=>{
    // A flight has risers - 1 treads. The last rise reaches the upper landing,
    // which can be just beyond the flight polygon. Check a continuous trip
    // across both threshold rows and every tread, starting nearest the centre.
    const low=layers.findIndex(l=>l.key===f.from);
    const {alongX,dir,risers,rise}=f.profile;
    const lines=new Map(), stride=dir*(alongX?1:width);
    for (const c of f.cells) {
      const k=alongX?Math.floor(c/width):c%width;
      if(!lines.has(k))lines.set(k,[]);
      lines.get(k).push(c);
    }
    const centre=(Math.max(...lines.keys())+Math.min(...lines.keys()))/2;
    for(const k of [...lines.keys()].sort((a,b)=>Math.abs(a-centre)-Math.abs(b-centre))) {
      const cells=lines.get(k).sort((a,b)=>(a-b)*dir);
      const bottom=cells[0]-stride,top=cells.at(-1)+stride;
      if(prev[low*n+bottom]===-1 || Math.abs(layers[low].h[bottom]-f.y0)>1e-4)continue;
      const path=[low*n+bottom];
      let last=0;
      for(const c of [...cells,top]) {
        const u=path.at(-1),l=layerAt(bake,c,y(u)-frame.y);
        if(!l || l.kind[c]!==1)break;
        const v=ix.get(l)*n+c,step=Math.round((l.h[c]-f.y0)/rise);
        if(step<last||step>last+1||prev[v]===-1||!replay(u,v)||!replay(v,u))break;
        last=step;path.push(v);
      }
      if(path.length!==cells.length+2 || last!==risers || Math.abs(y(path.at(-1))-frame.y-f.y1)>1e-4)continue;
      const ok=roundTrip(path,'stair '+f.id);
      return {id:f.id,from:f.below,to:f.above,risers,treads:risers-1,landing_cells:[bottom,top],walked_both_ways:ok};
    }
    failures.push({flight:f.id,error:'no continuous straight crossing between landings'});
    return {id:f.id,from:f.below,to:f.above,risers,treads:risers-1,walked_both_ways:false};
  });
  const report={building:id,forced_entry:startPortal,plan_sha256:createHash('sha256').update(JSON.stringify(plan)).digest('hex'),
    grid:{x0_m:round(bake.x0),z0_m:round(bake.z0),columns:width,rows:height,cell_m:cell,walkable_from_entries:tail},
    walker_updates:updates,rooms:routes.length,successful_routes:routes.filter(r=>r.reachable).length,
    distinct_route_edges_checked_both_ways:checked.size,largest_step_m:round(maxStep),
    components:graph.groups,entries,stairs,routes,failures};
  console.error(id,report.successful_routes+'/'+report.rooms,'rooms',stairs.length,'flights',entries.length,'thresholds',failures.length,'failures',JSON.stringify(failures.slice(0,3)));
  return report;
}

const buildings=[];
const prior=extra?read(extra):null;
for(const row of sites) {
  if(selected.size&&!selected.has(row.id))continue;
  if(!extra){buildings.push(audit(row));continue;}
  const b=prior.buildings.find(r=>r.building===row.id);
  if(!b)continue;
  for(const e of b.entries)buildings.push(audit(row,e.portal));
}
const sum=f=>buildings.reduce((s,b)=>s+f(b),0);
const result={
  additional_runs:extra?'Each forced_entry runs the full building again. Totals count individual runs and can include the same building more than once.':undefined,
  year:1871,model_placement:drawn?'drawn':'procedural',
  method:'Furnished collision grid. Search by 4-neighbour steps from exterior threshold cells. Replay each selected route in both directions with entryWalk.clamp and floorAt, all entry doors open. Run createWalker at 60 Hz from each starting threshold to each room and back, plus landing-to-landing crossings on each flight. Check each threshold separately both open and shut.',
  scope:'Node simulation with a real walker, camera, and interior collision provider. Excludes approach from the pavement, moving people, input, camera comfort, frame rate and rendering.',
  paths:'turn_cells lists row-major cell indexes, including endpoints. Traverse each cardinal segment in single-cell increments. Cell centre (x,z) is (x0,z0) + cell * (index % columns + 0.5, floor(index / columns) + 0.5). Use entry for the starting floor.',
  totals:{buildings:buildings.length,components:sum(b=>b.components.length),street_doors:sum(b=>b.entries.length),rooms:sum(b=>b.rooms),
    walker_updates:sum(b=>b.walker_updates),routes:sum(b=>b.successful_routes),flights:sum(b=>b.stairs.length),risers:sum(b=>b.stairs.reduce((s,f)=>s+f.risers,0)),
    distinct_route_edges_checked_both_ways:sum(b=>b.distinct_route_edges_checked_both_ways),failures:sum(b=>b.failures.length)},
  buildings};
console.error(result.totals);
console.log(JSON.stringify(result,null,2));
if (result.totals.failures || !buildings.length)process.exitCode=1;
