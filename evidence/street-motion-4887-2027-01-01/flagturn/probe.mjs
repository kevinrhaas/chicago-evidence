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
    if(!existsSync(u))u=new URL('../windqa/'+p.split('/').at(-1),import.meta.url);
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
    wx.refresh();flags.update(0);
    const initial=yaw();
    settings.weatherWindFrom=180;settings.weatherWind=0; wx.refresh();flags.update(0);
    const pausedCalm=yaw();
    settings.weatherWindFrom=150;settings.weatherWind=5; wx.refresh();flags.update(0);
    const pausedWind=yaw();
    flags.update(1/30);
    const firstTurn=yaw();
    flags.dispose();wx.dispose();renderer.dispose();
    return {initial, pausedCalm, pausedWind, firstTurn};
  });
  console.log(JSON.stringify(Object.fromEntries(Object.entries(stats).map(([k,v])=>[k,v*180/Math.PI]))));
  if(stats.pausedWind!==stats.initial || stats.pausedCalm!==stats.initial || stats.firstTurn<=stats.initial || stats.firstTurn>Math.PI/6) throw Error('flag jumps before first running frame');
}finally{await browser.close()}
