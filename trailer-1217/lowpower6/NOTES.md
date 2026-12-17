# Low-power PC round 6: 1904 on PR 3021 @ d486fde97 (+ landmark fix 59affdc8c)

PC: DESKTOP-UVTF1F0 (i5-10400, UHD 630, 7.8 GB RAM, Windows 11). Run on 2026-12-17, 18:10-19:16 local.
Dev was still 85f641dae (live main.js, program-warm.js and landmark-openings.js sha1 match).

Served over live dev with Playwright route:
- main.js at 4d6418f83 (the same as at d486fde97)
- program-warm.js at d486fde97
- for the landmark loads only: landmark-openings.js at 59affdc8c

Browsers:
- Edge 158.0.4370.61, a fresh InPrivate profile (r6\edge-profile) on CDP 9222.
- 32-bit Chrome 159.0.8154.59 on 9223, using a fresh foreground tab. The window title showed "4D Chicago".

Window sizes:
- Edge loads s1-s3: a 1600×900 window, page 1576×761. This matches round 5's load w1 and round 4.
- Edge load m4 and the landmark loads: maximized, page 1912×901. This matches round 5's loads 1-3.
- 32-bit Chrome: page 1584×749.

Protocol: the same as round 5, using `harness/r6south.sh`, which is r5south.sh plus held-draw tracking. Each load is a fresh goto of 1904; I wait for ready, click Free roam, let it settle for 25 s, then walk south for 90 s from (1410.1, −3218) under the profiler.

What's new in the harness:
- `heldtrack.js` logs each run of consecutive frames in which program-warm held world draws for an unread program (from the `unreadHeld` delta). It records the run's frame count and wall time, which is how long a part waited to appear.
- `linkspy6.js` names the program actually being read. Round 5's spy (and load s3 here) named the material being drawn when the read happened. For background reads, that is the wrong object.

## Edge, coachman south walk: round 5 → round 6

| | r5 w1 (1576×761) | r6 s1 | r6 s2 (burst) | r6 s3 | r5 max L1/L2/L3 | r6 m4 (max) |
|---|---|---|---|---|---|---|
| boot → ready | 214 s | 223 s | 193 s | 190 s | 285/274/274 s | 258 s |
| longest boot task | 3.6 s | 6.2 s | 3.6 s | 3.3 s | 11.8/10.3/11.0 s | 11.0 s (landmark-openings) |
| bootPrime | 90 progs | 90 / 276 ms | 90 / 286 ms | 90 / 330 ms | 90 / 305-328 ms | 90 / 311 ms |
| **walk tasks > 1 s** | **1.5 + 1.1 s** | **0** | **0** | **1.6 s** (background primer read) | **1.2+1.1 / 2.1 / 2.7 s** | **0** |
| worst walk frame | 1.44 s | 0.77 s | 0.70 s | 1.97 s | — | 1.13 s |
| in-frame reads > 100 ms | 5 (max 122) | **0** | **0** | **0** | 2/5/4 (max 339) | **0** |
| in-frame reads, total | 418 / 1.26 s | 323 / 0.21 s | 369 / 0.17 s | 404 / 0.21 s | 397/1.68, 417/1.51 s | 433 / 0.23 s |
| background reads, total | — | 1547 / 0.18 s | 1370 / 0.09 s | 967 / 2.20 s | — | 816 / 0.86 s |
| background reads > 100 ms | — | 0 | 0 | 3 (386, 153, **1598 ms**) | — | 2 (651, 157 ms) |
| gaveUp | 0 | 0 | 0 | 0 | 0/0/1 | 1 |
| unreadHeld / readHeld | — | 145 / 25 | 126 / 18 | 164 / 20 | — | 107 / 19 |
| primed / bootPrimed | 36 / 90 | 43 / 90 | 48 / 90 | 57 / 90 | 54/33/36 | 57 / 90 |
| fps median | 11.2 | 11.1 | 8.5 (screenshots) | 11.7 | 11.4/11.7/10.8 | 11.5 |

**First-use reads no longer happen inside the frame.** In-frame read time fell from 1.3-2.8 s per walk to about 0.2 s. No in-frame read took 100 ms in any of the 4 loads; round 5 had 2-7 per load.

Three of the 4 walks had no task over 1 s. The fourth, s3, had one 1.60 s task. The profile shows it is `primeSome` (program-warm.js:188), the **afterBoot background primer**, doing a single getProgramParameter. That read is not one of the new held-draw reads. That primer runs on its own and can still block the main thread for a full slow IPC (1.6 s here).

**Held draws (do the coachman or brougham appear late?).** Frames keep flowing, but some parts wait to appear:
- **m4:** one run of 5 frames over **3.18 s** at +341.6 s held 51 draws. The reads in it were `unattested_dark_leather_upholstery_reconstruction` (651 ms; brougham upholstery) and `headwear__hat_band_grosgrain` (157 ms; coachman's hat). So parts of the brougham and the coachman appear about 3 s late.
- **s3:** one run of 4 frames over 2.47 s held 53 draws, during the 1.6 s primer task.
- **Other runs:** 2-3 frames each, under 0.6 s.
- **Give-up:** one in m4 (gaveUp 1). By the brief's rule, that means a skinned part waited the full 12 s or a non-skinned part waited 4 s; whichever it was, it also waited 12+ frames before it drew anyway.

**Screenshot burst (s2).** I could not get 0.25 s spacing. With the walk running, one screenshot takes 1.5-5 s on this PC, so I got 12 shots 1.7-5.2 s apart, from n −3429 to −3523 (`jpg/edge-burst-s2-*.jpg`, timings in `edge/burst-s2.txt`). None of the frames shows a half-drawn person or carriage, or one popping in. However, from the sidewalk view the brougham is not clearly in frame at that stretch, so the burst neither proves nor rules out a late appearance. The held-draw runs above are the better evidence: a few parts appear up to about 3 s late, and nothing is held for longer than that except the one give-up.

### Edge: other checks (load m4's session, maximized)
- **North walk (90 s):** 0 tasks over 1 s, worst frame 202 ms, fps 12-29.
- **Glessner jaunt to Outing complete:** one 1.13 s task (at +563 s, with a 248 ms background read).
  - It also had **one in-frame read of 603 ms**: `garment_outer__frock_coat_black` at +579.6 s. That read slipped past the hold, possibly because it came from a re-keyed material (`rekeyed` 705 by then). This is the only in-frame read over 100 ms in round 6.
  - Return to the town worked; the clock chip read 10:30 AM.
- **Brougham:**
  - R opened the brougham submenu; "Ask the coachman for a ride" gave the phase `seated`. The ride moved me from n −3239 to −3275.
  - "Get out" set the phase to null, at (1397.1, −3288.2).
  - 0 tasks over 1 s.
- **Errors and context loss:**
  - pageerror: 0. The only console errors were 30 "PointerLockControls: Unable to use Pointer Lock API", from the harness.
  - crashGuard: 0 context losses, 0 reloads. The one `webglcontextlost` event was the 256×256 boot probe canvas, not the renderer.
- **Memory (whole session):** Edge peaked at 4272 MB in total (renderer 1990, GPU 2245). Free RAM went as low as 250 MB, with 32-bit Chrome also open.

## Landmark fix 59affdc8c (Edge maximized, 1912×901, boot only)

| load | routes | boot → ready | longest boot task | what it is |
|---|---|---|---|---|
| r6 m4 | warm only | 258 s | **11.0 s** | `createLandmarksSliced` → landmark-openings |
| **lm1** | warm + landmark | 315 s* | 3.0 s (by long-task observer, after ready); 1.65 s in the JS profile | the first world frames after ready (onAnimationFrame). Before ready, the longest JS task was 1.19 s: the boot's first WebGLUniforms read |
| **lm2** | warm + landmark | 207 s | 2.15 s (observer); 1.18 s in the JS profile | the same boot WebGLUniforms task. Landmark slices were at most 420 ms |
| nolm | warm only | 252 s | **16.2 s** | `createLandmarksSliced` → landmark-openings `inside` / `faceOpenings` / `covered` (6.3 s sampled in the JS profile) |

*During lm1 the loader's download readout showed 0.7 MB/s, so most of the 315 s was spent downloading. Boot-to-ready on this PC swings by ±60 s with the network.

**The 10-20 s loader freeze on maximized Edge is gone with 59affdc8c.**
- With the fix, every `createLandmarksSliced` slice was at most 431 ms (lm1) or 420 ms (lm2).
- Without it, the same load had one 16.2 s task (nolm), or 11.0 s (m4).

The fix touches the whole build, so the 8.2 s boot task in 32-bit Chrome this round (below) is very likely the same freeze. It was not routed there.

## 32-bit Chrome (1584×749), without the landmark fix
| | round 5 | round 6 |
|---|---|---|
| boot → ready | 136 s | 268 s (slow download this load) |
| longest boot task | 2.5 s (landmark-openings) | 8.2 s at +142.9 s (the same landmark phase) |
| walk tasks > 1 s | 1 (1.04 s) | **0** (worst frame 952 ms) |
| in-frame reads > 100 ms | 1 (837 ms in the settle) | **0**; in-frame total 220 reads / 0.15 s |
| gaveUp / unreadHeld / readHeld | 0 / – / – | 0 / 118 / 25 |
| renderer VM peak / private | 2924 / 1393 MB | 2886 / 1386 MB |
| fps median | 10.3 | 10.3 |
| pageerror / context loss | 0 / 0 | 0 / 0 |

Held-draw runs: the longest was 4 frames over 1.03 s, at +355 s (during the coachman stretch).

**pc_32bit_check 1904×2: 2/2 PASS.** Ready in 159 s and 185 s; renderer VM peak 3030 and 2982 MB; private 1543 and 1563 MB.

## Verdicts
- **32-bit Chrome: ready for prime time.** The walk had no task over 1 s and no in-frame read over 100 ms. Memory is under the round 5 levels, and pc_32bit_check passed 2/2. Its one long boot task (8.2 s) is in the loader, behind the progress screen, and 59affdc8c should take it out.
- **Edge: ready for prime time, with 59affdc8c, on this evidence.**
  - The coachman pause is gone: 0 in-frame reads over 100 ms, and 3 of 4 walks had no task over 1 s.
  - With the fix, the maximized loader freeze is gone too.
  - Two small things remain; neither should block:
    1. The afterBoot background primer can still take a single slow read on the main thread (1.6 s once, in s3). Reading programs in `primeSome` one per task with a time cap would stop that, the same way `readNext` already does it.
    2. One 603 ms in-frame read during the jaunt (the frock coat, probably a re-keyed material).
  - Visually, parts of the brougham and coachman can appear up to about 3 s late. That is the trade the hold makes in exchange for no freeze.

## Files (in this folder)
- `edge-run-{s1,s2,s3,m4,lm1,lm2,nolm}.txt`: run summaries. `edge-state-*.json`, `edge-linkspy-*.json`, `edge-bootprime-*.json`: raw state, the link spy, and boot-prime data.
- `edge-held-s3.json`: held-draw runs for s3. The held runs for m4 and chrome32 are in their linkspy JSON under `held`.
- `edge-burst-s2.txt` and `edge-burst-s2-01..12.jpg`: the screenshot burst around the coachman stretch.
- `edge-r6-carriage-*.jpg`, `edge-r6-jaunt-*.jpg`, `edge-r6-outing-complete.jpg`, `edge-r6-after-jaunt.jpg`, `edge-walk-*.jpg`, `c32-walk-*.jpg`: screenshots.
- `chrome32-*`: the 32-bit Chrome run. `pc-32bit-*.json` and `pc32-run.log`: pc_32bit_check.
- `harness/`: the round 6 scripts (r6south.sh, heldtrack.js, linkspy6.js, burst.sh, lmboot.sh).
- The CPU profiles (2-3 MB each) and memory samples stay on the PC, in `Documents\lowpower-2026-12-17\r6\`.
