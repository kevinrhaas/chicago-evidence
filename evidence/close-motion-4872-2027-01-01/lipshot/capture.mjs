import {open} from '../capture/kit.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const src=JSON.parse(fs.readFileSync('../lipfix/speech.json'));
const {page,browser}=await open();
const test=process.env.TEST;
const id=process.env.MODEL||'reynolds_mary_1904_maid';
const meta={id,lod:1,line:src.sha,phone:src.phone,hz:src.hz,frames:[]};
try{
 await page.evaluate(async({id,hz,camAngle,camDistance,camUp})=>{
   const {createHumanExpression,createExpressionPool}=await import('/renderers/web/js/human-expression.js');
   const {createMouth,lipRim}=await import('/renderers/web/js/human-mouth.js');
   const {SAY_DEG}=await import('/renderers/web/js/human-visemes.js');
   const {surfaceFor,headFrame}=await import('/renderers/web/js/human-skin.js');
   let prev;
   window.start=async()=>{
     if(prev)scene.remove(prev);
     const {actor}=await load(id);prev=actor;
     dress(actor);
     scene.add(actor); actor.updateMatrixWorld(true);
     let skin;
     actor.traverse(o=>{if(!skin&&o.isSkinnedMesh&&surfaceFor(o.material)==='skin')skin=o});
     const mouth=createMouth({id,scene:actor});actor.userData.chiMouth=mouth;
     const pool=createExpressionPool({detail:'full'}),x=createHumanExpression({id,scene:actor,pool});
     const f=headFrame(skin,actor);
     const rim=Array.from(lipRim(skin.geometry.attributes.uv)), target=new T.Vector3();
     for(const i of rim)target.add(skin.getVertexPosition(i,new T.Vector3()).applyMatrix4(skin.matrixWorld));
     target.divideScalar(rim.length);target.y+=camUp;
     console.log(JSON.stringify({id,bound:mouth.bound,rim:rim.length,target,origin:f.o,forward:f.z,up:f.y}));
     const offset=new T.Vector3(Math.sin(camAngle),.07,Math.cos(camAngle)).normalize().multiplyScalar(camDistance);
     Object.assign(sun.shadow.camera,{left:-.24,right:.24,bottom:-.24,top:.24});sun.shadow.camera.updateProjectionMatrix();
     sun.shadow.normalBias=.001;sun.shadow.bias=-.000016;
     cam.near=.005;cam.updateProjectionMatrix();
     window.draw=(pose,capture)=>{
       mouth.say(Math.min(1,pose[0]/SAY_DEG),{exact:true}); mouth.articulate(pose);
       x.apply(1/hz,{near:true,distance:1});
       mouth.apply(1/hz,{talk:1,viewer:target.clone().add(offset),root:actor});
       actor.updateMatrixWorld(true);
       if(!capture)return;
       const {admitted,articulated,voiced}=x.snapshot();
       return {...snap(target,offset),jaw:mouth.state().open,admitted,articulated,voiced};
     };
   };
 },{id,hz:src.hz,camAngle:Number(process.env.ANGLE||.21),camDistance:Number(process.env.DIST||.268),camUp:Number(process.env.UP||.002)});
 for (const side of ['before','after']){
   fs.mkdirSync(side,{recursive:true});
   await page.evaluate(()=>window.start());
   for(const sample of src.samples){
     const shot=await page.evaluate(([pose,capture])=>window.draw(pose,capture),[sample[side],!test||sample.frame===251]);
     if(!shot)continue;
     const {pic,...stats}=shot;
     assert(Math.abs(stats.jaw-sample[side][0])<.0001);
     meta.frames.push({frame:sample.frame,t:sample.t,side,...stats});
     if(sample.frame===251)console.log(side,sample.frame,JSON.stringify(stats));
     fs.writeFileSync(side+'/'+sample.frame+'.png',Buffer.from(pic,'base64'));
   }
 }
 fs.writeFileSync('metadata.json',JSON.stringify(meta,null,1)+'\n');
}finally {await browser.close();}
