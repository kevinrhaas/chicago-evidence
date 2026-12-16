// SPDX-License-Identifier: GPL-3.0-or-later
// Count strict crossings of non-neighbour triangles without a shared corner.
// Sort broad phase by the widest axis for efficiency. Ignore edge/vertex grazes.
export function selfPairs(all,THREE){
 const {Vector3:V,Ray,Box3}=THREE;
 const box=new Box3(), ray=new Ray(), hit=new V();
 for(const tri of all)for(const v of tri)box.expandByPoint(v);
 const d=box.getSize(new V());
 const axis=d.x>d.y&&d.x>d.z?'x':d.y>d.z?'y':'z';
 const sorted=all.map((tri,id)=>({id,tri,b:new Box3().setFromPoints(tri)})).sort((a,b)=>a.b.min[axis]-b.b.min[axis]);
 const pairs=[];
 const cut=(a,b)=>{
   for(let j=0;j<3;j++){
    const p=a[j],q=a[(j+1)%3];
    ray.origin.copy(p);ray.direction.subVectors(q,p);
    const len=ray.direction.length();
    if(len<1e-8)continue;
    ray.direction.multiplyScalar(1/len);
    if(ray.intersectTriangle(...b,false,hit)){
      const dist=p.distanceTo(hit);if(dist>1e-7&&dist<len-1e-7)return true;
    }
   }
   return false;
 };
 for(let i=0;i<sorted.length;++i){
  const a=sorted[i];
  for(let j=i+1;j<sorted.length;++j){
   const b=sorted[j];if(b.b.min[axis]>a.b.max[axis])break;
   if(!a.b.intersectsBox(b.b)||a.tri.some(u=>b.tri.some(v=>u.distanceToSquared(v)<1e-14)))continue;
   if(cut(a.tri,b.tri)||cut(b.tri,a.tri))pairs.push([Math.min(a.id,b.id),Math.max(a.id,b.id)]);
  }
 }
 return pairs;
}
