// Instrument: time every getProgramParameter(LINK_STATUS) on the main thread; when one takes > 150 ms, record what warmedDraw was drawing.
const a = window.__chicago4d, r = a.renderer, gl = r.getContext();
if (!window.__linkspy) {
  const S = window.__linkspy = { slow: [], last: null, sum: { inN: 0, inMs: 0, bgN: 0, bgMs: 0, in30: 0, in50: 0 } };
  const orig = gl.getProgramParameter.bind(gl);
  gl.getProgramParameter = function (p, pname) {
    const t = performance.now(); const v = orig(p, pname); const ms = performance.now() - t;
    if ((S.inDraw||0) > 0) { S.sum.inN++; S.sum.inMs += ms; if (ms > 30) S.sum.in30++; if (ms > 50) S.sum.in50++; } else { S.sum.bgN++; S.sum.bgMs += ms; }
    if (ms > 100) {
      const L = S.last; const o = L?.object, m = L?.material;
      const P3 = (r.info.programs || []).find((q) => q.program === p); S.slow.push({ readProg: P3 ? { name: P3.name, type: P3.type, id: P3.id, key: String(P3.cacheKey).slice(0, 160) } : null, inDraw: (S.inDraw||0) > 0, at: +(t / 1000).toFixed(1), ms: Math.round(ms), pname,
        mat: m ? `${m.type}${m.name ? ':' + m.name : ''} v${m.version}` : null,
        obj: o ? `${o.type}${o.name ? ':' + o.name : ''}` : null,
        kind: o ? { batched: !!o.isBatchedMesh, instanced: !!o.isInstancedMesh, skinned: !!o.isSkinnedMesh, recv: !!o.receiveShadow, morph: !!o.morphTexture, vcolor: o.geometry?.attributes?.color?.itemSize ?? 0, tangent: !!o.geometry?.attributes?.tangent, uv1: !!o.geometry?.attributes?.uv1 } : null,
        owns: o && m ? (o.material === m || (Array.isArray(o.material) && o.material.includes(m))) : null,
        scene: L ? (L.scene === a.scene3d ? 'world' : (L.scene === null ? 'null' : (L.scene?.type ?? '?'))) : null,
        ghost: m?.defines?.CHICAGO_GHOST_PASS !== undefined,
        prog: (() => { const nw = m && r.properties.get(m).currentProgram, od = L?.before; if (!nw) return null;
          const a = (od?.cacheKey ?? "").split(","), b = (nw.cacheKey ?? "").split(",");
          const diff = []; for (let i = 0; i < Math.max(a.length, b.length); i++) if (a[i] !== b[i]) diff.push((i + ":" + (a[i] ?? "-") + ">" + (b[i] ?? "-")).slice(0, 120));
          return { hadOld: !!od, oldReady: od ? (od.isReady?.() ?? null) : null, same: od === nw, keyLen: b.length, diff: diff.slice(0, 12) }; })(),
        target: r.getRenderTarget() ? "rt" : "screen",
        counters: { ...a.programWarm.counters } });
    }
    return v;
  };
  const wd = r.renderBufferDirect;
  r.renderBufferDirect = function (cam, scene, geometry, material, object, group) { S.last = { scene, material, object, before: material ? r.properties.get(material).currentProgram ?? null : null }; S.inDraw = (S.inDraw||0)+1; try { return wd.call(this, cam, scene, geometry, material, object, group); } finally { S.inDraw--; } };
}
return { installed: true, before: { ...a.programWarm.counters } };
