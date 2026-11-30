import { register } from 'node:module';
import { writeFileSync } from 'node:fs';
const root = '/workspace/work/flora-shrubs/chicago/4d';
const vendor = `file://${root}/renderers/web/vendor/three-0.185.1/`;
register(`data:text/javascript,${encodeURIComponent(`export function resolve(s,c,next) {
  if(s==='three')return {url:'${vendor}three.module.js',shortCircuit:true};
  if(s.startsWith('three/addons/'))return {url:'${vendor}addons/'+s.slice(13),shortCircuit:true};
  return next(s,c);
}`)}`, import.meta.url);
const { YARD_PLANTS } = await import(`file://${root}/renderers/web/js/front-yards.js`);
const modules = {
  before: await import('file:///workspace/scratch/flora-shrubs-3930/baseline-js/tree-model.js'),
  after: await import(`file://${root}/renderers/web/js/tree-model.js`),
};
const rows = [];
for (const [version, model] of Object.entries(modules)) {
  for (const key of ['globe', 'arborvitae', 'column', 'standard']) {
    const spec = { ...YARD_PLANTS[key], form: 'yard_shrub',
      ...(key === 'globe' ? { h: [1.08, 1.08], crownW: [1.19, 1.19] } : {}) };
    for (const seed of [1, 29, 3866, 3930]) {
      const levels = [];
      for (const [lod, options] of [['near', {}], ['near', { fullSprays: true }], ['mid', {}], ['far', {}]]) {
        const t = model.buildTreeTemplate(spec, seed, lod, options), sk = t.skeleton;
        let outer = 0, nodes = 0;
        for (const branch of sk.branches) for (const p of branch.pts) {
          if (p[1] <= sk.baseY + sk.crownH * .12) continue;
          nodes++;
          if (Math.hypot(p[0] - sk.off[0], p[2] - sk.off[2]) > sk.envR(p) * .85 + 1e-6) outer++;
        }
        for (const g of [t.wood, t.leaves]) g.computeBoundingBox();
        const bytes = g => Object.values(g.attributes).reduce((n, a) => n + a.array.byteLength, 0) + g.index.array.byteLength;
        levels.push({ lod, options, branches: sk.branches.length, clumps: sk.clumps.length,
          outer, nodes, woodTriangles: t.wood.index.count / 3, leafTriangles: t.leaves.index.count / 3,
          bytes: bytes(t.wood) + bytes(t.leaves), woodBounds: t.wood.boundingBox, leafBounds: t.leaves.boundingBox });
        t.wood.dispose(); t.leaves.dispose();
      }
      rows.push({ version, key, seed, levels });
    }
  }
}
writeFileSync('/workspace/scratch/flora-shrubs-3930/template-stats.json', JSON.stringify(rows, null, 2));
console.log(JSON.stringify(rows.filter(r => r.seed === 3866).map(r => ({ version: r.version, key: r.key,
  levels: r.levels.map(({lod, options, branches, clumps, outer, nodes, woodTriangles, leafTriangles, bytes}) =>
    ({lod, options, branches, clumps, outer, nodes, woodTriangles, leafTriangles, bytes})) })), null, 2));
