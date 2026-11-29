const fs=require('node:fs');
module.exports=async function capture({p,ids,key,frame='face',side=0,angle=null,settle=true,lod=1,blinkRange=null}){
 const result=await p.evaluate(async({id,frame,side,angle,settle,lod,blinkRange})=>{
  const THREE=await import('three');
  const skin=await import('./js/human-skin.js');
  const a=window.__chicago4d,x=a.humans.get(id);
  if(!x?.body||x.personId!==id)throw Error('Wrong or missing town actor');
  x.root.updateMatrixWorld(true);
  const base=x.root.getWorldPosition(new THREE.Vector3());
  const eyeFrame=frame==='face'||frame==='eyes';
  const eyes=['eye_l','eye_r'].map(n=>x.root.getObjectByName(n)).filter(Boolean);
  let centre=eyeFrame&&eyes.length?eyes.reduce((v,e)=>v.add(e.getWorldPosition(new THREE.Vector3())),new THREE.Vector3()).multiplyScalar(1/eyes.length).add(new THREE.Vector3(0,frame==='eyes'?0:-.025,0)):(frame==='bodice'&&eyes.length?eyes.reduce((v,e)=>v.add(e.getWorldPosition(new THREE.Vector3())),new THREE.Vector3()).multiplyScalar(1/eyes.length).add(new THREE.Vector3(0,-.36,0)):base.clone().add(new THREE.Vector3(0,.87,0)));
  const forward=new THREE.Vector3(0,0,1).applyQuaternion(x.root.getWorldQuaternion(new THREE.Quaternion())).normalize();
  const distance=frame==='eyes'?.85:frame==='face'?.85:frame==='bodice'?1.55:3.5;
  const forwardDistance=angle===null?distance:distance*Math.cos(angle*Math.PI/180),sideDistance=angle===null?side:distance*Math.sin(angle*Math.PI/180);
  a.camera.fov=frame==='eyes'?10:frame==='face'?32:36;
  a.camera.near=.06;
  a.camera.position.copy(centre).addScaledVector(forward,forwardDistance);
  a.camera.position.addScaledVector(new THREE.Vector3(1,0,0).applyQuaternion(x.root.getWorldQuaternion(new THREE.Quaternion())),sideDistance);
  if(!eyeFrame)a.camera.position.y+=.1;
  a.camera.lookAt(centre);a.camera.updateProjectionMatrix();a.camera.updateMatrixWorld();
  a.world.follow(a.camera.position);a.world.aim(a.camera);a.terrain.updateGroundReach(a.camera.position);
  a.humans.update(0,a.camera,a.walker.state,0);
  await x.setLod(lod);
  x.path=null;x.setState('standing');
  a.humans.update(0,a.camera,a.walker.state,0);
  // Let the actor's native gaze settle at the portrait camera after the door walk.
  // A frozen pose aimed at the old, higher stoop camera looks upward in a close-up.
  const neutralGazeForTurnaround=angle!==null&&angle!==0;
  for(let pass=0;pass<((settle||neutralGazeForTurnaround)?2:0);pass++){
   x.life?.attend?.(neutralGazeForTurnaround?centre.clone().addScaledVector(forward,3):a.camera.position.clone(),10);
   for(let i=0;i<60;i++)x.update(.05,a.camera.position,.05);
   x.root.updateMatrixWorld(true);
   if(eyeFrame&&eyes.length){
    centre=eyes.reduce((v,e)=>v.add(e.getWorldPosition(new THREE.Vector3())),new THREE.Vector3()).multiplyScalar(1/eyes.length).add(new THREE.Vector3(0,frame==='eyes'?0:-.025,0));
    a.camera.position.copy(centre).addScaledVector(forward,forwardDistance);
    a.camera.position.addScaledVector(new THREE.Vector3(1,0,0).applyQuaternion(x.root.getWorldQuaternion(new THREE.Quaternion())),sideDistance);
    a.camera.lookAt(centre);a.camera.updateMatrixWorld();
   }
  }
  // Choose a native frame between blinks for an eye-placement review. Advance
  // the same life/face animation; never force an eyelid morph or replace eyes.
  const blinkNow=()=>x.life?.bound?x.life.blink:(x.blinkClock%4<.15?1:0);
  if(blinkRange){
   for(let i=0;i<1600&&!(blinkNow()>=blinkRange[0]&&blinkNow()<=blinkRange[1]);i++)x.update(.01,a.camera.position,.01);
   if(!(blinkNow()>=blinkRange[0]&&blinkNow()<=blinkRange[1]))throw Error('No native blink in requested diagnostic range');
  }else for(let i=0;i<24&&blinkNow()>.001;i++)x.update(.025,a.camera.position,.025);
  // Read the uniforms actually uploaded for this actor, immediately after its
  // native skin draw. No material re-dressing, shader override or colour edit.
  const skinReads=new Map(),restoreSkinHooks=[];
  x.root.traverse(node=>{
   if(!node.isSkinnedMesh||![].concat(node.material??[]).some(m=>m?.isMeshStandardMaterial&&/^skin($|__)/.test(m.name)))return;
   const prior=node.onAfterRender;
   node.onAfterRender=function(...args){
    prior?.apply(this,args);
    const renderer=args[0],material=args[4];
    if(!material?.isMeshStandardMaterial||!/^skin($|__)/.test(material.name))return;
    const program=renderer.properties.get(material).currentProgram?.program,gl=renderer.getContext();
    if(!program||!gl.isProgram(program))return;
    const value=name=>{const loc=gl.getUniformLocation(program,name);if(loc===null)return null;const v=gl.getUniform(program,loc);return ArrayBuffer.isView(v)?Array.from(v):v;};
    skinReads.set(material.uuid,{material:material.name,bodyTone:value('chiFaceLibTone'),even:value('chiSkinEven'),diffuse:value('diffuse'),emissive:material.emissive.toArray(),programKey:material.customProgramCacheKey()});
   };
   restoreSkinHooks.push(()=>{node.onAfterRender=prior;});
  });
  const neighbors=a.humans.actors.filter(other=>other!==x).map(other=>[other.root,other.root.visible]);
  for(const[root]of neighbors)root.visible=false;
  try{
  // One native upload draw, await the actual photo/skin queues, then the final
  // native draw. The actor and camera are frozen; no temporal postprocess is used.
  for(let f=0;f<1;f++){window.__appRender(a.scene3d,a.camera);await new Promise(r=>setTimeout(r,40));await skin.photoFacePagesReady();await skin.likenessSheetsReady();}
  window.__appRender(a.scene3d,a.camera);
  window.__lastCapturedSkinUniforms={person:id,photoId:x.body.scene.userData.chiPhotoFace?.id??null,referenceTone:x.body.scene.userData.chiPhotoFace?.tone_rgb??null,monochrome:!!x.body.scene.userData.chiPhotoFace?.historical?.monochrome,ownSkinSheet:!!x.body.scene.userData.chiLikenessSkin,materials:[...skinReads.values()],method:'Read-only WebGL uniform observations immediately after the actor\'s native skin draw.'};
  return {png:a.renderer.domElement.toDataURL('image/png').split(',')[1],meta:{personId:id,photoId:x.body.scene.userData.chiPhotoFace?.id??null,instanceId:x.id,frame,year:a.year,detail:a.detail,lod:x.lod,position:x.position,camera:a.camera.position.toArray(),heading:x.heading,nativeGazeSettledAtCamera:settle&&!neutralGazeForTurnaround,neutralGazeForTurnaround,sideOffset:side,angleDegrees:angle,likenessRecord:x.body.scene.userData.chiLikenessSkin?.record??null,likenessMap:x.body.scene.userData.chiLikenessSkin?.map??null,naturalBlink:blinkNow(),diagnosticBlinkRange:blinkRange,restingLid:x.variation?.skin?.lid??x.variation?.photoFace?.eyes?.lid_rest??null,otherFiguresHiddenForPortrait:true,nativeRenderFrames:2,assetQueuesAwaited:true,photoPages:skin.photoFaceTextureStats(),renderer:'Actual published app renderer and scene; Chromium SwiftShader; camera framed for review'}};
  }finally{for(const restore of restoreSkinHooks)restore();for(const[root,visible]of neighbors)root.visible=visible;}
 },{id:ids[key],frame,side,angle,settle,lod,blinkRange});
 result.meta.skinUniforms=await p.evaluate(()=>window.__lastCapturedSkinUniforms);
 const captureDir=process.env.HAIR_CAPTURE_TMP||'work/historical-inapp';
 fs.mkdirSync(captureDir,{recursive:true});
 const file=`${captureDir}/${key}-in-app-${frame}.png`;
 fs.writeFileSync(file,Buffer.from(result.png,'base64'));
 fs.writeFileSync(file+'.json',JSON.stringify(result.meta,null,2)+'\n');
 console.log('CAPTURED',file,JSON.stringify(result.meta));return file;
};
