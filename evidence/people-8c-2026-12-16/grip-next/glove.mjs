// SPDX-License-Identifier: GPL-3.0-or-later
// Experimental correction of the opaque glove shell on the mounted coachman.
// Work only on a private geometry copy. Keep finger bones and weights in place.
export function fitGlove(m,THREE) {
 if(m.material.name!=='accessory__white_cotton_gloves'||m.material.transparent) return;
 const {Vector3:V,Matrix4:M}=THREE;
 const g=m.geometry.clone(),si=g.attributes.skinIndex,sw=g.attributes.skinWeight,source=g.attributes.position,sk=m.skeleton;
 const attr=new THREE.Float32BufferAttribute(new Float32Array(source.count*3),3);
 const v=new V();let moved=0,maxShift=0;
 const frames=Object.fromEntries(['l','r'].map(s=>{
   const matrix=new M().multiplyMatrices(sk.boneInverses[sk.bones.findIndex(b=>b.name==='hand_'+s)],m.bindMatrix);
   return [s,{matrix,inverse:matrix.clone().invert()}];
 }));
 for(let i=0;i<si.count;i++){
  v.fromBufferAttribute(source,i);
  let max=-1,name;
  for(let j=0;j<4;j++)if(sw.getComponent(i,j)>max){max=sw.getComponent(i,j);name=sk.bones[si.getComponent(i,j)].name;}
  const [digit,,s]=name.split('_');
  if(['middle','ring','pinky'].includes(digit)){
   const {matrix,inverse}=frames[s];
   const w=s==='l'?1:-1; v.applyMatrix4(matrix);
   const x=v.x*w;
   // Draw adjacent glove surfaces inwards only at the two crowded webs.
   const edges={middle:[-.0072,1],ring:[-.026,-.0088],pinky:[-1,-.0285]};
   const [lo,hi]=edges[digit];
   const squeeze=(b)=>Math.max(0,b+0.004)*.42;
   const relax=1-.2*Math.max(0,Math.min(1,(v.y-.122)/.012));
   v.x=w*(x+relax*(squeeze(lo-x)-squeeze(x-hi)));
   // Recess the palm side at the proximal interphalangeal crease.
   const hinge=sk.bones.find(b=>b.name===digit+'_02_'+s).position.y + sk.bones.find(b=>b.name===digit+'_01_'+s).position.y;
   v.z+=0.0004*Math.max(0,Math.min(1,(-v.z-.006)/.008))*Math.max(0,1-Math.abs(v.y-hinge)/.016);
   maxShift=Math.max(maxShift,Math.abs(v.x-w*x)*1000);
   if(Math.abs(v.x-w*x)>1e-7)moved++;
   v.applyMatrix4(inverse);
  }
  attr.setXYZ(i,v.x,v.y,v.z);
 }
 // Smooth only the two crowded webs, tapering over 8 mm.
 const pts=[],sourcePts=[],dir=new V(1,0,0).transformDirection(frames.l.inverse);
 for(let i=0;i<source.count;i++){pts.push(new V().fromBufferAttribute(attr,i));sourcePts.push(new V().fromBufferAttribute(source,i));}
 // Work on welded positions across split normals and UV seams. Use the
 // same 50 µm bind-space tolerance as coverGlovedHandsSteps.
 const first=new Map();
 const ids=sourcePts.map((p,i)=>{
  const key=p.clone().applyMatrix4(m.bindMatrix).toArray().map(v=>Math.round(v/.00005)).join(',');
  if(!first.has(key))first.set(key,i);
  return first.get(key);
 });
 const vi=k=>ids[g.index.getX(k)];
 const adjacent=pts.map(()=>new Set());
 for(let k=0;k<g.index.count;k+=3)for(let j=0;j<3;j++)for(let h=0;h<3;h++)if(j!==h)adjacent[vi(k+j)].add(vi(k+h));
 const weights=sourcePts.map((p,i)=>{
   const h=p.clone().applyMatrix4(frames.l.matrix);
   const right=h.y<0;
   if(right)h.copy(p).applyMatrix4(frames.r.matrix);
   if(right?h.x<0:h.x>0)return 0;
   const x=Math.abs(h.x),d=Math.min(Math.hypot(x-.008,h.y-.119),Math.hypot(x-.027,h.y-.107));
   return Math.max(0,Math.min(1,(.015-d)/.008));
 });
 for(let k=0;k<3;k++){
  const changes=pts.map((p,i)=>{
   if(!weights[i] || !adjacent[i].size)return p;
   const avg=new V();
   for(const j of adjacent[i])avg.add(pts[j]);
   return p.clone().lerp(avg.divideScalar(adjacent[i].size),weights[i]*.5);
  });
  changes.forEach((p,i)=>pts[i]=p);
 }
 // Prevent the connecting faces from folding over while easing the web.
 // Project toward a positive area floor along the original face normal.
 const polys=[];
 for(let t=0;t<g.index.count;t+=3){
  const ids=[0,1,2].map(k=>vi(t+k));
  const [a,b,c]=ids.map(i=>sourcePts[i]);
  const normal=b.clone().sub(a).cross(c.clone().sub(a));
  if(normal.length()<1e-12)continue;
  polys.push({p:ids.map(i=>pts[i]),min:normal.length()*.25,normal:normal.normalize()});
 }
 const edge=new V(),other=new V();
 const gradients=[new V(),new V(),new V()];
 for(let i=0;i<48;i++){
  let worst=0;
  for(const {p,min,normal} of polys){
   const area=edge.subVectors(p[1],p[0]).cross(other.subVectors(p[2],p[0])).dot(normal);
   if(area>=min)continue;
   worst=Math.max(worst,1-area/min);
   let norm=0;
   for(let j=0;j<3;j++){
    const grad=gradients[j].subVectors(p[(j+1)%3],p[(j+2)%3]).cross(normal);
    grad.addScaledVector(dir,-.99*grad.dot(dir));
    norm+=grad.lengthSq();
   }
   for(let j=0;j<3;j++)p[j].addScaledVector(gradients[j],Math.min(.1,(min-area)/Math.max(1e-15,norm)));
  }
  if(worst<1e-6)break;
 }
 for(const i of ids.keys()){const p=pts[ids[i]];attr.setXYZ(i,p.x,p.y,p.z);}
 const normal=(attr,t)=>{
   const [a,b,c]=[0,1,2].map(j=>new V().fromBufferAttribute(attr,g.index.getX(t+j)));
   return c.sub(b).cross(a.sub(b));
 };
 let flips=0,minCos=1,changed=0,minArea=Infinity;
 for(let i=0;i<g.index.count;i+=3){
    const before=normal(source,i),after=normal(attr,i);
    if(before.distanceTo(after)<1e-10 || before.length()<1e-12)continue;
    const dot=before.dot(after)/(before.length()*after.length());
    changed++;if(dot<=0)flips++;
    minCos=Math.min(minCos,dot);
    minArea=Math.min(minArea,after.length()/before.length());
 }
 if(flips||!Number.isFinite(minCos)||minArea<0.2)throw Error('Unstable glove fit');
 const savedNormals=g.attributes.normal;
 g.setAttribute('position',attr);
 g.deleteAttribute('normal');g.computeVertexNormals();
 // Leave authored normals outside the adjusted region intact.
 const changedVertices=new Set();
 for(let i=0;i<g.index.count;i+=3){
   const ids=[0,1,2].map(k=>g.index.getX(i+k));
   if(ids.some(id=>pts[id].distanceToSquared(sourcePts[id])>1e-12))ids.forEach(id=>changedVertices.add(id));
 }
 if(savedNormals)for(let i=0;i<pts.length;i++)if(!changedVertices.has(i)){
   v.fromBufferAttribute(savedNormals,i);
   g.attributes.normal.setXYZ(i,v.x,v.y,v.z);
 }
 m.geometry=g;
 return {name:m.name,moved,maxShift,displacement:Math.max(...pts.map((p,i)=>p.distanceTo(sourcePts[i]))),flips,minCos,changed,minArea};
}
