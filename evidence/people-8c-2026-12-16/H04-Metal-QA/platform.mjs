import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { join } from 'node:path';
const require = createRequire(import.meta.url);
let lib;
try { lib = require(join(execFileSync('npm',['root','-g'],{encoding:'utf8'}).trim(),'playwright')); } catch { lib = require('playwright'); }
export const { chromium } = lib;
export async function open(mode='metal',width=1280,height=800){
  const args=['--window-position=60,75','--window-size='+width+','+(height+120)];
  if (mode==='metal') args.push('--use-gl=angle','--use-angle=metal');
  if (mode==='software') args.push('--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader');
  const browser = await chromium.launch({executablePath:chromium.executablePath(),headless:false,args});
  try {
    const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:2});
    const cdp=await page.context().newCDPSession(page);
    const {windowId}=await cdp.send('Browser.getWindowForTarget');
    await cdp.send('Browser.setWindowBounds',{windowId,bounds:{left:60,top:75}});
    await page.bringToFront();
    const bs = await browser.newBrowserCDPSession();
    const {gpu} = await bs.send('SystemInfo.getInfo');
    const meta={mode,args,chromium:browser.version(),window:(await cdp.send('Browser.getWindowForTarget')).bounds,
      compositor:gpu.featureStatus,renderer:gpu.auxAttributes?.glRenderer};
    return {browser,page,meta};
  } catch(e){await browser.close();throw e;}
}
export function frameStats(d){
 const ms=[...d].sort((a,b)=>a-b);
 const p=n=>ms[Math.max(0,Math.ceil(n*ms.length)-1)];
 return {intervals:d.length,elapsedMs:d.reduce((x,y)=>x+y,0),hz:d.length*1000/d.reduce((x,y)=>x+y,0),medianMs:p(.5),p95Ms:p(.95),p99Ms:p(.99),worstMs:p(1),under10Ms:d.filter(n=>n<10).length,over20Ms:d.filter(n=>n>20).length,over50Ms:d.filter(n=>n>50).length};
}
export function surface(){
 const canvas=document.getElementById('view');
 const gl=canvas.getContext('webgl2');
 if(!gl) throw Error('WebGL2 unavailable');
 const ext=gl.getExtension('WEBGL_debug_renderer_info');
 return {webglRenderer:ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),devicePixelRatio,
   visibility:document.visibilityState, focused:document.hasFocus(),screen:[screen.width,screen.height],position:[screenX,screenY],viewport:[innerWidth,innerHeight],drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],timerQuery:!!gl.getExtension('EXT_disjoint_timer_query_webgl2')};
}
