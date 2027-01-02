#!/usr/bin/env node
// node garret-access.mjs /path/to/before/chicago/4d /path/to/after/chicago/4d [output.svg]
// Node only. Both generators run from their own checkout, using each checkout's 1871 data.
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';

const [before, after, output = 'garret-access.svg'] = process.argv.slice(2);
if (!before || !after) throw new Error('Expected before and after chicago/4d directories and an optional output SVG');
const cases = [
  'sanborn_s6_t0914',
  'curve_0265_r_070',
  'core_0096_024_s_04',
  'core_0224_012_n_02',
  'core_0654_005_s_09',
  'core_0157_014_s_14',
  'core_0598_021_n_12',
];

// Merge adjacent like-coloured runs for compact SVG. The stair footprint appears on
// two levels, so draw its profile once and measure the rest on the top level alone.
function bands(bake, layer, seen, stair) {
  const { rows, columns, cell, x0, z0 } = bake;
  const spans = [], floorRooms = new Set();
  const state = i => layer.kind[i] !== 1 || stair.has(i) ? 0 : seen[i] ? 1 : 2;
  let last = new Map();
  for (let j = 0; j < rows; j++) {
    const line = new Map();
    for (let i = 0; i < columns;) {
      const a = j * columns + i, k = state(a);
      let end = i + 1;
      while (end < columns && state(j * columns + end) === k) end++;
      if (k === 1) {
        for (let c = a; c < j * columns + end; c++) floorRooms.add(bake.rooms[layer.room[c]]);
      }
      if (k) {
        const key = [k, i, end].join('/');
        const span = last.get(key) ?? { k, a: [x0 + i * cell, z0 + j * cell] };
        span.b = [x0 + end * cell, z0 + (j + 1) * cell];
        if (!last.has(key)) spans.push(span);
        line.set(key, span);
      }
      i = end;
    }
    last = line;
  }
  return { spans, floorRooms };
}

async function survey(dir) {
  const load = name => import(pathToFileURL(resolve(dir, 'interiors/lib', name + '.mjs')));
  const read = file => JSON.parse(readFileSync(resolve(dir, file), 'utf8'));
  const shop = await load('generate'), house = await load('house'), W = await load('walk');
  const { formOf } = await load('exterior');
  const { templates } = read('data/context/1871/kit.json');
  const { buildings } = read('data/context/1871.json');
  const library = read('interiors/library/rooms-1871.json');
  return cases.map(key => {
    const id = 'context1871_' + key;
    const b = buildings.find(b => b.id === id), t = templates.find(t => t.id === b.kit);
    const form = formOf(t, b);
    const g = (shop.plans(t) ? shop.generatePlan : house.generateHousePlan)(b, t, library);
    assert.ok(g.ok, id);
    const { plan } = g;
    const bake = W.bakeWalk(plan, { template: form });
    assert.ok(bake.doors.length, id);
    const reach = W.reach(bake), layer = bake.layers.at(-1);
    const rooms = plan.rooms.filter(r => r.level === layer.level);
    assert.deepEqual(rooms.map(r => r.id), ['r1', 'r2'], id);
    const door = plan.portals.find(p => p.kind === 'doorway' && rooms.every(r => p.rooms.includes(r.id)));
    const flight = bake.flights.find(f => f.to === layer.key);
    const stair = plan.stairs.find(s => s.id === flight.id);
    const { spans, floorRooms } = bands(bake, layer, reach.seen.get(layer.key), new Set(flight.cells));
    const reached = rooms.filter(r => reach.rooms.has(r.id)).map(r => r.id);
    assert.deepEqual(floorRooms, new Set(reached), id + ' needs a route onto room floor beyond the stairs');
    console.log(id, reached.join(' '));
    return { key, kit: b.kit, rooms: rooms.map(({ id, polygon }) => ({ id, polygon })), reached,
      profile: flight.profile, stair: stair.polygon, walls: layer.walls, door: door.edge, spans,
      cell: bake.cell, headroom: W.HEADROOM_M };
  });
}

const old = await survey(before), current = await survey(after);
const ink = '#1a3242', quiet = '#51636d', teal = '#087267', accessible = '#55bfae';
const chalk = '#fcfbf7', sand = '#e7e4d9', rust = '#af442f', gold = '#db8410';
const names = { frame_shop: 'Frame shop', timber_house: 'Timber house', brick_cottage: 'Brick cottage', timber_hip: 'Hip-roofed house' };
const width = 1440, height = 1776, margin = 48;
const svg = [`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"
  viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="title desc">
<title id="title">Chicago 1871 • Garret access from the street</title>
<desc id="desc">Floor plans for seven buildings. A relocated doorway in a shop and reversed stairs in six houses connect both garret rooms in every building. Hatched areas beyond the stairs remain isolated.</desc>
<defs>
  <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse">
    <rect width="8" height="8" fill="#f6b59d"/>
    <path d="M-1 1l2 -2 M0 8l8 -8 M7 9l2 -2" stroke="#c0563e" stroke-width="1.5"/>
  </pattern>
</defs>
<rect width="100%" height="100%" fill="${chalk}"/>`];
const fmt = n => +n.toFixed(2);
function text(x, y, label, size, color = ink, weight = 400, anchor = 'start', family = 'sans-serif', spacing = 0) {
  svg.push(`<text x="${fmt(x)}" y="${fmt(y)}" font-family="${family}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}" letter-spacing="${spacing}" fill="${color}">${label}</text>`);
}
function line(a, b, color, size, extra = '') {
  svg.push(`<path d="M${a.map(fmt)}L${b.map(fmt)}" stroke="${color}" stroke-width="${size}" ${extra}/>`);
}
function rect(x, y, w, h, fill, extra = '') {
  svg.push(`<rect x="${fmt(x)}" y="${fmt(y)}" width="${fmt(w)}" height="${fmt(h)}" fill="${fill}" ${extra}/>`);
}
const rule = (y, color = '#c5ccc6', size = 1.5) => line([margin, y], [width - margin, y], color, size);
function bounds(points) {
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}
function stairBox(x, y, w, h, dir, steps) {
  rect(x, y, w, h, '#fffaee', `stroke="${ink}" stroke-width="1.8"`);
  for (let i = 1; i < steps; i++) {
    const sx = x + w * i / steps;
    line([sx, y], [sx, y + h], '#8b9ca3', 1.1);
  }
  const start = x + (dir === 1 ? 0.1 : 0.9) * w, mid = y + h / 2, end = x + w - (start - x);
  const head = Math.min(11, h * 0.58), side = end - head * dir;
  line([start, mid], [side, mid], chalk, 6.5);
  line([start, mid], [side, mid], ink, 3.7);
  svg.push(`<path d="M${fmt(end)},${fmt(mid)}L${fmt(side)},${fmt(mid - head * 0.62)}v${fmt(head * 1.24)}Z" fill="${ink}"/>`);
}
function floor(s, cx, cy, maxW, maxH) {
  const turn = !s.profile.alongX;
  const rotate = ([x, z]) => turn ? [z, -x] : [x, z];
  const [left, top, right, bottom] = bounds(s.rooms.flatMap(r => r.polygon).map(rotate));
  const scale = Math.min(maxW / (right - left), maxH / (bottom - top));
  const point = p => {
    const [x, y] = rotate(p);
    return [cx + scale * (x - (left + right) / 2), cy + scale * (y - (top + bottom) / 2)];
  };
  svg.push(`<g><title>${s.key} • Reached ${s.reached.join(' and ')}</title>`);
  for (const r of s.rooms) {
    svg.push(`<polygon points="${r.polygon.map(p => point(p).map(fmt)).join(' ')}" fill="${sand}"/>`);
  }
  for (const k of [1, 2]) {
    const d = s.spans.filter(a => a.k === k).map(span => {
      const [x, y, X, Y] = bounds([point(span.a), point(span.b)]).map(fmt);
      return `M${x} ${y}H${X}V${Y}H${x}Z`;
    }).join('');
    if (d) svg.push(`<path d="${d}" fill="${k === 1 ? accessible : 'url(#hatch)'}"/>`);
  }
  for (const [a, b] of s.walls) line(point(a), point(b), ink, 2.7, 'stroke-linecap="square"');
  const [sx, sy, sX, sY] = bounds(s.stair.map(point));
  stairBox(sx, sy, sX - sx, sY - sy, s.profile.dir, s.profile.risers - 1);
  line(point(s.door[0]), point(s.door[1]), '#fff8de', 7);
  line(point(s.door[0]), point(s.door[1]), gold, 4.3, 'stroke-dasharray="4 2"');
  for (const r of s.rooms) {
    const [x, y, X, Y] = bounds(r.polygon.map(point));
    const ty = turn ? y + Math.min(22, (Y - y) * 0.26) : r.id === 'r1' ? y + 39 : Y - 27;
    text((x + X) / 2, ty, r.id.toUpperCase(), 16, ink, 700, 'middle');
  }
  svg.push('</g>');
}
const totalRooms = old.flatMap(s => s.rooms).length;
const summary = entries => entries.flatMap(s => s.reached).length + ' of ' + totalRooms + ' rooms';
const left = 564, right = 1128;
text(48, 52, 'CHICAGO   /   1871', 21, teal, 700, 'start', 'sans-serif', 3.2);
text(1392, 52, 'INTERIORS     /     T-4950', 18, quiet, 700, 'end', 'sans-serif', 2);
rule(72, ink, 3);
text(48, 145, 'Garret access from the street', 63, ink, 700, 'start', 'serif');
text(48, 191, 'The shop doorway moved past the stairwell. In six houses, the stairs now rise toward the doorway.', 25, ink);
text(48, 227, 'Both rooms are reachable in every garret. Some floor beyond the stairs remains cut off.', 25, ink);
for (const [x, color, name] of [[48, accessible, 'Reachable floor'], [306, 'url(#hatch)', 'Isolated floor'], [550, sand, 'Insufficient clearance'], [1224, chalk, 'Doorway']]) {
  if (name === 'Doorway') line([x, 277], [x + 38, 277], gold, 5, 'stroke-dasharray="5 3"');
  else rect(x, 266, 38, 22, color);
  text(x + 51, 285, name, 21, ink, 500);
}
stairBox(878, 266, 64, 22, 1, 10);
text(955, 285, 'Direction of ascent', 21, ink, 500);
rule(315);
text(48, 364, 'Building', 25, quiet, 700);
for (const [x, title, entries, color] of [[left, 'Before', old, rust], [right, 'After', current, teal]]) {
  text(x - 264, 364, title, 29, ink, 700);
  text(x + 264, 364, summary(entries), 26, color, 700, 'end');
}
rule(386, ink, 2);
let y = 386;
for (let i = 0; i < cases.length; i++) {
  const a = old[i], b = current[i], h = i === 0 ? 280 : 163;
  assert.deepEqual(a.rooms, b.rooms);
  assert.equal(a.reached.length, 1);
  assert.equal(b.reached.length, 2);
  assert.equal(a.cell, b.cell);
  assert.equal(a.headroom, b.headroom);
  if (i === 0) assert.notDeepEqual(a.door, b.door);
  else assert.equal(a.profile.dir, -b.profile.dir);
  const cy = y + h / 2;
  const gained = b.reached.find(r => !a.reached.includes(r)).toUpperCase();
  text(48, cy - 22, names[b.kit], 24, ink, 700);
  text(48, cy + 8, a.key, 18, quiet, 400, 'start', 'monospace');
  text(48, cy + 43, gained + ' now reached', 20, teal, 700);
  floor(a, left, cy, 525, h - 36);
  floor(b, right, cy, 525, h - 36);
  y += h;
  rule(y, i === cases.length - 1 ? ink : '#c5ccc6', i === cases.length - 1 ? 2 : 1.5);
}
text(48, y + 44, 'A room counts when a route from a street door reaches a floor cell inside that room, beyond the stair treads.', 22, ink, 500);
text(48, y + 81, `Unfurnished plans   •   W.reach   •   ${old[0].cell * 100} cm grid   •   ${old[0].headroom} m headroom   •   Each pair shares a scale   •   ID prefix context1871_`, 19, quiet);
svg.push('</svg>');
writeFileSync(output, svg.join('\n') + '\n');
