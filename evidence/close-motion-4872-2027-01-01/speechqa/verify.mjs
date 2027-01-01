// SPDX-License-Identifier: GPL-3.0-or-later
// Run with sibling directories base/ (unchanged) and integrate/ (proposed) at chicago/4d.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import * as prior from '../base/renderers/web/js/human-visemes.js';
import * as adjusted from '../integrate/renderers/web/js/human-visemes.js';
import {LIP_SETS, decodeTiming} from '../integrate/renderers/web/js/human-lip-timings.js';
let seed=4873;
const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32);
const counts={tracks:0,frames:0,seeks:0,pauses:0,stalls:0,silent:0,changes:0,changesAfterQuiet:0,fallbacks:0};
for(const set of LIP_SETS){
 const lines=JSON.parse(fs.readFileSync(new URL('../integrate/data/lips/'+set+'.json',import.meta.url)));
 for(const [id, encoded] of Object.entries(lines.lines)){
   const timing=decodeTiming(encoded,lines.sounds,lines.lang);
   const tr=prior.timingTrack(timing),newTr=adjusted.timingTrack(timing);
   assert(!tr.error);
   const drivers=[prior.createLipDriver({track:c=>c.id===id?tr:null}),adjusted.createLipDriver({track:c=>c.id===id?newTr:null})];
   counts.tracks++;
   const [a,b]=drivers;
   let clip={id},now=99,latency=random()*.09,t=0,prevJA=0,prevJB=0,prevT=NaN,quiet=0;
   for(let i=0;i<400;i++){
     const seek=i%67===66, stall=i%49===48, pause=i%43===42, reset=i%111===110, fallback=i%97===96;
     const dt=pause?0:stall?.1+random()*.11:.008+random()*.061;
     if(reset)clip={id};
     if(seek){ t=t<.4?1.1:t-.4; counts.seeks++ } else if(!pause) t+=dt;
     if(t>=tr.duration+.15)t=0;
     if(pause)counts.pauses++;
     if(stall)counts.stalls++;
     if(fallback)counts.fallbacks++;
     const level=i%95<20?0:.15;
     now+=dt;
     const reading=Math.floor((t+latency)*50)/50;
     const arg={now,cue:{clip:fallback?{}:clip,t:reading,latency},voice:{level}};
     for(const driver of drivers)driver.drive(null,arg);
     assert.equal(a.mode,b.mode);assert.equal(a.time,b.time);
     const at=a.time===null?NaN:a.time-latency;
     quiet=(reset||fallback||i===0||i%97===0||level>0)?0:quiet+dt;
     if(quiet>.5){counts.silent++;assert.equal(b.pose[0],0)}
     if(a.pose.some((v,j)=>v!==b.pose[j])){
       assert(!reset&&!fallback&&!seek&&!stall || at===prevT);
       if(at!==prevT){
         counts.changes++;
         if(quiet>.35)counts.changesAfterQuiet++;
         assert(prevJA>.5&&prevJB>.5);
         assert(at>prevT&&at-prevT<=.07);
         assert(tr.closures.some(c=>prevT<c&&c<at));
         assert(a.pose[0]>.5);
       }
       assert.equal(b.pose[0],0);assert.equal(b.pose[1],1);
     }
     counts.frames++;
     prevJA=a.pose[0];prevJB=b.pose[0];prevT=at;
   }
 }
}
console.log(JSON.stringify(counts));
