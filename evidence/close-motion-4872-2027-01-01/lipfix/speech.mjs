// SPDX-License-Identifier: GPL-3.0-or-later
// Run in chicago/4d on the PR. Place dev's human-visemes.js next to it as human-visemes-old.js.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {LIP_SETS,decodeTiming} from './renderers/web/js/human-lip-timings.js';
import * as old from './renderers/web/js/human-visemes-old.js';
import * as revised from './renderers/web/js/human-visemes.js';
const sampleSHA='1fea29afeb31bd5c3cedc8207f59ba5e844c0492284338f498a72f2ca3fd6889';
const samples=[];
for (const hz of [15,20,24,30,60,120,'uneven']) {
 const count={hz, sets:LIP_SETS.length, lines:0,closures:0,missedBefore:0,missedAfter:0,changed:0,frames:0};
 for(const set of LIP_SETS){
  const data=JSON.parse(fs.readFileSync('./data/lips/'+set+'.json'));
  for(const [sha,encoded] of Object.entries(data.lines)){
   const phones=decodeTiming(encoded,data.sounds,data.lang);
   const tracks=[old,revised].map(m=>m.timingTrack(phones));
   const [a,b]=[old,revised].map((m,i)=>m.createLipDriver({track:()=>tracks[i]}));
   const tr=tracks[0],clip={sha},latency=.04, cue={clip,latency,t:0};
   const opts={now:0,cue};
   let index=0,prevOld=0,prevNew=0,at=0,last=0;
   count.lines++;count.closures+=tr.closures.length;
   for(let i=0;at<=tr.duration+.12;i++){
    last=at;
    at=hz==='uneven'?at+[.017,.056,.033,.065,.050,.016,.035][i%7]:i/hz;
    opts.now=at;cue.t=at+latency;
    a.drive(null,opts);b.drive(null,opts);
    if(a.time!==b.time)throw Error('clock divergence');
    const from=a.pose[0],to=b.pose[0];
    if(from!==to){
      count.changed++;
      assert(tr.closures[index]>last-1e-9&&tr.closures[index]<=at+1e-9,'no extra closures');
      assert(from>.5&&prevOld>.5&&to===0&&b.pose[1]===1);
    }else if(!a.pose.every((x,k)=>x===b.pose[k]))throw Error('pose divergence');
    while(index<tr.closures.length&&tr.closures[index]<=at+1e-9){
     if(Math.min(prevOld,from)>.5) count.missedBefore++;
     if(Math.min(prevNew,to)>.5) count.missedAfter++;
     index++;
    }
    if(sha===sampleSHA&&hz===15&&i>=228&&i<=273){
     samples.push({frame:i,t:at,before:[...a.pose],after:[...b.pose]});
    }
    prevOld=from;prevNew=to;count.frames++;
   }
   assert.equal(index,tr.closures.length);
  }
 }
 console.log(JSON.stringify(count));
}
fs.writeFileSync('speech.json',JSON.stringify({set:'tales-1904',sha:sampleSHA,hz:15,phone:'M',start:16.68,end:16.71,keys:old.POSE_KEYS,samples},null,1)+'\n');
