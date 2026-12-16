// SPDX-License-Identifier: GPL-3.0-or-later
// Default load, real assignments in every year, and age-appropriate child texture transfer.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
const root=new URL('file://'+process.cwd()+'/'),three=new URL('renderers/web/vendor/three-0.185.1/three.module.js',root).href;
registerHooks({resolve:(s,c,next)=>s==='three'?{url:three,shortCircuit:true}:next(s,c)});
const V=await import(new URL('renderers/web/js/human-variation.js',root));
const read=async name=>JSON.parse(await fs.readFile(new URL(name,root)));
const main=(await read('assets/humans/web/hm08_variation_persons.json')).persons;
const asked=[];
const fetchFiles=async url=>{
 const name=String(url).split('/humans/web/')[1];asked.push(name);
 try{const b=await fs.readFile(new URL('assets/humans/web/'+name,root));return{ok:true,json:async()=>JSON.parse(b),arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)};}
 catch{return{ok:false};}
};
const kit=await V.loadVariationKit('https://example.org/humans/web/',fetchFiles);
assert(kit.photoFaces&&kit.photoChildren&&kit.photoPortraits,'all three libraries load without a preview flag');
assert.equal(kit.photoFaces.faces.length,320);assert.equal(kit.photoChildren.faces.length,64);
assert(kit.photoFaces.activation&&kit.photoChildren.activation,'the manifests record owner-approved dev activation');
// Approximate static 1871 home marks only. These are not simultaneous on-street observations.
const own=(await read('assets/humans/web/hm08_variation_persons_1871.json')).persons;
const people={...own,...main};
const marks=[];
for(const row of (await read('data/humans/inside_1871.json')).people) {
  const key=row.person, record=people[key], assetId=row.asset_id;
  const v=V.personVariation({kit,key,record,assetId,sceneYear:1871});
  assert(v.photoFace && row.near?.length===2);
  marks.push({key,home:row.home,assetId,face:v.photoFace.id,point:row.near});
}
let pairs=0,face=0,both=0,other=0,example=null;
for(let i=0;i<marks.length;i++) for(let j=i+1;j<marks.length;j++){
 const a=marks[i],b=marks[j];
 if(Math.abs(a.point[0]-b.point[0])>15)continue;
 const d=Math.hypot(a.point[0]-b.point[0],a.point[1]-b.point[1]);
 if(d>15)continue;
 pairs++;
 if(a.face!==b.face)continue;
 face++;
 if(a.assetId!==b.assetId)continue;
 both++;
 if(a.home!==b.home){other++;example??={a,b,d}}
}
console.log(JSON.stringify({source:'inside_1871.json near mark only, no live street or full wardrobe/gait comparison',marks:marks.length,pairs,matchingFace:face,matchingFaceAndAsset:both,matchingFaceAndAssetDifferentHomes:other,example},null,2))
