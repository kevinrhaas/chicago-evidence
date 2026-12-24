# T-4319 (People H34) round 7 — 2026-12-24

Build: kevinrhaas/chicago dev 11838e15d ("before", crowd.js served from dev) vs branch claude/project-thread-wk14gj ("after").

Tool: `chicago/4d/tools/qa_crowd_pan_follow.mjs` driving `tools/crowd_pan.html` (the real crowd.js, real LOD3 dresses
mahoney_patrick_1835 and reynolds_mary_1904_maid, flat ground, no town). Lanes at 30/50/70/110/200/350 m, each with a walker each
way, a runner (3.6 m/s), one stopping, one carrying a bundle, one carrying boards, one sitting on a bench. Stepped clock, 1/30 s,
300 frames (10 s) per mode: `pan` (eye walks east at 1.4 m/s looking north) and `follow` (eye turned onto the 50 m east walker).

Commands (from chicago/4d):

    git show origin/dev:chicago/4d/renderers/web/js/crowd.js > /tmp/crowd.dev.js
    node tools/qa_crowd_pan_follow.mjs --tier balanced [--override renderers/web/js/crowd.js=/tmp/crowd.dev.js]
    node tools/qa_crowd_pan_follow.mjs --tier full [...]
    node tools/qa_crowd_pan_follow.mjs --phone [...]          # 390x780 @2x, Light, memory diet

Settings: desktop 3840x2160 drawing buffer, fov 62 (main.js), SwiftShader (headless Chromium, cloud container, 4 cores).
REAL_GPU=1 runs the same on a Mac/discrete GPU.

Results (traces/*.json): in every run, pan and follow, before and after: 0 heading flips (worst drawn turn 0°),
0 backwards walk phases, 0 jumps, 0 freezes; hand-over phase gap at most 0.70 of 8 frames (one frame of a runner's step).

| | seated drawn sitting (frames) | bundle 350 m drawn with bundle | boards 350 m drawn with boards |
|---|---|---|---|
| Balanced before | 0 of 1,788 (all set to the hip) | 0 of 288 | 0 of 288 |
| Balanced after | 1,788 of 1,788 | 288 of 288 | 288 of 288 |
| Full before | all | 0 of 287 | 0 of 287 |
| Full after | all | 288 of 288 | 288 of 288 |
| Phone before/after | 0 (memory diet, unchanged) | lane past Light's 320 m edge | — |

Projected height of a 1.7 m figure at 4K: 30 m 92 px, 50 m 58, 70 m 42, 110 m 27, 200 m 15, 350 m 8.7 (phone buffer 1560 high:
64/42/30/19/11). Layer update median 0.2 ms, p95 0.5-0.6 ms a frame (CPU, unchanged before/after).
Atlas: Balanced 768x128 -> 1024x128 (2 dresses), Light/phone 576x96 unchanged.

Limits: software renderer, so frame cost and pixels are not a real display's; shot render ms are JS submit time only.
Flat ground, two dresses, no town. The pan and follow on real 4K hardware is still to do (REAL_GPU=1).
