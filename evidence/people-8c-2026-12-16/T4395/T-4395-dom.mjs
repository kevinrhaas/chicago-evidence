// SPDX-License-Identifier: GPL-3.0-or-later
// From chicago/4d with Node 22. Install jsdom@20.0.3 in dom-env beside this file.
// Uses the real Inspect, real reading table and the exact smoke check. No browser or GPU.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
const require=createRequire(new URL('./dom-env/package.json',import.meta.url));
const {JSDOM}=require('jsdom');
const {window}=new JSDOM('<!doctype html><main id="nav-app-inspect"></main>',{url:'https://fixture.invalid/'});
const {document}=window;
const host=document.querySelector('main');
const read=p=>fs.readFileSync(p,'utf8');
const load=p=>import(pathToFileURL(process.cwd()+'/renderers/web/js/'+p));
const view=await load('apps/inspect-view.js'), reading=await load('reading-level.js');
const id='glessner_house',summary=JSON.parse(read('data/summaries/'+id+'.json'));
const sidecar=JSON.parse(read('data/sidecars/1904/'+id+'.json'));
const entries=JSON.parse(read('data/reading/1904.json')).entries;
const ctx={selected:id,scene:{id:'1904'},actions:{
  record:()=>({sidecar}),inspectSummaries:()=>({summaries:{[id]:summary}}),
  // The first-child plate needs a local stand-in. No resource loading is enabled.
  pictures:()=>({image_store:{base_url:'https://fixture.invalid/'},
    by_structure:{[id]:[{held:{f:'plate.jpg'},rights:'public domain'}]}}),
}};
window.__chicago4d={pick:key=>assert.equal(key,id),navigator:{select:async()=>{},dock(){}},popup:{close(){}}};
const page={evaluate:async(fn,...args)=>fn(...args)};
function smoke(source) {
 const start=source.indexOf('const inspectRecord = await page.evaluate(async (id) => {',source.indexOf('// T-2638. Inspect\'s front page on the building that has a summary record'));
 const end=source.indexOf('// T-2639.',start);
 assert(start>0&&end>start);
 const run=new vm.Script('(async()=>{'+source.slice(start,end)+'})()');
 return async()=>{
   let result;
   const check=(key,ok,info)=>{assert.match(key,/T-2638/);result={ok,info}};
   await run.runInNewContext({window,document,page,innerWidth:1280,label:'CPU',check,setTimeout});
   assert(result);return result;
 };
}
const baseline='1a7578552a19cba1e7f0944cecf029571adcc681';
const before=smoke(execFileSync('git',['show',baseline+':chicago/4d/tools/smoke_renderer.mjs'],{encoding:'utf8',maxBuffer:16*1024*1024}));
const after=smoke(read('tools/smoke_renderer.mjs'));
let count=0;
async function test(name,expect,pass=after){
 const got=await pass();
 assert.equal(got.ok,expect,name+' '+got.info);
 console.log('PASS',expect?'accept':'reject',name);count++;
}
await view.mount(host,ctx);
await test('baseline without the table',true,before);
await test('before reading levels arrive',true);
const remove=reading.addTable(entries);
const article=()=>host.querySelector('.insp-page');
const ageRow=()=>article().querySelector('.reading-tabs');
assert.deepEqual([...ageRow().querySelectorAll('.reading-tab')].map(b=>b.dataset.readingAge),['8-10','11-13']);
await test('baseline fails after reading levels arrive',false,before);
await test('after asynchronous table registration',true);
await view.shown(host,ctx);
await test('redrawn with levels already loaded',true);
const original=article();
for(const [name,mutate] of [
 ['unrelated DIV in the same slot',(_,row)=>row.replaceWith(document.createElement('div'))],
 ['valid selector before the name',(p,row)=>p.querySelector('.insp-name').before(row)],
 ['valid selector after chips',(p,row)=>p.querySelector('.insp-chips').after(row)],
 ['duplicate row',(_,row)=>row.after(row.cloneNode(true))],
 ['extra DIV beside valid row',(_,row)=>row.after(document.createElement('div'))],
 ['missing tablist role',(_,row)=>row.removeAttribute('role')],
 ['wrong tablist role',(_,row)=>row.setAttribute('role','navigation')],
 ['missing label',(_,row)=>row.firstElementChild.remove()],
 ['one tab only',(_,row)=>row.lastElementChild.remove()],
 ['malformed button role',(_,row,b)=>b.setAttribute('role','link')],
 ['wrong button type',(_,row,b)=>b.type='submit'],
 ['wrong age marker',(_,row,b)=>delete b.dataset.readingAge],
 ['duplicate ages',(_,row,b)=>b.dataset.readingAge=row.lastElementChild.dataset.readingAge],
 ['missing selected state',(_,row,b)=>b.removeAttribute('aria-selected')],
 ['two selected tabs',(_,row)=>row.querySelectorAll('button').forEach(b=>b.setAttribute('aria-selected','true'))],
 ['no selected tab',(_,row)=>row.querySelectorAll('button').forEach(b=>b.setAttribute('aria-selected','false'))],
 ['selection disagrees with article',(p,row,b)=>p.dataset.readingAge=b.dataset.readingAge],
 ['missing active age',p=>delete p.dataset.readingAge],
 ['extra child in selector',(_,row)=>row.append(document.createElement('div'))],
 ['changed M7 order',p=>p.querySelector('.insp-key').after(p.querySelector('.insp-summary'))],
 ['missing confidence dot',p=>p.querySelector('.insp-chip .fact-dot').remove()],
 ['duplicate address',p=>p.querySelector('.insp-summary').append(summary.address)],
 ['wrong section heading',p=>p.querySelector('.insp-sec .insp-h').textContent='Other'],
 ['wrong summary',p=>p.querySelector('.insp-summary').textContent='Other'],
 ['missing confidence meter',p=>p.querySelector('.insp-meter').remove()],
 ['fallback marker',p=>p.dataset.source='fallback'],
]){
 const cloned=original.cloneNode(true);original.replaceWith(cloned);
 const row=ageRow();mutate(cloned,row,row.querySelector('button'));
 await test(name,false);cloned.replaceWith(original);
}
remove();await test('reading levels removed',true);view.unmount(host);window.close();
console.log(count+' CPU checks passed. Both arrival orders verified on the actual 1904 summary and reading table.');
