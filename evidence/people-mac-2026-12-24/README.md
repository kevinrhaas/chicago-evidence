# People tickets on a MacBook's own graphics, 24 December 2026

Build: dev `40cb762c6`. MacBook Pro, M5 Max, 48 GB, macOS 26.6, mains power. Chromium 159, headed, ANGLE Metal (`ANGLE Metal Renderer: Apple M5 Max`). Built-in 120 Hz screen only; no 4K display, phone or weak PC.

- `ready/` three runs of `measure_people_ready.mjs --seconds 62` (1904 Prairie, 1280x800 at 2x, Full).
- `routes/` one 60 s vsync trace per route at Full and at Ultra (2560x1440 buffer, fixed pacing), with `humans.timingReport()`, `motionGuard`, `photoFaces()` and memory before, during and after Ultra. Recorder: `checks/routes.mjs`.
- `motion/` `qa_people_motion_t3553.mjs` over 1812, 1835, 1871 and 1904 (301 runs: tour stops and town hours). `1871a` stopped at fire stop 10 on an unexplained page navigation; `1871c` is stops 10 to 14 rerun. `repeat-1..3` are three identical runs of two Glessner stops.
- `checks/` logs of the other checks. `metal.mjs` is the preload that swaps the tools' SwiftShader flags for headed Metal; no repo file was changed. `roam*.log`: that probe's `figs` count misses street walkers (they live outside `humans.actors`), so use `live-*.json`, counted on the deployed dev site.
- `pictures/` stills. They have not been judged by a person.

Limits: background load was not fully idle (Spotlight was indexing). The route traces are one pass each, not three. Room furniture hosted on R2 did not load on the locally served runs. Some tours end before their last listed stop in the audit, so not every stop was covered.
