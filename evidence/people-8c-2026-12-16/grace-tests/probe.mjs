// Run with Node 22 from chicago/4d. Wrap the existing riding fixture in memory.
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const url=pathToFileURL('tools/test_riding.mjs');
let s=fs.readFileSync(url,'utf8').replace(/^#!.*\n/,'').replaceAll("import.meta.url",JSON.stringify(url.href))
  .replace(/import\('([.][^']+)'\)/g, (_, path)=>'import('+JSON.stringify(new URL(path,url).href)+')');
s=s.replace('  const skinned = []; body.traverse',`
  const digits = Object.entries(pose.bones).filter(([n])=>/^(index|middle|ring|thumb|pinky)_/.test(n)).map(([n,b])=>[n,b,b.quaternion.clone()]);
  const samples=[];
  const skinned = []; body.traverse`);
s=s.replace('      tack.update(t.rootFrame(root, pose));', `
      tack.update(t.rootFrame(root, pose));
      const P = n=>pose.bones[n].getWorldPosition(new THREE.Vector3());
      const pelvisGap = P('pelvis').distanceTo(w.seat)*1000;
      for(const arm of ['r','l']) {
        const fingers=digits.filter(([n])=>n.endsWith('_'+arm));
        const changed=fingers.filter(([,b,q])=>!q.equals(b.quaternion)).length;
        const p1 = P('middle_01_'+arm), p2=P('middle_02_'+arm), p3=P('middle_03_'+arm);
        const bend=p1.clone().sub(P('hand_'+arm)).angleTo(p3.sub(p2))*180/Math.PI;
        samples.push({arm,pace,k,count:fingers.length,changed,bend,pelvisGap});
      }
  `);
s=s.replace('  report.push(`\${yt} \${asset}: feet within', '  console.error(JSON.stringify({yt,asset,samples}));\n  report.push(`\${yt} \${asset}: feet within');
await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));
