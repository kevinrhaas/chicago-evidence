const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process'),assert=require('node:assert/strict');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
module.exports=async({people=['dorothy','alice'],resume=false}={})=>{
 await eyeReady;const c=JSON.parse(fs.readFileSync('work/eye-realism/postmerge-capture-candidate.json')),tree=cp.execFileSync('git',['write-tree'],{encoding:'utf8'}).trim();assert.equal(tree,c.tree);
 for(const [file,hash]of Object.entries(c.source_modules))assert.equal(eyeModuleHashes[path.basename(file)],hash);
 const out=path.resolve('work/eye-realism/postmerge-native-eyes');fs.mkdirSync(out,{recursive:true});const records=[];
 for(const key of people){
  const id=key==='dorothy'?'pa1904_stirling_william_r_c1900_dorothy_sterling':key==='alice'?'pa1904_stirling_william_r_c1900_alice_m_sterling':'pa1904_grey_mrs_w_l';
  await eyePage.setViewportSize({width:1280,height:800});await eyeFind(id,1);
  for(const [state,blinkRange]of [['open',null],['mid-blink',[.45,.6]],['closed',[.97,1]]]){
   const label=key+'-'+state,dest=path.join(out,label+'.png');
   if(resume&&fs.existsSync(dest+'.json')){const r=JSON.parse(fs.readFileSync(dest+'.json'));if(r.sourceTree===tree&&r.sha256===sha(fs.readFileSync(dest))){records.push(r);continue;}}
   const file=await eyeCapture({p:eyePage,ids:{[label]:id},key:label,frame:'eyes',lod:1,settle:true,blinkRange});const meta=JSON.parse(fs.readFileSync(file+'.json'));assert.equal(meta.personId,id);if(key!=='sarah'){assert.equal(meta.photoId,null);assert(meta.likenessRecord?.endsWith(id+'.json'));}
   if(blinkRange)assert(meta.naturalBlink>=blinkRange[0]&&meta.naturalBlink<=blinkRange[1]);else assert.equal(meta.naturalBlink,0);
   if(key!=='sarah')for(const suffix of ['skin','front']){const name=id+'_'+suffix+'.jpg';assert.equal(eyeAssetHashes[name],c.skin_assets['assets/humans/web/likeness/'+name]);}
   fs.copyFileSync(file,dest);const r={...meta,file:path.basename(dest),sourceTree:tree,modules:eyeModuleHashes,assets:eyeAssetHashes,viewport:eyePage.viewportSize(),sha256:sha(fs.readFileSync(dest)),errors:[...eyeErrors],diagnostic:'Native life animation advanced to the stated blink range; no forced eye morph or material override.'};assert.deepEqual(r.errors,[]);fs.writeFileSync(dest+'.json',JSON.stringify(r,null,2)+'\n');records.push(r);console.log('LID_APP_VIEW',label,meta.naturalBlink);
  }
 }
 fs.writeFileSync(path.join(out,'receipt-'+people.join('-')+'.json'),JSON.stringify({sourceTree:tree,records,hardware:'Actual published app on Chromium SwiftShader; not physical GPU timing',errors:eyeErrors},null,2)+'\n');return records.length;
};
