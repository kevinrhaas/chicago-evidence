// SPDX-License-Identifier: GPL-3.0-or-later
// T-4874. From hairshot/, node capture.mjs. The sibling capture/kit.mjs
// serves base/ at the baseline and hairfix/ at the PR via Playwright.
import {open} from '../capture/kit.mjs';
import fs from 'node:fs';
const {page,browser}=await open();
try{
const meta=await page.evaluate(async()=>{
 const {dressHair}=await import('/renderers/web/js/human-hair.js');
 const candidate=await import('/local/hairfix/renderers/web/js/human-hair-dynamics.js');
 const {actor}=await load('bardwell_otis_1835',1); dress(actor);scene.add(actor);
 const h=dressHair(actor,{person:'rc_bardwell_otis',year:1835,lod:1});
 actor.updateMatrixWorld(true);const D=h.mesh.geometry.attributes;
 const pos=j=>h.mesh.getVertexPosition(j,new T.Vector3()).applyMatrix4(h.mesh.matrixWorld);
 const {uniform,phase,tied}=h.runtime;
 const root=new T.Group();
 const free=new T.Box3(),bbox=new T.Box3();let n=0;
 for(let i=0;i<D.chiCard.count;i++){
   bbox.expandByPoint(pos(i));
   if(D.chiHairFree.getX(i)>0&&D.chiCard.getY(i)===1){free.expandByPoint(pos(i));n++;}
 }
 // Keep the head fixed onscreen, drive only its hair with the walker's translation.
 r.shadowMap.enabled=false;
 scene.background=new T.Color(0xd7e1e0);
 cam.zoom=1.5;cam.updateProjectionMatrix();
 const target=new T.Vector3(0,1.543,-.041),offset=new T.Vector3(-.19,0,0);
 cam.position.copy(target).add(offset);cam.lookAt(target);cam.updateMatrixWorld(true);
 // Pick a free, backward-facing tip near the silhouette at the nape.
 let j=-1,best=Infinity;
 for(let i=0;i<D.chiCard.count;i++) {
   if(D.chiCard.getY(i)!==1||D.chiHairFree.getX(i)!==1||D.normal.getZ(i)>=0)continue;
   const projected=pos(i).project(cam);
   const score=Math.hypot(projected.x+.22,projected.y+.35);
   if(score<best){best=score;j=i}
 }
 const normal = new T.Vector3().fromBufferAttribute(D.normal,j).normalize();
 const dy=[h.runtime.constructor,candidate.HairDynamics].map(k=>new k({uniform,phase,tied}));
 window.tick=i=>{
    root.position.z=Math.min(i/120,1)*1.2;
    let data=[];
    for(const dyn of dy){
      dyn.advance(1/120,{root},candidate.HAIR_QUALITY.full,0,0);
      if(i<120) continue;
      const v=uniform.value;
      const sway=new T.Vector3(v.x,0,v.y).multiplyScalar(D.chiCard.getY(j)**2*D.chiHairFree.getX(j));
      sway.addScaledVector(normal,-Math.min(0,normal.dot(sway)));
      const sample=snap(target,offset);
      data.push({tip_mm:+(sway.z*1000).toFixed(6),...sample});
    }
    return data;
 };
 return {asset:'bardwell_otis_1835',person:'rc_bardwell_otis',cut:h.style.cut,lod:1,freeTips:n,tipIndex:j,tipAtRest:pos(j),tipNDC:pos(j).project(cam),tied,units:'Time from stop (ms), longitudinal free tip offset before skinning (mm). Original textured WebGL model, full quality, head held still, simulated approach at 1.2 m/s. No wind.'};
});
console.log(meta);
const samples=JSON.parse(fs.readFileSync('../hairfix/results.json')).rows.find(row=>row.hz===120);
const sides=['before','after'];
for(const side of sides)fs.mkdirSync(side,{recursive:true});
const rows=[];
await page.evaluate(()=>{for(let i=0;i<120;i++)tick(i)});
for(let frame=0;frame<=42;frame++){
 const result=await page.evaluate(i=>tick(i),120+frame);
 const ms=+(frame*1000/120).toFixed(4);
 const row={frame,ms};
 for(let i=0;i<2;i++){
   const {pic,...stats}=result[i],side=sides[i];
   // The texture-derived scalp mask changes the precise free vertex selected.
   // Negative Z offsets match exactly. A positive rebound is projected onto
   // that vertex's local surface, and can differ by a few micrometres.
   const expected=samples[side].find(a=>a.ms===ms).tip_mm;
   if(Math.abs(expected-stats.tip_mm)>(expected<=0?0:.01))throw Error('Motion mismatch');
   fs.writeFileSync(side+'/'+frame+'.png',Buffer.from(pic,'base64'));
   row[side]=stats;
 }
 rows.push(row);
 fs.writeFileSync('frames.json',JSON.stringify({...meta,rows},null,2));
 console.log(frame,row.before.tip_mm,row.after.tip_mm);
}
} finally{await browser.close()}
