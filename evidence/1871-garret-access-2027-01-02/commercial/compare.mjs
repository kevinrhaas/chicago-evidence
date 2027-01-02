#!/usr/bin/env node
// node compare.mjs <baseline/chicago/4d> <updated/chicago/4d> [output directory]
import { readFileSync, appendFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
const [before, after, output='.'] = process.argv.slice(2);
if (!before || !after) throw new Error('Supply both chicago/4d directories');
const combine = (a,b) => resolve(a,b);
const kits = ['commercial_6', 'commercial_5', 'commercial_4'];
const hash = code => createHash('sha256').update(code).digest('hex');
const eq = (a,b) => JSON.stringify(a) === JSON.stringify(b);
const missing = (a,b) => a.filter(x=>!b.includes(x));
mkdirSync(output,{recursive:true});
const save = (name,obj) => writeFileSync(combine(output,name),JSON.stringify(obj,null,2)+'\n');
const emit = (name,obj) => appendFileSync(combine(output,name),JSON.stringify(obj)+'\n');
const start=Date.now();
async function snapshot(dir) {
  const full = name => resolve(dir, name);
  const read = name => JSON.parse(readFileSync(full(name),'utf8'));
  const lib = name => pathToFileURL(full('interiors/lib/'+name)).href;
  const srcPath = full('interiors/lib/generate.mjs'), src = readFileSync(srcPath,'utf8');
  // Snapshot the exact source used in this run, even when another worker edits it.
  const text = src.replace(/from '(.+?\.mjs)'/g, (_,rel)=>"from '"+lib(rel)+"'");
  const {generatePlan} = await import('data:text/javascript;base64,'+Buffer.from(text).toString('base64'));
  const W = await import(lib('walk.mjs')), {formOf} = await import(lib('exterior.mjs'));
  const buildings = new Map(read('data/context/1871.json').buildings.filter(b=>kits.includes(b.kit)).map(b=>[b.id,b]));
  const templates = new Map(read('data/context/1871/kit.json').templates.map(t=>[t.id,t]));
  const library = read('interiors/library/rooms-1871.json');
  const records = new Map();
  function generate(id) {
    const b=buildings.get(id), t=templates.get(b.kit);
    return { ...generatePlan(b,t,library), form:formOf(t,b) };
  }
  function walk(plan,form) {
    const bake=W.bakeWalk(plan,{template:form}), rc=W.reach(bake);
    const reachedRooms=[...rc.rooms], reachedFlights=[...rc.flights];
    return {
      reachedRooms,reachedFlights,missingRooms:plan.rooms.map(r=>r.id).filter(id=>!rc.rooms.has(id)),
      missingFlights:plan.stairs.map(s=>s.id).filter(id=>!rc.flights.has(id)),doors:bake.doors.length,notes:bake.notes,
    };
  }
  const meta={dir,commit:execFileSync('git',['-C',dir,'rev-parse','HEAD'],{encoding:'utf8'}).trim(),hash:hash(src)};
  const stamp=()=>hash(readFileSync(srcPath));
  return {buildings,generate,walk,meta,stamp,src};
}

const A=await snapshot(before), B=await snapshot(after);
assert.deepEqual([...A.buildings.keys()].sort(),[...B.buildings.keys()].sort());
writeFileSync(combine(output,'before-source.txt'),A.src);
writeFileSync(combine(output,'after-source.txt'),B.src);
const report={before:A.meta,after:B.meta,kits:{},changed:[],failed:[],regressions:[],versions:[]};
let oldStamp=A.meta.hash,newStamp=B.meta.hash;
function checkVersion() {
  const a=A.stamp(), b=B.stamp();
  if(a!==oldStamp || b!==newStamp) {
    const v={at:new Date().toISOString(),a,b}; report.versions.push(v);
    oldStamp=a;newStamp=b; console.log('source changed on disk',v);
  }
}
console.log('baseline',A.meta,'updated',B.meta);
const tasks=[];
for (const kit of kits) {
  const stats=report.kits[kit]={total:0,failedBefore:0,failedAfter:0,changed:0,checked:0,fixed:0,unchanged:0,regressed:0};
  for (const [id,b] of B.buildings) {
    if(b.kit!==kit)continue;
    stats.total++;
    const a=A.generate(id), c=B.generate(id);
    if (!a.ok || !c.ok) {
      stats.failedBefore+=Number(!a.ok);stats.failedAfter+=Number(!c.ok);
      report.failed.push({id,kit,before:a.errors,after:c.errors});continue;
    }
    if(eq(a.plan,c.plan))continue;
    const fields=Object.keys({...a.plan,...c.plan}).filter(k=>!eq(a.plan[k],c.plan[k]));
    const changes=c.plan.stairs.flatMap((s,i)=>{
      const orig=a.plan.stairs[i];
      if(eq(s,orig))return [];
      return [{id:s.id,before:orig?.polygon,after:s.polygon}];
    });
    const item={id,kit,fields,changes};
    report.changed.push(item);tasks.push({item,a,c});stats.changed++;
  }
  checkVersion();
  console.log(kit,stats.total,'changed',stats.changed,'before/after failures',stats.failedBefore,stats.failedAfter,((Date.now()-start)/1e3).toFixed(1)+'s');
  save('summary.json',report);
}
writeFileSync(combine(output,'results.jsonl'),'');
let n=0;
for (const {item,a,c} of tasks) {
  const {id,kit}=item, stats=report.kits[kit];
  const old=A.walk(a.plan,a.form), fresh=B.walk(c.plan,c.form);
  const diff={lostRooms:missing(old.reachedRooms,fresh.reachedRooms),lostFlights:missing(old.reachedFlights,fresh.reachedFlights),
    gainedRooms:missing(fresh.reachedRooms,old.reachedRooms),gainedFlights:missing(fresh.reachedFlights,old.reachedFlights),
    newNotes:missing(fresh.notes,old.notes)};
  const lost=diff.lostRooms.length+diff.lostFlights.length+diff.newNotes.length;
  const gained=diff.gainedRooms.length+diff.gainedFlights.length;
  if(lost)report.regressions.push({id,kit,...diff});
  stats.checked++;stats[lost?'regressed':gained?'fixed':'unchanged']++;
  Object.assign(item,diff,{remainingRooms:fresh.missingRooms,remainingFlights:fresh.missingFlights});
  emit('results.jsonl',{id,kit,old,fresh,...diff});
  console.log(++n+'/'+tasks.length,id,'lost',lost,'gained',gained,'remaining rooms/flights',fresh.missingRooms.length,fresh.missingFlights.length,((Date.now()-start)/1e3).toFixed(1)+'s');
  checkVersion();
  if(n%10===0||lost)save('summary.json',report);
}
checkVersion();
save('summary.json',report);
console.log('complete',JSON.stringify(report.kits),'regressions',report.regressions.length,'source changes',report.versions.length);
