// scratch: H22 look shots. node shots.mjs <outdir> <asset> <lod> <w> <h> [poses]
import { chromium } from 'playwright';
import fs from 'node:fs';
const [out, asset, lod = '0', w = '640', h = '720', poseList = 'walk,turn,reach', views = 'three-quarter,rear-three-quarter', zoom = '3.2'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.log('pageerror', e.message));
const POSES = {
  walk: [],
  turn: [['spine_02', 'y', 7], ['spine_03', 'y', 13], ['neck_01', 'y', 20], ['head', 'y', 30]],
  breath: [['spine_02', 'x', 3.6], ['spine_03', 'x', 2.2], ['clavicle_l', 'z', -3.2], ['clavicle_r', 'z', 3.2], ['neck_01', 'x', -2.2], ['head', 'x', -2.2]],
  reach: [['clavicle_r', 'z', 8], ['upperarm_r', 'x', -75], ['lowerarm_r', 'x', -20]],
  up: [['clavicle_l', 'z', -12], ['upperarm_l', 'x', -110], ['lowerarm_l', 'x', -15]],
  across: [['clavicle_r', 'y', 8], ['upperarm_r', 'x', -60], ['upperarm_r', 'y', 45], ['lowerarm_r', 'x', -30]],
};
for (const pose of poseList.split(',')) {
  const still = pose !== 'walk';
  for (const view of views.split(',')) {
    const url = `http://127.0.0.1:8765/tools/human_walk_strip.html?asset=${asset}&lod=${lod}&manual=1&prints=0&view=${view}&w=${w}&h=${h}&zoom=${zoom}${process.env.HIDE ? "&hide=" + process.env.HIDE : ""}&${process.env.EXTRA ?? ""}&aimbone=${process.env.AIM ?? "spine_03"}${still ? '&speed=0.0001' : ''}`;
    await page.goto(url);
    await page.waitForFunction(() => window.__strip && (window.__strip.error || window.__strip.actor?.body), null, { timeout: 120000 });
    await page.evaluate(() => window.__strip.ready);
    const err = await page.evaluate(() => window.__strip.error);
    if (err) { console.log(err); continue; }
    await page.evaluate(async ({ turns, still }) => {
      const s = window.__strip, T = s.THREE;
      s.step(still ? 2.0 : 1.3, { render: false });
      const root = s.actor.root, bones = {};
      s.actor.body.scene.traverse((o) => { if (o.isBone) bones[o.name] = o; });
      root.updateMatrixWorld(true);
      // the test's axes are the figure's own (it faces +z at bind); here the root turns it
      const rq = root.getWorldQuaternion(new T.Quaternion());
      const AX = { x: new T.Vector3(1, 0, 0), y: new T.Vector3(0, 1, 0), z: new T.Vector3(0, 0, 1) };
      for (const [bn, axis, deg] of turns) {
        const b = bones[bn]; if (!b) continue;
        b.parent.updateWorldMatrix(true, false);
        const pq = b.parent.getWorldQuaternion(new T.Quaternion()), wq = pq.clone().multiply(b.quaternion);
        const ax = AX[axis].clone().applyQuaternion(rq);
        b.quaternion.copy(pq.invert().multiply(new T.Quaternion().setFromAxisAngle(ax, deg * Math.PI / 180).multiply(wq)));
        root.updateMatrixWorld(true);
      }
      s.render();
    }, { turns: POSES[pose], still });
    const png = await page.evaluate(() => window.__strip.renderer.domElement.toDataURL('image/png'));
    fs.writeFileSync(`${out}/${asset}-lod${lod}-${pose}-${view}.png`, Buffer.from(png.split(',')[1], 'base64'));
    console.log('wrote', pose, view);
  }
}
await browser.close();
