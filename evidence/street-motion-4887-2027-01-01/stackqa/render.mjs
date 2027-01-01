// T-4888. Camera dolly past the Light distance limit, clock frozen.
// The graduated sky and dimensioned study furnace are references, not the city scene.
import { open } from '../capture/kit.mjs';
import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const here=new URL('./',import.meta.url);
const {page,browser}=await open();
try {
  const info=await page.evaluate(async()=>{
    const {T,r,scene,sun,hemi,cam}=window;
    const source='/local/smokefix/';
    const data=await (await fetch(source+'data/landmarks/1871.json')).json();
    const f=data.smoke_stacks.find(s=>s.what==='a blast furnace');
    // Preserve the furnace’s actual jitter seed when isolating its plume. forEach skips sparse slots.
    const study=[]; study[data.smoke_stacks.indexOf(f)]=f;
    const model=await (await fetch('/local/integrate/data/structures/'+f.structure+'.json')).json();
    const furnace=model.phases[0].form.composition.value.towers.find(s=>s.name===f.what);
    const layers={};
    for(const before of [true,false]){
      const suffix=before?'.before':'';
      const {createStackSmoke1871}=await import(source+'renderers/web/js/stack-smoke-1871'+suffix+'.js');
      const layer=createStackSmoke1871({stacks:()=>study,detail:()=> 'light'});
      layer.group.visible=false;
      scene.add(layer.group);
      layers[before?'before':'after']=layer;
    }
    // Neutral reference lighting. No fog, exposure adjustments or other animated layers.
    r.shadowMap.enabled=false;
    sun.position.set(1,0.75,-1.3);
    sun.color.set(0xffdec0);sun.intensity=2.7;
    hemi.color.set(0xbdd5ed);hemi.intensity=1.8;
    const sky=document.createElement('canvas'); sky.width=864;sky.height=520;
    const c=sky.getContext('2d'),gradient=c.createLinearGradient(0,0,120,530);
    gradient.addColorStop(0,'#7da7c5');
    gradient.addColorStop(.54,'#c3d4da');
    gradient.addColorStop(.84,'#ecdfce');
    gradient.addColorStop(1,'#f8e5c8');
    c.fillStyle=gradient;c.fillRect(0,0,864,520);
    const bg=new T.CanvasTexture(sky);bg.colorSpace=T.SRGBColorSpace;
    scene.background=bg;
    function cylinder(h,y,radius,color){
      const body=new T.Mesh(new T.CylinderGeometry(radius,radius,h,56),new T.MeshStandardMaterial({color,roughness:1}));
      body.position.set(f.e,y+h/2,-f.n); scene.add(body);
    }
    let h=0;
    for(const stage of furnace.stages){
      cylinder(stage.h-.38,h,stage.w/2,0x958878);
      cylinder(.08,h+stage.h-.38,stage.w/2+.02,0x50473f);
      cylinder(.30,h+stage.h-.30,stage.w/2+stage.cornice_proj,0xb3a492);
      h+=stage.h;
    }
    if(Math.abs(h-f.top_m)>.001||furnace.stages.at(-1).w!==f.w_m) throw Error('Furnace mismatch');
    Object.assign(cam,{fov:7.3,near:.5,far:1200});cam.updateProjectionMatrix();
    window.capture=({m,side})=>{
      cam.position.set(f.e+m,2,-f.n);
      cam.lookAt(f.e+11,f.top_m+17.7,-f.n-10.5);cam.updateMatrixWorld(true);
      const l=layers[side];l.group.visible=true;l.update(0,cam);
      const mesh=l.group.children[0];
      const peak=Math.max(0,...mesh.geometry.getAttribute('aAlpha').array.subarray(0,mesh.count));
      r.render(scene,cam);
      const pic=r.domElement.toDataURL().split(',')[1];
      l.group.visible=false;
      return {pic,peak,puffs:mesh.count};
    };
    return {source:f.id,reference:furnace.stages,tier:'light',clock:0,fov:cam.fov};
  });
  const rows=[];
  for(const side of ['before','after'])mkdirSync(new URL(side+'/',here),{recursive:true});
  for(const frame of process.env.PREVIEW?[0,38,64,65]:Array.from({length:77},(_,i)=>i)){
    const m=456+frame,row={frame,m};
    let a;
    for(const side of ['before','after']){
      const {peak,pic,puffs}=await page.evaluate(args=>window.capture(args),{m,side});
      assert.equal(puffs,m<=520?12:0);
      if(side==='before')a=pic;
      else if(m<=468||m>520)assert.ok(a===pic,'Mismatched control pair '+m);
      else assert.ok(peak<row.before);
      writeFileSync(new URL(side+'/'+frame+'.png',here),Buffer.from(pic,'base64'));
      row[side]=peak;
    }
    rows.push(row);
  }
  if(!process.env.PREVIEW)writeFileSync(new URL('frames.json',here),JSON.stringify({...info,rows},null,2)+'\n');
  console.log(rows.filter(s=>[456,468,494,519,520,521,532].includes(s.m)));
}finally{await browser.close()}
