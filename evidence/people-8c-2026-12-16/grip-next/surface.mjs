// SPDX-License-Identifier: GPL-3.0-or-later
import {selfPairs} from './self.mjs';
// Cache triangle membership, never posed vertices. Match human_hand_geometry's
// dominant-bone selection. Distal tips, adjacent web surfaces, and strap
// crossings have separate counters.
export function bindSurface(m,s,THREE,{handCrossings}){
 const {Vector3:V,Triangle}=THREE;
 const g=m.geometry,si=g.attributes.skinIndex,sw=g.attributes.skinWeight,ix=g.index;
 const groups=['hand','thumb','index','middle','ring','pinky'];
 const which=[],tip=[],points=[],selected=[];
 for(let i=0;i<si.count;i++){
  let max=-1,name;
  for(let j=0;j<4;j++)if(sw.getComponent(i,j)>max){max=sw.getComponent(i,j);name=m.skeleton.bones[si.getComponent(i,j)].name;}
  if(!name.endsWith('_'+s))continue;
  const n=groups.indexOf(name.split('_')[0]);if(n<0)continue;
  which[i]=n; tip[i]=n>=2 && name.includes('_03_');selected.push(i);points[i]=new V();
 }
 const part=groups.map(()=>[]),all=[],tips=[];
 for(let i=0;i<(ix?ix.count:si.count);i+=3){
  const keys=[0,1,2].map(j=>ix?ix.getX(i+j):i+j);
  if(keys.some(k=>!points[k]))continue;
  const tri=keys.map(k=>points[k]);all.push(tri);
  const id=which[keys[0]];if(keys.every(k=>which[k]===id))part[id].push(tri);
  if(keys.every(k=>tip[k]))tips.push(tri);
 }
 if(!all.length)return null;
 const palm=part[0],pt=new V(),near=new V(),p=new V();
 return rein=>{
  for(const i of selected)m.getVertexPosition(i,points[i]).applyMatrix4(m.matrixWorld);
  const geom=rein.geometry,pos=geom.attributes.position;
  const vertices=Array.from({length:pos.count},(_,i)=>new V().fromBufferAttribute(pos,i).applyMatrix4(rein.matrixWorld));
  const tris=[];for(let i=0;i<geom.index.count;i+=3)tris.push([0,1,2].map(j=>vertices[geom.index.getX(i+j)]));
  const ends=[8,4].map(q=>vertices.slice(-q,vertices.length-q+4).reduce((a,b)=>a.add(b),new V()).multiplyScalar(.25));
  const tr=new Triangle();
  const gap=group=>{
    let best=Infinity;
    for(let j=0;j<=8;j++){
     pt.lerpVectors(...ends,j/8);
     for(const t of group)best=Math.min(best,tr.set(...t).closestPointToPoint(pt,near).distanceToSquared(pt));
    }
    return Math.sqrt(best)*1000-5.5;
  };
  const crossings=handCrossings(all,tris);
  const self=process.env.SELF&&/glove/.test(m.material.name)?selfPairs(all,THREE):null;
  return {name:m.material.name, self:self?.length, intersections:process.env.PAIRS?self:undefined,palmCount:palm.length, gap:gap(palm), fingerGap:gap(part.slice(2).flat()),
    crossings, hits:crossings?part.map(t=>handCrossings(t,tris)):undefined,
    thumb:handCrossings(palm,part[1]), tips:handCrossings(palm,tips), 
    pairs:part.slice(2).map((t,j)=>handCrossings(t,part[j+1]))};
 };
}
