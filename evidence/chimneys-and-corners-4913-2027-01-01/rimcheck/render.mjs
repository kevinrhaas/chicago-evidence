import {open} from '../capture/kit.mjs';
import {writeFileSync} from 'node:fs';
const {page,browser}=await open();
try {
const {stats,shots}=await page.evaluate(async()=>{
const {T,r,scene,sun,hemi,cam}=window;
const stacks=(await (await fetch('/local/turn/data/landmarks/1871.json')).json()).smoke_stacks;
const mods=await Promise.all(['base','turn'].map(dir=>import('/local/'+dir+'/renderers/web/js/stack-smoke-1871.js')));
const width=384,height=240;
r.setSize(width,height);r.shadowMap.enabled=false;scene.background=new T.Color(0xbcd5e3);
sun.position.set(10,40,30);hemi.intensity=1.8;
Object.assign(cam,{fov:20,aspect:width/height,far:600});cam.updateProjectionMatrix();
const gl=r.getContext(),stats=[],shots={};
function get(){
  r.render(scene,cam);
  const v=new Uint8Array(width*height*4);gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,v);return v;
}
for(const id of [1,7]){
 const s=stacks[id], height=s.top_m;
 const stack=new T.Mesh(new T.CylinderGeometry(s.w_m/2,s.w_m/2,height,32),new T.MeshStandardMaterial({color:0x88705a})); stack.position.set(s.e,height/2,-s.n);
 scene.add(stack);
 const arr=[];arr[id]=s;
 const layers=mods.map(m=>m.createStackSmoke1871({stacks:()=>arr,detail:()=>'light'}));
 layers.forEach(l=>{scene.add(l.group);l.group.visible=false});
 const n=Math.ceil(22*(.55+.45*s.rate)*4);
 for(let step=0;step<n;step++){
   for(const angle of [42,132,222]){
    const a=angle*Math.PI/180;
    cam.position.set(s.e+75*Math.sin(a),1.7,-s.n-75*Math.cos(a));
    const p=new T.Vector3(s.e,s.top_m,-s.n);
    cam.lookAt(p.clone().add(new T.Vector3(0,6,0)));cam.updateMatrixWorld(true);
    const y0=Math.ceil((p.clone().project(cam).y+1)*120)+1;
    const d=Math.ceil(s.w_m*5);
    const blank=get();
    layers.forEach((l,side)=>{
      l.group.visible=true;l.update(step && angle===42?.25:0,cam);
      const v=get();
      let first=240,contact=0,max=0,inside=0;
      for(let y=y0;y<240;y++)for(let x=0;x<384;x++){
        const k=(y*384+x)*4;const delta=blank[k+2]-v[k+2];
        if(delta>=8) first=Math.min(first,y);
        if(y<=y0+2&&Math.abs(x-192)<=d)contact=Math.max(contact,delta);
        if(y>y0+8&&y<y0+80)max=Math.max(max,delta);
      }
      const key=id+'-'+angle+'-'+step+'-'+side;
      if([0,5,11,20,22,35,49].includes(step)&&angle===132) shots[key]=r.domElement.toDataURL().split(',')[1];
      stats.push({id,angle,step,side,contact,gap:first-y0,peak:max});
      l.group.visible=false;
    });
   }
 }
 for(const l of layers){scene.remove(l.group);l.dispose();}
 scene.remove(stack);
}
return {stats,shots};
});
const save=(name,content)=>writeFileSync(new URL(name,import.meta.url),content);
save('results.json',JSON.stringify(stats));
for(const [name,s] of Object.entries(shots))save(name+'.png',Buffer.from(s,'base64'));
for(const id of [1,7])for(const angle of [42,132,222])for(const side of [0,1]){
 const rows=stats.filter(r=>r.id===id&&r.angle===angle&&r.side===side);
 console.log(id,angle,side,rows.length,'contact >= 8',rows.filter(r=>r.contact>=8).length,'visible gap > 2px',rows.filter(r=>r.gap>2).length,'worst gap',Math.max(...rows.map(r=>r.gap)),'min/max',Math.min(...rows.map(r=>r.contact)),Math.max(...rows.map(r=>r.contact)));
}
}finally{await browser.close()}
