#!/usr/bin/env node
// External T-3866 review of the real, already-published application.
// No publisher, source edit, threshold change, or hardware performance claim.
// Split by year/viewport/tiers/stands if a caller's bounded foreground budget requires it.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';

const args = process.argv.slice(2), opts = {};
const knownFlags = new Set(['repo', 'site', 'out', 'head', 'tree', 'year', 'viewport', 'tiers', 'seasons', 'stands', 'capture', 'motion', 'fire', 'label', 'snapshot-receipt', 'k13-camera-proof']);
for (let i = 0; i < args.length; i += 2) {
  assert(args[i]?.startsWith('--') && args[i + 1], `Incomplete option ${args[i]}`);
  const key = args[i].slice(2); assert(knownFlags.has(key), `Unknown option --${key}`);
  assert(!(key in opts), `Repeated option --${key}`); opts[key] = args[i + 1];
}
const repo = path.resolve(opts.repo || '/workspace/work/living-flora');
const app = path.join(repo, 'chicago/4d');
const site = fs.realpathSync(opts.site || '/tmp/living-flora-final-published');
assert(fs.existsSync(path.join(site, 'data/prebuilt/index.json')), 'Complete publisher mirror required: data/prebuilt/index.json is absent. Do not review an interrupted publication.');
const year = opts.year, viewport = opts.viewport || 'desktop';
assert(['1812', '1835', '1871', '1904'].includes(year), '--year must name a supported scene');
assert(['desktop', 'mobile'].includes(viewport), '--viewport desktop|mobile');
assert(/^[a-f0-9]{40}$/.test(opts.head || '') && /^[a-f0-9]{40}$/.test(opts.tree || ''), 'Explicit --head and --tree source pins required');
const tiers = (opts.tiers || 'full,balanced,light').split(',');
const seasons = (opts.seasons || 'summer,spring,fall,winter').split(',');
assert(tiers.length && new Set(tiers).size === tiers.length && tiers.every(x => ['full', 'balanced', 'light'].includes(x)));
assert(seasons.length && new Set(seasons).size === seasons.length && seasons.every(x => ['summer', 'spring', 'fall', 'winter'].includes(x)));
const capture = new Set((opts.capture || 'full:summer,full:spring,full:fall,full:winter,balanced:summer,light:summer').split(','));
assert(opts.out, 'Explicit task-scoped final visual output directory required');
const out = path.resolve(opts.out);
assert(/^\/tmp\/living-flora-final-visual-[A-Za-z0-9_-]+\//.test(out), 'Keep final visual artifacts below explicit /tmp/living-flora-final-visual-<revision>/');
assert(!fs.existsSync(path.join(out, 'report.json')), 'Use a new output directory; prior evidence is immutable');
fs.mkdirSync(out, { recursive: true });
const env = { ...process.env };
for (const k of ['GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR']) delete env[k];
Object.assign(env, { GIT_NO_LAZY_FETCH: '1', GIT_OPTIONAL_LOCKS: '0', GIT_TERMINAL_PROMPT: '0' });
const git = (...a) => execFileSync('git', a, { cwd: repo, env, encoding: 'utf8' }).trim();
const hash = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const helperPath = fs.realpathSync(process.argv[1]), helperSha = hash(helperPath);
const snapshotReceiptPath = fs.realpathSync(opts['snapshot-receipt'] || '/workspace/work/living-flora-current-published-source.json');
const snapshotReceiptSha = hash(snapshotReceiptPath), snapshot = JSON.parse(fs.readFileSync(snapshotReceiptPath, 'utf8'));
assert(snapshot.complete === true && snapshot.copy_is_independent_of_future_publishes === true && snapshot.no_mutable_source_or_app_inodes_shared === true, 'Final independent snapshot proof required');
assert(snapshot.head === opts.head && snapshot.source_tree === opts.tree && fs.realpathSync(snapshot.path) === site, 'Final source/snapshot mismatch');
assert(opts['k13-camera-proof'], 'Explicit --k13-camera-proof final-source revalidation required');
const cameraProofPath = fs.realpathSync(opts['k13-camera-proof']), cameraProofSha = hash(cameraProofPath);
const cameraProof = JSON.parse(fs.readFileSync(cameraProofPath, 'utf8'));
assert(cameraProof.schema === 'living-flora-k13-camera-revalidation/v1' && cameraProof.version === 3 && cameraProof.complete === true);
assert(cameraProof.head === opts.head && cameraProof.source_tree === opts.tree, 'Camera revalidation must identify the actual final head/tree');
assert(cameraProof.geometry_unchanged && cameraProof.relevant_sidecar_inputs_unchanged && cameraProof.camera_rays_copied_unchanged && cameraProof.runtime_placement_must_be_measured);
assert(cameraProof.browser_or_gpu_render_performed === false && cameraProof.visual_pass_claimed === false && cameraProof.publication_qualified === false);
assert(cameraProof.source_proof.path === '/workspace/work/living-flora-final-source.json');
assert(cameraProof.source_proof.sha256 === snapshot.source_proof_sha256);
const cameraDependencies = [cameraProof.source_proof, cameraProof.baseline_proof, cameraProof.revalidation_helper].map(row => ({ path: fs.realpathSync(row.path), sha256: row.sha256 }));
for (const row of cameraDependencies) assert.equal(hash(row.path), row.sha256, `Camera revalidation dependency differs: ${row.path}`);
const cameraBaseline = JSON.parse(fs.readFileSync(cameraProof.baseline_proof.path, 'utf8'));
assert.equal(cameraProof.baseline_proof.sha256, '8b08d59af9df3a8e9550b00da9a6321b1df343df5b95e2a5b88421ece4f63d3f', 'Preserved source-proven v2 must remain unchanged');
for (const key of ['plant_target', 'outdoor_roof_control', 'cameras', 'camera_application', 'indoor_eye_basis', 'scope', 'visibility_limits']) assert.deepEqual(cameraProof[key], cameraBaseline[key], `Source-proven v2 camera input changed: ${key}`);
const files = dir => fs.readdirSync(dir, { withFileTypes: true }).flatMap(x => x.isDirectory()
  ? files(path.join(dir, x.name)) : [path.join(dir, x.name)]);
function sourceOK() {
  assert.equal(git('rev-parse', 'HEAD'), opts.head, 'Source HEAD changed');
  execFileSync('git', ['diff', '--quiet'], { cwd: repo, env });
  execFileSync('git', ['diff', '--cached', '--quiet', opts.tree], { cwd: repo, env });
}
sourceOK();
const binding = [];
for (const pub of files(path.join(site, 'walk/js')).filter(f => f.endsWith('.js'))) {
  const rel = path.relative(path.join(site, 'walk/js'), pub);
  const source = path.join(app, 'renderers/web/js', rel);
  // publish.sh intentionally replaces the walk changelog with a re-export shim.
  if (rel === 'changelog.js') continue;
  assert(fs.existsSync(source), `Published module has no source: ${rel}`);
  assert.equal(hash(pub), hash(source), `Published module differs: ${rel}`);
  binding.push({ source: path.relative(repo, source), published: path.relative(site, pub), source_sha256: hash(source), published_sha256: hash(pub), comparison: 'bytes' });
}
const K13_ID = 'pullman_glasshouse_1800_calumet_pavilion';
const k13SidecarRel = `sidecars/1904/${K13_ID}.json`;
const jsonPaths = [`scenes/${year}.json`, 'gardens/1812.json', 'gardens/1835.json', 'front_yards/1904.json', 'back_yards/1904.json', 'street_trees/1871.json', 'street_trees/1904.json', 'context/1871.json', 'fire/1871.json'];
if (year === '1904') jsonPaths.push(k13SidecarRel);
const data = {};
for (const rel of jsonPaths) {
  const source = path.join(app, 'data', rel), pub = path.join(site, 'data', rel);
  data[rel] = JSON.parse(fs.readFileSync(pub, 'utf8'));
  assert.deepEqual(data[rel], JSON.parse(fs.readFileSync(source, 'utf8')), `Published data differs: ${rel}`);
  binding.push({ source: path.relative(repo, source), published: path.relative(site, pub), source_sha256: hash(source), published_sha256: hash(pub), comparison: 'parsed JSON; publisher compacts whitespace' });
}
function glbDocument(file) {
  const b = fs.readFileSync(file);
  assert.equal(b.toString('ascii', 0, 4), 'glTF'); assert.equal(b.readUInt32LE(4), 2);
  assert.equal(b.readUInt32LE(8), b.length); assert.equal(b.readUInt32LE(16), 0x4e4f534a);
  return JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12)).trim());
}
let k13Source = null, k13CameraProof = null;
if (year === '1904') {
  const sidecar = data[k13SidecarRel];
  assert(sidecar.id === K13_ID && sidecar.phase === 'as_standing_1904' && sidecar.archetype === 'k13_conservatories');
  assert(sidecar.asset === `gltf/${K13_ID}__as_standing_1904.glb`);
  const source = path.join(app, 'assets/web', path.basename(sidecar.asset)), pub = path.join(site, 'data', sidecar.asset);
  assert.equal(hash(source), hash(pub), 'The real K13 web asset must be the frozen published asset');
  binding.push({ source: path.relative(repo, source), published: path.relative(site, pub), source_sha256: hash(source), published_sha256: hash(pub), comparison: 'bytes' });
  const gltf = glbDocument(pub), foliage = gltf.materials.map((m, i) => ({ m, i })).filter(({ m }) => m.name === 'k13_foliage');
  assert.equal(foliage.length, 1); const { m, i } = foliage[0];
  const primitives = gltf.meshes.flatMap((mesh, mesh_index) => mesh.primitives.flatMap((p, primitive_index) => p.material === i ? [{ mesh_index, primitive_index, material_index: i, position_accessor: p.attributes.POSITION, index_accessor: p.indices, vertex_count: gltf.accessors[p.attributes.POSITION].count, index_count: gltf.accessors[p.indices].count }] : []));
  assert(primitives.length && primitives.every(p => p.vertex_count > 0 && p.index_count > 0));
  assert((m.alphaMode || 'OPAQUE') === 'OPAQUE' && !m.pbrMetallicRoughness?.baseColorTexture, 'Actual indoor foliage role is the untextured opaque K13 material');
  const proof = cameraProof;
  assert(proof.structure_id === K13_ID && proof.web.sha256 === hash(source));
  assert(proof.sidecar.source === `chicago/4d/data/${k13SidecarRel}` && proof.sidecar.sha256 === hash(path.join(app, 'data', k13SidecarRel)));
  const relevant = doc => Object.fromEntries(proof.sidecar.compared_fields.map(name => [name, name.split('.').reduce((value, part) => value[part], doc)]));
  const originalSidecarBytes = execFileSync('git', ['show', `${proof.baseline_proof.source_tree}:chicago/4d/data/${k13SidecarRel}`], { cwd: repo, env });
  assert.equal(crypto.createHash('sha256').update(originalSidecarBytes).digest('hex'), cameraBaseline.sidecar_sha256);
  assert.deepEqual(relevant(sidecar), relevant(JSON.parse(originalSidecarBytes.toString('utf8'))));
  assert.deepEqual(relevant(sidecar), proof.sidecar.relevant_inputs);
  const masterSource = path.join(app, 'assets/gltf', path.basename(sidecar.asset));
  assert(proof.master.path === masterSource && proof.master.sha256 === hash(masterSource));
  assert.equal(proof.master.sha256, cameraBaseline.master.sha256); assert.equal(proof.web.sha256, cameraBaseline.web.sha256);
  k13CameraProof = { path: cameraProofPath, sha256: cameraProofSha, master_source: path.relative(repo, masterSource), master_sha256: hash(masterSource) };
  k13Source = { structure_id: K13_ID, phase: sidecar.phase, archetype: sidecar.archetype,
    sidecar: { source: `chicago/4d/data/${k13SidecarRel}`, published: `data/${k13SidecarRel}`, source_sha256: hash(path.join(app, 'data', k13SidecarRel)), published_sha256: hash(path.join(site, 'data', k13SidecarRel)) },
    asset: { source: path.relative(repo, source), published: path.relative(site, pub), sha256: hash(pub) },
    original_material_role: 'k13_foliage', material_index: i, material_alpha_mode: m.alphaMode || 'OPAQUE', material_has_base_color_texture: !!m.pbrMetallicRoughness?.baseColorTexture, foliage_primitives: primitives,
    camera_source_proof: k13CameraProof,
    camera_frame: 'Master local xyz through actual buildings.matrixOf(id); web dequantization is not reapplied',
    scope: 'Exact K13 foliage only. Floors, benches, roofs and steps retain their existing outdoor seasonal treatment.' };
}
const generatedBinding = ['data/prebuilt/index.json', 'build.json'].map(rel => ({ published: rel, sha256: hash(path.join(site, rel)) }));
const boundOK = () => {
  sourceOK();
  assert.equal(hash(helperPath), helperSha, 'External helper changed during review');
  assert.equal(hash(snapshotReceiptPath), snapshotReceiptSha, 'Snapshot receipt changed during review');
  assert.equal(hash(cameraProofPath), cameraProofSha, 'Final-source camera revalidation changed during review');
  for (const row of cameraDependencies) assert.equal(hash(row.path), row.sha256, `Camera dependency changed during review: ${row.path}`);
  if (k13CameraProof) {
    assert.equal(hash(k13CameraProof.path), k13CameraProof.sha256, 'K13 camera source proof changed');
    assert.equal(hash(path.join(repo, k13CameraProof.master_source)), k13CameraProof.master_sha256, 'K13 master source geometry changed');
  }
  for (const b of binding) {
    assert.equal(hash(path.join(repo, b.source)), b.source_sha256, `Source bytes moved: ${b.source}`);
    assert.equal(hash(path.join(site, b.published)), b.published_sha256, `Published bytes moved: ${b.published}`);
  }
  for (const b of generatedBinding) assert.equal(hash(path.join(site, b.published)), b.sha256, `Published generated metadata moved: ${b.published}`);
};
// Reuse the original smoke's refusal observer and bounded quiet-drain verbatim.
// This is external harness instrumentation; it never edits the original check.
const stockSmoke = path.join(app, 'tools/smoke_renderer.mjs');
const stockText = fs.readFileSync(stockSmoke, 'utf8');
const probeFrom = stockText.indexOf('const pictureRefusalProbe = ');
const probeTo = stockText.indexOf('\nconst PICTURE_WARNING', probeFrom);
const drainFrom = stockText.indexOf('async function settlePictureWork(');
const drainTo = stockText.indexOf('\nconst settledLine', drainFrom);
assert(probeFrom >= 0 && probeTo > probeFrom && drainFrom >= 0 && drainTo > drainFrom, 'Original picture instrumentation boundaries must remain readable');
const probe = stockText.slice(probeFrom + 'const pictureRefusalProbe = '.length, probeTo).trim().replace(/;$/, '');
const drain = stockText.slice(drainFrom, drainTo).trim();
const settlePictureWork = Function(`const SETTLE_CAP_MS=60000, SETTLE_QUIET_MS=3000; return (${drain});`)();
const stockSha = hash(stockSmoke);
const target = JSON.parse(fs.readFileSync(path.join(app, 'data/scenes', `${year}.json`), 'utf8')).target_date;
const month = Number(target.slice(5, 7));
const ownSeason = month >= 3 && month <= 5 ? 'spring' : month >= 6 && month <= 8 ? 'summer' : month >= 9 && month <= 11 ? 'fall' : 'winter';
const expectedDate = s => s === ownSeason ? target : `${year}-${({ spring: '04-15', summer: '07-15', fall: '10-15', winter: '02-15' })[s]}`;
const report = {
  schema: 'living-flora-visual-case/v1',
  ticket: 'T-3866', started_utc: new Date().toISOString(), complete: false,
  helper: { path: helperPath, sha256: helperSha },
  snapshot_receipt: { path: snapshotReceiptPath, sha256: snapshotReceiptSha, published_path: site, publication_merkle_sha256: snapshot.publication_merkle_sha256 },
  camera_proof_input: { path: cameraProofPath, sha256: cameraProofSha },
  label: opts.label || 'Supplemental source-bound flora visual review', release_qualification: false,
  source: { repo, head: opts.head, tree: opts.tree, site, binding, generatedBinding }, year, viewport,
  requested: { tiers, seasons, stands: opts.stands || null, captures: [...capture] },
  method: 'Actual published application and existing settings. Automatic raster draws held during settings/position changes as in qa_vegetation_t3747; real renderer restored for every captured frame. Ordinary eye is1.7m above terrain; K13 indoor eye is1.7m above its actual2.3m podium and its outside eye1.7m above its placement anchor. K13 coordinates use the actual building matrix. External observation wrapper records real planned vine stems without altering geometry. No frame-rate or hardware claim.',
  k13_source: k13Source,
  original_picture_helpers: { source: path.relative(repo, stockSmoke), source_sha256: stockSha, refusal_probe: 'verbatim extracted function', drain: 'verbatim extracted function, original60000ms cap/3000ms quiet interval' },
  cancellation_policy: 'net::ERR_ABORTED is retained separately as a transport cancellation, as original smoke trackPictureFiles removes finished or failed requests from its in-flight count without equating cancellation to a missing texture. The original picture refusal/loss observer and quiet drain still apply. Missing local HTTP assets, other failed mandatory requests, page/shader/picture errors remain failures.',
  page_errors: [], shader_errors: [], picture_errors: [], failed_responses: [], failed_requests: [], canceled_requests: [], checks: [], rows: [], fire: [], motion: [], screenshots: [],
};
const save = () => fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 2) + '\n');
function check(ok, label, details) {
  report.checks.push({ ok: !!ok, label, details }); save();
  assert(ok, `${label}${details ? ': ' + JSON.stringify(details) : ''}`);
}
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm', '.ktx2': 'image/ktx2' };
const server = http.createServer((req, res) => {
  try {
    const url = new URL(req.url, 'http://local');
    let file = path.resolve(site, '.' + decodeURIComponent(url.pathname));
    assert(file === site || file.startsWith(site + path.sep));
    if (fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
    res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    const stream = fs.createReadStream(file); stream.on('error', () => res.destroy()); stream.pipe(res);
  } catch { res.writeHead(404).end('missing'); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const require = createRequire('/workspace/work/node22/lib/node_modules/living-flora-review.cjs');
const { chromium } = require('playwright');
let browser, context;
try {
  browser = await chromium.launch({ executablePath: process.env.PW_EXECUTABLE || '/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome', args: ['--no-sandbox', '--enable-unsafe-swiftshader'] });
  const mobile = viewport === 'mobile';
  context = await browser.newContext({ viewport: mobile ? { width: 390, height: 780 } : { width: 1280, height: 800 }, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: 1 });
  const page = await context.newPage(); page.setDefaultTimeout(300000);
  await page.addInitScript({ content: `(${probe})();` });
  const origin = `http://127.0.0.1:${server.address().port}`;
  const pictureFiles = new Set();
  const isPicture = request => /\.(glb|ktx2|bin|png|jpe?g|webp)$/i.test(new URL(request.url()).pathname);
  const required = url => { const u = new URL(url); return u.origin === origin && u.pathname !== '/favicon.ico'; };
  page.on('request', r => { if (isPicture(r)) pictureFiles.add(r); });
  page.on('requestfinished', r => pictureFiles.delete(r));
  page.on('requestfailed', r => {
    pictureFiles.delete(r);
    const row = { url: r.url(), error: r.failure()?.errorText, required: required(r.url()) };
    (row.error === 'net::ERR_ABORTED' ? report.canceled_requests : report.failed_requests).push(row); save();
  });
  page.on('pageerror', e => { report.page_errors.push(String(e)); save(); });
  page.on('console', m => {
    if (m.type() === 'error' && /THREE.WebGLProgram|GL_INVALID|shader error/i.test(m.text())) { report.shader_errors.push(m.text()); save(); }
    if (/^4D Chicago: picture (lost|refused)/.test(m.text()) || /THREE.GLTFLoader.*Couldn't load texture/i.test(m.text())) { report.picture_errors.push(m.text()); save(); }
  });
  page.on('response', r => { if (r.status() >= 400) { report.failed_responses.push({ url: r.url(), status: r.status(), required: required(r.url()) }); save(); } });
  console.log(`BOOT ${year} ${viewport}`);
  await page.goto(`http://127.0.0.1:${server.address().port}/${year}/?device=${mobile ? 'weak' : 'standard'}&detail=${tiers[0]}`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__chicago4d?.ready || window.__chicago4d?.error, null, { polling: 500 });
  check(await page.evaluate(() => !!__chicago4d.ready && !__chicago4d.error), 'Actual published scene boots');
  await page.evaluate(() => {
    const a = __chicago4d, r = a.renderer;
    window.__floraReviewDraw = r.render;
    r.render = (scene, camera) => camera?.updateMatrixWorld?.();
  });
  await page.waitForFunction(() => ['welcome', 'world'].includes(__chicago4d.welcome?.state), null, { polling: 500 });
  await page.evaluate(() => {
    const a = __chicago4d;
    if (a.welcome.state === 'welcome' && !a.welcome.enter('spawn')) throw Error('Entry failed');
    document.exitPointerLock?.(); document.getElementById('control-help-gotit')?.click();
  });
  await page.waitForFunction(() => document.getElementById('gate')?.hidden === true);
  const wantVine = (!opts.stands || opts.stands.split(',').includes('wild-vine')) && (year === '1812' || year === '1835');
  await page.evaluate(async wantVine => {
    const a = __chicago4d;
    a.renderer.setAnimationLoop(null); a.setAnimationHold(true); a.setGovernor(false); a.step();
    await a.timeOfDay.set('daytime');
    window.__floraReviewVines = [];
    window.__floraReviewRigs = new Map();
    const releases = [];
    window.__floraReviewUnwrap = () => { for (const release of releases) release(); };
    // Season's first material rekey intentionally runs in the background. Observe
    // its original promise so the still cannot precede the actual seasonal patch.
    const warming = new Set(), warm = a.programWarm;
    if (warm?.rekey) {
      const originalRekey = warm.rekey;
      warm.rekey = function (...args) {
        const pending = originalRekey.apply(this, args); warming.add(pending);
        const done = () => warming.delete(pending); pending.then(done, done);
        return pending;
      };
      releases.push(() => { warm.rekey = originalRekey; });
    }
    window.__floraReviewWaitForPrograms = async () => { while (warming.size) await Promise.allSettled([...warming]); };
    window.__floraReviewProgramState = () => ({ observed_rekey_pending: warming.size, active: !!warm?.active, counters: { ...(warm?.counters || {}) } });
    window.__floraReviewEvergreens = [];
    const mod = await import('/walk/js/tree-instances.js');
    const original = mod.TreeInstances.prototype.build;
    mod.TreeInstances.prototype.build = function (...args) {
      const vines = this.stems.filter(s => s.kind.spec.form === 'vine_drape');
      if (this.name === 'timber') window.__floraReviewVines = vines.map(s => ({ x: s.x, y: s.y, z: s.z, h: s.h, species: s.kind.spec.speciesId, habit: s.kind.spec.habit, form: s.kind.spec.form }));
      if (this.name === 'front-yards') window.__floraReviewEvergreens = this.stems.filter(s => s.kind.spec.evergreen).map(s => ({ x: s.x, y: s.y, z: s.z, h: s.h, species: s.kind.spec.speciesId, evergreen: s.kind.spec.evergreen }));
      const pending = original.apply(this, args), name = this.name;
      pending.then(rig => window.__floraReviewRigs.set(name, rig), () => {});
      return pending;
    };
    releases.push(() => { mod.TreeInstances.prototype.build = original; });
  }, wantVine);
  await page.addStyleTag({ content: 'body > *:not(#view) { visibility: hidden !important; }' });
  if (wantVine || year === '1904') await page.evaluate(async () => { await __chicago4d.season.set('spring'); await window.__floraReviewWaitForPrograms(); });
  const probes = await page.evaluate(() => window.__floraReviewVines);
  report.vine_probes = probes; save();
  let stands;
  if (year === '1812') stands = [
    { id: 'fort-garden', eye: [1166, 113.5, 1.7], target: [1144, 123, 0.9], purpose: 'The existing commanding-officer garden: squash, corn, leaf crops and canes.' },
  ];
  if (year === '1835') stands = [
    { id: 'doctor-garden', eye: [-408.8, 292.3, 1.7], target: [-404.5, 298.1, 0.7], purpose: 'Clear unplanted ground south-west of the four existing bed strips, facing the crop center inside the accepted enclosure.' },
  ];
  if ((year === '1812' || year === '1835') && probes.length) {
    const ref = year === '1835' ? [-408, 293] : [1144, 123];
    const vine = [...probes].filter(p => p.species === 'vitis_riparia').sort((a, b) => Math.hypot(a.x - ref[0], -a.z - ref[1]) - Math.hypot(b.x - ref[0], -b.z - ref[1]))[0] || probes[0];
    stands.push({ id: 'wild-vine', purpose: 'Real planned river-edge vine, observed through the existing tree build; runtime height/FOV framing is recorded in each pose, with no diagnostic plant added.', plant: vine });
  }
  if (year === '1904') stands = [
    { id: 'backyard-crops', eye: [1460, -3285, 1.7], target: [1465, -3292, 0.4], purpose: 'Existing backyard crop rows, at the qa_vegetation_t3747 walking-height stand.' },
    { id: 'front-evergreen', eye: [1396, -3247, 1.7], target: [1390.18, -3247.09, 1.8], plant_ref: { dataset: 'data/front_yards/1904.json', parcel: 'prairie_1808', plant: 'arborvitae', e: 1390.18, n: -3247.09 }, purpose: 'The actual Prairie1808 arborvitae record, to see persistent winter foliage beside seasonal ground.' },
    { id: 'conservatory-inside', frame: 'structure-local', structure_id: K13_ID, eye: cameraProof.cameras.find(c => c.id === 'conservatory-indoor').master_local_eye_xyz, target: cameraProof.cameras.find(c => c.id === 'conservatory-indoor').master_local_target_xyz, source_role_verified: !!k13Source, purpose: 'The actual palm frond inside the K13 pavilion, at1.7m above its solid2.3m podium. Exact foliage exemption only; no general indoor-floor claim.' },
    { id: 'conservatory-outside', frame: 'structure-local', structure_id: K13_ID, eye: cameraProof.cameras.find(c => c.id === 'conservatory-outdoor').master_local_eye_xyz, target: cameraProof.cameras.find(c => c.id === 'conservatory-outdoor').master_local_target_xyz, source_role_verified: !!k13Source, purpose: 'Actual north facade with interior foliage, exterior roof and steps. Existing outdoor seasonal treatment remains active.' },
  ];
  if (year === '1871') stands = [
    { id: 'water-tower', eye: [1138, 1084, 1.7], target: [1150, 1154, 10], purpose: 'Previously qualified Water Tower planting and frontage clearance; deciduous view.' },
    { id: 'court-trees', eye: [600, -402, 1.7], target: [516, -328, 8], purpose: 'Court House square trees, for the following burn/rewind/reset comparison.' },
  ];
  if (opts.stands) {
    const wanted = new Set(opts.stands.split(','));
    for (const id of wanted) check(stands.some(s => s.id === id), `Requested camera ${id} exists in the actual plan`);
    stands = stands.filter(s => wanted.has(s.id));
  }
  check(stands.length > 0, 'At least one requested camera exists');
  report.stands = stands; save();
  const position = async spec => page.evaluate(async s => {
    const a = __chicago4d;
    if (s.id === 'wild-vine') {
      const vines = window.__floraReviewVines;
      const preferred = vines.filter(v => v.species === s.plant.species);
      const vine = [...(preferred.length ? preferred : vines)].sort((p, q) => Math.hypot(p.x - s.plant.x, p.z - s.plant.z) - Math.hypot(q.x - s.plant.x, q.z - s.plant.z))[0];
      if (!vine) throw Error('No actual wild vine exists in the current detail plan');
      const verticalFov = a.camera.getEffectiveFOV();
      const halfV = Math.tan(verticalFov * Math.PI / 360), halfH = halfV * a.camera.aspect;
      if (!(vine.h > 0 && Number.isFinite(vine.h) && halfV > 0 && halfH > 0)) throw Error('Actual vine height and perspective FOV are required');
      // Fit the actual planned height and a broad curtain span, retaining a
      // depth allowance and margin. The eye remains on real dry ground.
      const curtain = vine.habit !== 'trunk';
      const frameHeight = vine.h * 1.25, frameWidth = vine.h * (curtain ? 1 : 0.4), depthAllowance = vine.h * 0.25;
      const range = Math.max(4, Math.max(frameHeight / (2 * halfV), frameWidth / (2 * halfH)) + depthAllowance);
      const directions = [[3.5, -5], [-3.5, -5], [5, 0], [-5, 0], [0, 5], [3.5, 5], [-3.5, 5], [0, -5]];
      const offsets = directions.map(([de, dn]) => { const length = Math.hypot(de, dn); return [de / length * range, dn / length * range]; });
      const offset = offsets.find(([de, dn]) => !a.terrain.isWater(vine.x + de, -vine.z + dn)
        && Math.abs(a.terrain.surfaceHeight(vine.x + de, -vine.z + dn) - a.terrain.surfaceHeight(vine.x, -vine.z)) < 1.5);
      if (!offset) throw Error('No dry walking-height camera around the actual wild vine');
      const targetY = vine.y + vine.h * 0.5;
      s = { ...s, plant: vine, eye: [vine.x + offset[0], -vine.z + offset[1], 1.7],
        target: [vine.x, -vine.z, targetY - a.terrain.surfaceHeight(vine.x, -vine.z)],
        camera_basis: { method: 'Observed current-build height/habit and actual perspective FOV; whole-height/curtain framing proposal, no other-plant occlusion claim',
          observed_height_m: vine.h, observed_habit: vine.habit ?? null, effective_habit: curtain ? 'curtain' : 'trunk', observed_ground_y: vine.y,
          eye_height_above_actual_ground_m: 1.7, vertical_fov_deg: verticalFov,
          horizontal_fov_deg: 2 * Math.atan(halfH) * 180 / Math.PI, aspect: a.camera.aspect,
          frame_height_m: frameHeight, frame_width_m: frameWidth, depth_allowance_m: depthAllowance,
          horizontal_range_m: range, aim_height_above_observed_ground_m: vine.h * 0.5, target_world_y: targetY,
          selected_ground_offset_EN_m: offset } };
    }
    a.renderer.render = (scene, camera) => camera?.updateMatrixWorld?.();
    a.setFly(false);
    let eye, target, placement = null;
    if (s.frame === 'structure-local') {
      const THREE = await import('three'); const matrix = a.buildings.matrixOf(s.structure_id);
      if (!matrix) throw Error('Actual K13 building placement is missing');
      eye = new THREE.Vector3(...s.eye).applyMatrix4(matrix);
      target = new THREE.Vector3(...s.target).applyMatrix4(matrix);
      placement = matrix.toArray();
    } else {
      eye = { x: s.eye[0], y: a.terrain.surfaceHeight(s.eye[0], s.eye[1]) + s.eye[2], z: -s.eye[1] };
      target = { x: s.target[0], y: a.terrain.surfaceHeight(s.target[0], s.target[1]) + s.target[2], z: -s.target[1] };
    }
    a.walker.teleport({ local_e: eye.x, local_n: -eye.z, yaw_deg: Math.atan2(target.x - eye.x, eye.z - target.z) * 180 / Math.PI, pitch_deg: -5 });
    a.step();
    a.camera.position.set(eye.x, eye.y, eye.z);
    a.camera.lookAt(target.x, target.y, target.z);
    a.camera.updateMatrixWorld();
    if (s.id === 'wild-vine') {
      const center = a.camera.position.clone().set(s.plant.x, s.camera_basis.target_world_y, s.plant.z);
      const right = a.camera.position.clone().setFromMatrixColumn(a.camera.matrixWorld, 0);
      const references = [
        ['observed-base', center.clone().setY(s.plant.y)],
        ['observed-top', center.clone().setY(s.plant.y + s.plant.h)],
        ['curtain-span-left', center.clone().addScaledVector(right, -s.camera_basis.frame_width_m / 2)],
        ['curtain-span-right', center.clone().addScaledVector(right, s.camera_basis.frame_width_m / 2)],
      ].map(([name, point]) => ({ name, ndc: point.project(a.camera).toArray() }));
      const inFrame = references.every(p => p.ndc.every(Number.isFinite) && Math.abs(p.ndc[0]) <= 0.95 && Math.abs(p.ndc[1]) <= 0.95 && p.ndc[2] >= -1 && p.ndc[2] <= 1);
      s.camera_basis.actual_reference_points_ndc = references;
      s.camera_basis.observed_height_and_curtain_span_in_frame = inFrame;
      if (!inFrame) throw Error('Actual vine height/curtain reference span is outside the review frame');
    }
    a.world.follow(a.camera.position); a.world.aim(a.camera);
    a.trees.update?.(0, a.camera); a.trees.settle?.();
    window.__floraReviewRigs?.get('timber')?.settle?.();
    a.streetTrees.update?.(0, a.camera); a.streetTrees.settle?.();
    a.frontYards.update?.(0, a.camera); a.frontYards.settle?.(a.camera); a.contextCity.update?.(0, a.camera);
    for (const name of ['gardens', 'backYards']) {
      const layer = a[name];
      if (typeof layer?.settle !== 'function' || typeof layer.update !== 'function' || !layer.group?.traverse) throw Error(`${name} actual settle/update/group APIs are required`);
      layer.settle(a.camera);
    }
    a.renderer.render = window.__floraReviewDraw;
    let quietDraw = null;
    for (let draw = 1; draw <= 40; draw++) {
      const before = { ...(a.programWarm?.counters || {}) };
      a.renderer.shadowMap.needsUpdate = true;
      a.renderer.render(a.scene3d, a.camera); a.renderer.getContext().finish();
      const counters = { ...(a.programWarm?.counters || {}) };
      quietDraw = { draws_until_quiet: draw, deferred_in_last_draw: (counters.deferredDraws || 0) - (before.deferredDraws || 0),
        shadow_held_in_last_draw: (counters.shadowHeld || 0) - (before.shadowHeld || 0) };
      if (quietDraw.deferred_in_last_draw === 0 && quietDraw.shadow_held_in_last_draw === 0) break;
      await new Promise(requestAnimationFrame);
    }
    if (quietDraw.deferred_in_last_draw || quietDraw.shadow_held_in_last_draw) throw Error('Programs/shadow programs did not become quiet for the still');
    const distancePlan = async layer => {
      const cropBatches = [], objects = [];
      layer.group.traverse(o => {
        objects.push([o.name, !!o.visible]);
        if (!o.isBatchedMesh || !/^(garden-crops|back-yards-crops):/.test(o.name)) return;
        const slots = [];
        for (const [i, slot] of o._instanceInfo.entries()) if (slot.active) slots.push([i, o.getGeometryIdAt(i), o.getVisibleAt(i)]);
        cropBatches.push({ name: o.name, visible: !!o.visible, slots });
      });
      const payload = JSON.stringify({ objects, cropBatches });
      const sha = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(payload)))].map(b => b.toString(16).padStart(2, '0')).join('');
      return { stats: JSON.parse(JSON.stringify(layer.stats)), plan_sha256: sha, object_count: objects.length,
        crop_batches: cropBatches.map(b => ({ name: b.name, active_slots: b.slots.length, visible_slots: b.slots.filter(s => s[2]).length,
          geometry_visibility_counts: [...b.slots.reduce((counts, slot) => { const key = `${slot[1]}:${slot[2]}`; counts.set(key, (counts.get(key) || 0) + 1); return counts; }, new Map())].sort((p, q) => p[0].localeCompare(q[0])) })) };
    };
    const beforePlans = { garden: await distancePlan(a.gardens), backyard: await distancePlan(a.backYards) };
    // Repeat the existing APIs at exactly the same eye and zero time delta;
    // neither stable statistics nor unchanged geometry/visibility are assumed.
    a.gardens.settle(a.camera); a.backYards.settle(a.camera);
    a.gardens.update(0, a.camera); a.backYards.update(0, a.camera);
    const verificationBefore = { ...(a.programWarm?.counters || {}) };
    a.renderer.shadowMap.needsUpdate = true;
    a.renderer.render(a.scene3d, a.camera); a.renderer.getContext().finish();
    const verificationAfter = { ...(a.programWarm?.counters || {}) };
    quietDraw.stability_verification_draws = 1;
    quietDraw.deferred_in_last_draw = (verificationAfter.deferredDraws || 0) - (verificationBefore.deferredDraws || 0);
    quietDraw.shadow_held_in_last_draw = (verificationAfter.shadowHeld || 0) - (verificationBefore.shadowHeld || 0);
    if (quietDraw.deferred_in_last_draw || quietDraw.shadow_held_in_last_draw) throw Error('Programs became unquiet during zero-delta distance-plan verification');
    const afterPlans = { garden: await distancePlan(a.gardens), backyard: await distancePlan(a.backYards) };
    const distanceProof = Object.fromEntries(['garden', 'backyard'].map(name => [name, { before: beforePlans[name], after: afterPlans[name],
      stable: JSON.stringify(beforePlans[name]) === JSON.stringify(afterPlans[name]),
      method: 'Required actual settle(camera), then repeated settle(camera), update(0,camera), real raster/shadow draw and observed stats plus geometry/visibility-plan digest comparison' }]));
    const lod = layer => ({ stems: layer?.stats?.grown?.stems || 0, fading: layer?.stats?.grown?.fading ?? null });
    const quiet = { programs: { ...window.__floraReviewProgramState(), ...quietDraw }, lod: { timber: lod(a.trees), street: lod(a.streetTrees), front: lod(a.frontYards) },
      garden_distance_plan_settled: distanceProof.garden.stable, backyard_distance_plan_settled: distanceProof.backyard.stable, distance_plan_proof: distanceProof };
    if (!quiet.garden_distance_plan_settled || !quiet.backyard_distance_plan_settled) throw Error('Actual garden/backyard distance plans or stats changed during zero-delta settlement/draw');
    if ((quiet.programs.counters.failed || 0) !== 0) throw Error('Actual program warmer recorded a shader compilation failure');
    for (const [name, q] of Object.entries(quiet.lod)) if (q.stems && q.fading !== 0) throw Error(`${name} LOD dissolve is still active`);
    let evergreenProbe = null;
    if (s.id === 'front-evergreen') {
      const ref = s.plant_ref;
      const stem = window.__floraReviewEvergreens.find(p => Math.hypot(p.x - ref.e, p.z + ref.n) < 0.01);
      const slots = [], matrix = a.camera.matrixWorld.clone();
      a.frontYards.group.traverse(o => {
        if (!o.isBatchedMesh || !o.name.endsWith('-leaves')) return;
        for (const [i, slot] of o._instanceInfo.entries()) {
          if (!slot.active || !o.getVisibleAt(i)) continue;
          o.getMatrixAt(i, matrix);
          if (Math.hypot(matrix.elements[12] - ref.e, matrix.elements[14] + ref.n) < 0.01) slots.push({ batch: o.name, instance: i, geometry: o.getGeometryIdAt(i) });
        }
      });
      evergreenProbe = { source_record: ref, observed_stem: stem || null, visible_leaf_slots: slots };
    }
    let shelterProbe = null;
    if (s.frame === 'structure-local') {
      const targetBatches = a.buildings.batches.filter(b => (b.userData.batchIndex || []).includes(s.structure_id));
      const observed = targetBatches.map(b => {
        const m = b.material, props = a.renderer.properties.get(m), program = props.currentProgram;
        const uniforms = props.uniforms || {}, active = program?.getUniforms?.().map || {};
        return { batch_name: b.name, structure_ids: [...new Set(b.userData.batchIndex.filter(Boolean))], material_name: m.name,
          season_exposure: m.userData.seasonExposure || null, compiled: !!program,
          has_snow_uniform: Object.hasOwn(uniforms, 'uChiSnow') || Object.hasOwn(active, 'uChiSnow'),
          has_season_kind_uniform: Object.hasOwn(uniforms, 'uChiSeasonKind') || Object.hasOwn(active, 'uChiSeasonKind') };
      });
      const sheltered = observed.filter(b => b.season_exposure === 'sheltered-foliage'), outside = observed.filter(b => b.season_exposure !== 'sheltered-foliage');
      if (!sheltered.length || !outside.length || sheltered.some(b => !b.compiled || b.has_snow_uniform || b.has_season_kind_uniform)) throw Error('Actual K13 sheltered foliage must be compiled without the exterior snow/season-kind wrapper');
      const { seasonUniforms } = await import('/walk/js/season.js');
      if (seasonUniforms.uChiSnow.value === 1 && !outside.some(b => b.compiled && b.has_snow_uniform && b.has_season_kind_uniform)) throw Error('Actual unflagged K13 target material lost its exterior seasonal wrapper');
      shelterProbe = { structure_id: s.structure_id, archetype: 'k13_conservatories', original_material_role: 'k13_foliage', source_role_verified: s.source_role_verified,
        season_snow_uniform: seasonUniforms.uChiSnow.value, sheltered_batches: sheltered, unflagged_target_batches: outside,
        camera_frame: s.frame, placement_matrix: placement, local_eye_xyz: s.eye, local_target_xyz: s.target,
        world_eye_xyz: a.camera.position.toArray(), world_target_xyz: [target.x, target.y, target.z],
        scope: 'Only original K13 foliage is sheltered. Unflagged target materials keep the existing patch; final images must establish visible exterior snow and the retained indoor foliage color.' };
    }
    return { eye: a.camera.position.toArray(), ratio: a.renderer.getPixelRatio(), detail: a.detail, season: a.season.current, sunDate: a.season.sunDate,
      pose: s, quiet, evergreen_probe: evergreenProbe, shelter_probe: shelterProbe,
      vine_probe: s.id === 'wild-vine' ? { observed_in_current_build: window.__floraReviewVines.some(v => v.x === s.plant.x && v.z === s.plant.z && v.species === s.plant.species), plant: s.plant, camera_on_dry_ground: !a.terrain.isWater(s.eye[0], s.eye[1]),
        camera_basis: { ...s.camera_basis, actual_eye_world: a.camera.position.toArray(), actual_target_world: [target.x, target.y, target.z], actual_effective_vertical_fov_deg: a.camera.getEffectiveFOV() } } : null,
      garden: { ...a.gardens.stats }, backyard: { ...a.backYards.stats }, front: { ...a.frontYards.stats }, street: { ...a.streetTrees.stats }, streetRecords: a.streetTrees.records?.length ?? 0, timber: { ...a.trees.stats },
      problems: a.problems, device: a.device, ktx2: a.ktx2 };
  }, spec);
  const shot = async (name, metadata) => {
    const file = `${year}-${viewport}-${name}.jpg`;
    await page.screenshot({ path: path.join(out, file), type: 'jpeg', quality: 88, timeout: 300000 });
    report.screenshots.push({ file, sha256: hash(path.join(out, file)), ...metadata }); save();
    return file;
  };
  for (const tier of tiers) {
    boundOK();
    await page.evaluate(async d => { const a = __chicago4d; a.renderer.render = (s, c) => c?.updateMatrixWorld?.(); await a.setDetail(d); await window.__floraReviewWaitForPrograms(); a.step(); }, tier);
    for (const season of seasons) {
      boundOK();
      await page.evaluate(async s => { const a = __chicago4d; a.renderer.render = (x, c) => c?.updateMatrixWorld?.(); await a.season.set(s); await window.__floraReviewWaitForPrograms(); a.step(); }, season);
      for (const stand of stands) {
        const state = await position(stand);
        check(state.detail === tier && state.season === season && state.sunDate === expectedDate(season), `${tier}/${season}/${stand.id}: actual setting and date`, { detail: state.detail, season: state.season, sunDate: state.sunDate });
        if (year === '1812' || year === '1835') check(state.garden.gardens === data[`gardens/${year}.json`].gardens.length && state.garden.season === season, 'Actual garden layer retains its year and season', state.garden);
        if (year === '1904') check(state.backyard.season === season && state.front.mode === season, 'Back and front planting receive the same season', { backyard: state.backyard.season, front: state.front.mode });
        if (year === '1871') check(state.street.context === data['context/1871.json'].trees.length && state.streetRecords === data['street_trees/1871.json'].trees.length + (data['street_trees/1871.json'].ground_trees?.length ?? 0) && state.street.burnt === 0,
          'Before-fire context and street/ground records retained once and unburnt', { context: state.street.context, streetRecords: state.streetRecords, burnt: state.street.burnt });
        const row = { tier, season, stand: stand.id, ...state };
        if (capture.has(`${tier}:${season}`)) row.image = await shot(`${tier}-${season}-${stand.id}`, { tier, season, stand: stand.id, sunDate: state.sunDate });
        report.rows.push(row); save();
        console.log(`VIEW ${year} ${viewport} ${tier} ${season} ${stand.id}`);
      }
    }
  }
  if (opts.motion !== 'off') {
    const stand = stands[0], tier = tiers[0];
    await page.evaluate(async d => {
      const a = __chicago4d; a.renderer.render = (s, c) => c?.updateMatrixWorld?.();
      await a.setDetail(d); await a.season.set('summer'); await window.__floraReviewWaitForPrograms();
    }, tier);
    await position(stand);
    for (const [clock, advance] of [[0, 0], [5.5, 5.5]]) {
      await page.evaluate(async ({ clock, advance }) => {
        const a = __chicago4d;
        const gust = await import('/walk/js/wind-gust.js');
        gust.setGustClock(clock); gust.syncGustUniform();
        a.trees.update?.(advance, a.camera);
        a.streetTrees.update?.(advance, a.camera);
        a.frontYards.update?.(advance, a.camera);
        a.backYards.update?.(advance, a.camera);
        a.gardens.update?.(advance, a.camera);
      }, { clock, advance });
      const state = await position(stand);
      const image = await shot(`wind-${clock.toString().replace('.', '_')}-${tier}-${stand.id}`, { tier, season: 'summer', stand: stand.id, gust_clock_seconds: clock });
      report.motion.push({ gust_clock_seconds: clock, existing_layer_clock_advance_seconds: advance, image, state }); save();
    }
    report.motion_method = 'Two diagnostic stills with all non-plant animation held, the shared gust explicitly set to 0 and5.5s and existing woody layer clocks advanced by5.5s. Real app plant shaders and shadows render both. Visual review is required; no motion-quality or frame-rate assertion is manufactured from JPEG hashes.';
  }
  if (year === '1871' && opts.fire !== 'off') {
    const stand = stands.find(s => s.id === 'court-trees') || stands[0];
    await page.evaluate(async () => { const a = __chicago4d; a.renderer.render = (s, c) => c?.updateMatrixWorld?.(); await a.season.set('summer'); await window.__floraReviewWaitForPrograms(); });
    for (const [id, iso] of [['before', null], ['catching', '1871-10-09T01:32'], ['burnt', '1871-10-10T08:30'], ['rewound', '1871-10-08T20:50'], ['reset', null]]) {
      await page.evaluate(async at => { const a = __chicago4d; a.renderer.render = (s, c) => c?.updateMatrixWorld?.(); await a.fire.set(at, { light: false }); a.streetTrees.settle?.(); }, iso);
      let state = await position(stand);
      if (id === 'catching') { await page.evaluate(() => __chicago4d.fire.warm(8)); state = await position(stand); }
      const fire = await page.evaluate(() => ({ at: __chicago4d.fire.time(), snapshot: __chicago4d.fire.snapshot(), court: __chicago4d.fire.stateAt(516, -328), burnt: __chicago4d.streetTrees.stats.burnt }));
      const phase = ({ before: 'none', catching: 'burning', burnt: 'burnt', rewound: 'before', reset: 'none' })[id];
      check(fire.at === iso && fire.court.phase === phase && (id === 'burnt' ? fire.burnt > 0 : id === 'catching' ? true : fire.burnt === 0),
        `Fire ${id}: actual mapped burn state`, { at: fire.at, burnt: fire.burnt, court: fire.court.phase });
      const row = { id, ...fire, scene: state, light: false, purpose: 'Same daylight/season comparison of burn state; fire time controls charring, sky deliberately held.' };
      row.image = await shot(`fire-${id}-${state.detail}-${stand.id}`, { fire: iso, tier: state.detail, season: state.season, stand: stand.id });
      report.fire.push(row); save();
    }
  }
  await page.evaluate(() => { window.__floraReviewUnwrap?.(); __chicago4d.setAnimationHold(true); });
  // Use the original smoke's real in-flight image/blob/KTX2 counters and quiet
  // interval; network-idle alone cannot say a completed response was decoded.
  report.picture_teardown = await settlePictureWork(page, () => pictureFiles.size); save();
  check(report.picture_teardown.settled, 'Original picture drain finishes before teardown', report.picture_teardown);
  await context.close(); context = null;
  check(report.page_errors.length === 0 && report.shader_errors.length === 0 && report.picture_errors.length === 0, 'No page, shader or picture errors', { page: report.page_errors, shaders: report.shader_errors, pictures: report.picture_errors });
  check(!report.failed_responses.some(r => r.required) && !report.failed_requests.some(r => r.required), 'No missing local application/data/asset or other failed mandatory request', { responses: report.failed_responses, requests: report.failed_requests, separately_retained_transport_cancellations: report.canceled_requests.length });
  assert.equal(hash(stockSmoke), stockSha, 'Original picture helper source changed');
  boundOK(); report.complete = true; report.completed_utc = new Date().toISOString(); save();
  console.log(`PASS ${year} ${viewport}: ${report.rows.length} state views, ${report.screenshots.length} stills; source ${opts.head}, tree ${opts.tree}; no performance claim`);
} catch (error) {
  report.failure = String(error?.stack || error); save(); throw error;
} finally {
  await context?.close(); await browser?.close(); await new Promise(r => server.close(r));
}
