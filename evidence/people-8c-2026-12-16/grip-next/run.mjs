// SPDX-License-Identifier: GPL-3.0-or-later
// From chicago/4d, reuse the exact riding fixture setup and replace only its
// test loop in memory. Neither the source GLBs nor tracked files are changed.
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const url=pathToFileURL('tools/test_riding.mjs');
let src=fs.readFileSync(url,'utf8').replace(/^#!.*\n/,'').replaceAll('import.meta.url',JSON.stringify(url.href))
  .replace(/import\('([.][^']+)'\)/g, (_, path)=>'import('+JSON.stringify(new URL(path,url).href)+')');
function add(anchor, text){
  if(src.split(anchor).length !== 2) throw Error('Unexpected fixture source at '+anchor);
  src = src.replace(anchor,()=>anchor+text);
}
const live = fs.readFileSync(new URL('../renderers/web/js/riding.js',url),'utf8');
if (!/r\.pose\.apply\(\{ \.\.\.t\.world\(b\.root\)[^\n]+\n\s*b\.tack\.update\(t\.rootFrame\(b\.root, r\.pose\)\)/.test(live)) throw Error('Recheck the current mounted rider update');
if (process.env.LOD && !/^[0-3]$/.test(process.env.LOD)) throw Error('Expected an integer LOD from 0 to 3');
if (process.env.LOD) add("const config = JSON.parse(read('data/transport/riding/saddle_horses.json'));", "config.rider.lod = "+Number(process.env.LOD)+";");
add("const THREE = await import(vendor + 'three.module.js');", `
const { coverGlovedHandsSteps } = await import('${new URL('../renderers/web/js/human-hands.js',url)}');
`);
add('hooks.deregister();', `
const { simulate } = await import('${new URL('motion.mjs', import.meta.url)}');
const { tubeThrough } = await import('${new URL('../renderers/web/js/saddlery.js',url)}');
const geometry = await import('${new URL('./human_hand_geometry.mjs',url)}');
const visited = new Set();
`);
add('  const human = humans[asset];',`
  if(process.env.CAST && !new RegExp(process.env.CAST).test(asset)) continue;
  if(process.env.UNIQUE && visited.has(asset)) continue;
  visited.add(asset);
`);
const a=src.indexOf('  let worstFoot = 0'), b=src.indexOf('  gait.dispose(); root.remove(actorRoot);',a);
if(a<0 || b<0) throw Error('Unexpected fixture loops');
src=src.slice(0,a)+`
  simulate({THREE,geometry,body,coverGlovedHandsSteps,pose,root,tack,skinned,asset,yt,y,side,gait,riding,config,saddleTargets,tubeThrough});
`+src.slice(b,src.indexOf('console.log(report.join('));
try { await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')); }
catch(e){ console.error(e.message, String(e.stack).replace(/data:text[^)\s]+/g,'(fixture)').slice(0,500));process.exitCode=1; }
