// Run with Node 24. ../base and ../integrate are the two Chicago 4D checkouts.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
const at = path => new URL('../'+path, import.meta.url);
registerHooks({resolve(s,ctx,next) {return s==='three' ? {url:at('integrate/renderers/web/vendor/three-0.185.1/three.module.js').href,shortCircuit:true} : next(s,ctx);}});
const T=await import('three');
const versions=await Promise.all(['base','integrate'].map(v=>import(at(v+'/renderers/web/js/stack-smoke-1871.js'))));
const stacks=JSON.parse(readFileSync(at('integrate/data/landmarks/1871.json'))).smoke_stacks;
const f=stacks.find(s=>s.what==='a blast furnace');
const eye=new T.PerspectiveCamera();
let pairs=0,puffs=0;
for (const tier of ['light','balanced','full']) {
  const range={light:520,balanced:1000,full:1600}[tier];
  let peak=0;
  for (const group of [[f],stacks]) {
    let hidden=false;
    const layers=versions.map(m=>m.createStackSmoke1871({stacks:()=>group,detail:()=>tier,hidden:()=>hidden}));
    const [a,b]=layers.map(l=>l.group.children[0]);
    for(const l of layers) {
      assert.equal(l.group.children.length,1);
      const m=l.group.children[0],shader={...T.ShaderLib.basic};
      assert(m.isInstancedMesh && !m.material.depthWrite && !m.castShadow);
      assert.equal(m.geometry.attributes.aAlpha.count,720);
      m.material.onBeforeCompile(shader);
      assert(shader.vertexShader.includes('vAlpha = aAlpha;') && shader.fragmentShader.includes('diffuseColor.a *= vAlpha;'));
    }
    for(let step=0;step<=240;step++){
      const d=step===0 ? 0 : range*(.84+step/1000);
      eye.position.set(f.e+d,2+step,-f.n);
      eye.lookAt(f.e,f.top_m,-f.n);
      const paused=step%3===0;
      for(const l of layers)l.update(1/24,eye,{paused});
      assert.deepEqual(layers[0].census(),layers[1].census());
      assert.equal(a.visible,b.visible);
      assert.equal(a.count,b.count);
      peak=Math.max(peak,b.count);
      for(const [buf,stride] of [['instanceMatrix',16],['instanceColor',3]])
        assert.deepEqual(a[buf].array.subarray(0,a.count*stride),b[buf].array.subarray(0,b.count*stride));
      let k=0;
      for (const s of group) {
        const dist=Math.hypot(s.e-eye.position.x,s.n+eye.position.z);
        if(dist>range)continue;
        const x=Math.max(0,Math.min(1,(range-dist)/(.1*range)));
        const scale=x*x*(3-2*x);
        const count=versions[0].puffsOf(s.rate,tier);
        for(let j=0;j<count;j++,k++){
          const prev=a.geometry.attributes.aAlpha.getX(k), curr=b.geometry.attributes.aAlpha.getX(k);
          assert(Math.abs(curr-prev*scale)<1e-7);
          if(x===1)assert.equal(prev,curr);
          if(x===0)assert.equal(curr,0);
        }
      }
      assert.equal(k,b.count);
      pairs++;
      puffs+=k;
    }
    hidden=true;
    for(const l of layers){l.update(.1,eye);assert.equal(l.census().puffs,0);l.dispose();}
  }
  console.log(tier, 'peak live instances',peak,'/ 720, one instanced mesh');
}
console.log('PASS',pairs,'paired frames,',puffs,'instance comparisons');
for(const i of [0,stacks.indexOf(f)]){
  const q=Array.from({length:12},(_,j)=>versions[1].puffAt(f,i,j,12,0,f.top_m)).find(q=>q.alpha>.01);
  console.log('Light at t=0, stack index',i,'first visible puff lower bound above mouth (m)',(q.y-q.size/2-f.top_m).toFixed(2));
}
