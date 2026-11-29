// One small visual diagnostic of the production garden layer. Reconstructed
// review planting only, not a historical placement or frame-performance test.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url), { chromium } = require('playwright');
const root = '/workspace/work/living-flora-wind/chicago/4d/renderers/web';
const out = '/workspace/work/living-flora-crop-material-gallery-wrap';
fs.mkdirSync(out, { recursive: true });
const server = http.createServer((req, res) => {
  if (req.url === '/') {
    res.setHeader('Content-Type', 'text/html');
    res.end('<style>body{margin:0}canvas{display:block}</style><link rel="icon" href="data:,"><script type="importmap">{"imports":{"three":"/vendor/three-0.185.1/three.module.js","three/addons/":"/vendor/three-0.185.1/addons/"}}</script>');
    return;
  }
  const file = path.join(root, decodeURI(req.url.split('?')[0]));
  if (!fs.existsSync(file)) { res.writeHead(404); res.end('missing'); return; }
  res.setHeader('Content-Type', file.endsWith('.js') ? 'text/javascript' : 'application/octet-stream');
  fs.createReadStream(file).pipe(res);
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const browser = await chromium.launch({ executablePath: process.env.PW_EXECUTABLE,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader'] });
try {
  const page = await browser.newPage({ viewport: { width: 1000, height: 700 } });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  const row = await page.evaluate(async () => {
    const THREE = await import('three');
    const { createGardens } = await import('/js/gardens.js');
    const { setGustClock, syncGustUniform } = await import('/js/wind-gust.js');
    const plants = { corn: [[1.5, 2, 0, 1, 0]], pole_bean: [[3.4, 2, 110, 1, 0]],
      cabbage: [[5.3, 1.8, 0, 1, 0], [5.8, 1.8, 30, 1, 1]],
      squash: [[1.8, 4.1, 25, 1, 0]], raspberry: [[4, 4.6, 75, 1, 0]],
      asparagus: [[5.8, 4, 50, 1, 0]], carrot: [[6.1, 2.9, 0, 1, 0]] };
    const fixture = { summer_stage: 'summer', crops: Object.fromEntries(Object.keys(plants).map(k => [k, { grade: 'reconstructed' }])),
      gardens: [{ id: 'review-planting', size_m: [8, 6], frame: { origin: [0, 0], u: [1, 0], v: [0, 1] },
        ground: 'beds', beds: [{ id: 'review-bed', poly: [[0, 0], [8, 0], [8, 6], [0, 6]], grade: 'reconstructed' }], plants }] };
    const originalFetch = window.fetch;
    window.fetch = async (url, ...rest) => String(url).includes('/data/gardens/review.json')
      ? { ok: true, status: 200, json: async () => fixture } : originalFetch(url, ...rest);
    const problems = [];
    const layer = await createGardens({ dataBase: new URL('/data/', location.href), sceneId: 'review',
      terrain: { surfaceHeight: () => 0 }, detail: 'full', season: 'summer', problems });
    window.fetch = originalFetch;
    if (problems.length || layer.stats.plants !== 8) throw Error(JSON.stringify({ problems, stats: layer.stats }));
    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(1000, 700); renderer.shadowMap.enabled = true; renderer.toneMapping = THREE.ACESFilmicToneMapping;
    document.body.replaceChildren(renderer.domElement);
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0xb4cadb);
    scene.add(new THREE.HemisphereLight(0xdcecff, 0x6a6958, 2.0), layer.group);
    const sun = new THREE.DirectionalLight(0xfff2d6, 2.7); sun.position.set(-6, 12, 3); sun.castShadow = true;
    sun.target.position.set(4, 0, -3); scene.add(sun, sun.target);
    Object.assign(sun.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 0.1, far: 40 });
    sun.shadow.mapSize.set(512, 512); sun.shadow.normalBias = 0.02;
    const point = new THREE.PointLight(0xffe3c2, 2, 20, 1); point.position.set(5, 5, -4); point.castShadow = true;
    point.shadow.mapSize.set(128, 128); scene.add(point);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0x646e40, roughness: 1 }));
    ground.rotation.x = -Math.PI / 2; ground.position.y = -0.03; ground.receiveShadow = true; scene.add(ground);
    const camera = new THREE.PerspectiveCamera(54, 1000 / 700, 0.1, 80);
    camera.position.set(8.4, 3.3, 5.8); camera.lookAt(3.5, 1, -2.8);
    setGustClock(11.4); syncGustUniform(); layer.settle(camera);
    renderer.render(scene, camera); renderer.getContext().finish();
    const complete = renderer.info.programs.every(p => p.diagnostics?.runnable !== false);
    if (!complete) throw Error('A production crop material failed to compile');
    const summer = { ...layer.stats, programs: renderer.info.programs.length };
    window.gallery = { renderer, scene, camera, layer, draw(t) { setGustClock(t); syncGustUniform(); renderer.render(scene, camera); renderer.getContext().finish(); },
      dispose() { layer.dispose(); ground.geometry.dispose(); ground.material.dispose(); renderer.dispose(); } };
    return { summer, performanceClaim: false, placement: 'synthetic review planting using createGardens production materials' };
  });
  await page.screenshot({ path: path.join(out, 'summer-crops-t11.4.jpg'), type: 'jpeg', quality: 92 });
  await page.evaluate(() => window.gallery.draw(13.4));
  await page.screenshot({ path: path.join(out, 'summer-crops-t13.4.jpg'), type: 'jpeg', quality: 92 });
  await page.evaluate(() => window.gallery.dispose());
  if (errors.length) throw Error(errors.join('\n'));
  const sourceFiles = Object.fromEntries(['gardens.js', 'garden-wind.js', 'wind-gust.js'].map(name => [name,
    crypto.createHash('sha256').update(fs.readFileSync(path.join(root, 'js', name))).digest('hex')]));
  fs.writeFileSync(path.join(out, 'receipt.json'), JSON.stringify({ ...row, sourceFiles, errors }, null, 2) + '\n');
  console.log(JSON.stringify({ complete: true, directory: out, ...row }));
} finally { await browser.close(); server.close(); }
