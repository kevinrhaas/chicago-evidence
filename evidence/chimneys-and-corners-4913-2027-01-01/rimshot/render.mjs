// T-4913. Fixed reference furnace, side-on to the southwest wind.
import { open } from '../capture/kit.mjs';
import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const here=new URL('./',import.meta.url);
const {page,browser}=await open();
try {
  const info=await page.evaluate(async()=>{
    const {T,r,scene,sun,hemi,cam}=window;
    const source='/local/turn/';
    const data=await (await fetch(source+'data/landmarks/1871.json')).json();
    const f=data.smoke_stacks.find(s=>s.what==='a blast furnace');
    // Preserve the furnace’s actual jitter seed when isolating its plume. forEach skips sparse slots.
    const study=[]; study[data.smoke_stacks.indexOf(f)]=f;
    const model=await (await fetch('/local/turn/data/structures/'+f.structure+'.json')).json();
    const furnace=model.phases[0].form.composition.value.towers.find(s=>s.name===f.what);
    const layers={};
    for(const before of [true,false]){
      const moduleRoot = before ? '/local/base/' : source;
      const {createStackSmoke1871}=await import(moduleRoot+'renderers/web/js/stack-smoke-1871.js');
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

    Object.assign(cam,{fov:19,near:.5,far:1200});cam.updateProjectionMatrix();
    const a=132*Math.PI/180;
    cam.position.set(f.e+75*Math.sin(a),1.7,-f.n-75*Math.cos(a));
    const lip=new T.Vector3(f.e,f.top_m,-f.n);
    cam.lookAt(lip.clone().add(new T.Vector3(5,6,-5.55)));cam.updateMatrixWorld(true);
    const px=lip.clone().project(cam), y0=Math.ceil((px.y+1)*260)+2;
    const gl=r.getContext();
    function pixels(){
      r.render(scene,cam);
      const v=new Uint8Array(864*520*4);gl.readPixels(0,0,864,520,gl.RGBA,gl.UNSIGNED_BYTE,v);return v;
    }
    const blank=pixels();
    window.capture=({i,side})=>{
      const l=layers[side];l.group.visible=true;
      if(i===0){for(let k=0;k<36;k++)l.update(.25,cam);}
      else l.update(1/24,cam);
      const mesh=l.group.children[0];
      const v=pixels(), pic=r.domElement.toDataURL().split(',')[1];
      let first=520;
      outer:for(let y=y0;y<520;y++)for(let x=0;x<864;x++){
        const idx=(y*864+x)*4+2;
        if(blank[idx]-v[idx]>=8){first=y;break outer}
      }
      l.group.visible=false;
      return {pic,gap:first-y0,puffs:mesh.count};
    };
    return {id:f.id,x:(px.x+1)*432,y:520-y0,tier:'light',start:9,hz:24};
  });
  const rows=[];
  for(const side of ['before','after'])mkdirSync(new URL(side+'/',here),{recursive:true});
  for(let i=0;i<168;i++){
    const row={frame:i};
    for(const side of ['before','after']){
      const {gap,pic,puffs}=await page.evaluate(args=>window.capture(args),{i,side});
      assert.equal(puffs,12);
      writeFileSync(new URL(side+'/'+i+'.png',here),Buffer.from(pic,'base64'));
      row[side]=gap;
    }
    rows.push(row);
  }
  writeFileSync(new URL('frames.json',here),JSON.stringify({...info,rows},null,2)+'\n');
  console.log(info,rows.reduce((a,c)=>c.before>a.before?c:a),rows.filter(x=>x.before>2).length,rows.filter(x=>x.after>2).length);
}finally{await browser.close()}
