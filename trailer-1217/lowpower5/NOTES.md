# Low-power PC, round 5: PR 3021 head 4d6418f83, 1904 (2026-12-17)

Test PC: DESKTOP-UVTF1F0 (i5-10400, UHD 630, 7.8 GB RAM).

**What was served.** Live dev is still 85f641dae, the PR's base: its `main.js` and `program-warm.js` hash the same as the commit. The two files that differ at 4d6418f83, `program-warm.js` and `main.js`, were routed over it from the `lp1217` checkout at 4d6418f83, the same bytes as raw.githubusercontent.com at that commit. Every load printed `[4D Chicago] read 90 programs before the first frame in … ms`.

**Browsers.**
- Edge 158, a fresh InPrivate profile. Load 1 was cold. Every later load was a fresh navigation in the same browser, from about:blank.
- 32-bit Chrome 159, in a fresh foreground tab.

**Window size.** Edge loads 1-3 and the `?bootprime=0` control ran maximized: page 1912 × 901. Round 4 ran in a 1600 × 900 window: page 1576 × 761. So I added one more load at round 4's size (marked **w1** below) for a fair comparison. 32-bit Chrome was 1584 × 749 in both rounds.

**The south walk** is as in round 4: from the spawn by Glessner (n = -3218), due south for 90 s, past the coachman at Prairie and 20th. The link spy now also sums every `getProgramParameter`, in-frame and background, so a frame made of many 30-100 ms reads shows up too.

## Round 4 (4cf88320e) vs round 5 (4d6418f83)

| | Edge, round 4 (1576×761) | Edge, round 5 (1912×901: loads 1, 2, 3) | Edge, round 5 w1 (1576×761) | Edge, round 5, `?bootprime=0` (1912×901) | 32-bit Chrome, round 4 | 32-bit Chrome, round 5 |
|---|---|---|---|---|---|---|
| Boot to ready | 215 s cold; 218, 181 s | 285 s cold; 274, 274 s | **214 s** | 285 s | 172 s | **136 s** (fresh tab, profiled) |
| Boot tasks > 1 s (longest) | 5 (3.9 s); 5 (3.8 s); 4 (5.2 s) | 9 (**11.8 s**); 13 (**10.3 s**); 6 (**11.0 s**) | 6 (3.6 s) | 7 (**20.1 s**) | 6 (3.1 s) | 3 (2.5 s) |
| boot-prime: programs read, time | — | 90 in 305 ms; 90 in 328 ms; 90 in 324 ms | 90 in 266 ms | off | — | 90 in 224 ms |
| **South walk: tasks > 1 s** | 1.0 s; 2.7 s; 2.2 + 1.1 s | **1.2 + 1.1 s; 2.1 s; 2.7 s** | **1.5 + 1.1 s** | 3.3 s | 0 | **1.0 s** |
| In-frame first-use reads in the worst walk frame | — | 0.50 s of a 1.1 s frame; 0.76 s of 2.5 s; 1.16 s of 2.75 s | 0.82 s of 1.44 s | 2.48 s of 3.2 s | — | 0.77 s of 1.0 s |
| In-frame reads > 100 ms during the walk | 1; 3 (max 788 ms); 3 (max 522 ms) | 2 (max 197 ms); 5 (max 339 ms); 4 (max 275 ms) | 5 (max 122 ms) | 7 (**880**, 425, 423 ms …) | 2 (max 498 ms) | 2 (102, 114 ms), plus 837 ms during the settle |
| All in-frame reads during the walk (count, total) | not summed | not summed (load 1); 397, 1.68 s; 417, 1.51 s | 418, 1.26 s | 305, **2.76 s** | not summed | 243, 2.01 s |
| Background reads > 100 ms | 0; 2; 0 | 0; 1 (107 ms); 0 | 0 | 1 (222 ms) | 0 | 1 (**418 ms**, `sharpen-rcas`) |
| programWarm at walk end | gaveUp 1/2/1, deferredDraws 773/744/672 | gaveUp 0/0/1, deferredDraws 713/709/758, primed 54/33/36 | gaveUp 0, deferredDraws 704, primed 36 | gaveUp 1, deferredDraws 584, primed 71 | gaveUp 0, deferredDraws 751 | gaveUp 0, deferredDraws 831, primed 35 |
| South-walk fps (median, 2 s samples) | 11-13 | 11.4, 11.7, 10.8 | 11.2 | 10.6 | 10 | 10.3 |
| North walk | 0 tasks > 1 s | **0 tasks > 1 s** (fps 10-28) | | | not rerun | not rerun |
| Jaunt to Outing complete | 0 tasks > 1 s | **0 tasks > 1 s**; clock chip 10:30 AM, no JAUNT lock | | | | |
| Carriage ride and Get out | works, 0 tasks > 1 s | **works, 0 tasks > 1 s** | | | | |
| pageerror / context loss / crash-guard reload | 0 / 0 / 0 | **0 / 0 / 0** | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | **0 / 0 / 0** |
| Memory | Edge total 4278 MB, renderer 2106, GPU 2227; free RAM ≥ 104 MB | Edge total ≤ 4322 MB, renderer ≤ 2023, GPU ≤ 2235; free RAM ≥ 162 MB | total 4249, renderer 1981, GPU 1985; free RAM ≥ 449 MB | total 4180, renderer 1958 | VM 2953 MB, private 1440 | VM **2924 MB**, private 1393, GPU 1347; free RAM ≥ 211 MB |
| pc_32bit_check 1904 | 237 s / 2968 MB; 220 s / 2931 MB: PASS | | | | | **255 s / 3172 MB; 207 s / 2971 MB: 2/2 PASS** |

**Console.** The only console errors were "PointerLockControls: Unable to use Pointer Lock API" (36 on Edge, 6 on Chrome). The harness causes them: the key-driven walk runs without pointer lock. There were no HTTP errors. The one context loss is the device-profile probe's own 256 × 256 canvas, as in every round.

**Excluded runs.**
- My first 32-bit Chrome attempt ran in a background tab of that window: the active tab was about:blank. It walked at exactly 1 fps, and I don't count it. Its files are kept on the PC as `chrome32/*-bgtab*`.
- During the carriage ride, Edge's renderer spiked to 3.0-3.9 GB and free RAM fell to 5 MB. That came from three of my own evals, which returned the ride's `aboard` object for serialization and timed out. It is not the app, and the memory figures above exclude that window.

## Verdicts

### Edge (64-bit): not yet. One pause per visit is left.

**Every fresh load still has one 1.1-2.7 s pause** when the first coachman and his brougham come into view on the south walk, about 50 s after ready. That happened on 4 of 4 loads with boot-prime on. Everything else is clean:
- the north walk;
- the jaunt to Outing complete;
- the carriage ride and Get out;
- no errors, context loss or reloads.

**primeBoot works as designed, and it helps:**
- It reads all 90 boot programs behind the loader in 0.27-0.33 s, without one long task.
- Against the same-window `?bootprime=0` control, in-frame first-use reads during the walk fell from 2.76 s to 1.5-1.7 s.
- The worst single read fell from 880 ms to 197-339 ms. Round 4's 500-800 ms single reads are gone.
- The worst walk task fell from 3.3 s to 1.2-2.7 s.

**Why the pause remains.** The programs read in that frame are built after the boot: the coachman's shoes, pupils, hair and livery buttons, and the brougham's draft leather, hitch wood and bright trim. primeBoot cannot reach them, and the background primer does not reach them before their first draw. A held draw goes out in the same frame its program turns ready, and its first-use read happens inside that frame. Many 30-130 ms reads add up to 0.5-1.2 s in that frame. The rest of the frame is the same starvation pattern seen in round 4: tens to hundreds of ms of self-time in `updateWorldMatrix`, the mixer's `evaluate`, `nearestOnBoundary` and `upload`. Free RAM was 380-460 MB at the time.

**Compared with round 4** at the same window size (w1), it is about the same: 1.5 + 1.1 s, against 1.0, 2.7 and 2.2 + 1.1 s.

### 32-bit Chrome: ready, with one small hitch

- **Boot:** ready 136 s, with no boot task over 2.5 s.
- **pc_32bit_check:** 2/2 PASS, with a VM peak of 2971-3172 MB. That is under the 3450 MB "thin" line, though 3172 MB is the highest of rounds 3-5.
- **The walk had one 1.0 s task.** 0.77 s of it was the coachman's first-use reads. Round 4 had none over 1 s; its worst frame was 0.78 s.
- **The background primer cost one 418 ms task** reading the `sharpen-rcas` post pass, which was built after ready. That pass is drawn by another pass but had not been drawn yet.
- No errors and no crash.

## Pre-existing, and worth its own ticket: boot freezes 10-20 s with Edge maximized

With Edge maximized (page 1912 × 901), each boot had a single 10.3-20.1 s long task: 11.8, 10.3 and 11.0 s, and 20.1 s on the control. The loader cannot paint during it.

The profile of load 2 (`edge/prof-boot-s2.cpuprofile`) shows it is `createLandmarksSliced` → `buildLandmarks` → `openingParts` / `faceOpenings` / `inside` / `covered` in **`landmark-openings.js`** (lines 76, 328-356, 406, 450). That is the same CPU work that round 4 found as 32-bit Chrome's 3.1 s boot task. It runs as several 1.5-3.0 s runs in one task, without yielding.

At round 4's 1600 × 900 window the same build's task was 3.6 s, and boot to ready was 214 s instead of 274-285 s. So the size of this freeze appears to grow with the window size. That is an inference from one small-window load against four maximized ones, plus rounds 3-4 at the small size (2.5-5.2 s). The cause is not established. This code is not part of PR 3021, and dev has the same code.

## A possible next step for the walk pause (not tested)

The pause programs are known ahead of time: the three driven broughams of 1904, their coachmen and the livery set. If the boot compiled one of each, skinned and in its LOD, before ready, primeBoot would read them behind the loader with the other 90.

Another option: when a held draw's program turns ready, keep holding it one more frame and read the program in its own task. The total read time stays the same, but it is split across tasks instead of falling into one frame. Round 4 paced reads inside the frame, which is a different thing.

## Files

- **Screenshots** (`jpg/` here; evidence folder):
  - `edge-walk-{s1,s2,s3,b0}-{45,60}.jpg`: around the coachman;
  - `edge-walk-north1-45.jpg`;
  - `edge-jaunt-0.jpg`, `edge-jaunt-7.jpg`, `edge-outing-complete.jpg`, `edge-after-jaunt.jpg` (the clock chip);
  - `edge-carriage-menu.jpg`, `edge-carriage-ride{1,2}.jpg`, `edge-carriage-out.jpg`;
  - `chrome32-walk-s1-*.jpg`.
- **Per-load JSON:** link spy (`*-linkspy-*.json`: each slow read with in-frame or background, material, mesh, program-key diff and counters, plus the summed totals), boot-prime (`*-bootprime-*.json`) and driver state (`*-state-*.json`: long tasks, freezes, errors).
- **pc_32bit_check:** `pc32/pc-32bit-2026-12-17T17-11-08-353Z.json` and `pc32/run.log`.
- **Kept on the test PC** in `Documents/lowpower-2026-12-17/r5/`: the CPU profiles (`edge/prof-boot-s2`, `edge/prof-{s1,s2,s3,b0,w1}`, `chrome32/prof-boot-s1`, `chrome32/prof-s1`), the memory samples (`procmem.jsonl`) and the full screenshots.
- **Harness changes this round:**
  - `harness/r5south.sh`: `BOOTPROF=1` profiles the boot; `Q=` adds a query string; it saves the boot-prime measure.
  - `harness/linkspy5.js`: sums all reads.
  - `harness/winsize.mjs`: sets the browser window size.
