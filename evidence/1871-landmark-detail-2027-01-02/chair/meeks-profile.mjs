// Orthographic material and silhouette probe for the Meeks parlor chair.
// Read the first PR revision's audited simplifier without running the file writer.
// Run from chicago/4d in a complete checkout. See README.md for dependency versions.
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const revision = 'e6a5dad303ff99198cd9b3bd5d7ddaa335a6f83b';
const builder = execFileSync('git', ['show', revision + ':chicago/4d/tools/build_landmark_detail.mjs'], {encoding:'utf8'});
assert.equal(createHash('sha256').update(builder).digest('hex'), '458295346201343c37a9b7a5a94c357849fcb4f3018441f6dcadfaeb25fa566c');
const script = builder.split('const specs = new Map();')[0]
 .replace("import { parseLandmarkDetail } from '../interiors/lib/landmark-detail.mjs';", '')
 .replaceAll('import.meta.url',JSON.stringify(pathToFileURL('tools/build_landmark_detail.mjs').href))
 .replace('donor, target) {','donor, target, weight, flags) {')
 .replace('[0.1, 0.1]','[weight,weight]').replace("['Permissive']",'flags')
 + '\nexport {readMesh, level, donors, prepare, models, folder, require};';
const {readMesh, level, donors, prepare, models, folder, require} =
 await import('data:text/javascript;base64,' + Buffer.from(script).toString('base64'));
const spec=models.parlor_chair_g1871, M=readMesh(spec);
const {idx,pos,uv}=M;
const layout=prepare(M), donor=donors(M);
const b=fs.readFileSync(new URL('generated/'+spec.glb.file,folder)), end=20+b.readUInt32LE(12), doc=JSON.parse(b.subarray(20,end));
const base=doc.materials[0].pbrMetallicRoughness.baseColorTexture.index;
const v=doc.bufferViews[doc.images[doc.textures[base].extensions.EXT_texture_webp.source].bufferView];
const start=end+8+(v.byteOffset??0);
const {data,info}=await require('sharp')(b.subarray(start,start+v.byteLength)).raw().toBuffer({resolveWithObject:true});
const coord=(u,v)=>4*((u*info.width|0)+(v*info.height|0)*info.width);
const alpha=(u,v)=>data[coord(u,v)+3]===255?1:0;
const views=[...Array(32)].map((_,i)=>[(i%8-3.5)*9,3+Math.floor(i/8)*8]).concat([...Array(16)].map((_,i)=>[49+i*17,2+7*(i%5)]));
const size=192,world=1.4;
let ref=[];
function render({vertices,faces},yaw,pitch) {
const a=yaw*Math.PI/180,s=Math.sin(a),c=Math.cos(a),s2=Math.sin(pitch*Math.PI/180),c2=Math.cos(pitch*Math.PI/180);
const p=new Float32Array(pos.length);
for(let j=0;j<p.length;j+=3){
 let x=pos[j],y=pos[j+1]-.54,z=-pos[j+2];
 const zz=z*c+x*s;
 p[j]=(x*c-z*s)*size/world+size/2;
 p[j+1]=(y*c2-zz*s2)*size/world+size/2;
 p[j+2]=zz*c2+y*s2;
}
const z=new Float32Array(size*size).fill(-3),frame=new Uint8Array(size*size),rgb=new Uint8Array(size*size);
for(let j=0;j<vertices.length;j+=3) {
const A=vertices[j]*3,B=vertices[j+1]*3,C=vertices[j+2]*3;
const ax=p[A],ay=p[A+1],bx=p[B]-ax,by=p[B+1]-ay,cx=p[C]-ax,cy=p[C+1]-ay;
const det=bx*cy-by*cx;
if(det>=0) continue; // front face towards -Z
const miX=Math.ceil(ax+Math.min(0,bx,cx)),maX=Math.floor(ax+Math.max(0,bx,cx)),miY=Math.ceil(ay+Math.min(0,by,cy)),maY=Math.floor(ay+Math.max(0,by,cy));
const face=faces?faces[j/3]:0xffff;
const aa=2*(face===0xffff?vertices[j]:idx[3*face]),bb=2*(face===0xffff?vertices[j+1]:idx[3*face+1]),cc=2*(face===0xffff?vertices[j+2]:idx[3*face+2]);
for(let i=miY;i<=maY;i++)for(let k=miX;k<=maX;k++){
 const dx=k-ax,dy=i-ay;
 const u=(dx*cy-dy*cx)/det,v=(bx*dy-by*dx)/det,w=1-u-v;
 if(u<0||v<0||w<0)continue;
 const off=i*size+k,nz=p[A+2]*w+p[B+2]*u+p[C+2]*v;
 if(nz<z[off])continue;
 const U=uv[aa]*w+uv[bb]*u+uv[cc]*v,V=uv[aa+1]*w+uv[bb+1]*u+uv[cc+1]*v;
 z[off]=nz;
 frame[off]=1+alpha(U,V);
 rgb[off]=data[coord(U,V)];
}
}
return {frame,rgb};
}
const original={vertices:idx};
ref=views.map(([a,b])=>render(original,a,b));
function evalLevel(obj){
 const raw = views.map(([yaw,pitch], i) => {
   const t=render(obj,yaw,pitch), r=ref[i];
   let union=0, wrongClass=0, missing=0, added=0, redAbsoluteError=0, topWrong=0, topUnion=0;
   for (let j=0;j<t.frame.length;j++) {
     const a=t.frame[j], b=r.frame[j];
     if (!a && !b) continue;
     union++;
     if (!a) missing++;
     else if (!b) added++;
     else {
       if (a!==b) wrongClass++;
       redAbsoluteError+=Math.abs(t.rgb[j]-r.rgb[j]);
     }
     if (j>size*size*.63 && i<32) {
       topUnion++;
       if (a!==b) topWrong++;
     }
   }
   return {yaw,pitch,union,wrongClass,missing,added,redAbsoluteError,topWrong,topUnion};
 });
 const sum=k=>raw.reduce((s,r)=>s+r[k],0), ratio=(a,b=sum('union'))=>+(100*a/b).toFixed(2);
 const outline=sum('missing')+sum('added'), wrong=sum('wrongClass');
 const summary={triangles:obj.vertices.length/3, wrongMaterialPct:ratio(wrong), silhouettePct:ratio(outline),
   totalPct:ratio(outline+wrong), upperBackPct:ratio(sum('topWrong'),sum('topUnion')),
   redMAE:+(sum('redAbsoluteError')/(sum('union')-outline)).toFixed(2)};
 return {summary,raw};
}
const trials=[];
for (const target of [4500,1450,815,360]) {
 for (const tuning of (target===4500?['shared']:['initial','candidate'])) {
   const weight=tuning==='candidate' && target===360 ? 0.225 : 0.1;
   const flags=['Permissive'];
   if (tuning==='candidate'&&(target===1450||target===815)) flags.push('RegularizeLight');
   const {summary,raw}=evalLevel(level(M,layout,donor,target,weight,flags));
   trials.push({target,tuning,weight,flags,...summary,raw});
 }
}
console.log(JSON.stringify({revision, model:spec.glb.file, media:spec.glb.media,
 originalTriangles:idx.length/3, projection:'orthographic', size, world, trials},null,2));
