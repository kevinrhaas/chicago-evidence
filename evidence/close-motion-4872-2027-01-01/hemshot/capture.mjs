// SPDX-License-Identifier: GPL-3.0-or-later
// T-4872. Film the fitted-gown regression with actual textures, heading 0.
import { open } from '../capture/kit.mjs';
import { writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('.', import.meta.url)));
const pilot = process.env.PILOT;
const { browser, page } = await open();
const ticks = Array.from({ length: 17 }, (_, i) => [5 * i + 1, 5 * i + 2]).flat();
const metadata = { asset:'glessner_frances_m_1904', lod:1, clip:'idle', heading:0, acceleration_m_s2:1, rows:ticks.map(tick=>({tick,ms:tick*1000/120})) };
try {
  await page.evaluate(async ({asset,lod})=>{
    const {clone} = await import('three/addons/utils/SkeletonUtils.js');
    const pass = async f => import('/renderers/web/js/'+f);
    const PASSES = [
      (await pass('human-collar.js')).dressCollars, (await pass('human-seat.js')).easeSeats, (await pass('human-coat.js')).fitCoats,
      (await pass('human-sleeve.js')).fitSleeves, (await pass('human-tailor-1835.js')).tailor1835, (await pass('human-regulars.js')).fitRegulars,
      (await pass('human-frockcoat.js')).fitFrockCoat, (await pass('human-gown.js')).fitGown, (await pass('human-waist.js')).fitWaist,
      (await pass('human-silver.js')).engraveSilver];
    const {actor,animations} = await load(asset,lod);
    for (const f of PASSES) f(actor);
    let last = null;
    window.start = async side=>{
      if(last) { last.sk.dispose(); scene.remove(last.root); }
      const {createHumanSkirt,skirtMeshes} = await import((side === 'after'?'/local/hemfix':'')+'/renderers/web/js/human-skirt.js');
      const figure = clone(actor);
      figure.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});
      const root = new T.Group();root.position.set(4,.3,-7);root.add(figure);scene.add(root);
      const mixer = new T.AnimationMixer(figure);
      mixer.clipAction(animations.find(a=>a.name==='idle')).play();
      mixer.update(0);root.updateMatrixWorld(true);
      const skirt = skirtMeshes(figure).skirt;
      const pos = skirt.geometry.attributes.position;
      const hip = name=>figure.getObjectByName(name).getWorldPosition(new T.Vector3());
      const hips = hip('thigh_l').add(hip('thigh_r')).multiplyScalar(.5).sub(root.position);
      const vertex = i=>skirt.getVertexPosition(i,new T.Vector3()).applyMatrix4(skirt.matrixWorld).sub(root.position);
      const yMin = Math.min(...Array.from({length:pos.count},(_,i)=>vertex(i).y));
      const front = [];
      for (let i=0;i<pos.count;i++) {
        const p=vertex(i);
        if (p.y <= yMin+.04 && Math.abs(Math.atan2(p.x-hips.x,p.z-hips.z)) <= Math.PI/9) front.push(i);
      }
      const reach=()=>front.reduce((z,i)=>z+vertex(i).z,0)/front.length;
      const start=reach(),sk=createHumanSkirt({scene:figure});
      if (!sk.binding.close || !front.length) throw Error('Fitted skirt missing');
      last={root,sk};
      let priorTick=0,prev=start;
      window.draw = (tick, render)=>{
        root.position.z=.5*(tick/120)**2;
        sk.apply((tick-priorTick)/120,{state:'walking',root});
        priorTick=tick;
        root.updateMatrixWorld(true);
        const z=reach(),metrics={travel_mm:(z-start)*1000,step_mm:(z-prev)*1000};prev=z;
        if(!render)return metrics;
        const target=root.position.clone().add(new T.Vector3(0,yMin+.055,start-.085));
        return {...metrics,...snap(target,new T.Vector3(-.79,.03,.07))};
      };
      return {start,yMin,front:front.length};
    };
  },metadata);
  for(const side of ['before','after']) {
    mkdirSync(side,{recursive:true});
    const setup=await page.evaluate(side=>start(side),side);
    console.log(side,setup);
    for(const row of metadata.rows){
      const {pic,...m}=await page.evaluate(([t,render])=>draw(t,render),[row.tick,!pilot||[1,41,42].includes(row.tick)]);
      if(pic)writeFileSync(side+'/'+row.tick+'.png',Buffer.from(pic,'base64'));
      row[side]=m;
      if([41,42].includes(row.tick))console.log(side,row.tick,m);
    }
  }
  writeFileSync(pilot?'pilot.json':'frames.json',JSON.stringify(metadata,null,2)+'\n');
} finally {await browser.close();}
