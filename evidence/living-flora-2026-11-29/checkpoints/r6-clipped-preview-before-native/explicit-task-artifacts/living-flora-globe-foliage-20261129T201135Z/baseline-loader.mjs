import { register } from 'node:module';
register('data:text/javascript,'+encodeURIComponent(`export function resolve(s,c,next){if(s.endsWith('/tree-model.js'))return {url:'file:///workspace/work/living-flora-globe-foliage-20261129T201135Z/tree-model.js',shortCircuit:true};return next(s,c);}`),import.meta.url);
