#!/usr/bin/env node
/**
 * T-4950. Compare street access in 24 hash-selected plans per 1871 kit.
 * Run with Node from anywhere, pointing to two checkouts (or their chicago/4d directories).
 *   node compare24.mjs --all /path/to/before /path/to/after > walk.jsonl
 *   node compare24.mjs --split /path/to/before /path/to/after > split.jsonl
 * Optional --reuse-other=walk.jsonl rechecks 4+ storey shops and retains all
 * other kits from a full comparison of the same pair before a shop-only change.
 * Sampling follows tools/test_interiors_walk.mjs. Both versions use the same original
 * kit, row and library data. Each planner's own walk module bakes its unfurnished plan.
 * A failure that persists is reported separately from any regression.
 */
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const args = process.argv.slice(2);
const source = args.find((s) => s.startsWith('--reuse-other='))?.slice('--reuse-other='.length);
const keep = source ? fs.readFileSync(source, 'utf8').trim().split('\n').map((s) => JSON.parse(s)).filter((s) => s.id) : [];
const dirs = args.filter((s) => !s.startsWith('--'));
if (dirs.length !== 2 || args.some((s) => s.startsWith('--') && !s.startsWith('--reuse-other=') && !['--all', '--split'].includes(s))) {
  throw new Error('Usage: node compare24.mjs [--all | --split] BEFORE AFTER');
}
const [before, after] = dirs.map((dir) => fs.existsSync(path.resolve(dir, 'chicago/4d/interiors/lib'))
  ? path.resolve(dir, 'chicago/4d') : path.resolve(dir));
const splitOnly = args.includes('--split');
const perKit = 24;
const read = (file) => JSON.parse(fs.readFileSync(path.join(before, file), 'utf8'));
const kit = read('data/context/1871/kit.json');
const library = read('interiors/library/rooms-1871.json');
const context = read('data/context/1871.json');
const buildings = context.buildings ?? context;
const report = (result) => console.log(JSON.stringify(result));

async function load(dir) {
  const module = (name) => import(pathToFileURL(path.join(dir, 'interiors/lib', name + '.mjs')));
  const shop = await module('generate'), house = await module('house'), works = await module('works');
  const { formOf, idShare } = await module('exterior');
  const W = await module('walk');
  function generate(row, t) {
    if (shop.plans(t)) return shop.generatePlan(row, t, library);
    if (house.plans(t)) return house.generateHousePlan(row, t, library);
    if (works.plans(t)) return works.generateWorksPlan(row, t, library);
    throw new Error('No planner for ' + t.id);
  }
  function check(result, row, t) {
    if (!result.ok) return ['plan failed', ...(result.errors ?? [])];
    const plan = result.plan;
    const bake = W.bakeWalk(plan, { template: formOf(t, row) });
    const rc = W.reach(bake);
    const issues = [
      ...plan.rooms.filter((r) => !rc.rooms.has(r.id)).map((r) => 'room ' + r.id),
      ...plan.stairs.filter((s) => !rc.flights.has(s.id)).map((s) => 'flight ' + s.id),
      ...bake.notes,
    ];
    if (!bake.doors.length) issues.push('no street door');
    if (!rc.rooms.size) issues.push('no accessible room');
    for (const L of bake.layers) {
      for (let c = 0; c < L.kind.length; c++) {
        if (L.kind[c] === 1 && L.ceil[c] - L.h[c] < W.HEADROOM_M - 1e-6) {
          issues.push('low headroom ' + L.key);
          break;
        }
      }
    }
    return issues;
  }
  return { idShare, generate, check };
}

const old = await load(before), next = await load(after);
const counts = { sampled: 0, skipped: 0, split: 0, compared: 0, changed: 0, oldLost: 0, newLost: 0, regressions: 0 };
function record(row) {
  counts.sampled++;
  if (row.split) counts.split++;
  counts.compared++;
  if (row.changed) counts.changed++;
  if (row.from.length) counts.oldLost++;
  if (row.to.length) counts.newLost++;
  if (row.worse.length) counts.regressions++;
  report(row);
}
for (const t of kit.templates) {
  const rows = buildings.filter((b) => b.kit === t.id).sort((a, b) => old.idShare(a.id) - old.idShare(b.id));
  if (source && !(t.shop && t.storeys >= 4)) {
    const previous = keep.filter((s) => s.kit === t.id);
    if (previous.length !== perKit || previous.some((s, i) => s.id !== rows[i].id || s.i !== i + 1)) {
      throw new Error('Different source sample for ' + t.id);
    }
    for (const row of previous) record(row);
    report({ done: t.id, ...counts });
    continue;
  }
  let n = 0;
  for (const row of rows) {
    if (n === perKit) break;
    const a = old.generate(row, t);
    if (!a.ok) { counts.skipped++; continue; }
    n++;
    const split = a.plan.rooms.some((r) => r.id === 'r2');
    if (splitOnly && !split) { counts.sampled++; continue; }
    const b = next.generate(row, t);
    const changed = !isDeepStrictEqual(a.plan, b.plan);
    const from = old.check(a, row, t);
    const to = next.check(b, row, t);
    const worse = to.filter((s) => !from.includes(s));
    for (const group of ['rooms', 'stairs']) {
      for (const item of a.plan[group]) {
        if (!b.plan?.[group].some((other) => item.id === other.id)) worse.push('removed ' + item.id);
      }
    }
    record({ kit: t.id, i: n, id: row.id, split, changed, from, to, worse });
  }
  if (n !== perKit) throw new Error('Not enough plans in kit ' + t.id);
  report({ done: t.id, ...counts });
}
report({ total: counts });
if (counts.regressions) process.exitCode = 1;
