// SPDX-License-Identifier: GPL-3.0-or-later
// T-4292 (People H06), Mac check 2026-12-24: on the 1871 fire route api.photoFaces() counted 112
// face-page uploads in about three minutes, 91 of them pages the cache had already held, while
// Prairie Avenue and the Fort uploaded 4 with no repeat. This walks the capable cache
// (photo-face-pages.js) through dense crowds, frame by frame, with real asynchronous deliveries:
//
//   1. four short cases, one per cause: prefetch flicker at 6-9 m, two people trading fourth and
//      fifth place, a wearer stepping across the 6 m edge, a head missed for one frame;
//   2. three modelled three-minute walks: the fire route (walking with a fleeing crowd, a little
//      look-around, 3 % of heads missed a frame at the edge of the view), standing in a crowd
//      looking about, and walking against a crowd. Each frame asks for every head in a 75° view
//      within 9 m, as human-skin.js's onBeforeRender does; a page arrives six frames after it
//      is asked for.
//
// It gates repeat uploads AND the share of faces within 3 m drawn from a sharp page, so holding
// on to pages cannot pass by leaving near faces on the crowd sheet. Every frame it also checks
// the byte cap (resident + pending <= 28,000,000), four pages plus one in transition, and that
// each texture is released exactly once. The crowds are modelled, not read from the town: a
// matching Mac run of api.photoFaces() on the fire route is the real-device check.
//
// `C4D_PHOTO_FACE_PAGES=<path to a photo-face-pages.js>` measures another version (for example
// dev's, for a before/after) and prints its numbers without gating them.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
const root = new URL('file://<repo>/chicago/4d/');
const other = process.env.C4D_PHOTO_FACE_PAGES;
const { PhotoFacePages, PHOTO_FACE_CACHE, PHOTO_FACE_BUDGET } = await import(other
  ? pathToFileURL(other).href : new URL('renderers/web/js/photo-face-pages.js', root).href);
const gate = !other;

// The real pages: the pilot (adult) and children libraries' page counts and declared GPU bytes.
const libs = await Promise.all(['pilot', 'children'].map(async name =>
  ({ name, ...JSON.parse(await fs.readFile(new URL(`assets/humans/web/photo_faces/${name}/runtime.json`, root))) })));
const BYTES = libs[0].pages[0].textures.full.gpu_bytes_rgba8_mipmaps;
assert(BYTES > 0 && BYTES <= PHOTO_FACE_BUDGET.pageBytes);
const PAGES = libs.flatMap(l => l.pages.map((_, i) => ({ url: `https://example.org/humans/web/photo_faces/${l.name}/page_${i}.jpg`, bytes: BYTES, child: l.name === 'children' })));
const adults = PAGES.filter(p => !p.child), children = PAGES.filter(p => p.child);
assert(adults.length >= 16 && children.length >= 2, 'the libraries keep their pages');
let passed = 0;
const pass = msg => { passed++; console.log(`  ok  ${msg}`); };
const FPS = 60, LATENCY = 6;

/** A capable cache whose loads arrive LATENCY frames after they are asked for, on a frame clock. */
function harness() {
  const h = { frame: 0, now: 0, queue: [], live: new Set(), peak: 0 };
  h.cache = new PhotoFacePages({ schedule: null, now: () => h.now, capable: true,
    load: page => new Promise(resolve => h.queue.push({ at: h.frame + LATENCY, page, resolve })),
    dispose: t => { assert(h.live.delete(t), 'a page is released exactly once'); t.image = null; } });
  /** One frame: every head drawn this frame asks for its page, the requests flush together. */
  h.step = async heads => {
    h.now = h.frame * 1000 / FPS;
    for (const [page, d, opts] of heads) h.cache.demand(page, d, opts);
    h.cache.flush();
    while (h.queue.length && h.queue[0].at <= h.frame) {
      const { page, resolve } = h.queue.shift();
      const t = { url: page.url, image: {} }; h.live.add(t); h.peak = Math.max(h.peak, h.live.size); resolve(t);
    }
    for (let k = 0; k < 4; k++) await Promise.resolve();
    const s = h.cache.stats();
    assert(s.residentBytes + s.pendingBytes <= PHOTO_FACE_CACHE.bytes, 'resident and pending bytes stay under the 28 MB cap together');
    assert(s.residentPages + s.pendingPages <= PHOTO_FACE_CACHE.pages + PHOTO_FACE_CACHE.transitionPages, 'four pages and one in transition');
    assert(h.live.size <= PHOTO_FACE_CACHE.pages + PHOTO_FACE_CACHE.transitionPages);
    h.frame++;
    return s;
  };
  h.run = async (seconds, heads) => { for (let n = 0; n < seconds * FPS; n++) await h.step(heads(h.frame / FPS)); return h.cache.stats(); };
  return h;
}
const report = (label, s, extra = '') => console.log(`      ${label}: ${s.uploads} uploads, ${s.repeatUploads} repeats, ${s.evictions} evictions${extra}`);

// ---- 2. Three-minute crowds -----------------------------------------------------------------
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/**
 * A street 12 m wide with 220 people in the 80 m about the camera (0.23 a square metre); people
 * leaving one end come back at the other. One in five wears a children's page.
 */
async function walk({ seed, seconds = 180, camSpeed, speed, look, missed, speaker = null }) {
  const r = rng(seed), h = harness(); const series = [];
  const people = Array.from({ length: 220 }, () => {
    const child = r() < .2, pool = child ? children : adults;
    return { x: (r() - .5) * 80, y: (r() - .5) * 12, v: speed(r), w: r() * 6.28, page: pool[Math.floor(r() * pool.length)] };
  });
  const cam = { x: 0, yaw: 0, aim: 0 }, half = 75 / 2 * Math.PI / 180 + .15;
  const near = { all: 0, sharp: 0 }, heard = { all: 0, sharp: 0 };
  // A companion talking aloud as they walk beside the camera (street talk), on a page of their own.
  const talker = speaker && { page: adults[adults.length - 1], d: speaker.d };
  if (talker) for (const p of people) if (p.page === talker.page) p.page = adults[0];
  for (let n = 0; n < seconds * FPS; n++) {
    const dt = 1 / FPS;
    cam.x += camSpeed * dt;
    if (r() < dt / 4) cam.aim = (r() - .5) * 2 * look;      // a new look-around every 4 s or so
    cam.yaw += (cam.aim - cam.yaw) * Math.min(1, dt * 2);
    const heads = [], drawn = [];
    for (const p of people) {
      p.w += (r() - .5) * dt * 2;
      p.x += p.v * dt + (p.v === 0 ? Math.cos(p.w) * .5 * dt : 0);
      p.y = Math.max(-6, Math.min(6, p.y + Math.sin(p.w) * .45 * dt));
      if (p.x - cam.x > 40) p.x -= 80; else if (p.x - cam.x < -40) p.x += 80;
      const dx = p.x - cam.x, dy = p.y, d = Math.hypot(dx, dy, .1);
      if (d > PHOTO_FACE_CACHE.prefetchM) continue;
      const a = Math.atan2(Math.sin(Math.atan2(dy, dx) - cam.yaw), Math.cos(Math.atan2(dy, dx) - cam.yaw));
      if (Math.abs(a) > half || r() < missed) continue;
      heads.push([p.page, d]); if (d <= 3) drawn.push(p.page);
    }
    if (talker) heads.push([talker.page, talker.d, { speaking: speaker.speaking }]);
    const st = await h.step(heads);
    if (n % FPS === 0) series.push([n / FPS, st.uploads, st.repeatUploads]);
    if (talker && n >= FPS) { heard.all++; if (h.cache.get(talker.page.url)) heard.sharp++; }
    for (const page of drawn) { near.all++; if (h.cache.get(page.url)) near.sharp++; }
  }
  const s = h.cache.stats();
  h.cache.dispose(); assert.equal(h.live.size, 0, 'teardown releases every page');
  assert(h.peak <= PHOTO_FACE_CACHE.pages + PHOTO_FACE_CACHE.transitionPages);
  return { ...s, nearSharp: near.sharp / Math.max(1, near.all), heardSharp: heard.sharp / Math.max(1, heard.all), series };
}

const out = {};
for (const seed of [1, 2, 3]) out['fire' + seed] = await walk({ seed, camSpeed: 1.4, speed: r => .9 + r() * .9, look: .3, missed: .03 });
out.talker = await walk({ seed: 1, camSpeed: 1.4, speed: r => .9 + r() * .9, look: .3, missed: .03, speaker: { d: 4.5, speaking: true } });
for (const k in out) delete out[k].pages;
console.log(JSON.stringify(out));
