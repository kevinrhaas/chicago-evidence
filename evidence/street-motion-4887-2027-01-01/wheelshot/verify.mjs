import {readFileSync} from 'node:fs';
import {strict as assert} from 'node:assert';
const file = name=>readFileSync(new URL(name,import.meta.url));
const {hz,rows}=JSON.parse(file('frames.json'));
assert.equal(hz,60);
assert.equal(rows.length,91);
const toRad=Math.PI/180;
let maxSlip=0;
for(let i=0;i<=90;i++){
 const {frame,before,after,steer}=rows[i];
 assert.equal(frame,i);
 assert.equal(before,0);
 assert.ok(Math.abs(steer-(-15+i/3))<1e-9);
 const slip=Math.abs((steer+15)*.67-after*.528)*toRad;
 assert.ok(slip<1e-10);
 maxSlip=Math.max(slip,maxSlip);
 const a=file('before/'+i+'.png'),b=file('after/'+i+'.png');
 for(const pic of [a,b]){
   assert.equal(pic.readUInt32BE(16),864);
   assert.equal(pic.readUInt32BE(20),520);
 }
 assert.equal(a.equals(b),i===45,'Match only when the steering passes centre');
}
console.log({hz,pairs:rows.length,fullReversalDegrees:rows.at(-1).after,beforeSlipM:30*.67*toRad,maxAfterSlipM:maxSlip});
