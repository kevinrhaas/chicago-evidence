// H02. Run from chicago/4d. Read-only source stage, deterministic stills, no changes to the match records.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
const root=process.cwd(), sha=execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
const cast={john:'hi_glessner_john_j_1904',frances:'hi_glessner_frances_m_1904',mary:'hi_pa1904_glessner_john_j_c1900_mary_reynolds_1904',patrick:'hi_rc_mahoney_patrick_1835',charles:'hi_town_lee_charles_1812',isabella:'hi_town_cooper_isabella_1812'};
const views={front:0,side:90,oblique:45,rear:180,talk:0,walk:90};
const subjects=process.env.ROLE?[process.env.ROLE]:Object.keys(cast);
const distances=process.env.DIST?[Number(process.env.DIST)]:[1.5,3,10];
const poses=process.env.POSE?[process.env.POSE]:['stand','talk','walk'];
const frames=Number(process.env.FRAMES||1);
if (!process.env.OUT || !subjects.every(x=>x in cast) || !poses.every(x=>['stand','talk','walk'].includes(x)) || !distances.every(x=>[1.5,3,10].includes(x)) || !Number.isInteger(frames) || frames<1) throw Error('Set an OUT directory. Check ROLE, DIST, POSE and FRAMES.');
const out=path.resolve(process.env.OUT);
if (out===root || out.startsWith(root+path.sep)) throw Error('OUT must be outside the project.');
fs.mkdirSync(out,{recursive:true});
if(fs.readdirSync(out).length) throw Error('Use a fresh output directory.');
const rows=[];
for(const [role,id] of Object.entries(cast)){
 const year=id.slice(-4), record=JSON.parse(fs.readFileSync('data/humans/instances/'+year+'/'+id+'.json','utf8'));
 if(record.id!==id||!record.appearance.asset_id) throw Error(id);
 if(subjects.includes(role)) rows.push({role,instance:id,person:record.person_id,asset:record.appearance.asset_id,year});
}
if (process.env.CHECK_ONLY==='1') {console.table(rows);process.exit(0);}
const {chromium}=createRequire(path.join(root,'tools/qa.mjs'))('playwright');
const software=process.env.SOFTWARE==='1';
const types={'.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.wasm':'application/wasm','.glb':'model/gltf-binary'};
const server=http.createServer((req,res)=>{
 let p;try{p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));}catch{res.writeHead(400).end();return;}
 if(!p.startsWith(root+path.sep)||!fs.statSync(p,{throwIfNoEntry:false})?.isFile()||!fs.realpathSync(p).startsWith(root+path.sep)){res.writeHead(404).end();return;}
 res.setHeader('Content-Type',types[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
let browser;
try{
 browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE||undefined,headless:software,args:software?['--enable-unsafe-swiftshader','--use-angle=swiftshader']:[]});
 for(const row of rows) for(const pose of poses){
  const {role,asset,instance,year}=row;
  console.log(role,pose);
  const page=await browser.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:'+server.address().port+'/tools/people_match_stage.html?'+new URLSearchParams({asset,instance,year,lod:0,fov:72}));
  const start=await page.evaluate(async p=>{
    const s=window.__stage,ready=await s.ready;
    if(p==='talk')s.actor.actions.setTalk(true);
    const info=s.pose({pose:p==='walk'?'walk':'stand',at_s:p==='walk'?1.25:1});
    const gl=document.querySelector('canvas').getContext('webgl2'), ext=gl.getExtension('WEBGL_debug_renderer_info');
    return {ready,info,gpu:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unreported',talk:s.actor.actions?.talking};
  },pose);
  if(start.ready.person!==row.person||pose==='talk'&&!start.talk||pose==='walk'&&start.info.state!=='walking')throw Error('Bad stage state '+JSON.stringify(start));
  const angles=pose==='stand'?['front','side','oblique','rear']:[pose];
  for(let frame=0;frame<(pose==='stand'?1:frames);frame++){
   if(frame)await page.evaluate(()=>window.__stage.step(1/30));
   for(const view of angles)for(const distance_m of distances){
    const shot={distance_m,bearing_off_heading_deg:views[view],eye_m:1.68,aim_below_head_m:role==='isabella'?.38:.56};
    const {camera,image,residency,face}=await page.evaluate(async st=>{
      const s=window.__stage,m=await import('../renderers/web/js/human-skin.js');
      const camera=s.shoot(st);await m.likenessSheetsReady(); await m.photoFacePagesReady();s.render();
      return {camera,image:document.querySelector('canvas').toDataURL('image/png').split(',')[1],residency:m.photoFaceTextureStats(),face:s.actor.variation?.photoFace?.id??null};
    },shot);
    if(errors.length)throw Error(errors.join('\n'));
    const name=[role,view,distance_m+'m',String(frame).padStart(4,'0')].join('-')+'.png';
    const bytes=Buffer.from(image,'base64');
    fs.writeFileSync(path.join(out,name),bytes);
    fs.appendFileSync(path.join(out,'frames.jsonl'),JSON.stringify({name,sha,browser:browser.version(),...row,pose,t_s:start.info.t+frame/30,shot,camera,start,face,residency,sha256:createHash('sha256').update(bytes).digest('hex')})+'\n');
   }
  }
  await page.close();
 }
}finally{await browser?.close();server.close();}
