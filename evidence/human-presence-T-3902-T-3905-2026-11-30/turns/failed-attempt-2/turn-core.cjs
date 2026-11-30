// SPDX-License-Identifier: GPL-3.0-or-later
// Regenerated review evidence. The lost earlier images and receipts are not recovered.
const fs = require('node:fs/promises');
const path = require('node:path');

module.exports = async function turnCore({ page, out, draw, record }) {
  const result = { diagnostic: 'Actual published 1904 city and native John J. Glessner. Temporary court path, daily routine held, native human layer sampled at 30 Hz; no archival action claimed.', tiers: {} };
  for (const [tier, viewport, lod] of [['full', { width: 1280, height: 800 }, 0], ['light', { width: 390, height: 780 }, 2]]) {
    await page.setViewportSize(viewport);
    await page.evaluate(async ({ tier, lod }) => {
      const c = window.__chicago4d;
      if (!c?.ready || c.year !== '1904') throw Error('The published 1904 city is not ready');
      c.renderer.setAnimationLoop(null); c.setAnimationHold(true);
      c.navigator?.dock?.(); c.popup?.close?.(); document.exitPointerLock?.();
      if (!c.__turnOriginalDays && c.days) { c.__turnOriginalDays = c.days.update; c.days.update = () => {}; }
      await c.setDetail(tier); c.humans.setShown(true); c.setFly(false);
      c.walker.teleport({ local_e: 1362.5, local_n: -3238, yaw_deg: 307, pitch_deg: -10 });
      c.camera.fov = 62; c.camera.aspect = innerWidth / innerHeight; c.camera.updateProjectionMatrix();
      const a = c.humans.get('glessner_john_j');
      if (!a || c.humans.external?.('glessner_john_j')) throw Error('The native standing John actor is unavailable');
      a.setIndoors(false); a.stopPath(); a.instance.lod = { policy: 'fixed', fixed: lod };
      await a.setLod(lod);
      if (a.body?.assetId !== 'glessner_john_j_1904') throw Error('The native John asset was not used');
      if (!a.gait?.bound || !a.body?.clips?.has('walk')) throw Error('John lacks the shipping walk clip/gait');
      const vector = () => a.root.position.clone().set(0, 0, 0), v = vector();
      const aim = () => {
        const at = a.root.getWorldPosition(vector()); at.y += .95;
        c.camera.lookAt(at); c.camera.updateMatrixWorld(true);
        c.world.follow(c.camera.position); c.world.aim(c.camera); c.terrain.updateGroundReach(c.camera.position);
      };
      a.heading = 90; a.place();
      for (let i = 0; i < 90; i++) c.humans.update(1 / 30, c.camera, null, 1 / 30);
      const route = Array.from({ length: 17 }, (_, i) => {
        const t = i * Math.PI / 32;
        return { e: 1357 + 2.5 * Math.sin(t), n: -3234.2 - 2.5 * (1 - Math.cos(t)) };
      });
      a.walkPath(route); aim();
      const joint = (part, side) => a.body.scene.getObjectByName(part + '_' + side).getWorldPosition(vector());
      const sole = { l: [], r: [] };
      for (const mesh of a.body.meshes) {
        const { position: p, skinIndex: si, skinWeight: sw } = mesh.geometry.attributes;
        if (!si || !sw) continue;
        for (let i = 0; i < p.count; i += lod >= 2 ? 1 : 5) for (const side of ['l', 'r']) {
          let weight = 0;
          for (let k = 0; k < 4; k++) if (['foot_' + side, 'ball_' + side].includes(mesh.skeleton.bones[si.getComponent(i, k)]?.name)) weight += sw.getComponent(i, k);
          if (weight > .95) sole[side].push({ mesh, i });
        }
      }
      const contacts = { l: null, r: null }, finished = [], trace = [];
      let elapsed = 0, serial = 0;
      const delta = (x, y) => Math.atan2(Math.sin(x - y), Math.cos(x - y));
      const read = () => {
        // This override refreshes SkinnedMesh.bindMatrixInverse. Generic
        // updateWorldMatrix would incorrectly double-count the actor's travel.
        a.root.updateMatrixWorld(true);
        const row = { t: elapsed, e: a.e, n: a.n, rootY: a.root.position.y, heading: a.heading, state: a.state,
          lod: a.lod, phase: a.gait.phase, gaitWeight: a.gait.weight, gaitMode: a.gait.mode, feet: {} };
        for (const side of ['l', 'r']) {
          const A = joint('foot', side), B = joint('ball', side), yaw = Math.atan2(B.x - A.x, B.z - A.z);
          const phase = ((a.gait.phase - (side === 'l' ? 0 : .5)) % 1 + 1) % 1;
          row.feet[side] = { ankle: A.toArray(), ball: B.toArray(), yaw_deg: yaw * 180 / Math.PI, phase };
          if (elapsed > 1 && a.state === 'walking' && a.gait.weight === 1 && phase > .14 && phase < .30) {
            let contact = contacts[side];
            if (!contact) {
              let low = Infinity;
              const points = sole[side].map(p => { p.mesh.getVertexPosition(p.i, v); p.mesh.localToWorld(v); low = Math.min(low, v.y); return { ...p, at: v.clone() }; });
              contact = contacts[side] = { id: ++serial, side, start: elapsed, end: elapsed, heading0: a.heading, headingNow: a.heading,
                yaw0: yaw, yawNow: yaw, ball0: B.clone(), root_y_start: a.root.position.y, sole_start_above_root_mm: 1000 * (low - a.root.position.y),
                ball_slide_mm: 0, skin_slide_mm: 0, skin: points.filter(p => p.at.y < low + .008) };
            }
            contact.end = elapsed; contact.headingNow = a.heading; contact.yawNow = yaw;
            contact.ball_slide_mm = Math.max(contact.ball_slide_mm, 1000 * Math.hypot(B.x - contact.ball0.x, B.z - contact.ball0.z));
            for (const p of contact.skin) { p.mesh.getVertexPosition(p.i, v); p.mesh.localToWorld(v); contact.skin_slide_mm = Math.max(contact.skin_slide_mm, 1000 * Math.hypot(v.x - p.at.x, v.z - p.at.z)); }
            row.feet[side].contact = { id: contact.id, side, start: contact.start,
              body_turn_deg: Math.abs(delta(a.heading * Math.PI / 180, contact.heading0 * Math.PI / 180)) * 180 / Math.PI,
              shoe_turn_deg: Math.abs(delta(yaw, contact.yaw0)) * 180 / Math.PI,
              ball_slide_mm: contact.ball_slide_mm, skin_slide_mm: contact.skin_slide_mm, skin_points: contact.skin.length,
              sole_start_above_root_mm: contact.sole_start_above_root_mm, root_y_start: contact.root_y_start, root_y_now: a.root.position.y };
          } else if (contacts[side]) {
            const { skin, ball0, ...contact } = contacts[side]; finished.push({ ...contact, skin_points: skin.length }); contacts[side] = null;
          }
        }
        return row;
      };
      const bounds = () => {
        a.root.updateMatrixWorld(true);
        let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
        a.body.scene.traverse(m => {
          if (!m.isSkinnedMesh || !m.visible || m.material?.visible === false) return;
          for (let i = 0; i < m.geometry.attributes.position.count; i += 19) {
            m.getVertexPosition(i, v); m.localToWorld(v); v.project(c.camera);
            if (v.z < -1 || v.z > 1) continue;
            minX = Math.min(minX, v.x); maxX = Math.max(maxX, v.x); minY = Math.min(minY, v.y); maxY = Math.max(maxY, v.y);
          }
        });
        return { method: 'actual skinned body vertices, stride 19; visible images also reviewed', ndc: { minX, maxX, minY, maxY },
          in_frame: [minX, maxX, minY, maxY].every(Number.isFinite) && minX >= -1 && maxX <= 1 && minY >= -1 && maxY <= 1 };
      };
      let label = document.getElementById('regenerated-city-turn');
      if (!label) { label = document.createElement('div'); label.id = 'regenerated-city-turn'; label.style.cssText = 'position:fixed;z-index:99999;left:8px;right:8px;top:8px;padding:5px;background:#ffffffe8;color:#111;font:13px system-ui;pointer-events:none'; document.body.appendChild(label); }
      const hud = document.getElementById('hud'); if (hud) hud.style.visibility = 'hidden';
      c.__regeneratedTurn = { aim, bounds, trace,
        advance() { elapsed += 1 / 30; c.humans.update(1 / 30, c.camera, null, 1 / 30); const row = read(); trace.push(row); return row; },
        label(text) { label.textContent = tier.toUpperCase() + ' · John J. Glessner · regenerated diagnostic path / routine held / 30 Hz · ' + text; },
        result() { return { tier, lod, route, viewport: { width: innerWidth, height: innerHeight, deviceScaleFactor: devicePixelRatio },
          camera: { world: c.camera.position.toArray(), fov: c.camera.fov, aspect: c.camera.aspect }, time: c.timeOfDay?.current,
          actor: { id: a.id, person: a.personId, asset: a.instance.appearance.asset_id, bodyAsset: a.body.assetId, clips: [...a.body.clips.keys()], lod: a.lod }, trace, contacts: finished,
          pool: c.humans.expressionStats, bounds: bounds(), stats: c.stats() }; },
      };
    }, { tier, lod });
    let first = null, selected = null;
    const frames = [];
    for (let i = 0; i < 180; i++) {
      const row = await page.evaluate(() => window.__chicago4d.__regeneratedTurn.advance());
      for (const foot of Object.values(row.feet)) {
        const contact = foot.contact;
        if (!contact || selected) continue;
        if (!first || first.id !== contact.id) {
          first = { ...contact, t: row.t };
          await page.evaluate(() => { const p = window.__chicago4d.__regeneratedTurn; p.aim(); p.label('flat contact begins'); });
          await draw(); await page.screenshot({ path: path.join(out, tier + '-contact-start.png') });
          first.bounds = await page.evaluate(() => window.__chicago4d.__regeneratedTurn.bounds());
        }
        if (first.id === contact.id && contact.body_turn_deg > 1 && contact.skin_points > 0) {
          selected = { start: first, end: contact, frame: row };
          await page.evaluate(contact => window.__chicago4d.__regeneratedTurn.label('body turns ' + contact.body_turn_deg.toFixed(2) + '° / planted shoe ' + contact.shoe_turn_deg.toFixed(3) + '°'), contact);
          await draw(); await page.screenshot({ path: path.join(out, tier + '-contact-turn.png') });
          selected.endBounds = await page.evaluate(() => window.__chicago4d.__regeneratedTurn.bounds());
          frames.push(tier + '-contact-start.png', tier + '-contact-turn.png');
        }
      }
    }
    await page.evaluate(() => { const p = window.__chicago4d.__regeneratedTurn; p.aim(); p.label('route completed / closing steps'); });
    await draw(); await page.screenshot({ path: path.join(out, tier + '-complete.png') }); frames.push(tier + '-complete.png');
    const data = await page.evaluate(() => window.__chicago4d.__regeneratedTurn.result());
    result.tiers[tier] = { ...data, selected_contact: selected, screenshots: frames };
    await fs.writeFile(path.join(out, 'city-turn.json'), JSON.stringify(result, null, 2) + '\n');
    await record?.(tier, result.tiers[tier]);
    console.log(tier.toUpperCase(), JSON.stringify({ contact: selected?.end, actor: data.actor, bounds: data.bounds, pool: data.pool }));
  }
  return result;
};
