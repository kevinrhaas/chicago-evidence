// SPDX-License-Identifier: GPL-3.0-or-later
// T-4887. Exercise the real Settings → weather → flags path, including holds.
import {createRequire} from 'node:module';
import {existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const {chromium}=createRequire(import.meta.url)('playwright');
const web=new URL(process.env.CHICAGO_WEB && "file://"+process.env.CHICAGO_WEB+"/" || "../integrate/renderers/web/",import.meta.url);
const browser=await chromium.launch({executablePath:process.env.PW_EXECUTABLE||'/tmp/chromium', args:['--enable-unsafe-swiftshader']});
try {
  const page=await browser.newPage();
  await page.route('**/*', route=>{
    const {hostname,pathname:p}=new URL(route.request().url());
    if(hostname!=='localhost')return route.abort();
    if(p==='/')return route.fulfill({contentType:'text/html',body:'<script type="importmap">{"imports":{"three":"/vendor/three-0.185.1/three.module.js"}}</script>'});
    let u=new URL('.'+p,web);
    if(!u.href.startsWith(web.href)) return route.abort();
    if(!existsSync(u))u=new URL('./'+p.split('/').at(-1),import.meta.url);
    if(!existsSync(u)){console.log('Missing dependency',p);return route.abort()}
    return route.fulfill({path:fileURLToPath(u)});
  });
  await page.goto('http://localhost/');
  const stats=await page.evaluate(async()=>{
    const T=await import('three');
    const {createWeatherView}=await import('/js/weather-view.js');
    const {createFlags}=await import('/js/flags.js');
    const {resolveStreetRealism}=await import('/js/street-realism.js');
    window.__chicago4d={streetRealism:resolveStreetRealism(new URLSearchParams(),{eligible:true,detail:'full',touch:false,year:'1871'})};
    const renderer=new T.WebGLRenderer(), scene=new T.Scene(),world={sunDate:'1871-10-08',sunTime:'16:00'};
    const registry=new Map([['pole',{id:'pole',node:{userData:{flags:[{pattern:'us_flag_37_star',head:[0,0,12],foot:[0,0,0],radius_m:.05,fly_m:3,hoist_m:1.5}]}}}]]);
    const flags=createFlags({registry,buildings:{matrixOf:()=>new T.Matrix4()}});
    const settings={weather:'manual',weatherWind:6,weatherWindFrom:270,weatherPrecip:'none'};
    const wx=createWeatherView({scene,renderer,world,flags,settings});
    const yaw=()=>flags.group.children[0].rotation.y;
    const check=(ok,msg)=>{if(!ok)throw Error(msg)};
    wx.refresh();flags.update(1/60);check(Math.abs(yaw())<1e-9,'initial heading');
    let peak=0,maxError=0,holds=0,calms=0;
    for(let i=0;i<360;i++){
      settings.weatherWindFrom=270-i*13-170;
      settings.weatherWind=i%5===1?0:[.5,2,5,8,25][i%5];
      let was=yaw(); wx.refresh(); flags.update(0);holds++;
      check(yaw()===was,'weather refresh rotated held cloth');
      const goal=(270-wx.current.windFrom)*Math.PI/180;
      const delta=Math.atan2(Math.sin(goal-was),Math.cos(goal-was));
      const dt=[.001,.033,.018,.006,.042,.05][i%6];
      flags.update(dt);
      if(!settings.weatherWind){check(yaw()===was,'calm drift');calms++}
      const step=yaw()-was;
      check(step*delta>=-1e-12 && Math.abs(step)<=Math.abs(delta)+1e-12,'left short arc');
      const expected=delta*(1-Math.exp(-Math.min(8,settings.weatherWind)*dt));
      maxError=Math.max(maxError,Math.abs(step-expected));peak=Math.max(peak,Math.abs(step));
    }
    check(maxError<1e-5,'wrong turn response '+maxError);
    settings.weather='auto';wx.refresh();let w=wx.current;
    for(let j=0;j<900;j++) flags.update(1/60);
    let offset=yaw()-(270-w.windFrom)*Math.PI/180;
    check(Math.abs(Math.atan2(Math.sin(offset),Math.cos(offset)))<1e-5,'auto heading');
    flags.dispose();wx.dispose();renderer.dispose();
    return {holds,calms,maxError,peakDeg:peak*180/Math.PI,autoFrom:w.windFrom,autoMps:w.windMps};
  });
  console.log(JSON.stringify(stats));
}finally{await browser.close()}
