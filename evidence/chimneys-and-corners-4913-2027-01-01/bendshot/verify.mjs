import {readFileSync} from 'node:fs';
import {strict as assert} from 'node:assert';
const file = name=>readFileSync(new URL(name,import.meta.url));
const {hz,rows}=JSON.parse(file('frames.json'));
assert.equal(hz,20);
assert.equal(rows.length,61);
const offset=.03, r=18, wb=2.3, halfTrack=.67;
const expected=offset*1000*(Math.hypot(1,wb/r)+halfTrack/r-1);
let control=0, changed=0, maxAfter=0;
for(let i=0;i<rows.length;i++){
  const {frame,before,after}=rows[i];
  assert.equal(i,frame);
  assert.ok(Math.abs(before-(i<21?0:expected))<1e-7);
  assert.ok(after<1e-7);
  maxAfter=Math.max(after,maxAfter);
  const a=file('before/'+i+'.png'),b=file('after/'+i+'.png');
  for(const image of [a,b]){
    assert.equal(image.readUInt32BE(16),864);
    assert.equal(image.readUInt32BE(20),520);
  }
  assert.equal(a.equals(b),i<21);
  if(i<21)control++;
  else changed++;
}
console.log({hz,control,changed,roadArcErrorMm:expected,maxAfterMm:maxAfter});
