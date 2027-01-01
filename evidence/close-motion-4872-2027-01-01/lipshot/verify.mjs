import fs from 'node:fs';
import assert from 'node:assert/strict';
const src=JSON.parse(fs.readFileSync('../lipfix/speech.json'));
const {frames}=JSON.parse(fs.readFileSync('metadata.json'));
const changed=[], byteDiff=[], semanticDiff=[];
assert.equal(frames.length,92);
for (const {frame,before,after} of src.samples){
 const [a,b]=['before','after'].map(side=>fs.readFileSync(side+'/'+frame+'.png'));
 const [x,y]=frames.filter(t=>t.frame===frame);
 assert(x.admitted&&x.articulated&&y.admitted&&y.articulated);
 assert(Math.abs(x.jaw-before[0])<1e-4&&Math.abs(y.jaw-after[0])<1e-4);
 assert.equal(a.readUInt32BE(16),864);assert.equal(a.readUInt32BE(20),520);
 assert.equal(b.readUInt32BE(16),864);assert.equal(b.readUInt32BE(20),520);
 if(!a.equals(b))byteDiff.push(frame);
 if(before[0]!==after[0])changed.push(frame);
 if(JSON.stringify(x.voiced)!==JSON.stringify(y.voiced))semanticDiff.push(frame);
}
console.log({changed,byteDiff,semanticDiff});
assert.deepEqual(changed,[251]);
assert.deepEqual(semanticDiff,[251]);
assert.deepEqual(byteDiff,[251]);
