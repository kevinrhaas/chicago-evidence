// Run from the same chicago/4d checkout used for the captures.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';
const { summarizeContacts } = await import(pathToFileURL(path.resolve('tools/human_walk_contacts.mjs')));
const root = fileURLToPath(new URL('./',import.meta.url)), qa=path.join(root,'QA');
const replays=fs.readFileSync(path.join(qa,'metal-events.csv'),'utf8').trim().split(/\r?\n/);
const headers=replays.shift().split(',');
const events=replays.map(row=>Object.fromEntries(row.split(',').map((v,i)=>[headers[i],v])));
const signatures=new Map();
for(const e of events){
 const key=[e.asset,e.hz,e.foot,e.start_frame,e.end_frame].join('/');
 assert(!signatures.has(key));
 signatures.set(key,Number(e.metal_mm));
}
let count=0,total=0;
const csv=['asset,hz,foot,phase,intervals,measured,p95_mm_per_interval,max_mm_per_interval'];
const mm=x=>x===null?'':(x*1000).toFixed(6);
const dirs=fs.readFileSync(path.join(qa,'replays.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(row=>row.split(',').at(-1));
for(const name of dirs){
 const file=path.join(root,name,'measurement.json');
 if(!fs.existsSync(path.join(root,name,'complete.txt'))) continue;
 const {asset,hz}=JSON.parse(fs.readFileSync(path.join(root,name,'summary.json')));
 const data=JSON.parse(fs.readFileSync(file));
 const frames=data.trace.frames.filter(row=>row.t>=1-1e-7&&row.t<=4+1e-7);
 assert.equal(frames.length,3*hz+1);
 const actual=summarizeContacts(frames);
 count++;
 for(const event of actual.review){
   total++;
   const key=[asset,hz,event.side,Math.round(hz*event.start_s),Math.round(hz*event.end_s)].join('/');
   assert(signatures.has(key),'Missing '+key);
   assert(Math.abs(signatures.get(key)-event.total_m*1000)<1e-6,'Distance mismatch '+key);
   signatures.delete(key);
 }
 for(const [side,summary] of Object.entries(actual.summary)){
  for(const [phase,g] of Object.entries(summary)){
   csv.push([asset,hz,side,phase,g.intervals,g.measured,mm(g.p95_step_m),mm(g.max_step_m)].join(','));
  }
 }
}
assert.equal(signatures.size,0);
fs.writeFileSync(path.join(qa,'metal-phase-summary.csv'),csv.join('\n')+'\n');
console.log('Cross-check passed against the instrumented fixture for',count,'walks and',total,'events');
