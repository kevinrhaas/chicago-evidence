// Helper-only actual-app evidence. Called by the expression worker's single browser.
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');

export async function captureTownPhoto({ page, out, profile, renderName = '__photoNativeRender' }) {
  const label = 'town-' + String(profile ?? 'desktop').replace(/[^a-z0-9_-]/gi, '-');
  const report = { schema: 3, profile, freshCapture: true, startedAt: new Date().toISOString(), captures: [], checks: {}, navigation: [],
    diagnostics: { city: 'Native published 1904 city required; see actual before.year and checks.', cameraAndClocksHeldForReview: true,
      nativeCameraFov: 62, nativeRenderer: renderName, privateWorldActor: 'intentional unnamed local extra',
      leaseObserver: 'Counts the actual acquired lease release and forwards its implementation unchanged.',
      sharedLifetime: 'Sarah remains selected and portrait-owned; shared vault/skin maps should remain live until later Remove.' }, failure: null };
  await mkdir(out, { recursive: true });
  report.helperSha256 = hash(await readFile(new URL(import.meta.url)));
  const capture = async suffix => {
    const file = label + '-' + suffix + '.png';
    await page.screenshot({ path: path.join(out, file) });
    const bytes = await readFile(path.join(out, file));
    report.captures.push({ file, sha256: hash(bytes), bytes: bytes.length });
  };
  const routeSnapshot = async (phase, step) => {
    const data = await page.evaluate(() => {
      const a = window.__chicago4d, button = document.querySelector('.person-town-preview');
      const node = n => {
        if (!n) return null;
        const css = getComputedStyle(n), r = n.getBoundingClientRect();
        return { tag: n.tagName, id: n.id, className: String(n.className).slice(0, 180), hidden: n.hidden,
          hiddenAttribute: n.hasAttribute('hidden'), disabled: n.disabled ?? null, ariaHidden: n.getAttribute('aria-hidden'),
          display: css.display, visibility: css.visibility, opacity: css.opacity,
          rect: { x: r.x, y: r.y, width: r.width, height: r.height } };
      };
      const ancestors = []; for (let p = button?.parentElement; p; p = p.parentElement) ancestors.push(node(p));
      const settings = document.querySelector('#nav-app-settings'), panel = document.getElementById('panel');
      return { navigatorApp: a?.navigator?.app, navigatorLevel: a?.navigator?.level, navigatorDetent: a?.navigator?.detent,
        hudTab: a?.hud?.tab, hudPanelOpen: a?.hud?.panelOpen?.(), settingsScreen: node(settings),
        panelParentId: panel?.parentElement?.id, settingsBody: node(document.querySelector('.panel-body[data-panel="settings"]')),
        youTab: { selected: document.querySelector('.set-tab[data-set-tab="you"]')?.getAttribute('aria-selected') },
        youGroup: node(document.querySelector('.settings-group[data-set-pane="you"]')), button: node(button), ancestors,
        openDialogs: [...document.querySelectorAll('dialog[open]')].map(n => ({ id: n.id, className: n.className })),
        choicePhotoId: a?.person?.choice?.photo_template ?? null, photoState: a?.person?.photoTemplate?.state ?? null };
    });
    report.navigation.push({ phase, step, at: new Date().toISOString(), ...data });
    return data;
  };
  const openTownPanel = async phase => {
    await routeSnapshot(phase, 'before-native-settings');
    try {
      await page.evaluate(() => window.__chicago4d.navigator.open(2));
      // The registry's real Settings app moves #panel into its mounted screen.
      // hud.selectTab alone changes the section without awaiting that host move.
      await page.locator('.nav-app[data-app="settings"]').click({ timeout: 30000 });
      await page.waitForFunction(() => {
        const a = window.__chicago4d, screen = document.getElementById('nav-app-settings');
        return a.navigator.app === 'settings' && screen && !screen.hidden
          && screen.contains(document.getElementById('panel')) && a.hud.panelOpen();
      }, null, { timeout: 30000 });
      await routeSnapshot(phase, 'settings-mounted');
      await page.locator('.set-tab[data-set-tab="you"]').click({ timeout: 30000 });
      await page.waitForFunction(() => {
        const group = document.querySelector('.settings-group[data-set-pane="you"]');
        return document.querySelector('.set-tab[data-set-tab="you"]')?.getAttribute('aria-selected') === 'true'
          && group && !group.hidden && !document.querySelector('.panel-body[data-panel="settings"]')?.hidden;
      }, null, { timeout: 30000 });
      const data = await routeSnapshot(phase, 'before-preview-visible-click');
      if (!data.button || data.button.hidden || data.button.disabled) throw Error('Town preview button itself is unavailable: ' + JSON.stringify(data));
      if (data.ancestors.some(n => n.hidden || n.display === 'none' || n.visibility === 'hidden')) throw Error('Town preview has a hidden ancestor after the native route: ' + JSON.stringify(data));
      await page.locator('.person-town-preview').click({ timeout: 30000 });
      await page.waitForSelector('dialog.photo-town-preview[open]', { timeout: 30000 });
      await routeSnapshot(phase, 'town-dialog-open');
    } catch (error) { await routeSnapshot(phase, 'route-failed'); throw error; }
  };
  let installed = false;
  try {
    await page.evaluate(() => document.querySelector('dialog.person-creator .pc-close')?.click());
    await page.waitForFunction(() => !document.querySelector('dialog.person-creator[open]'));
    installed = true;
    report.before = await page.evaluate(async () => {
      const a = window.__chicago4d, skin = await import('./js/human-skin.js');
      if (!a?.ready || a.year !== '1904' || a.person.photoTemplate?.state !== 'ready') throw Error('Native 1904 town and selected fitted face must be ready.');
      if (!a.humans.shown) throw Error('People must be shown for actual-town proof.');
      const { PHOTO_TOWN_EXTRA_PREFIX } = await import('./js/photo-town-preview.js');
      const camera = a.camera;
      window.__townPhotoProof = { originalActors: [], camera: { position: camera.position.toArray(), quaternion: camera.quaternion.toArray(),
        up: camera.up.toArray(), fov: camera.fov, aspect: camera.aspect, near: camera.near, far: camera.far },
        walker: { ...a.walker.state }, acquire: a.person.acquirePhotoTemplate, leaseObserved: [], resources: null,
        label: null, extra: null, hooked: false };
      const s = window.__townPhotoProof;
      s.extraPrefix = PHOTO_TOWN_EXTRA_PREFIX;
      s.census = () => a.humans.actors.map(x => ({ id: x.id, scene: String(x.instance?.scene), identityKind: x.identity?.kind ?? null,
        personId: x.personId ?? null, instancePersonId: x.instance?.person_id ?? null, profileId: x.identity?.profile?.id ?? null,
        asset: x.instance?.appearance?.asset_id ?? null, photoTemplate: x.appearanceRecord?.photo_template ?? null,
        photoTemplateTier: x.appearanceRecord?.photo_template_tier ?? null, variationPhotoTemplate: x.variation?.photoTemplate ?? null,
        skinUsesBlob: /blob:/.test(JSON.stringify(x.appearanceRecord?.skin ?? null)), disposed: !!x.disposed }));
      const registryURL = new URL('../data/transport/driven/loops.json', location.href).href;
      const sourceURL = new URL('./js/driven-assembly-loader.js', location.href).href;
      const load = async url => { const response = await fetch(url); if (!response.ok) throw Error('Canonical native registry/source unavailable: ' + url);
        const text = await response.text(), bytes = new TextEncoder().encode(text);
        const digest = await crypto.subtle.digest('SHA-256', bytes);
        return { url, text, sha256: [...new Uint8Array(digest)].map(n => n.toString(16).padStart(2, '0')).join('') }; };
      const [registry, source] = await Promise.all([load(registryURL), load(sourceURL)]);
      const rows = JSON.parse(registry.text).rows;
      if (!Array.isArray(rows)) throw Error('Native driven registry has no rows.');
      const canonical = rows.filter(row => String(row.scene) === a.year).flatMap(row => {
        const driver = { id: row.replace_human_instance ?? 'hi_driver_' + row.id, scene: String(row.scene),
          identityKind: row.driver_instance?.person_id ? 'person' : 'anonymous', personId: row.driver_instance?.person_id ?? null,
          profileId: row.driver_instance?.anonymous_profile_id ?? null, asset: row.driver_asset,
          nativeKind: 'driver', recordId: row.id, registryURL };
        const passengers = (row.passengers ?? []).map(p => ({ id: p.instance_id, scene: String(row.scene), identityKind: 'person', personId: p.person_id,
          profileId: null, asset: p.asset_id, nativeKind: 'passenger', recordId: row.id + ':passenger:' + p.person_id, registryURL }));
        return [driver, ...passengers];
      });
      s.canonicalRegistry = { url: registry.url, sha256: registry.sha256, sourceURL: source.url, sourceSha256: source.sha256,
        rule: 'driven-assembly-loader: driver id = row.replace_human_instance ?? hi_driver_${row.id}; identity comes from row.driver_instance, asset from row.driver_asset. Passengers use explicit instance_id/person_id/asset_id.',
        entries: canonical };
      // One synchronous observation after every import/registry read has finished.
      // Native driver arrivals across an await must not split these baseline counts.
      const originalActors = a.humans.actors.map(x => ({ actor: x, instance: x.instance, identity: x.identity,
        json: JSON.stringify(x.instance), e: x.e, n: x.n, heading: x.heading }));
      s.originalActors = originalActors;
      const beforeCensus = s.census();
      a.renderer.setAnimationLoop(null); a.setAnimationHold(true); a.setFly(false);
      // A diagnostic court viewpoint, not a movement of any historical actor.
      a.walker.teleport({ local_e: 1362.5, local_n: -3238, yaw_deg: 307, pitch_deg: -12 });
      a.camera.fov = 62; a.camera.aspect = innerWidth / innerHeight; a.camera.updateProjectionMatrix();
      await skin.likenessSheetsReady();
      return { version: a.version, year: a.year, detail: a.detail, tier: a.humans.tier, photo: a.person.photoTemplate,
        viewport: [innerWidth, innerHeight], touch: navigator.maxTouchPoints, actorCount: originalActors.length,
        actorIds: originalActors.map(x => x.actor.id), census: beforeCensus, extraPrefix: s.extraPrefix, canonicalRegistry: s.canonicalRegistry,
        vault: a.person.photoVault.stats(), likeness: skin.importedLikenessStats(),
        camera: { eyeENU: [a.walker.state.e, a.walker.state.n], yawRad: a.walker.state.yaw, fov: a.camera.fov } };
    });
    await openTownPanel('create');
    await page.evaluate(async () => {
      const a = window.__chicago4d;
      await a.personSettings.paint(); // Finish native You portraits before observing the town's next acquire.
      await a.personSettings.photoTownPreview.settle();
    });
    // Exercise the actual modal focus trap without changing the world.
    await page.locator('.photo-town-done').focus(); await page.keyboard.press('Tab');
    const firstFocused = await page.evaluate(() => {
      const d = document.querySelector('dialog.photo-town-preview');
      const expected = [...d.querySelectorAll('select,button')].find(x => !x.disabled && !x.hidden);
      return { actual: document.activeElement?.textContent, correct: document.activeElement === expected };
    });
    await page.keyboard.press('Shift+Tab');
    const lastFocused = await page.evaluate(() => document.activeElement === document.querySelector('.photo-town-done'));
    report.checks.keyboardTrap = firstFocused.correct && lastFocused;
    report.dialog = await page.evaluate(async () => {
      const a = window.__chicago4d, d = document.querySelector('dialog.photo-town-preview'), r = d.getBoundingClientRect();
      const { photoTownEligibility } = await import('./js/photo-town-preview.js'), v = await a.humans.assets.variation();
      const named = a.humans.actors.find(x => x.personId || x.identity?.kind === 'person');
      const options = [...d.querySelector('select').options].map(x => ({ value: x.value, label: x.textContent }));
      return { width: r.width, height: r.height, viewport: [innerWidth, innerHeight], scrollWidth: d.scrollWidth, clientWidth: d.clientWidth,
        inViewport: r.left >= 0 && r.top >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1,
        minimumButtonHeight: Math.min(...[...d.querySelectorAll('button')].map(x => x.getBoundingClientRect().height)),
        cssLoaded: !!document.getElementById('photo-town-preview-style')?.sheet, options,
        namedGuard: named ? { instance: named.id, result: photoTownEligibility(named, { year: '1904', header: v.kit.header, sex: a.person.photoTemplate.sex }),
          absentFromOptions: !options.some(x => x.value === named.id) } : null };
    });
    report.checks.modalFitsViewport = report.dialog.inViewport && report.dialog.scrollWidth <= report.dialog.clientWidth && report.dialog.minimumButtonHeight >= 44 && report.dialog.cssLoaded;
    report.checks.namedResidentsRefused = !!report.dialog.namedGuard && !report.dialog.namedGuard.result.ok && report.dialog.namedGuard.absentFromOptions;
    await page.evaluate(() => {
      const a = window.__chicago4d, s = window.__townPhotoProof;
      s.watchNextLease = true; s.hooked = true;
      a.person.acquirePhotoTemplate = async function (...args) {
        const observed = s.watchNextLease; if (observed) s.watchNextLease = false;
        const lease = await s.acquire.apply(this, args);
        if (observed && lease) {
          const item = { id: lease.template.id, tier: lease.template.tier, releaseCalls: 0 }, release = lease.release;
          s.leaseObserved.push(item);
          lease.release = function (...releaseArgs) { item.releaseCalls++; return release.apply(this, releaseArgs); };
        }
        return lease;
      };
    });
    await page.getByRole('button', { name: 'Create unnamed preview extra', exact: true }).click();
    await page.waitForFunction(() => {
      const a = window.__chicago4d, c = a.personSettings.photoTownPreview;
      return !c.session.state.busy;
    }, null, { timeout: 240000 });
    report.applied = await page.evaluate(async ({ profile }) => {
      const a = window.__chicago4d, s = window.__townPhotoProof, ctrl = a.personSettings.photoTownPreview;
      if (!ctrl.session.state.active) throw Error('Native town preview did not activate: ' + ctrl.session.state.message);
      const x = a.humans.get(ctrl.session.state.active.id), skin = await import('./js/human-skin.js');
      if (!x || x.identity.kind !== 'anonymous' || x.personId != null || x.instance.person_id != null) throw Error('The actual extra is not anonymous.');
      s.extra = x;
      const geometries = [...new Set(x.body.scene.userData.chiPrivatePhotoGeometries ?? [])];
      const materials = [...new Set([...(x.body.looked ?? []), ...(x.body.scene.userData.chiPrivatePhotoMaterials ?? [])])];
      s.resources = { geometryCount: geometries.length, materialCount: materials.length, geometryDisposed: 0, materialDisposed: 0 };
      for (const g of geometries) { let done = false; g.addEventListener('dispose', () => { if (!done) { done = true; s.resources.geometryDisposed++; } }); }
      for (const m of materials) { let done = false; m.addEventListener('dispose', () => { if (!done) { done = true; s.resources.materialDisposed++; } }); }
      const at = x.root.getWorldPosition(x.root.position.clone()); at.y += .88;
      a.camera.lookAt(at); a.camera.updateMatrixWorld(true);
      a.world.follow(a.camera.position); a.world.aim(a.camera); a.terrain.updateGroundReach(a.camera.position);
      x.update(0, a.camera.position, 0); x.root.updateMatrixWorld(true);
      await skin.likenessSheetsReady();
      const node = document.createElement('div'); node.id = 'town-photo-proof-label';
      Object.assign(node.style, { position: 'fixed', top: '8px', left: '8px', right: '8px', zIndex: 99999, padding: '6px',
        background: '#ffffffe8', color: '#111', font: '12px/1.35 system-ui', pointerEvents: 'none' });
      node.textContent = `${profile} · imported fitted face on an unnamed local extra · actual 1904 town · native 62° camera / diagnostic camera and clocks held`;
      document.body.append(node); s.label = node;
      const p = x.appearanceRecord;
      return { id: x.id, identity: { kind: x.identity.kind, personId: x.personId, profile: x.identity.profile.id,
        fallbackOnly: x.identity.profile.fallback_only, ageGroup: x.identity.profile.age_group },
        instance: structuredClone(x.instance), asset: x.body.assetId, lod: x.lod, state: x.state,
        position: { e: x.e, n: x.n, groundWorldY: x.root.position.y, heading: x.heading },
        appearance: { photo: p.photo_template, tier: p.photo_template_tier, skinOf: p.skin_of, age: p.age, face: p.face,
          dress: p.dress, hair: p.looks?.hair, chosenEyes: p.looks?.eyes ?? null, complexion: p.looks?.complexion ?? null },
        resources: { ...s.resources }, actorCount: a.humans.actors.length, census: s.census(), lease: s.leaseObserved.map(x => ({ ...x })),
        vault: a.person.photoVault.stats(), likeness: skin.importedLikenessStats(), camera: { world: a.camera.position.toArray(), fov: a.camera.fov, aspect: a.camera.aspect } };
    }, { profile });
    // Exactly one native world draw for the applied state, reused by the modal and world images.
    await page.evaluate(renderName => { const a = window.__chicago4d; a.renderer.shadowMap.needsUpdate = true; window[renderName](a.scene3d, a.camera); }, renderName);
    report.applied.render = await page.evaluate(() => {
      const a = window.__chicago4d, x = window.__townPhotoProof.extra, v = x.root.position.clone(), images = [];
      let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      x.root.updateMatrixWorld(true);
      x.body.scene.traverse(m => {
        if (!m.isMesh || !m.visible) return;
        for (let p = m.parent; p && p !== x.root; p = p.parent) if (!p.visible) return;
        if ((Array.isArray(m.material) ? m.material : [m.material]).every(mat => mat?.visible === false)) return;
        for (const material of Array.isArray(m.material) ? m.material : [m.material]) {
          const u = a.renderer.properties.get(material)?.uniforms;
          for (const name of ['chiLike', 'chiLikeFront']) { const t = u?.[name]?.value; if (t) images.push({ uniform: name, width: t.image?.width ?? 0, height: t.image?.height ?? 0, loaded: !!t.image }); }
        }
        if (!m.isSkinnedMesh || !m.geometry?.attributes?.position) return;
        for (let i = 0; i < m.geometry.attributes.position.count; i += 17) {
          m.getVertexPosition(i, v); m.localToWorld(v); v.project(a.camera);
          if (v.z < -1 || v.z > 1) continue;
          minX = Math.min(minX, v.x); maxX = Math.max(maxX, v.x); minY = Math.min(minY, v.y); maxY = Math.max(maxY, v.y);
        }
      });
      const bounds = { minX, maxX, minY, maxY };
      return { images, bounds, inFrame: Object.values(bounds).every(Number.isFinite) && minX >= -1 && maxX <= 1 && minY >= -1 && maxY <= 1,
        calls: a.renderer.info.render.calls, geometries: a.renderer.info.memory.geometries, textures: a.renderer.info.memory.textures,
        programErrors: a.renderer.info.programs.filter(p => p.diagnostics && !p.diagnostics.runnable).length,
        contextLost: a.renderer.getContext().isContextLost(), boundsMethod: 'Native skinned body vertices stride17 after root.updateMatrixWorld(true); manual whole-body/hat review still required.' };
    });
    await capture('dialog');
    await page.getByRole('button', { name: 'Done', exact: true }).click();
    await page.waitForFunction(() => !document.querySelector('dialog.photo-town-preview[open]'));
    await page.evaluate(() => window.__chicago4d.navigator.dock());
    await capture('applied');
    report.checks.extraIsNativeAnonymous = report.applied.identity.kind === 'anonymous' && report.applied.identity.personId == null
      && report.applied.identity.fallbackOnly === true && report.applied.identity.ageGroup === 'adult' && report.applied.instance.considered_person_ids.length === 0;
    report.checks.currentTierFaceLoaded = report.applied.appearance.photo === report.before.photo.id && report.applied.appearance.tier === report.before.tier
      && report.applied.render.images.length > 0 && report.applied.render.images.every(x => x.loaded && x.width > 0 && x.height > 0);
    report.checks.wholeBodyInFrame = report.applied.render.inFrame;
    report.checks.noRendererFailure = !report.applied.render.contextLost && report.applied.render.programErrors === 0;
    report.checks.noGenericPhotoTint = report.applied.appearance.chosenEyes == null && report.applied.appearance.complexion == null;
    // Reopen through the same real settings button, and use its actual Restore action.
    await openTownPanel('restore');
    await page.getByRole('button', { name: 'Remove unnamed preview extra', exact: true }).click();
    await page.waitForFunction(() => { const c = window.__chicago4d.personSettings.photoTownPreview; return !c.session.state.busy && !c.session.state.active; }, null, { timeout: 240000 });
    report.restored = await page.evaluate(async () => {
      const a = window.__chicago4d, s = window.__townPhotoProof, skin = await import('./js/human-skin.js');
      await s.extra.whenSettled();
      return { actorCount: a.humans.actors.length, census: s.census(), extraDisposed: s.extra.disposed, extraAbsent: !a.humans.get(s.extra.id), resources: { ...s.resources },
        lease: s.leaseObserved.map(x => ({ ...x })), vault: a.person.photoVault.stats(), likeness: skin.importedLikenessStats(),
        originalActorsUnchanged: s.originalActors.every(p => a.humans.get(p.actor.id) === p.actor && p.actor.instance === p.instance && p.actor.identity === p.identity
          && JSON.stringify(p.actor.instance) === p.json && p.actor.e === p.e && p.actor.n === p.n && p.actor.heading === p.heading) };
    });
    // Raw town totals can change while ordinary native drivers finish initializing.
    // Keep that ledger explicit; ownership assertions use the full actual censuses.
    report.rawCountLedger = { before: report.before.actorCount, applied: report.applied.actorCount, restored: report.restored.actorCount,
      appliedDelta: report.applied.actorCount - report.before.actorCount, restoredDelta: report.restored.actorCount - report.before.actorCount,
      totalDeltaWasExactlyOne: report.applied.actorCount === report.before.actorCount + 1,
      totalReturnedToBefore: report.restored.actorCount === report.before.actorCount,
      note: 'Diagnostic raw totals, not ownership assertions. Earlier R2 raw failures are unchanged; this is a new complete-census follow-up.' };
    const prefix = report.before.extraPrefix, ownId = report.applied.id, beforeIds = new Set(report.before.census.map(x => x.id));
    const own = rows => rows.filter(x => x.id.startsWith(prefix));
    const noImported = row => !row.photoTemplate && !row.photoTemplateTier && !row.variationPhotoTemplate && !row.skinUsesBlob;
    const registered = actor => report.before.canonicalRegistry.entries.filter(row => row.id === actor.id && row.scene === actor.scene
      && row.identityKind === actor.identityKind && row.personId === actor.personId && row.personId === actor.instancePersonId
      && row.profileId === actor.profileId && row.asset === actor.asset);
    const arrivals = rows => rows.filter(x => !beforeIds.has(x.id) && x.id !== ownId).map(actor => {
      const matches = registered(actor); return { actor, canonicalMatches: matches, noImportedAppearance: noImported(actor),
        accepted: matches.length > 0 && noImported(actor) && !actor.disposed };
    });
    report.ownershipQualification = { extraPrefix: prefix, exactOwnedId: ownId,
      beforeOwned: own(report.before.census), appliedOwned: own(report.applied.census), restoredOwned: own(report.restored.census),
      appliedBackgroundArrivals: arrivals(report.applied.census), restoredBackgroundArrivals: arrivals(report.restored.census),
      nonOwnedImportedActors: [...report.before.census, ...report.applied.census, ...report.restored.census].filter(x => x.id !== ownId && !noImported(x)),
      allowedArrivalsBasis: 'Only exact IDs, identity/person/profile, scene and asset matching the same frozen published native driven registry/source, with no imported appearance. Unknown arrivals are refused.' };
    const q = report.ownershipQualification;
    report.checks.oneIntentionalExtra = q.beforeOwned.length === 0 && q.appliedOwned.length === 1 && q.appliedOwned[0].id === ownId
      && q.appliedOwned[0].photoTemplate === report.before.photo.id;
    report.checks.extraRetired = report.restored.extraDisposed && report.restored.extraAbsent && q.restoredOwned.length === 0;
    report.checks.backgroundArrivalsRegisteredAndUnimported = [...q.appliedBackgroundArrivals, ...q.restoredBackgroundArrivals].every(x => x.accepted);
    report.checks.noOtherActorImported = q.nonOwnedImportedActors.length === 0;
    report.checks.censusMatchesRawTotals = report.before.census.length === report.before.actorCount
      && report.applied.census.length === report.applied.actorCount && report.restored.census.length === report.restored.actorCount;
    report.checks.ownedGeometryRetired = report.restored.resources.geometryCount > 0 && report.restored.resources.geometryDisposed === report.restored.resources.geometryCount;
    report.checks.ownedMaterialsRetired = report.restored.resources.materialDisposed === report.restored.resources.materialCount;
    report.checks.townLeaseReleased = report.restored.lease.length === 1 && report.restored.lease[0].releaseCalls === 1;
    report.checks.originalActorsUnchanged = report.restored.originalActorsUnchanged;
    report.checks.sharedFaceRemainsSelected = report.restored.vault.active_urls > 0 && report.restored.vault.active === report.before.vault.active;
    await page.getByRole('button', { name: 'Done', exact: true }).click();
    await page.evaluate(() => { const a = window.__chicago4d, s = window.__townPhotoProof; a.navigator.dock(); s.label.textContent = 'Unnamed local extra removed · original town actors unchanged · shared selected face remains available for your person'; });
    await page.evaluate(renderName => { const a = window.__chicago4d; a.renderer.shadowMap.needsUpdate = true; window[renderName](a.scene3d, a.camera); }, renderName);
    await capture('restored');
    const failures = Object.entries(report.checks).filter(([, good]) => !good).map(([name]) => name);
    if (failures.length) throw Error('Actual-town checks failed: ' + failures.join(', '));
  } catch (error) { report.failure = error.stack ?? String(error); }
  finally {
    if (installed) {
      try {
        report.cleanup = await page.evaluate(async () => {
          const a = window.__chicago4d, s = window.__townPhotoProof;
          if (!s) return { missing: true };
          let retirementError = null;
          if (a.personSettings.photoTownPreview?.session.state.active || a.personSettings.photoTownPreview?.session.state.busy) {
            try { await Promise.race([a.personSettings.photoTownPreview.session.restore(), new Promise((_, reject) => setTimeout(() => reject(Error('Town cleanup did not settle within30s')), 30000))]); }
            catch (error) { retirementError = error.message; }
          }
          a.personSettings.photoTownPreview?.close();
          a.person.acquirePhotoTemplate = s.acquire;
          s.label?.remove();
          a.setFly(s.walker.flying); Object.assign(a.walker.state, s.walker); a.walker.apply();
          a.camera.position.fromArray(s.camera.position); a.camera.quaternion.fromArray(s.camera.quaternion); a.camera.up.fromArray(s.camera.up);
          for (const name of ['fov', 'aspect', 'near', 'far']) a.camera[name] = s.camera[name];
          a.camera.updateProjectionMatrix(); a.camera.updateMatrixWorld(true);
          a.world.follow(a.camera.position); a.world.aim(a.camera); a.terrain.updateGroundReach(a.camera.position);
          const result = { cameraRestored: a.camera.position.toArray().every((n, i) => n === s.camera.position[i]),
            walkerRestored: a.walker.state.e === s.walker.e && a.walker.state.n === s.walker.n,
            leaseHookRemoved: a.person.acquirePhotoTemplate === s.acquire, noTownOverlay: !retirementError && !a.personSettings.photoTownPreview?.session.state.active,
            retirementError };
          delete window.__townPhotoProof;
          if (!retirementError) { await a.personSettings.openCreator('face'); await a.personSettings.creator.settle(); }
          result.creatorReturned = !retirementError && a.personSettings.creator.isOpen && a.personSettings.creator.tab === 'face';
          return result;
        });
      } catch (error) { report.failure ??= error.stack ?? String(error); }
    }
    if (report.cleanup) {
      for (const key of ['cameraRestored', 'walkerRestored', 'leaseHookRemoved', 'noTownOverlay', 'creatorReturned']) report.checks[key] = report.cleanup[key] === true;
      const failures = Object.entries(report.checks).filter(([, good]) => !good).map(([name]) => name);
      if (failures.length) report.failure ??= 'Actual-town checks failed: ' + failures.join(', ');
    }
    report.completedAt = new Date().toISOString();
    await writeFile(path.join(out, label + '.json'), JSON.stringify(report, null, 2) + '\n');
  }
  if (report.failure) throw Error(report.failure + '\nReceipt: ' + path.join(out, label + '.json'));
  return report;
}

export default captureTownPhoto;
