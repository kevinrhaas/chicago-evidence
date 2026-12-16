// SPDX-License-Identifier: GPL-3.0-or-later
const hands=[], surfaces=[];
export function sample({THREE,geometry,pose,rest,root,tack,skinned,asset,yt,k,pace,w,quick}){
  const {Vector3:V,Triangle} = THREE;
  const {handTriangles,handCrossings} = geometry;
  const world = b => b.getWorldPosition(new V());
  const reins=tack.parts.free.children.filter(c=>c.name==='tack:rein');
  root.updateMatrixWorld(true);
  for(const [idx,s] of ['l','r'].entries()){
    const bone = n=>pose.bones[n+'_'+s];
    const P = n => world(bone(n));
    const flexion=P('middle_01').sub(P('hand')).angleTo(P('middle_03').sub(P('middle_02')))*180/Math.PI;
    const changed=Object.entries(rest).filter(([n,q])=>/^(thumb|index|middle|ring|pinky)_/.test(n)&&n.endsWith('_'+s)&&!q.equals(pose.bones[n].quaternion)).length;
    hands.push({asset,yt,s,k,pace,changed,flexion,pelvisMm:world(pose.bones.pelvis).distanceTo(w.seat)*1000});
    if(k!==0 && !process.env.DENSE)continue;
    const mesh=reins[idx],pos=mesh.geometry.attributes.position,ix=mesh.geometry.index;
    const pts=Array.from({length:pos.count},(_,i)=>new V().fromBufferAttribute(pos,i).applyMatrix4(mesh.matrixWorld));
    const tris=[];for(let i=0;i<ix.count;i+=3)tris.push([0,1,2].map(j=>pts[ix.getX(i+j)]));
    const center = pts.slice(-4).reduce((a,p)=>a.add(p),new V()).multiplyScalar(0.25);
    for(const skin of skinned.filter(m=>m.material.name==='skin'||/glove/.test(m.material.name))){
      const part=re=>handTriangles(skin,n=>n.endsWith('_'+s)&&re.test(n));
      const hand=part(/^(hand|index|middle|ring|pinky|thumb)_/), palm=part(/^hand_/);
      if(!hand.length)continue;
      const name=skin.material.name;
      const rec={asset,yt,s,k,pace,name};
      const cross=(a,b)=>handCrossings(a,b);
      rec.rein=cross(hand,tris);

      const fingers=['thumb','index','middle','ring','pinky'].map(f=>part(new RegExp('^'+f+'_')));
      rec.tips=cross(part(/^(index|middle|ring|pinky)_03_/),palm);
      rec.thumb=cross(fingers[0],palm);
      rec.pairs=fingers.slice(1).map((f,j)=>cross(f,fingers[j]));rec.neighbours=rec.pairs.reduce((a,b)=>a+b);
      const v=new V();
      const gap=(group)=>Math.min(...group.map(t=>new Triangle(...t).closestPointToPoint(center,v).distanceTo(center)))*1000-5.5;
      // Approximate closest palm clearance from nine points on the last
      // rein segment, less the rendered 5.5 mm radius. Report intersections separately.
      const prev=pts.slice(-8,-4).reduce((a,p)=>a.add(p),new V()).multiplyScalar(0.25);
      const end=center.clone();
      let best=Infinity;
      for(let i=0;i<=8;i++){
        center.lerpVectors(prev,end,i/8);
        best=Math.min(best,gap(palm));
      }
      rec.clearance=best;
      if(rec.rein)rec.contact=[palm,...fingers].map(f=>cross(f,tris));
      surfaces.push(rec);
      if(process.env.DETAIL)console.error(JSON.stringify(rec));
    }
  }
}
export function finish(before) {
  if(!hands.length || !surfaces.length) throw Error('No rider samples');
  const max=(a,key)=>Math.max(...a.map(h=>h[key]));
  const min=(a,key)=>Math.min(...a.map(h=>h[key]));
  const count=key=>surfaces.filter(h=>h[key]).length;
  const clearance=surfaces.map(s=>s.clearance).sort((a,b)=>a-b);
  const report={
    before, assets:new Set(hands.map(h=>h.asset)).size,
    handCount:hands.length, unchanged:hands.filter(h=>!h.changed).length,
    middleFlexionDegrees:[min(hands,'flexion'),max(hands,'flexion')],
    pelvisTargetMaxMm:max(hands,'pelvisMm'),
    surfaceSamples:surfaces.length,
    reinCrossings:count('rein'), tipPalm:count('tips'), thumbPalm:count('thumb'),
    adjacentSkin:surfaces.filter(s=>s.neighbours && s.name==='skin').length,
    adjacentGlove:surfaces.filter(s=>s.neighbours && s.name!=='skin').length,
    minPalmClearanceMm:clearance[0],
    p95PalmClearanceMm:clearance[Math.ceil(0.95*clearance.length)-1],
    maxPalmClearanceMm:clearance.at(-1)
  };
  console.log(JSON.stringify(report));
  // Focused regression. Keep existing adjacent glove overlaps visible
  // in the report. This guard alone does not certify H21.
  if (report.unchanged || report.middleFlexionDegrees[0] < 80 || report.reinCrossings ||
      report.tipPalm || report.thumbPalm || report.p95PalmClearanceMm >= 10 ||
      report.pelvisTargetMaxMm > 0.1) {
    console.error('FAIL: rider needs finger closure and a clear rein through the hand.');
    process.exitCode=2;
  }
}
