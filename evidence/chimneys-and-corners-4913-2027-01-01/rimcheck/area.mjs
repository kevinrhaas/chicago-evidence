// Run with Node 24. ../base and ../turn are the two Chicago 4D checkouts.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
const at = path => new URL('../'+path, import.meta.url);
registerHooks({resolve(s,ctx,next) {return s==='three' ? {url:at('turn/renderers/web/vendor/three-0.185.1/three.module.js').href,shortCircuit:true} : next(s,ctx);}});
const T=await import('three');
const versions=await Promise.all(['base','turn'].map(v=>import(at(v+'/renderers/web/js/stack-smoke-1871.js'))));
const stacks=JSON.parse(readFileSync(at('turn/data/landmarks/1871.json'))).smoke_stacks;
const camera=new T.PerspectiveCamera();
const figures=[0,0],trial=new T.Matrix4();
let samples=0,missed=[0,0],maxStretch=0;
for(const [i,s] of stacks.entries()){
 const stacksForStudy=[];
 stacksForStudy[i]=s;
 const layers=versions.map(v=>v.createStackSmoke1871({stacks:()=>stacksForStudy,detail:()=>'light'}));
 camera.position.set(s.e,1.7,-s.n+75);
 const life=22*(.55+.45*s.rate);
 for(let k=0;k<1320;k++){
  samples++;
  for(const [side,layer] of layers.entries()){
   layer.update(k?life/1320:0,camera);
   const mesh=layer.group.children[0];
   assert.equal(layer.group.children.length,1);
   assert.equal(mesh.count,versions[0].puffsOf(s.rate,'light'));
   let atRim=false;
   for(let j=0;j<mesh.count;j++){
    mesh.getMatrixAt(j,trial);
    const a=trial.elements,w=a[0],h=a[5];
    assert(w>0 && h>0 && h<=2*w);
    figures[side]+=w*h;
    maxStretch=Math.max(maxStretch,h/w);
    const d=Math.max(0,Math.hypot(a[12]-s.e,a[14]+s.n)-s.w_m/2);
    if(mesh.geometry.attributes.aAlpha.getX(j)>.05 && Math.hypot(d/w,(a[13]-s.top_m)/h)<.45)atRim=true;
   }
   if(!atRim)missed[side]++;
  }
 }
 layers.forEach(v=>v.dispose());
}
console.log({samples,missed,maxStretch,areaIncreasePercent:100*(figures[1]/figures[0]-1)});
assert.equal(missed[1],0);
