# Low-power PC, round 3: PR 3020 head f2935ccff, 1904 (2026-12-17)

- **Test PC:** DESKTOP-UVTF1F0 (i5-10400, UHD 630, 7.8 GB RAM).
- **Build:** live dev (d7251015e) with the three files that differ at f2935ccff routed over it: `program-warm.js`, `main.js` and `changelog.js`. f2935ccff adds two things on top of round 2's 1c2e077fb:
  - a hold for a frame that would switch a material's program;
  - a 12 s give-up for skinned meshes.
- **Browsers:**
  - Edge 158 (64-bit), fresh InPrivate profile. Load 1 was cold; loads 2 and 3 were fresh navigations in the same browser.
  - 32-bit Chrome 159, a fresh tab.
- **Measurements:**
  - Each south walk starts at the 1904 spawn (Prairie Ave by Glessner, n = -3218) and runs 90 s due south past 20th Street, which is the coachman's route.
  - The link spy (`linkspy-*.json`) logged every `getProgramParameter` call over 100 ms. For each one it recorded the material and mesh being drawn, the program-warm counters, and whether the program, or the parts of its key, changed for that draw.

## Before vs after (round 2: 1c2e077fb; round 3: f2935ccff)

| | Edge, round 2 | Edge, round 3 | 32-bit Chrome, round 2 | 32-bit Chrome, round 3 |
|---|---|---|---|---|
| Boot to ready | 241 s cold; 197-220 s on reloads | **182 s cold; 182 and 151 s on reloads** | 139 s (fresh tab); 274 s (reload) | 256 s (fresh tab); pc_32bit_check 218 and 258 s |
| Boot tasks > 1 s (longest) | 10 (3.4 s) cold | 4 (3.6 s) cold; 3 (2.7 s) and 3 (2.5 s) on reloads | 3 (3.0 s) | 9 (**6.0 s**) |
| South walk: tasks > 1 s | 2 per load: 2.7+4.0, 2.0+2.4, 1.9+2.4, 1.9+2.1 s | **1.0+1.2 s; 1.5 s; 1.4 s** | 0 | **0** |
| South walk: worst frame | 2.1-3.8 s | 1.2-2.0 s | under 1 s | 0.37 s |
| South walk: in-frame links over 100 ms | hair 389 ms + skin 1691 ms (gave up) | 2, 4 and 6 links of 104-315 ms each, all the coachman's (eyes, hair, livery, gloves, hat band). **gaveUp 0** on every load | none | **none** |
| South walk fps (median of 15 s samples) | 11 | 11-12 | 10 | 11 |
| North walk: tasks > 1 s | 0 | 0 (fps 11-30) | 0 | not rerun |
| Jaunt (7 stops to Outing complete) | 0 tasks > 1 s | 1 task of 1.27 s, at the start | 0 | not rerun |
| Clock chip after the jaunt | 10:30 AM, no JAUNT | **10:30 AM, no JAUNT** | same | not rerun |
| Carriage ride and Get out | works; 1.1 s at the start | **works; no task over 1 s** | works; 0 | not rerun |
| pageerror / context loss / crash-guard reload | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Memory | Edge total 4459 MB, renderer 2117 MB; free RAM down to 174 MB | not captured (my sampler matched no Edge process); free RAM down to 109 MB | VM 3117 MB, private 1575 MB | VM 2874 MB, private 1391 MB; free RAM down to 249 MB |
| pc_32bit_check 1904 | — | — | 269 s / 3015 MB; 204 s / 2953 MB; PASS | 218 s / 2952 MB; 258 s / 2934 MB; PASS |

The only console errors were "PointerLockControls: Unable to use Pointer Lock API". These come from the harness: the window has no focus during an automated key walk. The single context loss is the device-profile probe's own 256x256 canvas, as in round 2.

## What is left on Edge, and why

On every fresh load, f2935ccff halves the freeze, down to one task of 1.0-1.5 s at the coachman (n ≈ -3470, Prairie and 20th). Nothing gives up any more (gaveUp 0).

What remains is a different cost. The spy shows every remaining slow call:
- is on a program that was already the material's `currentProgram`;
- has `isReady()` true;
- has an identical program key (no switch).

These programs were built during the boot's warm-up and never drawn. On the first draw, three's `onFirstUse` reads the active uniforms (`getProgramParameter(ACTIVE_UNIFORMS)`). On ANGLE over D3D11 that read costs about 100-130 ms per program, even after the parallel link reports complete. The coachman brings six of them into one frame, so they stack into one long task.

### Two fixes I tried locally

I did not commit either. Both patches are in this folder.

1. **Resolve each program built for a held draw off the frame (`resolve-off-frame.patch`):** call `getUniforms()` in a timer task before the draw is let through.
   - No change: 1 task of 1.6 s, and the same coachman links.
   - Reason: those programs are not built by a held draw. They come from the boot's warm-up, so this hook never sees them.
2. **Also hold a skinned mesh whose ready program has never been drawn, and resolve it off the frame (`resolve-off-frame-try2.patch`, cumulative):**
   - The people links went away: 280 programs resolved off the frame, 47 draws held.
   - The walk still had 1.2 + 2.4 s. The one slow link left was the same pattern on a non-skinned mesh: `unattested_dark_leather_upholstery_reconstruction` (MeshPhysicalMaterial) on `surface_vehicle_body_2`, 1133 ms, ready program, no key change.
   - gaveUp went to 1, so the longer queue may have pushed something past 4 s.
   - This is one run, so it is not conclusive.

What this points to: a hold that resolves a program off the frame before its first draw has to cover every world mesh whose ready program has never been drawn, not just people. It should also be paced so that the queue does not push other materials past the give-up. Boot would need care: at boot every program is undrawn, and holding them all would leave the first frames empty.

## 32-bit Chrome

- **South walk:** no task over 1 s, no slow link, gaveUp 0. The worst frame was 371 ms.
- **Boot:** worse in this fresh tab, at 256 s with 9 tasks over 1 s and one of 6.0 s at 123 s. The 6.0 s task came during boot, not in play.
  - Round 2's fresh tab was 139 s with 3 tasks over 1 s, but its reload took 274 s, so this browser's boot spread on this PC is wide.
  - Free RAM stayed at 249 MB or more, so this was not memory pressure.
  - I did not profile the boot, so I cannot say yet whether f2935ccff caused it.

### pc_32bit_check 1904 (its own fresh 32-bit Chrome)

| Run | Round 2 (1c2e077fb) | Round 3 (f2935ccff) |
|---|---|---|
| 1904 run 1 | PASS, ready 269 s, VM peak 3015 MB, private 1493 MB | PASS, ready 218 s, VM peak 2952 MB, private 1501 MB |
| 1904 run 2 | PASS, ready 204 s, VM 2953 MB, private 1485 MB | PASS, ready 258 s, VM 2934 MB, private 1492 MB |

2/2 PASS. Memory is unchanged; ready times sit in the same 200-270 s band.

## Not seen

- In the 15 s walk screenshots, no person or building was missing for longer than a few seconds.
- No flicker was visible.
- The coachman and the carriages appear in their place.
- Screenshots every 15 s cannot rule out a short flicker.

## Files

- **Screenshots:**
  - `edge-walk-s*.jpg`: the south walks, frames 45 and 60 s around the coachman.
  - `edge-walk-north1-45.jpg`.
  - `edge-jaunt-*.jpg`, `edge-outing-complete.jpg` and `edge-after-jaunt.jpg`: the clock chip after the jaunt.
  - `edge-carriage-*.jpg`.
  - `edge-walk-fix2-60.jpg`: Edge with local fix try 2 applied.
  - `chrome32-walk-s1-*.jpg`.
- **Link spy logs:**
  - Edge, unpatched head: `edge-linkspy-s1.json`, `edge-linkspy-s2.json`, `edge-linkspy-s3.json`. `s3` includes the program-key diff.
  - Edge, local fix tries: `edge-linkspy-fix1.json`, `edge-linkspy-fix2.json`.
  - 32-bit Chrome: `chrome32-linkspy-s1.json`.
- **Local fix tries:** `resolve-off-frame.patch` and `resolve-off-frame-try2.patch`. Not committed. The worktree is back at f2935ccff, clean.
- **Kept on the test PC** (in `Documents/lowpower-2026-12-17/r3/`):
  - CPU profiles of every walk: `edge/prof-s2`, `edge/prof-s3`, `edge/prof-fix1`, `edge/prof-fix2`, `chrome32/prof-s1`.
  - Per-load state JSON.
  - The pc_32bit_check JSON.
