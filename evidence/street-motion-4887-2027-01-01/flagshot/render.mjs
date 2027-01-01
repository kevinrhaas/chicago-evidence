// SPDX-License-Identifier: GPL-3.0-or-later
// T-4887. Reuse the study staff and light from tools/test_flag_cloth.mjs.
import { createRequire } from 'node:module';
import { mkdir, writeFile } from 'node:fs/promises';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir=new URL('./',import.meta.url);
const web = new URL('../flagfix/renderers/web/', dir);
const base = new URL('../base/renderers/web/js/flags.js',dir);
const browser = await chromium.launch({executablePath:process.env.PW_EXECUTABLE || '/tmp/chromium',args:['--enable-unsafe-swiftshader']});
try {
  for (const side of ['before','after']) await mkdir(new URL(side+'/',dir),{recursive:true});
  const page = await browser.newPage(), errors=[];
  page.on('pageerror', e=>errors.push(e.message));
  page.on('console', m=>{if (m.type()==='error') errors.push(m.text());});
  await page.route('**/*', route=>{
    const {hostname,pathname}=new URL(route.request().url());
    if (hostname!=='localhost') return route.abort();
    if (pathname==='/') return route.fulfill({contentType:'text/html',body:'<script type="importmap">{"imports":{"three":"/vendor/three-0.185.1/three.module.js"}}</script>'});
    const file=new URL('.'+pathname,web);
    if (!file.href.startsWith(web.href)) return route.abort();
    return route.fulfill({ path:decodeURIComponent((pathname==='/js/before.js'?base:file).pathname) });
  });
  await page.goto('http://localhost/');
  await page.evaluate(async ()=>{
    const T=await import('three');
    const {createConfidenceView}=await import('/js/confidence.js');
    const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
    renderer.setSize(864,520,false);
    renderer.toneMapping = T.ACESFilmicToneMapping;
    const sky = document.createElement('canvas');
    sky.width = 2;
    sky.height = 256;
    const ctx = sky.getContext('2d'), wash = ctx.createLinearGradient(0,0,0,256);
    wash.addColorStop(0, '#557faa');
    wash.addColorStop(1, '#afcade');
    ctx.fillStyle = wash;
    ctx.fillRect(0,0,2,256);
    const scene = new T.Scene();
    scene.background = new T.CanvasTexture(sky);
    scene.background.colorSpace = T.SRGBColorSpace;
    const pole = new T.Mesh(new T.CylinderGeometry(0.06,0.10,10,16), new T.MeshStandardMaterial({color:0x9c815f}));
    pole.position.y = -5;
    const key = new T.DirectionalLight(0xffe4ba, 3.85);
    key.position.set(-1.25,3,3);
    scene.add(pole, key, new T.HemisphereLight(0xdaecff,0x887a67,1.68));
    const camera = new T.PerspectiveCamera(31,864/520,.1,50);
    camera.position.set(2.72,-3.15,5.94);
    camera.lookAt(1.31,-1.62,-.24);
    const id='study-staff', buildings={
      matrixOf:()=>new T.Matrix4(),
      instanceBounds:()=>({[id]:{min:[-.1,-10,-.1],max:[.1,0,.1]}}),
    };
    const registry=new Map([[id,{id,sidecar:{attributes:{flag:'us_flag_24_star',flag_flying:true}}}]]);
    window.__chicago4d={streetRealism:{flagCloth:true, sharedGusts:true}};
    const flags={};
    for (const side of ['before','after']) {
      const mod=await import(side==='before'?'/js/before.js':'/js/flags.js');
      const f=flags[side]=mod.createFlags({ registry, buildings, confidence:createConfidenceView() });
      if (f.drawn.length!==1) throw Error('expected one study flag');
      f.setWind({mps:5,fromDeg:270});
      f.update(1);
      scene.add(f.group);
    }
    const start=flags.before.group.children[0].rotation.y;
    window.draw=(i,side,picture)=>{
      const f=flags[side];
      if (i===15) f.setWind({mps:5,fromDeg:206});
      if (i>0) f.update(1/30);
      const degrees=T.MathUtils.radToDeg(f.group.children[0].rotation.y-start);
      if (!picture) return {degrees};
      for (const [key,v] of Object.entries(flags)) v.group.visible=key===side;
      renderer.render(scene,camera);
      return {degrees,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,image:renderer.domElement.toDataURL().split(',')[1]};
    };
  });
  const rows=[];
  for(let frame=0;frame<90;frame++){
    const row={frame},picture=!process.env.PREVIEW||[0,15,19,63].includes(frame);
    let before;
    for (const side of ['before','after']) {
      const out=await page.evaluate(args=>window.draw(...args),[frame,side,picture]);
      row[side]=+out.degrees.toFixed(6);
      if (!picture) continue;
      if(side==='before') before=out;
      else {
        assert.equal(out.calls,before.calls);
        assert.equal(out.triangles,before.triangles);
        if(frame<15) assert.ok(out.image===before.image);
      }
      await writeFile(new URL(side+'/'+frame+'.png',dir),Buffer.from(out.image,'base64'));
    }
    rows.push(row);
  }
  assert.deepEqual(errors,[]);
  assert.equal(rows[15].before,64);
  assert.ok(0<rows[15].after&&rows[15].after<rows[15].before);
  await writeFile(new URL('frames.json',dir),JSON.stringify({rows},null,2)+'\n');
  console.log([0,14,15,16,19,25,35,63,89].map(i=>rows[i]));
} finally {await browser.close()}
