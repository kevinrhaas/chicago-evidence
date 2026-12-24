const { chromium } = require('playwright');
const fs = require('fs');
const [,, which, asset, outDir, vw, vh, scale] = process.argv;
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: +vw, height: +vh }, deviceScaleFactor: +scale });
  page.on('pageerror', (e) => console.log('pageerror', e.message));
  const url = `http://127.0.0.1:8765/tools/human_walk_strip.html?asset=${asset}&lod=0&manual=1&prints=0&view=front&w=${vw}&h=${vh}&zoom=1.6&aimy=1.3`;
  await page.goto(url);
  await page.waitForFunction(() => window.__strip && window.__strip.actor, null, { timeout: 600000 });
  await page.evaluate(() => window.__strip.ready);
  const frames = [0, 40, 80, 120, 155];
  const res = await page.evaluate(async (frames) => {
    const S = window.__strip, actor = S.actor, THREE = S.THREE;
    actor.walkPath = () => {}; actor.stopPath?.();
    for (let i = 0; i < 30; i++) S.step(1 / 30, { render: false });
    const sc = actor.body.scene;
    let skel = null; sc.traverse((o) => { if (!skel && o.isSkinnedMesh) skel = o.skeleton; });
    const inv = new Map(); skel.bones.forEach((b, i) => inv.set(b, skel.boneInverses[i]));
    const B = {}; sc.traverse((o) => { if (o.isBone) B[o.name] = o; });
    const bindQ = (b) => { const m = inv.get(b.parent).clone().multiply(inv.get(b).clone().invert()); const p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); m.decompose(p, q, s); return q.normalize(); };
    const DEG = Math.PI / 180, X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1);
    const turn = (b, axFig, deg) => { sc.updateMatrixWorld(true); const fq = sc.getWorldQuaternion(new THREE.Quaternion()); const ax = axFig.clone().applyQuaternion(fq); const qP = b.parent.getWorldQuaternion(new THREE.Quaternion()); const qR = new THREE.Quaternion().setFromAxisAngle(ax, deg * DEG); b.quaternion.premultiply(qP.clone().invert().multiply(qR).multiply(qP)); };
    let lift = 0;
    const pose = () => {
      for (const s of ['l', 'r']) {
        for (const n of [`upperarm_${s}`, `lowerarm_${s}`, `hand_${s}`]) B[n].quaternion.copy(bindQ(B[n]));
        turn(B[`upperarm_${s}`], Z, s === 'l' ? -75 : 75);
        turn(B[`upperarm_${s}`], X, -lift);
        turn(B[`lowerarm_${s}`], X, -10 * lift / 155);
      }
    };
    const j = actor.joints, orig = j.apply;
    j.apply = function () { pose(); return orig.call(this); };
    const shots = [];
    for (const f of frames) {
      lift = f;
      S.step(1 / 30);
      shots.push(S.renderer.domElement.toDataURL('image/png'));
    }
    return shots;
  }, frames);
  fs.mkdirSync(outDir, { recursive: true });
  res.forEach((d, i) => fs.writeFileSync(`${outDir}/${which}-${frames[i]}.png`, Buffer.from(d.split(',')[1], 'base64')));
  await browser.close();
})();
