// SPDX-License-Identifier: GPL-3.0-or-later
// node crowdvideo/render.mjs [input directory] [path to three-0.185.1]
// Input files are the before and after captures from crowdflow-repro.mjs.
import {createRequire} from 'node:module';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import path from 'node:path';
const here=fileURLToPath(new URL('.',import.meta.url));
const folder=process.argv[2]||path.join(here,'../crowdflow');
const vendor=process.argv[3]||path.join(here,'../merged/renderers/web/vendor/three-0.185.1');
const data=['before','after'].map(name=>JSON.parse(readFileSync(path.join(folder,name+'.json'))));
const metrics=data.map(({seq,stride,asset,fps})=>{
 let travel=0, error=0;
 for(let i=1;i<=fps;i++){
   const step=((seq[i].phase-seq[i-1].phase+1)%1)*stride;
   travel+=step;error=Math.max(error,Math.abs(step-seq[i].e+seq[i-1].e));
 }
 return {asset,stride,firstSecondRootM:seq[fps].e-seq[0].e,firstSecondAnimM:travel,maxMismatchPerTickM:error};
});
console.log(metrics);
writeFileSync(path.join(here,'measurements.json'),JSON.stringify(metrics,null,2));
const {chromium}=createRequire(import.meta.url)('playwright');
const browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE||'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
try{
 const page=await browser.newPage();
 page.on('pageerror',e=>console.error(e));
 await page.route('**/*',route=>{
  const name=path.basename(new URL(route.request().url()).pathname);
  if(!name)return route.fulfill({contentType:'text/html',body:'<style>@font-face{font-family:Inter;src:url("/regular.ttf")}@font-face{font-family:Inter;font-weight:700;src:url("/bold.ttf")}</style>'});
  if(name.endsWith('.ttf'))return route.fulfill({path:'/usr/share/fonts/truetype/artifacts/inter/Inter_'+(name==='bold.ttf'?'700Bold':'400Regular')+'.ttf'});
  return route.fulfill({path:path.join(vendor,name)});
 });
 await page.goto('http://localhost/');
 await page.evaluate(async data=>{
   const T=await import('/three.module.js');
   await Promise.all(['700 30px Inter','400 30px Inter'].map(s=>document.fonts.load(s)));
   const W=864,H=1536,h=570,F=510;
   const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
   r.setSize(W,h);r.setClearColor(0,0);
   const scene=new T.Scene(),cam=new T.OrthographicCamera(-W/2,W/2,h/2,-h/2,.1,30);
   const light=new T.DirectionalLight(0xffedd5,2.0);
   light.position.set(2.5,4,3);
   const rim=new T.DirectionalLight(0xd6e9ff,1.4);rim.position.set(-3,2,-2);
   scene.add(light,rim,new T.HemisphereLight(0xf6fbff,0xd4c7bd,1.45));
   const bodies=data.map(({indices,colors,xyz})=>{
      const geo=new T.BufferGeometry();geo.setIndex(indices);
      geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
      geo.setAttribute('position',new T.Float32BufferAttribute(xyz[0],3));
      const mesh=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.95}));
      mesh.matrixAutoUpdate=false;mesh.frustumCulled=false;
      return mesh;
   });
   const canvas=document.createElement('canvas');canvas.width=W;canvas.height=H;
   const c=canvas.getContext('2d',{alpha:false});c.textBaseline='middle';
   const box=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
   const label=(s,x,y,size,color,bold=false,align='left')=>{
     c.font=(bold?'700 ':'400 ')+size+'px Inter';c.fillStyle=color;c.textAlign=align;c.fillText(s,x,y);
   };
   const navy='#0e1923',white='#f6fbff',blue='#1a2b38',mint='#8deadd',amber='#ffd39e';
   window.frame=n=>{
    const detail=n>=120,t=(n%120)/2,idx=Math.floor(t),k=t-idx,ppm=detail?536:276;
    const origin=W/2-ppm*.25;
    cam.zoom=ppm;cam.updateProjectionMatrix();
    cam.position.set(data[0].seq[0].e+.25,(F-h/2)/ppm,10);
    box(0,0,W,H,navy);
    label('1835   /   Slowing for a companion',28,45,35,white,true);
    label('¼ SPEED',836,45,26,mint,true,'right');
    for(let j=0;j<2;j++){
     const {seq,xyz}=data[j],mesh=bodies[j],g=mesh.geometry,attr=g.attributes.position;
     const a=seq[idx],b=seq[idx+1],f=((a.phase+k*((b.phase-a.phase+1)%1))*8)%8;
     const u=Math.floor(f),mix=f-u;
     for(let i=0;i<attr.array.length;i++)attr.array[i]=xyz[u][i]*(1-mix)+xyz[(u+1)%8][i]*mix;
     attr.needsUpdate=true;g.computeVertexNormals();
     mesh.matrix.fromArray(a.m.map((x,i)=>x*(1-k)+b.m[i]*k));mesh.matrix.elements[14]-=31;mesh.matrixWorldNeedsUpdate=true;
     scene.add(mesh);r.render(scene,cam);scene.remove(mesh);
     const top=90+j*646,y=top+76,color=j?mint:amber;
     box(0,top,W,76,blue);
     label(j?'AFTER':'BEFORE',28,top+39,31,color,true);
     label('Gait  '+(j?'0.50':'1.25')+' m/s',549,top+39,30,white,false,'right');
     label('/',584,top+39,29,'#839aa8');
     label('Travel  0.50 m/s',836,top+39,30,white,false,'right');
     const grad=c.createLinearGradient(0,y,0,y+F);
     grad.addColorStop(0,'#b2c4c7');grad.addColorStop(1,'#dfe6e1');
     box(0,y,W,F,grad);box(0,y+F,W,h-F,'#c1cecb');
     for(let i=-45;i<=45;i++){
       const x=Math.round(origin+i*.05*ppm),major=i%5===0;
       if(major)box(x,y,2,F,'#203b4a22');
       box(x,y+F,major?3:2,major?28:13,major?'#374f59':'#829695');
     }
     box(0,y+F,W,3,'#455c64');
     // Contact shadow from the projected low vertices of the actual mesh.
     const shadow=new Float32Array(W);
     for(let i=0;i<attr.count;i++){
       if(attr.getY(i)>.1)continue;
       const x=Math.round(origin+ppm*(mesh.matrix.elements[12]-seq[0].e+attr.getZ(i)));
       const fall=Math.exp(-attr.getY(i)*20);
       for(let v=Math.max(0,x-55);v<Math.min(W,x+56);v++)shadow[v]=Math.max(shadow[v],fall*Math.exp(-((v-x)**2)/580));
     }
     for(let x=0;x<W;x++)if(shadow[x]>.02)for(let dy=-9;dy<=9;dy++)box(x,y+F+dy,1,1,'rgba(20,34,38,'+(.5*shadow[x]*Math.exp(-dy*dy/28))+')');
     c.drawImage(r.domElement,0,y);
    }
    box(0,1382,W,5,'#3f5562');box(0,1382,W*((n%120)+1)/120,5,mint);
    label(detail?'Replay  /  Foot detail':'Full view',28,1430,32,white,true);
    label('Vertical lines every 25 cm',836,1430,28,white,false,'right');
    label('Chicago 4D    /    Controlled motion study    /    T-4863',432,1495,26,'#b6cdd5',false,'center');
    return canvas.toDataURL('image/jpeg',.97).split(',')[1];
   };
 },data);
 const get=async i=>Buffer.from(await page.evaluate(i=>window.frame(i),i),'base64');
 for(const i of [0,50,120,178,239])writeFileSync(path.join(here,'sample'+i+'.jpg'),await get(i));
 if(!process.env.PREVIEW){
 const proc=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','3','-preset','veryfast','-crf','15','-movflags','+faststart',path.join(here,'Chicago_4D_Crowd.mp4')],{stdio:['pipe','inherit','inherit']});
 const done=once(proc,'close');
 for(let i=0;i<240;i++){
   if(!proc.stdin.write(await get(i)))await once(proc.stdin,'drain');
   if(i%30===0)console.log(i);
 }
 proc.stdin.end();if((await done)[0])throw Error('ffmpeg');
 }
}finally{await browser.close()}
