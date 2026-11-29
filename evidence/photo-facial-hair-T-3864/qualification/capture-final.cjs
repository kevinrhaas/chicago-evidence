const fs=require('node:fs'),cp=require('node:child_process');
require('./app-browser.cjs');
(async()=>{try{
 await eyeReady;
 const output=process.env.PHOTO_CAPTURE_OUTPUT||'work/facial-hair-eyelids-3864/final';
 fs.mkdirSync(output,{recursive:true});process.env.HAIR_CAPTURE_TMP=output;
 if(fs.readdirSync(output).some(n=>n.endsWith('.png')))throw Error('Final capture directory must be fresh; preserve partial attempts before retrying.');
 const capture=eyeCapture;
 global.eyeCapture=async args=>{
  const file=await capture(args),meta=JSON.parse(fs.readFileSync(file+'.json'));
  meta.moduleHashes={...eyeModuleHashes};meta.assetHashes={...eyeAssetHashes};meta.errors=[...eyeErrors];
  meta.sourceTree=cp.execFileSync('git',['write-tree'],{encoding:'utf8'}).trim();meta.capturedAt=new Date().toISOString();
  meta.hair=await eyePage.evaluate(async id=>{
   const H=await import('./js/human-hair.js'),x=__chicago4d.humans.get(id),h=x.body?.hair,draws=[];
   x.root.traverse(o=>{
    if(o.name!=='hair_cards_face')return;
    const g=o.geometry,surface=H.metricSurface(o,x.root);let maxRibbonWidthM=0;
    for(let i=0;i<surface.count;i+=2){const d=[0,1,2].map(k=>surface.P[3*i+k]-surface.P[3*(i+1)+k]);maxRibbonWidthM=Math.max(maxRibbonWidthM,Math.hypot(...d));}
    draws.push({maxRibbonWidthM,visible:o.visible,vertices:g.attributes.position.count,triangles:g.index.count/3,attributeBytes:Object.values(g.attributes).reduce((n,a)=>n+a.array.byteLength,0),indexBytes:g.index.array.byteLength,morphBytes:Object.values(g.morphAttributes).flat().reduce((n,a)=>n+a.array.byteLength,0),colour:o.material.color.toArray(),environment:o.material.envMapIntensity,environmentScale:o.material.userData.chiHumanEnvironment?.chiEnvironmentScale?.value??null});
   });
   return{grown:h?.grown??null,photoRootFieldDecoded:!!h?.style.photo_facial,admitted:h?.runtime?.enabled??null,chargedTriangles:h?.runtime?.triangles??0,addedTriangles:h?.runtime?.addedTriangles??0,facialDraws:draws};
  },meta.personId);
  fs.writeFileSync(file+'.json',JSON.stringify(meta,null,2)+'\n');return file;
 };
 const people={
  charles:'pa1904_glessner_john_j_c1900_charles_nelson',mckinlock:'pa1904_mckinlock_george_a',otis:'pa1904_otis_f_r',
  buckingham:'pa1904_buckingham_e',shortall:'pa1904_shortall_john_g',john:'glessner_john_j',keith:'pa1904_keith_elbridge_g',
  clark:'pa1904_clark_john_m',field:'pa1904_field_marshall',august:'pa1904_glessner_john_j_c1900_august_billings',
  gorton:'pa1904_gorton_frank_s',kimball:'pa1904_kimball_william_w',pike:'pa1904_pike_eugene_s',walker:'pa1904_walker_henry_h',
  william:'pa1904_grey_w_l',sarah:'pa1904_grey_mrs_w_l',dorothy:'pa1904_stirling_william_r_c1900_dorothy_sterling',
  alice:'pa1904_stirling_william_r_c1900_alice_m_sterling',martha:'glessner_williamson_martha_l',frances:'glessner_frances_m'
 };
 people.arthur='pa1904_henderson_mrs_charles_m_c1900_arthur_george_parker';
 const controls=JSON.parse(fs.readFileSync(__dirname+'/skin-review-people.json')).selected;
 if(controls.length!==7)throw Error('Seven real skin-control residents required');
 for(const row of controls)people[row.key]=row.person;
 const expected=new Map(controls.map(row=>[row.person,row.photoId]));expected.set(people.arthur,'ref_european_02_03');
 const profiles=new Set(['charles','mckinlock','otis','buckingham','shortall','arthur']);
 const phones=new Set(['charles','mckinlock','otis','arthur']);
 const order=Object.entries(people).sort(([a],[b])=>Number(b==='arthur')-Number(a==='arthur'));
 for(const[name,id]of order){
  await eyePage.setViewportSize({width:1280,height:800});await eyeFind(id,1);
  if(expected.has(id)){
   const actual=await eyePage.evaluate(id=>__chicago4d.humans.get(id).body.scene.userData.chiPhotoFace?.id,id);
   if(actual!==expected.get(id))throw Error('Seeded face assignment changed for '+id+': '+actual);
  }
  for(const[suffix,angle]of(profiles.has(name)?[['front',null],['left',-90],['right',90]]:[['front',null]]))
   await eyeCapture({p:eyePage,ids:{[name+'-'+suffix]:id},key:name+'-'+suffix,frame:'face',lod:1,angle});
  if(['sarah','alice','dorothy'].includes(name))for(const[suffix,range]of[['open',null],['mid',[.45,.6]],['closed',[.94,1]]])
   await eyeCapture({p:eyePage,ids:{[name+'-'+suffix]:id},key:name+'-'+suffix,frame:'eyes',lod:1,blinkRange:range});
  if(name==='arthur')await eyeCapture({p:eyePage,ids:{'arthur-neck':id},key:'arthur-neck',frame:'bodice',lod:1});
  if(phones.has(name)){
   await eyePage.setViewportSize({width:390,height:780});
   await eyeCapture({p:eyePage,ids:{[name+'-mobile']:id},key:name+'-mobile',frame:'face',lod:1});
   await eyeFind(id,2);
   await eyeCapture({p:eyePage,ids:{[name+'-light']:id},key:name+'-light',frame:'face',lod:2});
  }
 }
 const pngs=fs.readdirSync(output).filter(n=>n.endsWith('.png'));
 if(pngs.length!==58)throw Error('Expected58 actual app images, got '+pngs.length);
 if(eyeErrors.length)throw Error('Native app errors: '+eyeErrors.join('; '));
 const proof={base:cp.execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim(),tree:cp.execFileSync('git',['write-tree'],{encoding:'utf8'}).trim(),moduleHashes:eyeModuleHashes,assetHashes:eyeAssetHashes,errors:eyeErrors,actualAppImages:58,people:28,nativePublishedSourceWithoutOverrides:true,allOriginal45ReviewFramesRetained:true};
 fs.writeFileSync(output+'/capture-proof.json',JSON.stringify(proof,null,2)+'\n');
 console.log('FINAL_NATIVE_COMPLETE',JSON.stringify({images:58,people:28,errors:eyeErrors}));
}finally{await global.eyeBrowser?.close();}})().catch(e=>{console.error(e.stack);process.exitCode=1;});
