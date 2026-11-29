import assert from 'node:assert/strict';
import { register } from 'node:module';
import { pathToFileURL } from 'node:url';
const app='/workspace/work/living-flora-form/chicago/4d/';
const vendor=pathToFileURL(app+'renderers/web/vendor/three-0.185.1/').href;
register('data:text/javascript,'+encodeURIComponent(`export function resolve(s,c,next){if(s==='three')return {url:'${vendor}three.module.js',shortCircuit:true};return next(s,c)}`),import.meta.url);
const old=await import('./living-flora-form-baseline-tree-model.mjs');
const next=await import(pathToFileURL(app+'renderers/web/js/tree-model.js'));
function same(a,b,label){for(const part of ['wood','leaves']){assert.deepEqual(Object.keys(a[part].attributes),Object.keys(b[part].attributes),label);for(const key of Object.keys(a[part].attributes)) assert.deepEqual(a[part].attributes[key].array,b[part].attributes[key].array,label+' '+part+' '+key);assert.deepEqual(a[part].index.array,b[part].index.array,label+' '+part+' indices');} for(const t of [a,b]){t.wood.dispose();t.leaves.dispose();}}
let cases=0;
for(const id of Object.keys(old.ARCH)) for(const lod of ['near','mid','far','distant']) for(const coarse of [false,true]) {
 const spec={speciesId:id,arch:id,form:'open',h:[8,8],crownW:[5,5]};
 const opts={coarse,fullSprays:!coarse&&lod==='near'};
 same(old.buildTreeTemplate(spec,3866,lod,opts),next.buildTreeTemplate(spec,3866,lod,{...opts,season:{name:'summer',date:'1835-07-01'}}),id+' '+lod+' '+coarse);cases++;
}
for(const habit of ['curtain','trunk']) for(const lod of ['near','mid','far','distant']){
 const spec={speciesId:habit==='curtain'?'vitis_riparia':'parthenocissus_quinquefolia',form:'vine_drape',habit,h:[8,8],leaf:'heart',berries:{season:'summer',rgb:[77,91,41],size_m:[.06,.12],height_frac:.6}};
 same(old.buildTreeTemplate(spec,3866,lod),next.buildTreeTemplate(spec,3866,lod,{season:{name:'summer',date:'1835-07-01'}}),habit+' '+lod);cases++;
}
console.log(`PASS ${cases} source-to-source summer geometry comparisons: every ARCH habit, four LODs, ordinary/coarse and full sprays, draping grape/creeper wood and leaves all byte-identical to Dev465e`);
