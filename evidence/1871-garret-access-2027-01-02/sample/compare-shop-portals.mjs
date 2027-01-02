#!/usr/bin/env node
// node compare-shop-portals.mjs BEFORE AFTER (both arguments are repository roots)
import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual as same } from 'node:util';

const [before, after] = process.argv.slice(2).map((p) => fs.existsSync(path.resolve(p, 'chicago/4d/interiors/lib'))
  ? path.resolve(p, 'chicago/4d') : path.resolve(p));
if (!before || !after) throw new Error('Usage: node compare-shop-portals.mjs BEFORE AFTER');
const load = (dir) => import(pathToFileURL(path.join(dir, 'interiors/lib/generate.mjs')));
const old = await load(before), next = await load(after);
const read = (p) => JSON.parse(fs.readFileSync(path.join(before, p), 'utf8'));
const kit = read('data/context/1871/kit.json'), library = read('interiors/library/rooms-1871.json');
const context = read('data/context/1871.json');
const exterior = (plan) => plan.portals.filter((p) => p.rooms.includes('outside')).map(({ id, ...p }) => p);
const interior = (plan) => plan.portals.filter((p) => !p.rooms.includes('outside'));
// Preserve each flight's identity, rise count, climb direction, width and position across
// the hall. Report changes to tread depth, total run, and landings along the hall below.
const dims = (plan) => plan.stairs.map(({ polygon, tread_m, ...stair }) => ({
  ...stair, x: polygon.map(([x]) => x),
}));
const zRange = (stair) => {
  const zs = stair.polygon.map((p) => p[1]);
  return [Math.min(...zs), Math.max(...zs)];
};
for (const id of ['context1871_core_0033_001_s_r04', 'context1871_core_0164_004_n_r04']) {
  const row = (context.buildings ?? context).find((b) => b.id === id);
  const t = kit.templates.find((t) => t.id === row.kit);
  const a = old.generatePlan(row, t, library).plan, b = next.generatePlan(row, t, library).plan;
  assert.deepEqual(a.rooms, b.rooms);
  assert.deepEqual(a.levels, b.levels);
  assert.deepEqual(dims(a), dims(b));
  const firstHall = b.rooms.find((room) => room.id === 'f1_hall');
  const [z0, z1] = zRange(firstHall);
  const details = (s) => {
    const [start, end] = zRange(s);
    return {
      risers: s.risers, tread_m: s.tread_m, width_m: s.width_m,
      z_m: [start, end], hall_gaps_m: [start - z0, z1 - end].map((v) => +v.toFixed(3)),
    };
  };
  assert.deepEqual(exterior(a), exterior(b)); // generated ordinal ids can shift
  const removed = interior(a).filter((p) => !interior(b).some((q) => same(p.rooms, q.rooms)));
  const added = interior(b).filter((p) => !interior(a).some((q) => same(p.rooms, q.rooms)));
  const changed = interior(a).flatMap((p) => {
    const q = interior(b).find((q) => same(p.rooms, q.rooms));
    if (!q || (p.kind === q.kind && same(p.edge, q.edge))) return [];
    return [{ rooms: p.rooms, from: [p.kind, p.edge], to: [q.kind, q.edge] }];
  });
  console.log(JSON.stringify({
    id, roomsPreserved: b.rooms.length, flightsPreserved: b.stairs.length, exteriorPreserved: exterior(b).length,
    flights: b.stairs.map((s, i) => ({ id: s.id, from: details(a.stairs[i]), to: details(s) })),
    interiorBefore: interior(a).length, interiorAfter: interior(b).length, removed, added, changed,
  }));
}
