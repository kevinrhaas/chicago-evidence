# Low-power PC, round 2: PR 3020 head 1c2e077fb, 1904 (2026-12-17)

**Test PC:** DESKTOP-UVTF1F0 (i5-10400, UHD 630, 7.8 GB RAM).

**What was served:** the files that differ between live dev and 1c2e077fb (22 files: PR 3019 plus PR 3020), routed over the live dev site. Dev redeployed from 7d59e0cfc to d7251015e during the run. That deploy only folded the changelog, so the routed set still equals the PR head.

**Browsers:**
- Edge 158 (64-bit), fresh InPrivate profile.
- 32-bit Chrome 159, a fresh tab in its existing profile.

Round 1 used the earlier branch head (3cb8d1344, before PR 3020), served the same way, on the same routes.

## Before vs after

| | Edge, round 1 | Edge, round 2 | 32-bit Chrome, round 1 | 32-bit Chrome, round 2 |
|---|---|---|---|---|
| Boot to ready | 213 s (cold) | 241 s (cold); reloads 197–220 s | 164 s | 139 s (fresh tab); one reload 274 s |
| Boot tasks > 1 s (longest) | 5 (4.7 s) | 10 (3.4 s) | (6.3 s on a reload) | 3 (3.0 s) |
| Walk north, ~90 s: tasks > 1 s | 0 | 0 | 3 (1.9, 1.0, 1.2 s) | 0 (worst frame 0.96 s) |
| Walk south, 90–135 s: tasks > 1 s | 2 (**5.9 s** + 1.1 s) | 2 per fresh load: 2.7 + 4.0 s (first run); 2.0 + 2.4, 1.9 + 2.4 and 1.9 + 2.1 s (three reloads) | 2 (3.7 + 2.0 s) | **0** (three walks) |
| Walk fps (median, range) | N 12–17, S 8–12 | N 17.5 (8–31), S 11 (5–17) | similar | N 14.2 (4–33), S 10–11 (6–17) |
| Jaunt (7 stops), tasks > 1 s | 1.0–1.4 s at start (2 stops played) | **0** | not recorded (2 stops played) | **0** |
| Carriage ride, tasks > 1 s | 1.3 s at start | 1.1 s at start | not recorded | 0 |
| Peak memory | Edge total 4037 MB, renderer 2007, GPU 2243, free RAM down to 89 MB | Edge total 4459 MB, renderer 2117, GPU 2232, free RAM down to 174 MB | VM 3300 MB, private 1751 | VM 3117 MB, private 1575 |
| getProgramParameter during a walk (CPU profile) | (not taken) | 3092 ms in total, longest 1909 ms (prof-south3) | 2434 ms in total, longest 1080 ms | **172 ms in total, longest 65 ms** (prof-south4) |
| pageerror / context loss / crash-guard reload | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

## What still goes wrong on Edge

The Edge freeze happens on every fresh load. It comes when the first coachman ("anonymous_working_driver_1904") comes into view walking south: on most loads at Prairie and 20th Street (n ≈ -3465), once just past Glessner (n ≈ -3269).

The link spy (`edge/linkspy-south4.json`) caught two slow links, both while `warmedDraw` was drawing the coachman's level-3 skinned mesh (receives shadows):

1. His **hair** material linked in the frame (389 ms), and program-warm had not given up on it (`gaveUp` was still 0). The material's program counted as ready and the mesh's kind as already drawn, but this draw still needed a new program. `kindKey` does not cover whatever changed.
2. His **skin** material had waited `GIVE_UP_MS` (4 s). Program-warm then gave up (`gaveUp` went 0 → 1) and drew it, and `getProgramParameter` blocked for **1691 ms** until the program finished compiling in the background.

On this PC, ANGLE/D3D11 compiles in parallel too slowly for 4 s to be enough while 40+ batches are queued. The fixes to try:
- Keep holding a skinned person, who can simply appear late, past `GIVE_UP_MS` (or lengthen it on lowMem).
- Find the program-key difference the hair slipped through on. Candidates are `customProgramCacheKey` or `onBeforeCompile` per person.

On 32-bit Chrome the same walk had no slow links and `gaveUp` stayed 0.

## Everything else, both browsers

- **Clock chip:** clear after the Glessner Household jaunt reaches Outing complete. It shows 1904 · 07.01 10:30 AM, with no JAUNT and no 9:00 AM (`edge-outing-complete.jpg`, `chrome32-outing-complete.jpg`).
- **"Tell me your story"** (Frances M. Glessner): no own_words.json request, so no 404 and no console errors.
- **Go to** Pullman, Kimball and Marshall Field: all land on the Prairie Avenue sidewalk or street in both browsers.
- **Carriage:** riding in the Glessner brougham, then Get out, works in both browsers.
- **Person card, interact menu and Find this person:** OK. Frances now faces you on her steps; in round 1 she stood with her back turned.

## Minor things noticed

- The story card stays open through Go to trips until you close it.
- Frances's story says "We keep a hired girl, Martha", while the household lists five staff.
- In 32-bit Chrome the walker stood stuck for two minutes on the sidewalk at n ≈ -3016 (`chrome32-walk-south1-30.jpg`). It was not reproduced on Edge or on later walks.

## pc_32bit_check on this head (32-bit Chrome 159, its own fresh browser, 1904x2, 1871x1)

| Run | Round 1 | Round 2 |
|---|---|---|
| 1904 run 1 | PASS, ready 217 s, VM peak 2956 MB, private 1559 MB | PASS, ready 269 s, VM peak 3015 MB, private 1493 MB |
| 1904 run 2 | PASS, ready 180 s, VM 2912 MB, private 1552 MB | PASS, ready 204 s, VM 2953 MB, private 1485 MB |
| 1871 | PASS, ready 382 s, VM 3187 MB, private 2050 MB | PASS, ready 394 s, VM 3134 MB, private 1991 MB |

3/3 PASS. Private memory is down 3-4%. Ready time is up 3-49 s, inside the run-to-run spread on this PC (the free RAM was 170-200 MB through most runs).

## Files in this folder

- **Screenshots:** `edge-*.jpg` and `chrome32-*.jpg`.
- **Link spy logs:** `edge-linkspy-south4.json` (the two slow links, with the material, mesh and program-warm counters at the time) and `chrome32-linkspy-south4.json` (none).
- **Kept on the test PC** (in `Documents/lowpower-2026-12-17/r2/`): CPU profiles `edge/prof-south3.cpuprofile` and `chrome32/prof-south4.cpuprofile`, per-step state JSON, fps logs, process memory samples, and the pc_32bit_check JSON. The earlier `prof-north1/south1/south2` files there are of a blank tab and are not valid.
