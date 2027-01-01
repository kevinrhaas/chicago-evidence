const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [dir='base',who='mary',out='tmpstage',quick='']=process.argv.slice(2);
let src=fs.readFileSync('base/tools/people_review_shots.mjs','utf8');
const rig=src.slice(src.indexOf('  await page.evaluate(() => {',src.indexOf("// The review's own lights")),src.indexOf('  return page;',src.indexOf("// The review's own lights")));
const init=eval('(async page=>{'+rig+'})');
const [asset,instance,year,lod]=who==='mary'?['reynolds_mary_1904_maid','hi_pa1904_glessner_john_j_c1900_mary_reynolds_1904',1904,1]:['potawatomi_woman_1812','hi_camp_gathering_1812_middle_012',1812,0];
(async()=>{const browser=await chromium.launch({executablePath:'/tmp/chromium',args:['--enable-unsafe-swiftshader']});
try{
const page=await browser.newPage({viewport:{width:960,height:540}});
page.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,220))});
page.on('pageerror',m=>console.log('ERROR',m.message.slice(0,240)));
await page.route('**/*',async r=>{let file=new URL(r.request().url()).pathname;if(!/^\/(tools|assets|data|renderers)\//.test(file))return r.abort();
let f=[dir+file,'base'+file,'eyeview'+file].find(x=>fs.existsSync(x));if(!f){console.log('MISSING',file);return r.fulfill({status:404,body:'missing'})}return r.fulfill({path:path.resolve(f)})});
await page.goto('http://localhost/tools/people_match_stage.html?'+new URLSearchParams({asset,instance,year,lod,w:960,h:540}),{timeout:210000});
await page.waitForFunction(()=>!!window.__stage?.ready,null,{timeout:30000});
console.log(await page.evaluate(()=>window.__stage.ready));await init(page);
console.log(await page.evaluate(()=>{let s=window.__stage;let p=s.pose({pose:'stand',at_s:2});s.review.light('daylight');return [p,!!s.actor.life?.bound]}));
fs.mkdirSync(out,{recursive:true});
for(let [label,d,test] of [['left',1,0],['right',1,1],['down',1,2],['blink',1,3],['open',3,4]]){
let o=await page.evaluate(({d,test})=>{const S=window.__stage;const shoot=()=>{S.camera.fov=d===1?12:5;S.camera.updateProjectionMatrix();let y=S.head()[1];S.shoot({distance_m:d,bearing_off_heading_deg:10,eye_m:y+.04,aim_below_head_m:-.04})};shoot();
const f=S.review.scan(s=>s&&[s.yaw_deg>9&&s.blink<.1,s.yaw_deg< -9&&s.blink<.1,s.pitch_deg< -9&&s.blink<.1,s.blink>.45&&s.blink<.9,s.blink<.05][test],[40,40,40,30,10][test]);shoot();S.review.light('eyes');return [f.t,f.timedOut||false,f.snap?.blink,f.snap?.yaw_deg,S.renderer.info.render.calls,S.renderer.info.render.triangles,S.renderer.info.memory.textures]}, {d,test});
console.log(label,o);if(!quick||label==='open')fs.writeFileSync(out+'/'+who+'-'+label+'.png',Buffer.from(await page.evaluate(()=>window.__stage.renderer.domElement.toDataURL().split(',')[1]),'base64'))
}
}finally{await browser.close()}})().catch(e=>{console.error(e.message.slice(0,550));process.exitCode=1})
