#!/usr/bin/env node
// Run after compare.mjs, supplying the same two checkouts and output directory.
// node portals.mjs <baseline/chicago/4d> <updated/chicago/4d> [output directory]
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [before, after, output = '.'] = process.argv.slice(2);
if (!before || !after) throw new Error('Supply both chicago/4d directories');
const read = (root, file) => JSON.parse(readFileSync(resolve(root, file), 'utf8'));
const report = read(output, 'summary.json');
const hash = path => createHash('sha256').update(readFileSync(path)).digest('hex');

async function generator(root, expected) {
  const path = resolve(root, 'interiors/lib/generate.mjs');
  assert.equal(hash(path), expected, 'Run compare.mjs again after any planner change');
  const { generatePlan } = await import(pathToFileURL(path));
  const { buildings } = read(root, 'data/context/1871.json');
  const { templates } = read(root, 'data/context/1871/kit.json');
  const library = read(root, 'interiors/library/rooms-1871.json');
  return id => {
    const building = buildings.find(b => b.id === id);
    const template = templates.find(t => t.id === building.kit);
    const { ok, plan } = generatePlan(building, template, library);
    assert.ok(ok, id);
    return plan;
  };
}

// Compare the physical opening and adjoining rooms, ignoring ID renumbering and leaf states.
const portals = plan => plan.portals.map(({ kind, edge, rooms }) => JSON.stringify({ kind, edge, rooms }));
const minus = (a, b) => a.filter(key => !b.includes(key)).map(key => JSON.parse(key));
const otherConnections = (a, b) => a.filter(p => !b.some(q => p.rooms.join('/') === q.rooms.join('/')));
const rounded = n => +n.toFixed(3);

// A hall doorway should not share a positive-length segment with a stair footprint.
// These shop plans use axis-aligned stairs and doors.
function overlaps(plan) {
  return plan.portals.flatMap(({ kind, edge, rooms }) => {
    if (kind !== 'doorway' || !rooms.some(id => id.endsWith('_hall'))) return [];
    const axis = edge[0][0] === edge[1][0] ? 1 : 0;
    const fixed = edge[0][1 - axis], run = edge.map(p => p[axis]);
    return plan.stairs.filter(s => {
      if (!rooms.includes(s.from.room) && !rooms.includes(s.to.room)) return false;
      const box = s.polygon.map(p => p[axis]), sides = s.polygon.map(p => p[1 - axis]);
      const shared = Math.min(Math.max(...box), Math.max(...run)) - Math.max(Math.min(...box), Math.min(...run));
      return fixed >= Math.min(...sides) - 0.001 && fixed <= Math.max(...sides) + 0.001 && shared > 0.001;
    }).map(s => rooms.join('/') + ' on ' + s.id);
  });
}

const A = await generator(before, report.before.hash), B = await generator(after, report.after.hash);
const result = report.changed.map(({ id, kit }) => {
  const a = A(id), b = B(id), old = portals(a), fresh = portals(b);
  const removed = minus(old, fresh), added = minus(fresh, old);
  const oldHits = overlaps(a), hits = overlaps(b);
  const shifted = b.stairs.flatMap(s => {
    const t = a.stairs.find(t => t.id === s.id);
    if (JSON.stringify(s) === JSON.stringify(t)) return [];
    const z = stair => stair.polygon.map(p => p[1]);
    return [{ id: s.id, lowShiftM: rounded(Math.min(...z(s)) - Math.min(...z(t))),
      highShiftM: rounded(Math.max(...z(s)) - Math.max(...z(t))),
      oldTreadM: t.tread_m, treadM: s.tread_m, oldRisers: t.risers, risers: s.risers }];
  });
  const lostConnections = otherConnections(removed, added), newConnections = otherConnections(added, removed);
  return { id, kit, shifted, removed, added, lostConnections, newConnections, oldHits, hits,
    newHits: hits.filter(k => !oldHits.includes(k)) };
});
for (const [root, expected] of [[before, report.before.hash], [after, report.after.hash]]) {
  assert.equal(hash(resolve(root, 'interiors/lib/generate.mjs')), expected, 'Planner changed during audit');
}
writeFileSync(resolve(output, 'portals.json'), JSON.stringify(result, null, 2) + '\n');
for (const r of result) {
  console.log(r.id, r.shifted.map(x => x.id).join(' '), r.removed.length, 'old portal edges',
    r.added.length, 'new portal edges', r.lostConnections.length, 'lost connections',
    r.newConnections.length, 'new connections', r.hits.length, 'doorway overlaps');
}
