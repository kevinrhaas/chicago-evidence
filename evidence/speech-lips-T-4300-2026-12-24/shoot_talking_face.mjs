// Throwaway: matched before/after face shots of a talking head (T-4300). ROOT = a chicago/4d tree.
// node shoot.mjs <root> <outdir> <tier> <width> <height> <asset>
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
const [ROOT, OUT, TIER, W, H, ASSET] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream', '.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.ktx2': 'image/ktx2', '.wasm': 'application/wasm' };
const STATES = [['neutral', null], ['greeting', { name: 'smile', intensity: .28 }], ['smile', { name: 'smile', intensity: .8 }], ['concentration', { name: 'concentration', intensity: .8 }], ['surprise', { name: 'surprise', intensity: .7 }]];
const html = `<!doctype html><html><head><meta charset="utf-8"><link rel="icon" href="data:,"><style>body{margin:0;background:#222}</style>
<script type="importmap">{"imports":{"three":"../renderers/web/vendor/three-0.185.1/three.module.js","three/addons/":"../renderers/web/vendor/three-0.185.1/addons/"}}</script></head><body>
<script type="module">
import * as THREE from 'three';
import { createHumanLayer } from '../renderers/web/js/humans.js';
const run = window.__shot = { ready: false };
try {
  const W = ${W}, H = ${H};
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x8a8f96);
  const camera = new THREE.PerspectiveCamera(22, W / H, .02, 50);
  scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x6b5a48, 1.6));
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.4); sun.position.set(1.5, 3, 3); scene.add(sun);
  const layer = createHumanLayer({ assetBase: new URL('../assets/', location.href), tier: '${TIER}', maxTextureSize: renderer.capabilities.maxTextureSize,
    prepare: async next => { await renderer.compileAsync(next, camera, scene); } });
  scene.add(layer.group);
  const actor = layer.add({ id: 'hi_shot', person_id: 'shot_${ASSET}', contract_version: 1, scene: '1904',
    appearance: { asset_id: '${ASSET}' }, placement: { local_e: 0, local_n: 0, heading_deg: 0, anchor: 'terrain' },
    animation: { clip: 'idle', loop: true, phase: 0 }, behaviour: { state: 'standing' },
    interaction: { selectable: false, radius_m: 0, opens: 'none' }, lod: { policy: 'fixed', fixed: 0 }, display: 'shown', review_required: false,
    provenance: { grade: 'reconstructed', basis: 'T-4300 shot', liberty: null } });
  run.actor = actor;
  const update = (dt = 1 / 30) => layer.update(dt, camera, null, dt);
  const frame = () => new Promise(r => requestAnimationFrame(r));
  const until = async (test, ms = 30000) => { const t0 = performance.now(); while (!test() && performance.now() - t0 < ms) { update(0); await frame(); } return test(); };
  update(); await until(() => !!actor.body && !actor.pending && actor.actions);
  for (let i = 0; i < 6; i++) update(1 / 30);
  const head = new THREE.Vector3(); let hb = null;
  actor.root.traverse(o => { if (!hb && o.isBone && o.name === 'head') hb = o; });
  const aim = () => { actor.root.updateMatrixWorld(true); hb.getWorldPosition(head); const fwd = new THREE.Vector3(0, 0, 1).transformDirection(actor.root.matrixWorld);
    camera.position.copy(head).addScaledVector(fwd, .62).add(new THREE.Vector3(.12, .02, 0)); camera.lookAt(head.x, head.y + .005, head.z); camera.updateMatrixWorld(true); };
  run.shots = [];
  run.shoot = async (key, emo, frames, step) => {
    aim();
    actor.setEmotion?.('neutral', { transition_s: 0 }); actor.emotion.clear({ transition_s: 0 });
    if (emo) actor.setEmotion(emo.name, { intensity: emo.intensity, transition_s: 0, hold_s: 1e9 });
    actor.actions.setTalk(true);
    const mouth = actor.actions.mouth;
    let t = 0;
    const level = () => Math.max(0, .55 + .45 * Math.sin(t * 9.3) * Math.sin(t * 2.1 + .4));
    for (let i = 0; i < 30; i++) { mouth.say(level()); update(1 / 30); t += 1 / 30; }
    await until(() => actor.emotion.admitted || !actor.emotion.snapshot().near || t < 0, 8000);
    for (let i = 0; i < 6; i++) { mouth.say(level()); update(1 / 30); t += 1 / 30; await frame(); }
    const out = [];
    for (let f = 0; f < frames; f++) {
      for (let k = 0; k < step; k++) { mouth.say(level()); update(1 / 30); t += 1 / 30; }
      aim(); renderer.render(scene, camera);
      out.push({ img: renderer.domElement.toDataURL('image/jpeg', .9), jaw: mouth.snapshot().jaw_deg, lips: mouth.lips ? { ...mouth.lips } : null, emotion: actor.emotion.snapshot().articulated, admitted: actor.emotion.admitted });
    }
    actor.actions.setTalk(false); mouth.say(null);
    return out;
  };
  run.ready = true;
} catch (e) { run.error = e.stack ?? String(e); run.ready = true; }
</script></body></html>`;
const server = createServer(async (req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (p === '/tools/shot.html') return res.writeHead(200, { 'content-type': 'text/html' }).end(html);
  const file = path.join(ROOT, p);
  try { res.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream' }).end(await readFile(file)); } catch { res.writeHead(404).end(); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const require = createRequire(import.meta.url);
const { chromium } = await import(path.join(process.env.NODE_PATH, 'playwright', 'index.js')).then(m => m.default ?? m);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: +W, height: +H } });
page.on('pageerror', e => console.error('pageerror', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/tools/shot.html`);
await page.waitForFunction(() => window.__shot?.ready, null, { timeout: 300000 });
const err = await page.evaluate(() => window.__shot.error);
if (err) { console.error(err); process.exit(1); }
await mkdir(OUT, { recursive: true });
const meta = {};
for (const [key, emo] of STATES) {
  const shots = await page.evaluate(([k, e]) => window.__shot.shoot(k, e, 24, 2), [key, emo]);
  meta[key] = [];
  for (let i = 0; i < shots.length; i++) {
    await writeFile(path.join(OUT, `${key}-${String(i).padStart(2, '0')}.jpg`), Buffer.from(shots[i].img.split(',')[1], 'base64'));
    meta[key].push({ jaw: shots[i].jaw, lips: shots[i].lips, articulated: shots[i].emotion, admitted: shots[i].admitted });
  }
  console.log(key, JSON.stringify(meta[key][12]));
}
await writeFile(path.join(OUT, 'meta.json'), JSON.stringify(meta, null, 1));
await browser.close(); server.close();
