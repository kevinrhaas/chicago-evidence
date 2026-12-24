import { createRequire } from 'node:module';import fs from 'node:fs';
const { chromium }=createRequire('<repo>/chicago/4d/tools/x.mjs')('playwright');
const b=await chromium.launch({headless:false,args:['--ignore-gpu-blocklist','--use-angle=metal']});const p=await (await b.newContext({viewport:{width:1280,height:800},deviceScaleFactor:2})).newPage();p.setDefaultTimeout(150000);
const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto('https://dev.chicago.polecat.live/4d/dev/walk/index.html?year=1871');await p.waitForFunction(()=>window.__chicago4d?.ready);await p.waitForFunction(()=>window.__chicago4d.welcome?.state==='welcome');await p.click('#welcome-after-fire');await p.waitForSelector('.after-fire');
const rows=[];for(let s=0;s<40;s++){rows.push(await p.evaluate(()=>{const a=__chicago4d,l=a.crowd.sample(300),q=m=>{const n=l.filter(x=>x.d<m);return{whole:n.filter(x=>x.walker==='shown').length,waiting:n.filter(x=>x.walker==='waiting'&&x.wm>.5).length,coarse:n.filter(x=>!x.walker&&x.wm>.5).length}};return{m10:q(10),m20:q(20),town:a.humans.actors.filter(x=>x.distance<20&&x.body&&!x.indoors).length}}));await p.waitForTimeout(1000);}
for(const i of [0,5,10,20,30,39])console.log(i,JSON.stringify(rows[i]));
const l=rows.slice(-20),av=(m,k)=>(l.reduce((n,r)=>n+r[m][k],0)/l.length).toFixed(1);for(const m of['m10','m20'])console.log(m,'last 20 s: whole',av(m,'whole'),'waiting',av(m,'waiting'),'coarse',av(m,'coarse'));
await p.screenshot({path:S_OUT(),type:'jpeg',quality:88});function S_OUT(){return process.argv[2]}
fs.writeFileSync(process.argv[2].replace('.jpg','.json'),JSON.stringify(rows));console.log('errors',errs.length);await b.close();
