// SPDX-License-Identifier: GPL-3.0-or-later
// Run from chicago/4d on the clean build. The stock suite runs without changes
// to tracked files. Instrument its actual rider and tack right after poseRider.
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const url=pathToFileURL('tools/test_riding.mjs');
const before = process.argv.includes('--baseline');
const quick = process.argv.includes('--quick');
const handsOnly = process.argv.includes('--hands');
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
add('hooks.deregister();', `
const { fitGlove } = await import('${new URL('glove.mjs', import.meta.url)}');
const { bindRiderGrip } = await import('${new URL('rider-grip.mjs', import.meta.url)}');
const { sample, finish } = await import('${new URL('measure.mjs',import.meta.url)}');
const { tubeThrough } = await import('${new URL('../renderers/web/js/saddlery.js',url)}');
const geometry = await import('${new URL('./human_hand_geometry.mjs',url)}');
const before = ${before}, quick = ${quick};
`);
add('const pose = createRiderPose(body, actorRoot);', `
  const mount = before ? null : bindRiderGrip(THREE,pose,root,tack,tubeThrough);
  const gripRest = Object.fromEntries(Object.entries(pose.bones).map(([n,b]) => [n,b.quaternion.clone()]));
`);
add('tack.update(t.rootFrame(root, pose));', `
      mount?.pose(1); mount?.route();
      sample({THREE,geometry,pose,rest:gripRest,root,tack,skinned,asset,yt,k,pace,w,quick});
`);
add('gait.dispose(); root.remove(actorRoot);', `
  mount?.release();
  for(const [n,b] of Object.entries(pose.bones)) if(/^(thumb|index|middle|ring|pinky)_/.test(n)) assert(b.quaternion.equals(gripRest[n]),'release restored '+n);
`);
add('const skinned = []; body.traverse(n => { if (n.isSkinnedMesh) skinned.push(n); });', `
  if (!before && !process.env.NO_FIT) for(const m of skinned)fitGlove(m,THREE);
`);
if (quick || handsOnly) {
  if(process.env.CAST) add("  const human = humans[asset];"," if (!new RegExp(process.env.CAST).test(asset)) continue;");
  // Focused hand diagnostics keep the authentic gait, rider and tack.
  // Exclude unrelated dress and horse assertions in this mode only.
  const a = src.indexOf('      // Aside, the side saddle');
  const b = src.indexOf('  gait.dispose(); root.remove(actorRoot);', a);
  if(a<0 || b<0) throw Error('Unexpected fixture loops');
  src=src.slice(0,a)+(quick ? '      break;\n    }\n    break;\n  }\n' : '    }\n  }\n')+src.slice(b);
  src=src.slice(0,src.indexOf('console.log(report.join('));
}
src += '\nfinish(before);\n';
try { await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')); }
catch(e){ console.error(e.message, String(e.stack).replace(/data:text[^)\s]+/g,'(fixture)').slice(0,500));process.exitCode=1; }
