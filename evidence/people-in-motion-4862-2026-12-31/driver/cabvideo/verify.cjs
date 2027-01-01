// SPDX-License-Identifier: GPL-3.0-or-later
const fs=require('node:fs'),assert=require('node:assert/strict');
process.chdir(__dirname);
for(const [tag,peak] of [['before','0.4420'],['after','0.0373']]){
 const t=JSON.parse(fs.readFileSync(tag+'.json'));
 assert.equal(t.length,241);
 const d=t.map(x=>x.step);
 const check=Math.max(...t.map((x,i)=>Math.abs(Math.abs(x.roll-(t[i-1]?.roll??x.roll))-x.step)));
 assert.equal(Math.max(...d).toFixed(4),peak);
 assert.ok(check<1e-7);
 assert.ok(t.every(p=>p.err<1e-8));
 t.forEach((_,i)=>assert.ok(fs.statSync(tag+'/'+i+'.jpg').size>1000));
 console.log(tag, {steps:t.length-1,peak:Math.max(...d),frame:d.indexOf(Math.max(...d)),peakAtStart:Math.max(...d.slice(31,61)),peakAtStop:Math.max(...d.slice(151,181)),maxShoulderError_m:Math.max(...t.map(p=>p.err)),maxRollChangeError_deg:check});
}
