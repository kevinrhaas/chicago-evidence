// SPDX-License-Identifier: GPL-3.0-or-later
// New evidence generated from an immutable PR head. No old image/receipt is recovered.
const { createServer, get } = require('node:http');
const fs = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');
const turnCore = require('./turn-core.cjs');
const OUT = __dirname;
const SOURCE = path.resolve(OUT, '../..');
const REPO = path.resolve(SOURCE, '../..');
const SITE = path.join(REPO, 'site');
const EXPECTED = '76a1da9b48e199c65a2e3d8604a42e5b6b35a53d';
const EXPECTED_TREE = 'a03a893cc01b21f60f2acc18dc32278c29d8d352';
const NARRATION_INDEX = 'https://pub-f67d07c4cd6144e9b478b7f268f5495d.r2.dev/narration/index.json';
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const git = (...args) => execFileSync('git', ['--no-optional-locks', ...args], { cwd: REPO, encoding: 'utf8' }).trim();
const defaultHead = () => execFileSync('git', ['--no-optional-locks', '-C', '/workspace/chicago', 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
const TYPES = { '.html':'text/html', '.js':'text/javascript', '.mjs':'text/javascript', '.json':'application/json',
  '.glb':'model/gltf-binary', '.wasm':'application/wasm', '.bin':'application/octet-stream', '.jpg':'image/jpeg',
  '.jpeg':'image/jpeg', '.png':'image/png', '.webp':'image/webp', '.ktx2':'image/ktx2', '.css':'text/css', '.svg':'image/svg+xml', '.woff2':'font/woff2' };

async function fingerprint() {
  const names = [...new Set(['main.js', 'humans.js', 'driver-life.js', 'driver-livery.js', 'driven-assembly-loader.js',
    ...(await fs.readdir(path.join(SOURCE, 'renderers/web/js'))).filter(name => /^human.*\.js$/.test(name))])].sort();
  const modules = {};
  for (const name of names) {
    const source = hash(await fs.readFile(path.join(SOURCE, 'renderers/web/js', name)));
    const published = hash(await fs.readFile(path.join(SITE, '4d/walk/js', name)));
    if (source !== published) throw Error('Normal publisher source/mirror mismatch: ' + name);
    modules[name] = { source, published };
  }
  const bytes = await fs.readFile(path.join(SITE, '4d/build.json'));
  return { sourceHead: git('rev-parse', 'HEAD'), sourceTree: git('rev-parse', 'HEAD^{tree}'),
    build: JSON.parse(bytes), buildSha256: hash(bytes), modules };
}

function finiteNumbers(value, label) {
  if (typeof value === 'number' && !Number.isFinite(value)) throw Error('Nonfinite measurement: ' + label);
  if (Array.isArray(value)) value.forEach((x, i) => finiteNumbers(x, label + '[' + i + ']'));
  else if (value && typeof value === 'object') for (const [key, x] of Object.entries(value)) finiteNumbers(x, label + '.' + key);
}

(async () => {
  if (process.env.EXPRESSIONS_BROWSER_CLOSED !== '1') throw Error('Wait for Expressions explicit BROWSER CLOSED handoff; no concurrent software GPU is allowed');
  if (git('rev-parse', 'HEAD') !== EXPECTED || git('rev-parse', 'HEAD^{tree}') !== EXPECTED_TREE || git('status', '--short', '--untracked-files=no')) throw Error('Exact clean immutable review source is required');
  const incomingHead = defaultHead(), before = await fingerprint(), startedAt = new Date().toISOString();
  await fs.writeFile(path.join(OUT, 'source-before.json'), JSON.stringify(before, null, 2) + '\n');
  const errors = { page: [], console: [], webgl: [], requests: [], http: [] }, servedModules = {}, servedJohnAssets = {}, events = [];
  const classifyErrors = () => {
    const narration = errors.requests.filter(error => error.url === NARRATION_INDEX && error.error === 'net::ERR_FAILED');
    const otherRequests = errors.requests.filter(error => !narration.includes(error));
    const knownConsole = errors.console.filter(text => (text.includes(NARRATION_INDEX) && text.includes('CORS policy')) ||
      (narration.length > 0 && otherRequests.length === 0 && errors.http.length === 0 && text === 'Failed to load resource: net::ERR_FAILED'));
    return { knownNarrationCors: { url: NARRATION_INDEX, failedRequests: narration, console: knownConsole },
      critical: { page: errors.page, webgl: errors.webgl, requests: otherRequests, http: errors.http, console: errors.console.filter(text => !knownConsole.includes(text)) } };
  };
  const record = (event, data = {}) => { events.push({ time: new Date().toISOString(), event, ...data }); console.log(event, JSON.stringify(data)); };
  const server = createServer(async (req, res) => {
    let pathname;
    try { pathname = decodeURIComponent(new URL(req.url, 'http://local').pathname); }
    catch { res.writeHead(400).end(); return; }
    const file = path.resolve(SITE, '.' + pathname + (pathname.endsWith('/') ? 'index.html' : ''));
    if (!file.startsWith(SITE + path.sep)) { res.writeHead(403).end(); return; }
    try {
      const bytes = await fs.readFile(file), name = path.basename(pathname);
      if (pathname.includes('/4d/walk/js/') && before.modules[name]) servedModules[name] = hash(bytes);
      if (/\/humans\/(?:web\/)?glessner_john_j_1904\.lod[0-3]\.glb$/.test(pathname)) servedJohnAssets[pathname] = { sha256: hash(bytes), bytes: bytes.length };
      res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream', 'cache-control': 'no-cache' }).end(bytes);
    } catch { res.writeHead(404).end(); }
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = 'http://127.0.0.1:' + server.address().port;
  const modulesPath = (process.env.NODE_PATH || execFileSync('npm', ['root', '-g'], { encoding: 'utf8' })).trim().split(path.delimiter)[0];
  const { chromium } = require(path.join(modulesPath, 'playwright'));
  let browser, context, page, run, failure = null, after, browserClosed = false, serverClosed = false;
  try {
    record('BROWSER_START', { source: EXPECTED, tree: EXPECTED_TREE, origin });
    browser = await chromium.launch({ headless: true, executablePath: '/usr/bin/chromium',
      args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info'] });
    context = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, isMobile: false, hasTouch: false });
    page = await context.newPage(); page.setDefaultTimeout(120000);
    page.on('pageerror', error => errors.page.push(error.stack || error.message));
    page.on('console', message => {
      if (message.type() === 'error') errors.console.push(message.text());
      if (/THREE.WebGLProgram|Shader Error|INVALID_OPERATION|CONTEXT_LOST/.test(message.text())) errors.webgl.push(message.text());
    });
    page.on('requestfailed', request => errors.requests.push({ url: request.url(), error: request.failure()?.errorText }));
    page.on('response', response => { if (response.status() >= 400) errors.http.push({ url: response.url(), status: response.status() }); });
    await page.addInitScript(() => {
      localStorage.setItem('chicago4d.settings', JSON.stringify({ detail: 'balanced' }));
      let api;
      Object.defineProperty(window, '__chicago4d', { configurable: true, get: () => api, set(value) {
        api = value; let renderer = value.renderer;
        Object.defineProperty(value, 'renderer', { configurable: true, enumerable: true, get: () => renderer, set(next) {
          renderer = next; if (!next) return;
          window.__turnNativeRender = next.render.bind(next);
          // Keep normal offscreen work; suppress repeated screen draws while booting.
          next.render = (scene, camera) => next.getRenderTarget() ? window.__turnNativeRender(scene, camera) : camera?.updateMatrixWorld?.();
        } });
        if (renderer) value.renderer = renderer;
      } });
    });
    await page.goto(origin + '/4d/walk/?year=1904&warm=0&firstupload=0', { waitUntil: 'domcontentloaded', timeout: 180000 });
    for (let attempt = 0; ; attempt++) {
      try { await page.waitForFunction(() => window.__chicago4d?.ready, null, { timeout: 30000 }); break; }
      catch (error) {
        if (error.name !== 'TimeoutError') throw error;
        const boot = await page.evaluate(() => { const c = window.__chicago4d; return {
          ready: c?.ready, error: c?.error, detail: c?.detail, welcome: c?.welcome?.state,
          phases: c?.boot?.phases?.map(p => ({ id: p.id, startedAt: p.startedAt, endedAt: p.endedAt, unitsDone: p.unitsDone, units: p.units, error: p.error })),
          gate: document.getElementById('gate-sub')?.textContent, resources: performance.getEntriesByType('resource').length,
          apiKeys: c ? Object.keys(c).slice(-20) : []
        }; });
        record('BOOT_PROGRESS', { elapsedWaitSeconds: (attempt + 1) * 30, ...boot });
        if (boot.error || attempt >= 19) throw Error('Native city ready unavailable: ' + JSON.stringify(boot));
      }
    }
    await page.waitForFunction(() => window.__chicago4d.welcome.state === 'welcome', null, { timeout: 120000 });
    await page.evaluate(() => document.getElementById('home-roam').click());
    await page.waitForFunction(() => window.__chicago4d.welcome.state === 'world', null, { timeout: 120000 });
    await page.evaluate(() => {
      const c = window.__chicago4d;
      c.renderer.setAnimationLoop(null); c.navigator.dock(); document.exitPointerLock?.();
      c.setTravelMode('instantly'); c.setAnimationHold(true);
    });
    record('CITY_READY', { url: page.url() });
    for (const name of ['human-gait.js', 'humans.js']) if (servedModules[name] !== before.modules[name].source) throw Error('Required runtime was not served from the immutable mirror: ' + name);
    run = await turnCore({ page, out: OUT,
      draw: () => page.evaluate(() => { const c = window.__chicago4d; c.renderer.shadowMap.needsUpdate = true; window.__turnNativeRender(c.scene3d, c.camera); }),
      record: async (tier, data) => record('TIER_COMPLETE', { tier, samples: data.trace.length, selectedContact: data.selected_contact?.end, bounds: data.bounds }) });
    run.browser = { version: browser.version(), desktopContext: true, touch: false, deviceScaleFactor: 1,
      lightProfile: '390×780 viewport spot in the same desktop context; fresh touch-phone coverage belongs to the expression packet' };
    for (const [tier, data] of Object.entries(run.tiers)) {
      finiteNumbers(data.trace, tier + '.trace'); finiteNumbers(data.selected_contact, tier + '.contact'); finiteNumbers(data.bounds, tier + '.bounds');
      const p = data.selected_contact;
      if (data.trace.length !== 180 || !p || !p.start.bounds.in_frame || !p.endBounds.in_frame || !data.bounds.in_frame) throw Error(tier + ': missing trace/contact or clipped frame');
      if (p.end.shoe_turn_deg > .01 || p.end.skin_slide_mm > 4 || p.end.ball_slide_mm > 4) throw Error(tier + ': contact measurement exceeds the bounded proof');
      const last = data.trace.at(-1);
      if (last.state !== 'standing' || last.gaitWeight !== 0 || last.gaitMode !== 'idle') throw Error(tier + ': closing step has not completed');
      if (tier === 'light' && (data.pool.heads !== 0 || data.pool.bytes !== 0)) throw Error('Light allocated expression geometry');
    }
    if (Object.values(classifyErrors().critical).some(list => list.length)) throw Error('Page, WebGL or non-narration resource errors were recorded');
  } catch (error) { failure = error.stack || String(error); record('CAPTURE_FAILURE', { error: failure }); process.exitCode = 1; }
  finally {
    if (browser) { await browser.close(); browserClosed = true; }
    server.closeAllConnections?.(); await new Promise(resolve => server.close(resolve)); serverClosed = true;
    after = await fingerprint();
    const stable = JSON.stringify(before) === JSON.stringify(after);
    if (Object.values(classifyErrors().critical).some(list => list.length)) { failure ||= 'Page, WebGL or non-narration resource errors were recorded'; process.exitCode = 1; }
    if (!stable || defaultHead() !== incomingHead || git('status', '--short', '--untracked-files=no')) { failure ||= 'Source, mirror or incoming default checkout changed'; process.exitCode = 1; }
    await fs.writeFile(path.join(OUT, 'source-after.json'), JSON.stringify(after, null, 2) + '\n');
    const refused = await new Promise(resolve => {
      const request = get(origin + '/4d/build.json', response => { response.resume(); resolve(false); });
      request.on('error', error => resolve(error.code === 'ECONNREFUSED'));
      request.setTimeout(1000, () => { request.destroy(); resolve(false); });
    });
    if (run) {
      Object.assign(run, { freshCapture: true, recoveredOldBundle: false, sourceHead: EXPECTED, sourceTree: EXPECTED_TREE,
        startedAt, completedAt: new Date().toISOString(), source: origin + '/4d/walk/?year=1904', modules: before.modules,
        moduleFingerprintStable: stable, servedModules, servedJohnAssets, errors, errorClassification: classifyErrors(), failure,
        sourceDefaultCheckoutBefore: incomingHead, sourceDefaultCheckoutAfter: defaultHead(), browserClosed, serverClosed, serverPortRefused: refused });
      await fs.writeFile(path.join(OUT, 'city-turn.json'), JSON.stringify(run, null, 2) + '\n');
    }
    record('CLOSED', { browserClosed, serverClosed, serverPortRefused: refused, sourceMirrorStable: stable, errors, failure });
    await fs.writeFile(path.join(OUT, 'capture-events.json'), JSON.stringify(events, null, 2) + '\n');
    const files = ['capture.cjs', 'turn-core.cjs', 'capture-events.json', 'source-before.json', 'source-after.json', 'city-turn.json',
      ...['full', 'light'].flatMap(tier => ['contact-start', 'contact-turn', 'complete'].map(frame => tier + '-' + frame + '.png'))];
    const artifacts = {};
    for (const name of files) { try { const bytes = await fs.readFile(path.join(OUT, name)); artifacts[name] = { sha256: hash(bytes), bytes: bytes.length }; } catch {} }
    const manifest = { schema: 1, freshCapture: true, regeneratedEvidence: true, recoveredOldBundle: false,
      note: 'New execution against the immutable PR source. Earlier lost images, traces and hashes are not restored or claimed equivalent.',
      sourceHead: EXPECTED, sourceTree: EXPECTED_TREE, startedAt, completedAt: new Date().toISOString(), build: before.build,
      sourceMirrorStable: stable, modules: before.modules, servedModules, servedJohnAssets, errors, errorClassification: classifyErrors(), failure,
      defaultCheckoutBefore: incomingHead, defaultCheckoutAfter: defaultHead(), browserClosed, serverClosed, serverPortRefused: refused,
      camera: 'Native 62-degree perspective; camera eye is fixed, aim tracks the actor between contact pairs and stays fixed within each pair.',
      clock: 'Native human layer sampled at 1/30 s; daily routine held. Planned output is 180 steps per tier.',
      actualOutput: { pngs: Object.keys(artifacts).filter(name => name.endsWith('.png')).length,
        poseSamples: Object.values(run?.tiers || {}).reduce((sum, data) => sum + data.trace.length, 0), measurementsPassed: !failure },
      profile: 'Full 1280×800 / LOD0 and Light 390×780 / LOD2 in one desktop context; no phone hardware performance claim.',
      visualInspection: 'pending review of newly saved PNGs', artifacts };
    await fs.writeFile(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
    const manifestBytes = await fs.readFile(path.join(OUT, 'manifest.json'));
    await fs.writeFile(path.join(OUT, 'SHA256SUMS'), Object.entries({ ...artifacts, 'manifest.json': { sha256: hash(manifestBytes) } }).map(([name, data]) => data.sha256 + '  ' + name).join('\n') + '\n');
  }
})().catch(error => { console.error(error.stack || error); process.exitCode = 1; });
