// Overlay only the two temporary source copies, leaving the checkout read-only.
import {registerHooks} from 'node:module';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const overrides=new Map();
for(const name of ['human-hair-dynamics.js','human-hair.js']){
 const key=pathToFileURL(process.cwd()+'/renderers/web/js/'+name).href;
 overrides.set(key,readFileSync(process.env.PROBE_OVERLAY+'/renderers/web/js/'+name,'utf8'));
}
registerHooks({load(url,context,next){
 if(overrides.has(url))return {format:'module',source:overrides.get(url),shortCircuit:true};
 return next(url,context);
}});
