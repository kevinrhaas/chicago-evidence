# Low-power PC, round 4: PR 3021 head 4cf88320e, 1904 (2026-12-17)

Test PC: DESKTOP-UVTF1F0 (i5-10400, UHD 630, 7.8 GB RAM).

**What was served.** Live dev is now 85f641dae, which already contains PR 3020. The two files that differ at 4cf88320e, `program-warm.js` and `main.js`, were routed over it. So the page ran exactly the PR head, including the `api.programWarm.afterBoot()` call in `main.js`, and no step was done by hand.

**Browsers.**
- Edge 158, fresh InPrivate profile. Load 1 was cold. Loads 2 and 3 were fresh navigations in the same browser.
- 32-bit Chrome 159, a fresh tab.

**How each south walk ran.** It starts at the 1904 spawn by Glessner (n = -3218) and walks due south for 90 s, past the coachman at Prairie and 20th.

**What the link spy recorded.** It now marks each `getProgramParameter` over 100 ms as one of two kinds:
- **In-frame:** inside a draw.
- **Background:** outside any draw, for example the new primer.

## Round 3 (f2935ccff) vs round 4 (4cf88320e)

| | Edge, round 3 | Edge, round 4 | 32-bit Chrome, round 3 | 32-bit Chrome, round 4 |
|---|---|---|---|---|
| Boot to ready | 182 s cold; 182 and 151 s | 215 s cold; 218 and 181 s | 256 s (fresh tab) | **172 s (fresh tab, profiled)**; pc_32bit_check 237 and 220 s |
| Boot tasks > 1 s (longest) | 4 (3.6 s); 3 (2.7 s); 3 (2.5 s) | 5 (3.9 s); 5 (3.8 s); 4 (**5.2 s**) | 9 (6.0 s) | 6 (3.1 s) |
| South walk: tasks > 1 s | 1.0+1.2 s; 1.5 s; 1.4 s | **1.0 s; 2.7 s; 2.2+1.1 s** | 0 | **0** |
| South walk: worst frame | 1.2-2.0 s | 1.1 s (load 1); 2.7 and 2.2 s as long tasks (loads 2, 3) | 0.37 s | 0.78 s |
| In-frame first-use reads > 100 ms | 2, 4 and 6 of 104-315 ms | 1 (103 ms); 3 (104, **788**, 162 ms); 3 (102, **522**, 122 ms) | none | 2 (139, **498** ms) |
| Background reads > 100 ms | — | 0; 2 (126, 139 ms); 0 | — | 0 |
| programWarm counters at the end of the walk | gaveUp 0, deferredDraws 625-815 | primed 106/99/104; firstUseHeld 20/29/29; **gaveUp 1/2/1**; deferredDraws 773/744/672 | gaveUp 0, deferredDraws 488 | primed 94, firstUseHeld 4, gaveUp 0, deferredDraws 751 |
| South-walk fps (median of 15 s samples) | 11-12 | 11-13 | 11 | 10 |
| North walk | 0 tasks > 1 s | 0 tasks > 1 s (fps 9-32) | not rerun | not rerun |
| Jaunt to Outing complete | 1 task of 1.27 s at the start | **0 tasks > 1 s** | not rerun | not rerun |
| Clock chip after the jaunt | 10:30 AM, no JAUNT | 10:30 AM, no JAUNT | | |
| Carriage ride and Get out | works, 0 tasks > 1 s | works, 0 tasks > 1 s | | |
| pageerror / context loss / crash-guard reload | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Memory | free RAM down to 109 MB (Edge not sampled) | Edge total 4278 MB, renderer 2106 MB, GPU 2227 MB; free RAM down to 104 MB | VM 2874 MB, private 1391 MB | VM 2953 MB, private 1440 MB; free RAM down to 268 MB |
| pc_32bit_check 1904 | — | — | 218 s / 2952 MB; 258 s / 2934 MB, PASS | 237 s / 2968 MB; 220 s / 2931 MB, PASS |

The only console errors were "PointerLockControls: Unable to use Pointer Lock API". The harness causes these: the window has no focus during an automated key walk. The one context loss is the device-profile probe's own 256x256 canvas, as in every round.

## Edge: what is left

Round 4 is no better than round 3 on Edge's south walk. On 2 of the 3 loads it was worse (2.7 s; 2.2 + 1.1 s), and boot was slower: 181-218 s to ready, with a longest task of up to 5.2 s.

1. **A single first-use read can still be 500-800 ms.** It happens when the coachman and the carriages come into view:
   - load 2: the coachman's hair, 788 ms;
   - load 3: a carriage body's bright trim, 522 ms.

   The 40 ms-a-frame pacing always lets the first never-used program through. When that one read is slow, pacing cannot bound it.
2. **The read is a round trip to the GPU process, so its cost is that process's backlog, not the program's own resolve.**
   - The primer's background reads of `sharpen-rcas`, a post pass drawn every frame, took 126 and 139 ms. That program is not a never-used one.
   - So the primer also spends its reads on programs drawn outside the world pass, which program-warm's `used` set does not see.
3. **The primer is too slow to reach the coachman first.**
   - It had read about 90-105 programs by the time he appeared, about 50 s after ready.
   - Its order (`renderer.info.programs`) is not by distance or by who comes into view next.
4. **gaveUp is back** at 1-2 per load (round 3: 0). The extra hold (firstUseHeld 20-29) appears to push some materials past the give-up. One of them, a carriage lacquer, gave up and then read in-frame for 162 ms.
5. **Load 1's ~1 s task has no shader in it.** That frame's time is spread across `markUniformsLightsNeedsUpdate` (243 ms self), `human-life spring` (223 ms), `coachmenNear` (229 ms) and `reachScore` (112 ms). Self-times like that in tiny functions usually mean the main thread was starved, not that the JS was slow. Free RAM was at 110 MB at that moment.

   Load 3's 2.2 s task is the same pattern: `updateMatrixWorld` 798 ms self and `cullIndexOf` 693 ms self. Free RAM was around 290-460 MB then.

**Popping late:** at 15 s screenshot spacing I could not see anyone or anything missing. The held draws (firstUseHeld 20-29 per walk) are frames, not seconds, so a person or carriage appears at most a frame or two late. That would not show at this spacing.

## 32-bit Chrome: the boot's long task

I profiled this fresh boot at 2 ms sampling (`chrome32/prof-boot.cpuprofile`). The longest task, 3.08 s at 92 s, is **`createLandmarksSliced` → `buildLandmarks` → `openingParts` / `faceOpenings` / `inside` in `landmark-openings.js`** (lines 76, 329, 340-356 and 420-450). That is CPU work building the landmarks' window and door openings, and none of it is shader work. The profile splits it into 1.35 s + 1.06 s + 0.65 s runs inside one slice.

Round 3's 6.0 s task came at the same point in its boot (123 s on a slower boot). Most likely it is the same landmark-openings build, stretched by the slower boot. I did not profile that one, so this is an inference.

The other boot tasks over 1 s are smaller:
- first-use uniform reads (`WebGLUniforms`): 1.0 s at 25 s in `createWorld`, and 0.55 s at 165 s in `uploadSceneSliced`;
- `createBuffer` uploads (`uploadLayerSliced`).

## pc_32bit_check 1904 (its own fresh 32-bit Chrome)

| Run | Round 3 (f2935ccff) | Round 4 (4cf88320e) |
|---|---|---|
| 1904 run 1 | PASS, ready 218 s, VM peak 2952 MB, private 1501 MB | PASS, ready 237 s, VM peak 2968 MB, private 1491 MB |
| 1904 run 2 | PASS, ready 258 s, VM 2934 MB, private 1492 MB | PASS, ready 220 s, VM 2931 MB, private 1481 MB |

2/2 PASS, memory unchanged.

## Files

- Screenshots:
  - `edge-walk-s{1,2,3}-{45,60}.jpg`: around the coachman.
  - `edge-walk-north1-45.jpg`.
  - `edge-jaunt-*.jpg`, `edge-outing-complete.jpg`, `edge-after-jaunt.jpg`: the clock chip after the jaunt.
  - `edge-carriage-*.jpg`.
  - `chrome32-walk-s1-*.jpg`.
- Link spy logs: `edge-linkspy-s{1,2,3}.json` and `chrome32-linkspy-s1.json`. Each entry records whether the read was in-frame, the material, the mesh, the program-key diff and the counters.
- Kept on the test PC, in `Documents/lowpower-2026-12-17/r4/`:
  - CPU profiles: `edge/prof-s1`, `edge/prof-s2`, `edge/prof-s3`, `chrome32/prof-boot`, `chrome32/prof-s1`;
  - per-load state JSON, memory samples and the pc_32bit_check JSON.
